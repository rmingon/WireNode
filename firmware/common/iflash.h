#ifndef IFLASH_H
#define IFLASH_H
#include <stdint.h>
/* Accès à la flash interne (offsets relatifs à 0, alignés sur 256 o). */
int  iflash_erase(uint32_t offset, uint32_t len);
int  iflash_write_page(uint32_t offset, const uint32_t page[64]);  /* 256 o */
static inline const uint8_t *iflash_ptr(uint32_t offset) { return (const uint8_t *)(uintptr_t)offset; }
#endif
