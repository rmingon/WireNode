"""Placement de la carte basse WireNode v1 : tous les composants sur la face du dessus.
La face du dessous ne porte que des pistes et le plan de masse."""
import sys
import pcbgen

YS = [92.95, 97.65, 102.35, 107.05]       # une ligne par entrée opto

POWER = [                                  # ref, x, y, rotation
    # protection d'entrée, au-dessus du header (TV+ arrive par J5.1)
    ("F10", 109.4, 94.5, 0), ("D10", 116.3, 94.5, 0), ("D11", 101.6, 92.3, 0),
    # buck : boucle d'entrée C15/C10/C11 contre VIN, nœud SW court vers L10, sortie à gauche
    ("U10", 97.5, 99.0, 0), ("C15", 101.4, 99.0, 0), ("C10", 103.3, 101.3, 0), ("C11", 103.3, 103.8, 0),
    ("C14", 97.5, 96.2, 0), ("L10", 95.2, 92.9, 180), ("C12", 91.6, 92.3, 90), ("C13", 89.3, 92.3, 90),
    ("R30", 93.5, 99.9, 0), ("R31", 93.5, 101.7, 180), ("R32", 98.9, 102.0, 180), ("R33", 98.9, 103.8, 0),
    # OR-ing et LDO, sous le header (+3V3 remonte par J5.4)
    ("D2", 100.8, 107.6, 180), ("D3", 110.9, 108.35, 0), ("U5", 111.2, 105.0, 90),
    ("C20", 115.0, 105.7, 0), ("C23", 107.5, 105.0, 180),
    # sorties
    ("R20", 122.0, 104.0, 0), ("R22", 122.5, 106.5, 90), ("R21", 123.0, 98.0, 90), ("R23", 122.0, 95.5, 0),
]

def build(netfile):
    b = pcbgen.Board("lower", netfile, layers=2)
    # chaque canal est aligné sur la broche de son bornier
    j1 = {pd.GetNumber(): pd.GetPosition().y / 1e6 for pd in b.fps["J1"].Pads()}
    order = sorted(range(4), key=lambda i: j1[str(i + 1)])
    for k, i in enumerate(order):
        y = YS[k]
        b.place("D%d" % (12 + i), 68.3, y, 0)
        b.place("R%d" % (11 + i), 72.5, y, 0)
        b.place("D%d" % (20 + i), 76.6, y, 180)
        b.place("U%d" % (11 + i), 82.2, y, 0)
    j2 = {pd.GetNumber(): pd.GetPosition().y / 1e6 for pd in b.fps["J2"].Pads()}
    up, down = ("1", "2") if j2["2"] < j2["3"] else ("2", "1")
    b.place("Q" + up, 125.5, 93.5, 90)
    b.place("Q" + down, 125.5, 106.5, 90)
    b.place("D16" if up == "1" else "D17", 130.0, 95.5, 270)   # cathode côté OUT
    b.place("D17" if up == "1" else "D16", 130.0, 104.5, 270)
    for ref, x, y, rot in POWER:
        b.place(ref, x, y, rot)
    print("non placés :", [r for r in b.fps if r not in b.placed])
    print("dessous :", [r for r, f in b.fps.items() if f.IsFlipped()])
    print("chevauchements :", [r for r in b.fps if r not in ("J1", "J2") and b.overlaps(r, margin=0.0)])
    return b

if __name__ == "__main__":
    b = build(sys.argv[1])
    b.save(sys.argv[2])
