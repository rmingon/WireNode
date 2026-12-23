"""Chaîne complète PCB : placement -> Freerouting -> plans de masse -> sauvegarde.
    python3 make_pcb.py lower|upper
Le netlist est réexporté du schéma par kicad-cli 7."""
import math, os, subprocess, sys, shutil
import pcbnew
import pcbgen, route, sync_pcb

KICAD = pcbgen.KICAD
POWER = {
    "lower": ["GND", "/TV+", "/VIN_P", "/VIN", "+5V", "/SW", "/TOUT1", "/TOUT2", "/+5V_OR", "/VBUS", "+3V3"],
    "upper": ["/TV+", "/VBUS"],
}

# Côté terrain des optos : isolation fonctionnelle, 1 mm de dégagement
# Carte haute : 3,3 V et masse en 0,25 mm, compatibles avec les broches au pas de 0,4 mm du QFN-68
# Ligne : points milieux côté câble du magjack (PoE v2), 0,5 mm vers la logique
CLASSES = {"lower": [("Iso", 1.0, 0.3)], "upper": [("Pwr3V3", 0.127, 0.25), ("Ligne", 0.5, 0.3)]}
PATTERNS = {"lower": [("Iso", "/COM_ISO"), ("Iso", "/TIN*"), ("Iso", "/A?")],
            "upper": [("Pwr3V3", "GND"), ("Pwr3V3", "+3V3"), ("Pwr3V3", "/+3V3_ETH"), ("Pwr3V3", "/+3V3A"),
                      ("Pwr3V3", "/VDDK"), ("Ligne", "/POE_*")]}
INTRA = {"lower": {"Iso": 0.2}, "upper": {"Ligne": 0.2}}      # même valeurs que les .kicad_dru
KEEPOUTS = {"lower": [(56.0, 89.0, 82.2, 111.0)]}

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
    rules(name)
    bd = pcbnew.LoadBoard(path)
    cls = prepare(name, bd, pro)
    route.export_dsn(bd, tmp + "/b.dsn", cls[0], INTRA.get(name))
    if os.environ.get("NOROUTE"):
        return
    log = route.run_freerouting(tmp + "/b.dsn", tmp + "/b.ses", passes=int(os.environ.get("PASSES", "60")))
    print("\n".join(l for l in log.splitlines() if "unrouted" in l.lower() or "completed" in l.lower() or "error" in l.lower())[-2000:])
    finish(name, bd)


def rules(name):
    """Règles et classes dans le .kicad_pro. À rappeler après chaque Save : pcbnew y réécrit ses défauts."""
    pcbgen.write_pro(os.path.join(KICAD, name, "wirenode-%s.kicad_pro" % name), POWER[name],
                     CLASSES.get(name), PATTERNS.get(name), fine=name == "upper")


def prepare(name, bd, pro):
    """Classes de nets et, en 4 couches, plan GND plein sur In1 (déclaré avant l'export DSN :
    Freerouting relie la masse par vias) ; In2 reste une couche signal (+3V3 routé)."""
    cls = pcbgen.apply_netclasses(bd, pro)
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
    return cls


def stitch(bd, dia, drill, step=2.5, ep=None):
    """Vias GND de couture là où la masse est coulée sur toutes les couches (la coulée respecte déjà
    les isolements), et vias thermiques sous le pad central de `ep`. À appeler après remplissage."""
    mm, V = pcbgen.MM, pcbnew.VECTOR2I
    gnd = bd.GetNetsByName()["GND"]
    zones = [z for z in bd.Zones() if not z.GetIsRuleArea()]
    holes = [(p.GetPosition(), max(p.GetDrillSize())) for p in bd.GetPads() if p.GetDrillSize().x] + \
            [(t.GetPosition(), t.GetDrill()) for t in bd.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
    smd = []
    for p in bd.GetPads():
        if not p.GetDrillSize().x:
            b = p.GetBoundingBox()
            smd.append((b.GetLeft(), b.GetTop(), b.GetRight(), b.GetBottom()))
    g = mm(dia / 2 + 0.1)
    def far(x, y):
        return all(math.hypot(h.x - x, h.y - y) >= d / 2 + mm(drill) / 2 + mm(0.3) for h, d in holes)
    def poured(x, y):
        for z in zones:
            for k in range(9):
                a, r = k * math.pi / 4, (0 if k == 8 else mm(dia) / 2)
                if not z.HitTestFilledArea(z.GetFirstLayer(), V(int(x + r * math.cos(a)), int(y + r * math.sin(a)))):
                    return False
        return far(x, y) and not any(a - g < x < c + g and b - g < y < d + g for a, b, c, d in smd)
    others = []                                 # cuivre hors GND, pour les vias sous le pad central
    for t in bd.GetTracks():
        if t.GetNetname() != "GND" and t.Type() != pcbnew.PCB_VIA_T:
            p, q = t.GetStart(), t.GetEnd()
            others.append((p.x, p.y, q.x, q.y, t.GetWidth() / 2))
    def clear(x, y):
        for x0, y0, x1, y1, w in others:
            dx, dy = x1 - x0, y1 - y0
            u = max(0, min(1, ((x - x0) * dx + (y - y0) * dy) / float(dx * dx + dy * dy or 1)))
            if math.hypot(x0 + u * dx - x, y0 + u * dy - y) < w + mm(dia / 2 + 0.13):
                return False
        return far(x, y) and not any(a - g < x < c + g and b - g < y < d + g for a, b, c, d in top)
    def add(x, y):
        v = pcbnew.PCB_VIA(bd)
        v.SetPosition(V(int(x), int(y))); v.SetWidth(mm(dia)); v.SetDrill(mm(drill))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(gnd)
        bd.Add(v); holes.append((v.GetPosition(), mm(drill)))
    n = [0, 0]
    if ep:
        fp = bd.FindFootprintByReference(ep)
        c = fp.GetPosition()
        top = []                                # pastilles CMS de l'autre face
        for f in bd.GetFootprints():
            if f.IsFlipped() != fp.IsFlipped():
                for p in f.Pads():
                    if not p.GetDrillSize().x:
                        b = p.GetBoundingBox()
                        top.append((b.GetLeft(), b.GetTop(), b.GetRight(), b.GetBottom()))
        for i in range(-9, 10):                 # pad de 5,2 mm, pas de recherche 0,25 mm
            for j in range(-9, 10):
                x, y = c.x + mm(0.25 * i), c.y + mm(0.25 * j)
                if n[0] < 16 and all(math.hypot(h.x - x, h.y - y) > mm(0.8) for h, _ in holes) and clear(x, y):
                    add(x, y); n[0] += 1
    e = bd.GetBoardEdgesBoundingBox()
    x = e.GetLeft() + mm(1)
    while x < e.GetRight():
        y = e.GetTop() + mm(1)
        while y < e.GetBottom():
            if poured(x, y):
                add(x, y); n[1] += 1
            y += mm(step)
        x += mm(step)
    return n


def finish(name, bd=None):
    """Import du SES de /tmp/rt_<name>, plans de masse, remplissage, sauvegarde."""
    d = os.path.join(KICAD, name)
    path = os.path.join(d, "wirenode-%s.kicad_pcb" % name)
    tmp = "/tmp/rt_%s" % name
    if bd is None:
        bd = pcbnew.LoadBoard(path)
        prepare(name, bd, os.path.join(d, "wirenode-%s.kicad_pro" % name))
    cls = pcbgen.apply_netclasses(bd, os.path.join(d, "wirenode-%s.kicad_pro" % name))
    ntr, nvia = route.import_ses(bd, tmp + "/b.ses")
    print("pistes", ntr, "vias", nvia, "| sous la largeur de classe (mm) :", route.check_widths(bd, *cls))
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
    print("vias GND (sous le MCU, couture) :", stitch(bd, *((0.45, 0.25) if name == "upper" else (0.6, 0.3)),
                                                      ep="U1" if name == "upper" else None))
    zb.fill()
    bd.Save(path)
    rules(name)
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
        rules(name)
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
    silk_fix(sys.argv[1])
    sync_pcb.sync(sys.argv[1])
    print(summary(drc(sys.argv[1])))
