/*
 * Couche matérielle. Le brochage vient d'un seul fichier pins_<carte>.h,
 * choisi à la compilation (option CMake WIRENODE_BOARD).
 */
#ifndef BOARD_H
#define BOARD_H
#include <stdint.h>
#include <stdbool.h>
#include "ch32v30x.h"

typedef struct {
    GPIO_TypeDef *port;
    uint16_t      pin;     /* masque GPIO_Pin_x */
    uint8_t       num;     /* 0..15 */
} board_pin_t;

#define PIN(P, N)  ((board_pin_t){ GPIO##P, (uint16_t)(1u << (N)), (N) })

#include BOARD_PINS_HEADER

typedef enum {
    LED_STATUS, LED_NET,
    LED_IN1, LED_IN2, LED_IN3, LED_IN4,
    LED_OUT1, LED_OUT2,
    LED_COUNT
} board_led_t;

/* Base de temps et init */
void     board_init_minimal(void);   /* horloge, tick, console, flash SPI */
void     board_init(void);           /* + GPIO, I2C, LEDs, bouton */
uint32_t board_millis(void);
void     board_delay_ms(uint32_t ms);
void     board_reset(void) __attribute__((noreturn));

/* Watchdog indépendant (~4 s) */
void     board_wdt_start(void);
void     board_wdt_feed(void);

/* GPIO génériques */
void     board_pin_output(board_pin_t p, bool initial);
void     board_pin_input(board_pin_t p, bool pullup);
void     board_pin_write(board_pin_t p, bool v);
bool     board_pin_read(board_pin_t p);

void     board_led(board_led_t led, bool on);
bool     board_button_pressed(void);

/* Console */
void     board_console_putc(char c);
int      board_console_getc(void);   /* -1 si rien */

/* SPI flash externe (utilisé par w25q.c) */
void     board_xflash_select(bool sel);
uint8_t  board_xflash_xfer(uint8_t b);

/* I2C (EEPROM MAC). Retourne 0 si OK. */
int      board_i2c_read(uint8_t addr7, uint8_t reg, uint8_t *buf, uint16_t len);

/* Identifiant unique 96 bits du MCU */
void     board_uid(uint8_t out[12]);

/* Nombre aléatoire (TRNG) */
uint32_t board_random(void);

#endif
