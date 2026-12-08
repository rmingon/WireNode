# WireNode v1 : schémas KiCad

| Carte | Projet | Schéma | PDF |
|---|---|---|---|
| Basse (alim 5 V, entrées isolées, sorties MOSFET) | `lower/wirenode-lower.kicad_pro` | `lower/wirenode-lower.kicad_sch` (A3) | `lower/wirenode-lower.pdf` |
| Haute (CH32V317, Ethernet, RS485, 1-Wire) | `upper/wirenode-upper.kicad_pro` | `upper/wirenode-upper.kicad_sch` (A1) | `upper/wirenode-upper.pdf` |

Format KiCad 7. Les fichiers s'ouvrent aussi dans KiCad 8 et 9. ERC passé avec kicad-cli 9.0 : **0 erreur, 0 avertissement** sur les deux cartes.

Projets autonomes : tous les symboles sont dans `lib/WireNode.kicad_sym`, déclarée dans le `sym-lib-table` de chaque projet. Les empreintes non standard sont dans `lib/WireNode.pretty`. Le schéma ne dépend donc pas de la version des librairies KiCad installées.

Les schémas sont dessinés « par étiquettes » : chaque broche porte un fil court et une étiquette de net. `tools/gen_all.py` a généré la première version. **Ne pas le relancer après une édition dans KiCad**, il écraserait les modifications.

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
| 1 | VIN_P (9-30 V protégé, descend) | | 2 | GND |
| 3 | GND | | 4 | +5V (buck, remonte) |
| 5 | IN1 (collecteur opto) | | 6 | IN2 |
| 7 | IN3 | | 8 | IN4 |
| 9 | OUT1_G (grille) | | 10 | OUT2_G |
| 11 | GND | | 12 | clé (absente) |

- VIN_P est entouré de GND (broches 2 et 3).
- Le courant de roue libre des sorties remonte par VIN_P : au plus 2 × 1 A, pour 3 A admissibles par contact.
- L'I²C optionnel a été abandonné faute de broche.

## Chaîne d'alimentation

`J3.V+` → PTC F10 (0,5 A) → **VIN_P** (TVS SMAJ33A D10) → header → SS34 D11 (carte basse) → VIN → buck LMR51606 (UVLO ≈ 6,8 V, Vout 4,96 V) → **+5V** → header → B5819W D2 (OR-ing avec VBUS par D3) → LDO ME6211 → **+3V3**. Ferrites séparées pour VDDA et VDD_ETH.

- En cas d'inversion, la TVS conduit en direct et la PTC déclenche. La SS34 protège le buck.
- Les diodes de roue libre M7 des sorties vont sur VIN_P, en amont de la SS34. Le courant retourne vers l'alimentation et la TVS le clampe. Les charges doivent être alimentées par le même +V que le WireNode.

## Affectation des broches du CH32V317 (QFN-68)

| Fonction | Broches |
|---|---|
| Entrées IN1..IN4 (EXTI 0-3, pull-up 10k) | PC0, PC1, PC2, PC3 |
| Grilles OUT1 / OUT2 (TIM3_CH3/CH4, PWM possible) | PB0, PB1 |
| RS485 (USART2) : DI / RO / DE+RE | PA2 / PA3 / PA1 |
| 1-Wire (USART3_TX half-duplex) | PB10 |
| Flash W25Q16 (SPI2) : CS / SCK / MISO / MOSI | PB12 / PB13 / PB14 / PB15 |
| EEPROM 24AA02E48 (I2C1 remappé) : SCL / SDA | PB8 / PB9 |
| USB FS (USB-C interne) : DM / DP | PA11 / PA12 |
| SWD (SDI) : SWDIO / SWCLK | PA13 / PA14 |
| Console USART1 : TX / RX (pastilles J9) | PA9 / PA10 |
| LED état / link / IN1..IN4 | PC4 / PC5 / PA4..PA7 |
| LED OUT1/OUT2 | pilotées directement par OUT1_G / OUT2_G |
| Bouton (court = reboot, long = reset réseau) | PC13 |
| LEDs RJ45 (PHY) | LED0 / LED1 |
| HSE 8 MHz | PD0 / PD1 |
| BOOT0 (10k à la masse, pont JP1 vers 3V3 pour l'ISP USB) / BOOT1 (PB2, 10k à la masse) | |

## Écarts avec le BOM du 07/12 (BOM mis à jour)

- F10 (PTC) et D10 (TVS SMAJ33A) passent de la carte basse à la carte haute.
- Ajout de 4 × 1N4148WS (D20-D23, basic) en antiparallèle des LEDs des optos. Elles empêchent une tension inverse de 24 V aux bornes de la LED (V_R max 6 V).
- Ajout de 2 ferrites 0603 (FB1, FB2) et de la terminaison Bob Smith découplée (4 × 75 Ω + 10 nF 100 V, 1 nF 2 kV). Elle reste compatible avec un PD PoE en v2 : un Bob Smith classique (75 Ω vers un nœud commun) court-circuiterait la tension PoE entre les paires.
- Repères alignés sur les gabarits PCB : header J5 (bas) / J6 (haut), RJ45 J7.

## Points de schéma tranchés (08/12/2026)

1. **Points milieux du PHY** : chacun à la masse par 1 µF, sans alimentation ni 49,9 Ω. Le PHY WCH fonctionne en mode tension avec une terminaison 50 Ω interne. Source : note d'application du CH182 (PHY 10/100 WCH de la même famille) : « 中心抽头分别通过电容接地，不要接任何电源 ». R50/R51 sont supprimées. À confirmer sur l'EVT CH32V317 si WCH le publie.
2. **RJ45 C25168874** (Hanxia HX-RJ45 180 5216-1x1 LED) : empreinte `WireNode:RJ45_Hanxia_5216-LED_Vertical`, dessinée d'après le plan constructeur 5216-LED-SC. LED1 jaune à gauche (9 = A, 10 = K), LED2 verte à droite (11 = A, 12 = K). Hauteur 16,65 mm, sous les 19 mm disponibles. La position du corps par rapport aux trous est approximative.
3. **Pad exposé du QFN-68** : le plan WCH donne 6,2 (+0,3/−1,2) mm. Le pad de 5,2 × 5,2 de l'empreinte KiCad est donc conservé.
4. **Inductance du buck** : passage à 47 µH SWPA4030S470MT (C54731, même boîtier 4 × 4). Ripple ≈ 0,22 A crête-crête sous 30 V.
5. **USB-C C5178539** (Hanxia 16P) : même plan de pastilles que le HRO TYPE-C-31-M-12 (8,65 / 5,78), donc empreinte KiCad HRO conservée.

Restent ouverts : l'empreinte TS-1187A (TL3342 en attendant) et les condensateurs du quartz (30 pF, à ajuster).

## PCB (08/12/2026)

Gabarit mécanique : `hardware/mechanical` (contour, borniers ML254-5-V-L, header J5/J6). Largeur provisoire **20 mm**, à reprendre après mesure d'un CEM22-H. Règles JLCPCB dans chaque `.kicad_pro` : isolement 0,15 mm, piste 0,15 mm min, via 0,6/0,3 mm, 0,3 mm au bord. Classes : `Power` (piste 0,5 mm, via 0,8/0,4) et, sur la carte basse, `Iso` (1 mm d'isolement côté terrain des optos).

| Carte | Couches | État | DRC kicad-cli 9 |
|---|---|---|---|
| Basse | 2 (1,0 mm) | placée, routée 100 %, plans GND F/B, pas de coulée côté terrain des optos | 0 erreur électrique, 0 non connecté, parité OK |
| Haute | 4 : F / In1 GND plein / In2 signaux + 3V3 + remplissage GND / B | placée (98 pièces), **à router à la main** | 176 liaisons non routées (normal) |

Placement de la carte haute : RJ45 J7 côté J3, transformateur T1 au-dessus du MCU U1 (U1 en face dessous, broches MDI vers T1), bouton et LEDs sur la bande supérieure, USB-C J2 vers le bord (débord ~1 mm à valider), protection d'entrée F10/D10 en dessous entre les ergots du RJ45, flash U2 et RS485 U4 en dessous au-dessus de J6. La face dessous est aussi utilisée sous les corps de borniers (seules leurs pastilles gênent). Freerouting n'aboutit pas (≈ 50 liaisons restantes en 4 comme en 6 couches) : la densité, pas le nombre de couches, bloque.

Écarts DRC connus : `lib_footprint_mismatch` (librairies KiCad 9 contre 7) ; parité « Do not populate » sur J8, J9, R61, R62 et « Exclude from BOM » sur JP1/JP2 (le format KiCad 7 n'a pas l'attribut DNP d'empreinte). `fab.py` lit le DNP dans le schéma et exclut ces pièces du BOM et du CPL.

### Outillage (`tools/`)

- `make_pcb.py <lower|upper>` : netlist (kicad-cli 7), placement `gen_<carte>_pcb.py`, export DSN, Freerouting 2.6 (Java 25 en conteneur, réseau coupé), import SES, plans de masse, DRC. `make_pcb.py <carte> finish` réimporte un SES existant. **Écrase le PCB** : ne plus le lancer sur une carte routée à la main.
- `fab.py <lower|upper>` : `<carte>/fab/` avec Gerbers + perçage (zip), `*-bom-jlc.csv` (Comment, Designator, Footprint, JLCPCB Part #) et `*-cpl-jlc.csv` (Designator, Mid X, Mid Y, Layer, Rotation). Non assemblés par JLC : borniers Euroclamp, J8/J9, cavaliers JP1/JP2 et pièces DNP. Rotations CPL brutes KiCad : à contrôler dans l'aperçu JLC.
- Restent sans réf. LCSC : R30 (115k 1 %) et R31 (22k1 1 %) du diviseur du buck. LEDs : toutes vertes 0603 C72043 en attendant le choix des couleurs.
