/*
 * Modbus RTU maître — STUB.
 * Fait : init USART RS485 + broche DE, CRC16.
 * À faire : trames FC03/04/06/16, délai inter-trame 3,5 caractères (timer),
 * file de requêtes, exposition des registres configurés dans MQTT Discovery.
 */
#include "modbus.h"
#include "board.h"

uint16_t modbus_crc16(const uint8_t *buf, uint16_t len)
{
    uint16_t crc = 0xFFFF;
    while (len--) {
        crc ^= *buf++;
        for (int i = 0; i < 8; i++) crc = (crc & 1) ? (crc >> 1) ^ 0xA001 : crc >> 1;
    }
    return crc;
}

void modbus_init(uint32_t baud)
{
    RCC_APB1PeriphClockCmd(BOARD_RS485_RCC, ENABLE);
    board_pin_output(PIN_RS485_DE, false);            /* réception par défaut */
    GPIO_InitTypeDef g = { .GPIO_Pin = PIN_RS485_TX.pin, .GPIO_Speed = GPIO_Speed_50MHz,
                           .GPIO_Mode = GPIO_Mode_AF_PP };
    GPIO_Init(PIN_RS485_TX.port, &g);
    board_pin_input(PIN_RS485_RX, true);
    USART_InitTypeDef u = {
        .USART_BaudRate = baud ? baud : 9600, .USART_WordLength = USART_WordLength_8b,
        .USART_StopBits = USART_StopBits_1, .USART_Parity = USART_Parity_No,
        .USART_HardwareFlowControl = USART_HardwareFlowControl_None,
        .USART_Mode = USART_Mode_Tx | USART_Mode_Rx,
    };
    USART_Init(BOARD_RS485_USART, &u);
    USART_Cmd(BOARD_RS485_USART, ENABLE);
}

void modbus_poll(void) { }

int modbus_read_registers(uint8_t slave, uint8_t fc, uint16_t addr, uint16_t count,
                          modbus_cb_t cb, void *arg)
{
    return -1;   /* TODO */
}

int modbus_write_register(uint8_t slave, uint16_t addr, uint16_t value, modbus_cb_t cb, void *arg)
{
    return -1;   /* TODO */
}
