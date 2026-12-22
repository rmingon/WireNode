"""Placement de la carte haute WireNode v1 (4 couches par défaut, LAYERS=6 pour 6 couches)."""
import sys
import pcbgen

X0, X1 = 78.1, 121.9          # entre les deux borniers
MARGIN = float(__import__("os").environ.get("MARGIN", "0.15"))                 # couloir de routage entre courtyards

# Paires MDI tracées à la main, sur B.Cu, sans via ni croisement, et verrouillées. La paire TX du
# MCU va sur RD+/- du magjack et RX sur TD+/- (câblage MDI-X, repris par l'Auto-MDIX).
MDI = {
    "/MDITN": [(96.66, 98.0), (95.7, 98.0), (94.335, 99.365), (94.13, 99.365)],
    "/MDITP": [(96.66, 98.4), (96.1, 98.4), (95.3, 99.2), (95.3, 99.95), (94.85, 100.4), (93.15, 100.4),
               (92.86, 100.11), (92.86, 99.37), (91.59, 98.1), (91.59, 98.095)],
    "/MDIRP": [(96.66, 97.6), (95.6, 97.6), (95.25, 97.25), (95.25, 95.405), (94.13, 94.285)],
    "/MDIRN": [(96.66, 97.2), (95.9, 97.2), (95.55, 96.85), (95.55, 93.9), (94.9, 93.25), (93.1, 93.25),
               (92.8, 93.55), (92.8, 94.345), (91.59, 95.555)],
}

# V+ brut du bornier J3.1 au header J6.1 : le long du bord haut, sans via, verrouillé
TVP = [(73.2, 92.5), (75.15, 90.55), (105.61, 90.55), (106.21, 91.15), (106.21, 97.29), (107.65, 98.73)]

def build(netfile):
    b = pcbgen.Board("upper", netfile, layers=int(__import__("os").environ.get("LAYERS", "4")))
    # magjack vertical côté J3, broches signal vers +x (vers le MCU)
    b.place("J7", 87.4, 100.0, 90)
    # MCU dessous, à droite du magjack : rotation qui met les broches MDI (31-34) vers -x
    best = None
    for rot in (0, 90, 180, 270):
        b.place("U1", 100.6, 100.4, rot, "B")
        xs = [p.GetPosition().x / 1e6 for p in b.fps["U1"].Pads() if p.GetNumber() in ("31", "32", "33", "34")]
        m = sum(xs) / 4
        if best is None or m < best[0]:
            best = (m, rot)
    b.place("U1", 100.6, 100.4, best[1], "B")
    # USB-C vertical bande haute, face aux broches USB (46/47) du MCU
    b.place("J2", 112.6, 93.4, 0)
    # bouton et LEDs sur la bande basse, côté broches PC10-PB6 et PC13
    b.place("SW1", 110.8, 106.4, 0)
    leds = ["D5", "D6", "D7", "D8", "D9", "D13", "D14", "D15"]
    for i, r in enumerate(leds):
        b.place(r, 116.0 + (i % 4) * 1.7, 104.8 if i < 4 else 108.1, 90)
    # dessous : RS485 sous le magjack (vers J3), flash face à SPI2 (37-40),
    # quartz face aux broches OSC (5/6), EEPROM face à l'I2C (64/65)
    b.place("U4", 86.6, 100.0, 90, "B")
    b.place("U2", 102.6, 93.02, 0, "B")
    b.place("Y1", 101.6, 107.5, 180, "B")
    b.place("U3", 107.4, 105.6, 0, "B")
    b.place("J9", 121.8, 92.6, 0, "B")
    # ferrites près de VDDA (13) et VDD_ETH (35)
    b.place("FB2", 93.6, 91.6, 0, "B")
    b.place("FB1", 96.2, 108.3, 0, "B")
    # découplage au plus près des broches d'alim du MCU (dessous si possible, sinon dessus,
    # hors du corps du magjack : x > 100,6)
    for r, x, y, rot, side in (
            ("C39", 97.2, 94.65, 90, "B"), ("C31", 98.2, 94.65, 90, "B"), ("C40", 97.25, 92.9, 0, "B"),
            ("C35", 95.7, 106.0, 270, "B"), ("C41", 101.6, 98.8, 0, "F"),
            ("C37", 101.6, 104.6, 0, "F"), ("C38", 101.6, 105.7, 0, "F"),
            ("C30", 104.1, 103.2, 0, "F"), ("C22", 104.1, 104.4, 0, "F"), ("C33", 104.0, 96.3, 0, "F")):
        b.place(r, x, y, rot, side)
    # passifs lents rangés près de leur connecteur, pour libérer la sortie du QFN au-dessus du MCU
    for r, x, y, rot, side in (
            ("J8", 92.2, 108.2, 0, "B"), ("R61", 82.5, 95.4, 90, "B"), ("R52", 82.4, 92.4, 90, "B"),
            ("R53", 82.4, 104.2, 90, "B"), ("JP1", 104.5, 101.0, 90, "F"), ("R40", 102.0, 101.0, 0, "F"),
            ("R44", 101.6, 94.4, 0, "F"), ("R45", 101.6, 93.2, 0, "F"), ("R46", 104.7, 93.6, 0, "F"),
            ("R64", 124.2, 96.3, 0, "B"),
            ("R65", 109.9, 96.2, 0, "B"), ("R66", 112.0, 96.2, 0, "B"), ("R67", 114.1, 96.2, 0, "B"),
            ("R68", 116.2, 96.2, 0, "B")):
        b.place(r, x, y, rot, side)
    # protections au plus près des bornes
    b.place("D1", 77.3, 105.0, 90, "B")
    b.place("D4", 123.7, 99.6, 90, "B")
    b.place("F1", 123.8, 104.3, 90, "B")
    b.place("C60", 88.4, 95.3, 0, "B")
    b.place("C46", 107.4, 108.0, 0, "B")
    b.place("C47", 105.0, 94.9, 0, "F")
    for r in ("J8", "R61", "R52", "R53", "JP1", "R40", "R44", "R45", "R46", "R64", "R65", "R66", "R67", "R68", "U4", "U2", "Y1", "U3", "J9", "J2", "SW1", "FB1", "FB2", "D1", "D4", "F1", "C60", "C46", "C47",
              "C40", "C31", "C39", "C41", "C35", "C37", "C38", "C30", "C22", "C33"):
        if b.overlaps(r, margin=0.0):
            print("seed en conflit", r, b.bbox(r, 0))
    keep = [("B", (91.0, 92.9, 96.2, 100.8)),     # couloir des paires MDI
            ("F", (75.0, 90.0, 106.4, 90.95)), ("F", (105.8, 90.0, 106.4, 97.5))]    # couloir TV+
    rest = [r for r in b.fps if r not in b.placed]
    regions = [("F", (X0, 90.5, 106.5, 109.5)), ("F", (106.0, 90.5, X1, 109.5)),
               ("B", (68.5, 90.5, 131.5, 109.5))]   # dessous : aussi sous les corps de borniers
    def area(r):
        x0, y0, x1, y1 = b.bbox(r, 0)
        return (x1 - x0) * (y1 - y0)
    for r in rest:
        b.place(r, -50, -50); b.placed.discard(r)
    # 1) découplage et passifs du MCU (2 broches reliées au MCU) au plus près
    u1nets = {p.GetNetname() for p in b.fps["U1"].Pads()} - {"GND", ""}
    near = [r for r in rest if len(b.fps[r].Pads()) == 2 and r[0] in "CRL"
            and any(p.GetNetname() in u1nets for p in b.fps[r].Pads())]
    failed = b.auto_place(near, regions, keep, step=0.25, margin=MARGIN)
    # 2) gros boîtiers, un par un ; 3) le reste
    rest = [r for r in rest if r not in near]
    big = sorted([r for r in rest if area(r) > 5.0], key=area, reverse=True)
    for r in big:
        failed += b.auto_place([r], regions, keep, step=0.25, margin=MARGIN)
    failed += b.auto_place([r for r in rest if r not in big], regions, keep, step=0.25, margin=MARGIN)
    if failed:   # dernière passe : courtyards jointifs
        failed = b.auto_place(failed, regions, keep, step=0.2, margin=0.02)
    print("non placés :", failed)
    for r, f in b.fps.items():
        if r in b.placed and b.overlaps(r, margin=0.0) and r not in ("J3", "J4", "J6", "J7"):
            print("chevauchement", r)
    for net, pts in MDI.items():
        b.track(net, "B", pts, 0.15)
    b.track("/TV+", "F", TVP, 0.5)
    return b

if __name__ == "__main__":
    b = build(sys.argv[1])
    b.save(sys.argv[2])
