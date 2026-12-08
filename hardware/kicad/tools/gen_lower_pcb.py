"""Placement de la carte basse WireNode v1."""
import sys
import pcbgen

def build(netfile):
    b = pcbgen.Board("lower", netfile, layers=2)
    for r in ("J1", "J2", "J5"):
        p = [(pd.GetNumber(), round(pd.GetPosition().x / 1e6, 2), round(pd.GetPosition().y / 1e6, 2)) for pd in b.fps[r].Pads()]
        print(r, p)
    ys = [92.95, 97.65, 102.35, 107.05]
    # J1 : pin1 en haut ? on aligne chaque canal sur la broche de son bornier
    j1 = {pd.GetNumber(): pd.GetPosition().y / 1e6 for pd in b.fps["J1"].Pads()}
    order = sorted(range(4), key=lambda i: j1[str(i + 1)])
    for k, i in enumerate(order):
        y = ys[k]
        b.place("D%d" % (12 + i), 68.7, y, 0)
        b.place("R%d" % (11 + i), 73.2, y, 0)
        b.place("D%d" % (20 + i), 78.0, y, 180)
        b.place("U%d" % (11 + i), 86.0, y, 0)
    # alimentation
    b.place("D11", 97.5, 107.0, 180)
    b.place("U10", 97.0, 100.0, 0)
    b.place("L10", 102.3, 93.6, 0)
    # sorties
    j2 = {pd.GetNumber(): pd.GetPosition().y / 1e6 for pd in b.fps["J2"].Pads()}
    yq1, yq2 = j2["2"], j2["3"]
    b.place("Q1", 125.5, 93.5 if yq1 < yq2 else 106.5, 90)
    b.place("Q2", 125.5, 106.5 if yq1 < yq2 else 93.5, 90)
    b.place("D16", 130.0, 95.5 if yq1 < yq2 else 104.5, 90)
    b.place("D17", 130.0, 104.5 if yq1 < yq2 else 95.5, 90)
    rest = [r for r in b.fps if r not in b.placed]
    regions = [("F", (90.5, 90.5, 105.5, 109.5)), ("F", (122.0, 90.5, 128.5, 109.5)), ("B", (67.0, 90.5, 133.0, 109.5))]
    failed = b.auto_place(rest, regions)
    print("non placés :", failed)
    return b

if __name__ == "__main__":
    b = build(sys.argv[1])
    b.save(sys.argv[2])
