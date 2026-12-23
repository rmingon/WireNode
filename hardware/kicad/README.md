# WireNode v1 : schémas KiCad

| Carte | Projet | Schéma | PDF |
|---|---|---|---|
| Basse (alim 5 V, entrées isolées, sorties MOSFET) | `lower/wirenode-lower.kicad_pro` | `lower/wirenode-lower.kicad_sch` (A3) | `lower/wirenode-lower.pdf` |
| Haute (CH32V317, Ethernet, RS485, 1-Wire) | `upper/wirenode-upper.kicad_pro` | `upper/wirenode-upper.kicad_sch` (A2) | `upper/wirenode-upper.pdf` |

Format KiCad 7. Les fichiers s'ouvrent aussi dans KiCad 8 et 9. ERC passé avec kicad-cli 9.0 : **0 erreur, 0 avertissement** sur les deux cartes.

Projets autonomes : tous les symboles sont dans `lib/WireNode.kicad_sym`, déclarée dans le `sym-lib-table` de chaque projet. Les empreintes non standard sont dans `lib/WireNode.pretty`. Le schéma ne dépend donc pas de la version des librairies KiCad installées.

Les schémas sont câblés avec de vrais fils, bloc par bloc (redessinés le 23/12, netlist inchangée). Chaque net garde une étiquette, qui fixe son nom côté PCB. Seuls les rails (GND, +3V3, +5V) et trois liaisons éloignées passent par symbole ou par nom : COM_ISO vers J2.1 (carte basse), TV+ entre J3 et J6 et VBUS entre J2 et J6 (carte haute). Le symbole du CH32V317 regroupe ses broches par fonction ; les numéros de broche n'ont pas changé.

`tools/gen_all.py` dessine les deux feuilles à partir de `gen_lower.py` et `gen_upper.py` (placement et fils) et s'arrête si le dessin ne réalise pas les nets déclarés. **Ne pas le relancer après une édition dans KiCad**, il écraserait les modifications.

## Répartition des 16 bornes (décision du 07/12/2026)

La carte basse n'a que 2 borniers (8 bornes), alors que ses fonctions en demandent 10. L'alimentation passe donc sur un bornier de la carte haute :

| Bornier | Carte | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| J1 | basse | IN1 | IN2 | IN3 | IN4 |
| J2 | basse | COM (commun isolé) | OUT1 | OUT2 | GND |
| J3 | haute | V+ 9-30 V | GND | RS485 A | RS485 B |
| J4 | haute | GND (RS485) | 1-Wire 3V3 | 1-Wire DQ | GND |

## Header inter-cartes 2×6 (J5 mâle carte basse / J6 femelle carte haute)

Vue de dessus de la carte basse. La broche 12 est retirée sur le mâle et l'alvéole 12 bouchée sur la femelle (détrompage).

| Broche | Signal | | Broche | Signal |
|---|---|---|---|---|
| 1 | TV+ (V+ brut du bornier J3, descend) | | 2 | GND |
| 3 | VBUS (USB-C, descend) | | 4 | +3V3 (LDO, remonte) |
| 5 | IN1 (collecteur opto) | | 6 | IN2 |
| 7 | IN3 | | 8 | IN4 |
| 9 | OUT1_G (grille) | | 10 | OUT2_G |
| 11 | GND | | 12 | clé (absente) |

- Depuis le 09/12, protection (F10, D10), OR-ing (D2, D3) et LDO (U5) sont sur la carte basse : V+ descend brut (pin 1), VBUS de l'USB-C descend (pin 3), le +3V3 remonte (pin 4).
- Le courant de roue libre des sorties reste sur la carte basse (VIN_P local) et ne traverse plus le header.
- L'I²C optionnel a été abandonné faute de broche.

## Chaîne d'alimentation

`J3.V+` (carte haute) → **TV+** → header pin 1 → carte basse : PTC F10 (0,5 A) → **VIN_P** (TVS SMAJ33A D10) → SS34 D11 → VIN → buck LMR51606 (UVLO ≈ 6,8 V, Vout 4,96 V) → **+5V** → B5819W D2 (OR-ing avec VBUS, venu de l'USB-C par header pin 3, via D3) → **+5V_OR** → LDO ME6211 U5 → **+3V3** → header pin 4 → carte haute. Ferrites séparées pour VDDA et VDD_ETH.

- En cas d'inversion, la TVS conduit en direct et la PTC déclenche. La SS34 protège le buck.
- Les diodes de roue libre M7 des sorties vont sur VIN_P, en amont de la SS34. Le courant retourne vers l'alimentation et la TVS le clampe. Les charges doivent être alimentées par le même +V que le WireNode.

## Affectation des broches du CH32V317 (QFN-68)

| Fonction | Broches |
|---|---|
| Entrées IN1..IN4 (EXTI 0-3, pull-up 10k) | PC0, PC1, PC2, PC3 |
| Grilles OUT1 / OUT2 (TIM3_CH1/CH2 remap partiel, PWM possible) | PB4, PB5 |
| RS485 (USART2) : DI / RO / DE+RE | PA2 / PA3 / PA1 |
| 1-Wire (USART3_TX half-duplex) | PB10 |
| Flash W25Q16 (SPI2) : CS / SCK / MISO / MOSI | PB12 / PB13 / PB14 / PB15 |
| EEPROM 24AA02E48 (I2C1 remappé) : SCL / SDA | PB8 / PB9 |
| USB FS (USB-C interne) : DM / DP | PA11 / PA12 |
| SWD (SDI) : SWDIO / SWCLK | PA13 / PA14 |
| Console USART1 : TX / RX (pastilles J9) | PA9 / PA10 |
| LED état / link / IN1..IN4 | PC10 / PC11 / PC12, PD2, PB3, PB6 |
| LED OUT1/OUT2 | pilotées directement par OUT1_G / OUT2_G |
| Bouton (court = reboot, long = reset réseau) | PC13 |
| LEDs RJ45 (PHY) | LED0 / LED1 |
| HSE 8 MHz | PD0 / PD1 |
| BOOT0 (10k à la masse, pont JP1 vers 3V3 pour l'ISP USB) / BOOT1 (PB2, 10k à la masse) | |

## Écarts avec le BOM du 07/12 (BOM mis à jour)

- F10 (PTC) et D10 (TVS SMAJ33A) sont passés sur la carte haute le 07/12, puis revenus sur la carte basse le 09/12 avec l'OR-ing (D2, D3) et le LDO (U5).
- Ajout de 4 × 1N4148WS (D20-D23, basic) en antiparallèle des LEDs des optos. Elles empêchent une tension inverse de 24 V aux bornes de la LED (V_R max 6 V).
- Ajout de 2 ferrites 0603 (FB1, FB2). La terminaison Bob Smith discrète a été retirée le 08/12 : elle est intégrée au magjack (voir plus bas).
- Repères alignés sur les gabarits PCB : header J5 (bas) / J6 (haut), RJ45 J7.

## Points de schéma tranchés (08/12/2026)

1. **Points milieux du PHY** : chacun à la masse par 1 µF, sans alimentation ni 49,9 Ω. Le PHY WCH fonctionne en mode tension avec une terminaison 50 Ω interne. Source : note d'application du CH182 (PHY 10/100 WCH de la même famille) : « 中心抽头分别通过电容接地，不要接任何电源 ». R50/R51 sont supprimées. À confirmer sur l'EVT CH32V317 si WCH le publie.
2. *(remplacé le 08/12, voir « Magjack et USB-C verticaux »)* **RJ45 C25168874** (Hanxia HX-RJ45 180 5216-1x1 LED) : empreinte `WireNode:RJ45_Hanxia_5216-LED_Vertical`, dessinée d'après le plan constructeur 5216-LED-SC. LED1 jaune à gauche (9 = A, 10 = K), LED2 verte à droite (11 = A, 12 = K). Hauteur 16,65 mm, sous les 19 mm disponibles. La position du corps par rapport aux trous est approximative.
3. **Pad exposé du QFN-68** : le plan WCH donne 6,2 (+0,3/−1,2) mm. Le pad de 5,2 × 5,2 de l'empreinte KiCad est donc conservé.
4. **Inductance du buck** : passage à 47 µH SWPA4030S470MT (C54731, même boîtier 4 × 4). Ripple ≈ 0,22 A crête-crête sous 30 V.
5. *(remplacé le 08/12)* **USB-C C5178539** (Hanxia 16P) : même plan de pastilles que le HRO TYPE-C-31-M-12 (8,65 / 5,78), donc empreinte KiCad HRO conservée.

Restent ouverts : l'empreinte TS-1187A (TL3342 en attendant) et les condensateurs du quartz (30 pF, à ajuster).

## PCB (23/12/2026)

Gabarit mécanique : `hardware/mechanical` (contour, borniers ML254-5-V-L, header J5/J6). Largeur provisoire **20 mm**, à reprendre après mesure d'un CEM22-H.

| Carte | Couches | État | DRC kicad-cli 9 |
|---|---|---|---|
| Basse | 2 (1,0 mm) | routée 100 % le 23/12, tous les composants dessus | 0 erreur électrique, 0 non connecté, parité OK |
| Haute | 4 : F / In1 GND plein / In2 signaux + GND / B | routée 100 % le 22/12 | 0 erreur électrique, 0 non connecté |

| Règles (dans chaque `.kicad_pro` / `.kicad_dru`) | Basse | Haute |
|---|---|---|
| Isolement / piste / via par défaut | 0,15 / 0,2 / 0,6-0,3 mm | 0,127 / 0,127 / 0,45-0,25 mm (sans surcoût JLC en 4 couches) |
| Puissance | 0,5 mm, via 0,8-0,4 | TV+ et VBUS 0,5 mm ; 3,3 V et GND 0,25 mm |
| Isolement renforcé | `Iso` : 1 mm entre le côté terrain des optos et la logique | `Ligne` : 0,5 mm autour de POE_VP/VN (points milieux côté câble) |

**Correctif du 22/12.** Les versions du 08/12 et du 09/12 de la carte basse ne doivent pas être fabriquées : l'export vers Freerouting perdait les classes de nets et pcbnew vidait celles du `.kicad_pro`. Toutes les pistes étaient en 0,2 mm et COM_ISO passait à 0,25 mm de la masse, sans que le DRC le voie. `route.export_dsn` réécrit maintenant les classes, `make_pcb.rules` les repose après chaque sauvegarde et `finish` affiche les pistes sous la largeur de leur classe.

Placement de la carte basse (23/12) : **tous les composants sont sur la face du dessus**, donc un seul passage CMS ; le dessous ne porte que le plan GND, quelques pistes et les picots.

- De gauche à droite : J1, les quatre voies opto (resserrées de 4 mm), le buck, le header J5, les MOSFET, J2.
- Protection au-dessus du header (TV+ J5.1 → F10 → D10 → D11), LDO U5 et OR-ing D2/D3 en dessous (+3V3 vers J5.4).
- Buck : C15, C10 et C11 contre VIN, nœud SW de 6 mm vers L10, retour FB éloigné du SW.

Placement de la carte haute :

- Magjack J7 côté J3, MCU U1 dessous juste à droite. RS485 (U4) dessous, sous le magjack, vers J3 ; flash U2 face à SPI2 ; quartz Y1 face aux broches OSC ; ESD D1 et D4 contre leurs borniers.
- USB-C J2 sur la bande supérieure, bouton SW1 et LEDs sur la bande inférieure (inversé par rapport au 09/12) : à reporter dans la découpe du capot.
- LEDs et grilles déplacées sur les broches du MCU qui font face au header et aux LEDs (voir l'affectation des broches).
- **Ethernet en MDI-X** : la paire TX du MCU va sur RD+/RD- du magjack et la paire RX sur TD+/TD-. Les quatre pistes tiennent ainsi sur B.Cu, sans via ni croisement (3 à 10 mm), et l'Auto-MDIX (MCU ou switch) rétablit le sens.
- Découplage à moins de 3 mm des broches, sauf VDDK (C41, 4,5 mm) et C40 (4,7 µF, 3,7 mm). 9 vias thermiques sous le pad central, vias GND de couture tous les 2,5 mm.

Écarts DRC connus : `lib_footprint_mismatch` (librairies KiCad 9 contre 7) ; parité « Do not populate » sur J8, J9, R61, R62 et « Exclude from BOM » sur JP1/JP2 (le format KiCad 7 n'a pas l'attribut DNP d'empreinte). `fab.py` lit le DNP dans le schéma et exclut ces pièces du BOM et du CPL.

### Outillage (`tools/`)

- `make_pcb.py <lower|upper>` : netlist (kicad-cli 7), placement `gen_<carte>_pcb.py`, export DSN, Freerouting 2.6 (Java 25 en conteneur, réseau coupé), import SES, plans de masse, vias GND, DRC. `NOROUTE=1` s'arrête au placement. `make_pcb.py <carte> finish` réimporte un SES existant. **Écrase le PCB** : ne plus le lancer sur une carte routée à la main.
- `fab.py <lower|upper>` : `<carte>/fab/` avec Gerbers + perçage (zip), `*-bom-jlc.csv` (Comment, Designator, Footprint, JLCPCB Part #) et `*-cpl-jlc.csv` (Designator, Mid X, Mid Y, Layer, Rotation). Non assemblés par JLC : borniers Euroclamp, J8/J9, cavaliers JP1/JP2 et pièces DNP. Rotations CPL brutes KiCad : à contrôler dans l'aperçu JLC.
- Réfs LCSC complètes (23/12) : chaque pièce montée porte son code dans le schéma (champ `LCSC`), dans `hardware/bom` et dans les fichiers JLC. Les codes des composants génériques sont dans `tools/lcsc.py`. Diviseur du buck : R30 = C912162 (115k 1 %), R31 = C2960862 (22k1 1 %). LEDs : toutes vertes C12624 (KT-0603G), à la place de C72043 épuisée, en attendant le choix des couleurs. Hors JLC : borniers Euroclamp J1-J4 ; J8/J9, R61/R62 non montés. Les fichiers JLC de la carte haute antérieurs à cette date oubliaient l'USB-C J2.
- `sync_pcb.py <lower|upper>` : reporte le champ `LCSC` et les exclusions BOM/placement du schéma dans les empreintes du PCB, sans toucher au cuivre. Un export par plugin KiCad donne ainsi les mêmes codes que `fab.py`. Exclus des deux côtés : J1-J4 Euroclamp, JP1/JP2, J8, J9, R61, R62.

## Magjack et USB-C verticaux (décision du 08/12/2026)

- **J7 = LINK-PP LPJD1155BDNL (C49274797)**, empreinte `WireNode:RJ45_LINKPP_LPJD1155BDNL_Vertical` (implantation de la librairie EasyEDA de LCSC, brochage du plan LP14031316). Broches : 1 TD+, 2 TD-, 3 TCT, 4 RD+, 5 RD-, 6 GND (Bob Smith), 7 RCT, 8 NC, 9 PW+, 10 PW-, 11/12 LED jaune, 13/14 LED verte, blindage SH. Corps 16 × 21,7 mm vu de dessus.
- PoE-ready : les points milieux côté ligne sortent sur PW+/PW- (P9/P10) et vont vers J8 (2 pastilles non peuplées) pour un PD 802.3af en v2. Le transfo T1 (H1102NLT) et la terminaison Bob Smith discrète (R54-R57, C52-C56) sont supprimés. TCT/RCT restent à la masse par C50/C51 (1 µF).
- **À vérifier à réception** : hauteur du magjack sous le capot (21 mm), polarité des LEDs (11 et 13 pris comme anodes d'après la librairie LCSC, dont le symbole est incohérent avec l'empreinte), stock LCSC (185 pièces le 08/12).
- **J2 = USB-C 2.0 vertical CMS Hanxia HX-TYPE-C 16P 180 LT H10.0 (C49261569)**, empreinte `WireNode:USB_C_Receptacle_Hanxia_HX-TYPE-C-16P-180-LT_Vertical` (librairie LCSC, pastilles de blindage agrandies car au même potentiel GND que A1/A12/B1/B12). Hauteur 10 mm.
