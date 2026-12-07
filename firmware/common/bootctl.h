/*
 * Bloc de contrôle du démarrage, en flash SPI (deux copies A/B avec numéro de
 * séquence et CRC : une coupure pendant l'écriture laisse toujours une copie
 * valide).
 *
 * Machine d'états (bootloader) :
 *   CONFIRMED  application courante validée
 *   PENDING    image vérifiée dans XF_SLOT_STAGING, à installer
 *   COPYING    sauvegarde faite dans XF_SLOT_BACKUP, copie staging -> interne
 *   TRIAL      nouvelle image installée, en attente de confirmation par l'appli
 *              (ota_confirm()). Au-delà de BOOTCTL_MAX_TRIALS démarrages sans
 *              confirmation (plantage, watchdog), restauration de la sauvegarde.
 */
#ifndef BOOTCTL_H
#define BOOTCTL_H
#include <stdint.h>
#include "image.h"

#define BOOTCTL_MAGIC       0x4C54434Eu  /* "NCTL" */
#define BOOTCTL_MAX_TRIALS  3u

enum {
    BOOT_CONFIRMED = 0,
    BOOT_PENDING   = 1,
    BOOT_COPYING   = 2,
    BOOT_TRIAL     = 3,
};

/* Drapeaux d'information pour l'application */
#define BOOTF_ROLLED_BACK   (1u << 0)
#define BOOTF_INSTALL_FAIL  (1u << 1)

typedef struct {
    uint32_t magic;
    uint32_t seq;           /* incrémenté à chaque écriture */
    uint8_t  state;
    uint8_t  trials;
    uint16_t flags;
    image_header_t installed;  /* image actuellement en flash interne */
    image_header_t staged;     /* image en attente (PENDING/COPYING/TRIAL) */
    image_header_t backup;     /* image dans XF_SLOT_BACKUP */
    uint32_t crc32;
} bootctl_t;

/* Lit la copie valide la plus récente. Retourne 0 si aucune (bloc initialisé). */
int  bootctl_load(bootctl_t *bc);
/* Écrit dans la copie la plus ancienne (seq + 1). */
int  bootctl_save(bootctl_t *bc);

#endif
