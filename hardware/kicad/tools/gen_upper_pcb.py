"""Placement de la carte haute WireNode v1 (4 couches par défaut, LAYERS=6 pour 6 couches)."""
import sys
import pcbgen

X0, X1 = 78.1, 121.9          # entre les deux borniers
def build(netfile):
    b = pcbgen.Board("upper", netfile, layers=int(__import__("os").environ.get("LAYERS", "4")))
    # RJ45 vertical côté J3, broches signal vers le transformateur
    b.place("J7", 86.9, 100.0, 90)
    # transformateur : côté ligne (9-16) vers le RJ45, côté puce (1-8) vers +x
    b.place("T1", 101.0, 100.0, 180)
    # MCU dessous, sous T1 : on choisit la rotation qui met les broches MDI (31-34) vers +x
    best = None
    for rot in (0, 90, 180, 270):
        b.place("U1", 100.6, 100.0, rot, "B")
        xs = [p.GetPosition().x / 1e6 for p in b.fps["U1"].Pads() if p.GetNumber() in ("31", "32", "33", "34")]
        m = sum(xs) / 4
        if best is None or m > best[0]:
            best = (m, rot)
    b.place("U1", 100.6, 100.0, best[1], "B")
    # USB-C interne, ouverture vers le bord +y (débord ~1 mm, à valider)
    b.place("J2", 113.0, 107.4, 0)
    # bouton et LEDs sur la bande haute (face avant)
    b.place("SW1", 110.8, 93.5, 0)
    leds = ["D5", "D6", "D7", "D8", "D9", "D13", "D14", "D15"]
    for i, r in enumerate(leds):
        x = 116.0 + (i % 4) * 1.7
        y = 91.9 if i < 4 else 95.2
        b.place(r, x, y, 90)
    # protection d'entrée au plus près de J3 (V+ broche 1), dessous, entre les ergots du RJ45
    b.place("F10", 83.6, 100.0, 90, "B")
    b.place("D10", 88.0, 100.0, 90, "B")
    # SOIC dessous, bande au-dessus du header J6
    b.place("U4", 110.0, 93.3, 0, "B")
    b.place("U2", 118.0, 93.3, 0, "B")
    # quartz au-dessus des broches OSC du MCU (PD0/PD1)
    b.place("Y1", 99.2, 93.1, 0, "B")
    for r in ("F10", "D10", "U4", "U2", "Y1"):
        if b.overlaps(r, margin=0.0):
            print("seed en conflit", r, b.bbox(r, 0))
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
    near += ["C56", "C52", "C53", "C54", "C55", "R54", "R55", "R56", "R57"]
    failed = b.auto_place(near, regions, step=0.25, margin=0.05)
    # 2) gros boîtiers, un par un ; 3) le reste
    rest = [r for r in rest if r not in near]
    big = sorted([r for r in rest if area(r) > 5.0], key=area, reverse=True)
    for r in big:
        failed += b.auto_place([r], regions, step=0.25, margin=0.05)
    failed += b.auto_place([r for r in rest if r not in big], regions, step=0.25, margin=0.05)
    if failed:   # dernière passe : courtyards jointifs
        failed = b.auto_place(failed, regions, step=0.2, margin=0.0)
    print("non placés :", failed)
    for r, f in b.fps.items():
        if r in b.placed and b.overlaps(r, margin=0.0) and r not in ("J2", "J3", "J4", "J6", "J7", "T1"):
            print("chevauchement", r)
    return b

if __name__ == "__main__":
    b = build(sys.argv[1])
    b.save(sys.argv[2])
