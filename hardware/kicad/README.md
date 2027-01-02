# WireNode v1: KiCad schematics and boards

| Board | Project | Schematic | PDF |
|---|---|---|---|
| Lower (5 V supply, isolated inputs, MOSFET outputs) | `lower/wirenode-lower.kicad_pro` | `lower/wirenode-lower.kicad_sch` (A3) | `lower/wirenode-lower.pdf` |
| Upper (CH32V317, Ethernet, RS485, 1-Wire) | `upper/wirenode-upper.kicad_pro` | `upper/wirenode-upper.kicad_sch` (A2) | `upper/wirenode-upper.pdf` |

KiCad 7 format. The files also open in KiCad 8 and 9. ERC run with kicad-cli 9.0: **0 errors, 0 warnings** on both boards.

The projects are self-contained: all symbols are in `lib/WireNode.kicad_sym`, declared in each project's `sym-lib-table`. Non-standard footprints are in `lib/WireNode.pretty`. The schematic therefore does not depend on the installed version of the KiCad libraries.

The schematics are drawn with real wires, block by block (redrawn on 23 Dec, netlist unchanged). Each net keeps a label, which sets its name on the PCB. Only the power rails (GND, +3V3, +5V) and three distant links are connected by symbol or by name: COM_ISO to J2.1 (lower board), TV+ between J3 and J6, and VBUS between J2 and J6 (upper board). The CH32V317 symbol groups its pins by function; the pin numbers have not changed.

`tools/gen_all.py` draws both sheets from `gen_lower.py` and `gen_upper.py` (placement and wires) and stops if the drawing does not implement the declared nets. **Do not run it again after editing in KiCad**: it would overwrite your changes.

## Allocation of the 16 terminals (decided 7 Dec 2026)

The lower board only has 2 terminal blocks (8 terminals), but its functions need 10. The power supply therefore uses a terminal block on the upper board:

| Block | Board | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| J1 | lower | IN1 | IN2 | IN3 | IN4 |
| J2 | lower | COM (isolated common) | OUT1 | OUT2 | GND |
| J3 | upper | V+ 9-30 V | GND | RS485 A | RS485 B |
| J4 | upper | GND (RS485) | 1-Wire 3V3 | 1-Wire DQ | GND |

## 2×6 board-to-board header (J5 male on lower board / J6 female on upper board)

Top view of the lower board. Pin 12 is removed on the male header and position 12 is plugged on the female header (keying).

| Pin | Signal | | Pin | Signal |
|---|---|---|---|---|
| 1 | TV+ (raw V+ from J3, going down) | | 2 | GND |
| 3 | VBUS (USB-C, going down) | | 4 | +3V3 (LDO, going up) |
| 5 | IN1 (opto collector) | | 6 | IN2 |
| 7 | IN3 | | 8 | IN4 |
| 9 | OUT1_G (gate) | | 10 | OUT2_G |
| 11 | GND | | 12 | key (absent) |

- Since 9 Dec, protection (F10, D10), OR-ing (D2, D3) and the LDO (U5) are on the lower board: raw V+ goes down (pin 1), VBUS from the USB-C goes down (pin 3), +3V3 comes back up (pin 4).
- Since 2 Jan 2027, each output has its own TVS to GND (D16, D17). The coil turn-off current no longer goes through VIN_P, F10 or header pin 1.
- The optional I²C was dropped because there was no pin left.

## Power chain

`J3.V+` (upper board) → **TV+** → header pin 1 → lower board: PTC F10 (0.5 A) → **VIN_P** (TVS SMAJ33A D10) → SS34 D11 → VIN → LMR51606 buck (UVLO ≈ 6.8 V, Vout 4.96 V) → **+5V** → B5819W D2 (OR-ing with VBUS, which comes from the USB-C through header pin 3 and D3) → **+5V_OR** → ME6211 LDO U5 → **+3V3** → header pin 4 → upper board. Separate ferrites for VDDA and VDD_ETH.

- With reversed polarity, the TVS conducts forward and the PTC trips. The SS34 protects the buck.
- Outputs (changed on 2 Jan 2027, [issue #7](https://github.com/rmingon/WireNode/issues/7)): D16 and D17 are SMAJ33A TVS diodes from each OUT to GND. They replace the M7 diodes to VIN_P, whose current went back to the load through F10, J5 pin 1 and J3 V+.
  - Clamp: about 42 V at 1 A (interpolated; 53.3 V max at 7.5 A), for 60 V MOSFETs.
  - No path from a load into VIN_P any more, so a tripped F10 is no longer bypassed through the load. A load may use another supply (30 V max) if GND is common.
  - On/off switching only. The TVS absorbs the coil energy at each turn-off: about 2.3 × ½LI² at 24 V, 3.5 × at 30 V. As an order of magnitude, stay below 0.4 H at 1 A and 24 V. PWM on an inductive load needs a flyback diode across the load.

## Pin assignment of the CH32V317 (QFN-68)

| Function | Pins |
|---|---|
| Inputs IN1..IN4 (EXTI 0-3, 10k pull-up) | PC0, PC1, PC2, PC3 |
| Gates OUT1 / OUT2 (TIM3_CH1/CH2 partial remap; PWM for resistive loads only, or with a flyback diode across the load) | PB4, PB5 |
| RS485 (USART2): DI / RO / DE+RE | PA2 / PA3 / PA1 |
| 1-Wire (USART3_TX half-duplex) | PB10 |
| W25Q16 flash (SPI2): CS / SCK / MISO / MOSI | PB12 / PB13 / PB14 / PB15 |
| 24AA02E48 EEPROM (I2C1 remapped): SCL / SDA | PB8 / PB9 |
| USB FS (internal USB-C): DM / DP | PA11 / PA12 |
| SWD (SDI): SWDIO / SWCLK | PA13 / PA14 |
| USART1 console: TX / RX (J9 pads) | PA9 / PA10 |
| Status / link / IN1..IN4 LEDs | PC10 / PC11 / PC12, PD2, PB3, PB6 |
| OUT1/OUT2 LEDs | driven directly by OUT1_G / OUT2_G |
| Button (short = reboot, long = network reset) | PC13 |
| RJ45 LEDs (PHY) | LED0 / LED1 |
| 8 MHz HSE | PD0 / PD1 |
| BOOT0 (10k to ground, jumper JP1 to 3V3 for USB ISP) / BOOT1 (PB2, 10k to ground) | |

## Differences from the 7 Dec BOM (BOM updated)

- F10 (PTC) and D10 (SMAJ33A TVS) moved to the upper board on 7 Dec, then back to the lower board on 9 Dec with the OR-ing (D2, D3) and the LDO (U5).
- Added 4 × 1N4148WS (D20-D23, basic part) in antiparallel with the opto LEDs. They prevent a 24 V reverse voltage across the LED (V_R max 6 V).
- Added 2 × 0603 ferrites (FB1, FB2). The discrete Bob Smith termination was removed on 8 Dec: it is built into the magjack (see below).
- Reference designators aligned with the PCB templates: header J5 (lower) / J6 (upper), RJ45 J7.

## Settled schematic questions (8 Dec 2026)

1. **PHY centre taps**: each one goes to ground through 1 µF, with no supply and no 49.9 Ω resistors. The WCH PHY works in voltage mode with an internal 50 Ω termination. Source: application note of the CH182 (WCH 10/100 PHY from the same family): "中心抽头分别通过电容接地，不要接任何电源" (connect each centre tap to ground through a capacitor, do not connect any supply). R50/R51 are removed. To be confirmed against the CH32V317 EVT if WCH publishes it.
2. *(replaced on 8 Dec, see "Vertical magjack and USB-C")* **RJ45 C25168874** (Hanxia HX-RJ45 180 5216-1x1 LED): footprint `WireNode:RJ45_Hanxia_5216-LED_Vertical`, drawn from the manufacturer's drawing 5216-LED-SC. LED1 yellow on the left (9 = A, 10 = K), LED2 green on the right (11 = A, 12 = K). Height 16.65 mm, below the 19 mm available. The position of the body relative to the holes is approximate.
3. **QFN-68 exposed pad**: the WCH drawing gives 6.2 (+0.3/−1.2) mm. The 5.2 × 5.2 pad of the KiCad footprint is therefore kept.
4. **Buck inductor**: changed to 47 µH SWPA4030S470MT (C54731, same 4 × 4 package). Ripple ≈ 0.22 A peak-to-peak at 30 V.
5. *(replaced on 8 Dec)* **USB-C C5178539** (Hanxia 16P): same land pattern as the HRO TYPE-C-31-M-12 (8.65 / 5.78), so the KiCad HRO footprint is kept.

Still open: the TS-1187A footprint (TL3342 for now) and the crystal capacitors (30 pF, to be tuned).

## PCB (2 Jan 2027)

Mechanical template: `hardware/mechanical` (outline, ML254-5-V-L terminal blocks, J5/J6 header). The **20 mm** width is provisional, to be revised after measuring a CEM22-H.

| Board | Layers | Status | DRC kicad-cli 9 |
|---|---|---|---|
| Lower | 2 (1.0 mm) | 100% routed on 23 Dec, all components on top; D16/D17 changed on 2 Jan | 0 electrical errors, 0 unconnected, parity OK |
| Upper | 4: F / In1 solid GND / In2 signals + GND / B | 100% routed on 22 Dec | 0 electrical errors, 0 unconnected |

| Rules (in each `.kicad_pro` / `.kicad_dru`) | Lower | Upper |
|---|---|---|
| Default clearance / track / via | 0.15 / 0.2 / 0.6-0.3 mm | 0.127 / 0.127 / 0.45-0.25 mm (no JLC surcharge on 4 layers) |
| Power | 0.5 mm, 0.8-0.4 via | TV+ and VBUS 0.5 mm; 3.3 V and GND 0.25 mm |
| Increased clearance | `Iso`: 1 mm between the field side of the optos and the logic, also enforced by net name in the `.kicad_dru` if the class is lost | `Ligne`: 0.5 mm around POE_VP/VN (cable-side centre taps) |

**Fix of 22 Dec.** The 8 Dec and 9 Dec versions of the lower board must not be manufactured: the export to Freerouting lost the net classes and pcbnew emptied those in the `.kicad_pro`. All tracks were 0.2 mm wide and COM_ISO ran 0.25 mm from ground, and the DRC did not see it. `route.export_dsn` now rewrites the classes, `make_pcb.rules` restores them after each save and `finish` lists the tracks narrower than their class.

Lower board placement (23 Dec): **all components are on the top side**, so there is a single SMT pass. The bottom only carries the GND plane, a few tracks and the pins.

- From left to right: J1, the four opto channels (tightened by 4 mm), the buck, the J5 header, the MOSFETs, J2.
- Protection above the header (TV+ J5.1 → F10 → D10 → D11), LDO U5 and OR-ing D2/D3 below it (+3V3 to J5.4).
- Buck: C15, C10 and C11 next to VIN, 6 mm SW node to L10, FB return kept away from SW.

Upper board placement:

- Magjack J7 on the J3 side, MCU U1 on the bottom just to its right. RS485 (U4) on the bottom, under the magjack, towards J3; flash U2 facing SPI2; crystal Y1 facing the OSC pins; ESD parts D1 and D4 next to their terminal blocks.
- USB-C J2 on the top strip, button SW1 and LEDs on the bottom strip (swapped compared with 9 Dec): to be carried over to the cover cutout.
- LEDs and gates moved to the MCU pins that face the header and the LEDs (see the pin assignment).
- **Ethernet in MDI-X**: the MCU's TX pair goes to RD+/RD- on the magjack and the RX pair to TD+/TD-. All four tracks therefore fit on B.Cu, with no via or crossing (3 to 10 mm), and Auto-MDIX (MCU or switch) restores the direction.
- Decoupling within 3 mm of the pins, except VDDK (C41, 4.5 mm) and C40 (4.7 µF, 3.7 mm). 9 thermal vias under the centre pad, GND stitching vias every 2.5 mm.

Known DRC differences: `lib_footprint_mismatch` (KiCad 9 libraries versus 7); "Do not populate" parity on J8, J9, R61, R62 and "Exclude from BOM" on JP1/JP2 (the KiCad 7 format has no footprint DNP attribute). `fab.py` reads the DNP flag from the schematic and excludes these parts from the BOM and CPL.

### Tools (`tools/`)

- `make_pcb.py <lower|upper>`: netlist (kicad-cli 7), placement from `gen_<board>_pcb.py`, DSN export, Freerouting 2.6 (Java 25 in a container, network disabled), SES import, ground planes, GND vias, DRC. `NOROUTE=1` stops after placement. `make_pcb.py <board> finish` re-imports an existing SES. **Overwrites the PCB**: do not run it again on a hand-routed board.
- `fab.py <lower|upper>`: `<board>/fab/` with Gerbers + drill files (zip), `*-bom-jlc.csv` (Comment, Designator, Footprint, JLCPCB Part #) and `*-cpl-jlc.csv` (Designator, Mid X, Mid Y, Layer, Rotation). Not assembled by JLC: Euroclamp terminal blocks, J8/J9, jumpers JP1/JP2 and DNP parts. CPL rotations are raw KiCad values: check them in the JLC preview.
- Complete LCSC references (23 Dec): each populated part carries its code in the schematic (`LCSC` field), in `hardware/bom` and in the JLC files. Codes for generic components are in `tools/lcsc.py`. Buck divider: R30 = C912162 (115k 1%), R31 = C2960862 (22k1 1%). LEDs: all green C12624 (KT-0603G), replacing C72043 (out of stock), until colours are chosen. Not from JLC: Euroclamp terminal blocks J1-J4; J8/J9 and R61/R62 not populated. JLC files for the upper board older than this date were missing the USB-C J2.
- `sync_pcb.py <lower|upper>`: copies the `LCSC` field and the BOM/placement exclusions from the schematic to the PCB footprints, without touching the copper. An export through a KiCad plugin therefore gives the same codes as `fab.py`. Excluded on both sides: J1-J4 Euroclamp, JP1/JP2, J8, J9, R61, R62.

## Vertical magjack and USB-C (decided 8 Dec 2026)

- **J7 = LINK-PP LPJD1155BDNL (C49274797)**, footprint `WireNode:RJ45_LINKPP_LPJD1155BDNL_Vertical` (layout from LCSC's EasyEDA library, pinout from drawing LP14031316). Pins: 1 TD+, 2 TD-, 3 TCT, 4 RD+, 5 RD-, 6 GND (Bob Smith), 7 RCT, 8 NC, 9 PW+, 10 PW-, 11/12 yellow LED, 13/14 green LED, shield SH. Body 16 × 21.7 mm seen from above.
- PoE-ready: the line-side centre taps come out on PW+/PW- (P9/P10) and go to J8 (2 unpopulated pads) for an 802.3af PD in v2. Transformer T1 (H1102NLT) and the discrete Bob Smith termination (R54-R57, C52-C56) are removed. TCT/RCT stay connected to ground through C50/C51 (1 µF).
- **To check on receipt**: height of the magjack under the cover (21 mm), LED polarity (11 and 13 taken as anodes from the LCSC library, whose symbol is inconsistent with the footprint), LCSC stock (185 parts on 8 Dec).
- **J2 = vertical SMD USB-C 2.0, Hanxia HX-TYPE-C 16P 180 LT H10.0 (C49261569)**, footprint `WireNode:USB_C_Receptacle_Hanxia_HX-TYPE-C-16P-180-LT_Vertical` (LCSC library, shield pads enlarged because they share the GND potential of A1/A12/B1/B12). Height 10 mm.
