INCLUDE memory.ld
__stack_size = 4096;
MEMORY
{
    FLASH (rx)  : ORIGIN = APP_ORIGIN, LENGTH = APP_LENGTH
    RAM   (xrw) : ORIGIN = RAM_ORIGIN, LENGTH = RAM_LENGTH
}
INCLUDE sections.ld
