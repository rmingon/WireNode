/*
 * MQTT + Home Assistant MQTT Discovery.
 *
 * Topics :
 *   <prefix>/<composant>/<id>/<objet>/config   découverte (retenu)
 *   <id>/status                                online / offline (LWT, retenu)
 *   <id>/input/<n>          ON / OFF          (binary_sensor)
 *   <id>/counter/<n>        entier            (sensor, total_increasing)
 *   <id>/output/<n>         ON / OFF          (switch, état)
 *   <id>/output/<n>/set     ON / OFF          (switch, commande)
 *   <id>/uptime             secondes          (sensor diagnostic)
 *   <id>/restart            PRESS             (button)
 * <id> = wirenode-xxxxxx (3 derniers octets de la MAC).
 * Le message « online » sur <prefix>/status provoque la republication.
 */
#include <string.h>
#include <stdio.h>
#include <stdlib.h>
#include "lwip/apps/mqtt.h"
#include "lwip/dns.h"
#include "mqtt_ha.h"
#include "config.h"
#include "net.h"
#include "io.h"
#include "board.h"

enum { ST_IDLE, ST_RESOLVING, ST_CONNECTING, ST_CONNECTED, ST_BACKOFF };

#define N_DISCOVERY (BOARD_NUM_INPUTS * 2 + BOARD_NUM_OUTPUTS + 2)

static mqtt_client_t *s_client;
static int       s_state = ST_IDLE;
static uint32_t  s_t_state;
static ip_addr_t s_broker;
static int       s_disc_idx;        /* prochain message de découverte, -1 = fini */
static uint32_t  s_pending_states;  /* masque io à publier */
static bool      s_publish_all;
static uint32_t  s_last_periodic;
static char      s_topic[96];
static char      s_payload[704];
static char      s_rx_topic[96];
static char      s_rx_data[16];
static size_t    s_rx_len;
static char      s_will_topic[48];

static void set_state(int st) { s_state = st; s_t_state = board_millis(); }
bool mqtt_ha_connected(void)   { return s_state == ST_CONNECTED; }

static const char *id(void) { return net_device_id(); }

static int device_json(char *b, size_t n)
{
    const uint8_t *m = net_mac();
    return snprintf(b, n,
        "\"availability_topic\":\"%s/status\","
        "\"device\":{\"identifiers\":[\"%s\"],\"name\":\"WireNode %02x%02x%02x\","
        "\"manufacturer\":\"WireNode\",\"model\":\"WireNode v1\",\"sw_version\":\"%s\","
        "\"hw_version\":\"%d\",\"configuration_url\":\"http://%s/\","
        "\"connections\":[[\"mac\",\"%02x:%02x:%02x:%02x:%02x:%02x\"]]}",
        id(), id(), m[3], m[4], m[5], WIRENODE_VERSION, BOARD_HW_REV,
        ip4addr_ntoa(netif_ip4_addr(&g_netif)), m[0], m[1], m[2], m[3], m[4], m[5]);
}

/* Construit le message de découverte n° i dans s_topic / s_payload */
static void build_discovery(int i)
{
    const char *pfx = g_config.discovery_prefix[0] ? g_config.discovery_prefix : "homeassistant";
    int n = 0;
    char *p = s_payload;
    size_t sz = sizeof s_payload;

    if (i < BOARD_NUM_INPUTS) {
        int k = i + 1;
        snprintf(s_topic, sizeof s_topic, "%s/binary_sensor/%s/in%d/config", pfx, id(), k);
        n = snprintf(p, sz, "{\"name\":\"Input %d\",\"unique_id\":\"%s_in%d\","
                     "\"state_topic\":\"%s/input/%d\",", k, id(), k, id(), k);
    } else if (i < 2 * BOARD_NUM_INPUTS) {
        int k = i - BOARD_NUM_INPUTS + 1;
        snprintf(s_topic, sizeof s_topic, "%s/sensor/%s/cnt%d/config", pfx, id(), k);
        n = snprintf(p, sz, "{\"name\":\"Counter %d\",\"unique_id\":\"%s_cnt%d\","
                     "\"state_topic\":\"%s/counter/%d\",\"state_class\":\"total_increasing\","
                     "\"icon\":\"mdi:counter\",", k, id(), k, id(), k);
    } else if (i < 2 * BOARD_NUM_INPUTS + BOARD_NUM_OUTPUTS) {
        int k = i - 2 * BOARD_NUM_INPUTS + 1;
        snprintf(s_topic, sizeof s_topic, "%s/switch/%s/out%d/config", pfx, id(), k);
        n = snprintf(p, sz, "{\"name\":\"Output %d\",\"unique_id\":\"%s_out%d\","
                     "\"state_topic\":\"%s/output/%d\",\"command_topic\":\"%s/output/%d/set\",",
                     k, id(), k, id(), k, id(), k);
    } else if (i == 2 * BOARD_NUM_INPUTS + BOARD_NUM_OUTPUTS) {
        snprintf(s_topic, sizeof s_topic, "%s/sensor/%s/uptime/config", pfx, id());
        n = snprintf(p, sz, "{\"name\":\"Uptime\",\"unique_id\":\"%s_uptime\","
                     "\"state_topic\":\"%s/uptime\",\"unit_of_measurement\":\"s\","
                     "\"device_class\":\"duration\",\"state_class\":\"total_increasing\","
                     "\"entity_category\":\"diagnostic\",", id(), id());
    } else {
        snprintf(s_topic, sizeof s_topic, "%s/button/%s/restart/config", pfx, id());
        n = snprintf(p, sz, "{\"name\":\"Restart\",\"unique_id\":\"%s_restart\","
                     "\"command_topic\":\"%s/restart\",\"device_class\":\"restart\","
                     "\"entity_category\":\"config\",", id(), id());
    }
    n += device_json(p + n, sz - (size_t)n);
    snprintf(p + n, sz - (size_t)n, "}");
}

static bool publish(const char *topic, const char *payload, bool retain)
{
    return mqtt_publish(s_client, topic, payload, (u16_t)strlen(payload), 1, retain, NULL, NULL) == ERR_OK;
}

static void publish_states(void)
{
    char t[48], v[16];
    uint32_t pend = s_publish_all ? 0x3FFu : s_pending_states;

    for (unsigned i = 0; i < BOARD_NUM_INPUTS; i++) {
        if (pend & (1u << i)) {
            snprintf(t, sizeof t, "%s/input/%u", id(), i + 1);
            if (!publish(t, io_input(i) ? "ON" : "OFF", true)) goto busy;
            pend &= ~(1u << i);
        }
        if (pend & (1u << (4 + i))) {
            snprintf(t, sizeof t, "%s/counter/%u", id(), i + 1);
            snprintf(v, sizeof v, "%lu", (unsigned long)io_counter(i));
            if (!publish(t, v, true)) goto busy;
            pend &= ~(1u << (4 + i));
        }
    }
    for (unsigned i = 0; i < BOARD_NUM_OUTPUTS; i++) {
        if (pend & (1u << (8 + i))) {
            snprintf(t, sizeof t, "%s/output/%u", id(), i + 1);
            if (!publish(t, io_output_get(i) ? "ON" : "OFF", true)) goto busy;
            pend &= ~(1u << (8 + i));
        }
    }
busy:
    s_publish_all = false;
    s_pending_states = pend;
}

static void on_incoming_publish(void *arg, const char *topic, u32_t tot_len)
{
    strncpy(s_rx_topic, topic, sizeof s_rx_topic - 1);
    s_rx_topic[sizeof s_rx_topic - 1] = 0;
    s_rx_len = 0;
}

static void on_incoming_data(void *arg, const u8_t *data, u16_t len, u8_t flags)
{
    size_t room = sizeof s_rx_data - 1 - s_rx_len;
    if (len > room) len = (u16_t)room;
    memcpy(s_rx_data + s_rx_len, data, len);
    s_rx_len += len;
    if (!(flags & MQTT_DATA_FLAG_LAST)) return;
    s_rx_data[s_rx_len] = 0;

    const char *pfx = g_config.discovery_prefix[0] ? g_config.discovery_prefix : "homeassistant";
    size_t idl = strlen(id());
    char status_topic[48];
    snprintf(status_topic, sizeof status_topic, "%s/status", pfx);

    if (strcmp(s_rx_topic, status_topic) == 0) {
        if (strcmp(s_rx_data, "online") == 0) {   /* HA redémarré : republier */
            s_disc_idx = 0;
            s_publish_all = true;
        }
        return;
    }
    if (strncmp(s_rx_topic, id(), idl) != 0 || s_rx_topic[idl] != '/') return;
    const char *sub = s_rx_topic + idl + 1;

    unsigned k = 0;
    if (strncmp(sub, "output/", 7) == 0) k = (unsigned)atoi(sub + 7);
    if (k >= 1 && k <= BOARD_NUM_OUTPUTS && strcmp(strchr(sub + 7, '/') ? strchr(sub + 7, '/') : "", "/set") == 0) {
        if (strcmp(s_rx_data, "ON") == 0)       io_output_set(k - 1, true);
        else if (strcmp(s_rx_data, "OFF") == 0) io_output_set(k - 1, false);
    } else if (strcmp(sub, "restart") == 0) {
        printf("mqtt: redémarrage demandé\n");
        board_delay_ms(100);
        board_reset();
    }
}

static void on_connection(mqtt_client_t *c, void *arg, mqtt_connection_status_t status)
{
    if (status != MQTT_CONNECT_ACCEPTED) {
        printf("mqtt: connexion refusée/perdue (%d)\n", status);
        set_state(ST_BACKOFF);
        return;
    }
    printf("mqtt: connecté\n");
    char t[64];
    const char *pfx = g_config.discovery_prefix[0] ? g_config.discovery_prefix : "homeassistant";
    snprintf(t, sizeof t, "%s/output/+/set", id());
    mqtt_subscribe(c, t, 1, NULL, NULL);
    snprintf(t, sizeof t, "%s/restart", id());
    mqtt_subscribe(c, t, 1, NULL, NULL);
    snprintf(t, sizeof t, "%s/status", pfx);
    mqtt_subscribe(c, t, 1, NULL, NULL);
    s_disc_idx = 0;
    s_publish_all = true;
    set_state(ST_CONNECTED);
}

static void do_connect(void)
{
    static struct mqtt_connect_client_info_t ci;
    memset(&ci, 0, sizeof ci);
    ci.client_id   = id();
    ci.client_user = g_config.mqtt_user[0] ? g_config.mqtt_user : NULL;
    ci.client_pass = g_config.mqtt_pass[0] ? g_config.mqtt_pass : NULL;
    ci.keep_alive  = 30;
    snprintf(s_will_topic, sizeof s_will_topic, "%s/status", id());
    ci.will_topic  = s_will_topic;
    ci.will_msg    = "offline";
    ci.will_qos    = 1;
    ci.will_retain = 1;

    if (!s_client) {
        s_client = mqtt_client_new();
        mqtt_set_inpub_callback(s_client, on_incoming_publish, on_incoming_data, NULL);
    }
    printf("mqtt: connexion à %s:%u\n", ipaddr_ntoa(&s_broker), g_config.mqtt_port);
    if (mqtt_client_connect(s_client, &s_broker, g_config.mqtt_port, on_connection, NULL, &ci) != ERR_OK)
        set_state(ST_BACKOFF);
    else
        set_state(ST_CONNECTING);
}

static void dns_found(const char *name, const ip_addr_t *addr, void *arg)
{
    if (s_state != ST_RESOLVING) return;
    if (!addr) {
        printf("mqtt: %s introuvable\n", name);
        set_state(ST_BACKOFF);
        return;
    }
    s_broker = *addr;
    do_connect();
}

void mqtt_ha_init(void) { set_state(ST_IDLE); }

void mqtt_ha_restart(void)
{
    if (s_client && mqtt_client_is_connected(s_client)) mqtt_disconnect(s_client);
    set_state(ST_IDLE);
}

void mqtt_ha_poll(void)
{
    uint32_t now = board_millis();
    s_pending_states |= io_take_changes();

    switch (s_state) {
    case ST_IDLE:
        if (!g_config.mqtt_enabled || !g_config.mqtt_host[0] || !net_ready()) break;
        set_state(ST_RESOLVING);
        switch (dns_gethostbyname(g_config.mqtt_host, &s_broker, dns_found, NULL)) {
        case ERR_OK:         do_connect(); break;
        case ERR_INPROGRESS: break;
        default:             set_state(ST_BACKOFF); break;
        }
        break;

    case ST_RESOLVING:
    case ST_CONNECTING:
        if (now - s_t_state > 15000) set_state(ST_BACKOFF);
        break;

    case ST_CONNECTED:
        if (!mqtt_client_is_connected(s_client)) { set_state(ST_BACKOFF); break; }
        if (s_disc_idx >= 0) {
            build_discovery(s_disc_idx);
            if (!publish(s_topic, s_payload, true)) break;   /* tampon plein : on réessaie */
            if (++s_disc_idx < N_DISCOVERY) break;
            s_disc_idx = -1;
            publish(s_will_topic, "online", true);
        }
        if (s_publish_all || s_pending_states) publish_states();
        if (now - s_last_periodic > 60000) {
            char t[48], v[16];
            s_last_periodic = now;
            snprintf(t, sizeof t, "%s/uptime", id());
            snprintf(v, sizeof v, "%lu", (unsigned long)(now / 1000));
            publish(t, v, false);
            s_pending_states |= 0xF0u;                      /* compteurs */
        }
        break;

    case ST_BACKOFF:
        if (now - s_t_state > 5000) set_state(ST_IDLE);
        break;
    }
}
