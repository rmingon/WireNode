/* Sections communes bootloader / application (inclus après MEMORY). */
ENTRY(_start)

SECTIONS
{
    .vector :
    {
        KEEP(*(.vector))
        . = ALIGN(4);
    } >FLASH

    .text :
    {
        *(.text.reset)
        *(.text .text.*)
        *(.rodata .rodata.*)
        *(.srodata .srodata.*)
        . = ALIGN(4);
    } >FLASH

    .init_array :
    {
        PROVIDE_HIDDEN(__init_array_start = .);
        KEEP(*(SORT_BY_INIT_PRIORITY(.init_array.*)))
        KEEP(*(.init_array))
        PROVIDE_HIDDEN(__init_array_end = .);
    } >FLASH

    .data : ALIGN(4)
    {
        _data_vma = .;
        *(.data .data.*)
        . = ALIGN(8);
        PROVIDE(__global_pointer$ = . + 0x800);
        *(.sdata .sdata.*)
        . = ALIGN(4);
        _edata = .;
    } >RAM AT>FLASH
    _data_lma = LOADADDR(.data);

    .bss (NOLOAD) : ALIGN(4)
    {
        _sbss = .;
        *(.sbss .sbss.*)
        *(.bss .bss.*)
        *(COMMON)
        . = ALIGN(4);
        _ebss = .;
    } >RAM

    PROVIDE(end = _ebss);
    PROVIDE(__heap_start = _ebss);
    _eusrstack = ORIGIN(RAM) + LENGTH(RAM);
    PROVIDE(__heap_end = _eusrstack - __stack_size);
    PROVIDE(__stack = _eusrstack);

    /* Taille du binaire (pour l'en-tête d'image OTA) */
    _image_end = LOADADDR(.data) + SIZEOF(.data);

    ASSERT(_ebss + __stack_size <= _eusrstack, "RAM pleine")
}
