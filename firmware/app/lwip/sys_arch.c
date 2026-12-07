#include "lwip/sys.h"
#include "board.h"

u32_t sys_now(void) { return board_millis(); }
