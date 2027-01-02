# WireNode v1: costed BOM and LCSC choices

Prices taken from the JLCPCB Parts catalogue on 7 Dec 2026. "1+" and "volume" prices (JLC reel tier, ≈ 1,000 pcs). Converted at $1 = €0.86 (assumption, to be adjusted).
BOM files in JLCPCB format: `wirenode-v1-carte-haute-bom-jlcpcb.csv` (upper board), `wirenode-v1-carte-basse-bom-jlcpcb.csv` (lower board). All populated parts have an LCSC code, passives included (completed on 23 Dec 2026). For passives, the "volume" column is LCSC's "starting from" price or an estimate, as noted. Not from JLC: Euroclamp terminal blocks J1-J4 (bought separately).

## 1. CH32V317: datasheet check (CH32V303/305/307/317 DS V3.6)

- **Built-in 10/100 PHY** with Auto-MDIX (the CH32V307 only has a 10M PHY). Only magnetics and an RJ45 are needed. VDD_ETH 3.2-3.45 V, VDD ≥ 3.0 V whenever USB or Ethernet is used.
- **No dual bank.** 480 KB of flash in total, with a configurable zero-wait area (192/224/256/288 KB, the rest as SRAM) and the remainder in a slow area (data). 28 KB system bootloader.
- Consequence: following the project's design rule, **external SPI flash is used**. See the alternative in section 4.
- JLC reference: CH32V317WCU6 (QFN-68) **C49188393**, extended, $2.97 (1+) / $1.94 (260+), 2,853 in stock.

## 2. Choices by function

| Function | Selected part | LCSC | Type | $ 1+ / vol. | Why |
|---|---|---|---|---|---|
| MCU | CH32V317WCU6 | C49188393 | Ext | 2.97 / 1.94 | decided |
| Magnetics | built into the magjack (see RJ45) | - | - | - | **8 Dec 2026**: switched to the vertical magjack. The discrete H1102NLT transformer (C20623173) is removed. |
| RJ45 | LINK-PP LPJD1155BDNL vertical magjack | C49274797 | Ext | ~3.6 ("starting from") | 8 Dec 2026. Built-in magnetics and Bob Smith, line centre taps PW+/PW- on P9/P10, so PoE-ready. Only 185 in stock. Replaces the bare RJ45 C25168874 + H1102NLT. |
| 9-30 V → 5 V buck | **LMR51606XDBVR** | C21260865 | Ext | 0.74 / 0.41 | Synchronous, 4-65 V, 0.6 A, SOT-23-6. Withstands the TVS clamp voltage (53 V). AP64060 (40 V) rejected for this reason. |
| Inductor | SWPA4030S220MT 22 µH (since changed to 47 µH SWPA4030S470MT, C54731) | C83472 | Ext | 0.056 / 0.035 | 400 kHz |
| Input TVS | SMAJ33A | C113966 | Ext | 0.042 / 0.024 | 53 V clamp < 65 V. Also acts as a crowbar with the PTC if polarity is reversed. |
| Reverse polarity | SS34 | C8678 | **Basic** | 0.035 / 0.016 | Only ~150 mA goes through the diode (output current returns through the GND terminal). |
| Input PTC | mSMD050-33V (0.5 A hold, 1 A trip, 33 V) | C70112 | Ext | 0.056 / 0.029 | Withstands 30 V after tripping in crowbar mode |
| 3.3 V LDO | ME6211C33M5G | C82942 | Ext | 0.054 / 0.031 | After the 5 V OR-ing (see section 3). On the lower board since 9 Dec |
| OR-ing | B5819W ×2 | C8598 | **Basic** | 0.024 / 0.013 | 5V_EXT and VBUS |
| Optos | EL357N(C) ×4 | C42379244 | Ext | 0.055 / 0.033 | CTR 200-400%, 3.75 kV |
| Input ESD | SD24C ×4 | C502536 | Ext | 0.038 / 0.023 | 24 V standoff. Move to 30-36 V if 24 V +10% must be guaranteed. |
| Output MOSFETs | WST6066A ×2 | C148352 | Ext | 0.17 / 0.083 | 60 V, 120 mΩ at 2.5 V, driven directly from 3.3 V. AO3400A (basic, 30 V) rejected: too tight for inductive 24 V loads. |
| Output clamp | SMAJ33A ×2 (D16, D17) | C113966 | Ext | 0.042 / 0.024 | 2 Jan 2027: from each OUT to GND, same part as the input TVS. Replaces the M7 diodes to V_IN (C115218), whose current went through the input PTC. On/off loads only. |
| RS485 | SP3485EN-L/TR | C8963 | **Basic** | 0.23 / 0.11 | |
| RS485 ESD | PSM712 | C32677 | **Basic** | 0.34 / 0.18 | |
| 1-Wire | SRV05-4 + 50 mA PTC | C13612 + C20797 | Ext | 0.16 + 0.07 | ESD on DQ and 3V3, current-limited 3V3 output |
| MAC EEPROM | 24AA02E48T-I/OT | C38987 | Ext | 0.58 / 0.32 | decided |
| SPI flash | W25Q16JVSNIQ 16 Mbit | C2456211 | Ext | 1.12 / 0.66 | 2 MB is enough for two images + web assets. W25Q32 C179173: 1.50 / 0.94. |
| Crystal | **8 MHz** 20 pF ±10 ppm, 5032 | C115962 | **Basic** | 0.25 / 0.14 | DS: HSE 3-25 MHz, 8 MHz typical, tolerance ≤ 40 ppm on the V317. The nanoCH32V317 (100M Ethernet active) runs on an 8 MHz HSE. No basic 8 MHz part in 3225. |
| USB-C | 16P vertical SMD H10 (Hanxia) | C49261569 | Ext | 0.20 | 8 Dec 2026, replaces the horizontal C5178539. |
| Button | TS-1187A | C318884 | **Basic** | 0.02 / 0.011 | |
| Board-to-board link | 2×6 female H 8.5 mm + male PZ254-2-06-Z-L13.8 | C2897407 + C3010532 | Ext | 0.26 + 0.17 / 0.17 + 0.10 | The 15 mm male header planned in the template does not exist at JLC. With the 13.8 mm one, insertion drops to ~3.9 mm instead of 5.1 (check the length in the datasheet). Otherwise, buy a 15 mm male header separately and hand-solder it. |

## 3. Conflicts with the initial brief

1. **[Decided 7 Dec 2026: 5 V on the header; superseded on 9 Dec, see item 5] USB-C OR-ing versus 3.3 V on the header.** If the buck produces 3.3 V on the lower board, it cannot be cleanly OR-ed with 5 V USB on the upper board: a diode drops the 3.3 V below the 3.2 V that VDD_ETH needs. **Proposal:** the buck outputs 5 V, **5 V goes up** through the header (one "3V3" pin becomes "5V"), then OR-ing with 2 × B5819W and a 3.3 V LDO on the upper board. The lower board does not need 3.3 V: the opto pull-ups are on the MCU side and the gates are driven at 3.3 V. The BOM is costed on this option. Variant: keep 3.3 V and add a load switch or an ideal diode on the USB side (about +€0.15, more complex).
2. **"PoE-ready vertical magjack".** *(Superseded on 8 Dec by the LPJD1155BDNL.)* Nothing in stock at JLC. Proposal: discrete transformer + bare vertical RJ45. This is more PoE-ready than a magjack, because the centre taps can be routed to the unpopulated area. Open point 2 unchanged: check the RJ45 height (13-16 mm) under the cover.
3. **"Basic parts first".** Achievable for passives, RS485, diodes, crystal and button, but **21 extended references** remain (11 on the lower board, 10 on the upper board, recounted on 2 Jan 2027). The MCU, transformer, EEPROM and flash have no basic equivalent. Cost: $3 per extended reference and per order, i.e. about $63 per batch.
4. **[Decided 7 Dec 2026: external flash kept] SPI flash.** The design rule requires it, since the CH32V317 has no dual bank. However, a copy-on-boot OTA would fit in internal flash: application ≤ ~220 KB in the fast area and staging image in the slow area, with a bootloader that checks the CRC and resumes the copy after a power cut. Saves €0.57 in volume, at the cost of less room for v2 (ESPHome API + Noise). The flash stays in the BOM.
5. **[Decided 9 Dec 2026] Protection, OR-ing and LDO on the lower board.** F10 (PTC), D10 (TVS), D2/D3 (buck/VBUS OR-ing), U5 (LDO) and C20/C23 move to the lower board. Header: pin 1 TV+ (raw V+ from J3), pin 3 VBUS (USB-C, going down), pin 4 +3V3 (going up). Cost unchanged, only the split between boards moves (≈ €0.15 from upper to lower).

## 4. Cost summary (€ / unit)

| Item | Proto (5-10 pcs) | 100 pcs | 1,000 pcs |
|---|---|---|---|
| Upper board electronics | 6.3 | ~4.9 | 3.8 |
| Lower board electronics | 1.85 | ~1.4 | 1.0 |
| CEM22-H enclosure (SOS Electronic) | 2.50 | 2.03 | 1.82 |
| 4 × ML254-5-V-L terminal blocks (price of the ML254-5-S-LCS, same 4-pole range, SOS) | 2.75 | 2.24 | 2.06 |
| 2 PCBs (2-layer lower, 4-layer upper; prices still based on 2 × 2 layers, 4-layer surcharge to be quoted) | ~1.5 | ~0.6 | ~0.3 |
| JLC assembly (extended fees, joints, THT) | ~10-15 | ~1.2 | ~0.5 |
| **Total** | **~25-30** | **~15.0** (12.4 before the magjack) | **~12.5** (9.5 before the magjack) |

**Since the switch to the magjack (8 Dec 2026, about +€2.6 at 100 pcs and +€3 at 1,000 pcs, estimated), the €10-15 target is only just met at 100 units (≈ €15)**, enclosure and terminal blocks included. The electronics alone cost €4.8 (1,000 pcs) or ~€6.3 (100 pcs). The enclosure and terminal blocks (~€4.3 at 100 pcs) cost more than the MCU and flash combined.

### Ways to cut costs

| Option | Volume saving | Risk |
|---|---|---|
| Remove the SPI flash (internal copy-on-boot OTA) | −€0.57 | less firmware room for v2 |
| MAC address from the WCH factory ID instead of the EEPROM | −€0.28 | to be checked: WCH IEEE OUI, guaranteed uniqueness? Goes against the current decision |
| SMD RJ45 (C7421421) instead of THT | +€0.25 for the part, −€0.2 to −€0.4 of THT | net ≈ 0 |
| W25Q16 → W25Q32 if more space is needed | +€0.28 | – |

## 5. Confirmed points (7 Dec 2026)

- **Terminal blocks**: ML254-5-V-L costed at the price of the ML254-5-S-LCS (4 poles, same range) at SOS Electronic: €0.69 (4+), €0.56 (100+), €0.52 (600+). The exact price of the V-L variant still has to be requested from SOS or Euroclamp.
- **Crystal**: 8 MHz (see table). The WCH EVT schematic could not be consulted. The value is based on the datasheet and the Zephyr devicetree of the nanoCH32V317.
- **PTC, output clamp, male header**: LCSC references in the table.
- Still open: the RJ45 height and the usable board width, to be measured on a sample.
