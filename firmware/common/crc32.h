#ifndef CRC32_H
#define CRC32_H
#include <stdint.h>
#include <stddef.h>
/* CRC-32 IEEE 802.3 (zlib). crc32_update(0, ...) pour démarrer. */
uint32_t crc32_update(uint32_t crc, const void *data, size_t len);
#endif
