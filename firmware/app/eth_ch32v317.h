/* MAC + PHY 10/100 interne du CH32V317, DMA en mode chaîné, sans interruption. */
#ifndef ETH_CH32V317_H
#define ETH_CH32V317_H
#include <stdint.h>
#include <stdbool.h>

void      eth_hw_init(const uint8_t mac[6]);
/* À appeler toutes les ~50 ms. Retourne true si l'état du lien a changé. */
bool      eth_hw_link_poll(void);
bool      eth_hw_link_up(void);
uint16_t  eth_hw_link_speed(void);           /* 10 ou 100 */
bool      eth_hw_full_duplex(void);

/* Réception : trame disponible (sans CRC) ou NULL. Libérer après copie. */
const uint8_t *eth_hw_rx_peek(uint16_t *len);
void      eth_hw_rx_release(void);

/* Émission : tampon libre (ETH_MAX_PACKET_SIZE) ou NULL si occupé. */
uint8_t  *eth_hw_tx_buffer(void);
void      eth_hw_tx_commit(uint16_t len);
#endif
