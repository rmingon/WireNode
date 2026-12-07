/*
 * Pilote Ethernet CH32V317 : MAC + PHY 10/100 intégré.
 *
 * Réécrit à partir de la séquence d'initialisation du pilote WCH
 * (EVT/EXAM/ETH/NetLib/eth_driver_CH32V317.c), sans la bibliothèque WCHNET :
 *  - PLL3 = HSE 8 MHz x 12,5 = 100 MHz pour le PHY (HSE 8 MHz imposé) ;
 *  - RMII interne, PHY à l'adresse 1 ;
 *  - registres « vendor » du PHY (mode repeater, horloges RMII) recopiés de WCH.
 *
 * À valider sur carte : le pilote WCH ajoute une logique d'inversion de
 * polarité P/N et d'accélération du lien (WCHNET_AccelerateLink). On part
 * sans, avec l'auto-négociation standard. Si le lien est instable avec
 * certains switchs, porter cette logique ici.
 */
#include <string.h>
#include <stdio.h>
#include "eth_ch32v317.h"
#include "board.h"

#define PHY_ADDR     1

/* MDC ≤ 2,5 MHz. Le SDK ne définit que /42, /16, /26 (HCLK ≤ 100 MHz).
 * À 144 MHz on utilise CR = 001 → HCLK/62 = 2,3 MHz (codage du MAC Synopsys
 * dont dérive celui de WCH ; à confirmer dans le RM CH32FV2x_V3x). */
#ifndef ETH_MACMIIAR_CR_Div62
#define ETH_MACMIIAR_CR_Div62  ((uint32_t)0x00000004)
#endif

static uint32_t mdc_divider(void)
{
    uint32_t hclk = SystemCoreClock;
    if (hclk > 100000000u) return ETH_MACMIIAR_CR_Div62;   /* 100-150 MHz */
    if (hclk > 60000000u)  return ETH_MACMIIAR_CR_Div42;   /* 60-100 MHz */
    if (hclk > 35000000u)  return ETH_MACMIIAR_CR_Div26;
    return ETH_MACMIIAR_CR_Div16;
}
#define RX_DESC_NB   4
#define TX_DESC_NB   2

/* Accès directs aux registres GPIO comme le pilote WCH */
#define PIN_OUT_AF(port, n)  do { GPIO_InitTypeDef g = { .GPIO_Pin = (n), .GPIO_Speed = GPIO_Speed_50MHz, \
                                  .GPIO_Mode = GPIO_Mode_AF_PP }; GPIO_Init(port, &g); } while (0)
#define PIN_IN_FL(port, n)   do { GPIO_InitTypeDef g = { .GPIO_Pin = (n), .GPIO_Speed = GPIO_Speed_50MHz, \
                                  .GPIO_Mode = GPIO_Mode_IN_FLOATING }; GPIO_Init(port, &g); } while (0)

extern ETH_DMADESCTypeDef *DMATxDescToSet;   /* SDK ch32v30x_eth.c */
extern ETH_DMADESCTypeDef *DMARxDescToGet;

static ETH_DMADESCTypeDef s_rx_desc[RX_DESC_NB] __attribute__((aligned(4)));
static ETH_DMADESCTypeDef s_tx_desc[TX_DESC_NB] __attribute__((aligned(4)));
static uint8_t s_rx_buf[RX_DESC_NB * ETH_MAX_PACKET_SIZE] __attribute__((aligned(4)));
static uint8_t s_tx_buf[TX_DESC_NB * ETH_MAX_PACKET_SIZE] __attribute__((aligned(4)));

static bool     s_link;
static uint16_t s_speed = 10;
static bool     s_fdx;

static void rmii_internal_pins(void)
{
    /* Le PHY interne est relié au MAC par ces broches (cf. pilote WCH). */
    GPIO_ETH_MediaInterfaceConfig(GPIO_ETH_MediaInterface_RMII);
    PIN_OUT_AF(GPIOD, GPIO_Pin_8);                                  /* MDIO */
    PIN_OUT_AF(GPIOE, GPIO_Pin_15);                                 /* MDC */
    PIN_OUT_AF(GPIOE, GPIO_Pin_8 | GPIO_Pin_10 | GPIO_Pin_11);      /* TXEN, TXD1, TXD0 */
    PIN_OUT_AF(GPIOE, GPIO_Pin_12);                                 /* REFCLK */
    PIN_IN_FL(GPIOE, GPIO_Pin_9 | GPIO_Pin_13 | GPIO_Pin_14);       /* CRSDV, RXD1, RXD0 */
}

static void phy_clock(void)
{
    RCC_PLL3Cmd(DISABLE);
    RCC_PREDIV2Config(RCC_PREDIV2_Div1);
    RCC_PLL3Config(RCC_PLL3Mul_12_5);       /* 8 MHz x 12,5 = 100 MHz */
    RCC_PLL3Cmd(ENABLE);
    uint32_t t0 = board_millis();
    while (RCC_GetFlagStatus(RCC_FLAG_PLL3RDY) == RESET)
        if (board_millis() - t0 > 10) { printf("eth: PLL3 ne verrouille pas\n"); break; }
    board_delay_ms(1);
}

static void phy_vendor_init(void)
{
    uint16_t v;
    ETH_WritePHYRegister(PHY_ADDR, 0x1F, 0x00);
    v = ETH_ReadPHYRegister(PHY_ADDR, 28);
    ETH_WritePHYRegister(PHY_ADDR, 28, v | (1u << 13));            /* mode repeater */
    ETH_WritePHYRegister(PHY_ADDR, 0x1F, 0x07);
    v = ETH_ReadPHYRegister(PHY_ADDR, 16);
    v = (uint16_t)((v & ~(0xFFu << 4)) | (0x23u << 4));              /* horloges RMII rx/tx */
    ETH_WritePHYRegister(PHY_ADDR, 16, v);
    ETH_WritePHYRegister(PHY_ADDR, 0x1F, 0x00);
}

void eth_hw_init(const uint8_t mac[6])
{
    RCC_AHBPeriphClockCmd(RCC_AHBPeriph_ETH_MAC | RCC_AHBPeriph_ETH_MAC_Tx | RCC_AHBPeriph_ETH_MAC_Rx, ENABLE);
    rmii_internal_pins();
    phy_clock();
    ETH_DeInit();
    ETH_SoftwareReset();
    uint32_t t0 = board_millis();
    while (ETH->DMABMR & ETH_DMABMR_SR)
        if (board_millis() - t0 > 100) { printf("eth: reset DMA bloqué\n"); break; }

    ETH->MACMIIAR = mdc_divider();           /* 144 MHz / 62 = 2,3 MHz */
    ETH->MACCR = ETH_Watchdog_Enable | ETH_Jabber_Enable | ETH_InterFrameGap_96Bit
               | ETH_ChecksumOffload_Disable | ETH_AutomaticPadCRCStrip_Disable
               | ETH_LoopbackMode_Disable | (1u << 9);   /* bit 9 : retry disable (WCH) */
    /* Filtre : unicast parfait, broadcast, multicast tous acceptés (mDNS 224.0.0.251) */
    ETH->MACFFR = ETH_ReceiveAll_Disable | ETH_SourceAddrFilter_Disable | ETH_PassControlFrames_BlockAll
                | ETH_BroadcastFramesReception_Enable | ETH_DestinationAddrFilter_Normal
                | ETH_PromiscuousMode_Disable | ETH_MulticastFramesFilter_None
                | ETH_UnicastFramesFilter_Perfect;
    ETH->MACHTHR = 0;
    ETH->MACHTLR = 0;
    ETH->MACFCR = 0;
    ETH->MACVLANTR = 0;
    ETH->DMAOMR = ETH_DropTCPIPChecksumErrorFrame_Enable | ETH_TransmitStoreForward_Enable
                | ETH_ForwardErrorFrames_Disable | ETH_ForwardUndersizedGoodFrames_Disable;

    ETH_WritePHYRegister(PHY_ADDR, PHY_BCR, PHY_Reset);
    board_delay_ms(1);

    ETH->MACA0HR = ((uint32_t)mac[5] << 8) | mac[4];
    ETH->MACA0LR = mac[0] | ((uint32_t)mac[1] << 8) | ((uint32_t)mac[2] << 16) | ((uint32_t)mac[3] << 24);
    ETH->MMCTIMR = ETH_MMCTIMR_TGFM;
    ETH->MMCRIMR = ETH_MMCRIMR_RGUFM | ETH_MMCRIMR_RFCEM;

    phy_vendor_init();

    ETH_DMATxDescChainInit(s_tx_desc, s_tx_buf, TX_DESC_NB);
    ETH_DMARxDescChainInit(s_rx_desc, s_rx_buf, RX_DESC_NB);
    s_link = false;
}

static void link_up_cfg(void)
{
    /* Comme le pilote WCH : vitesse/duplex lus dans BCR après négociation */
    uint16_t bcr = ETH_ReadPHYRegister(PHY_ADDR, PHY_BCR);
    ETH->MACCR &= ~(ETH_Speed_100M | ETH_Speed_1000M);
    s_speed = (bcr & (1u << 13)) ? 100 : 10;
    if (s_speed == 100) ETH->MACCR |= ETH_Speed_100M;
    s_fdx = (bcr & (1u << 8)) != 0;
    if (s_fdx) ETH->MACCR |= ETH_Mode_FullDuplex;
    else       ETH->MACCR &= ~ETH_Mode_FullDuplex;
    ETH_Start();
    ETH_WritePHYRegister(PHY_ADDR, 0x1F, 0x0);
    ETH_WritePHYRegister(PHY_ADDR, 0x13, 0x0);
}

bool eth_hw_link_poll(void)
{
    uint16_t bsr = ETH_ReadPHYRegister(PHY_ADDR, PHY_BSR);
    uint16_t bcr = ETH_ReadPHYRegister(PHY_ADDR, PHY_BCR);
    bool up = (bsr & PHY_Linked_Status) != 0;
    if (up && (bcr & PHY_AutoNegotiation) && !(bsr & PHY_AutoNego_Complete)) {
        uint16_t anlpar = ETH_ReadPHYRegister(PHY_ADDR, PHY_ANLPAR);
        if (anlpar != 0) up = false;   /* négociation en cours */
    }
    if (up == s_link) return false;
    s_link = up;
    if (up) link_up_cfg();
    return true;
}

bool     eth_hw_link_up(void)     { return s_link; }
uint16_t eth_hw_link_speed(void)  { return s_speed; }
bool     eth_hw_full_duplex(void) { return s_fdx; }

const uint8_t *eth_hw_rx_peek(uint16_t *len)
{
    for (;;) {
        uint32_t st = DMARxDescToGet->Status;
        if (st & ETH_DMARxDesc_OWN) {
            if (ETH->DMASR & ETH_DMASR_RBUS) {       /* DMA suspendu : relance */
                ETH->DMASR = ETH_DMASR_RBUS;
                ETH->DMARPDR = 0;
            }
            return NULL;
        }
        if (!(st & ETH_DMARxDesc_ES) && (st & ETH_DMARxDesc_FS) && (st & ETH_DMARxDesc_LS)) {
            uint32_t fl = (st & ETH_DMARxDesc_FL) >> 16;
            *len = (uint16_t)(fl > 4 ? fl - 4 : 0);   /* CRC non retiré par le MAC */
            return (const uint8_t *)(uintptr_t)DMARxDescToGet->Buffer1Addr;
        }
        eth_hw_rx_release();                          /* trame en erreur : on jette */
    }
}

void eth_hw_rx_release(void)
{
    DMARxDescToGet->Status = ETH_DMARxDesc_OWN;
    DMARxDescToGet = (ETH_DMADESCTypeDef *)(uintptr_t)DMARxDescToGet->Buffer2NextDescAddr;
}

uint8_t *eth_hw_tx_buffer(void)
{
    if (DMATxDescToSet->Status & ETH_DMATxDesc_OWN) return NULL;
    return (uint8_t *)(uintptr_t)DMATxDescToSet->Buffer1Addr;
}

void eth_hw_tx_commit(uint16_t len)
{
    DMATxDescToSet->ControlBufferSize = len & ETH_DMATxDesc_TBS1;
    DMATxDescToSet->Status |= ETH_DMATxDesc_LS | ETH_DMATxDesc_FS | ETH_DMATxDesc_OWN;
    ETH->DMASR = ETH_DMASR_TBUS;
    ETH->DMATPDR = 0;
    DMATxDescToSet = (ETH_DMADESCTypeDef *)(uintptr_t)DMATxDescToSet->Buffer2NextDescAddr;
}
