/* Carte mémoire interne CH32V317WCU6.
 * Option « FLASH-256K + RAM-64K » (octets utilisateur SRAM_CODE_MODE), comme
 * les exemples Ethernet WCH. À programmer une fois avec WCH-LinkUtility.
 * Les 224 Ko restants (zone lente) ne sont pas utilisés en v1.
 *
 *   0x00000000  bootloader   16 Ko
 *   0x00004000  application 240 Ko
 */
BOOT_ORIGIN = 0x00000000;
BOOT_LENGTH = 16K;
APP_ORIGIN  = 0x00004000;
APP_LENGTH  = 240K;
RAM_ORIGIN  = 0x20000000;
RAM_LENGTH  = 64K;
