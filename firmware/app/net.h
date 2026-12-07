#ifndef NET_H
#define NET_H
#include <stdint.h>
#include <stdbool.h>
#include "lwip/netif.h"

extern struct netif g_netif;

void        net_init(void);
void        net_poll(void);
bool        net_ready(void);           /* lien + adresse IP */
const char *net_device_id(void);       /* "wirenode-a1b2c3" */
const char *net_hostname(void);
const uint8_t *net_mac(void);
bool        net_mac_from_eeprom(void);
uint32_t    net_time(void);            /* epoch UTC (0 si NTP pas encore synchro) */
#endif
