/*
 * Bouton face avant :
 *   appui court (50 ms - 2 s)  -> redémarrage
 *   appui long (>= 5 s)        -> reset de la configuration réseau (DHCP,
 *                                 nom d'hôte, mot de passe web), puis redémarrage.
 *                                 La LED d'état clignote vite dès que le seuil
 *                                 est atteint : relâcher pour valider.
 *   entre 2 et 5 s             -> ignoré (annulation)
 */
#include <stdio.h>
#include "button.h"
#include "config.h"
#include "board.h"

#define SHORT_MIN_MS   50
#define SHORT_MAX_MS   2000
#define LONG_MS        5000

void button_poll(void)
{
    static uint32_t t_last, t_press;
    static bool pressed;
    uint32_t now = board_millis();
    if (now - t_last < 10) return;
    t_last = now;

    bool p = board_button_pressed();
    if (p && !pressed) { pressed = true; t_press = now; return; }
    if (p && pressed) {
        if (now - t_press >= LONG_MS) board_led(LED_STATUS, (now / 100) & 1);
        return;
    }
    if (!p && pressed) {
        pressed = false;
        uint32_t d = now - t_press;
        if (d >= LONG_MS) {
            printf("bouton: reset de la configuration réseau\n");
            config_reset_network();
            board_delay_ms(100);
            board_reset();
        } else if (d >= SHORT_MIN_MS && d < SHORT_MAX_MS) {
            printf("bouton: redémarrage\n");
            board_delay_ms(50);
            board_reset();
        }
    }
}
