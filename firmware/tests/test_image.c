/* Test hôte : l'en-tête produit par mkimage.py est accepté par image_header_valid(). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "image.h"
#include "crc32.h"

int main(int argc, char **argv)
{
    if (argc != 2) { fprintf(stderr, "usage: %s image.wnimg\n", argv[0]); return 2; }
    FILE *f = fopen(argv[1], "rb");
    if (!f) { perror(argv[1]); return 2; }
    static unsigned char buf[300 * 1024];
    size_t n = fread(buf, 1, sizeof buf, f);
    fclose(f);
    image_header_t h;
    memcpy(&h, buf, sizeof h);
    if (!image_header_valid(&h))                       { puts("FAIL en-tête"); return 1; }
    if (h.size + sizeof h != n)                        { puts("FAIL taille"); return 1; }
    if (crc32_update(0, buf + sizeof h, h.size) != h.crc32) { puts("FAIL crc"); return 1; }
    buf[sizeof h + 10] ^= 1;
    if (crc32_update(0, buf + sizeof h, h.size) == h.crc32) { puts("FAIL crc non sensible"); return 1; }
    printf("OK %s, %u octets\n", h.version, (unsigned)h.size);
    return 0;
}
