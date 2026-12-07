#ifndef MQTT_HA_H
#define MQTT_HA_H
#include <stdbool.h>
void mqtt_ha_init(void);
void mqtt_ha_poll(void);
bool mqtt_ha_connected(void);
void mqtt_ha_restart(void);   /* après changement de configuration */
#endif
