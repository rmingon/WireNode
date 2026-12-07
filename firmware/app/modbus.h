/* Modbus RTU maître sur RS485 — STUB v1 (interface figée, implémentation à venir). */
#ifndef MODBUS_H
#define MODBUS_H
#include <stdint.h>

typedef void (*modbus_cb_t)(int status, const uint16_t *regs, uint16_t count, void *arg);

void modbus_init(uint32_t baud);
void modbus_poll(void);
/* Lecture de registres (FC03/FC04). Retourne 0 si la requête est acceptée. */
int  modbus_read_registers(uint8_t slave, uint8_t fc, uint16_t addr, uint16_t count,
                           modbus_cb_t cb, void *arg);
/* Écriture d'un registre (FC06). */
int  modbus_write_register(uint8_t slave, uint16_t addr, uint16_t value, modbus_cb_t cb, void *arg);
uint16_t modbus_crc16(const uint8_t *buf, uint16_t len);
#endif
