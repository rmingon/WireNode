/* Interface lwIP <-> pilote eth_ch32v317 (copie, sans zéro-copie : simple et sûr). */
#include <string.h>
#include "lwip/etharp.h"
#include "lwip/pbuf.h"
#include "netif/ethernet.h"
#include "ethernetif.h"
#include "eth_ch32v317.h"
#include "board.h"

static err_t low_level_output(struct netif *netif, struct pbuf *p)
{
    uint8_t *buf;
    uint32_t t0 = board_millis();
    while ((buf = eth_hw_tx_buffer()) == NULL)
        if (board_millis() - t0 > 5) return ERR_IF;
    if (p->tot_len > ETH_MAX_PACKET_SIZE) return ERR_BUF;
    pbuf_copy_partial(p, buf, p->tot_len, 0);
    eth_hw_tx_commit(p->tot_len);
    return ERR_OK;
}

void ethernetif_poll(struct netif *netif)
{
    static uint32_t last_link;
    if (board_millis() - last_link >= 50) {
        last_link = board_millis();
        if (eth_hw_link_poll()) {
            if (eth_hw_link_up()) {
                printf("eth: lien %u Mbit/s %s\n", eth_hw_link_speed(), eth_hw_full_duplex() ? "FD" : "HD");
                netif_set_link_up(netif);
            } else {
                printf("eth: lien coupé\n");
                netif_set_link_down(netif);
            }
        }
    }

    const uint8_t *frame;
    uint16_t len;
    int budget = 4;
    while (budget-- && (frame = eth_hw_rx_peek(&len)) != NULL) {
        struct pbuf *p = pbuf_alloc(PBUF_RAW, len, PBUF_POOL);
        if (p) {
            pbuf_take(p, frame, len);
            if (netif->input(p, netif) != ERR_OK) pbuf_free(p);
        }
        eth_hw_rx_release();
    }
}

err_t ethernetif_init(struct netif *netif)
{
    netif->name[0] = 'e';
    netif->name[1] = 'n';
    netif->output = etharp_output;
    netif->linkoutput = low_level_output;
    netif->mtu = 1500;
    netif->hwaddr_len = ETH_HWADDR_LEN;
    netif->flags = NETIF_FLAG_BROADCAST | NETIF_FLAG_ETHARP | NETIF_FLAG_ETHERNET | NETIF_FLAG_IGMP;
    eth_hw_init(netif->hwaddr);
    return ERR_OK;
}
