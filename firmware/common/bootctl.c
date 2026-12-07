#include <string.h>
#include <stddef.h>
#include "bootctl.h"
#include "crc32.h"
#include "w25q.h"
#include "flash_layout.h"

static int read_copy(uint32_t addr, bootctl_t *bc)
{
    w25q_read(addr, bc, sizeof(*bc));
    return bc->magic == BOOTCTL_MAGIC
        && bc->crc32 == crc32_update(0, bc, offsetof(bootctl_t, crc32));
}

static uint32_t s_last_addr = XF_BOOTCTL_B;

int bootctl_load(bootctl_t *bc)
{
    bootctl_t a, b;
    int va = read_copy(XF_BOOTCTL_A, &a);
    int vb = read_copy(XF_BOOTCTL_B, &b);

    if (va && (!vb || (int32_t)(a.seq - b.seq) > 0)) {
        *bc = a; s_last_addr = XF_BOOTCTL_A; return 1;
    }
    if (vb) {
        *bc = b; s_last_addr = XF_BOOTCTL_B; return 1;
    }
    memset(bc, 0, sizeof(*bc));
    bc->magic = BOOTCTL_MAGIC;
    bc->state = BOOT_CONFIRMED;
    return 0;
}

int bootctl_save(bootctl_t *bc)
{
    uint32_t addr = (s_last_addr == XF_BOOTCTL_A) ? XF_BOOTCTL_B : XF_BOOTCTL_A;
    bootctl_t check;

    bc->magic = BOOTCTL_MAGIC;
    bc->seq++;
    bc->crc32 = crc32_update(0, bc, offsetof(bootctl_t, crc32));
    w25q_erase_sector(addr);
    w25q_write(addr, bc, sizeof(*bc));
    if (!read_copy(addr, &check) || check.seq != bc->seq)
        return -1;
    s_last_addr = addr;
    return 0;
}
