"""Génération de schémas KiCad 7 (format 20230121) « par étiquettes ».

Chaque broche reçoit un court fil et une étiquette de net (ou un symbole
d'alimentation, ou un drapeau de non-connexion). Le placement des symboles
est donné à la main, bloc par bloc, dans gen_sch.py.
"""
import copy, os, uuid as _uuid
from sexp import parse, dump, find, findall, Str
from lcsc import generic

KICAD_SYM_DIR = "/usr/share/kicad/symbols"
NS = _uuid.UUID("6f1c2a52-6b0e-4c55-9a51-77e1b1c0de01")

def uid(*parts):
    return str(_uuid.uuid5(NS, "/".join(str(p) for p in parts)))

FONT = ["effects", ["font", ["size", 1.27, 1.27]]]

# ---------------------------------------------------------------- librairies
_libcache = {}

def _lib(path):
    if path not in _libcache:
        tree = parse(open(path, encoding="utf-8").read())[0]
        _libcache[path] = {str(s[1]): s for s in findall(tree, "symbol")}
    return _libcache[path]

CUSTOM = {}   # nom -> S-expr de symbole (librairie WireNode)
_CUSTOM_IC = set()   # symboles dessinés par make_ic

def get_symbol(lib_id):
    lib, name = lib_id.split(":")
    if lib == "WireNode":
        sym = copy.deepcopy(CUSTOM[name])
    else:
        syms = _lib(os.path.join(KICAD_SYM_DIR, lib + ".kicad_sym"))
        sym = copy.deepcopy(syms[name])
        ext = find(sym, "extends")
        if ext:
            parent = copy.deepcopy(syms[str(ext[1])])
            pname = str(ext[1])
            props = {str(p[1]): p for p in findall(sym, "property")}
            new = [parent[0], Str(name)]
            for e in parent[2:]:
                if isinstance(e, list) and e[0] == "property" and str(e[1]) in props:
                    new.append(props.pop(str(e[1])))
                elif isinstance(e, list) and e[0] == "symbol":
                    e[1] = Str(name + str(e[1])[len(pname):])
                    new.append(e)
                else:
                    new.append(e)
            for p in props.values():
                new.insert(-1, p)
            sym = new
    return sym

def embedded(lib_id):
    s = get_symbol(lib_id)
    s[1] = Str(lib_id)
    return s

def pins_of(lib_id):
    """-> {numéro: (x, y, angle, longueur, type, nom)} pour l'unité 1, style 1."""
    s = get_symbol(lib_id)
    name = str(s[1])
    out = {}
    for sub in findall(s, "symbol"):
        parts = str(sub[1])[len(name) + 1:].split("_")
        if parts[0] not in ("0", "1") or parts[1] not in ("0", "1"):
            continue
        for p in findall(sub, "pin"):
            at = find(p, "at")
            out[str(find(p, "number")[1])] = (float(at[1]), float(at[2]), int(float(at[3])),
                                             float(find(p, "length")[1]), p[1], str(find(p, "name")[1]))
    return out

# ------------------------------------------------- symboles personnalisés
def make_ic(name, ref, left=(), right=(), top=(), bottom=(), width=None, value=None,
            footprint="", datasheet="", description="", pin_len=2.54, hide_pin_names=False):
    """Pins : tuples (numéro, nom, type) ; None = espace. Corps centré en 0,0."""
    P = 2.54
    nlr = max(len(left), len(right), 1)
    ntb = max(len(top), len(bottom), 0)
    longest = max([len(p[1]) for p in list(left) + list(right) if p] + [2])
    if width is None:
        width = max(2 * P * round((longest * 1.27 * 2 + 2.54) / (2 * P) + 0.5), (ntb + 1) * P)
    height = (nlr + 1) * P
    hw, hh = width / 2, height / 2
    # aligner les pins sur la grille de 2.54
    hh = P * round(hh / P + 0.49)
    hw = P * round(hw / P + 0.49)
    gfx = ["symbol", Str(name + "_0_1"),
           ["rectangle", ["start", -hw, hh], ["end", hw, -hh],
            ["stroke", ["width", 0.254], ["type", "default"]], ["fill", ["type", "background"]]]]
    pins = ["symbol", Str(name + "_1_1")]

    def add(p, x, y, ang):
        if p is None:
            return
        num, pname, typ = p
        pin = ["pin", typ, "line", ["at", x, y, ang], ["length", pin_len]]
        if typ == "power_in" and pname.startswith("~HIDE"):
            pass
        pin += [["name", Str(pname), FONT], ["number", Str(num), FONT]]
        pins.append(pin)

    y0 = P * ((nlr - 1) // 2) + (P if nlr % 2 == 0 else 0)
    y0 = hh - P
    for i, p in enumerate(left):
        add(p, -hw - pin_len, y0 - i * P, 0)
    for i, p in enumerate(right):
        add(p, hw + pin_len, y0 - i * P, 180)
    x0 = -P * ((len(top) - 1) // 2)
    for i, p in enumerate(top):
        add(p, x0 + i * P, hh + pin_len, 270)
    x0 = -P * ((len(bottom) - 1) // 2)
    for i, p in enumerate(bottom):
        add(p, x0 + i * P, -hh - pin_len, 90)
    def prop(k, v, x, y, hide=False, idn=0):
        e = ["effects", ["font", ["size", 1.27, 1.27]]]
        if k in ("Reference", "Value"):
            e.append(["justify", "left"])
        if hide:
            e.append("hide")
        return ["property", Str(k), Str(v), ["at", x, y, 0], e]
    sym = ["symbol", Str(name)]
    if hide_pin_names:
        sym.append(["pin_names", "hide"])
    sym += [["in_bom", "yes"], ["on_board", "yes"],
            prop("Reference", ref, -hw, hh + 1.27 + (pin_len if top else 0)),
            prop("Value", value or name, -hw, -hh - 1.27 - (pin_len if bottom else 0)),
            prop("Footprint", footprint, 0, 0, True),
            prop("Datasheet", datasheet, 0, 0, True),
            prop("ki_description", description, 0, 0, True),
            gfx, pins]
    CUSTOM[name] = sym
    _CUSTOM_IC.add(name)
    return sym

def write_custom_lib(path):
    out = ["kicad_symbol_lib", ["version", 20220914], ["generator", "wirenode_gen_sch"]]
    for k in sorted(CUSTOM):
        out.append(copy.deepcopy(CUSTOM[k]))
    open(path, "w", encoding="utf-8").write(dump(out) + "\n")

# ------------------------------------------------------------- schéma
POWER_SYMS = {"GND": "power:GND", "+5V": "power:+5V", "+3V3": "power:+3V3"}

def localize(lib_id):
    """Copie le symbole d'une librairie KiCad dans la librairie projet WireNode
    (projet autonome : pas de dépendance à la version des librairies KiCad)."""
    lib, name = lib_id.split(":")
    if lib == "WireNode":
        return lib_id
    if name not in CUSTOM:
        CUSTOM[name] = get_symbol(lib_id)
    return "WireNode:" + name

def _rot(dx, dy, r):
    """Rotation d'un vecteur écran (y vers le bas) de r degrés (sens trigo visuel)."""
    for _ in range((r // 90) % 4):
        dx, dy = dy, -dx
    return dx, dy

def snap(v):
    return round(v / 1.27) * 1.27

class Sheet:
    def __init__(self, project, title, paper="A3", rev="0.1", date="2026-12-07", comments=()):
        self.project, self.title, self.paper, self.rev, self.date = project, title, paper, rev, date
        self.comments = comments
        self.root = uid(project, "root")
        self.items, self.libs = [], {}
        self.pwr_n = 0
        self.nets = {}          # net -> [(ref, pin)]
        self.refs = set()

    def _sym(self, lib_id, ref, value, at, rot=0, fields=None, ref_hidden=False, value_hidden=False,
             mirror=None, in_bom=True, dnp=False, fields_at=None):
        lib_id = localize(lib_id)
        self.libs.setdefault(lib_id, embedded(lib_id))
        s = get_symbol(lib_id)
        u = uid(self.project, ref, lib_id)
        x, y = at
        node = ["symbol", ["lib_id", Str(lib_id)], ["at", x, y, rot]]
        if mirror:
            node.append(["mirror", mirror])
        node += [["unit", 1], ["in_bom", "yes" if in_bom else "no"], ["on_board", "yes"],
                 ["dnp", "yes" if dnp else "no"], ["uuid", u]]
        props = {str(p[1]): p for p in findall(s, "property")}
        vals = {"Reference": ref, "Value": value}
        vals.update(fields or {})
        order = ["Reference", "Value", "Footprint", "Datasheet"] + [k for k in vals if k not in ("Reference", "Value", "Footprint", "Datasheet")]
        for k in order:
            if k not in vals and k not in props:
                continue
            v = vals.get(k, str(props[k][2]) if k in props else "")
            if k in props:
                at_ = find(props[k], "at")
                px, py = float(at_[1]), -float(at_[2])
                hidden = "hide" in (find(props[k], "effects") or [])
            else:
                px, py, hidden = 0, 0, True
            if k == "Reference" and ref_hidden or k == "Value" and value_hidden:
                hidden = True
            if k not in ("Reference", "Value"):
                hidden = True
            dx, dy = _rot(px, py, rot)
            eff = ["effects", ["font", ["size", 1.27, 1.27]]]
            pl = pins_of(lib_id)
            two = len(pl) == 2 and not ref.startswith("#")
            if two and k in ("Reference", "Value"):
                (a, _), (b, _) = [self.pin_xy(lib_id, (0, 0), rot, n) for n in pl]
                vertical = abs(a[0] - b[0]) < 0.01
                if vertical:
                    dx, dy = 2.54, (-1.27 if k == "Reference" else 1.27)
                    eff.append(["justify", "right" if rot in (90, 180) else "left"])
                else:
                    dx, dy = 0, (-3.175 if k == "Reference" else 3.175)
            elif k in ("Reference", "Value") and (lib_id.startswith("WireNode:") and str(get_symbol(lib_id)[1]) in _CUSTOM_IC):
                eff.append(["justify", "left"])
            if fields_at and k in fields_at:
                dx, dy = fields_at[k]
                eff = ["effects", ["font", ["size", 1.27, 1.27]], ["justify", "left"]]
            if hidden:
                eff.append("hide")
            node.append(["property", Str(k), Str(v), ["at", round(x + dx, 3), round(y + dy, 3), 90 if rot in (90, 270) else 0], eff])
        for num in pins_of(lib_id):
            node.append(["pin", Str(num), ["uuid", uid(u, "pin", num)]])
        node.append(["instances", ["project", Str(self.project),
                                   ["path", Str("/" + self.root), ["reference", Str(ref)], ["unit", 1]]]])
        self.items.append(node)
        return u

    def pin_xy(self, lib_id, at, rot, num):
        lib_id = localize(lib_id)
        px, py, ang, L, typ, name = pins_of(lib_id)[num]
        dx, dy = _rot(px, -py, rot)
        # direction vers l'extérieur (opposée à l'orientation de la pin)
        ox, oy = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[ang]
        ox, oy = _rot(ox, oy, rot)
        return (round(at[0] + dx, 3), round(at[1] + dy, 3)), (ox, oy)

    def wire(self, a, b):
        self.items.append(["wire", ["pts", ["xy", a[0], a[1]], ["xy", b[0], b[1]]],
                           ["stroke", ["width", 0], ["type", "default"]], ["uuid", uid(self.project, "w", a, b)]])

    def label(self, net, xy, d):
        ang = {(-1, 0): 180, (1, 0): 0, (0, -1): 90, (0, 1): 270}[d]
        just = "left" if ang in (0, 90) else "right"
        self.items.append(["label", Str(net), ["at", xy[0], xy[1], ang],
                           ["effects", ["font", ["size", 1.27, 1.27]], ["justify", just, "bottom"]],
                           ["uuid", uid(self.project, "l", net, xy)]])

    def power(self, net, xy, d):
        lib_id = POWER_SYMS[net]
        if net == "GND":
            rot = {(0, 1): 0, (1, 0): 90, (0, -1): 180, (-1, 0): 270}[d]
        else:
            rot = {(0, -1): 0, (-1, 0): 90, (0, 1): 180, (1, 0): 270}[d]
        self.pwr_n += 1
        self._sym(lib_id, "#PWR%03d" % self.pwr_n, net, xy, rot, ref_hidden=True)

    def flag(self, net, xy=None):
        """PWR_FLAG posé sur une étiquette libre."""
        self.pwr_n += 1
        ref = "#FLG%03d" % self.pwr_n
        x, y = snap(xy[0]), snap(xy[1])
        self._sym("power:PWR_FLAG", ref, "PWR_FLAG", (x, y), 0, ref_hidden=True)
        self.wire((x, y), (x, y + 2.54))
        if net in POWER_SYMS:
            self.power(net, (x, y + 2.54), (0, 1))
        else:
            self.label(net, (x, y + 2.54), (0, 1))

    def nc(self, xy):
        self.items.append(["no_connect", ["at", xy[0], xy[1]], ["uuid", uid(self.project, "nc", xy)]])

    def comp(self, ref, lib_id, value, at, nets, rot=0, fp="", lcsc="", fields=None, stub=2.54,
             dnp=False, ref_hidden=False, value_hidden=False, fields_at=None):
        assert ref not in self.refs, ref
        self.refs.add(ref)
        at = (snap(at[0]), snap(at[1]))
        f = {"Footprint": fp}
        lcsc = lcsc or generic(value, fp)
        if lcsc:
            f["LCSC"] = lcsc
        f.update(fields or {})
        self._sym(lib_id, ref, value, at, rot, f, dnp=dnp, ref_hidden=ref_hidden, value_hidden=value_hidden,
                  fields_at=fields_at)
        pins = pins_of(localize(lib_id))
        missing = set(pins) - set(nets)
        extra = set(nets) - set(pins)
        assert not missing and not extra, (ref, "manque", sorted(missing), "en trop", sorted(extra))
        done = set()
        deferred = []
        for num, net in nets.items():
            xy, d = self.pin_xy(lib_id, at, rot, num)
            if xy in done:
                continue
            done.add(xy)
            if net is None:
                self.nc(xy)
                continue
            self.nets.setdefault(net, []).append((ref, num))
            end = (round(xy[0] + d[0] * stub, 3), round(xy[1] + d[1] * stub, 3))
            self.wire(xy, end)
            if net in POWER_SYMS:
                deferred.append((net, end, d))
            else:
                self.label(net, end, d)
        # rails horizontaux : broches voisines du même rail reliées, un seul symbole
        groups = {}
        for net, end, d in deferred:
            if d[1] != 0:
                self.power(net, end, d)
            else:
                groups.setdefault((net, end[0], d), []).append(end[1])
        for (net, x, d), ys in groups.items():
            ys.sort()
            chain = [ys[0]]
            for y in ys[1:] + [None]:
                if y is not None and abs(y - chain[-1] - 2.54) < 0.01:
                    chain.append(y)
                    continue
                for a, b in zip(chain, chain[1:]):
                    self.wire((x, a), (x, b))
                if len(chain) > 1:
                    yy = chain[0] if net != "GND" else chain[-1]
                    self.power(net, (x, yy), (0, -1) if net != "GND" else (0, 1))
                else:
                    self.power(net, (x, chain[0]), d)
                chain = [y]

    def text(self, s, xy, size=1.27, bold=False):
        f = ["font", ["size", size, size]]
        if bold:
            f.append("bold")
        self.items.append(["text", Str(s), ["at", xy[0], xy[1], 0],
                           ["effects", f, ["justify", "left", "bottom"]], ["uuid", uid(self.project, "t", s, xy)]])

    def box(self, title, x0, y0, x1, y1):
        self.items.append(["rectangle", ["start", x0, y0], ["end", x1, y1],
                           ["stroke", ["width", 0], ["type", "dash"]], ["fill", ["type", "none"]],
                           ["uuid", uid(self.project, "box", title)]])
        self.text(title, (x0 + 1.27, y0 + 3.81), 2.0, True)

    def save(self, path):
        tb = ["title_block", ["title", Str(self.title)], ["date", Str(self.date)], ["rev", Str(self.rev)],
              ["company", Str("WireNode — open hardware")]]
        for i, c in enumerate(self.comments, 1):
            tb.append(["comment", i, Str(c)])
        out = ["kicad_sch", ["version", 20230121], ["generator", "eeschema"],
               ["uuid", self.root], ["paper", Str(self.paper)], tb,
               ["lib_symbols"] + [self.libs[k] for k in sorted(self.libs)]]
        out += self.items
        out.append(["sheet_instances", ["path", Str("/"), ["page", Str("1")]]])
        open(path, "w", encoding="utf-8").write(dump(out) + "\n")
