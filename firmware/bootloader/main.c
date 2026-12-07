/*
 * Bootloader WireNode (16 Ko, flash interne 0x0000-0x3FFF).
 *
 * Rôle : installer une image OTA reçue par l'application dans la flash SPI,
 * avec sauvegarde de l'image courante et retour arrière automatique si la
 * nouvelle image n'est pas confirmée après BOOTCTL_MAX_TRIALS démarrages.
 * Voir common/bootctl.h pour la machine d'états.
 *
 * Volontairement minimal : pas de réseau, pas de printf.
 */
#include <string.h>
#include <stddef.h>
#include "board.h"
#include "bootctl.h"
#include "crc32.h"
#include "flash_layout.h"
#include "iflash.h"
#include "image.h"
#include "w25q.h"

static uint32_t s_page[IFLASH_PAGE / 4];

static void puts_(const char *s) { while (*s) board_console_putc(*s++); }

static void puthex(uint32_t v)
{
    static const char h[] = "0123456789abcdef";
    for (int i = 28; i >= 0; i -= 4) board_console_putc(h[(v >> i) & 15]);
}

static void log_(const char *s) { puts_("[boot] "); puts_(s); puts_("\r\n"); }

static uint32_t crc_xflash(uint32_t addr, uint32_t len)
{
    uint8_t buf[256];
    uint32_t crc = 0;
    while (len) {
        uint32_t n = len > sizeof buf ? sizeof buf : len;
        w25q_read(addr, buf, n);
        crc = crc32_update(crc, buf, n);
        addr += n; len -= n;
    }
    return crc;
}

static int internal_matches(const image_header_t *h)
{
    return image_header_valid(h) && crc32_update(0, iflash_ptr(APP_OFFSET), h->size) == h->crc32;
}

/* Image flashée en usine par SWD : pas d'en-tête connu. On en fabrique un
 * couvrant toute la zone application pour pouvoir la sauvegarder (et donc
 * revenir en arrière dès la toute première mise à jour OTA). */
static void synth_header(image_header_t *h)
{
    memset(h, 0, sizeof *h);
    h->magic = IMAGE_MAGIC;
    h->hdr_version = IMAGE_HDR_VERSION;
    h->hw_id = IMAGE_HW_WIRENODE1;
    h->size = APP_MAX_SIZE;
    h->load_addr = APP_OFFSET;
    h->crc32 = crc32_update(0, iflash_ptr(APP_OFFSET), APP_MAX_SIZE);
    memcpy(h->version, "factory", 8);
    h->hdr_crc32 = crc32_update(0, h, offsetof(image_header_t, hdr_crc32));
}

static int slot_valid(uint32_t slot, const image_header_t *expect)
{
    image_header_t h;
    w25q_read(slot, &h, sizeof h);
    if (!image_header_valid(&h)) return 0;
    if (expect && memcmp(&h, expect, sizeof h) != 0) return 0;
    return crc_xflash(slot + sizeof h, h.size) == h.crc32;
}

/* Copie le binaire d'un slot externe vers la flash interne et vérifie. */
static int install_from_slot(uint32_t slot, const image_header_t *h)
{
    if (iflash_erase(APP_OFFSET, h->size)) return -1;
    for (uint32_t off = 0; off < h->size; off += IFLASH_PAGE) {
        uint32_t n = h->size - off;
        if (n > IFLASH_PAGE) n = IFLASH_PAGE;
        memset(s_page, 0xFF, sizeof s_page);
        w25q_read(slot + sizeof *h + off, s_page, n);
        if (iflash_write_page(APP_OFFSET + off, s_page)) return -1;
    }
    return internal_matches(h) ? 0 : -1;
}

/* Sauvegarde l'image interne courante dans XF_SLOT_BACKUP. */
static int backup_internal(const image_header_t *h)
{
    w25q_erase_range(XF_SLOT_BACKUP, sizeof *h + h->size);
    w25q_write(XF_SLOT_BACKUP, h, sizeof *h);
    w25q_write(XF_SLOT_BACKUP + sizeof *h, iflash_ptr(APP_OFFSET), h->size);
    return slot_valid(XF_SLOT_BACKUP, h) ? 0 : -1;
}

static int rollback(bootctl_t *bc)
{
    if (!image_header_valid(&bc->backup) || !slot_valid(XF_SLOT_BACKUP, &bc->backup)) {
        log_("rollback impossible : pas de sauvegarde valide");
        return -1;
    }
    log_("rollback vers l'image sauvegardee");
    if (install_from_slot(XF_SLOT_BACKUP, &bc->backup)) return -1;
    bc->installed = bc->backup;
    bc->state = BOOT_CONFIRMED;
    bc->trials = 0;
    bc->flags |= BOOTF_ROLLED_BACK;
    return bootctl_save(bc);
}

static void process(bootctl_t *bc)
{
    switch (bc->state) {
    case BOOT_PENDING:
        log_("image en attente : verification");
        if (!slot_valid(XF_SLOT_STAGING, &bc->staged)) {
            log_("image staging invalide, abandon");
            bc->state = BOOT_CONFIRMED;
            bc->flags |= BOOTF_INSTALL_FAIL;
            bootctl_save(bc);
            return;
        }
        if (!internal_matches(&bc->installed)) synth_header(&bc->installed);
        log_("sauvegarde de l'image courante");
        if (backup_internal(&bc->installed) == 0) bc->backup = bc->installed;
        else memset(&bc->backup, 0, sizeof bc->backup);
        bc->state = BOOT_COPYING;
        bootctl_save(bc);
        /* fallthrough */
    case BOOT_COPYING:
        log_("installation");
        for (int attempt = 0; attempt < 3; attempt++) {
            board_wdt_feed();
            if (install_from_slot(XF_SLOT_STAGING, &bc->staged) == 0) {
                bc->installed = bc->staged;
                bc->state = BOOT_TRIAL;
                bc->trials = 0;
                bootctl_save(bc);
                log_("installee, demarrage en essai");
                return;
            }
        }
        log_("echec d'installation");
        bc->flags |= BOOTF_INSTALL_FAIL;
        if (rollback(bc)) { bc->state = BOOT_CONFIRMED; bootctl_save(bc); }
        return;

    case BOOT_TRIAL:
        bc->trials++;
        puts_("[boot] essai "); puthex(bc->trials); puts_("\r\n");
        if (bc->trials > BOOTCTL_MAX_TRIALS) {
            log_("image non confirmee");
            if (rollback(bc)) { bc->state = BOOT_CONFIRMED; bootctl_save(bc); }
        } else {
            bootctl_save(bc);
        }
        return;

    default:
        return;
    }
}

static int app_present(void)
{
    uint32_t first = *(const uint32_t *)iflash_ptr(APP_OFFSET);
    return first != 0xFFFFFFFFu && first != 0u;
}

static void jump_to_app(void) __attribute__((noreturn));
static void jump_to_app(void)
{
    __disable_irq();
    SysTick->CTLR = 0;
    SysTick->SR = 0;
    NVIC_DisableIRQ(SysTick_IRQn);
    USART_Cmd(BOARD_CONSOLE_USART, DISABLE);
    SPI_Cmd(BOARD_XFLASH_SPI, DISABLE);
    ((void (*)(void))(uintptr_t)APP_EXEC_ADDR)();
    for (;;) { }
}

int main(void)
{
    bootctl_t bc;

    board_init_minimal();
    log_("WireNode bootloader " WIRENODE_VERSION);

    /* Le watchdog couvre aussi l'application : un blocage pendant l'essai
     * provoque un redémarrage, compté comme un essai raté. */
    board_wdt_start();

    uint32_t id = w25q_jedec_id();
    if (id == 0 || id == 0xFFFFFFu) {
        puts_("[boot] flash SPI absente, id="); puthex(id); puts_("\r\n");
    } else {
        if (!bootctl_load(&bc)) {
            log_("bloc de controle initialise");
            bootctl_save(&bc);
        }
        process(&bc);
        if (bc.state == BOOT_CONFIRMED && image_header_valid(&bc.installed) &&
            !internal_matches(&bc.installed)) {
            /* Reflashée par SWD (développement) : on l'adopte telle quelle. */
            log_("application modifiee hors OTA, adoptee");
            memset(&bc.installed, 0, sizeof bc.installed);
            bootctl_save(&bc);
        }
        if (!app_present()) {
            log_("aucune application interne");
            rollback(&bc);
        }
    }

    if (!app_present()) {
        log_("aucune application : attente (flasher via SWD ou bootloader ISP WCH)");
        for (;;) { board_wdt_feed(); }
    }
    jump_to_app();
}
