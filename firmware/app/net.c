/*
 * Réseau : adresse MAC (EEPROM EUI-48), netif lwIP, DHCP ou IP fixe,
 * mDNS (<nom>.local + service _http._tcp), SNTP.
 */
#include <string.h>
#include <stdio.h>
#include "lwip/init.h"
#include "lwip/dhcp.h"
#include "lwip/dns.h"
#include "lwip/timeouts.h"
#include "lwip/apps/mdns.h"
#include "lwip/apps/sntp.h"
#include "netif/ethernet.h"
#include "net.h"
#include "ethernetif.h"
#include "config.h"
#include "board.h"

struct netif g_netif;
static uint8_t  s_mac[6];
static bool     s_mac_eeprom;
static char     s_id[20];
static char     s_hostname[32];
static uint32_t s_epoch, s_epoch_ms;

/* 24AA02E48 : EUI-48 en lecture seule aux adresses 0xFA..0xFF */
static void mac_load(void)
{
    if (board_i2c_read(BOARD_EEPROM_ADDR, 0xFA, s_mac, 6) == 0 &&
        !(s_mac[0] & 0x01) && (s_mac[0] | s_mac[1] | s_mac[2]) != 0) {
        s_mac_eeprom = true;
        return;
    }
    /* Repli : adresse administrée localement dérivée de l'UID du MCU */
    uint8_t uid[12];
    board_uid(uid);
    s_mac[0] = 0x02;
    s_mac[1] = uid[0] ^ uid[6];
    s_mac[2] = uid[1] ^ uid[7];
    s_mac[3] = uid[2] ^ uid[8] ^ uid[5];
    s_mac[4] = uid[3] ^ uid[9];
    s_mac[5] = uid[4] ^ uid[10] ^ uid[11];
    printf("net: EEPROM MAC illisible, adresse locale dérivée de l'UID\n");
}

static void mdns_report(struct mdns_service *service, void *txt_userdata)
{
    mdns_resp_add_service_txtitem(service, "path=/", 6);
    mdns_resp_add_service_txtitem(service, "fw=" WIRENODE_VERSION, (u8_t)strlen("fw=" WIRENODE_VERSION));
}

static void netif_status(struct netif *n)
{
    if (!ip4_addr_isany_val(*netif_ip4_addr(n))) {
        printf("net: IP %s\n", ip4addr_ntoa(netif_ip4_addr(n)));
        mdns_resp_announce(n);
    }
}

static void netif_link(struct netif *n)
{
    board_led(LED_NET, netif_is_link_up(n));
    if (netif_is_link_up(n) && g_config.dhcp) dhcp_network_changed_link_up(n);
}

void wn_time_set(unsigned long sec)
{
    s_epoch = (uint32_t)sec;
    s_epoch_ms = board_millis();
}

uint32_t net_time(void)
{
    return s_epoch ? s_epoch + (board_millis() - s_epoch_ms) / 1000u : 0;
}

void net_init(void)
{
    ip4_addr_t ip, mask, gw;

    mac_load();
    snprintf(s_id, sizeof s_id, "wirenode-%02x%02x%02x", s_mac[3], s_mac[4], s_mac[5]);
    strncpy(s_hostname, g_config.hostname[0] ? g_config.hostname : s_id, sizeof s_hostname - 1);
    printf("net: MAC %02x:%02x:%02x:%02x:%02x:%02x (%s), hôte %s\n",
           s_mac[0], s_mac[1], s_mac[2], s_mac[3], s_mac[4], s_mac[5],
           s_mac_eeprom ? "EEPROM" : "UID", s_hostname);

    lwip_init();

    if (g_config.dhcp) {
        ip4_addr_set_zero(&ip); ip4_addr_set_zero(&mask); ip4_addr_set_zero(&gw);
    } else {
        ip.addr = g_config.ip; mask.addr = g_config.netmask; gw.addr = g_config.gateway;
    }
    memcpy(g_netif.hwaddr, s_mac, 6);
    netif_add(&g_netif, &ip, &mask, &gw, NULL, ethernetif_init, ethernet_input);
    netif_set_hostname(&g_netif, s_hostname);
    netif_set_default(&g_netif);
    netif_set_status_callback(&g_netif, netif_status);
    netif_set_link_callback(&g_netif, netif_link);
    netif_set_up(&g_netif);

    if (!g_config.dhcp && g_config.dns) {
        ip_addr_t d; ip_addr_set_ip4_u32(&d, g_config.dns);
        dns_setserver(0, &d);
    }
    if (g_config.dhcp) dhcp_start(&g_netif);

    mdns_resp_init();
    mdns_resp_add_netif(&g_netif, s_hostname);
    mdns_resp_add_service(&g_netif, s_hostname, "_http", DNSSD_PROTO_TCP, 80, mdns_report, NULL);

    sntp_setoperatingmode(SNTP_OPMODE_POLL);
    sntp_servermode_dhcp(1);
    sntp_setservername(1, "pool.ntp.org");
    sntp_init();
}

void net_poll(void)
{
    ethernetif_poll(&g_netif);
    sys_check_timeouts();
}

bool net_ready(void)
{
    return netif_is_link_up(&g_netif) && !ip4_addr_isany_val(*netif_ip4_addr(&g_netif));
}

const char    *net_device_id(void)     { return s_id; }
const char    *net_hostname(void)      { return s_hostname; }
const uint8_t *net_mac(void)           { return s_mac; }
bool           net_mac_from_eeprom(void) { return s_mac_eeprom; }
