"""Routage Freerouting : export DSN (pcbnew 7), routage (Java 25 en conteneur,
réseau coupé), import SES maison (pistes et vias), puis plans de masse."""
import os, re, subprocess, sys
import pcbnew
from sexp import parse, find, findall

def export_dsn(bd, path):
    assert pcbnew.ExportSpecctraDSN(bd, path)

def run_freerouting(dsn, ses, passes=100, timeout=1500):
    d = os.path.dirname(dsn)
    cmd = ["/tmp/fr.sh", d, "-de", "/w/" + os.path.basename(dsn), "-do", "/w/" + os.path.basename(ses),
           "-mp", str(passes), "--gui.enabled=false"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    log = r.stdout + r.stderr
    open(ses + ".log", "w").write(log)
    return log

def import_ses(bd, ses):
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
    ntr = nvia = 0
    for net in findall(no, "net"):
        nname = str(net[1])
        ni = netmap[nname] if netmap.has_key(nname) else None
        for w in findall(net, "wire"):
            p = find(w, "path")
            layer = layers[str(p[1])]
            width = int(float(p[2]) * scale)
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
