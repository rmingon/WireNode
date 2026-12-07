#include "iflash.h"
#include "flash_layout.h"
#include "ch32v30x.h"

/*
 * Au-delà de 120 MHz, WCH impose une horloge d'accès flash ≤ 60 MHz pendant
 * l'effacement / la programmation (exemple EVT FLASH_Program, note b) :
 * SCKMOD = SYSCLK/2 par défaut donne 72 MHz à 144 MHz, on divise donc HCLK
 * par 2 le temps de l'opération (72 MHz → accès flash 36 MHz), puis on
 * restaure. Les périphériques sont ralentis d'autant pendant ce temps :
 * pas de console ni de SPI pendant l'appel.
 */
static uint32_t slow_down(void)
{
    uint32_t cfgr = RCC->CFGR0;
    if (SystemCoreClock > 120000000u) RCC_HCLKConfig(RCC_SYSCLK_Div2);
    return cfgr;
}

static void restore(uint32_t cfgr)
{
    RCC->CFGR0 = cfgr;
}

int iflash_erase(uint32_t offset, uint32_t len)
{
    len = (len + IFLASH_PAGE - 1u) & ~(IFLASH_PAGE - 1u);
    uint32_t c = slow_down();
    FLASH_Status st = FLASH_ROM_ERASE(IFLASH_BASE + offset, len);
    restore(c);
    return st == FLASH_COMPLETE ? 0 : -1;
}

int iflash_write_page(uint32_t offset, const uint32_t page[64])
{
    uint32_t c = slow_down();
    FLASH_Status st = FLASH_ROM_WRITE(IFLASH_BASE + offset, (uint32_t *)page, IFLASH_PAGE);
    restore(c);
    return st == FLASH_COMPLETE ? 0 : -1;
}
