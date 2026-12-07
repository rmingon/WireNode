INCLUDE memory.ld
__stack_size = 2048;
MEMORY
{
    FLASH (rx)  : ORIGIN = BOOT_ORIGIN, LENGTH = BOOT_LENGTH
    RAM   (xrw) : ORIGIN = RAM_ORIGIN,  LENGTH = RAM_LENGTH
}
INCLUDE sections.ld
