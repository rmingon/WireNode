/*
 * OTA : l'image .wnimg (en-tête 64 o + binaire) est reçue en flux par HTTP
 * (POST /update) et écrite dans XF_SLOT_STAGING. Après vérification (en-tête,
 * taille, CRC relu depuis la flash), le bloc de contrôle passe en PENDING et
 * on redémarre : le bootloader sauvegarde l'image courante, installe la
 * nouvelle et la démarre en essai. L'application confirme (CONFIRMED) après
 * 60 s de fonctionnement sain (lien + IP, et MQTT connecté s'il est activé) ;
 * sinon le bootloader revient à l'image précédente.
 *
 * v1 : intégrité par CRC-32 seulement. Signature (Ed25519) à prévoir avant
 * la diffusion publique d'images.
 */
#include <string.h>
#include <stdio.h>
#include "ota.h"
#include "bootctl.h"
#include "crc32.h"
#include "flash_layout.h"
#include "w25q.h"
#include "board.h"

static image_header_t s_hdr;
static uint32_t s_total, s_received, s_crc;
static bool     s_active;
static const char *s_err = "";
static bootctl_t s_bc;
static bool     s_trial, s_rolled_back;
static uint32_t s_healthy_since;
static uint32_t s_reboot_at;

const char *ota_error(void) { return s_err; }
bool ota_is_trial(void)      { return s_trial; }
bool ota_rolled_back(void)   { return s_rolled_back; }

static int fail(const char *e) { s_err = e; s_active = false; printf("ota: %s\n", e); return -1; }

int ota_begin(uint32_t total_len)
{
    s_err = "";
    if (total_len <= sizeof(image_header_t) || total_len > XF_SLOT_SIZE)
        return fail("taille invalide");
    printf("ota: réception de %lu octets\n", (unsigned long)total_len);
    w25q_erase_range(XF_SLOT_STAGING, total_len);
    s_total = total_len;
    s_received = 0;
    s_crc = 0;
    s_active = true;
    return 0;
}

int ota_write(const uint8_t *data, uint32_t len)
{
    if (!s_active) return -1;
    if (s_received + len > s_total) return fail("données en trop");

    /* L'en-tête est accumulé puis validé avant d'écrire le reste */
    if (s_received < sizeof s_hdr) {
        uint32_t n = sizeof s_hdr - s_received;
        if (n > len) n = len;
        memcpy((uint8_t *)&s_hdr + s_received, data, n);
        if (s_received + n == sizeof s_hdr) {
            if (!image_header_valid(&s_hdr))          return fail("en-tête invalide");
            if (s_hdr.size + sizeof s_hdr != s_total) return fail("taille incohérente");
        }
    }
    w25q_write(XF_SLOT_STAGING + s_received, data, len);
    if (s_received + len > sizeof s_hdr) {
        uint32_t skip = s_received < sizeof s_hdr ? sizeof s_hdr - s_received : 0;
        s_crc = crc32_update(s_crc, data + skip, len - skip);
    }
    s_received += len;
    return 0;
}

int ota_finish(void)
{
    if (!s_active) return -1;
    s_active = false;
    if (s_received != s_total) return fail("transfert incomplet");
    if (s_crc != s_hdr.crc32)  return fail("CRC invalide");

    /* Relecture complète depuis la flash */
    uint8_t buf[256];
    uint32_t crc = 0;
    for (uint32_t off = 0; off < s_hdr.size; off += sizeof buf) {
        uint32_t n = s_hdr.size - off < sizeof buf ? s_hdr.size - off : sizeof buf;
        w25q_read(XF_SLOT_STAGING + sizeof s_hdr + off, buf, n);
        crc = crc32_update(crc, buf, n);
    }
    if (crc != s_hdr.crc32) return fail("relecture flash invalide");

    bootctl_load(&s_bc);
    s_bc.staged = s_hdr;
    s_bc.state = BOOT_PENDING;
    s_bc.flags = 0;
    if (bootctl_save(&s_bc)) return fail("écriture bloc de contrôle");
    printf("ota: image %s prête, redémarrage\n", s_hdr.version);
    return 0;
}

void ota_abort(void) { s_active = false; }

void ota_init(void)
{
    bootctl_load(&s_bc);
    s_trial = s_bc.state == BOOT_TRIAL;
    s_rolled_back = (s_bc.flags & BOOTF_ROLLED_BACK) != 0;
    if (s_trial)       printf("ota: image en essai (%u/%u)\n", s_bc.trials, BOOTCTL_MAX_TRIALS);
    if (s_rolled_back) printf("ota: la dernière mise à jour a été annulée (rollback)\n");
}

void ota_schedule_reboot(uint32_t delay_ms)
{
    s_reboot_at = board_millis() + delay_ms;
    if (!s_reboot_at) s_reboot_at = 1;
}

void ota_poll(bool healthy)
{
    uint32_t now = board_millis();

    if (s_reboot_at && (int32_t)(now - s_reboot_at) >= 0) board_reset();

    if (!s_trial) return;
    if (!healthy) { s_healthy_since = 0; return; }
    if (!s_healthy_since) s_healthy_since = now ? now : 1;
    if (now - s_healthy_since < 60000) return;

    bootctl_load(&s_bc);
    if (s_bc.state == BOOT_TRIAL) {
        s_bc.state = BOOT_CONFIRMED;
        s_bc.trials = 0;
        if (bootctl_save(&s_bc) == 0) printf("ota: image confirmée\n");
    }
    s_trial = false;
}
