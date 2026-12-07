/* Bus 1-Wire (DS18B20) — STUB v1. */
#ifndef ONEWIRE_H
#define ONEWIRE_H
#include <stdint.h>
#include <stdbool.h>
void onewire_init(void);
void onewire_poll(void);
bool onewire_reset(void);                 /* true si présence détectée */
int  onewire_sensor_count(void);
#endif
