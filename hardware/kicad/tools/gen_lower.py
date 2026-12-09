"""Schéma de la carte basse WireNode v1 (génération initiale)."""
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
    s = Sheet("wirenode-lower", "WireNode v1 — carte basse",
              paper="A3", comments=(
                  "Bornes carte basse : J1 = IN1..IN4, J2 = COM, OUT1, OUT2, GND",
                  "Alim : TV+ (V+ brut) et VBUS arrivent par le header ; PTC, TVS, buck, OR-ing et LDO ici ; +3V3 remonte",
                  "Barrière d'isolation : tout ce qui est relié à COM_ISO / TINx est côté terrain"))

    # ---------------------------------------------------------- header
    s.box("Liaison inter-cartes J5 (mâle 2x6, broche 12 retirée = détrompage)", 15, 15, 115, 95)
    hdr = {"1": "TV+", "2": "GND", "3": "VBUS", "4": "+3V3", "5": "IN1", "6": "IN2",
           "7": "IN3", "8": "IN4", "9": "OUT1_G", "10": "OUT2_G", "11": "GND", "12": None}
    s.comp("J5", "Connector_Generic:Conn_02x06_Odd_Even", "PZ254-2-06-Z-L13.8", (65, 50), hdr,
           fp="WireNode:PinHeader_2x06_P2.54mm_Vertical_Key12", lcsc="C3010532", stub=7.62)
    s.text("Broche 12 : retirée (clé)", (20, 80))
    s.text("TV+ : V+ brut du bornier J3 (carte haute), protégé ici par F10 + D10", (20, 85))
    s.text("VBUS : USB-C de la carte haute ; +3V3 : sortie LDO, remonte vers la carte haute", (20, 90))
    s.flag("TV+", (30, 25))
    s.flag("VIN_P", (100, 25))
    s.comp("F10", "Device:Polyfuse", "mSMD050-33V", (100, 40), {"1": "TV+", "2": "VIN_P"}, rot=90,
           fp="Fuse:Fuse_1812_4532Metric", lcsc="C70112")
    s.comp("D10", "Device:D_Zener", "SMAJ33A (TVS)", (108, 60), {"1": "VIN_P", "2": "GND"}, rot=90,
           fp="Diode_SMD:D_SMA", lcsc="C113966")
    s.flag("GND", (45, 25))
    s.flag("VBUS", (60, 25))
    s.flag("VIN", (140, 25))

    # ---------------------------------------------------------- OR-ing + LDO
    s.box("OR-ing 5 V (buck / VBUS) + LDO 3,3 V", 305, 15, 403, 95)
    s.comp("D2", "Device:D_Schottky", "B5819W", (325, 35), {"1": "+5V_OR", "2": "+5V"}, rot=180,
           fp="Diode_SMD:D_SOD-123", lcsc="C8598")
    s.comp("D3", "Device:D_Schottky", "B5819W", (325, 55), {"1": "+5V_OR", "2": "VBUS"}, rot=180,
           fp="Diode_SMD:D_SOD-123", lcsc="C8598")
    s.comp("C20", "Device:C", "10u 10V", (345, 70), {"1": "+5V_OR", "2": "GND"}, fp=FP_C0805)
    s.comp("U5", "WireNode:ME6211C33M5G", "ME6211C33M5G", (365, 55),
           {"1": "+5V_OR", "3": "+5V_OR", "5": "+3V3", "4": None, "2": "GND"},
           fp="Package_TO_SOT_SMD:SOT-23-5", lcsc="C82942")
    s.comp("C23", "Device:C", "10u 10V", (392, 70), {"1": "+3V3", "2": "GND"}, fp=FP_C0805)
    s.flag("+5V_OR", (345, 25))
    s.flag("+5V", (310, 25))
    s.text("+3V3 ~150 mA max vers la carte haute (broche 4 du header).", (310, 88))

    # ---------------------------------------------------------- alimentation
    s.box("Alimentation : inversion de polarité + buck 5 V", 125, 15, 300, 95)
    s.comp("D11", "Diode:SS34", "SS34", (145, 40), {"1": "VIN", "2": "VIN_P"}, rot=0,
           fp="Diode_SMD:D_SMA", lcsc="C8678")
    s.comp("C15", "Device:C", "100n 50V", (155, 55), {"1": "VIN", "2": "GND"}, fp=FP_C0603)
    s.comp("C10", "Device:C", "10u 50V", (168, 55), {"1": "VIN", "2": "GND"}, fp=FP_C1206, lcsc="C13585")
    s.comp("C11", "Device:C", "10u 50V", (181, 55), {"1": "VIN", "2": "GND"}, fp=FP_C1206, lcsc="C13585")
    s.comp("R32", "Device:R", "100k", (195, 40), {"1": "VIN", "2": "EN"}, fp=FP_R0603)
    s.comp("R33", "Device:R", "22k", (195, 65), {"1": "EN", "2": "GND"}, fp=FP_R0603)
    s.text("UVLO ≈ 6,8 V montée / 5,5 V descente", (185, 80))
    s.comp("U10", "WireNode:LMR51606", "LMR51606XDBVR", (225, 50),
           {"5": "VIN", "4": "EN", "2": "GND", "1": "CB", "6": "SW", "3": "FB"},
           fp="Package_TO_SOT_SMD:SOT-23-6", lcsc="C21260865")
    s.comp("C14", "Device:C", "100n 16V", (255, 35), {"1": "CB", "2": "SW"}, rot=90, fp=FP_C0603)
    s.comp("L10", "Device:L", "47u SWPA4030S470MT", (255, 50), {"1": "SW", "2": "+5V"}, rot=90,
           fp="Inductor_SMD:L_Sunlord_SWPA4030S", lcsc="C54731")
    s.comp("R30", "Device:R", "115k 1%", (268, 64), {"1": "+5V", "2": "FB"}, fp=FP_R0603)
    s.comp("R31", "Device:R", "22k1 1%", (268, 84), {"1": "FB", "2": "GND"}, fp=FP_R0603)
    s.comp("C12", "Device:C", "22u 10V", (278, 50), {"1": "+5V", "2": "GND"}, fp=FP_C0805)
    s.comp("C13", "Device:C", "22u 10V", (291, 50), {"1": "+5V", "2": "GND"}, fp=FP_C0805)
    s.text("Vout = 0,8 x (1 + 115k/22,1k) = 4,96 V", (235, 90))

    # ---------------------------------------------------------- entrées
    s.box("Entrées isolées 5-30 V (comptage d'impulsions), commun COM_ISO", 15, 105, 300, 195)
    s.comp("J1", "Connector:Screw_Terminal_01x04", "ML254-5-V-L (IN1..IN4)", (30, 150),
           {"1": "TIN1", "2": "TIN2", "3": "TIN3", "4": "TIN4"},
           fp="WireNode:Euroclamp_ML254-5-V-L_1x04_P5.00mm")
    for i in range(4):
        x = 65 + i * 58
        n = i + 1
        s.comp("D%d" % (12 + i), "Device:D_TVS", "SD24C", (x, 140), {"1": "TIN%d" % n, "2": "COM_ISO"},
               fp="Diode_SMD:D_SOD-323", lcsc="C502536")
        s.comp("R%d" % (11 + i), "Device:R", "4k7 1206", (x + 10, 130), {"1": "TIN%d" % n, "2": "A%d" % n},
               rot=90, fp=FP_R1206)
        s.comp("D%d" % (20 + i), "Device:D", "1N4148WS", (x + 22, 150), {"1": "A%d" % n, "2": "COM_ISO"},
               fp="Diode_SMD:D_SOD-323", lcsc="C2128")
        s.comp("U%d" % (11 + i), "Isolator:PC817", "EL357N(C)", (x + 36, 170),
               {"1": "A%d" % n, "2": "COM_ISO", "4": "IN%d" % n, "3": "GND"},
               fp="Package_SO:SOP-4_3.8x4.1mm_P2.54mm", lcsc="C42379244",
               fields_at={"Reference": (-5.08, -7.62), "Value": (-5.08, -5.08)})
    s.text("4k7 : 0,8 mA à 5 V, 4,9 mA à 24 V, 0,18 W à 30 V. Pull-up 10k vers 3V3 sur la carte haute.", (20, 190))

    # ---------------------------------------------------------- sorties
    s.box("Sorties MOSFET low-side 30 V / 1 A (charges sur le même +V que le WireNode)", 15, 205, 300, 280)
    s.comp("J2", "Connector:Screw_Terminal_01x04", "ML254-5-V-L (COM, OUT1, OUT2, GND)", (35, 240),
           {"1": "COM_ISO", "2": "TOUT1", "3": "TOUT2", "4": "GND"},
           fp="WireNode:Euroclamp_ML254-5-V-L_1x04_P5.00mm")
    for i in range(2):
        x = 90 + i * 100
        n = i + 1
        s.comp("R%d" % (20 + i), "Device:R", "100R", (x, 245), {"1": "OUT%d_G" % n, "2": "G%d" % n},
               rot=90, fp=FP_R0603)
        s.comp("R%d" % (22 + i), "Device:R", "100k", (x + 15, 260), {"1": "G%d" % n, "2": "GND"}, fp=FP_R0603)
        s.comp("Q%d" % n, "Device:Q_NMOS_GSD", "WST6066A", (x + 30, 245),
               {"1": "G%d" % n, "2": "GND", "3": "TOUT%d" % n},
               fp="Package_TO_SOT_SMD:SOT-23", lcsc="C148352",
               fields_at={"Reference": (6.35, -1.27), "Value": (6.35, 1.27)})
        s.comp("D%d" % (16 + i), "Device:D", "M7", (x + 50, 230), {"1": "VIN_P", "2": "TOUT%d" % n},
               fp="Diode_SMD:D_SMA", lcsc="C115218")
    s.text("Roue libre M7 vers VIN_P (avant SS34) : le courant retourne à l'alimentation, clampé par la TVS SMAJ33A.", (20, 275))
    s.save(path)
    return s

if __name__ == "__main__":
    import sys
    build(sys.argv[1])
