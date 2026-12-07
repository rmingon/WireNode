/* Configuration persistante (flash SPI, double copie A/B + CRC). */
#ifndef CONFIG_H
#define CONFIG_H
#include <stdint.h>
#include <stdbool.h>

#define CONFIG_MAGIC    0x4746434Eu   /* "NCFG" */
#define CONFIG_VERSION  1u

typedef struct {
    uint32_t magic;
    uint32_t version;
    uint32_t seq;
    /* réseau */
    char     hostname[32];            /* vide = wirenode-xxxxxx */
    uint8_t  dhcp;
    uint8_t  _pad0[3];
    uint32_t ip, netmask, gateway, dns;   /* ordre réseau, si dhcp == 0 */
    /* MQTT */
    uint8_t  mqtt_enabled;
    uint8_t  _pad1;
    uint16_t mqtt_port;
    char     mqtt_host[64];
    char     mqtt_user[32];
    char     mqtt_pass[64];
    char     discovery_prefix[32];    /* "homeassistant" */
    /* Web */
    char     web_pass[32];            /* vide = pas de mot de passe */
    /* Modbus (stub v1) */
    uint32_t modbus_baud;
    uint32_t crc32;
} wn_config_t;

extern wn_config_t g_config;

void config_load(void);
int  config_save(void);
void config_defaults(wn_config_t *c);
/* Appui long sur le bouton : DHCP, nom d'hôte et mot de passe web par défaut.
 * Les paramètres MQTT sont conservés. */
void config_reset_network(void);
#endif
