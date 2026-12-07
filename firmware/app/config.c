#include <string.h>
#include <stddef.h>
#include <stdio.h>
#include "config.h"
#include "crc32.h"
#include "w25q.h"
#include "flash_layout.h"

wn_config_t g_config;
static uint32_t s_last_addr = XF_CONFIG_B;

void config_defaults(wn_config_t *c)
{
    memset(c, 0, sizeof *c);
    c->magic = CONFIG_MAGIC;
    c->version = CONFIG_VERSION;
    c->dhcp = 1;
    c->mqtt_enabled = 1;
    c->mqtt_port = 1883;
    strcpy(c->mqtt_host, "homeassistant.local");
    strcpy(c->discovery_prefix, "homeassistant");
    c->modbus_baud = 9600;
}

static int read_copy(uint32_t addr, wn_config_t *c)
{
    w25q_read(addr, c, sizeof *c);
    return c->magic == CONFIG_MAGIC && c->version == CONFIG_VERSION
        && c->crc32 == crc32_update(0, c, offsetof(wn_config_t, crc32));
}

void config_load(void)
{
    static wn_config_t a, b;
    int va = read_copy(XF_CONFIG_A, &a);
    int vb = read_copy(XF_CONFIG_B, &b);
    if (va && (!vb || (int32_t)(a.seq - b.seq) > 0)) { g_config = a; s_last_addr = XF_CONFIG_A; }
    else if (vb)                                     { g_config = b; s_last_addr = XF_CONFIG_B; }
    else {
        printf("config: aucune configuration valide, valeurs par défaut\n");
        config_defaults(&g_config);
    }
    /* chaînes toujours terminées */
    g_config.hostname[sizeof g_config.hostname - 1] = 0;
    g_config.mqtt_host[sizeof g_config.mqtt_host - 1] = 0;
    g_config.mqtt_user[sizeof g_config.mqtt_user - 1] = 0;
    g_config.mqtt_pass[sizeof g_config.mqtt_pass - 1] = 0;
    g_config.discovery_prefix[sizeof g_config.discovery_prefix - 1] = 0;
    g_config.web_pass[sizeof g_config.web_pass - 1] = 0;
}

int config_save(void)
{
    uint32_t addr = (s_last_addr == XF_CONFIG_A) ? XF_CONFIG_B : XF_CONFIG_A;
    g_config.magic = CONFIG_MAGIC;
    g_config.version = CONFIG_VERSION;
    g_config.seq++;
    g_config.crc32 = crc32_update(0, &g_config, offsetof(wn_config_t, crc32));
    w25q_erase_sector(addr);
    w25q_write(addr, &g_config, sizeof g_config);
    static wn_config_t check;
    if (!read_copy(addr, &check)) return -1;
    s_last_addr = addr;
    return 0;
}

void config_reset_network(void)
{
    g_config.dhcp = 1;
    g_config.ip = g_config.netmask = g_config.gateway = g_config.dns = 0;
    g_config.hostname[0] = 0;
    g_config.web_pass[0] = 0;
    config_save();
}
