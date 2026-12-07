#include "iflash.h"
#include "flash_layout.h"
#include "ch32v30x.h"

int iflash_erase(uint32_t offset, uint32_t len)
{
    len = (len + IFLASH_PAGE - 1u) & ~(IFLASH_PAGE - 1u);
    return FLASH_ROM_ERASE(IFLASH_BASE + offset, len) == FLASH_COMPLETE ? 0 : -1;
}

int iflash_write_page(uint32_t offset, const uint32_t page[64])
{
    return FLASH_ROM_WRITE(IFLASH_BASE + offset, (uint32_t *)page, IFLASH_PAGE) == FLASH_COMPLETE ? 0 : -1;
}
