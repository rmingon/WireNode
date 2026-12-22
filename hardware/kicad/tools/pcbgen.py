"""Outils de génération PCB WireNode (KiCad 7 pcbnew) : chargement du netlist,
placement (manuel + automatique glouton pour les passifs), classes de nets,
export / import Specctra pour Freerouting, plans de masse."""
import json, math, os, sys
import pcbnew
from sexp import parse, find, findall

KICAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPDIR = "/usr/share/kicad/footprints"
MM = pcbnew.FromMM

def netlist(path):
    t = parse(open(path, encoding="utf-8").read())[0]
    comps, nets = {}, {}
    for c in findall(find(t, "components"), "comp"):
        ref = str(find(c, "ref")[1])
        d = {"value": str(find(c, "value")[1]), "fp": str(find(c, "footprint")[1]), "fields": {}}
        fl = find(c, "fields")
        if fl:
            for f in findall(fl, "field"):
                if len(f) > 2:
                    d["fields"][str(find(f, "name")[1])] = str(f[2])
        props = {str(find(p, "name")[1]): str(find(p, "value")[1]) for p in findall(c, "property") if find(p, "value")}
        d["dnp"] = "dnp" in props
        ts = find(c, "tstamps")
        d["uuid"] = str(ts[1]) if ts else None
        comps[ref] = d
    for n in findall(find(t, "nets"), "net"):
        name = str(find(n, "name")[1])
        nets[name] = [(str(find(x, "ref")[1]), str(find(x, "pin")[1])) for x in findall(n, "node")]
    return comps, nets

def load_fp(fpid):
    lib, name = fpid.split(":")
    path = os.path.join(KICAD, "lib", "WireNode.pretty") if lib == "WireNode" else os.path.join(FPDIR, lib + ".pretty")
    fp = pcbnew.FootprintLoad(path, name)
    assert fp, fpid
    fp.SetFPIDAsString(fpid) if hasattr(fp, "SetFPIDAsString") else None
    lid = pcbnew.LIB_ID(lib, name)
    fp.SetFPID(lid)
    return fp

class Board:
    def __init__(self, name, netfile, layers=2):
        self.name = name
        self.path = os.path.join(KICAD, name, "wirenode-%s.kicad_pcb" % name)
        tpl = "/tmp/tpl_%s.kicad_pcb" % name   # gabarit mécanique (contour, borniers, header)
        self.bd = pcbnew.LoadBoard(tpl if os.path.exists(tpl) else self.path)
        self.comps, self.nets = netlist(netfile)
        if layers != self.bd.GetCopperLayerCount():
            self.bd.SetCopperLayerCount(layers)
            ls = self.bd.GetEnabledLayers()
            for l in (pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu)[:layers - 2]:
                ls.AddLayer(l)
            self.bd.SetEnabledLayers(ls)
            self.bd.SetVisibleLayers(ls)
        bb = self.bd.GetBoardEdgesBoundingBox()
        self.edge = (bb.GetLeft() / 1e6, bb.GetTop() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6)
        self.fps = {}
        # footprints existants (gabarit) : on garde la position si le modèle correspond
        keep = {}
        for fp in list(self.bd.GetFootprints()):
            ref = fp.GetReference()
            c = self.comps.get(ref)
            if c and c["fp"] == fp.GetFPIDAsString():
                keep[ref] = fp
            else:
                self.bd.Remove(fp)
        self.netinfo = {}
        for n in self.nets:
            ni = pcbnew.NETINFO_ITEM(self.bd, n)
            self.bd.Add(ni)
            self.netinfo[n] = ni
        self.pin2net = {}
        for n, nodes in self.nets.items():
            for r, p in nodes:
                self.pin2net[(r, p)] = n
        for ref, c in self.comps.items():
            fp = keep.get(ref)
            if fp is None:
                fp = load_fp(c["fp"])
                fp.SetReference(ref)
                self.bd.Add(fp)
                fp.SetPosition(pcbnew.VECTOR2I(MM(-50), MM(-50)))  # hors carte = non placé
                fp._placed = False
            else:
                fp._placed = True
            fp.SetValue(c["value"])
            if c.get("uuid"):
                fp.SetPath(pcbnew.KIID_PATH("/" + c["uuid"]))
            for k, v in c["fields"].items():
                fp.SetField(k, v) if hasattr(fp, "SetField") else None
            if c["dnp"]:
                fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
            for pad in fp.Pads():
                n = self.pin2net.get((ref, pad.GetNumber()))
                if n:
                    pad.SetNet(self.netinfo[n])
            self.fps[ref] = fp
        self.placed = {r for r, f in self.fps.items() if f._placed}

    # ------------------------------------------------------------ placement
    def place(self, ref, x, y, rot=0, side="F"):
        fp = self.fps[ref]
        if fp.IsFlipped():
            fp.Flip(fp.GetPosition(), False)
        fp.SetOrientationDegrees(0)
        fp.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
        if side == "B":
            fp.Flip(fp.GetPosition(), False)
        fp.SetOrientationDegrees(rot)
        self.placed.add(ref)
        getattr(self, "_bbc", {}).pop(ref, None)

    def track(self, net, side, pts, width, locked=True):
        for a, c in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(self.bd)
            t.SetStart(pcbnew.VECTOR2I(MM(a[0]), MM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(MM(c[0]), MM(c[1])))
            t.SetWidth(MM(width)); t.SetLayer(pcbnew.B_Cu if side == "B" else pcbnew.F_Cu)
            t.SetNet(self.netinfo[net]); t.SetLocked(locked)
            self.bd.Add(t)

    def bbox(self, ref, margin=0.15):
        if not hasattr(self, "_bbc"):
            self._bbc = {}
        if ref not in self._bbc:
            self._bbc[ref] = self._bbox(ref)
        b = self._bbc[ref]
        return (b[0] - margin, b[1] - margin, b[2] + margin, b[3] + margin)

    def _bbox(self, ref, margin=0.0):
        fp = self.fps[ref]
        fp.BuildCourtyardCaches()
        cy = fp.GetCourtyard(pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd)
        if cy.OutlineCount() > 0:
            b = cy.BBox()
        else:
            b = fp.GetBoundingBox(False, False)
        return (b.GetLeft() / 1e6 - margin, b.GetTop() / 1e6 - margin, b.GetRight() / 1e6 + margin, b.GetBottom() / 1e6 + margin)

    def sides(self, ref):
        fp = self.fps[ref]
        tht = any(p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH) for p in fp.Pads())
        if tht:
            return {"F", "B"}
        return {"B" if fp.IsFlipped() else "F"}

    def overlaps(self, ref, extra_keepouts=(), margin=0.15):
        b = self.bbox(ref, margin)
        e = self.edge
        if b[0] < e[0] + 0.3 or b[1] < e[1] + 0.3 or b[2] > e[2] - 0.3 or b[3] > e[3] - 0.3:
            return True
        s = self.sides(ref)
        myside = "B" if self.fps[ref].IsFlipped() else "F"
        for o in self.placed:
            if o == ref:
                continue
            so = self.sides(o)
            if not (s & so):
                continue
            oside = "B" if self.fps[o].IsFlipped() else "F"
            if len(so) == 2 and len(s) == 1 and oside != myside:
                # pièce traversante de l'autre face : seules ses pastilles gênent
                boxes = self._bbc.get(("pads", o)) or []
                for pd in ([] if boxes else self.fps[o].Pads()):
                    pb = pd.GetBoundingBox()
                    boxes.append((pb.GetLeft() / 1e6 - 0.3, pb.GetTop() / 1e6 - 0.3, pb.GetRight() / 1e6 + 0.3, pb.GetBottom() / 1e6 + 0.3))
                self._bbc[("pads", o)] = boxes
            else:
                boxes = [self.bbox(o, 0)]
            for c in boxes:
                if b[0] < c[2] and c[0] < b[2] and b[1] < c[3] and c[1] < b[3]:
                    return True
        for side, kb in extra_keepouts:
            if side in s and b[0] < kb[2] and kb[0] < b[2] and b[1] < kb[3] and kb[1] < b[3]:
                return True
        return False

    def anchor_points(self, ref, ignore=("GND",)):
        pts = []
        for pad in self.fps[ref].Pads():
            n = pad.GetNetname()
            if not n or n in ignore:
                continue
            for r, p in self.nets.get(n, []):
                if r != ref and r in self.placed:
                    for op in self.fps[r].Pads():
                        if op.GetNumber() == p:
                            q = op.GetPosition()
                            pts.append((q.x / 1e6, q.y / 1e6, 3.0 if len(self.nets[n]) <= 3 else 1.0))
        return pts

    def auto_place(self, refs, regions, keepouts=(), step=0.5, rots=(0, 90), margin=0.15):
        """regions : liste de (side, (x0, y0, x1, y1)). Placement glouton : la pièce la
        plus connectée aux pièces déjà placées d'abord, au plus près de ses ancres."""
        todo = [r for r in refs if r not in self.placed]
        failed = []
        while todo:
            todo.sort(key=lambda r: -len(self.anchor_points(r)))
            ref = todo.pop(0)
            pts = self.anchor_points(ref) or [((regions[0][1][0] + regions[0][1][2]) / 2, (regions[0][1][1] + regions[0][1][3]) / 2, 1)]
            W = sum(w for _, _, w in pts)
            cx = sum(x * w for x, _, w in pts) / W
            cy = sum(y * w for _, y, w in pts) / W
            best = None
            cands = []
            for side, (x0, y0, x1, y1) in regions:
                x = x0
                while x <= x1:
                    y = y0
                    while y <= y1:
                        d = (x - cx) ** 2 + (y - cy) ** 2 + (4.0 if side == "B" else 0)
                        cands.append((d, x, y, side))
                        y += step
                    x += step
            cands.sort()
            for d, x, y, side in cands:
                for rot in rots:
                    self.place(ref, x, y, rot, side)
                    if not self.overlaps(ref, keepouts, margin):
                        # coût réel : longueur vers les ancres
                        best = (x, y, rot, side)
                        break
                    self.placed.discard(ref)
                if best:
                    break
            if not best:
                failed.append(ref)
                self.place(ref, -50, -50)
                self.placed.discard(ref)
        return failed

    # ------------------------------------------------------------ règles / zones
    def zone(self, net, layer, priority=0, clearance=0.25, min_w=0.2, thermal=0.3):
        e = self.edge
        z = pcbnew.ZONE(self.bd)
        z.SetLayer(layer)
        z.SetNet(self.netinfo[net])
        o = z.Outline()
        o.NewOutline()
        for x, y in ((e[0], e[1]), (e[2], e[1]), (e[2], e[3]), (e[0], e[3])):
            o.Append(MM(x), MM(y))
        z.SetLocalClearance(MM(clearance))
        z.SetMinThickness(MM(min_w))
        z.SetThermalReliefGap(MM(thermal))
        z.SetThermalReliefSpokeWidth(MM(0.4))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetAssignedPriority(priority) if hasattr(z, "SetAssignedPriority") else z.SetPriority(priority)
        self.bd.Add(z)
        return z

    def keepout_pour(self, x0, y0, x1, y1, layers=("F", "B")):
        z = pcbnew.ZONE(self.bd)
        z.SetIsRuleArea(True)
        z.SetDoNotAllowCopperPour(True)
        z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False); z.SetDoNotAllowPads(False)
        z.SetDoNotAllowFootprints(False)
        ls = pcbnew.LSET()
        for l in layers:
            ls.AddLayer({"F": pcbnew.F_Cu, "B": pcbnew.B_Cu, "1": pcbnew.In1_Cu, "2": pcbnew.In2_Cu,
                        "3": pcbnew.In3_Cu, "4": pcbnew.In4_Cu}[l])
        z.SetLayerSet(ls)
        o = z.Outline(); o.NewOutline()
        for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            o.Append(MM(x), MM(y))
        self.bd.Add(z)

    def fill(self):
        f = pcbnew.ZONE_FILLER(self.bd)
        f.Fill(self.bd.Zones())

    def save(self, path=None):
        self.bd.Save(path or self.path)

def write_pro(path, power_nets, classes=None, patterns=None, fine=False):
    """fine : règles fines JLC multicouche (0,127 mm ; via 0,45/0,25, sans surcoût)."""
    pro = json.load(open(path))
    rules = {
        "min_clearance": 0.15, "min_track_width": 0.15, "min_via_diameter": 0.5, "min_via_annular_width": 0.13,
        "min_through_hole_diameter": 0.3, "min_hole_to_hole": 0.25, "min_hole_clearance": 0.25,
        "min_copper_edge_clearance": 0.3, "min_silk_clearance": 0.0, "min_text_height": 0.8,
        "min_text_thickness": 0.12, "allow_blind_buried_vias": False, "allow_microvias": False,
    }
    if fine:
        rules.update({"min_clearance": 0.127, "min_track_width": 0.1, "min_via_diameter": 0.45,
                      "min_via_annular_width": 0.1, "min_through_hole_diameter": 0.25, "min_hole_clearance": 0.2, "min_resolved_spokes": 1,
                      "min_copper_edge_clearance": 0.25})
    dcl, dtw, dvd, dvh = (0.127, 0.127, 0.45, 0.25) if fine else (0.15, 0.2, 0.6, 0.3)
    pro.setdefault("board", {}).setdefault("design_settings", {})["rules"] = rules
    pro["board"]["design_settings"]["track_widths"] = [0.0, 0.15, 0.2, 0.3, 0.5, 0.8]
    pro["board"]["design_settings"]["via_dimensions"] = [{"diameter": 0.0, "drill": 0.0}, {"diameter": dvd, "drill": dvh}, {"diameter": 0.8, "drill": 0.4}]
    def cls(name, cl, tw, vd=dvd, vh=dvh):
        return {"name": name, "clearance": cl, "track_width": tw, "via_diameter": vd, "via_drill": vh,
                "microvia_diameter": 0.3, "microvia_drill": 0.1, "diff_pair_width": 0.2, "diff_pair_gap": 0.25,
                "diff_pair_via_gap": 0.25, "wire_width": 6, "bus_width": 12, "line_style": 0,
                "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)"}
    classes = classes or []
    pro["net_settings"] = {
        "classes": [cls("Default", dcl, dtw), cls("Power", 0.2, 0.5, 0.8, 0.4)] + [cls(*c) for c in classes],
        "meta": {"version": 3},
        "net_colors": None,
        "netclass_assignments": None,
        "netclass_patterns": [{"netclass": "Power", "pattern": p} for p in power_nets] +
                             [{"netclass": c, "pattern": p} for c, p in (patterns or [])],
    }
    json.dump(pro, open(path, "w"), indent=2)

def apply_netclasses(bd, pro_path):
    """Applique au BOARD chargé les classes et motifs du .kicad_pro (pcbnew 7 ne les lit pas
    en mode script), pour que l'export Specctra et Freerouting les respectent."""
    import fnmatch
    pro = json.load(open(pro_path))
    ns = bd.GetDesignSettings().m_NetSettings
    classes = {}
    for c in pro["net_settings"]["classes"]:
        nc = ns.m_DefaultNetClass if c["name"] == "Default" else pcbnew.NETCLASS(c["name"])
        nc.SetClearance(MM(c["clearance"])); nc.SetTrackWidth(MM(c["track_width"]))
        nc.SetViaDiameter(MM(c["via_diameter"])); nc.SetViaDrill(MM(c["via_drill"]))
        if c["name"] != "Default":
            ns.m_NetClasses[c["name"]] = nc
        classes[c["name"]] = nc
    assigned = {}
    for name, net in bd.GetNetsByName().items():
        name = str(name)
        nc = classes["Default"]
        for pat in pro["net_settings"]["netclass_patterns"]:
            if fnmatch.fnmatchcase(name, pat["pattern"]):
                nc = classes[pat["netclass"]]
                break
        net.SetNetClass(nc)
        assigned[name] = nc.GetName() if nc is not classes["Default"] else "Default"
    return assigned, {k: v.GetTrackWidth() / 1e6 for k, v in classes.items()}
