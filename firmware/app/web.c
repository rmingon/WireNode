/*
 * Serveur web de configuration (lwIP httpd, port 80).
 *
 *   GET  /              page de configuration
 *   GET  /status.json   état + configuration (sans les mots de passe)
 *   POST /config        application/x-www-form-urlencoded
 *   POST /output        n=<1..2>&on=<0|1>
 *   POST /update        image .wnimg brute (application/octet-stream)
 *   POST /reboot
 *
 * Si un mot de passe web est défini, les POST exigent « Authorization: Basic »
 * (utilisateur admin). Les GET restent ouverts (lecture seule). L'appui long
 * sur le bouton efface ce mot de passe.
 */
#include <string.h>
#include <stdio.h>
#include <stdlib.h>
#include "lwip/apps/httpd.h"
#include "lwip/apps/fs.h"
#include "lwip/def.h"
#include "web.h"
#include "web_page.h"
#include "config.h"
#include "net.h"
#include "io.h"
#include "mqtt_ha.h"
#include "ota.h"
#include "eth_ch32v317.h"
#include "board.h"

enum { POST_NONE, POST_CONFIG, POST_OUTPUT, POST_UPDATE, POST_REBOOT };

static void       *s_conn;
static int         s_kind;
static bool        s_failed;
static char        s_body[768];
static size_t      s_body_len;
static char        s_json[1280];
static const char *s_result_err;

/* ---------------- utilitaires ---------------- */

static int b64val(char c)
{
    if (c >= 'A' && c <= 'Z') return c - 'A';
    if (c >= 'a' && c <= 'z') return c - 'a' + 26;
    if (c >= '0' && c <= '9') return c - '0' + 52;
    if (c == '+') return 62;
    if (c == '/') return 63;
    return -1;
}

static size_t b64decode(const char *in, size_t inlen, char *out, size_t outlen)
{
    uint32_t acc = 0; int bits = 0; size_t n = 0;
    for (size_t i = 0; i < inlen; i++) {
        int v = b64val(in[i]);
        if (v < 0) break;
        acc = (acc << 6) | (uint32_t)v; bits += 6;
        if (bits >= 8) { bits -= 8; if (n + 1 < outlen) out[n++] = (char)(acc >> bits); }
    }
    out[n] = 0;
    return n;
}

static bool authorized(const char *req, u16_t len)
{
    if (!g_config.web_pass[0]) return true;
    const char *h = lwip_strnstr(req, "Authorization: Basic ", len);
    if (!h) return false;
    h += 21;
    size_t l = 0;
    while (h + l < req + len && h[l] != '\r' && h[l] != '\n') l++;
    char dec[80], expect[80];
    b64decode(h, l, dec, sizeof dec);
    snprintf(expect, sizeof expect, "admin:%s", g_config.web_pass);
    return strcmp(dec, expect) == 0;
}

static int hexv(char c)
{
    if (c >= '0' && c <= '9') return c - '0';
    c |= 0x20;
    return (c >= 'a' && c <= 'f') ? c - 'a' + 10 : -1;
}

/* Extrait et décode la valeur d'un champ urlencoded. Retourne false si absent. */
static bool form_get(const char *body, const char *key, char *out, size_t outlen)
{
    size_t kl = strlen(key);
    const char *p = body;
    while (p && *p) {
        if (strncmp(p, key, kl) == 0 && p[kl] == '=') {
            p += kl + 1;
            size_t n = 0;
            while (*p && *p != '&' && n + 1 < outlen) {
                char c = *p++;
                if (c == '+') c = ' ';
                else if (c == '%' && hexv(p[0]) >= 0 && hexv(p[1]) >= 0) {
                    c = (char)(hexv(p[0]) * 16 + hexv(p[1])); p += 2;
                }
                out[n++] = c;
            }
            out[n] = 0;
            return true;
        }
        p = strchr(p, '&');
        if (p) p++;
    }
    return false;
}

static bool form_ip(const char *body, const char *key, uint32_t *dst)
{
    char v[20];
    ip4_addr_t a;
    if (!form_get(body, key, v, sizeof v)) return true;
    if (!v[0]) { *dst = 0; return true; }
    if (!ip4addr_aton(v, &a)) return false;
    *dst = a.addr;
    return true;
}

#define FORM_STR(key, field) do { char _v[sizeof(field)]; \
    if (form_get(s_body, key, _v, sizeof _v)) { sanitize(_v); strncpy(field, _v, sizeof(field) - 1); \
        field[sizeof(field) - 1] = 0; } } while (0)

/* Les chaînes affichées dans status.json ne doivent pas casser le JSON */
static void sanitize(char *s)
{
    for (; *s; s++)
        if (*s == '"' || *s == '\\' || (unsigned char)*s < 0x20) *s = '_';
}

static const char *apply_config(void)
{
    static wn_config_t backup;
    char v[16];
    backup = g_config;

    FORM_STR("hostname", g_config.hostname);
    if (form_get(s_body, "dhcp", v, sizeof v)) g_config.dhcp = atoi(v) != 0;
    if (!form_ip(s_body, "ip", &g_config.ip) || !form_ip(s_body, "netmask", &g_config.netmask) ||
        !form_ip(s_body, "gateway", &g_config.gateway) || !form_ip(s_body, "dns", &g_config.dns)) {
        g_config = backup;
        return "adresse IP invalide";
    }
    if (!g_config.dhcp && (!g_config.ip || !g_config.netmask)) {
        g_config = backup;
        return "IP fixe incomplète";
    }
    if (form_get(s_body, "mqtt_enabled", v, sizeof v)) g_config.mqtt_enabled = atoi(v) != 0;
    FORM_STR("mqtt_host", g_config.mqtt_host);
    if (form_get(s_body, "mqtt_port", v, sizeof v) && atoi(v) > 0 && atoi(v) < 65536)
        g_config.mqtt_port = (uint16_t)atoi(v);
    FORM_STR("mqtt_user", g_config.mqtt_user);
    {   /* mots de passe : vide = inchangé */
        char p[64];
        if (form_get(s_body, "mqtt_pass", p, sizeof p) && p[0]) strcpy(g_config.mqtt_pass, p);
        if (form_get(s_body, "web_pass", p, sizeof g_config.web_pass) && p[0]) strcpy(g_config.web_pass, p);
    }
    FORM_STR("discovery_prefix", g_config.discovery_prefix);

    if (config_save()) return "écriture flash";

    bool net_changed = backup.dhcp != g_config.dhcp || backup.ip != g_config.ip ||
                       backup.netmask != g_config.netmask || backup.gateway != g_config.gateway ||
                       backup.dns != g_config.dns || strcmp(backup.hostname, g_config.hostname);
    if (net_changed) ota_schedule_reboot(1000);   /* plus simple et sûr qu'une reconfig à chaud */
    else             mqtt_ha_restart();
    return NULL;
}

/* ---------------- POST ---------------- */

err_t httpd_post_begin(void *connection, const char *uri, const char *http_request,
                       u16_t http_request_len, int content_len, char *response_uri,
                       u16_t response_uri_len, u8_t *post_auto_wnd)
{
    if (s_conn) return ERR_INPROGRESS;                 /* un POST à la fois */
    s_failed = false;
    s_result_err = NULL;
    s_body_len = 0;

    if (!authorized(http_request, http_request_len)) {
        s_result_err = "authentification requise";
        s_failed = true;
    }
    if      (!strcmp(uri, "/config")) s_kind = POST_CONFIG;
    else if (!strcmp(uri, "/output")) s_kind = POST_OUTPUT;
    else if (!strcmp(uri, "/update")) s_kind = POST_UPDATE;
    else if (!strcmp(uri, "/reboot")) s_kind = POST_REBOOT;
    else return ERR_ARG;

    if (!s_failed && s_kind == POST_UPDATE && ota_begin((uint32_t)content_len)) {
        s_result_err = ota_error();
        s_failed = true;
    }
    s_conn = connection;
    *post_auto_wnd = 1;
    snprintf(response_uri, response_uri_len, "/result.json");
    return ERR_OK;
}

err_t httpd_post_receive_data(void *connection, struct pbuf *p)
{
    if (connection == s_conn && !s_failed) {
        if (s_kind == POST_UPDATE) {
            for (struct pbuf *q = p; q; q = q->next) {
                board_wdt_feed();
                if (ota_write(q->payload, q->len)) { s_failed = true; s_result_err = ota_error(); break; }
            }
        } else {
            u16_t n = p->tot_len;
            if (s_body_len + n >= sizeof s_body) { s_failed = true; s_result_err = "requête trop longue"; }
            else { pbuf_copy_partial(p, s_body + s_body_len, n, 0); s_body_len += n; s_body[s_body_len] = 0; }
        }
    }
    pbuf_free(p);
    return ERR_OK;
}

void httpd_post_finished(void *connection, char *response_uri, u16_t response_uri_len)
{
    if (connection != s_conn) return;
    if (!s_failed) {
        char v[8];
        switch (s_kind) {
        case POST_CONFIG:
            s_result_err = apply_config();
            break;
        case POST_OUTPUT:
            if (form_get(s_body, "n", v, sizeof v)) {
                unsigned n = (unsigned)atoi(v);
                char on[4] = "0";
                form_get(s_body, "on", on, sizeof on);
                if (n >= 1 && n <= BOARD_NUM_OUTPUTS) io_output_set(n - 1, atoi(on) != 0);
                else s_result_err = "sortie inconnue";
            }
            break;
        case POST_UPDATE:
            if (ota_finish()) s_result_err = ota_error();
            else ota_schedule_reboot(1500);
            break;
        case POST_REBOOT:
            ota_schedule_reboot(500);
            break;
        }
    } else if (s_kind == POST_UPDATE) {
        ota_abort();
    }
    snprintf(response_uri, response_uri_len, "/result.json");
    s_conn = NULL;
}

/* ---------------- fichiers ---------------- */

static int status_json(void)
{
    const uint8_t *m = net_mac();
    const wn_config_t *c = &g_config;
    char ip[16], nm[16], gw[16], dns[16];
    ip4_addr_t a;
    a.addr = c->ip;      strcpy(ip,  c->ip      ? ip4addr_ntoa(&a) : "");
    a.addr = c->netmask; strcpy(nm,  c->netmask ? ip4addr_ntoa(&a) : "");
    a.addr = c->gateway; strcpy(gw,  c->gateway ? ip4addr_ntoa(&a) : "");
    a.addr = c->dns;     strcpy(dns, c->dns     ? ip4addr_ntoa(&a) : "");

    char link[24];
    if (eth_hw_link_up()) snprintf(link, sizeof link, "%u Mbit/s %s", eth_hw_link_speed(), eth_hw_full_duplex() ? "FD" : "HD");
    else strcpy(link, "déconnecté");

    int n = snprintf(s_json, sizeof s_json,
        "{\"id\":\"%s\",\"version\":\"%s\",\"board\":\"%s\",\"trial\":%s,\"rolled_back\":%s,"
        "\"mac\":\"%02x:%02x:%02x:%02x:%02x:%02x\",\"mac_src\":\"%s\",\"ip\":\"%s\",\"link\":\"%s\","
        "\"mqtt\":%s,\"uptime\":%lu,\"time\":%lu,",
        net_device_id(), WIRENODE_VERSION, BOARD_NAME, ota_is_trial() ? "true" : "false",
        ota_rolled_back() ? "true" : "false", m[0], m[1], m[2], m[3], m[4], m[5],
        net_mac_from_eeprom() ? "EEPROM" : "UID", ip4addr_ntoa(netif_ip4_addr(&g_netif)), link,
        mqtt_ha_connected() ? "true" : "false", (unsigned long)(board_millis() / 1000),
        (unsigned long)net_time());

    n += snprintf(s_json + n, sizeof s_json - n, "\"inputs\":[");
    for (unsigned i = 0; i < BOARD_NUM_INPUTS; i++)
        n += snprintf(s_json + n, sizeof s_json - n, "%s%d", i ? "," : "", io_input(i));
    n += snprintf(s_json + n, sizeof s_json - n, "],\"counters\":[");
    for (unsigned i = 0; i < BOARD_NUM_INPUTS; i++)
        n += snprintf(s_json + n, sizeof s_json - n, "%s%lu", i ? "," : "", (unsigned long)io_counter(i));
    n += snprintf(s_json + n, sizeof s_json - n, "],\"outputs\":[");
    for (unsigned i = 0; i < BOARD_NUM_OUTPUTS; i++)
        n += snprintf(s_json + n, sizeof s_json - n, "%s%d", i ? "," : "", io_output_get(i));

    n += snprintf(s_json + n, sizeof s_json - n,
        "],\"cfg\":{\"hostname\":\"%s\",\"dhcp\":%d,\"ip\":\"%s\",\"netmask\":\"%s\",\"gateway\":\"%s\","
        "\"dns\":\"%s\",\"mqtt_enabled\":%d,\"mqtt_host\":\"%s\",\"mqtt_port\":%u,\"mqtt_user\":\"%s\","
        "\"discovery_prefix\":\"%s\",\"web_pass_set\":%d}}",
        c->hostname, c->dhcp, ip, nm, gw, dns, c->mqtt_enabled, c->mqtt_host, c->mqtt_port,
        c->mqtt_user, c->discovery_prefix, c->web_pass[0] != 0);
    return n < (int)sizeof s_json ? n : (int)sizeof s_json - 1;
}

int fs_open_custom(struct fs_file *file, const char *name)
{
    memset(file, 0, sizeof *file);
    if (!strcmp(name, "/index.html")) {
        file->data = WEB_INDEX_HTML;
        file->len = sizeof WEB_INDEX_HTML - 1;
    } else if (!strcmp(name, "/status.json")) {
        file->len = status_json();
        file->data = s_json;
    } else if (!strcmp(name, "/result.json")) {
        if (s_result_err) file->len = snprintf(s_json, sizeof s_json, "{\"ok\":false,\"error\":\"%s\"}", s_result_err);
        else              file->len = snprintf(s_json, sizeof s_json, "{\"ok\":true}");
        file->data = s_json;
    } else {
        return 0;
    }
    file->index = file->len;
    file->flags = FS_FILE_FLAGS_HEADER_PERSISTENT;
    return 1;
}

void fs_close_custom(struct fs_file *file) { (void)file; }

void web_init(void)
{
    httpd_init();
}
