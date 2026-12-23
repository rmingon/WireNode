"""Schéma de la carte haute WireNode v1 (placement et fils)."""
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
        # broches regroupées par fonction, dans l'ordre où les fils partent vers chaque bloc
        top=[("1", "VBAT", PI), ("50", "VDD_2", PI), ("68", "VDD_3", PI), ("36", "VIO_1", PI), ("51", "VIO_2", PI),
             ("67", "VIO_3", PI), ("18", "VIO_4", PI), None, None, ("13", "VDDA", PI), None, None,
             ("35", "VDD_ETH", PI), None, None, ("30", "VDDK", PS), None],
        bottom=[("12", "VSSA", PI), ("49", "VSS_2", PI), ("69", "VSS(EP)", PI)],
        left=[None, None, None, None, ("46", "PA11/USB_DM", B), ("47", "PA12/USB_DP", B), None,
              ("48", "PA13/SWDIO", B), ("52", "PA14/SWCLK", B), ("44", "PA9/U1_TX", B), ("45", "PA10/U1_RX", B), None,
              ("5", "PD0/OSC_IN", B), None, None, ("6", "PD1/OSC_OUT", B), None, None, None, None,
              ("63", "BOOT0", IN), ("7", "NRST", B), ("27", "PB2/BOOT1", B), None,
              ("37", "PB12", B), ("38", "PB13/SPI2_SCK", B), ("40", "PB15/SPI2_MOSI", B), ("39", "PB14/SPI2_MISO", B), None,
              ("65", "PB9/I2C1_SDA", B), ("64", "PB8/I2C1_SCL", B), None,
              ("8", "PC0", B), ("9", "PC1", B), ("10", "PC2", B), ("11", "PC3", B),
              ("59", "PB4/T3C1", B), ("60", "PB5/T3C2", B), None,
              ("3", "PC14", B), ("4", "PC15", B), ("23", "PC4", B), ("24", "PC5", B), ("66", "PE0", B),
              ("25", "PB0/T3C3", B), ("62", "PB7", B), ("41", "PB11", B)],
        right=[None, None, None, None, ("29", "LED1", OUT), ("28", "LED0", OUT), None,
               ("33", "MDIRP", B), ("34", "MDIRN", B), None, ("31", "MDITP", B), ("32", "MDITN", B), None, None,
               ("17", "PA3/U2_RX", B), ("15", "PA1", B), None, None, ("16", "PA2/U2_TX", B), None, None,
               ("42", "PB10/U3_TX", B), None, None, ("2", "PC13", B), None,
               ("54", "PC10", B), ("55", "PC11", B), ("56", "PC12", B), ("57", "PD2", B), ("58", "PB3", B),
               ("61", "PB6", B), None, None, None, None, None, None, None,
               ("14", "PA0", B), ("19", "PA4", B), ("20", "PA5", B), ("21", "PA6", B), ("22", "PA7", B),
               ("43", "PA8", B), ("26", "PB1/T3C4", B), ("53", "PA15", B)],
        width=22 * 2.54,
        footprint="Package_DFN_QFN:QFN-68-1EP_8x8mm_P0.4mm_EP5.2x5.2mm",
        datasheet="https://www.wch-ic.com/products/CH32V307.html",
        description="MCU RISC-V 144 MHz, MAC + PHY Ethernet 10/100 intégré, QFN-68 8x8")

make_ic("LPJD1155BDNL", "J", value="LPJD1155BDNL",
        left=[("1", "TD+", PS), ("2", "TD-", PS), ("3", "TCT", PS), None, ("4", "RD+", PS), ("5", "RD-", PS),
              ("7", "RCT", PS), None, ("6", "GND (Bob Smith)", PS), ("8", "NC", "no_connect")],
        right=[("11", "LEDY_A", PS), ("12", "LEDY_K", PS), ("13", "LEDG_A", PS), ("14", "LEDG_K", PS), None,
               ("9", "PW+", PS), ("10", "PW-", PS), None, ("SH", "SHIELD", PS)],
        footprint="WireNode:RJ45_LINKPP_LPJD1155BDNL_Vertical",
        datasheet="https://atta.szlcsc.com/upload/public/pdf/source/20250709/80751FB9B1AF059C67481E426409E1A4.pdf",
        description="RJ45 vertical 1x1 a magnetiques integres 10/100 PoE (PW+/PW- = points milieux ligne), "
                    "terminaison Bob Smith interne, LED jaune (11-12) et verte (13-14), LINK-PP LPJD1155BDNL")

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
    s = Sheet("wirenode-upper", "WireNode v1 — carte haute", paper="A2", comments=(
        "J3 = V+, GND, RS485 A, B ; J4 = GND, 1W 3V3, 1W DQ, GND",
        "TV+ et VBUS descendent par J6, +3V3 remonte",
        "Alimentation (PTC, TVS, buck, OR-ing, LDO) : carte basse"))

    # ================================================================ MCU
    mcu = {
        "50": "+3V3", "68": "+3V3", "36": "+3V3", "51": "+3V3", "67": "+3V3", "18": "+3V3",
        "13": "+3V3A", "35": "+3V3_ETH", "1": "+3V3", "30": "VDDK",
        "7": "NRST", "63": "BOOT0", "5": "OSC_IN", "6": "OSC_OUT",
        "31": "MDITP", "32": "MDITN", "33": "MDIRP", "34": "MDIRN", "28": "ETH_LED0", "29": "ETH_LED1",
        "8": "IN1", "9": "IN2", "10": "IN3", "11": "IN4", "23": None, "24": None,
        "54": "LED_STATUS", "55": "LED_LINK", "56": "LED_IN1", "2": "BTN", "3": None, "4": None, "57": "LED_IN2", "66": None,
        "12": "GND", "49": "GND", "69": "GND",
        "14": None, "15": "RS485_DE", "16": "RS485_DI", "17": "RS485_RO",
        "19": None, "20": None, "21": None, "22": None,
        "43": None, "44": "DBG_TX", "45": "DBG_RX", "46": "USB_DM", "47": "USB_DP",
        "48": "SWDIO", "52": "SWCLK", "53": None,
        "25": None, "26": None, "27": "BOOT1", "58": "LED_IN3", "59": "OUT1_G", "60": "OUT2_G", "61": "LED_IN4",
        "62": None, "64": "I2C_SCL", "65": "I2C_SDA", "42": "OW_DQ", "41": None, "37": "FLASH_CS",
        "38": "SPI_SCK", "39": "SPI_MISO", "40": "SPI_MOSI",
    }
    s.comp("U1", "WireNode:CH32V317WCU6", "CH32V317WCU6", "46", (100, 46), mcu,
           fp="Package_DFN_QFN:QFN-68-1EP_8x8mm_P0.4mm_EP5.2x5.2mm", lcsc="C49188393",
           ref_at=(-11, -24.7, "l"), val_at=(-11, 24.8, "l"))
    s.wire("U1.12", (None, 91), (112, 91))
    s.wire("U1.69", (None, 91), (112, 91))
    s.wire("U1.49", (112, 92))
    s.power("GND", (112, 92))

    # ============================================= +3V3 du MCU et découplage
    s.title_("Alimentation du MCU : 100 nF par broche VDD / VIO", (52, 9))
    caps = [("C42", "100n"), ("C30", "100n"), ("C31", "100n"), ("C32", "100n"), ("C33", "100n"), ("C34", "100n"),
            ("C35", "100n"), ("C36", "10u")]
    for i, (ref, val) in enumerate(caps):
        x = 54 + 6 * i
        s.comp(ref, "Device:C", val, "1", (x, 15), {"1": "+3V3", "2": "GND"}, fp=FP_C0805 if val == "10u" else FP_C0402)
        s.wire((x, 13), ref + ".1")
        s.wire(ref + ".2", (x, 19))
    s.wire((54, 19), (96, 19))
    s.wire((75, 19), (75, 20))
    s.power("GND", (75, 20))
    s.comp("FB1", "Device:FerriteBead", "600R@100MHz", "1", (113, 14), {"1": "+3V3", "2": "+3V3A"},
           fp="Inductor_SMD:L_0603_1608Metric")
    s.comp("FB2", "Device:FerriteBead", "600R@100MHz", "1", (116, 23), {"1": "+3V3", "2": "+3V3_ETH"},
           fp="Inductor_SMD:L_0603_1608Metric")
    s.wire((54, 13), (113, 13), "FB1.1")
    s.wire((107, 13), (107, 11))
    s.power("+3V3", (107, 11))
    s.wire((107, 13), (107, 38))
    s.wire((104, 38), (110, 38))
    for p in ("1", "50", "68", "36", "51", "67", "18"):
        s.wire("U1." + p, (None, 38))
    s.wire("FB1.2", "U1.13")
    s.wire((113, 18), (132, 18))
    s.label("+3V3A", (114, 18))
    s.flag((129.5, 18))
    s.wire("FB2.2", "U1.35")
    s.power("+3V3", (116, 22))
    s.wire((116, 22), "FB2.1")
    s.wire((116, 27), (132, 27))
    s.label("+3V3_ETH", (117, 27))
    s.flag((129.5, 27))
    s.wire("U1.30", (None, 34), (126, 34))
    s.label("VDDK", (121, 34))
    for ref, val, x, y, net, fp in (("C37", "100n", 126, 18, "+3V3A", FP_C0402), ("C38", "1u", 132, 18, "+3V3A", FP_C0402),
                                    ("C39", "100n", 126, 27, "+3V3_ETH", FP_C0402), ("C40", "4u7", 132, 27, "+3V3_ETH", FP_C0603),
                                    ("C41", "1u", 126, 34, "VDDK", FP_C0402)):
        s.comp(ref, "Device:C", val, "1", (x, y + 1), {"1": net, "2": "GND"}, fp=fp)
        s.wire((x, y), ref + ".1")
        s.power("GND", ref + ".2")
    s.text("VBAT relié au +3V3 (C42).", (54, 27))
    s.text("VDD_ETH : 3,2-3,45 V, 1 à 4,7 µF + 100 nF.  VDDK : 1 µF.", (54, 29))
    s.text("Consommation +3V3 estimée < 200 mA (PHY 100M actif).", (54, 31))

    # =============================================================== USB-C
    s.title_("USB-C interne", (6, 9))
    usb = {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND",
           "A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS",
           "A5": "USB_CC1", "B5": "USB_CC2", "A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DM", "B7": "USB_DM",
           "A8": None, "B8": None, "S1": "GND"}
    s.comp("J2", "Connector:USB_C_Receptacle_USB2.0_16P", "USB-C 16P vertical", "A4", (18, 15), usb,
           fp="WireNode:USB_C_Receptacle_Hanxia_HX-TYPE-C-16P-180-LT_Vertical", lcsc="C49261569",
           ref_at=(-4, -8.5, "l"), val_at=(-4, -7.6, "l"))
    s.comp("R42", "Device:R", "5k1", "1", (36, 20), {"1": "USB_CC1", "2": "GND"}, fp=FP_R0402)
    s.comp("R43", "Device:R", "5k1", "1", (29, 20), {"1": "USB_CC2", "2": "GND"}, fp=FP_R0402)
    s.wire("J2.A4", (20, 15))
    s.label("VBUS", (20, 15))
    s.wire("J2.A5", (36, None), "R42.1")
    s.wire("J2.B5", (29, None), "R43.1")
    s.label("USB_CC1", (19, 17))
    s.label("USB_CC2", (19, 18))
    s.wire("R42.2", (36, 24))
    s.wire("R43.2", (29, 24))
    s.power("GND", (36, 24))
    s.power("GND", (29, 24))
    s.wire("J2.A7", (20, None), (20, 21))
    s.wire("J2.B7", (24, 21), (24, 35), (96, None), (96, 46), "U1.46")
    s.wire("J2.A6", (22, None), (22, 36), (95, None), (95, 47), "U1.47")
    s.wire("J2.B6", (22, None))
    s.label("USB_DM", (40, 35))
    s.label("USB_DP", (40, 36))
    s.wire("J2.S1", (9, 31), (12, None))
    s.wire("J2.A1", (12, 32))
    s.power("GND", (12, 32))
    s.text("Pas d'ESD : connecteur inaccessible boîtier fermé.", (6, 39))

    # ============================================================== debug
    s.title_("Debug SWD / UART", (6, 45))
    s.comp("J9", "Connector_Generic:Conn_01x06", "Debug (WCH-LinkE)", "2", (42, 49),
           {"1": "+3V3", "2": "SWDIO", "3": "SWCLK", "4": "DBG_TX", "5": "DBG_RX", "6": "GND"}, mirror=True,
           fp="WireNode:TestPads_1x06_P1.27mm_SMD", dnp=True, ref_at=(-1, -0.5, "r"), val_at=(-1, 0.5, "r"))
    s.wire("J9.1", (45, None), (45, 47))
    s.power("+3V3", (45, 47))
    for p, q, net in (("2", "48", "SWDIO"), ("3", "52", "SWCLK"), ("4", "44", "DBG_TX"), ("5", "45", "DBG_RX")):
        s.wire("J9." + p, "U1." + q)
        s.label(net, (48, s.pt("J9." + p)[1]))
    s.wire("J9.6", (44, None), (44, 54))
    s.power("GND", (44, 54))
    s.text("J9 non peuplé : pastilles pour pogo / WCH-LinkE.", (6, 57))

    # ============================================================ horloge
    s.title_("Quartz, reset, boot", (52, 45))
    s.comp("Y1", "Device:Crystal", "8MHz 20pF", "1", (84, 54), {"1": "OSC_IN", "2": "OSC_OUT"}, rot=270,
           fp="Crystal:Crystal_SMD_5032-2Pin_5.0x3.2mm", lcsc="C115962")
    s.comp("C43", "Device:C", "30p", "1", (78, 54), {"1": "OSC_IN", "2": "GND"}, rot=270, fp=FP_C0402,
           ref_at=(-1.2, -1.4, "c"), val_at=(1.2, -1.4, "c"))
    s.comp("C44", "Device:C", "30p", "1", (78, 57), {"1": "OSC_OUT", "2": "GND"}, rot=270, fp=FP_C0402,
           ref_at=(-1.2, 1.4, "c"), val_at=(1.2, 1.4, "c"))
    s.wire("C43.1", "Y1.1")
    s.wire("Y1.1", "U1.5")
    s.wire("C44.1", "Y1.2")
    s.wire("Y1.2", "U1.6")
    s.label("OSC_IN", (91, 54))
    s.label("OSC_OUT", (91, 57))
    s.wire("C43.2", (72, None), (72, 58))
    s.wire("C44.2", (72, None))
    s.power("GND", (72, 58))
    s.text("CL 20 pF : 2 x (20 - 5 pF)", (54, 54))
    s.text("= 30 pF, à ajuster.", (54, 56))

    # ======================================================= reset / boot
    s.comp("R41", "Device:R", "10k", "1", (84, 66), {"1": "BOOT1", "2": "GND"}, fp=FP_R0402)
    s.comp("C45", "Device:C", "100n", "1", (77, 66), {"1": "NRST", "2": "GND"}, fp=FP_C0402)
    s.comp("R40", "Device:R", "10k", "1", (70, 66), {"1": "BOOT0", "2": "GND"}, fp=FP_R0402)
    s.comp("JP1", "Jumper:SolderJumper_2_Open", "BOOT0 (ISP USB)", "2", (64, 62), {"1": "+3V3", "2": "BOOT0"},
           bom=False, fp="Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm")
    s.wire("U1.63", "JP1.2")
    s.wire((70, 62), "R40.1")
    s.wire("U1.7", (77, None), "C45.1")
    s.wire("U1.27", (84, None), "R41.1")
    s.label("BOOT0", (91, 62))
    s.label("NRST", (91, 63))
    s.label("BOOT1", (91, 64))
    for ref in ("R41", "C45", "R40"):
        s.power("GND", ref + ".2")
    s.wire("JP1.1", (58, 62), (58, 61))
    s.power("+3V3", (58, 61))
    s.text("NRST : pull-up interne.", (50, 67))

    # ============================================================== flash
    s.title_("Flash OTA (SPI) et EEPROM EUI-48 (I2C)", (6, 70))
    s.comp("U2", "Memory_Flash:W25Q32JVSS", "W25Q16JVSNIQ", "1", (44, 80),
           {"1": "FLASH_CS", "2": "SPI_MISO", "3": "FLASH_WP", "4": "GND", "5": "SPI_MOSI", "6": "SPI_SCK",
            "7": "FLASH_HOLD", "8": "+3V3"}, mirror=True,
           fp="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", lcsc="C2456211",
           ref_at=(-3.5, -0.5, "r"), val_at=(-3.5, 0.5, "r"))
    for x, u, m, net in ((88, "1", "37", "FLASH_CS"), (89, "6", "38", "SPI_SCK"), (90, "5", "40", "SPI_MOSI"), (91, "2", "39", "SPI_MISO")):
        s.wire("U1." + m, (x, None), (x, s.pt("U2." + u)[1]), "U2." + u)
        s.label(net, (68, s.pt("U2." + u)[1]))
    s.comp("R44", "Device:R", "10k", "2", (63, 78), {"1": "+3V3", "2": "FLASH_CS"}, fp=FP_R0402)
    s.wire("R44.2", (63, 80))
    s.power("+3V3", "R44.1")
    s.comp("R45", "Device:R", "10k", "2", (56, 86), {"1": "+3V3", "2": "FLASH_WP"}, rot=270, fp=FP_R0402)
    s.comp("R46", "Device:R", "10k", "2", (56, 90), {"1": "+3V3", "2": "FLASH_HOLD"}, rot=270, fp=FP_R0402)
    s.wire("U2.3", (47, None), (47, 86), "R45.2")
    s.wire("U2.7", (46, None), (46, 90), "R46.2")
    s.label("FLASH_WP", (48, 86))
    s.label("FLASH_HOLD", (48, 90))
    s.wire("R45.1", (62, None), (62, 90))
    s.wire("R46.1", (66, None), (66, 89))
    s.power("+3V3", (66, 89))
    s.comp("C46", "Device:C", "100n", "1", (26, 78), {"1": "+3V3", "2": "GND"}, fp=FP_C0402)
    s.wire("U2.8", (40, 76), (26, None), "C46.1")
    s.wire((34, 76), (34, 75))
    s.power("+3V3", (34, 75))
    s.power("GND", "C46.2")
    s.power("GND", "U2.4")

    # ============================================================= EEPROM
    s.comp("U3", "WireNode:24AA02E48-OT", "24AA02E48T-I/OT", "3", (43, 101),
           {"3": "I2C_SDA", "1": "I2C_SCL", "4": "+3V3", "5": None, "2": "GND"}, mirror=True,
           fp="Package_TO_SOT_SMD:SOT-23-5", lcsc="C38987", ref_at=(1, 2.6, "l"), val_at=(1, 3.5, "l"))
    s.wire("U1.65", (92, None), (92, 101), "U3.3")
    s.wire("U1.64", (93, None), (93, 102), "U3.1")
    s.label("I2C_SDA", (70, 101))
    s.label("I2C_SCL", (70, 102))
    s.comp("R48", "Device:R", "4k7", "2", (52, 98), {"1": "+3V3", "2": "I2C_SDA"}, fp=FP_R0402)
    s.comp("R47", "Device:R", "4k7", "2", (59, 98), {"1": "+3V3", "2": "I2C_SCL"}, fp=FP_R0402)
    s.wire("R48.2", (52, 101))
    s.wire("R47.2", (59, 102))
    s.wire("R48.1", (52, 94), (59, None), "R47.1")
    s.power("+3V3", (52, 94))
    s.comp("C47", "Device:C", "100n", "1", (28, 103), {"1": "+3V3", "2": "GND"}, fp=FP_C0402)
    s.wire("U3.4", (28, None), "C47.1")
    s.wire((33, 101), (33, 100))
    s.power("+3V3", (33, 100))
    s.power("GND", "C47.2")
    s.power("GND", "U3.2")

    # ============================================= header vers la carte basse
    s.title_("Vers la carte basse", (6, 114))
    s.comp("J6", "Connector_Generic:Conn_02x06_Odd_Even", "Femelle 2x6 H8.5", "1", (27, 131),
           {"1": "TV+", "2": "GND", "3": "VBUS", "4": "+3V3", "5": "IN1", "6": "IN2",
            "7": "IN3", "8": "IN4", "9": "OUT1_G", "10": "OUT2_G", "11": "GND", "12": None},
           fp="WireNode:PinSocket_2x06_P2.54mm_Vertical_Key12", lcsc="C2897407",
           ref_at=(0.5, -4.1, "c"), val_at=(0.5, -3.2, "c"))
    s.wire("J6.1", (24, 131))
    s.label("TV+", (24, 131))
    s.wire("J6.3", (24, 132))
    s.label("VBUS", (24, 132))
    s.wire("J6.2", (33, 131))
    s.power("GND", (33, 131), "r")
    s.wire("J6.4", (37, None), (37, 125), (53, None))
    s.wire((40, 125), (40, 124))
    s.power("+3V3", (40, 124))
    s.flag((43, 125))
    for ref, val, x, fp in (("C21", "10u 10V", 46, FP_C0805), ("C22", "100n", 53, FP_C0402)):
        s.comp(ref, "Device:C", val, "1", (x, 126), {"1": "+3V3", "2": "GND"}, fp=fp)
        s.wire((x, 125), ref + ".1")
        s.power("GND", ref + ".2")
    s.wire("J6.5", (22, None), (22, 120), (94, None), (94, 74), "U1.8")
    s.wire("J6.6", (60, None), (60, 121), (95, None), (95, 75), "U1.9")
    s.wire("J6.7", (21, None), (21, 119), (62, None), (62, 122), (96, None), (96, 76), "U1.10")
    s.wire("J6.8", (61, None), (61, 123), (97, None), (97, 77), "U1.11")
    for i in range(4):
        n, x = i + 1, 68 + 6 * i
        s.comp("R%d" % (65 + i), "Device:R", "10k", "2", (x, 116), {"1": "+3V3", "2": "IN%d" % n}, fp=FP_R0402)
        s.wire("R%d.2" % (65 + i), (x, 120 + i))
        s.wire("R%d.1" % (65 + i), (x, 112))
        s.label("IN%d" % n, (90, 120 + i))
    s.wire((68, 112), (86, 112))
    s.wire((77, 112), (77, 111))
    s.power("+3V3", (77, 111))
    s.wire("J6.11", (26, None), (26, 138))
    s.power("GND", (26, 138))
    s.flag((10, 141))
    s.wire((10, 141), (10, 142))
    s.power("GND", (10, 142))
    s.text("TV+ : V+ brut de J3, descend vers la protection et le buck.", (6, 151))
    s.text("VBUS : USB-C, descend vers l'OR-ing 5 V.  +3V3 : sortie du LDO, remonte.", (6, 153))
    s.text("Alvéole 12 bouchée : détrompage.  Pull-ups 10k des collecteurs d'optos.", (6, 155))

    # =========================================================== Ethernet
    s.title_("Ethernet 10/100 : magjack PoE-ready", (150, 9))
    s.comp("J7", "WireNode:LPJD1155BDNL", "LPJD1155BDNL", "1", (160, 23),
           {"1": "MDIRP", "2": "MDIRN", "3": "ETH_TCT", "4": "MDITP", "5": "MDITN", "7": "ETH_RCT", "6": "GND",
            "8": None, "9": "POE_VP", "10": "POE_VN", "11": "RJ_LED1_A", "12": "ETH_LED0", "13": "RJ_LED2_A",
            "14": "ETH_LED1", "SH": "GND"},
           fp="WireNode:RJ45_LINKPP_LPJD1155BDNL_Vertical", lcsc="C49274797")
    for x, m, j, net in ((139, "33", "1", "MDIRP"), (140, "34", "2", "MDIRN"), (141, "31", "4", "MDITP"), (142, "32", "5", "MDITN")):
        s.wire("U1." + m, (x, None), (x, s.pt("J7." + j)[1]), "J7." + j)
        s.label(net, (144, s.pt("J7." + j)[1]))
    s.comp("C50", "Device:C", "1u", "1", (150, 35), {"1": "ETH_TCT", "2": "GND"}, fp=FP_C0402)
    s.comp("C51", "Device:C", "1u", "1", (155, 35), {"1": "ETH_RCT", "2": "GND"}, fp=FP_C0402)
    s.wire("J7.3", (150, None), "C50.1")
    s.wire("J7.7", (155, None), "C51.1")
    s.label("ETH_TCT", (152, 25))
    s.label("ETH_RCT", (155, 29))
    s.power("GND", "C50.2")
    s.power("GND", "C51.2")
    s.wire("J7.6", (159, None), (159, 38))
    s.power("GND", (159, 38))
    s.wire("U1.29", (137, None), (137, 11), (195, None), (195, 26), "J7.14")
    s.wire("U1.28", (138, None), (138, 12), (187, None), (187, 24), "J7.12")
    s.label("ETH_LED1", (127, 46))
    s.label("ETH_LED0", (127, 47))
    for ref, x, pin, net in (("R52", 183, "11", "RJ_LED1_A"), ("R53", 191, "13", "RJ_LED2_A")):
        s.comp(ref, "Device:R", "1k", "2", (x, 20), {"1": "+3V3", "2": net}, fp=FP_R0402)
        s.wire("J7." + pin, (x, None), ref + ".2")
        s.wire(ref + ".1", (x, 16))
        s.power("+3V3", (x, 16))
        s.label(net, (178.5, s.pt("J7." + pin)[1]))
    s.comp("J8", "Connector_Generic:Conn_01x02", "Zone PoE v2 (NC)", "1", (200, 28),
           {"1": "POE_VP", "2": "POE_VN"}, fp="WireNode:TestPads_1x02_P1.27mm_SMD", dnp=True,
           ref_at=(1, 0, "l"), val_at=(1, 1, "l"))
    s.wire("J7.9", "J8.1")
    s.wire("J7.10", "J8.2")
    s.label("POE_VP", (182, 28))
    s.label("POE_VN", (182, 29))
    s.wire("J7.SH", (180, None), (180, 32))
    s.power("GND", (180, 32))
    s.text("TCT / RCT : chacun à la masse par 1 µF, sans alimentation ni 49,9 R", (164, 38))
    s.text("(PHY WCH en mode tension, terminaison 50 R interne, cf. note CH182).", (164, 40))
    s.text("Transfo 1CT:1CT et terminaison Bob Smith (75 R + 1 nF 2 kV) intégrés à J7.", (164, 42))
    s.text("PW+ / PW- : points milieux ligne vers J8 (PD 802.3af non peuplé, v2).", (164, 44))
    s.text("LEDs : 11 / 13 = anodes d'après la librairie LCSC, à confirmer à réception.", (164, 46))

    # ============================================================== RS485
    s.title_("RS485 (Modbus RTU maître)", (164, 52))
    s.comp("U4", "Interface_UART:SP3485EN", "SP3485EN-L/TR", "1", (158, 56),
           {"1": "RS485_RO", "2": "RS485_DE", "3": "RS485_DE", "4": "RS485_DI", "5": "GND",
            "6": "RS485_A", "7": "RS485_B", "8": "+3V3"},
           fp="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", lcsc="C8963", ref_at=(0.6, -4.5, "l"), val_at=(0.6, -3.6, "l"))
    s.wire("U1.17", "U4.1")
    s.wire("U1.15", "U4.2")
    s.wire("U1.16", "U4.4")
    s.wire("U4.3", (156, None), (156, 57))
    s.label("RS485_RO", (127, 56))
    s.label("RS485_DE", (127, 57))
    s.label("RS485_DI", (127, 60))
    s.comp("C60", "Device:C", "100n", "1", (151, 50), {"1": "+3V3", "2": "GND"}, fp=FP_C0402)
    s.wire("U4.8", (162, 49), (151, None), "C60.1")
    s.wire((157, 49), (157, 48))
    s.power("+3V3", (157, 48))
    s.power("GND", "C60.2")
    s.power("GND", "U4.5")
    s.comp("R60", "Device:R", "10k", "1", (146, 62), {"1": "RS485_DE", "2": "GND"}, fp=FP_R0402)
    s.wire((146, 57), "R60.1")
    s.power("GND", "R60.2")
    a, bb = 61, 70          # lignes A et B du bus
    s.wire("U4.6", (170, None), (170, a), (207, None), (207, 65), (212, None))
    s.wire("U4.7", (168, None), (168, bb), (207, None), (207, 66), (212, None))
    s.label("RS485_A", (200, a))
    s.label("RS485_B", (200, bb))
    s.comp("R61", "Device:R", "560R", "2", (175, a - 1), {"1": "+3V3", "2": "RS485_A"}, fp=FP_R0603, dnp=True)
    s.wire("R61.2", (175, a))
    s.power("+3V3", "R61.1")
    s.comp("R62", "Device:R", "560R", "1", (175, bb + 1), {"1": "RS485_B", "2": "GND"}, fp=FP_R0603, dnp=True)
    s.wire("R62.1", (175, bb))
    s.power("GND", "R62.2")
    s.comp("JP2", "Jumper:SolderJumper_2_Open", "Terminaison", "1", (183, a + 1), {"1": "RS485_A", "2": "RS485_TERM"}, rot=270,
           bom=False, fp="Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm")
    s.comp("R63", "Device:R", "120R", "1", (183, a + 5), {"1": "RS485_TERM", "2": "RS485_B"}, fp=FP_R0603)
    s.wire((183, a), "JP2.1")
    s.wire("JP2.2", "R63.1")
    s.wire("R63.2", (183, bb))
    s.label("RS485_TERM", "R63.1")
    s.comp("D1", "WireNode:PSM712", "PSM712", "1", (195, 63), {"1": "RS485_A", "2": "RS485_B", "3": "GND"},
           fp="Package_TO_SOT_SMD:SOT-23", lcsc="C32677", ref_at=(2.4, -0.5, "l"), val_at=(2.4, 0.5, "l"))
    s.wire((192, a), (192, 63), "D1.1")
    s.wire((192, bb), (192, 64), "D1.2")
    s.power("GND", "D1.3")
    s.text("R61 / R62 (NC) : polarisation du bus si", (186, 75))
    s.text("aucun autre équipement ne la fournit.", (186, 77))

    s.comp("J3", "Connector:Screw_Terminal_01x04", "ML254-5-V-L (V+, GND, A, B)", "1", (212, 63),
           {"1": "TV+", "2": "GND", "3": "RS485_A", "4": "RS485_B"},
           bom=False, fp="WireNode:Euroclamp_ML254-5-V-L_1x04_P5.00mm", ref_at=(0, -2.2, "c"), val_at=(-2, 3.6, "l"))
    s.wire("J3.1", (209, None), (209, 59))
    s.label("TV+", (209, 61))
    s.flag((209, 59))
    s.wire("J3.2", (211, None))
    s.power("GND", (211, 64), "l")

    # ============================================================= 1-Wire
    s.title_("1-Wire", (138, 83))
    s.comp("F1", "Device:Polyfuse", "50mA", "1", (154, 86), {"1": "+3V3", "2": "OW_3V3"}, rot=90,
           fp="Fuse:Fuse_1206_3216Metric", lcsc="C20797")
    s.comp("R64", "Device:R", "4k7", "1", (150, 88), {"1": "+3V3", "2": "OW_DQ"}, fp=FP_R0402)
    s.comp("D4", "Power_Protection:SRV05-4", "SRV05-4", "1", (165, 92),
           {"1": "OW_DQ", "2": "GND", "3": None, "4": None, "5": "OW_3V3", "6": None},
           fp="Package_TO_SOT_SMD:SOT-23-6", lcsc="C13612", ref_at=(3.5, -3.6, "l"), val_at=(3.5, -2.7, "l"))
    s.comp("J4", "Connector:Screw_Terminal_01x04", "ML254-5-V-L (GND, 3V3, DQ, GND)", "1", (212, 92),
           {"1": "GND", "2": "OW_3V3", "3": "OW_DQ", "4": "GND"},
           bom=False, fp="WireNode:Euroclamp_ML254-5-V-L_1x04_P5.00mm", ref_at=(0, -2.2, "c"), val_at=(0, 3.6, "l"))
    s.power("+3V3", (150, 85))
    s.wire((150, 85), "R64.1")
    s.wire((150, 86), "F1.1")
    s.wire("F1.2", (206, 86), (206, 93), "J4.2")
    s.wire((170, 86), "D4.5")
    s.label("OW_3V3", (178, 86))
    s.wire("U1.42", (135, None), (135, 101), (206, None), (206, 94), "J4.3")
    s.wire("R64.2", (150, 101))
    s.wire((160, 101), (160, 92), "D4.1")
    s.label("OW_DQ", (178, 101))
    s.power("GND", "D4.2")
    s.wire("J4.1", (211, None))
    s.power("GND", (211, 92), "l")
    s.wire("J4.4", (211, None), (211, 97))
    s.power("GND", (211, 97))
    s.text("DQ sur PB10 : USART3_TX en half-duplex open-drain.", (178, 104))

    # ============================================================= bouton
    s.title_("Bouton : court = reboot, long = reset réseau", (160, 107))
    s.comp("R78", "Device:R", "10k", "2", (150, 109), {"1": "+3V3", "2": "BTN"}, fp=FP_R0402)
    s.comp("C62", "Device:C", "100n", "1", (158, 112), {"1": "BTN", "2": "GND"}, fp=FP_C0402)
    s.comp("SW1", "Switch:SW_Push", "TS-1187A", "1", (166, 111), {"1": "BTN", "2": "GND"},
           fp="Button_Switch_SMD:SW_SPST_TL3342", lcsc="C318884")
    s.wire("U1.2", (134, None), (134, 111), "SW1.1")
    s.wire("R78.2", (150, 111))
    s.wire((158, 111), "C62.1")
    s.power("+3V3", "R78.1")
    s.power("GND", "C62.2")
    s.wire("SW1.2", (172, 111), (172, 113))
    s.power("GND", (172, 113))
    s.label("BTN", (138, 111))

    # =============================================================== LEDs
    s.title_("LEDs de face avant", (138, 117))
    leds = (("D5", "LED_STATUS", "Etat", "54"), ("D6", "LED_LINK", "Link", "55"), ("D7", "LED_IN1", "IN1", "56"),
            ("D8", "LED_IN2", "IN2", "57"), ("D9", "LED_IN3", "IN3", "58"), ("D13", "LED_IN4", "IN4", "61"),
            ("D14", "OUT1_G", "OUT1", None), ("D15", "OUT2_G", "OUT2", None))
    for i, (ref, net, lab, pin) in enumerate(leds):
        y, res = 120 + 4 * i, "R%d" % (70 + i)
        s.comp(res, "Device:R", "1k", "1", (148, y), {"1": net, "2": "LEDA%d" % (i + 1)}, rot=90, fp=FP_R0402)
        s.comp(ref, "Device:LED", "LED " + lab, "2", (158, y), {"2": "LEDA%d" % (i + 1), "1": "GND"}, rot=180, fp=FP_LED,
               ref_at=(0, -1.4, "c"), val_at=(0, 1.2, "c"))
        s.wire(res + ".2", ref + ".2")
        s.wire(ref + ".1", (166, y))
        s.label("LEDA%d" % (i + 1), (152.5, y))
        s.label(net, (138, y))
        if pin:
            s.wire("U1." + pin, (133 - i, None), (133 - i, y), res + ".1")
    s.wire((166, 120), (166, 150))
    s.power("GND", (166, 150))
    # grilles : J6 -> MCU et LEDs OUT1 / OUT2
    s.wire("J6.9", (23, None), (23, 144), "R76.1")
    s.wire((64, 144), (64, 124), (98, None), (98, 78), "U1.59")
    s.wire("J6.10", (63, None), (63, 125), (99, None), (99, 79), "U1.60")
    s.wire((63, 135), (63, 148), "R77.1")
    s.text("LEDs OUT1 / OUT2 prises sur les grilles :", (170, 126))
    s.text("elles suivent l'état réel de la commande.", (170, 128))
    s.save(path)
    return s

if __name__ == "__main__":
    import sys
    build(sys.argv[1])
