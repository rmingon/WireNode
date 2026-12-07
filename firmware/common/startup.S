/*
 * Démarrage CH32V317 (cœur QingKe V4F), commun au bootloader et à l'application.
 *
 * - Table des vecteurs en mode « adresse absolue » (mtvec = base | 3) placée
 *   en tête d'image : l'entrée 0 est un saut vers _reset. Le bootloader saute
 *   donc simplement à l'adresse de base de l'application.
 * - HPE (empilement matériel) et imbrication désactivés (INTSYSCR = 0) : les
 *   ISR utilisent l'attribut standard __attribute__((interrupt("machine"))),
 *   compatible avec un GCC upstream (pas besoin de « WCH-Interrupt-fast »).
 */
    .section .vector, "ax", @progbits
    .global _start
    .option push
    .option norvc
_start:
_vector_base:
    j       _reset                  /* 0 */
    .word   0                       /* 1 */
    .word   NMI_Handler             /* 2 */
    .word   HardFault_Handler       /* 3 */
    .word   0                       /* 4 */
    .word   Default_Handler         /* 5 */
    .word   0                       /* 6 */
    .word   0                       /* 7 */
    .word   Default_Handler         /* 8 */
    .word   Default_Handler         /* 9 */
    .word   0                       /* 10 */
    .word   0                       /* 11 */
    .word   SysTick_Handler         /* 12 */
    .word   0                       /* 13 */
    .word   SW_Handler              /* 14 */
    .word   0                       /* 15 */
    .word   Default_Handler         /* 16 */
    .word   Default_Handler         /* 17 */
    .word   Default_Handler         /* 18 */
    .word   Default_Handler         /* 19 */
    .word   Default_Handler         /* 20 */
    .word   Default_Handler         /* 21 */
    .word   EXTI0_IRQHandler        /* 22 */
    .word   EXTI1_IRQHandler        /* 23 */
    .word   EXTI2_IRQHandler        /* 24 */
    .word   EXTI3_IRQHandler        /* 25 */
    .word   EXTI4_IRQHandler        /* 26 */
    .word   Default_Handler         /* 27 */
    .word   Default_Handler         /* 28 */
    .word   Default_Handler         /* 29 */
    .word   Default_Handler         /* 30 */
    .word   Default_Handler         /* 31 */
    .word   Default_Handler         /* 32 */
    .word   Default_Handler         /* 33 */
    .word   Default_Handler         /* 34 */
    .word   Default_Handler         /* 35 */
    .word   Default_Handler         /* 36 */
    .word   Default_Handler         /* 37 */
    .word   Default_Handler         /* 38 */
    .word   EXTI9_5_IRQHandler      /* 39 */
    .word   Default_Handler         /* 40 */
    .word   Default_Handler         /* 41 */
    .word   Default_Handler         /* 42 */
    .word   Default_Handler         /* 43 */
    .word   TIM2_IRQHandler         /* 44 */
    .word   Default_Handler         /* 45 */
    .word   Default_Handler         /* 46 */
    .word   Default_Handler         /* 47 */
    .word   Default_Handler         /* 48 */
    .word   Default_Handler         /* 49 */
    .word   Default_Handler         /* 50 */
    .word   Default_Handler         /* 51 */
    .word   Default_Handler         /* 52 */
    .word   USART1_IRQHandler       /* 53 */
    .word   USART2_IRQHandler       /* 54 */
    .word   Default_Handler         /* 55 */
    .word   EXTI15_10_IRQHandler    /* 56 */
    .word   Default_Handler         /* 57 */
    .word   Default_Handler         /* 58 */
    .word   Default_Handler         /* 59 */
    .word   Default_Handler         /* 60 */
    .word   Default_Handler         /* 61 */
    .word   Default_Handler         /* 62 */
    .word   Default_Handler         /* 63 */
    .word   Default_Handler         /* 64 */
    .word   Default_Handler         /* 65 */
    .word   Default_Handler         /* 66 */
    .word   Default_Handler         /* 67 */
    .word   Default_Handler         /* 68 */
    .word   Default_Handler         /* 69 */
    .word   Default_Handler         /* 70 */
    .word   Default_Handler         /* 71 */
    .word   Default_Handler         /* 72 */
    .word   Default_Handler         /* 73 */
    .word   Default_Handler         /* 74 */
    .word   Default_Handler         /* 75 */
    .word   Default_Handler         /* 76 */
    .word   ETH_IRQHandler          /* 77 */
    .word   Default_Handler         /* 78 */
    .word   Default_Handler         /* 79 */
    .word   Default_Handler         /* 80 */
    .word   Default_Handler         /* 81 */
    .word   Default_Handler         /* 82 */
    .word   Default_Handler         /* 83 */
    .word   Default_Handler         /* 84 */
    .word   Default_Handler         /* 85 */
    .word   Default_Handler         /* 86 */
    .word   Default_Handler         /* 87 */
    .word   Default_Handler         /* 88 */
    .word   Default_Handler         /* 89 */
    .word   Default_Handler         /* 90 */
    .word   Default_Handler         /* 91 */
    .word   Default_Handler         /* 92 */
    .word   Default_Handler         /* 93 */
    .word   Default_Handler         /* 94 */
    .word   Default_Handler         /* 95 */
    .word   Default_Handler         /* 96 */
    .word   Default_Handler         /* 97 */
    .word   Default_Handler         /* 98 */
    .word   Default_Handler         /* 99 */
    .word   Default_Handler         /* 100 */
    .word   Default_Handler         /* 101 */
    .word   Default_Handler         /* 102 */
    .word   Default_Handler         /* 103 */
    .option pop

    .section .text.reset, "ax", @progbits
    .global _reset
    .align  2
_reset:
    .option push
    .option norelax
    la      gp, __global_pointer$
    .option pop
    la      sp, _eusrstack

    /* copie .data */
    la      a0, _data_lma
    la      a1, _data_vma
    la      a2, _edata
1:  bgeu    a1, a2, 2f
    lw      t0, 0(a0)
    sw      t0, 0(a1)
    addi    a0, a0, 4
    addi    a1, a1, 4
    j       1b
2:  /* mise à zéro .bss */
    la      a0, _sbss
    la      a1, _ebss
3:  bgeu    a0, a1, 4f
    sw      zero, 0(a0)
    addi    a0, a0, 4
    j       3b
4:
    li      t0, 0x1f
    csrw    0xbc0, t0               /* CORECFGR : prédiction de branchement */
    csrw    0x804, zero             /* INTSYSCR : HPE et imbrication off */
    li      t0, 0x1880              /* MPP = M, MPIE = 1 (MIE après mret) */
    csrw    mstatus, t0
    la      t0, _vector_base
    ori     t0, t0, 3
    csrw    mtvec, t0

    call    SystemInit              /* SDK WCH : horloges (HSE 8 MHz) */
    la      t0, main
    csrw    mepc, t0
    mret

    .section .text.Default_Handler, "ax", @progbits
    .global Default_Handler
    .weak   Default_Handler
Default_Handler:
    j       Default_Handler

    .weak   NMI_Handler
    .set    NMI_Handler, Default_Handler
    .weak   HardFault_Handler
    .set    HardFault_Handler, Default_Handler
    .weak   SysTick_Handler
    .set    SysTick_Handler, Default_Handler
    .weak   SW_Handler
    .set    SW_Handler, Default_Handler
    .weak   EXTI0_IRQHandler
    .set    EXTI0_IRQHandler, Default_Handler
    .weak   EXTI1_IRQHandler
    .set    EXTI1_IRQHandler, Default_Handler
    .weak   EXTI2_IRQHandler
    .set    EXTI2_IRQHandler, Default_Handler
    .weak   EXTI3_IRQHandler
    .set    EXTI3_IRQHandler, Default_Handler
    .weak   EXTI4_IRQHandler
    .set    EXTI4_IRQHandler, Default_Handler
    .weak   EXTI9_5_IRQHandler
    .set    EXTI9_5_IRQHandler, Default_Handler
    .weak   TIM2_IRQHandler
    .set    TIM2_IRQHandler, Default_Handler
    .weak   USART1_IRQHandler
    .set    USART1_IRQHandler, Default_Handler
    .weak   USART2_IRQHandler
    .set    USART2_IRQHandler, Default_Handler
    .weak   EXTI15_10_IRQHandler
    .set    EXTI15_10_IRQHandler, Default_Handler
    .weak   ETH_IRQHandler
    .set    ETH_IRQHandler, Default_Handler
