#ifndef LWIP_ARCH_CC_H
#define LWIP_ARCH_CC_H
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

#define LWIP_PLATFORM_DIAG(x)   do { printf x; } while (0)
#define LWIP_PLATFORM_ASSERT(x) do { printf("lwIP assert: %s (%s:%d)\n", x, __FILE__, __LINE__); \
                                     for (;;) { } } while (0)   /* le watchdog redémarre */

uint32_t board_random(void);
#define LWIP_RAND()             board_random()
#define LWIP_NO_UNISTD_H        1
#endif
