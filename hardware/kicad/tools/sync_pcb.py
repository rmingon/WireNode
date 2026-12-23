"""Reporte dans les empreintes des PCB ce que lisent les plugins d'export JLCPCB :
le champ LCSC du schéma, et l'exclusion du BOM et du placement pour les symboles
« in_bom no » ou « dnp ». Édition du texte du fichier : placement, pistes, plans de
masse et classes de nets restent intacts. Relançable sans risque, y compris sur
une carte retouchée à la main (KiCad fermé). Format de fichier KiCad 7 uniquement.

    python3 sync_pcb.py lower upper
"""
import os, re, sys

KICAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def symbols(path):
    """{uuid du symbole: (référence, code LCSC, exclu)}"""
    out = {}
    for blk in open(path, encoding="utf-8").read().split("\n  (symbol\n")[1:]:
        head = blk[:blk.index("(property")]
        ref = re.search(r'\(property "Reference" "([^"]+)"', blk).group(1)
        code = re.search(r'\(property "LCSC" "([^"]+)"', blk)
        out[re.search(r"\(uuid ([0-9a-f-]+)\)", head).group(1)] = (
            ref, code.group(1) if code else "", "(in_bom no)" in head or "(dnp yes)" in head)
    return out

def sync(name):
    base = os.path.join(KICAD, name, "wirenode-" + name)
    syms = symbols(base + ".kicad_sch")
    s = open(base + ".kicad_pcb", encoding="utf-8").read()
    if "(version 20221018)" not in s[:200]:
        sys.exit("%s : PCB enregistré par une version de KiCad plus récente que la 7. Utiliser « Mettre à jour "
                 "le PCB depuis le schéma » dans KiCad." % name)
    seen = {}

    def fix(m):
        blk = m.group(0)
        u = re.search(r'\n    \(path "/([0-9a-f-]+)"\)', blk)
        if not u or u.group(1) not in syms:
            return blk
        ref, code, excl = syms[u.group(1)]
        seen[ref] = (code, excl)
        blk = re.sub(r'\n    \(property "LCSC" "[^"]*"\)', "", blk)
        if code:
            blk = blk.replace(u.group(0), '\n    (property "LCSC" "%s")' % code + u.group(0), 1)
        a = re.search(r"\n    \(attr ([^)]*)\)", blk)
        flags = [f for f in (a.group(1).split() if a else []) if f not in ("exclude_from_pos_files", "exclude_from_bom")]
        flags += ["exclude_from_pos_files", "exclude_from_bom"] if excl else []
        new = "\n    (attr %s)" % " ".join(flags) if flags else ""
        if a:
            return blk.replace(a.group(0), new, 1)
        return blk.replace(u.group(0), u.group(0) + new, 1)

    s = re.sub(r"\n  \(footprint .*?\n  \)(?=\n)", fix, s, flags=re.S)
    miss = sorted({v[0] for v in syms.values() if not v[0].startswith("#")} - set(seen))
    assert not miss, "absents du PCB : %s" % miss
    with open(base + ".kicad_pcb", "w", encoding="utf-8") as f:
        f.write(s)
    print(name, "codes LCSC :", sum(bool(c) and not e for c, e in seen.values()),
          "| exclus :", sorted(r for r, (c, e) in seen.items() if e),
          "| montés sans code :", sorted(r for r, (c, e) in seen.items() if not c and not e))

if __name__ == "__main__":
    for n in sys.argv[1:]:
        sync(n)
