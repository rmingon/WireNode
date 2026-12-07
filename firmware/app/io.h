/* E/S de la carte basse : 4 entrées optocouplées (comptage), 2 sorties MOSFET. */
#ifndef IO_H
#define IO_H
#include <stdint.h>
#include <stdbool.h>
#include "board.h"

void     io_init(void);
void     io_poll(void);
bool     io_input(unsigned i);            /* 0..BOARD_NUM_INPUTS-1, true = actif */
uint32_t io_counter(unsigned i);
void     io_output_set(unsigned i, bool on);
bool     io_output_get(unsigned i);
/* Masque des changements depuis le dernier appel :
 * bits 0-3 entrées, bits 4-7 compteurs, bits 8-9 sorties */
uint32_t io_take_changes(void);
#endif
