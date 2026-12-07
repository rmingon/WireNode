#!/usr/bin/env python3
"""Maquette 3D simplifiée de l'empilement WireNode dans un CEM22-H (CadQuery).

    pip install cadquery
    python3 hardware/mechanical/gen_mockup.py

Sorties : hardware/mechanical/wirenode-stack.step et wirenode-stack-side.svg (vue de côté brute,
hauteur vers la gauche ; la doc utilise wirenode-stack-side.png, pivotée de 90°).
Les volumes sont des enveloppes (boîtes) tirées de mechanical.json, pas les
modèles fabricant : c'est un outil de vérification d'encombrement. Le boîtier est
représenté par son volume intérieur utile (sans parois ni clip DIN) ; remplacer
par un STEP mesuré dès qu'un échantillon est disponible.
"""
import json
import pathlib

import cadquery as cq

HERE = pathlib.Path(__file__).resolve().parent
M = json.loads((HERE / "mechanical.json").read_text())
B, S, T, H, R, HS = M["board"], M["stack"], M["terminal"], M["header"], M["rj45"], M["housing"]


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


asm = cq.Assembly(name="wirenode_stack")
W = B["width"]
th = B["thickness"]

# Cartes
asm.add(box(-B["lower_length"] / 2, B["lower_length"] / 2, -W / 2, W / 2, S["lower_bottom_z"], S["lower_top_z"]),
        name="carte_basse", color=cq.Color(0.1, 0.45, 0.2))
asm.add(box(-B["upper_length"] / 2, B["upper_length"] / 2, -W / 2, W / 2, S["upper_bottom_z"], S["upper_top_z"]),
        name="carte_haute", color=cq.Color(0.1, 0.45, 0.2))

# Borniers ML254-5-V-L (corps + 4 picots), face câble vers l'extérieur
hw = T["poles"] * T["pitch"] / 2
for level, axis, ztop_board in (("bas", T["axis_lower_x"], S["lower_top_z"]), ("haut", T["axis_upper_x"], S["upper_top_z"])):
    for sgn in (-1, 1):
        xa = sgn * axis
        xw = xa + sgn * T["screw_to_wire_face"]
        xb = xa - sgn * T["screw_to_back_face"]
        body = box(min(xw, xb), max(xw, xb), -hw, hw, ztop_board, ztop_board + T["body_height"])
        xp = xa - sgn * T["pin_offset_inward"]
        for y in T["pole_y"]:
            pin = box(xp - 0.4, xp + 0.4, y - 0.5, y + 0.5, ztop_board - T["pin_protrusion"], ztop_board)
            body = body.union(pin)
        asm.add(body, name=f"bornier_{level}_{'g' if sgn < 0 else 'd'}", color=cq.Color(0.75, 0.75, 0.75))

# Header mâle (carte basse) + femelle H8,5 (dessous carte haute)
n = H["positions_per_row"]
lx = n * 2.54
x0, x1 = H["x"] - lx / 2, H["x"] + lx / 2
y0, y1 = H["y"] - 2.54, H["y"] + 2.54
male = box(x0, x1, y0, y1, S["lower_top_z"], S["lower_top_z"] + H["male_plastic"])
for c in range(n):
    for r in range(2):
        px = x0 + 1.27 + c * 2.54
        py = y0 + 1.27 + r * 2.54
        if c * 2 + r + 1 in H["key_pins"]:
            continue
        male = male.union(box(px - 0.32, px + 0.32, py - 0.32, py + 0.32,
                              S["lower_bottom_z"] - (H["male_tail"] - th),
                              S["lower_top_z"] + H["male_plastic"] + H["male_mating"]))
asm.add(male, name="header_male_2x6", color=cq.Color(0.15, 0.15, 0.15))
asm.add(box(x0, x1, y0, y1, S["upper_bottom_z"] - H["female_height"], S["upper_bottom_z"]),
        name="barrette_femelle_2x6_H8.5", color=cq.Color(0.05, 0.05, 0.05))

# RJ45 vertical (enveloppe H max) et volume intérieur du capot
asm.add(box(R["x"] - R["envelope_x"] / 2, R["x"] + R["envelope_x"] / 2, R["y"] - R["envelope_y"] / 2,
            R["y"] + R["envelope_y"] / 2, S["upper_top_z"], S["upper_top_z"] + 16.7),
        name="rj45_vertical_16.7", color=cq.Color(0.8, 0.7, 0.2))
cp = HS["cover_top_length"] / 2
asm.add(box(-cp, cp, -HS["width"] / 2, HS["width"] / 2, S["cover_inner_z"], HS["height_total"]),
        name="capot_plateau", color=cq.Color(0.6, 0.6, 0.65, 0.3))

out = HERE / "wirenode-stack.step"
asm.save(str(out))

# Vue de côté (projection sur XZ) pour la doc
comp = asm.toCompound()
svg = cq.occ_impl.exporters.svg.getSVG(comp, opts={
    "projectionDir": (0, -1, 0), "showAxes": False, "showHidden": False,
    "width": 1400, "height": 700, "marginLeft": 40, "marginTop": 40,
    "strokeWidth": 0.25})
(HERE / "wirenode-stack-side.svg").write_text(svg)
print("OK", out)
