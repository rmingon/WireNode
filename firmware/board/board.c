#include <string.h>
#include "board.h"

static volatile uint32_t s_ms;

void SysTick_Handler(void) __attribute__((interrupt("machine")));
void SysTick_Handler(void)
{
    SysTick->SR = 0;
    s_ms++;
}

uint32_t board_millis(void) { return s_ms; }

void board_delay_ms(uint32_t ms)
{
    uint32_t t0 = s_ms;
    while ((uint32_t)(s_ms - t0) < ms) { }
}

void board_reset(void)
{
    NVIC_SystemReset();
    for (;;) { }
}

/* ---------------- GPIO ---------------- */

void board_pin_output(board_pin_t p, bool initial)
{
    GPIO_InitTypeDef g = { .GPIO_Pin = p.pin, .GPIO_Speed = GPIO_Speed_10MHz,
                           .GPIO_Mode = GPIO_Mode_Out_PP };
    GPIO_WriteBit(p.port, p.pin, initial ? Bit_SET : Bit_RESET);
    GPIO_Init(p.port, &g);
}

void board_pin_input(board_pin_t p, bool pullup)
{
    GPIO_InitTypeDef g = { .GPIO_Pin = p.pin, .GPIO_Speed = GPIO_Speed_10MHz,
                           .GPIO_Mode = pullup ? GPIO_Mode_IPU : GPIO_Mode_IN_FLOATING };
    GPIO_Init(p.port, &g);
}

static void pin_af(board_pin_t p, GPIOMode_TypeDef mode)
{
    GPIO_InitTypeDef g = { .GPIO_Pin = p.pin, .GPIO_Speed = GPIO_Speed_50MHz, .GPIO_Mode = mode };
    GPIO_Init(p.port, &g);
}

void board_pin_write(board_pin_t p, bool v) { GPIO_WriteBit(p.port, p.pin, v ? Bit_SET : Bit_RESET); }
bool board_pin_read(board_pin_t p)          { return GPIO_ReadInputDataBit(p.port, p.pin) != 0; }

#if BOARD_HAS_OUT_LEDS
#define N_LED_GPIO LED_COUNT
#else
#define N_LED_GPIO LED_OUT1     /* LEDs OUT câblées sur les grilles */
#endif

static const board_pin_t s_leds[N_LED_GPIO] = {
    PIN_LED_STATUS, PIN_LED_NET,
    PIN_LED_IN1, PIN_LED_IN2, PIN_LED_IN3, PIN_LED_IN4,
#if BOARD_HAS_OUT_LEDS
    PIN_LED_OUT1, PIN_LED_OUT2,
#endif
};

void board_led(board_led_t led, bool on)
{
    if (led < N_LED_GPIO) board_pin_write(s_leds[led], on);
}

bool board_button_pressed(void) { return !board_pin_read(PIN_BUTTON); }

/* ---------------- Console ---------------- */

static void console_init(void)
{
#if BOARD_CONSOLE_APB2
    RCC_APB2PeriphClockCmd(BOARD_CONSOLE_RCC, ENABLE);
#else
    RCC_APB1PeriphClockCmd(BOARD_CONSOLE_RCC, ENABLE);
#endif
    pin_af(PIN_CONSOLE_TX, GPIO_Mode_AF_PP);
    board_pin_input(PIN_CONSOLE_RX, true);
    USART_InitTypeDef u = {
        .USART_BaudRate = BOARD_CONSOLE_BAUD, .USART_WordLength = USART_WordLength_8b,
        .USART_StopBits = USART_StopBits_1, .USART_Parity = USART_Parity_No,
        .USART_HardwareFlowControl = USART_HardwareFlowControl_None,
        .USART_Mode = USART_Mode_Tx | USART_Mode_Rx,
    };
    USART_Init(BOARD_CONSOLE_USART, &u);
    USART_Cmd(BOARD_CONSOLE_USART, ENABLE);
}

void board_console_putc(char c)
{
    while (USART_GetFlagStatus(BOARD_CONSOLE_USART, USART_FLAG_TXE) == RESET) { }
    USART_SendData(BOARD_CONSOLE_USART, (uint8_t)c);
}

int board_console_getc(void)
{
    if (USART_GetFlagStatus(BOARD_CONSOLE_USART, USART_FLAG_RXNE) == RESET) return -1;
    return USART_ReceiveData(BOARD_CONSOLE_USART) & 0xFF;
}

/* ---------------- SPI flash ---------------- */

static void xflash_init(void)
{
#if BOARD_XFLASH_APB2
    RCC_APB2PeriphClockCmd(BOARD_XFLASH_RCC, ENABLE);
#else
    RCC_APB1PeriphClockCmd(BOARD_XFLASH_RCC, ENABLE);
#endif
    board_pin_output(PIN_XFLASH_CS, true);
    pin_af(PIN_XFLASH_SCK, GPIO_Mode_AF_PP);
    pin_af(PIN_XFLASH_MOSI, GPIO_Mode_AF_PP);
    board_pin_input(PIN_XFLASH_MISO, false);
    SPI_InitTypeDef s = {
        .SPI_Direction = SPI_Direction_2Lines_FullDuplex, .SPI_Mode = SPI_Mode_Master,
        .SPI_DataSize = SPI_DataSize_8b, .SPI_CPOL = SPI_CPOL_Low, .SPI_CPHA = SPI_CPHA_1Edge,
        .SPI_NSS = SPI_NSS_Soft,
        /* SYSCLK 144 MHz : SPI2 sur APB1 (72 MHz) /4 = 18 MHz,
         * SPI1 sur APB2 (144 MHz) /8 = 18 MHz. W25Q16 : READ 03h ≤ 50 MHz. */
        .SPI_BaudRatePrescaler = BOARD_XFLASH_APB2 ? SPI_BaudRatePrescaler_8 : SPI_BaudRatePrescaler_4,
        .SPI_FirstBit = SPI_FirstBit_MSB, .SPI_CRCPolynomial = 7,
    };
    SPI_Init(BOARD_XFLASH_SPI, &s);
    SPI_Cmd(BOARD_XFLASH_SPI, ENABLE);
}

void board_xflash_select(bool sel) { board_pin_write(PIN_XFLASH_CS, !sel); }

uint8_t board_xflash_xfer(uint8_t b)
{
    while (SPI_I2S_GetFlagStatus(BOARD_XFLASH_SPI, SPI_I2S_FLAG_TXE) == RESET) { }
    SPI_I2S_SendData(BOARD_XFLASH_SPI, b);
    while (SPI_I2S_GetFlagStatus(BOARD_XFLASH_SPI, SPI_I2S_FLAG_RXNE) == RESET) { }
    return (uint8_t)SPI_I2S_ReceiveData(BOARD_XFLASH_SPI);
}

/* ---------------- I2C ---------------- */

static void i2c_init(void)
{
    RCC_APB1PeriphClockCmd(BOARD_I2C_RCC, ENABLE);
#ifdef BOARD_I2C_REMAP
    GPIO_PinRemapConfig(BOARD_I2C_REMAP, ENABLE);
#endif
    pin_af(PIN_I2C_SCL, GPIO_Mode_AF_OD);
    pin_af(PIN_I2C_SDA, GPIO_Mode_AF_OD);
    I2C_InitTypeDef i = {
        .I2C_ClockSpeed = 100000, .I2C_Mode = I2C_Mode_I2C, .I2C_DutyCycle = I2C_DutyCycle_2,
        .I2C_OwnAddress1 = 0, .I2C_Ack = I2C_Ack_Enable,
        .I2C_AcknowledgedAddress = I2C_AcknowledgedAddress_7bit,
    };
    I2C_Init(BOARD_I2C, &i);
    I2C_Cmd(BOARD_I2C, ENABLE);
}

static int i2c_wait(uint32_t event)
{
    uint32_t t0 = board_millis();
    while (!I2C_CheckEvent(BOARD_I2C, event))
        if (board_millis() - t0 > 10) return -1;
    return 0;
}

int board_i2c_read(uint8_t addr7, uint8_t reg, uint8_t *buf, uint16_t len)
{
    int rc = -1;
    uint32_t t0 = board_millis();
    while (I2C_GetFlagStatus(BOARD_I2C, I2C_FLAG_BUSY))
        if (board_millis() - t0 > 10) return -1;

    I2C_GenerateSTART(BOARD_I2C, ENABLE);
    if (i2c_wait(I2C_EVENT_MASTER_MODE_SELECT)) goto out;
    I2C_Send7bitAddress(BOARD_I2C, addr7 << 1, I2C_Direction_Transmitter);
    if (i2c_wait(I2C_EVENT_MASTER_TRANSMITTER_MODE_SELECTED)) goto out;
    I2C_SendData(BOARD_I2C, reg);
    if (i2c_wait(I2C_EVENT_MASTER_BYTE_TRANSMITTED)) goto out;

    I2C_GenerateSTART(BOARD_I2C, ENABLE);
    if (i2c_wait(I2C_EVENT_MASTER_MODE_SELECT)) goto out;
    I2C_Send7bitAddress(BOARD_I2C, addr7 << 1, I2C_Direction_Receiver);
    if (i2c_wait(I2C_EVENT_MASTER_RECEIVER_MODE_SELECTED)) goto out;
    for (uint16_t i = 0; i < len; i++) {
        if (i == len - 1u) I2C_AcknowledgeConfig(BOARD_I2C, DISABLE);
        if (i2c_wait(I2C_EVENT_MASTER_BYTE_RECEIVED)) goto out;
        buf[i] = I2C_ReceiveData(BOARD_I2C);
    }
    rc = 0;
out:
    I2C_GenerateSTOP(BOARD_I2C, ENABLE);
    I2C_AcknowledgeConfig(BOARD_I2C, ENABLE);
    return rc;
}

/* ---------------- Divers ---------------- */

void board_uid(uint8_t out[12])
{
    memcpy(out, (const void *)0x1FFFF7E8u, 12);
}

uint32_t board_random(void)
{
    uint32_t t0 = board_millis();
    while (RNG_GetFlagStatus(RNG_FLAG_DRDY) == RESET)
        if (board_millis() - t0 > 2) break;
    return RNG_GetRandomNumber();
}

void board_wdt_start(void)
{
    IWDG_WriteAccessCmd(IWDG_WriteAccess_Enable);
    IWDG_SetPrescaler(IWDG_Prescaler_128);   /* LSI 40 kHz / 128 */
    IWDG_SetReload(1250);                    /* ~4 s */
    IWDG_ReloadCounter();
    IWDG_Enable();
}

void board_wdt_feed(void) { IWDG_ReloadCounter(); }

static void tick_init(void)
{
    SysTick->CTLR = 0;
    SysTick->SR = 0;
    SysTick->CNT = 0;
    SysTick->CMP = SystemCoreClock / 1000u - 1u;
    SysTick->CTLR = 0x0F;   /* STE | STIE | STCLK=HCLK | STRE (rechargement) */
    NVIC_EnableIRQ(SysTick_IRQn);
}

void board_init_minimal(void)
{
    SystemCoreClockUpdate();
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA | RCC_APB2Periph_GPIOB | RCC_APB2Periph_GPIOC |
                           RCC_APB2Periph_GPIOD | RCC_APB2Periph_GPIOE | RCC_APB2Periph_AFIO, ENABLE);
    tick_init();
    console_init();
    xflash_init();
}

void board_init(void)
{
    board_init_minimal();
    for (int i = 0; i < N_LED_GPIO; i++) board_pin_output(s_leds[i], false);
    board_pin_input(PIN_BUTTON, true);
    RCC_AHBPeriphClockCmd(RCC_AHBPeriph_RNG, ENABLE);
    RNG_Cmd(ENABLE);
    i2c_init();
}
