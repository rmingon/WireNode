"""Schéma de la carte haute WireNode v1 (génération initiale)."""
from schlib import Sheet, make_ic

FP_R0402 = "Resistor_SMD:R_0402_1005Metric"
FP_R0603 = "Resistor_SMD:R_0603_1608Metric"
FP_C0402 = "Capacitor_SMD:C_0402_1005Metric"
FP_C0603 = "Capacitor_SMD:C_0603_1608Metric"
FP_C0805 = "Capacitor_SMD:C_0805_2012Metric"
FP_C1206 = "Capacitor_SMD:C_1206_3216Metric"
FP_LED = "LED_SMD:LED_0603_1608Metric"

B, PI, PO, PS, IN, OUT = "bidirectional", "power_in", "power_out", "passive", "input", "output"

# ------------------------------------------------------------ CH32V317WCU6
# Brochage : DS CH32V303/305/307/317 V3.6, QFN68 (colonne CH32V317WCU6). EP = VSS (pad 69).
make_ic("CH32V317WCU6", "U", value="CH32V317WCU6",
        left=[("50", "VDD_2", PI), ("68", "VDD_3", PI), ("36", "VIO_1", PI), ("51", "VIO_2", PI),
              ("67", "VIO_3", PI), ("18", "VIO_4", PI), ("13", "VDDA", PI), ("35", "VDD_ETH", PI),
              ("1", "VBAT", PI), ("30", "VDDK", PS), None,
              ("7", "NRST", B), ("63", "BOOT0", IN), ("5", "PD0/OSC_IN", B), ("6", "PD1/OSC_OUT", B), None,
              ("31", "MDITP", B), ("32", "MDITN", B), ("33", "MDIRP", B), ("34", "MDIRN", B),
              ("28", "LED0", OUT), ("29", "LED1", OUT), None,
              ("8", "PC0", B), ("9", "PC1", B), ("10", "PC2", B), ("11", "PC3", B), ("23", "PC4", B),
              ("24", "PC5", B), ("54", "PC10", B), ("55", "PC11", B), ("56", "PC12", B), ("2", "PC13", B),
              ("3", "PC14", B), ("4", "PC15", B), ("57", "PD2", B), ("66", "PE0", B), None,
              ("12", "VSSA", PI), ("49", "VSS_2", PI), ("69", "VSS(EP)", PI)],
        right=[("14", "PA0", B), ("15", "PA1", B), ("16", "PA2/U2_TX", B), ("17", "PA3/U2_RX", B),
               ("19", "PA4", B), ("20", "PA5", B), ("21", "PA6", B), ("22", "PA7", B),
               ("43", "PA8", B), ("44", "PA9/U1_TX", B), ("45", "PA10/U1_RX", B), ("46", "PA11/USB_DM", B),
               ("47", "PA12/USB_DP", B), ("48", "PA13/SWDIO", B), ("52", "PA14/SWCLK", B), ("53", "PA15", B),
               None,
               ("25", "PB0/T3C3", B), ("26", "PB1/T3C4", B), ("27", "PB2/BOOT1", B), ("58", "PB3", B),
               ("59", "PB4", B), ("60", "PB5", B), ("61", "PB6", B), ("62", "PB7", B),
               ("64", "PB8/I2C1_SCL", B), ("65", "PB9/I2C1_SDA", B), ("42", "PB10/U3_TX", B),
               ("41", "PB11", B), ("37", "PB12", B), ("38", "PB13/SPI2_SCK", B), ("39", "PB14/SPI2_MISO", B),
               ("40", "PB15/SPI2_MOSI", B)],
        footprint="Package_DFN_QFN:QFN-68-1EP_8x8mm_P0.4mm_EP5.2x5.2mm",
        datasheet="https://www.wch-ic.com/products/CH32V307.html",
        description="MCU RISC-V 144 MHz, MAC + PHY Ethernet 10/100 intégré, QFN-68 8x8")

make_ic("H1102NL", "T", value="H1102NLT",
        left=[("1", "TD+", PS), ("2", "TDCT", PS), ("3", "TD-", PS), None, ("6", "RD+", PS), ("7", "RDCT", PS),
              ("8", "RD-", PS), None, ("4", "NC", PS), ("5", "NC", PS)],
        right=[("16", "TX+", PS), ("15", "CMT", PS), ("14", "TX-", PS), None, ("11", "RX+", PS), ("10", "CMR", PS),
               ("9", "RX-", PS), None, ("13", "NC", PS), ("12", "NC", PS)],
        footprint="Transformer_SMD:Transformer_Pulse_H1100NL",
        datasheet="https://productfinder.pulseelectronics.com/api/open/part-attachments/datasheet/H1102NL",
        description="Transformateur LAN 10/100 1CT:1CT (clone DEXU H1102NLT)")

make_ic("RJ45_8P8C_LED", "J", value="RJ45 vertical LED",
        left=[("1", "1 TX+", PS), ("2", "2 TX-", PS), ("3", "3 RX+", PS), ("6", "6 RX-", PS), None,
              ("4", "4", PS), ("5", "5", PS), ("7", "7", PS), ("8", "8", PS)],
        right=[("9", "LED1_A", PS), ("10", "LED1_K", PS), ("11", "LED2_A", PS), ("12", "LED2_K", PS), None,
               ("SH", "SHIELD", PS)],
        footprint="WireNode:RJ45_Vertical_Envelope",
        description="RJ45 vertical (top-entry) 8P8C sans magnétiques, 2 LED. Brochage LED à vérifier (C25168874)")

make_ic("ME6211C33M5G", "U", value="ME6211C33M5G",
        left=[("1", "VIN", PI), ("3", "CE", IN)], right=[("5", "VOUT", PO), ("4", "NC", "no_connect")],
        bottom=[("2", "GND", PI)], footprint="Package_TO_SOT_SMD:SOT-23-5",
        description="LDO 3,3 V 500 mA")

make_ic("24AA02E48-OT", "U", value="24AA02E48T-I/OT",
        left=[("3", "SDA", B), ("1", "SCL", IN)], right=[("4", "VCC", PI), ("5", "NC", "no_connect")],
        bottom=[("2", "VSS", PI)], footprint="Package_TO_SOT_SMD:SOT-23-5",
        datasheet="https://ww1.microchip.com/downloads/en/DeviceDoc/24AA02E48-24AA025E48-24AA02E64-24AA025E64-Data-Sheet-20002124H.pdf",
        description="EEPROM I2C 2 kbit avec EUI-48 (adresse MAC)")

make_ic("PSM712", "D", value="PSM712",
        left=[("1", "IO1", PS), ("2", "IO2", PS)], bottom=[("3", "GND", PS)],
        footprint="Package_TO_SOT_SMD:SOT-23", description="TVS RS485 asymétrique -7/+12 V")

def build(path):
    s = Sheet("wirenode-upper", "WireNode v1 — carte haute",
              paper="A1", comments=(
                  "Bornes carte haute : J3 = V+, GND, RS485 A, RS485 B ; J4 = GND (RS485), 1W 3V3, 1W DQ, GND",
                  "VIN_P (protégé PTC + TVS) descend vers la carte basse ; +5V_HDR remonte du buck",
                  "Points à valider : terminaisons PHY (EVT WCH), brochage LED du RJ45, empreinte J7"))

    # ================================================= alimentation
    s.box("Entrée 9-30 V (bornier J3) + protections, OR-ing 5 V, LDO 3,3 V", 15, 15, 235, 115)
    s.comp("J3", "Connector:Screw_Terminal_01x04", "ML254-5-V-L (V+, GND, A, B)", (45, 55),
           {"1": "TV+", "2": "GND", "3": "RS485_A", "4": "RS485_B"},
           fp="WireNode:Euroclamp_ML254-5-V-L_1x04_P5.00mm")
    s.comp("F10", "Device:Polyfuse", "mSMD050-33V", (55, 40), {"1": "TV+", "2": "VIN_P"}, rot=90,
           fp="Fuse:Fuse_1812_4532Metric", lcsc="C70112")
    s.comp("D10", "Device:D_Zener", "SMAJ33A (TVS)", (75, 55), {"1": "VIN_P", "2": "GND"}, rot=90,
           fp="Diode_SMD:D_SMA", lcsc="C113966")
    s.text("Inversion : la TVS conduit en direct, la PTC déclenche.", (20, 75))
    s.text("SS34 + buck 5 V sur la carte basse.", (20, 80))
    s.comp("D2", "Device:D_Schottky", "B5819W", (120, 35), {"1": "+5V", "2": "+5V_HDR"}, rot=180,
           fp="Diode_SMD:D_SOD-123", lcsc="C8598")
    s.comp("D3", "Device:D_Schottky", "B5819W", (120, 50), {"1": "+5V", "2": "VBUS"}, rot=180,
           fp="Diode_SMD:D_SOD-123", lcsc="C8598")
    s.comp("C20", "Device:C", "10u 10V", (140, 65), {"1": "+5V", "2": "GND"}, fp=FP_C0805)
    s.comp("U5", "WireNode:ME6211C33M5G", "ME6211C33M5G", (170, 55),
           {"1": "+5V", "3": "+5V", "5": "+3V3", "4": None, "2": "GND"},
           fp="Package_TO_SOT_SMD:SOT-23-5", lcsc="C82942")
    s.comp("C21", "Device:C", "10u 10V", (200, 65), {"1": "+3V3", "2": "GND"}, fp=FP_C0805)
    s.comp("C22", "Device:C", "100n", (212, 65), {"1": "+3V3", "2": "GND"}, fp=FP_C0402)
    s.flag("VIN_P", (95, 25))
    s.flag("+5V", (150, 25))
    s.flag("GND", (220, 25))
    s.text("Conso 3V3 estimée < 200 mA (PHY 100M actif) : ME6211 500 mA, dissipation 0,3 W max sous 5 V.", (20, 110))

    # ================================================= découplage MCU
    s.box("Découplage CH32V317 (un 100 nF par broche VDD/VIO, au plus près)", 245, 15, 455, 115)
    x = 255
    for i, ref in enumerate(["C30", "C31", "C32", "C33", "C34", "C35"]):
        s.comp(ref, "Device:C", "100n", (x + i * 10, 50), {"1": "+3V3", "2": "GND"}, fp=FP_C0402)
    s.comp("C36", "Device:C", "10u", (x + 60, 50), {"1": "+3V3", "2": "GND"}, fp=FP_C0805)
    s.comp("FB1", "Device:FerriteBead", "600R@100MHz", (335, 40), {"1": "+3V3", "2": "+3V3A"}, rot=90,
           fp="Inductor_SMD:L_0603_1608Metric")
    s.comp("C37", "Device:C", "100n", (350, 55), {"1": "+3V3A", "2": "GND"}, fp=FP_C0402)
    s.comp("C38", "Device:C", "1u", (360, 55), {"1": "+3V3A", "2": "GND"}, fp=FP_C0402)
    s.comp("FB2", "Device:FerriteBead", "600R@100MHz", (380, 40), {"1": "+3V3", "2": "+3V3_ETH"}, rot=90,
           fp="Inductor_SMD:L_0603_1608Metric")
    s.comp("C39", "Device:C", "100n", (400, 55), {"1": "+3V3_ETH", "2": "GND"}, fp=FP_C0402)
    s.comp("C40", "Device:C", "4u7", (410, 55), {"1": "+3V3_ETH", "2": "GND"}, fp=FP_C0603)
    s.comp("C41", "Device:C", "1u", (425, 55), {"1": "VDDK", "2": "GND"}, fp=FP_C0402)
    s.comp("C42", "Device:C", "100n", (440, 55), {"1": "+3V3", "2": "GND"}, fp=FP_C0402)
    s.text("VDD_ETH 3,2-3,45 V : 1-4,7 µF + 100 nF. VDDK : 1 µF. VBAT relié au 3V3 (C42).", (255, 80))
    s.flag("+3V3A", (345, 90))
    s.flag("+3V3_ETH", (395, 90))

    # ================================================= MCU
    s.box("MCU CH32V317WCU6", 245, 125, 455, 325)
    mcu = {
        "50": "+3V3", "68": "+3V3", "36": "+3V3", "51": "+3V3", "67": "+3V3", "18": "+3V3",
        "13": "+3V3A", "35": "+3V3_ETH", "1": "+3V3", "30": "VDDK",
        "7": "NRST", "63": "BOOT0", "5": "OSC_IN", "6": "OSC_OUT",
        "31": "MDITP", "32": "MDITN", "33": "MDIRP", "34": "MDIRN", "28": "ETH_LED0", "29": "ETH_LED1",
        "8": "IN1", "9": "IN2", "10": "IN3", "11": "IN4", "23": "LED_STATUS", "24": "LED_LINK",
        "54": None, "55": None, "56": None, "2": "BTN", "3": None, "4": None, "57": None, "66": None,
        "12": "GND", "49": "GND", "69": "GND",
        "14": None, "15": "RS485_DE", "16": "RS485_DI", "17": "RS485_RO",
        "19": "LED_IN1", "20": "LED_IN2", "21": "LED_IN3", "22": "LED_IN4",
        "43": None, "44": "DBG_TX", "45": "DBG_RX", "46": "USB_DM", "47": "USB_DP",
        "48": "SWDIO", "52": "SWCLK", "53": None,
        "25": "OUT1_G", "26": "OUT2_G", "27": "BOOT1", "58": None, "59": None, "60": None, "61": None,
        "62": None, "64": "I2C_SCL", "65": "I2C_SDA", "42": "OW_DQ", "41": None, "37": "FLASH_CS",
        "38": "SPI_SCK", "39": "SPI_MISO", "40": "SPI_MOSI",
    }
    s.comp("U1", "WireNode:CH32V317WCU6", "CH32V317WCU6", (350, 225), mcu,
           fp="Package_DFN_QFN:QFN-68-1EP_8x8mm_P0.4mm_EP5.2x5.2mm", lcsc="C49188393", stub=5.08)

    # ================================================= horloge / reset / boot
    s.box("Horloge HSE 8 MHz, reset, boot", 15, 125, 235, 195)
    s.comp("Y1", "Device:Crystal", "8MHz 20pF", (60, 150), {"1": "OSC_IN", "2": "OSC_OUT"},
           fp="Crystal:Crystal_SMD_5032-2Pin_5.0x3.2mm", lcsc="C115962")
    s.comp("C43", "Device:C", "30p", (45, 170), {"1": "OSC_IN", "2": "GND"}, fp=FP_C0402)
    s.comp("C44", "Device:C", "30p", (75, 170), {"1": "OSC_OUT", "2": "GND"}, fp=FP_C0402)
    s.text("CL 20 pF : 2 x (20 - ~5 pF parasites) = 30 pF, à ajuster à la mise au point.", (20, 190))
    s.comp("C45", "Device:C", "100n", (110, 160), {"1": "NRST", "2": "GND"}, fp=FP_C0402)
    s.comp("R40", "Device:R", "10k", (135, 160), {"1": "BOOT0", "2": "GND"}, fp=FP_R0402)
    s.comp("JP1", "Jumper:SolderJumper_2_Open", "BOOT0 (ISP USB)", (160, 145), {"1": "+3V3", "2": "BOOT0"},
           fp="Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm")
    s.comp("R41", "Device:R", "10k", (200, 160), {"1": "BOOT1", "2": "GND"}, fp=FP_R0402)
    s.text("NRST : pull-up interne.", (100, 180))

    # ================================================= USB-C / debug
    s.box("USB-C interne (dev, flash, console) + debug SWD / UART", 15, 205, 235, 325)
    usb = {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND",
           "A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS",
           "A5": "USB_CC1", "B5": "USB_CC2", "A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DM", "B7": "USB_DM",
           "A8": None, "B8": None, "S1": "GND"}
    s.comp("J2", "Connector:USB_C_Receptacle_USB2.0_16P", "USB-C 16P", (45, 255), usb,
           fp="Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12", lcsc="C5178539")
    s.comp("R42", "Device:R", "5k1", (95, 255), {"1": "USB_CC1", "2": "GND"}, fp=FP_R0402)
    s.comp("R43", "Device:R", "5k1", (110, 255), {"1": "USB_CC2", "2": "GND"}, fp=FP_R0402)
    s.comp("J9", "Connector_Generic:Conn_01x06", "Debug (WCH-LinkE)", (170, 255),
           {"1": "+3V3", "2": "SWDIO", "3": "SWCLK", "4": "DBG_TX", "5": "DBG_RX", "6": "GND"},
           fp="Connector_PinHeader_1.27mm:PinHeader_1x06_P1.27mm_Vertical", dnp=True)
    s.text("USB-C interne : pas d'ESD (connecteur non accessible boîtier fermé).", (20, 315))
    s.text("J9 non peuplé : pastilles pour pogo / WCH-LinkE.", (130, 290))

    # ================================================= mémoire
    s.box("Flash SPI W25Q16 (OTA A/B) + EEPROM EUI-48 (MAC)", 15, 335, 235, 405)
    s.comp("U2", "Memory_Flash:W25Q32JVSS", "W25Q16JVSNIQ", (60, 365),
           {"1": "FLASH_CS", "2": "SPI_MISO", "3": "FLASH_WP", "4": "GND", "5": "SPI_MOSI", "6": "SPI_SCK",
            "7": "FLASH_HOLD", "8": "+3V3"},
           fp="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", lcsc="C2456211",
           fields_at={"Reference": (8.89, -2.54), "Value": (8.89, 0)})
    s.comp("R44", "Device:R", "10k", (100, 360), {"1": "+3V3", "2": "FLASH_CS"}, fp=FP_R0402)
    s.comp("R45", "Device:R", "10k", (112, 360), {"1": "+3V3", "2": "FLASH_WP"}, fp=FP_R0402)
    s.comp("R46", "Device:R", "10k", (124, 360), {"1": "+3V3", "2": "FLASH_HOLD"}, fp=FP_R0402)
    s.comp("C46", "Device:C", "100n", (136, 360), {"1": "+3V3", "2": "GND"}, fp=FP_C0402)
    s.comp("U3", "WireNode:24AA02E48-OT", "24AA02E48T-I/OT", (175, 365),
           {"3": "I2C_SDA", "1": "I2C_SCL", "4": "+3V3", "5": None, "2": "GND"},
           fp="Package_TO_SOT_SMD:SOT-23-5", lcsc="C38987")
    s.comp("R47", "Device:R", "4k7", (205, 360), {"1": "+3V3", "2": "I2C_SCL"}, fp=FP_R0402)
    s.comp("R48", "Device:R", "4k7", (215, 360), {"1": "+3V3", "2": "I2C_SDA"}, fp=FP_R0402)
    s.comp("C47", "Device:C", "100n", (225, 360), {"1": "+3V3", "2": "GND"}, fp=FP_C0402)

    # ================================================= Ethernet
    s.box("Ethernet 10/100 : transfo 1CT:1CT discret + RJ45 vertical (PoE-ready)", 465, 15, 760, 175)
    s.comp("T1", "WireNode:H1102NL", "H1102NLT", (540, 70),
           {"1": "MDITP", "2": "ETH_TCT", "3": "MDITN", "6": "MDIRP", "7": "ETH_RCT", "8": "MDIRN",
            "4": None, "5": None, "16": "ETH_TX+", "15": "POE_CT12", "14": "ETH_TX-",
            "11": "ETH_RX+", "10": "POE_CT36", "9": "ETH_RX-", "13": None, "12": None},
           fp="Transformer_SMD:Transformer_Pulse_H1100NL", lcsc="C20623173")
    s.comp("C50", "Device:C", "100n", (485, 115), {"1": "ETH_TCT", "2": "GND"}, fp=FP_C0402)
    s.comp("C51", "Device:C", "100n", (495, 115), {"1": "ETH_RCT", "2": "GND"}, fp=FP_C0402)
    s.comp("R50", "Device:R", "0R", (510, 115), {"1": "+3V3_ETH", "2": "ETH_TCT"}, fp=FP_R0402, dnp=True)
    s.comp("R51", "Device:R", "0R", (520, 115), {"1": "+3V3_ETH", "2": "ETH_RCT"}, fp=FP_R0402, dnp=True)
    s.text("Points milieux côté PHY : 100 nF à la masse. R50/R51 (NC) si le PHY WCH demande", (470, 140))
    s.text("une polarisation 3V3 (driver en mode courant) : à valider sur l'EVT CH32V317.", (470, 145))
    s.comp("J7", "WireNode:RJ45_8P8C_LED", "RJ45 vertical LED", (700, 70),
           {"1": "ETH_TX+", "2": "ETH_TX-", "3": "ETH_RX+", "6": "ETH_RX-", "4": "POE_SP45", "5": "POE_SP45",
            "7": "POE_SP78", "8": "POE_SP78", "9": "RJ_LED1_A", "10": "ETH_LED0", "11": "RJ_LED2_A",
            "12": "ETH_LED1", "SH": "GND"},
           fp="WireNode:RJ45_Vertical_Envelope", lcsc="C25168874")
    s.comp("R52", "Device:R", "1k", (745, 45), {"1": "+3V3", "2": "RJ_LED1_A"}, fp=FP_R0402)
    s.comp("R53", "Device:R", "1k", (755, 45), {"1": "+3V3", "2": "RJ_LED2_A"}, fp=FP_R0402)
    # Bob Smith compatible PoE : 75R + 10 nF par paire, 1 nF 2 kV commun
    for i, net in enumerate(["POE_CT12", "POE_CT36", "POE_SP45", "POE_SP78"]):
        xx = 590 + i * 14
        s.comp("R%d" % (54 + i), "Device:R", "75R", (xx, 115), {"1": net, "2": "BS%d" % (i + 1)}, fp=FP_R0603)
        s.comp("C%d" % (52 + i), "Device:C", "10n 100V", (xx, 145), {"1": "BS%d" % (i + 1), "2": "ETH_BS"},
               fp=FP_C0603)
    s.comp("C56", "Device:C", "1n 2kV", (655, 145), {"1": "ETH_BS", "2": "GND"}, fp=FP_C1206)
    s.comp("J8", "Connector_Generic:Conn_01x04", "Zone PoE v2 (NC)", (720, 130),
           {"1": "POE_CT12", "2": "POE_CT36", "3": "POE_SP45", "4": "POE_SP78"},
           fp="Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical", dnp=True)
    s.text("Terminaison Bob Smith découplée (10 nF par paire) : compatible avec un PD 802.3af en v2.", (470, 160))
    s.text("Points milieux ligne et paires libres routés vers J8 (zone PD non peuplée).", (470, 165))

    # ================================================= RS485
    s.box("RS485 (Modbus RTU maître)", 465, 185, 760, 265)
    s.comp("U4", "Interface_UART:SP3485EN", "SP3485EN-L/TR", (520, 225),
           {"1": "RS485_RO", "2": "RS485_DE", "3": "RS485_DE", "4": "RS485_DI", "5": "GND",
            "6": "RS485_A", "7": "RS485_B", "8": "+3V3"},
           fp="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", lcsc="C8963",
           fields_at={"Reference": (-10.16, -15.24), "Value": (-10.16, -12.7)})
    s.comp("R60", "Device:R", "10k", (485, 245), {"1": "RS485_DE", "2": "GND"}, fp=FP_R0402)
    s.comp("C60", "Device:C", "100n", (555, 205), {"1": "+3V3", "2": "GND"}, fp=FP_C0402)
    s.comp("R61", "Device:R", "560R", (585, 225), {"1": "+3V3", "2": "RS485_A"}, fp=FP_R0603, dnp=True)
    s.comp("R62", "Device:R", "560R", (600, 225), {"1": "RS485_B", "2": "GND"}, fp=FP_R0603, dnp=True)
    s.comp("JP2", "Jumper:SolderJumper_2_Open", "Terminaison", (630, 215), {"1": "RS485_A", "2": "RS485_TERM"},
           fp="Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm")
    s.comp("R63", "Device:R", "120R", (650, 230), {"1": "RS485_TERM", "2": "RS485_B"}, fp=FP_R0603)
    s.comp("D1", "WireNode:PSM712", "PSM712", (700, 225), {"1": "RS485_A", "2": "RS485_B", "3": "GND"},
           fp="Package_TO_SOT_SMD:SOT-23", lcsc="C32677")
    s.text("R61/R62 (NC) : polarisation du bus si aucun autre équipement ne la fournit.", (470, 260))

    # ================================================= 1-Wire
    s.box("1-Wire (bornier J4)", 465, 275, 760, 345)
    s.comp("J4", "Connector:Screw_Terminal_01x04", "ML254-5-V-L (GND, 3V3, DQ, GND)", (480, 310),
           {"1": "GND", "2": "OW_3V3", "3": "OW_DQ", "4": "GND"},
           fp="WireNode:Euroclamp_ML254-5-V-L_1x04_P5.00mm")
    s.comp("F1", "Device:Polyfuse", "50mA", (530, 300), {"1": "+3V3", "2": "OW_3V3"}, rot=90,
           fp="Fuse:Fuse_1206_3216Metric", lcsc="C20797")
    s.comp("R64", "Device:R", "4k7", (560, 310), {"1": "+3V3", "2": "OW_DQ"}, fp=FP_R0402)
    s.comp("D4", "Power_Protection:SRV05-4", "SRV05-4", (620, 310),
           {"1": "OW_DQ", "2": "GND", "3": None, "4": None, "5": "OW_3V3", "6": None},
           fp="Package_TO_SOT_SMD:SOT-23-6", lcsc="C13612",
           fields_at={"Reference": (8.89, -5.08), "Value": (8.89, -2.54)})
    s.text("DQ sur PB10 (USART3_TX en half-duplex open-drain).", (470, 340))

    # ================================================= header + entrées
    s.box("Liaison carte basse J6 (femelle 2x6 H 8,5, alvéole 12 bouchée)", 465, 355, 760, 440)
    hdr = {"1": "VIN_P", "2": "GND", "3": "GND", "4": "+5V_HDR", "5": "IN1", "6": "IN2",
           "7": "IN3", "8": "IN4", "9": "OUT1_G", "10": "OUT2_G", "11": "GND", "12": None}
    s.comp("J6", "Connector_Generic:Conn_02x06_Odd_Even", "Femelle 2x6 H8.5", (510, 395), hdr,
           fp="WireNode:PinSocket_2x06_P2.54mm_Vertical_Key12", lcsc="C2897407", stub=7.62)
    for i in range(4):
        s.comp("R%d" % (65 + i), "Device:R", "10k", (590 + i * 14, 395), {"1": "+3V3", "2": "IN%d" % (i + 1)},
               fp=FP_R0402)
    s.comp("C61", "Device:C", "10u 10V", (660, 395), {"1": "+5V_HDR", "2": "GND"}, fp=FP_C0805)
    s.flag("+5V_HDR", (690, 375))

    # ================================================= LEDs / bouton
    s.box("Face avant : LEDs + bouton (court = reboot, long = reset réseau)", 245, 335, 455, 448)
    leds = [("D5", "LED_STATUS", "Etat"), ("D6", "LED_LINK", "Link"), ("D7", "LED_IN1", "IN1"),
            ("D8", "LED_IN2", "IN2"), ("D9", "LED_IN3", "IN3"), ("D10L", "LED_IN4", "IN4"),
            ("D11L", "OUT1_G", "OUT1"), ("D12L", "OUT2_G", "OUT2")]
    for i, (ref, net, lab) in enumerate(leds):
        xx = 255 + i * 18
        ref = {"D10L": "D13", "D11L": "D14", "D12L": "D15"}.get(ref, ref)
        s.comp("R%d" % (70 + i), "Device:R", "1k", (xx, 366), {"1": net, "2": "LEDA%d" % (i + 1)}, fp=FP_R0402)
        s.comp(ref, "Device:LED", "LED " + lab, (xx, 400), {"2": "LEDA%d" % (i + 1), "1": "GND"}, rot=90,
               fp=FP_LED)
    s.comp("SW1", "Switch:SW_Push", "TS-1187A", (270, 428), {"1": "BTN", "2": "GND"},
           fp="Button_Switch_SMD:SW_SPST_TL3342", lcsc="C318884")
    s.comp("R78", "Device:R", "10k", (300, 428), {"1": "+3V3", "2": "BTN"}, fp=FP_R0402)
    s.comp("C62", "Device:C", "100n", (315, 428), {"1": "BTN", "2": "GND"}, fp=FP_C0402)
    s.text("LED OUT1/OUT2 pilotées par la grille : elles suivent l'état réel de la commande.", (330, 442))
    s.save(path)
    return s

if __name__ == "__main__":
    import sys
    build(sys.argv[1])
