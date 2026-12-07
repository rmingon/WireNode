/* Réception OTA (côté application) et confirmation de l'image en essai. */
#ifndef OTA_H
#define OTA_H
#include <stdint.h>
#include <stdbool.h>

int  ota_begin(uint32_t total_len);            /* efface le slot staging */
int  ota_write(const uint8_t *data, uint32_t len);
int  ota_finish(void);                          /* vérifie et arme le bootloader */
void ota_abort(void);
const char *ota_error(void);

void ota_init(void);                            /* lit l'état du bootloader */
void ota_poll(bool healthy);                    /* confirme après 60 s « sain » */
bool ota_is_trial(void);
bool ota_rolled_back(void);
void ota_schedule_reboot(uint32_t delay_ms);
#endif
