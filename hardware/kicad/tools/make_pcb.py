"""Chaîne complète PCB : placement -> Freerouting -> plans de masse -> sauvegarde.
    python3 make_pcb.py lower|upper
Le netlist est réexporté du schéma par kicad-cli 7."""
import os, subprocess, sys, shutil
import pcbnew
import pcbgen, route

KICAD = pcbgen.KICAD
POWER = {
    "lower": ["GND", "/TV+", "/VIN_P", "/VIN", "+5V", "/SW", "/TOUT1", "/TOUT2", "/+5V_OR", "/VBUS", "+3V3"],
    "upper": ["/TV+", "/VBUS"],
}

# Côté terrain des optos : isolation fonctionnelle, 1 mm de dégagement
# Carte haute : 3,3 V et masse en 0,25 mm, compatibles avec les broches au pas de 0,4 mm du QFN-68
CLASSES = {"lower": [("Iso", 1.0, 0.3)], "upper": [("Pwr3V3", 0.15, 0.25)]}
PATTERNS = {"lower": [("Iso", "/COM_ISO"), ("Iso", "/TIN*"), ("Iso", "/A?")],
            "upper": [("Pwr3V3", "GND"), ("Pwr3V3", "+3V3"), ("Pwr3V3", "/+3V3_ETH"), ("Pwr3V3", "/+3V3A"),
                      ("Pwr3V3", "/VDDK")]}
KEEPOUTS = {"lower": [(56.0, 89.0, 86.0, 111.0)]}

def main(name):
    d = os.path.join(KICAD, name)
    sch = os.path.join(d, "wirenode-%s.kicad_sch" % name)
    net = "/tmp/%s.net" % name
    subprocess.run(["kicad-cli", "sch", "export", "netlist", "-o", net, sch], check=True, capture_output=True)
    pro = os.path.join(d, "wirenode-%s.kicad_pro" % name)
    mod = __import__("gen_%s_pcb" % name)
    b = mod.build(net)
    for fp in b.bd.GetFootprints():
        t = fp.Reference()
        t.SetTextSize(pcbnew.VECTOR2I(pcbgen.MM(0.8), pcbgen.MM(0.8)))
        t.SetTextThickness(pcbgen.MM(0.12))
    tmp = "/tmp/rt_%s" % name
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp); os.chmod(tmp, 0o777)
    path = os.path.join(d, "wirenode-%s.kicad_pcb" % name)
    b.save(path)
    pcbgen.write_pro(pro, POWER[name], CLASSES.get(name), PATTERNS.get(name))
    bd = pcbnew.LoadBoard(path)
    prepare(name, bd, pro)
    route.export_dsn(bd, tmp + "/b.dsn")
    if os.environ.get("NOROUTE"):
        return
    log = route.run_freerouting(tmp + "/b.dsn", tmp + "/b.ses", passes=int(os.environ.get("PASSES", "60")))
    print("\n".join(l for l in log.splitlines() if "unrouted" in l.lower() or "completed" in l.lower() or "error" in l.lower())[-2000:])
    finish(name, bd)


def prepare(name, bd, pro):
    """Classes de nets et, en 4 couches, plan GND plein sur In1 (déclaré avant l'export DSN :
    Freerouting relie la masse par vias) ; In2 reste une couche signal (+3V3 routé)."""
    pcbgen.apply_netclasses(bd, pro)
    n = bd.GetCopperLayerCount()
    if n >= 4:
        pb = pcbgen.Board.__new__(pcbgen.Board)
        pb.bd = bd
        e = bd.GetBoardEdgesBoundingBox()
        pb.edge = (e.GetLeft() / 1e6, e.GetTop() / 1e6, e.GetRight() / 1e6, e.GetBottom() / 1e6)
        pb.netinfo = {"GND": bd.GetNetsByName()["GND"]}
        planes = [pcbnew.In1_Cu] + ([pcbnew.In4_Cu] if n == 6 else [])
        for l in planes:
            pb.zone("GND", l)
            bd.SetLayerType(l, pcbnew.LT_POWER)
        for l in ([pcbnew.In2_Cu] if n == 4 else [pcbnew.In2_Cu, pcbnew.In3_Cu]):
            bd.SetLayerType(l, pcbnew.LT_SIGNAL)


def finish(name, bd=None):
    """Import du SES de /tmp/rt_<name>, plans de masse, remplissage, sauvegarde."""
    d = os.path.join(KICAD, name)
    path = os.path.join(d, "wirenode-%s.kicad_pcb" % name)
    tmp = "/tmp/rt_%s" % name
    if bd is None:
        bd = pcbnew.LoadBoard(path)
        prepare(name, bd, os.path.join(d, "wirenode-%s.kicad_pro" % name))
    ntr, nvia = route.import_ses(bd, tmp + "/b.ses")
    print("pistes", ntr, "vias", nvia)
    zb = pcbgen.Board.__new__(pcbgen.Board)
    zb.bd = bd
    bb = bd.GetBoardEdgesBoundingBox()
    zb.edge = (bb.GetLeft() / 1e6, bb.GetTop() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6)
    zb.netinfo = {"GND": bd.GetNetsByName()["GND"]}
    for l in [pcbnew.F_Cu, pcbnew.B_Cu]:
        zb.zone("GND", l)
    for l in {4: [pcbnew.In2_Cu], 6: [pcbnew.In2_Cu, pcbnew.In3_Cu]}.get(bd.GetCopperLayerCount(), []):
        zb.zone("GND", l)                      # remplissage masse des vides des couches signal internes
    for k in KEEPOUTS.get(name, []):
        zb.keepout_pour(*k)
    zb.fill()
    bd.Save(path)
    print("ok", path)


def drc(name):
    """DRC kicad-cli 9 (conteneur). Retourne le rapport JSON."""
    import json
    subprocess.run(["/tmp/kc9.sh", name, "kicad-cli", "pcb", "drc", "--severity-all", "--schematic-parity",
                    "--format", "json", "-o", "drc.json", "wirenode-%s.kicad_pcb" % name],
                   capture_output=True, text=True)
    p = os.path.join(KICAD, name, "drc.json")
    r = json.load(open(p))
    os.remove(p)
    return r

def silk_fix(name, rounds=3):
    """Masque les références sérigraphiées qui chevauchent du cuivre, d'autres textes ou le bord."""
    path = os.path.join(KICAD, name, "wirenode-%s.kicad_pcb" % name)
    for _ in range(rounds):
        r = drc(name)
        bad = set()
        for v in r.get("violations", []):
            if v["type"].startswith("silk") or v["type"] in ("text_height", "text_thickness"):
                for it in v["items"]:
                    m = __import__("re").search(r"Reference '?\"?([A-Z]+[0-9]+)", it["description"]) or \
                        __import__("re").search(r"of ([A-Z]+[0-9]+)", it["description"])
                    if m and "Reference" in it["description"]:
                        bad.add(m.group(1))
        if not bad:
            break
        bd = pcbnew.LoadBoard(path)
        for fp in bd.GetFootprints():
            if fp.GetReference() in bad:
                fp.Reference().SetVisible(False)
        bd.Save(path)
    return drc(name)

def summary(r):
    from collections import Counter
    c = Counter(v["type"] for v in r.get("violations", []))
    c2 = Counter(v["type"] for v in r.get("schematic_parity", []))
    return dict(c), len(r.get("unconnected_items", [])), dict(c2)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "finish":
        finish(sys.argv[1])
    else:
        main(sys.argv[1])
    print(summary(silk_fix(sys.argv[1])))
