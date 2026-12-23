"""Schéma de la carte basse WireNode v1 (placement et fils)."""
from schlib import Sheet, make_ic

FP_R0603 = "Resistor_SMD:R_0603_1608Metric"
FP_R1206 = "Resistor_SMD:R_1206_3216Metric"
FP_C0603 = "Capacitor_SMD:C_0603_1608Metric"
FP_C0805 = "Capacitor_SMD:C_0805_2012Metric"
FP_C1206 = "Capacitor_SMD:C_1206_3216Metric"

make_ic("LMR51606", "U", value="LMR51606XDBVR",
        left=[("5", "VIN", "power_in"), ("4", "EN", "input"), None, ("2", "GND", "power_in")],
        right=[("1", "CB", "passive"), ("6", "SW", "power_out"), None, ("3", "FB", "input")],
        footprint="Package_TO_SOT_SMD:SOT-23-6",
        datasheet="https://www.ti.com/lit/ds/symlink/lmr51606.pdf",
        description="Buck synchrone 4-65 V 0,6 A, 400 kHz, Vref 0,8 V")

def build(path):
    s = Sheet("wirenode-lower", "WireNode v1 — carte basse", paper="A3", comments=(
        "J1 = IN1..IN4 ; J2 = COM, OUT1, OUT2, GND",
        "TV+ et VBUS arrivent par J5, +3V3 remonte",
        "COM_ISO, TINx, Ax : côté terrain (isolé)"))

    # =================== alimentation : TV+ -> VIN_P -> VIN -> +5V -> +5V_OR -> +3V3
    y = 18
    s.title_("Protection d'entrée", (7, 9))
    s.comp("F10", "Device:Polyfuse", "mSMD050-33V", "1", (12, y), {"1": "TV+", "2": "VIN_P"}, rot=90,
           fp="Fuse:Fuse_1812_4532Metric", lcsc="C70112")
    s.comp("D10", "Device:D_Zener", "SMAJ33A (TVS)", "1", (18, 21), {"1": "VIN_P", "2": "GND"}, rot=270,
           fp="Diode_SMD:D_SMA", lcsc="C113966", side="l")
    s.comp("D11", "Diode:SS34", "SS34", "2", (25, y), {"1": "VIN", "2": "VIN_P"}, rot=180,
           fp="Diode_SMD:D_SMA", lcsc="C8678")
    s.wire("F10.2", "D11.2")
    s.wire((18, y), "D10.1")
    s.wire("D10.2", (18, 25))
    s.power("GND", (18, 25))
    s.label("VIN_P", (16, y))
    s.flag((23, y))

    s.title_("Buck 5 V / 0,6 A", (33, 9))
    for ref, val, x, fp, lcsc in (("C15", "100n 50V", 33, FP_C0603, ""), ("C10", "10u 50V", 39, FP_C1206, "C13585"),
                                  ("C11", "10u 50V", 45, FP_C1206, "C13585")):
        s.comp(ref, "Device:C", val, "1", (x, 21), {"1": "VIN", "2": "GND"}, fp=fp, lcsc=lcsc)
        s.wire((x, y), ref + ".1")
        s.wire(ref + ".2", (x, 25))
    s.wire((33, 25), (45, 25))
    s.wire((39, 25), (39, 26))
    s.power("GND", (39, 26))
    s.flag((36, y))
    s.label("VIN", (29, y))
    s.comp("R32", "Device:R", "100k", "1", (52, 20), {"1": "VIN", "2": "EN"}, fp=FP_R0603)
    s.comp("R33", "Device:R", "22k", "1", (52, 27), {"1": "EN", "2": "GND"}, fp=FP_R0603)
    s.comp("U10", "WireNode:LMR51606", "LMR51606XDBVR", "5", (60, y),
           {"5": "VIN", "4": "EN", "2": "GND", "1": "CB", "6": "SW", "3": "FB"},
           fp="Package_TO_SOT_SMD:SOT-23-6", lcsc="C21260865", ref_at=(-2, -3.6, "l"), val_at=(-2, 3.6, "l"))
    s.wire("D11.1", "U10.5")
    s.wire((52, y), "R32.1")
    s.wire("R32.2", "R33.1")
    s.wire("R33.2", (52, 31))
    s.power("GND", (52, 31))
    s.wire("U10.4", (57, None), (57, 25), (52, 25))
    s.label("EN", (54, 25))
    s.wire("U10.2", (59, None), (59, 25))
    s.power("GND", (59, 25))
    s.text("UVLO ≈ 6,8 V montée / 5,5 V descente", (34, 34))
    s.comp("C14", "Device:C", "100n 16V", "1", (69, 13), {"1": "CB", "2": "SW"}, rot=90, fp=FP_C0603)
    s.comp("L10", "Device:L", "47u SWPA4030S470MT", "1", (77, 19), {"1": "SW", "2": "+5V"}, rot=90,
           fp="Inductor_SMD:L_Sunlord_SWPA4030S", lcsc="C54731")
    s.wire("U10.1", (67, None), (67, 13), "C14.1")
    s.label("CB", (67, 17), vertical=True)
    s.wire("C14.2", (74, 13), (74, 19))
    s.wire("U10.6", "L10.1")
    s.label("SW", (69, 19))
    s.comp("R30", "Device:R", "115k 1%", "1", (84, 21), {"1": "+5V", "2": "FB"}, fp=FP_R0603)
    s.comp("R31", "Device:R", "22k1 1%", "1", (84, 28), {"1": "FB", "2": "GND"}, fp=FP_R0603)
    s.wire((84, 19), "R30.1")
    s.wire("R30.2", "R31.1")
    s.wire("R31.2", (84, 32))
    s.power("GND", (84, 32))
    s.wire("U10.3", (69, None), (69, 26), (84, 26))
    s.label("FB", (75, 26))
    s.text("Vout = 0,8 x (1 + 115k / 22,1k) = 4,96 V", (62, 34))
    for ref, x in (("C12", 91), ("C13", 98)):
        s.comp(ref, "Device:C", "22u 10V", "1", (x, 21), {"1": "+5V", "2": "GND"}, fp=FP_C0805)
        s.wire((x, 19), ref + ".1")
        s.wire(ref + ".2", (x, 25))
        s.power("GND", (x, 25))
    s.wire((88, 19), (88, 17))
    s.power("+5V", (88, 17))
    s.flag((95, 19))

    s.title_("OR-ing 5 V / VBUS et LDO 3,3 V", (106, 9))
    s.comp("D2", "Device:D_Schottky", "B5819W", "2", (109, 19), {"1": "+5V_OR", "2": "+5V"}, rot=180,
           fp="Diode_SMD:D_SOD-123", lcsc="C8598")
    s.comp("D3", "Device:D_Schottky", "B5819W", "2", (109, 26), {"1": "+5V_OR", "2": "VBUS"}, rot=180,
           fp="Diode_SMD:D_SOD-123", lcsc="C8598")
    s.wire("L10.2", "D2.2")
    s.comp("C20", "Device:C", "10u 10V", "1", (122, 21), {"1": "+5V_OR", "2": "GND"}, fp=FP_C0805)
    s.comp("U5", "WireNode:ME6211C33M5G", "ME6211C33M5G", "1", (133, 19),
           {"1": "+5V_OR", "3": "+5V_OR", "5": "+3V3", "4": None, "2": "GND"},
           fp="Package_TO_SOT_SMD:SOT-23-5", lcsc="C82942")
    s.wire("D2.1", "U5.1")
    s.wire("D3.1", (114, None), (114, 19))
    s.label("+5V_OR", (115, 19))
    s.flag((120, 19))
    s.wire((122, 19), "C20.1")
    s.wire("C20.2", (122, 25))
    s.power("GND", (122, 25))
    s.wire("U5.3", (131, None), (131, 19))
    s.wire("U5.2", (137, 24))
    s.power("GND", (137, 24))
    s.comp("C23", "Device:C", "10u 10V", "1", (146, 21), {"1": "+3V3", "2": "GND"}, fp=FP_C0805)
    s.wire("U5.5", (152, 19), (152, 17))
    s.wire((146, 19), "C23.1")
    s.wire("C23.2", (146, 25))
    s.power("GND", (146, 25))
    s.power("+3V3", (152, 17))
    s.text("+3V3 : ~150 mA max vers la carte haute (J5.4)", (126, 34))

    # ============================================================ entrées isolées
    s.title_("Entrées isolées 5-30 V (comptage d'impulsions)", (7, 46))
    s.comp("J1", "Connector:Screw_Terminal_01x04", "ML254-5-V-L (IN1..IN4)", "1", (11, 69),
           {"1": "TIN1", "2": "TIN2", "3": "TIN3", "4": "TIN4"}, mirror=True,
           bom=False, fp="WireNode:Euroclamp_ML254-5-V-L_1x04_P5.00mm",
           ref_at=(0, -2.2, "c"), val_at=(-3, 3.6, "l"))
    chan = [51, 64, 77, 90]
    for i, yc in enumerate(chan):
        n = i + 1
        s.comp("R%d" % (11 + i), "Device:R", "4k7 1206", "1", (34, yc), {"1": "TIN%d" % n, "2": "A%d" % n},
               rot=90, fp=FP_R1206)
        s.comp("D%d" % (12 + i), "Device:D_TVS", "SD24C", "1", (28, yc + 2), {"1": "TIN%d" % n, "2": "COM_ISO"}, rot=270,
               fp="Diode_SMD:D_SOD-323", lcsc="C502536")
        s.comp("D%d" % (20 + i), "Device:D", "1N4148WS", "1", (42, yc + 2), {"1": "A%d" % n, "2": "COM_ISO"}, rot=270,
               fp="Diode_SMD:D_SOD-323", lcsc="C2128")
        s.comp("U%d" % (11 + i), "Isolator:PC817", "EL357N(C)", "1", (51, yc),
               {"1": "A%d" % n, "2": "COM_ISO", "4": "IN%d" % n, "3": "GND"},
               fp="Package_SO:SOP-4_3.8x4.1mm_P2.54mm", lcsc="C42379244")
        s.wire("R%d.2" % (11 + i), "U%d.1" % (11 + i))
        s.wire((28, yc), "D%d.1" % (12 + i))
        s.wire((42, yc), "D%d.1" % (20 + i))
        s.wire("D%d.2" % (12 + i), (28, yc + 7))
        s.wire("D%d.2" % (20 + i), (42, yc + 7))
        s.wire("U%d.2" % (11 + i), (49, None), (49, yc + 7), (22, None))
        s.label("TIN%d" % n, (23, yc))
        s.label("A%d" % n, (39, yc))
        s.wire("U%d.3" % (11 + i), (59, None), (59, yc + 3))
        s.power("GND", (59, yc + 3))
    s.wire("J1.1", (18, None), (18, chan[0]), "R11.1")
    s.wire("J1.2", (19, None), (19, chan[1]), "R12.1")
    s.wire("J1.3", (19, None), (19, chan[2]), "R13.1")
    s.wire("J1.4", (18, None), (18, chan[3]), "R14.1")
    s.wire((22, chan[0] + 7), (22, chan[3] + 7))
    s.label("COM_ISO", (23, chan[3] + 7))
    s.text("4k7 : 0,8 mA à 5 V, 4,9 mA à 24 V, 0,18 W à 30 V.", (7, 102))
    s.text("Pull-ups 10k vers +3V3 sur la carte haute.", (7, 104))
    s.text("COM_ISO : commun terrain, sorti sur J2.1, isolé de GND.", (7, 106))

    # ==================================================================== header
    s.title_("Vers la carte haute", (77, 46))
    s.comp("J5", "Connector_Generic:Conn_02x06_Odd_Even", "PZ254-2-06-Z-L13.8", "1", (79, 70),
           {"1": "TV+", "2": "GND", "3": "VBUS", "4": "+3V3", "5": "IN1", "6": "IN2", "7": "IN3", "8": "IN4",
            "9": "OUT1_G", "10": "OUT2_G", "11": "GND", "12": None},
           fp="WireNode:PinHeader_2x06_P2.54mm_Vertical_Key12", lcsc="C3010532",
           ref_at=(0.5, -4.1, "c"), val_at=(0.5, -3.2, "c"))
    s.wire("U11.4", (67, None), (67, 72), "J5.5")
    s.wire("U12.4", (91, None), (91, 72), "J5.6")
    s.wire("U13.4", (67, None), (67, 73), "J5.7")
    s.wire("U14.4", (91, None), (91, 73), "J5.8")
    for n, yc in enumerate(chan, 1):
        s.label("IN%d" % n, (61, yc))
    s.wire("J5.1", (75, None), (75, 41), (9, None), (9, y), "F10.1")
    s.label("TV+", (9.5, y))
    s.flag((9, y))
    s.wire("J5.3", (73, None), (73, 42), (105, None), (105, 26), "D3.2")
    s.label("VBUS", (96, 42))
    s.flag((105, 26))
    s.wire("J5.2", (85, 70))
    s.power("GND", (85, 70), "r")
    s.wire("J5.4", (89, None), (89, 69))
    s.power("+3V3", (89, 69))
    s.wire("J5.11", (78, None), (78, 77))
    s.power("GND", (78, 77))
    s.flag((69, 99))
    s.wire((69, 99), (69, 100))
    s.power("GND", (69, 100))
    s.text("Broche 12 retirée : détrompage.", (74, 96))
    s.text("TV+ : V+ brut du bornier J3 de la carte haute.", (74, 98))
    s.text("VBUS : USB-C de la carte haute.", (74, 100))

    # =================================================================== sorties
    s.title_("Sorties MOSFET low-side 30 V / 1 A", (108, 46))
    s.comp("J2", "Connector:Screw_Terminal_01x04", "ML254-5-V-L (COM, OUT1, OUT2, GND)", "1", (152, 71),
           {"1": "COM_ISO", "2": "TOUT1", "3": "TOUT2", "4": "GND"},
           bom=False, fp="WireNode:Euroclamp_ML254-5-V-L_1x04_P5.00mm",
           ref_at=(0, -2.2, "c"), val_at=(6, 6.5, "r"))
    gate = [62, 86]
    for i, g in enumerate(gate):
        n = i + 1
        s.comp("R%d" % (20 + i), "Device:R", "100R", "1", (106, g), {"1": "OUT%d_G" % n, "2": "G%d" % n}, rot=90, fp=FP_R0603)
        s.comp("R%d" % (22 + i), "Device:R", "100k", "1", (113, g + 2), {"1": "G%d" % n, "2": "GND"}, fp=FP_R0603)
        s.comp("Q%d" % n, "Device:Q_NMOS_GSD", "WST6066A", "1", (119, g),
               {"1": "G%d" % n, "2": "GND", "3": "TOUT%d" % n}, fp="Package_TO_SOT_SMD:SOT-23", lcsc="C148352",
               ref_at=(2, -0.5, "l"), val_at=(2, 0.5, "l"))
        s.comp("D%d" % (16 + i), "Device:D", "M7", "2", (131, g - 6), {"1": "VIN_P", "2": "TOUT%d" % n}, rot=270,
               fp="Diode_SMD:D_SMA", lcsc="C115218")
        s.wire("R%d.2" % (20 + i), "Q%d.1" % n)
        s.wire((113, g), "R%d.1" % (22 + i))
        s.wire("R%d.2" % (22 + i), (113, g + 6))
        s.power("GND", (113, g + 6))
        s.wire("Q%d.2" % n, (122, g + 3))
        s.power("GND", (122, g + 3))
        s.wire("Q%d.3" % n, (122, g - 4), (143, None), (143, 72 + i), "J2.%d" % (2 + i))
        s.wire((131, g - 4), "D%d.2" % (16 + i))
        s.wire("D%d.1" % (16 + i), (131, g - 11), (137, None))
        s.label("G%d" % n, (114, g))
        s.label("TOUT%d" % n, (139, g - 4))
    s.wire("J5.9", (77, None), (77, 80), (98, None), (98, gate[0]), "R20.1")
    s.wire("J5.10", (101, None), (101, gate[1]), "R21.1")
    s.label("OUT1_G", (92, 80))
    s.label("OUT2_G", (92, 74))
    s.wire((21, y), (21, 40), (137, None), (137, gate[1] - 11))
    s.label("VIN_P", (132, gate[0] - 11))
    s.wire("J2.1", (147, None))
    s.label("COM_ISO", (147, 71))
    s.wire("J2.4", (151, None), (151, 75))
    s.power("GND", (151, 75))
    s.text("Roue libre M7 vers VIN_P (avant SS34) : le courant", (124, 92))
    s.text("retourne à l'alimentation, clampé par la TVS D10.", (124, 94))
    s.text("Charges sur le même V+ que le WireNode.", (124, 96))
    s.save(path)
    return s

if __name__ == "__main__":
    import sys
    build(sys.argv[1])
