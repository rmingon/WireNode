"""Sorties de fabrication JLCPCB : Gerbers + perçage (zip), BOM et CPL.
    python3 fab.py lower|upper
Les références LCSC viennent des CSV de hardware/bom ; les passifs « basic »
sans référence dans ces CSV sont complétés par PASSIFS ci-dessous."""
import csv, os, re, subprocess, sys, shutil, zipfile
import pcbnew

HW = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BOMCSV = {"lower": "wirenode-v1-carte-basse-bom-jlcpcb.csv", "upper": "wirenode-v1-carte-haute-bom-jlcpcb.csv"}

# (valeur, boîtier) -> LCSC, pièces basic JLC (vérifiées sur jlcpcb.com/partdetail le 08/12/2026 pour 30p, 75R, 10n 100V, 1n 2kV, ferrite)
PASSIFS = {
    ("100n", "0402"): "C1525", ("1u", "0402"): "C52923", ("30p", "0402"): "C1570",
    ("10k", "0402"): "C25744", ("1k", "0402"): "C11702", ("4k7", "0402"): "C25900", ("5k1", "0402"): "C25905",
    ("10u", "0805"): "C15850", ("10u 10V", "0805"): "C15850", ("22u 10V", "0805"): "C45783",
    ("4u7", "0603"): "C19666", ("10n 100V", "0603"): "C84709", ("1n 2kV", "1206"): "C9196",
    ("100n 16V", "0603"): "C14663", ("100n 50V", "0603"): "C14663",
    ("75R", "0603"): "C4275", ("120R", "0603"): "C22787", ("560R", "0603"): "C23204", ("100R", "0603"): "C22775",
    ("100k", "0603"): "C25803", ("22k", "0603"): "C31850", ("4k7 1206", "1206"): "C17936",
    ("600R@100MHz", "0603"): "C1002",
}
LED = "C72043"   # LED verte 0603 basic, toutes les LEDs (couleurs à revoir si besoin)
# Non assemblés par JLC : borniers Euroclamp (achat séparé), pastilles de test, cavaliers à souder
SKIP = re.compile(r"^(J[1-4]|J8|J9|JP\d+)$")

def size(fpname):
    m = re.search(r"_(0402|0603|0805|1206|1812)_", fpname)
    return m.group(1) if m else ""

def known_codes(name):
    k = {}
    for r in csv.DictReader(open(os.path.join(HW, "bom", BOMCSV[name]), encoding="utf-8")):
        code = r["JLCPCB Part #"].strip()
        if not re.match(r"^C\d+$", code):
            continue
        for d in r["Designator"].split(","):
            d = d.strip()
            m = re.match(r"([A-Z]+)(\d+)-[A-Z]*(\d+)$", d)
            if m:
                for i in range(int(m.group(2)), int(m.group(3)) + 1):
                    k[m.group(1) + str(i)] = code
            else:
                k[d] = code
    return k

def dnp_refs(sch):
    """Références marquées DNP dans le schéma (le netlist de kicad-cli 7 ne le transmet pas)."""
    s = open(sch, encoding="utf-8").read()
    out = set()
    for blk in s.split("\n  (symbol\n")[1:]:
        m = re.search(r'\(property "Reference" "([^"]+)"', blk)
        if m and "(dnp yes)" in blk[:blk.find("(property")]:
            out.add(m.group(1))
    return out

def natkey(r):
    m = re.match(r"([A-Z]+)(\d+)", r)
    return (m.group(1), int(m.group(2))) if m else (r, 0)

def main(name):
    d = os.path.join(HW, "kicad", name)
    pcb = os.path.join(d, "wirenode-%s.kicad_pcb" % name)
    out = os.path.join(d, "fab")
    shutil.rmtree(out, ignore_errors=True)
    g = os.path.join(out, "gerbers")
    os.makedirs(g)
    bd = pcbnew.LoadBoard(pcb)
    n = bd.GetCopperLayerCount()
    layers = ["F.Cu"] + (["In1.Cu", "In2.Cu"] if n == 4 else []) + ["B.Cu", "F.Paste", "B.Paste", "F.SilkS", "B.SilkS",
                                                                    "F.Mask", "B.Mask", "Edge.Cuts"]
    subprocess.run(["kicad-cli", "pcb", "export", "gerbers", "--layers", ",".join(layers), "--subtract-soldermask",
                    "--no-protel-ext", "-o", g + "/", pcb], check=True, capture_output=True)
    subprocess.run(["kicad-cli", "pcb", "export", "drill", "--format", "excellon", "--drill-origin", "absolute",
                    "--excellon-units", "mm", "--excellon-separate-th", "--generate-map", "--map-format", "gerberx2",
                    "-o", g + "/", pcb], check=True, capture_output=True)
    zp = os.path.join(out, "wirenode-%s-gerbers.zip" % name)
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(os.listdir(g)):
            z.write(os.path.join(g, f), f)
    codes = known_codes(name)
    dnp = dnp_refs(os.path.join(d, "wirenode-%s.kicad_sch" % name))
    groups, cpl, manque = {}, [], []
    for fp in bd.GetFootprints():
        ref = fp.GetReference()
        attr = fp.GetAttributes()
        if ref in dnp or SKIP.match(ref) or attr & pcbnew.FP_EXCLUDE_FROM_BOM or attr & pcbnew.FP_BOARD_ONLY:
            continue
        val = fp.GetValue()
        fpn = fp.GetFPID().GetLibItemName().wx_str()
        code = codes.get(ref) or PASSIFS.get((val, size(fpn))) or (LED if fpn.startswith("LED_") else "")
        if not code:
            manque.append(ref)
        key = (val, fpn, code)
        groups.setdefault(key, []).append(ref)
        p = fp.GetPosition()
        cpl.append((ref, "%.3f" % (p.x / 1e6), "%.3f" % (-p.y / 1e6), "Bottom" if fp.IsFlipped() else "Top",
                    "%.1f" % (fp.GetOrientationDegrees() % 360)))
    with open(os.path.join(out, "wirenode-%s-bom-jlc.csv" % name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "JLCPCB Part #"])
        for (val, fpn, code), refs in sorted(groups.items(), key=lambda kv: natkey(sorted(kv[1], key=natkey)[0])):
            w.writerow([val, ",".join(sorted(refs, key=natkey)), fpn, code])
    with open(os.path.join(out, "wirenode-%s-cpl-jlc.csv" % name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for row in sorted(cpl, key=lambda r: natkey(r[0])):
            w.writerow(row)
    print("DNP exclus :", sorted(dnp, key=natkey))
    print(name, "gerbers:", len(os.listdir(g)), "bom lignes:", len(groups), "cpl:", len(cpl), "sans LCSC:", manque)

if __name__ == "__main__":
    for n in sys.argv[1:]:
        main(n)
