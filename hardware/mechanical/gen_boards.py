#!/usr/bin/env python3
"""Génère les contours KiCad des deux cartes WireNode pour le boîtier Euroclamp CEM22-H.

Toutes les cotes viennent de mechanical.json (même dossier). Modifier ce fichier
(par ex. la largeur de carte après mesure d'un échantillon) puis relancer :

    python3 hardware/mechanical/gen_boards.py

Sorties (format KiCad 7, ouvrable en KiCad 7/8) :
    hardware/kicad/lower/wirenode-lower.kicad_pcb (+ .kicad_pro)
    hardware/kicad/upper/wirenode-upper.kicad_pcb (+ .kicad_pro)
    hardware/kicad/lib/WireNode.pretty/*.kicad_mod

Repère : origine au centre de la carte, placée en (100, 100) sur la feuille.
X = longueur du boîtier (direction des bornes, perpendiculaire au rail),
Y = largeur 22,5 mm (sens du rail DIN). Vue de dessus, composants côté Top.
"""
import json
import pathlib
import uuid

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
KICAD = ROOT / "kicad"
M = json.loads((HERE / "mechanical.json").read_text())

OX, OY = 100.0, 100.0  # origine feuille


def u():
    return str(uuid.uuid4())


def f(v):
    return f"{v:.4f}".rstrip("0").rstrip(".")


# --------------------------------------------------------------------------
# Footprints
# --------------------------------------------------------------------------

def fp_header(lib_name, descr, kind, at=None, ref="J?", val="", rot=0, side="F"):
    """Header 2x6 pas 2,54 mm. kind = 'male' ou 'female'. Pin 1 en haut à gauche.
    Le pin 12 est retiré (détrompage) : pastille conservée, marquée KEY."""
    h = M["header"]
    pitch = 2.54
    n = h["positions_per_row"]
    lines = []
    w = n * pitch
    hgt = 2 * pitch
    x0 = -(n - 1) * pitch / 2
    y0 = -pitch / 2
    lines.append(f'(fp_rect (start {f(-w/2)} {f(-hgt/2)}) (end {f(w/2)} {f(hgt/2)}) '
                 f'(stroke (width 0.12) (type solid)) (fill none) (layer "{side}.SilkS") (tstamp "{u()}"))')
    cy = 0.25
    lines.append(f'(fp_rect (start {f(-w/2-cy)} {f(-hgt/2-cy)}) (end {f(w/2+cy)} {f(hgt/2+cy)}) '
                 f'(stroke (width 0.05) (type solid)) (fill none) (layer "{side}.CrtYd") (tstamp "{u()}"))')
    # repère pin 1
    lines.append(f'(fp_circle (center {f(x0-1.9)} {f(y0)}) (end {f(x0-1.7)} {f(y0)}) '
                 f'(stroke (width 0.2) (type solid)) (fill solid) (layer "{side}.SilkS") (tstamp "{u()}"))')
    pads = []
    num = 1
    for col in range(n):
        for row in range(2):
            x = x0 + col * pitch
            y = y0 + row * pitch
            shape = "rect" if num == 1 else "circle"
            label = str(num)
            if num in h["key_pins"]:
                label = f"{num}"  # pastille gardée : broche retirée / alvéole bouchée
            pads.append(f'(pad "{label}" thru_hole {shape} (at {f(x)} {f(y)}) (size 1.7 1.7) '
                        f'(drill 1.0) (layers "*.Cu" "*.Mask") (tstamp "{u()}"))')
            num += 1
    lines.append(f'(fp_text user "KEY: pin {",".join(map(str, h["key_pins"]))} retiré" (at 0 {f(hgt/2+1.6)}) '
                 f'(layer "{side}.Fab") (tstamp "{u()}") (effects (font (size 0.8 0.8) (thickness 0.12))))')
    return lines, pads


def fp_ml254(side="F"):
    """Bornier Euroclamp ML254-5-V-L, 4 pôles pas 5 mm.
    Origine = axe des vis du pôle central (entre pôles 2 et 3).
    Corps 9,5 (X) x 20 (Y) ; picots 0,8 x 1,0 décalés de 0,55 mm vers l'intérieur du boîtier (+X, côté opposé à la face câble)."""
    t = M["terminal"]
    off = t["pin_offset_inward"]
    lines, pads = [], []
    front = -t["screw_to_wire_face"]
    back = t["screw_to_back_face"]
    hw = t["poles"] * t["pitch"] / 2
    lines.append(f'(fp_rect (start {f(front)} {f(-hw)}) (end {f(back)} {f(hw)}) '
                 f'(stroke (width 0.1) (type solid)) (fill none) (layer "{side}.Fab") (tstamp "{u()}"))')
    lines.append(f'(fp_rect (start {f(front-0.25)} {f(-hw-0.25)}) (end {f(back+0.25)} {f(hw+0.25)}) '
                 f'(stroke (width 0.05) (type solid)) (fill none) (layer "{side}.CrtYd") (tstamp "{u()}"))')
    lines.append(f'(fp_line (start {f(front)} {f(-hw)}) (end {f(front)} {f(hw)}) '
                 f'(stroke (width 0.2) (type solid)) (layer "{side}.SilkS") (tstamp "{u()}"))')
    lines.append(f'(fp_text user "câble" (at {f(front-1.2)} 0 90) (layer "{side}.Fab") (tstamp "{u()}") '
                 f'(effects (font (size 0.8 0.8) (thickness 0.12))))')
    for i in range(t["poles"]):
        y = -hw + t["pitch"] / 2 + i * t["pitch"]
        shape = "roundrect" if i == 0 else "oval"
        pads.append(f'(pad "{i+1}" thru_hole {shape} (at {f(off)} {f(y)}) (size {f(t["pad_x"])} {f(t["pad_y"])}) '
                    f'(drill {f(t["drill"])}) (layers "*.Cu" "*.Mask")'
                    + (' (roundrect_rratio 0.25)' if shape == "roundrect" else '')
                    + f' (tstamp "{u()}"))')
    return lines, pads


def fp_rj45_envelope(side="F"):
    """Enveloppe RJ45 vertical (top-entry) : pas de pastilles, uniquement la zone
    réservée et la découpe capot. Remplacer par l'empreinte réelle du connecteur retenu."""
    r = M["rj45"]
    lines = []
    hx, hy = r["envelope_x"] / 2, r["envelope_y"] / 2
    lines.append(f'(fp_rect (start {f(-hx)} {f(-hy)}) (end {f(hx)} {f(hy)}) '
                 f'(stroke (width 0.1) (type solid)) (fill none) (layer "{side}.Fab") (tstamp "{u()}"))')
    lines.append(f'(fp_rect (start {f(-hx-0.25)} {f(-hy-0.25)}) (end {f(hx+0.25)} {f(hy+0.25)}) '
                 f'(stroke (width 0.05) (type solid)) (fill none) (layer "{side}.CrtYd") (tstamp "{u()}"))')
    cx, cy = r["cover_cutout_x"] / 2, r["cover_cutout_y"] / 2
    lines.append(f'(fp_rect (start {f(-cx)} {f(-cy)}) (end {f(cx)} {f(cy)}) '
                 f'(stroke (width 0.1) (type dash)) (fill none) (layer "Dwgs.User") (tstamp "{u()}"))')
    lines.append(f'(fp_text user "H max {f(r["max_height"])} mm" (at 0 {f(-hy+1.6)}) (layer "{side}.Fab") '
                 f'(tstamp "{u()}") (effects (font (size 0.8 0.8) (thickness 0.12))))')
    lines.append(f'(fp_text user "découpe capot" (at 0 {f(cy-1)}) (layer "Dwgs.User") '
                 f'(tstamp "{u()}") (effects (font (size 0.7 0.7) (thickness 0.1))))')
    return lines, []


def footprint(lib, name, descr, body, at, ref, val, rot=0, layer="F.Cu"):
    lines, pads = body
    side = "F" if layer == "F.Cu" else "B"
    out = [f'(footprint "{lib}:{name}" (layer "{layer}") (tstamp "{u()}")',
           f'  (at {f(at[0])} {f(at[1])}' + (f' {f(rot)}' if rot else '') + ')',
           f'  (descr "{descr}")',
           f'  (property "Reference" "{ref}")',
           f'  (property "Value" "{val}")',
           f'  (fp_text reference "{ref}" (at 0 -3' + (f' {f(rot)}' if rot else '') + f') (layer "{side}.SilkS") (tstamp "{u()}") '
           f'(effects (font (size 1 1) (thickness 0.15))' + (' (justify mirror)' if side == "B" else '') + '))',
           f'  (fp_text value "{val}" (at 0 3' + (f' {f(rot)}' if rot else '') + f') (layer "{side}.Fab") (tstamp "{u()}") '
           f'(effects (font (size 1 1) (thickness 0.15))' + (' (justify mirror)' if side == "B" else '') + '))']
    out += ["  " + l for l in lines]
    out += ["  " + p for p in pads]
    out.append(")")
    return "\n".join(out)


def lib_footprint(name, descr, body):
    lines, pads = body
    out = [f'(footprint "{name}" (version 20221018) (generator gen_boards) (layer "F.Cu")',
           f'  (descr "{descr}")',
           f'  (attr through_hole)',
           f'  (fp_text reference "REF**" (at 0 -3) (layer "F.SilkS") (tstamp "{u()}") (effects (font (size 1 1) (thickness 0.15))))',
           f'  (fp_text value "{name}" (at 0 3) (layer "F.Fab") (tstamp "{u()}") (effects (font (size 1 1) (thickness 0.15))))']
    out += ["  " + l for l in lines]
    out += ["  " + p for p in pads]
    out.append(")")
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------
# Board
# --------------------------------------------------------------------------

LAYERS = """  (layers
    (0 "F.Cu" signal)
    (31 "B.Cu" signal)
    (32 "B.Adhes" user "B.Adhesive")
    (33 "F.Adhes" user "F.Adhesive")
    (34 "B.Paste" user)
    (35 "F.Paste" user)
    (36 "B.SilkS" user "B.Silkscreen")
    (37 "F.SilkS" user "F.Silkscreen")
    (38 "B.Mask" user)
    (39 "F.Mask" user)
    (40 "Dwgs.User" user "User.Drawings")
    (41 "Cmts.User" user "User.Comments")
    (42 "Eco1.User" user "User.Eco1")
    (43 "Eco2.User" user "User.Eco2")
    (44 "Edge.Cuts" user)
    (45 "Margin" user)
    (46 "B.CrtYd" user "B.Courtyard")
    (47 "F.CrtYd" user "F.Courtyard")
    (48 "B.Fab" user)
    (49 "F.Fab" user)
  )"""


def outline(length, width, chamfer):
    hx, hy, c = length / 2, width / 2, chamfer
    pts = [(-hx + c, -hy), (hx - c, -hy), (hx, -hy + c), (hx, hy - c),
           (hx - c, hy), (-hx + c, hy), (-hx, hy - c), (-hx, -hy + c)]
    segs = []
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        segs.append(f'(gr_line (start {f(OX+a[0])} {f(OY+a[1])}) (end {f(OX+b[0])} {f(OY+b[1])}) '
                    f'(stroke (width 0.1) (type default)) (layer "Edge.Cuts") (tstamp "{u()}"))')
    return segs


def text(s, x, y, layer="Cmts.User", size=1.0):
    return (f'(gr_text "{s}" (at {f(OX+x)} {f(OY+y)}) (layer "{layer}") (tstamp "{u()}") '
            f'(effects (font (size {f(size)} {f(size)}) (thickness {f(size*0.15)})) (justify left)))')


def rect(x0, y0, x1, y1, layer, dash=False):
    return (f'(gr_rect (start {f(OX+x0)} {f(OY+y0)}) (end {f(OX+x1)} {f(OY+y1)}) '
            f'(stroke (width 0.1) (type {"dash" if dash else "default"})) (fill none) (layer "{layer}") (tstamp "{u()}"))')


def board(name, length, items, notes, title):
    b = M["board"]
    thick = b["thickness"]
    hdr = f"""(kicad_pcb (version 20221018) (generator gen_boards)
  (general (thickness {f(thick)}))
  (paper "A4")
  (title_block (title "{title}") (company "WireNode — open hardware") (comment 1 "Généré par hardware/mechanical/gen_boards.py — ne pas éditer le contour à la main"))
{LAYERS}
  (setup
    (stackup
      (layer "F.SilkS" (type "Top Silk Screen"))
      (layer "F.Paste" (type "Top Solder Paste"))
      (layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))
      (layer "F.Cu" (type "copper") (thickness 0.035))
      (layer "dielectric 1" (type "core") (thickness {f(thick-0.09)}) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
      (layer "B.Cu" (type "copper") (thickness 0.035))
      (layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))
      (layer "B.Paste" (type "Bottom Solder Paste"))
      (layer "B.SilkS" (type "Bottom Silk Screen"))
      (copper_finish "None")
      (dielectric_constraints no)
    )
    (pad_to_mask_clearance 0)
    (aux_axis_origin {f(OX)} {f(OY)})
    (grid_origin {f(OX)} {f(OY)})
    (pcbplotparams (layerselection 0x00010fc_ffffffff) (outputdirectory "gerbers/"))
  )
  (net 0 "")
"""
    body = [hdr]
    body += ["  " + s for s in outline(length, b["width"], b["chamfer"])]
    body += ["  " + s for s in items]
    yy = b["width"] / 2 + 4.5
    for i, n in enumerate(notes):
        body.append("  " + text(n, -length / 2, yy + i * 1.6, size=1.0))
    body.append(")\n")
    out = KICAD / name
    out.mkdir(parents=True, exist_ok=True)
    (out / f"wirenode-{name}.kicad_pcb").write_text("\n".join(body))
    pro = {"meta": {"filename": f"wirenode-{name}.kicad_pro", "version": 1},
           "board": {"design_settings": {"rules": {"min_hole_to_hole": 0.25}}}}
    (out / f"wirenode-{name}.kicad_pro").write_text(json.dumps(pro, indent=2) + "\n")


def main():
    t = M["terminal"]
    h = M["header"]
    r = M["rj45"]
    st = M["stack"]
    lower_len = M["board"]["lower_length"]
    upper_len = M["board"]["upper_length"]
    W = M["board"]["width"]

    # ---- bibliothèque
    lib = KICAD / "lib" / "WireNode.pretty"
    lib.mkdir(parents=True, exist_ok=True)
    (lib / "Euroclamp_ML254-5-V-L_1x04_P5.00mm.kicad_mod").write_text(
        lib_footprint("Euroclamp_ML254-5-V-L_1x04_P5.00mm",
                      "Euroclamp ML254-5-V-L, 4 pôles, pas 5 mm, pour CEM22-H. Origine = axe des vis. Picots 0,8x1,0 mm.",
                      fp_ml254()))
    (lib / "PinHeader_2x06_P2.54mm_Vertical_Key12.kicad_mod").write_text(
        lib_footprint("PinHeader_2x06_P2.54mm_Vertical_Key12",
                      "Header mâle 2x6 broches longues (carte basse). Pin 12 retiré = détrompage.",
                      fp_header("WireNode", "", "male")))
    (lib / "PinSocket_2x06_P2.54mm_Vertical_Key12.kicad_mod").write_text(
        lib_footprint("PinSocket_2x06_P2.54mm_Vertical_Key12",
                      "Barrette femelle 2x6 H 8,5 mm, montée face Bottom de la carte haute. Alvéole 12 bouchée.",
                      fp_header("WireNode", "", "female")))
    (lib / "RJ45_Vertical_Envelope.kicad_mod").write_text(
        lib_footprint("RJ45_Vertical_Envelope",
                      "Enveloppe RJ45 top-entry + découpe capot CEM22-H. À remplacer par l'empreinte réelle.",
                      fp_rj45_envelope()))

    # ---- positions des bornes : face câble vers l'extérieur, picots décalés vers le centre
    def terminals(axis_x, refs):
        items = []
        for sgn, ref in zip((-1, 1), refs):
            rot = 0 if sgn < 0 else 180   # face câble vers l'extérieur du boîtier
            items.append(footprint("WireNode", "Euroclamp_ML254-5-V-L_1x04_P5.00mm",
                                   "ML254-5-V-L", fp_ml254(), (OX + sgn * axis_x, OY), ref, "ML254-5-V-L", rot))
        return items

    hx = h["x"]
    common_notes = [
        f"Boîtier Euroclamp CEM22-H. Contour généré : largeur {f(W)} mm A MESURER sur échantillon, épaisseur {f(M['board']['thickness'])} mm.",
        f"Écart libre entre cartes {f(st['gap_between_boards'])} mm ; dessus carte haute -> dessous capot {f(st['upper_top_to_cover'])} mm.",
    ]

    # ---- carte basse
    items = terminals(t["axis_lower_x"], ("J1", "J2"))
    items.append(footprint("WireNode", "PinHeader_2x06_P2.54mm_Vertical_Key12",
                           "Header mâle 2x6", fp_header("WireNode", "", "male"),
                           (OX + hx, OY + h["y"]), "J5", "Header 2x6 mâle long"))
    # Projection de la carte haute + zone de hauteur limitée
    items.append(rect(-upper_len / 2, -W / 2, upper_len / 2, W / 2, "Dwgs.User", dash=True))
    items.append(text("projection carte haute", -upper_len / 2 + 0.5, W / 2 + 1.2, "Dwgs.User", 0.8))
    notes = common_notes + [
        f"Face Top : composants <= {f(st['lower_top_max'])} mm sous la carte haute. Face Bottom : <= {f(st['lower_bottom_max'])} mm.",
        f"Axes vis bornes : x = ±{f(t['axis_lower_x'])} mm ; picots à ±{f(t['axis_lower_x']-t['pin_offset_inward'])} mm.",
    ]
    board("lower", lower_len, items, notes, "WireNode — carte basse (alim / E/S)")

    # ---- carte haute
    items = terminals(t["axis_upper_x"], ("J3", "J4"))
    items.append(footprint("WireNode", "PinSocket_2x06_P2.54mm_Vertical_Key12",
                           "Barrette femelle 2x6", fp_header("WireNode", "", "female", side="B"),
                           (OX + hx, OY + h["y"]), "J6", "Barrette femelle 2x6 H8.5", layer="B.Cu"))
    items.append(footprint("WireNode", "RJ45_Vertical_Envelope", "RJ45 top-entry",
                           fp_rj45_envelope(), (OX + r["x"], OY + r["y"]), "J7", "RJ45 vertical"))
    # Plateau du capot (zone accessible par le dessus)
    cp = M["housing"]["cover_top_length"]
    items.append(rect(-cp / 2, -W / 2, cp / 2, W / 2, "Dwgs.User", dash=True))
    items.append(text("plateau capot 45 mm", -cp / 2 + 0.5, W / 2 + 1.2, "Dwgs.User", 0.8))
    notes = common_notes + [
        f"Face Top : composants <= {f(st['upper_top_max'])} mm (hors RJ45). Face Bottom : <= {f(st['upper_bottom_max'])} mm.",
        f"Axes vis bornes : x = ±{f(t['axis_upper_x'])} mm ; picots à ±{f(t['axis_upper_x']-t['pin_offset_inward'])} mm.",
    ]
    board("upper", upper_len, items, notes, "WireNode — carte haute (MCU / réseau)")
    print("OK :", ", ".join(str(p.relative_to(ROOT.parent)) for p in sorted(KICAD.rglob("*.kicad_*"))))


if __name__ == "__main__":
    main()
