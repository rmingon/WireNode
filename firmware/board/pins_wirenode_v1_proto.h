/*
 * Brochage WireNode v1 (carte haute), CH32V317WCU6 QFN-68.
 *
 *   >>> PROVISOIRE : le schéma n'est pas figé. <<<
 *   Toute modification du schéma se reporte ici et nulle part ailleurs.
 *   Le code n'utilise que les noms PIN_xxx / BOARD_xxx ci-dessous.
 *
 * Broches réservées par le PHY 10/100 interne (RMII interne, cf. pilote
 * Ethernet WCH du V317) : PD8 (MDIO), PE8-PE15. Ne pas les affecter.
 * Quartz HSE 8 MHz obligatoire (PLL3 x12,5 = 100 MHz pour le PHY).
 */
#ifndef PINS_WIRENODE_V1_PROTO_H
#define PINS_WIRENODE_V1_PROTO_H

#define BOARD_NAME            "WireNode v1 (proto)"
#define BOARD_HW_REV          1

/* Console série (TX/RX sur l'empreinte SWD/debug). USB-C CDC : v1.x */
#define BOARD_CONSOLE_USART   USART1
#define BOARD_CONSOLE_RCC     RCC_APB2Periph_USART1
#define BOARD_CONSOLE_APB2    1
#define PIN_CONSOLE_TX        PIN(A, 9)
#define PIN_CONSOLE_RX        PIN(A, 10)
#define BOARD_CONSOLE_BAUD    115200

/* Flash SPI W25Q16 (OTA, configuration) */
#define BOARD_XFLASH_SPI      SPI1
#define BOARD_XFLASH_RCC      RCC_APB2Periph_SPI1
#define PIN_XFLASH_SCK        PIN(A, 5)
#define PIN_XFLASH_MISO       PIN(A, 6)
#define PIN_XFLASH_MOSI       PIN(A, 7)
#define PIN_XFLASH_CS         PIN(A, 4)

/* EEPROM EUI-48 24AA02E48 (I2C, 7 bits 0x50) ; I²C optionnel du header */
#define BOARD_I2C             I2C1
#define BOARD_I2C_RCC         RCC_APB1Periph_I2C1
#define PIN_I2C_SCL           PIN(B, 6)
#define PIN_I2C_SDA           PIN(B, 7)
#define BOARD_EEPROM_ADDR     0x50

/* RS485 (SP3485), Modbus RTU maître */
#define BOARD_RS485_USART     USART2
#define BOARD_RS485_RCC       RCC_APB1Periph_USART2
#define PIN_RS485_TX          PIN(A, 2)
#define PIN_RS485_RX          PIN(A, 3)
#define PIN_RS485_DE          PIN(A, 1)   /* DE et /RE reliés */

/* 1-Wire (DQ, pull-up 4,7 kΩ externe) */
#define PIN_ONEWIRE_DQ        PIN(B, 0)

/* Entrées optocouplées (actives à l'état bas côté MCU), via header 2x6 */
#define BOARD_NUM_INPUTS      4
#define PIN_IN1               PIN(C, 0)
#define PIN_IN2               PIN(C, 1)
#define PIN_IN3               PIN(C, 2)
#define PIN_IN4               PIN(C, 3)
#define BOARD_INPUT_ACTIVE_LOW 1

/* Commandes de grille MOSFET (actives à l'état haut), via header 2x6 */
#define BOARD_NUM_OUTPUTS     2
#define PIN_OUT1              PIN(B, 12)
#define PIN_OUT2              PIN(B, 13)

/* LEDs face avant (actives à l'état haut) */
#define PIN_LED_STATUS        PIN(B, 14)
#define PIN_LED_NET           PIN(B, 15)
#define PIN_LED_IN1           PIN(C, 6)
#define PIN_LED_IN2           PIN(C, 7)
#define PIN_LED_IN3           PIN(C, 8)
#define PIN_LED_IN4           PIN(C, 9)
#define PIN_LED_OUT1          PIN(A, 8)
#define PIN_LED_OUT2          PIN(A, 15)

/* Bouton face avant (actif à l'état bas, pull-up interne) */
#define PIN_BUTTON            PIN(B, 1)

#endif
