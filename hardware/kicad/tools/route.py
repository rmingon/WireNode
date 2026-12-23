"""Routage Freerouting : export DSN (pcbnew 7), routage (Java 25 en conteneur,
réseau coupé), import SES maison (pistes et vias), puis plans de masse."""
import os, re, subprocess, sys
import pcbnew
from sexp import parse, find, findall

def export_dsn(bd, path, classes=None, intra=None):
    """classes : {net: classe}. L'export de pcbnew 7 en mode script laisse tous les nets dans
    kicad_default (largeurs et isolements ignorés par Freerouting) : on réécrit les listes.
    intra : {classe: isolement en mm entre nets de cette même classe} (pendant du .kicad_dru)."""
    assert pcbnew.ExportSpecctraDSN(bd, path)
    if not classes:
        return
    s = open(path).read()
    rx = re.compile(r'\(class (\S+)((?:\s+(?:"[^"]*"|[^\s()"]+))*)\s*\(circuit')
    tok = lambda t: re.findall(r'"[^"]*"|[^\s()"]+', t)
    every = [n for m in rx.finditer(s) for n in tok(m.group(2))]
    lists = {}
    for n in every:
        lists.setdefault(classes.get(n.strip('"'), "Default"), []).append(n)
    def sub(m):
        name = "Default" if m.group(1) == "kicad_default" else m.group(1)
        return "(class %s %s\n      (circuit" % (m.group(1), "\n      ".join(lists.pop(name, [])))
    s = rx.sub(sub, s)
    assert not lists, "classes absentes du DSN : %s" % list(lists)
    rules = "".join("    (class_class\n      (classes %s %s)\n      (rule\n        (clearance %g)\n      )\n    )\n"
                    % (c, c, v * 1000) for c, v in (intra or {}).items())
    s = s.replace("  )\n  (wiring", rules + "  )\n  (wiring", 1)
    s = s.replace("(clearance 127.1", "(clearance 130")     # 3 µm de garde contre les arrondis
    open(path, "w").write(s)

def check_widths(bd, classes, widths, tol=0.02):
    """Pistes plus fines que la largeur de leur classe : {net: longueur en mm}."""
    bad = {}
    for t in bd.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            continue
        n = t.GetNetname()
        if t.GetWidth() / 1e6 < widths[classes.get(n, "Default")] - tol:
            bad[n] = round(bad.get(n, 0) + t.GetLength() / 1e6, 2)
    return bad

def run_freerouting(dsn, ses, passes=100, timeout=1500):
    d = os.path.dirname(dsn)
    cmd = ["/tmp/fr.sh", d, "-de", "/w/" + os.path.basename(dsn), "-do", "/w/" + os.path.basename(ses),
           "-mp", str(passes), "--gui.enabled=false"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    log = r.stdout + r.stderr
    open(ses + ".log", "w").write(log)
    return log

def import_ses(bd, ses, min_width=108000):
    t = parse(open(ses).read())[0]
    res = find(find(t, "routes"), "resolution")
    unit, val = str(res[1]), float(res[2])
    scale = {"um": 1000.0, "mm": 1e6, "mil": 25400.0, "inch": 25.4e6}[unit] / val  # -> nm
    nets = {n.GetNetname(): n for n in bd.GetNetsByName().values()} if False else None
    netmap = bd.GetNetsByName()
    layers = {bd.GetLayerName(l): l for l in range(pcbnew.PCB_LAYER_ID_COUNT)}
    lib = find(find(t, "routes"), "library_out")
    padstacks = {}
    if lib:
        for ps in findall(lib, "padstack"):
            name = str(ps[1])
            m = re.search(r"(\d+):(\d+)_um", name)
            if m:
                padstacks[name] = (int(m.group(1)) * 1000, int(m.group(2)) * 1000)
    no = find(find(t, "routes"), "network_out")
    done = {t.GetNetname() for t in bd.GetTracks()}    # nets prétracés (verrouillés) : déjà en place
    ntr = nvia = 0
    for net in findall(no, "net"):
        nname = str(net[1])
        if nname in done:
            continue
        ni = netmap[nname] if netmap.has_key(nname) else None
        for w in findall(net, "wire"):
            p = find(w, "path")
            layer = layers[str(p[1])]
            width = max(int(float(p[2]) * scale), min_width)   # rétrécissements ponctuels de Freerouting
            pts = [float(v) for v in p[3:] if not isinstance(v, list)]
            xy = [(int(pts[i] * scale), -int(pts[i + 1] * scale)) for i in range(0, len(pts) - 1, 2)]
            for a, b in zip(xy, xy[1:]):
                tr = pcbnew.PCB_TRACK(bd)
                tr.SetStart(pcbnew.VECTOR2I(*a)); tr.SetEnd(pcbnew.VECTOR2I(*b))
                tr.SetWidth(width); tr.SetLayer(layer)
                if ni: tr.SetNet(ni)
                bd.Add(tr); ntr += 1
        for v in findall(net, "via"):
            name = str(v[1])
            x, y = float(v[2]), float(v[3])
            dia, drill = padstacks.get(name, (600000, 300000))
            via = pcbnew.PCB_VIA(bd)
            via.SetPosition(pcbnew.VECTOR2I(int(x * scale), -int(y * scale)))
            via.SetWidth(dia); via.SetDrill(drill)
            via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            if ni: via.SetNet(ni)
            bd.Add(via); nvia += 1
    return ntr, nvia

if __name__ == "__main__":
    bd = pcbnew.LoadBoard(sys.argv[1])
    export_dsn(bd, "/tmp/rt/x.dsn")
