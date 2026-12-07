/* Redirection stdio picolibc vers la console série. */
#include <stdio.h>
#include "board.h"

static int con_putc(char c, FILE *f)
{
    (void)f;
    if (c == '\n') board_console_putc('\r');
    board_console_putc(c);
    return (unsigned char)c;
}

static int con_getc(FILE *f)
{
    (void)f;
    int c = board_console_getc();
    return c < 0 ? EOF : c;
}

static FILE s_stdio = FDEV_SETUP_STREAM(con_putc, con_getc, NULL, _FDEV_SETUP_RW);
FILE *const stdin  = &s_stdio;
FILE *const stdout = &s_stdio;
FILE *const stderr = &s_stdio;
