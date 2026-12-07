/* Pilote minimal W25Qxx (SPI mode 0, commandes standard 1 bit). */
#include "w25q.h"
#include "board.h"

#define CMD_WREN   0x06
#define CMD_RDSR1  0x05
#define CMD_READ   0x03
#define CMD_PP     0x02
#define CMD_SE     0x20
#define CMD_BE64   0xD8
#define CMD_JEDEC  0x9F
#define CMD_RELPD  0xAB

static void cmd_addr(uint8_t cmd, uint32_t a)
{
    board_xflash_xfer(cmd);
    board_xflash_xfer((uint8_t)(a >> 16));
    board_xflash_xfer((uint8_t)(a >> 8));
    board_xflash_xfer((uint8_t)a);
}

static void wait_ready(void)
{
    board_xflash_select(true);
    board_xflash_xfer(CMD_RDSR1);
    while (board_xflash_xfer(0xFF) & 0x01) { board_wdt_feed(); }
    board_xflash_select(false);
}

static void write_enable(void)
{
    board_xflash_select(true);
    board_xflash_xfer(CMD_WREN);
    board_xflash_select(false);
}

uint32_t w25q_jedec_id(void)
{
    board_xflash_select(true);
    board_xflash_xfer(CMD_RELPD);
    board_xflash_select(false);
    board_xflash_select(true);
    board_xflash_xfer(CMD_JEDEC);
    uint32_t id = (uint32_t)board_xflash_xfer(0xFF) << 16;
    id |= (uint32_t)board_xflash_xfer(0xFF) << 8;
    id |= board_xflash_xfer(0xFF);
    board_xflash_select(false);
    return id;
}

void w25q_read(uint32_t addr, void *buf, size_t len)
{
    uint8_t *p = buf;
    board_xflash_select(true);
    cmd_addr(CMD_READ, addr);
    while (len--) *p++ = board_xflash_xfer(0xFF);
    board_xflash_select(false);
}

void w25q_write(uint32_t addr, const void *buf, size_t len)
{
    const uint8_t *p = buf;
    while (len) {
        size_t chunk = 256u - (addr & 0xFFu);
        if (chunk > len) chunk = len;
        write_enable();
        board_xflash_select(true);
        cmd_addr(CMD_PP, addr);
        for (size_t i = 0; i < chunk; i++) board_xflash_xfer(p[i]);
        board_xflash_select(false);
        wait_ready();
        addr += chunk; p += chunk; len -= chunk;
    }
}

void w25q_erase_sector(uint32_t addr)
{
    write_enable();
    board_xflash_select(true);
    cmd_addr(CMD_SE, addr & ~0xFFFu);
    board_xflash_select(false);
    wait_ready();
}

void w25q_erase_range(uint32_t addr, uint32_t len)
{
    uint32_t end = addr + len;
    addr &= ~0xFFFu;
    while (addr < end) {
        if ((addr & 0xFFFFu) == 0 && end - addr >= 0x10000u) {
            write_enable();
            board_xflash_select(true);
            cmd_addr(CMD_BE64, addr);
            board_xflash_select(false);
            wait_ready();
            addr += 0x10000u;
        } else {
            w25q_erase_sector(addr);
            addr += 0x1000u;
        }
    }
}
