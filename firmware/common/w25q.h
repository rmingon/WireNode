#ifndef W25Q_H
#define W25Q_H
#include <stdint.h>
#include <stddef.h>
uint32_t w25q_jedec_id(void);                 /* 0xEF4015 pour W25Q16JV */
void     w25q_read(uint32_t addr, void *buf, size_t len);
void     w25q_write(uint32_t addr, const void *buf, size_t len);  /* zone effacée */
void     w25q_erase_sector(uint32_t addr);    /* 4 Ko */
void     w25q_erase_range(uint32_t addr, uint32_t len);
#endif
