/*
 * Cartographie mémoire partagée bootloader / application.
 * Doit rester cohérente avec ld/memory.ld.
 */
#ifndef FLASH_LAYOUT_H
#define FLASH_LAYOUT_H

/* ---- Flash interne (adresses de programmation, alias 0x08000000) ---- */
#define IFLASH_BASE            0x08000000u
#define IFLASH_PAGE            256u            /* page « fast » */
#define BOOT_OFFSET            0x00000000u
#define BOOT_SIZE              (16u * 1024u)
#define APP_OFFSET             0x00004000u     /* = APP_ORIGIN du .ld */
#define APP_MAX_SIZE           (240u * 1024u)
#define APP_EXEC_ADDR          APP_OFFSET      /* adresse d'exécution (alias 0) */

/* ---- Flash SPI externe W25Q16 (2 Mo, secteurs 4 Ko) ---- */
#define XFLASH_SIZE            (2u * 1024u * 1024u)
#define XFLASH_SECTOR          4096u

#define XF_BOOTCTL_A           0x000000u       /* bloc de contrôle, copie A */
#define XF_BOOTCTL_B           0x001000u       /* bloc de contrôle, copie B */
#define XF_CONFIG_A            0x002000u       /* configuration, copie A */
#define XF_CONFIG_B            0x003000u       /* configuration, copie B */
#define XF_COUNTERS            0x004000u       /* compteurs d'impulsions (v1.x) */
#define XF_SLOT_STAGING        0x010000u       /* image reçue par OTA */
#define XF_SLOT_BACKUP         0x050000u       /* image précédente (rollback) */
#define XF_SLOT_SIZE           0x040000u       /* 256 Ko = en-tête + 240 Ko */
#define XF_FREE_BASE           0x090000u       /* assets web, journaux, v2 */

#endif
