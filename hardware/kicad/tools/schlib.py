"""Dessin de schémas KiCad 7 (format 20230121) avec de vrais fils.

Le placement et les fils sont donnés à la main dans gen_lower.py / gen_upper.py,
en unités de 2,54 mm (pas de 100 mil). Chaque composant déclare aussi ses nets :
Sheet.check() reconstruit la connectivité à partir des fils, des symboles
d'alimentation et des étiquettes, et refuse tout écart avec cette déclaration.
"""
import copy, os, uuid as _uuid
from sexp import parse, dump, find, findall, Str
from lcsc import generic

KICAD_SYM_DIR = "/usr/share/kicad/symbols"
PROJECT_LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "WireNode.kicad_sym")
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

def get_symbol(lib_id):
    lib, name = lib_id.split(":")
    if lib == "WireNode":
        if name not in CUSTOM:
            CUSTOM[name] = copy.deepcopy(_lib(PROJECT_LIB)[name])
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
        # la librairie du projet fait foi ; celles de KiCad ne servent qu'aux nouveaux symboles
        own = _lib(PROJECT_LIB) if os.path.exists(PROJECT_LIB) else {}
        CUSTOM[name] = copy.deepcopy(own[name]) if name in own else get_symbol(lib_id)
    return "WireNode:" + name

def _rot(dx, dy, r):
    """Rotation d'un vecteur écran (y vers le bas) de r degrés (sens trigo visuel)."""
    for _ in range((r // 90) % 4):
        dx, dy = dy, -dx
    return dx, dy

U = 2.54          # unité de dessin (mm)
CHAR = 0.47       # largeur moyenne d'un caractère de 1,27 mm, en unités

def _mm(v):
    return round(v * U, 3)

def _k(p):
    return (round(p[0] * 2) / 2, round(p[1] * 2) / 2)

def body_box(lib_id):
    """Rectangle englobant du corps (sans les broches), repère symbole, y vers le bas, en unités."""
    xs, ys = [], []
    def rec(node):
        for e in node:
            if not isinstance(e, list) or not e:
                continue
            if e[0] in ("pin", "property", "text"):
                continue
            if e[0] == "circle":
                c, r = find(e, "center"), float(find(e, "radius")[1])
                xs.extend([float(c[1]) - r, float(c[1]) + r])
                ys.extend([-float(c[2]) - r, -float(c[2]) + r])
            elif e[0] in ("xy", "start", "end", "mid"):
                xs.append(float(e[1]))
                ys.append(-float(e[2]))
            else:
                rec(e)
    rec(get_symbol(lib_id))
    return min(xs) / U, min(ys) / U, max(xs) / U, max(ys) / U

class Sheet:
    def __init__(self, project, title, paper="A3", rev="0.1", date="2026-12-23", comments=()):
        self.project, self.title, self.paper, self.rev, self.date = project, title, paper, rev, date
        self.comments = comments
        self.root = uid(project, "root")
        self.items, self.libs = [], {}
        self.pwr_n = 0
        self.want = {}       # (ref, broche) -> net déclaré (None = non connectée)
        self.pin_at = {}     # (ref, broche) -> point
        self.segs = []       # fils : (point, point)
        self.names = []      # (point, net) : étiquettes et symboles d'alimentation
        self.boxes = []      # (nom, x0, y0, x1, y1, genre) pour lint()

    # ------------------------------------------------------------ symboles
    def _geom(self, lib_id, rot, mirror):
        """-> {broche: (dx, dy)} et rectangle du corps, en unités, autour du centre."""
        sx = -1 if mirror else 1
        pins = {}
        for n, p in pins_of(lib_id).items():
            dx, dy = _rot(p[0] / U, -p[1] / U, rot)
            pins[n] = (sx * dx, dy)
        x0, y0, x1, y1 = body_box(lib_id)
        a, b = _rot(x0, y0, rot), _rot(x1, y1, rot)
        xs, ys = sorted((sx * a[0], sx * b[0])), sorted((a[1], b[1]))
        return pins, (xs[0], ys[0], xs[1], ys[1])

    def _sym(self, lib_id, ref, value, c, rot, fields, places, mirror=False, dnp=False, bom=True):
        """places : {champ: (dx, dy, "l"|"c"|"r")} ; un champ absent est masqué."""
        lib_id = localize(lib_id)
        self.libs.setdefault(lib_id, embedded(lib_id))
        u = uid(self.project, ref, lib_id)
        node = ["symbol", ["lib_id", Str(lib_id)], ["at", _mm(c[0]), _mm(c[1]), rot]]
        if mirror:
            node.append(["mirror", "y"])
        node += [["unit", 1], ["in_bom", "yes" if bom else "no"], ["on_board", "yes"], ["dnp", "yes" if dnp else "no"], ["uuid", u]]
        props = {str(p[1]): str(p[2]) for p in findall(get_symbol(lib_id), "property")}
        vals = {"Reference": ref, "Value": value}
        vals.update(fields)
        std = ("Reference", "Value", "Footprint", "Datasheet")
        for k in std + tuple(k for k in vals if k not in std):
            if k not in vals and k not in props:
                continue
            dx, dy, just = places.get(k, (0, 0, "c"))
            eff = ["effects", ["font", ["size", 1.27, 1.27]]]
            if just != "c" and k in places:
                # KiCad applique l'orientation du symbole au cadrage du texte
                flip = (rot in (90, 180)) != bool(mirror)
                eff.append(["justify", {"l": "right", "r": "left"}[just] if flip else {"l": "left", "r": "right"}[just]])
            if k not in places:
                eff.append("hide")
            text = vals.get(k, props.get(k, ""))
            node.append(["property", Str(k), Str(text), ["at", _mm(c[0] + dx), _mm(c[1] + dy), 90 if rot in (90, 270) else 0], eff])
            if k in places:
                self._textbox(ref + "." + k, text, c[0] + dx, c[1] + dy, just)
        for num in pins_of(lib_id):
            node.append(["pin", Str(num), ["uuid", uid(u, "pin", num)]])
        node.append(["instances", ["project", Str(self.project),
                                   ["path", Str("/" + self.root), ["reference", Str(ref)], ["unit", 1]]]])
        self.items.append(node)

    def _textbox(self, name, text, x, y, just, size=1.27, base=False):
        w, h = len(text) * CHAR * size / 1.27, 0.42 * size / 1.27
        x0 = {"l": x, "c": x - w / 2, "r": x - w}[just]
        self.boxes.append((name, x0, y - (2 * h if base else h), x0 + w, y + (0 if base else h), "text"))

    def comp(self, ref, lib_id, value, pin, at, nets, rot=0, mirror=False, fp="", lcsc="", fields=None,
             dnp=False, bom=True, side="r", ref_at=None, val_at=None):
        """Pose un composant : la broche `pin` tombe en `at` (unités). `nets` déclare le net de chaque broche.
        bom=False : pièce ni commandée ni posée par JLC (borniers, cavaliers) ; dnp l'implique."""
        assert (ref, pin) not in self.pin_at, ref
        lib_id = localize(lib_id)
        pins, bb = self._geom(lib_id, rot, mirror)
        assert set(pins) == set(nets), (ref, sorted(set(pins) ^ set(nets)))
        c = (at[0] - pins[pin][0], at[1] - pins[pin][1])
        f = {"Footprint": fp}
        lcsc = lcsc or generic(value, fp)
        if lcsc:
            f["LCSC"] = lcsc
        f.update(fields or {})
        if len(pins) == 2 and abs(list(pins.values())[0][0] - list(pins.values())[1][0]) < 0.01:   # vertical
            x = bb[2] + 0.5 if side == "r" else bb[0] - 0.5
            j = "l" if side == "r" else "r"
            places = {"Reference": (x, -0.5, j), "Value": (x, 0.5, j)}
        elif len(pins) == 2:                                                                        # horizontal
            places = {"Reference": (0, bb[1] - 0.6, "c"), "Value": (0, bb[3] + 0.6, "c")}
        else:
            places = {"Reference": (bb[0], bb[1] - 1.5, "l"), "Value": (bb[0], bb[1] - 0.6, "l")}
        if ref_at:
            places["Reference"] = ref_at
        if val_at:
            places["Value"] = val_at
        self._sym(lib_id, ref, value, c, rot, f, places, mirror, dnp, bom and not dnp)
        self.boxes.append((ref, c[0] + bb[0], c[1] + bb[1], c[0] + bb[2], c[1] + bb[3], "body"))
        for n, (dx, dy) in pins.items():
            p = _k((c[0] + dx, c[1] + dy))
            assert abs(p[0] - c[0] - dx) < 0.01 and abs(p[1] - c[1] - dy) < 0.01, (ref, n, "hors grille")
            self.pin_at[ref, n], self.want[ref, n] = p, nets[n]
            if nets[n] is None:
                self.items.append(["no_connect", ["at", _mm(p[0]), _mm(p[1])], ["uuid", uid(self.project, "nc", p)]])

    # ----------------------------------------------------- fils et étiquettes
    def pt(self, p):
        return self.pin_at[tuple(p.split("."))] if isinstance(p, str) else p

    def wire(self, *path):
        """Fil orthogonal. Points : "REF.broche" ou (x, y), None reprenant la coordonnée du point précédent."""
        cur = _k(self.pt(path[0]))
        for q in path[1:]:
            q = self.pt(q)
            q = _k((cur[0] if q[0] is None else q[0], cur[1] if q[1] is None else q[1]))
            assert (q[0] == cur[0]) != (q[1] == cur[1]), ("fil oblique ou nul", path, cur, q)
            self.segs.append((cur, q))
            cur = q

    def label(self, net, at, vertical=False):
        """Étiquette posée sur un fil ; le texte court vers la droite (ou vers le haut)."""
        at = _k(self.pt(at))
        self.names.append((at, net))
        self.items.append(["label", Str(net), ["at", _mm(at[0]), _mm(at[1]), 90 if vertical else 0],
                           ["effects", ["font", ["size", 1.27, 1.27]], ["justify", "left", "bottom"]],
                           ["uuid", uid(self.project, "l", net, at)]])
        w = len(net) * CHAR
        if vertical:
            self.boxes.append(("~" + net, at[0] - 0.7, at[1] - w, at[0] - 0.1, at[1], "text"))
        else:
            self.boxes.append(("~" + net, at[0], at[1] - 0.7, at[0] + w, at[1] - 0.1, "text"))

    def power(self, net, at, d=None):
        """Symbole d'alimentation ; d = direction du symbole ("u", "d", "l", "r")."""
        at = _k(self.pt(at))
        gnd = net == "GND"
        d = d or ("d" if gnd else "u")
        rot = ({"d": 0, "r": 90, "u": 180, "l": 270} if gnd else {"u": 0, "l": 90, "d": 180, "r": 270})[d]
        self.pwr_n += 1
        reach = 1.5 if gnd else 1.4
        place = {"u": (0, -reach, "c"), "d": (0, reach, "c"), "l": (-1.2, 0, "r"), "r": (1.2, 0, "l")}[d]
        self._sym(POWER_SYMS[net], "#PWR%03d" % self.pwr_n, net, at, rot, {}, {"Value": place})
        self.names.append((at, net))
        x, y = {"u": (0, -1), "d": (0, 1), "l": (-1, 0), "r": (1, 0)}[d]
        x0, x1 = sorted((at[0], at[0] + x)) if x else (at[0] - 0.4, at[0] + 0.4)
        y0, y1 = sorted((at[1], at[1] + y)) if y else (at[1] - 0.4, at[1] + 0.4)
        self.boxes.append(("#" + net, x0, y0, x1, y1, "body"))
        self.pin_at["#PWR%03d" % self.pwr_n, "1"] = at

    def flag(self, at):
        at = _k(self.pt(at))
        self.pwr_n += 1
        ref = "#FLG%03d" % self.pwr_n
        self._sym("power:PWR_FLAG", ref, "PWR_FLAG", at, 0, {}, {"Value": (0, -1.4, "c")})
        self.pin_at[ref, "1"] = at
        self.boxes.append((ref, at[0] - 0.4, at[1] - 1, at[0] + 0.4, at[1], "body"))

    def text(self, s, xy, size=1.27, bold=False):
        f = ["font", ["size", size, size]]
        if bold:
            f.append("bold")
        self.items.append(["text", Str(s), ["at", _mm(xy[0]), _mm(xy[1]), 0],
                           ["effects", f, ["justify", "left", "bottom"]], ["uuid", uid(self.project, "t", s, xy)]])
        self._textbox('"' + s[:20], s, xy[0], xy[1], "l", size, True)

    def title_(self, s, xy):
        self.text(s, xy, 2.0, True)

    # ------------------------------------------------------- contrôle, sortie
    def _split(self):
        """Coupe les fils aux broches et aux dérivations -> (fils, points de jonction)."""
        ends = {p for s in self.segs for p in s} | set(self.pin_at.values())
        out = []
        for a, b in self.segs:
            on = sorted(p for p in ends if min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1]))
            out += list(zip(on, on[1:]))
        assert len(out) == len(set(out)), ("fils superposés", sorted({s for s in out if out.count(s) > 1}))
        deg = {}
        for s in out:
            for p in s:
                deg[p] = deg.get(p, 0) + 1
        for p in set(self.pin_at.values()):
            if p in deg:
                deg[p] += sum(1 for q in set((r, q) for (r, _), q in self.pin_at.items()) if q[1] == p)
        return out, sorted(p for p, n in deg.items() if n >= 3)

    def check(self):
        """La connectivité dessinée doit être exactement celle déclarée par comp()."""
        segs, _ = self._split()
        up = {}
        def root(p):
            while up.setdefault(p, p) != p:
                p = up[p]
            return p
        for a, b in segs:
            up[root(a)] = root(b)
        for p, net in self.names:
            on = [a for a, b in segs if min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])]
            assert on or p in self.pin_at.values(), ("étiquette hors fil", net, p)
            for a in on[:1]:
                up[root(p)] = root(a)
            up[root(p)] = root(("net", net))
        err, group = [], {}
        for k, net in self.want.items():
            r = root(self.pin_at[k])
            if net is None:
                if any(self.pin_at[k] in s for s in segs):
                    err.append("%s.%s devrait être en l'air" % k)
                continue
            if r != root(("net", net)):
                err.append("%s.%s non relié à %s" % (k + (net,)))
            if group.setdefault(r, net) != net:
                err.append("court-circuit %s / %s (%s.%s)" % ((group[r], net) + k))
        ends = [p for s in segs for p in s]
        solid = set(self.pin_at.values()) | {p for p, _ in self.names}
        err += ["fil pendant en %s" % (p,) for p in set(ends) if ends.count(p) == 1 and p not in solid]
        assert not err, "\n".join(err)

    def lint(self):
        """Avertissements de lisibilité : textes et corps qui se chevauchent ou sont traversés par un fil."""
        out, e = [], 0.05
        for i, (n, x0, y0, x1, y1, kind) in enumerate(self.boxes):
            for m, u0, v0, u1, v1, kind2 in self.boxes[i + 1:]:
                if x0 + e < u1 and u0 + e < x1 and y0 + e < v1 and v0 + e < y1:
                    out.append("%s / %s vers (%.1f, %.1f)" % (n, m, max(x0, u0), max(y0, v0)))
            own = {p for (r, _), p in self.pin_at.items() if r == n}
            for a, b in self.segs:
                if kind == "body" and (a in own or b in own):
                    continue
                if min(a[0], b[0]) < x1 - e and max(a[0], b[0]) > x0 + e and min(a[1], b[1]) < y1 - e and max(a[1], b[1]) > y0 + e:
                    out.append("fil %s-%s sur %s" % (a, b, n))
        return out

    def save(self, path):
        self.check()
        segs, junctions = self._split()
        for a, b in segs:
            self.items.append(["wire", ["pts", ["xy", _mm(a[0]), _mm(a[1])], ["xy", _mm(b[0]), _mm(b[1])]],
                               ["stroke", ["width", 0], ["type", "default"]], ["uuid", uid(self.project, "w", a, b)]])
        for p in junctions:
            self.items.append(["junction", ["at", _mm(p[0]), _mm(p[1])], ["diameter", 0], ["color", 0, 0, 0, 0],
                               ["uuid", uid(self.project, "j", p)]])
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
        for w in self.lint():
            print("  lisibilité :", w)
