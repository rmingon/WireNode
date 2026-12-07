/*
 * WireNode — firmware application v1.
 * Boucle principale coopérative (lwIP NO_SYS), aucune RTOS.
 */
#include <stdio.h>
#include "board.h"
#include "config.h"
#include "net.h"
#include "web.h"
#include "mqtt_ha.h"
#include "ota.h"
#include "button.h"
#include "io.h"
#include "modbus.h"
#include "onewire.h"
#include "w25q.h"

static void status_led(void)
{
    /* Clignotement lent : réseau OK ; rapide : pas d'IP ; fixe : image en essai */
    uint32_t now = board_millis();
    if (ota_is_trial())      board_led(LED_STATUS, true);
    else if (net_ready())    board_led(LED_STATUS, (now % 2000) < 100);
    else                     board_led(LED_STATUS, (now / 250) & 1);
}

int main(void)
{
    board_init();
    board_wdt_start();
    printf("\nWireNode %s — %s\n", WIRENODE_VERSION, BOARD_NAME);
    printf("SYSCLK %lu Hz, flash SPI id %06lx\n", (unsigned long)SystemCoreClock,
           (unsigned long)w25q_jedec_id());

    config_load();
    ota_init();
    io_init();
    modbus_init(g_config.modbus_baud);
    onewire_init();
    net_init();
    web_init();
    mqtt_ha_init();

    for (;;) {
        board_wdt_feed();
        net_poll();
        io_poll();
        button_poll();
        mqtt_ha_poll();
        modbus_poll();
        onewire_poll();
        ota_poll(net_ready() && (!g_config.mqtt_enabled || mqtt_ha_connected()));
        status_led();
    }
}
