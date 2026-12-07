/*
 * En-tête des images OTA (.wnimg = en-tête 64 o + binaire application).
 * Produit par scripts/mkimage.py, vérifié par l'application à la réception
 * puis par le bootloader avant installation.
 */
#ifndef IMAGE_H
#define IMAGE_H
#include <stdint.h>

#define IMAGE_MAGIC        0x474D4E57u   /* "WNMG" */
#define IMAGE_HDR_VERSION  1u
#define IMAGE_HW_WIRENODE1 0x0001u

typedef struct __attribute__((packed)) {
    uint32_t magic;         /* IMAGE_MAGIC */
    uint16_t hdr_version;   /* IMAGE_HDR_VERSION */
    uint16_t hw_id;         /* IMAGE_HW_* : refuse une image d'un autre matériel */
    uint32_t size;          /* taille du binaire (sans l'en-tête) */
    uint32_t crc32;         /* CRC-32 IEEE du binaire */
    uint32_t load_addr;     /* APP_OFFSET attendu */
    char     version[24];   /* "1.0.0+g1234abc", terminé par 0 */
    uint8_t  reserved[16];
    uint32_t hdr_crc32;     /* CRC-32 des 60 octets précédents */
} image_header_t;

_Static_assert(sizeof(image_header_t) == 64, "image_header_t doit faire 64 octets");

int image_header_valid(const image_header_t *h);

#endif
