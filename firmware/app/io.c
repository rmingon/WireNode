/*
 * E/S — implémentation provisoire (v1 squelette).
 *
 * Entrées : scrutation toutes les 1 ms avec anti-rebond de 5 ms et comptage
 * des fronts actifs. STUB : le comptage d'impulsions définitif passera par
 * EXTI (ou timers en comptage externe) pour ne rater aucune impulsion à
 * haute fréquence, avec sauvegarde périodique des compteurs en flash SPI
 * (XF_COUNTERS) pour survivre aux coupures.
 * Sorties : GPIO directs vers les grilles MOSFET, OFF au démarrage.
 */
#include "io.h"

static const board_pin_t s_in[BOARD_NUM_INPUTS]   = { PIN_IN1, PIN_IN2, PIN_IN3, PIN_IN4 };
static const board_pin_t s_out[BOARD_NUM_OUTPUTS] = { PIN_OUT1, PIN_OUT2 };
static const board_led_t s_in_led[BOARD_NUM_INPUTS]   = { LED_IN1, LED_IN2, LED_IN3, LED_IN4 };
static const board_led_t s_out_led[BOARD_NUM_OUTPUTS] = { LED_OUT1, LED_OUT2 };

static bool     s_state[BOARD_NUM_INPUTS];
static uint8_t  s_debounce[BOARD_NUM_INPUTS];
static uint32_t s_count[BOARD_NUM_INPUTS];
static bool     s_outv[BOARD_NUM_OUTPUTS];
static uint32_t s_changes;

static bool raw_input(unsigned i)
{
    bool v = board_pin_read(s_in[i]);
    return BOARD_INPUT_ACTIVE_LOW ? !v : v;
}

void io_init(void)
{
    for (unsigned i = 0; i < BOARD_NUM_OUTPUTS; i++) board_pin_output(s_out[i], false);
    for (unsigned i = 0; i < BOARD_NUM_INPUTS; i++) {
        board_pin_input(s_in[i], false);   /* pull-up externe côté carte haute */
        s_state[i] = raw_input(i);
        board_led(s_in_led[i], s_state[i]);
    }
}

void io_poll(void)
{
    static uint32_t last;
    uint32_t now = board_millis();
    if (now == last) return;
    last = now;

    for (unsigned i = 0; i < BOARD_NUM_INPUTS; i++) {
        bool v = raw_input(i);
        if (v == s_state[i]) { s_debounce[i] = 0; continue; }
        if (++s_debounce[i] < 5) continue;
        s_debounce[i] = 0;
        s_state[i] = v;
        s_changes |= 1u << i;
        if (v) { s_count[i]++; s_changes |= 1u << (4 + i); }
        board_led(s_in_led[i], v);
    }
}

bool     io_input(unsigned i)   { return i < BOARD_NUM_INPUTS && s_state[i]; }
uint32_t io_counter(unsigned i) { return i < BOARD_NUM_INPUTS ? s_count[i] : 0; }
bool     io_output_get(unsigned i) { return i < BOARD_NUM_OUTPUTS && s_outv[i]; }

void io_output_set(unsigned i, bool on)
{
    if (i >= BOARD_NUM_OUTPUTS) return;
    s_outv[i] = on;
    board_pin_write(s_out[i], on);
    board_led(s_out_led[i], on);
    s_changes |= 1u << (8 + i);
}

uint32_t io_take_changes(void)
{
    uint32_t c = s_changes;
    s_changes = 0;
    return c;
}
