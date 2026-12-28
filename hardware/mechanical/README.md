# WireNode mechanics: Euroclamp CEM22-H enclosure

Status: **dimensions taken from the manufacturer's drawings, to be validated on a sample** (Euroclamp does not publish a STEP model of the enclosure).

## 1. Enclosure choice: CEM22-H, not CEM22-V

| | CEM22-V | **CEM22-H** (selected) |
|---|---|---|
| Boards | **1 vertical board**, 1 to 1.2 mm, along one side | **2 stacked horizontal boards** |
| Terminal blocks | ML254-5-S/D-LCS (angled pins) | **ML254-5-V-L** (straight pins, stackable version) |
| Terminals | 16 (4 × 4, 5 mm pitch) | 16 (4 × 4, 5 mm pitch) |

The CEM22-V marketing text mentions "2 horizontal boards", but its dimensioned drawing (top view, "p.c.b. / scheda") shows a single board standing on edge. The project's architecture (lower power board / upper logic board) matches the CEM22-H.

Sources:
- CEM22-H drawing: <https://media.soselectronic.com/KatList/Euroclamp/CEM22-H.pdf>
- CEM22-V drawing: <https://media.soselectronic.com/KatList/Euroclamp/CEM22-V.pdf>
- ML254-5-V-L product page and STEP: <https://www.euroclamp.it/index.php/product-view?view=prodotto&id=572>, <https://www.euroclamp.it/dw/ML254-5-V-L.stp>

## 2. Dimensions (mm)

Heights are measured from the plane that rests on the DIN rail. Values in parentheses are worked out from the drawing (±0.3).

| Item | Value |
|---|---|
| Enclosure | 22.5 × 90 (98 with clip tabs) × 56.4 |
| Outer steps | 17.6 / 34 / 50.4 / 56.4; cover plateau: 45 long, centred |
| Board thickness as drawn | **1.0** |
| Below the lower board (down to the base) | 10.6 |
| Lower board: bottom / top | (16.5) / (17.5) |
| **Free gap between boards** | **15.4** (16.4 from top face to top face) |
| Upper board: bottom / top | (32.9) / (33.9) |
| **Top of upper board → underside of cover** | **21.0** (cover ≈ 1.5 thick) |
| Lower / upper board length | (86.6) / (64.0), to be confirmed |
| Board width | **not dimensioned**. The terminal blocks are 20 wide in a 22.5 enclosure, so the board is probably 20 to 20.5. Current template: 20.0 |

### ML254-5-V-L terminal blocks (measured on the STEP model)

- Body 9.5 (depth) × 15.3 (height) × 20 (4 poles, 5 pitch).
- Pins 0.8 × 1.0, extending 3.5 below the body. Hole 1.3, pad 2.2 × 2.6.
- Screw axis 4.45 from the cable side; **pins offset 0.55 inwards** from the screw axis.
- Screw axes (top view, from the centre): lower row **±38.65** (77.3 apart), upper row **±27.35** (54.7 apart). Poles at ±2.5 and ±7.5 from the centre (3.75 + 5k from the side).
- Pins are therefore at **±38.10** on the lower board and **±26.80** on the upper board.

## 3. Component height budgets

| Side | Recommended max. height |
|---|---|
| Lower board, bottom | 3 (10.6 available, but keep some margin for the DIN clip) |
| Lower board, top (under the upper board) | 11 |
| Upper board, bottom | 3 |
| Upper board, top, under the cover plateau (\|x\| < 21) | 19 |
| Upper board, top, between the plateau and the upper terminal blocks | ≈ 15 |

The 11 + 3 mm of the two facing sides leave about 1.4 mm of margin in the 15.4 mm gap.

## 4. Board-to-board link: 2×6 header, 2.54 pitch

Assembly: **long-pin male header on the lower board (top)**, **8.5 mm high female header on the upper board (bottom)**. Pin 1 has the same XY position on both boards (the female footprint is not mirrored).

Stack-up:

```
top of lower board              17.5
+ male header plastic            2.5  -> 20.0
air                              4.4  -> 24.4 = entry face of the female header
female header, H 8.5                  -> 32.9 = underside of upper board
9.5 contact-side pin -> tip at 29.5, i.e. 5.1 mm of insertion
usable female depth ≈ 6.0 -> 0.9 mm of clearance (target 0.5 to 1)
```

Purchasing specification:
- **Male**: 2×6, straight, 2.5 plastic, **15 mm** total length (3 tail / 2.5 plastic / 9.5 contact). With a 1.0 mm board, the tail sticks out 2 mm below the lower board.
- **Female**: 2×6, straight, **H 8.5** (standard), through-hole.
- Before ordering, check the male header's tail / contact split and the female header's insertion depth in the datasheets. If the 15 mm male header has a longer tail, keep it and adjust the contact length to 9.0-9.5.
- Keying: **pin 12 removed on the male header, position 12 plugged on the female header** (one cut pin is enough). The rectangular boards can be fitted rotated by 180°, so keying is essential.
- Current position in the template: centre at x = +14, y = 0 (opposite the RJ45).

## 5. Vertical (top-entry) RJ45 under the cover

Available volume: **21 mm** above the upper board, under the 45 mm plateau, 20 mm wide. A 16 × 17 × 16.7 vertical RJ45 fits. Its entry face is then about 4.3 mm below the cover (≈ 5.8 below the outer surface). The plug goes through a cutout of about 14.5 × 14 in the cover (a modification offered by Euroclamp, or milled). The plug's latch stays accessible.

> The part finally selected is the LINK-PP LPJD1155BDNL, see "Vertical magjack and USB-C" in [`hardware/kicad/README.md`](../kicad/README.md). The list below is the initial study.

Candidate parts (to be validated against LCSC stock):
1. **Recommended (PoE-ready, lowest BOM cost)**: vertical 8P8C RJ45 without magnetics + separate SMD 10/100 1CT:1CT transformer. The line-side centre taps are routed to the unpopulated PD area (v2) instead of a fixed Bob Smith termination. The status LEDs are on the front panel anyway.
2. **Vertical MagJack with PoE**: LINK-PP LPJD0101BENL or LPJD0514BENL (10/100, 802.3af, 16 × 16.8 × 16.7, green/yellow LEDs). The height fits, but they were not found at LCSC.
3. **To avoid for PoE-ready**: vertical MagJacks with built-in Bob Smith termination ("Bst circuit: Yes" without PoE, e.g. LPJD4012BENL, LCSC C22457475). Their centre taps are not accessible.

Envelope reserved in the template: 17 × 16.2, max. H 20, centre at x = -10, y = 0 (under the plateau, opposite the header).

## 6. Files

| File | Role |
|---|---|
| `mechanical.json` | All dimensions (single source) |
| `gen_boards.py` | Generates the KiCad PCBs (outlines, terminal blocks, header, RJ45 envelope, notes) |
| `gen_mockup.py` | 3D space-claim model in STEP (CadQuery) |
| `wirenode-stack.step` | Generated model: 2 boards, 4 terminal blocks, header, RJ45, cover plateau |
| `wirenode-stack-side.png` | Side view of the model |
| `../kicad/lower`, `../kicad/upper` | Board templates (KiCad 7, can be opened in KiCad 8) |
| `../kicad/lib/WireNode.pretty` | Footprints: ML254-5-V-L, keyed 2×6 male and female headers, RJ45 envelope |

To regenerate after changing `mechanical.json`:

```
python3 hardware/mechanical/gen_boards.py
pip install cadquery && python3 hardware/mechanical/gen_mockup.py
```

## 7. Still to be validated on a sample

Order 2 CEM22-H and 8 ML254-5-V-L (SOS electronic), then measure:
1. The exact board width and length, and any notches or lugs in the guides.
2. The board thickness the guides accept: 1.0 on the drawing. If 1.6 does not fit, order 1.0 boards from JLCPCB.
3. The real height under the cover and the area that can be milled for the RJ45 cutout.
4. Any internal ribs (the drawing shows a vertical element around x ≈ ±16).
