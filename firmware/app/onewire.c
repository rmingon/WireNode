/*
 * 1-Wire — STUB.
 * Fait : broche en drain ouvert, impulsion de reset/présence.
 * À faire : temporisations précises (timer ou attente active calibrée,
 * interruptions masquées sur les fenêtres critiques), ROM search,
 * conversion DS18B20 non bloquante, publication MQTT (sensor temperature).
 */
#include "onewire.h"
#include "board.h"

static void dq_low(void)     { board_pin_write(PIN_ONEWIRE_DQ, false); }
static void dq_release(void) { board_pin_write(PIN_ONEWIRE_DQ, true); }

static void delay_us(uint32_t us)
{
    /* Attente active approximative (à calibrer : ~4 cycles par tour) */
    volatile uint32_t n = us * (SystemCoreClock / 4000000u);
    while (n--) { }
}

void onewire_init(void)
{
    GPIO_InitTypeDef g = { .GPIO_Pin = PIN_ONEWIRE_DQ.pin, .GPIO_Speed = GPIO_Speed_10MHz,
                           .GPIO_Mode = GPIO_Mode_Out_OD };
    GPIO_SetBits(PIN_ONEWIRE_DQ.port, PIN_ONEWIRE_DQ.pin);
    GPIO_Init(PIN_ONEWIRE_DQ.port, &g);
}

bool onewire_reset(void)
{
    dq_low();
    delay_us(480);
    __disable_irq();
    dq_release();
    delay_us(70);
    bool presence = !board_pin_read(PIN_ONEWIRE_DQ);
    __enable_irq();
    delay_us(410);
    return presence;
}

void onewire_poll(void)        { }
int  onewire_sensor_count(void) { return 0; }
