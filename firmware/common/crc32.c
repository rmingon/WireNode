#include "crc32.h"
#include "image.h"
#include "flash_layout.h"

/* Version sans table (4 bits) : compacte, suffisante pour le bootloader. */
uint32_t crc32_update(uint32_t crc, const void *data, size_t len)
{
    static const uint32_t t[16] = {
        0x00000000, 0x1DB71064, 0x3B6E20C8, 0x26D930AC, 0x76DC4190, 0x6B6B51F4,
        0x4DB26158, 0x5005713C, 0xEDB88320, 0xF00F9344, 0xD6D6A3E8, 0xCB61B38C,
        0x9B64C2B0, 0x86D3D2D4, 0xA00AE278, 0xBDBDF21C };
    const uint8_t *p = data;
    crc = ~crc;
    while (len--) {
        crc ^= *p++;
        crc = (crc >> 4) ^ t[crc & 15];
        crc = (crc >> 4) ^ t[crc & 15];
    }
    return ~crc;
}

int image_header_valid(const image_header_t *h)
{
    return h->magic == IMAGE_MAGIC
        && h->hdr_version == IMAGE_HDR_VERSION
        && h->hw_id == IMAGE_HW_WIRENODE1
        && h->load_addr == APP_OFFSET
        && h->size > 0 && h->size <= APP_MAX_SIZE
        && h->hdr_crc32 == crc32_update(0, h, offsetof(image_header_t, hdr_crc32));
}
