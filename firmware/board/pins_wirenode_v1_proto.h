/*
 * Brochage WireNode v1 (carte haute), CH32V317WCU6 QFN-68.
 *
 *   Matches hardware/kicad/README.md, "Pin assignment"
 *   (schémas v1, LEDs et grilles déplacées le 22/12/2026 pour le routage).
 *   Toute modification du schéma se reporte ici et nulle part ailleurs.
 *   Le code n'utilise que les noms PIN_xxx / BOARD_xxx ci-dessous.
 *
 * PD8/PE8-PE15 : RMII interne du PHY (absents du QFN-68), non câblés.
 * HSE 8 MHz sur PD0/PD1 (PLL3 x12,5 = 100 MHz pour le PHY).
 * USB FS PA11/PA12, SWD PA13/PA14, BOOT1 = PB2 (10k à la masse),
 * BOOT0 : pont JP1 vers 3V3 pour l'ISP USB.
 */
#ifndef PINS_WIRENODE_V1_PROTO_H
#define PINS_WIRENODE_V1_PROTO_H

#define BOARD_NAME            "WireNode v1 (proto)"
#define BOARD_HW_REV          1

/* Console série sur les pastilles J9. USB-C CDC : v1.x */
#define BOARD_CONSOLE_USART   USART1
#define BOARD_CONSOLE_RCC     RCC_APB2Periph_USART1
#define BOARD_CONSOLE_APB2    1
#define PIN_CONSOLE_TX        PIN(A, 9)
#define PIN_CONSOLE_RX        PIN(A, 10)
#define BOARD_CONSOLE_BAUD    115200

/* Flash SPI W25Q16 sur SPI2 (OTA, configuration) */
#define BOARD_XFLASH_SPI      SPI2
#define BOARD_XFLASH_RCC      RCC_APB1Periph_SPI2
#define BOARD_XFLASH_APB2     0
#define PIN_XFLASH_SCK        PIN(B, 13)
#define PIN_XFLASH_MISO       PIN(B, 14)
#define PIN_XFLASH_MOSI       PIN(B, 15)
#define PIN_XFLASH_CS         PIN(B, 12)

/* EEPROM EUI-48 24AA02E48 sur I2C1 remappé (7 bits 0x50) */
#define BOARD_I2C             I2C1
#define BOARD_I2C_RCC         RCC_APB1Periph_I2C1
#define BOARD_I2C_REMAP       GPIO_Remap_I2C1
#define PIN_I2C_SCL           PIN(B, 8)
#define PIN_I2C_SDA           PIN(B, 9)
#define BOARD_EEPROM_ADDR     0x50

/* RS485 (SP3485), Modbus RTU maître */
#define BOARD_RS485_USART     USART2
#define BOARD_RS485_RCC       RCC_APB1Periph_USART2
#define PIN_RS485_TX          PIN(A, 2)   /* DI */
#define PIN_RS485_RX          PIN(A, 3)   /* RO */
#define PIN_RS485_DE          PIN(A, 1)   /* DE et /RE reliés */

/* 1-Wire (DQ, pull-up 4,7 kΩ externe) : PB10 = USART3_TX, prévu en
 * half-duplex drain ouvert. Le stub v1 le pilote en GPIO. */
#define BOARD_ONEWIRE_USART   USART3
#define PIN_ONEWIRE_DQ        PIN(B, 10)

/* Entrées optocouplées (pull-up 10k, actives basses quand l'opto conduit),
 * EXTI 0-3, via le header 2x6 */
#define BOARD_NUM_INPUTS      4
#define PIN_IN1               PIN(C, 0)
#define PIN_IN2               PIN(C, 1)
#define PIN_IN3               PIN(C, 2)
#define PIN_IN4               PIN(C, 3)
#define BOARD_INPUT_ACTIVE_LOW 1

/* Commandes de grille MOSFET (actives hautes, pull-down 100k carte basse),
 * TIM3_CH1/CH2 par remap partiel (PWM : charge résistive, ou diode
 * de roue libre sur la charge, car D16/D17 écrêtent vers GND), via le header 2x6 */
#define BOARD_NUM_OUTPUTS     2
#define PIN_OUT1              PIN(B, 4)
#define PIN_OUT2              PIN(B, 5)

/* LEDs face avant (actives à l'état haut). Les LEDs OUT1/OUT2 sont
 * pilotées directement par les grilles : pas de GPIO dédié.
 * Les LEDs du RJ45 sont pilotées par le PHY (LED0/LED1). */
#define PIN_LED_STATUS        PIN(C, 10)
#define PIN_LED_NET           PIN(C, 11)
#define PIN_LED_IN1           PIN(C, 12)
#define PIN_LED_IN2           PIN(D, 2)
#define PIN_LED_IN3           PIN(B, 3)
#define PIN_LED_IN4           PIN(B, 6)
#define BOARD_HAS_OUT_LEDS    0

/* Bouton face avant (actif bas, pull-up 10k + 100 nF externes) */
#define PIN_BUTTON            PIN(C, 13)

#endif
