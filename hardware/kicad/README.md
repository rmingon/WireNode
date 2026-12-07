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

## Points à valider avant routage

1. **Terminaison du PHY du CH32V317.** Les points milieux côté puce sont découplés à la masse (100 nF). R50/R51 (0 Ω, NC) permettent de les polariser à 3V3 si le PHY a un driver en mode courant. À vérifier sur le schéma de l'EVT WCH. La datasheet V3.6 n'en dit rien.
2. **Brochage des LEDs du RJ45 C25168874** (anode/cathode, pins 9-12) et polarité des sorties LED0/LED1 du PHY. Le câblage actuel suppose des sorties actives à l'état bas. Il manque aussi l'empreinte réelle : `RJ45_Vertical_Envelope` n'est qu'une enveloppe.
3. **Pad exposé du QFN-68.** L'empreinte KiCad EP 5,2 × 5,2 est à confirmer sur le dessin du boîtier WCH.
4. **Empreinte du bouton** : TL3342 (5,2 × 5,2) en attendant celle du TS-1187A.
5. **Condensateurs du quartz** : 30 pF calculés pour CL = 20 pF, à ajuster à la mise au point.
6. **Inductance du buck** : 22 µH (BOM) avec un courant de sortie réel d'environ 0,2 A. La datasheet TI donne environ 55 µH pour 0,6 A à 400 kHz. Ça suffit pour la charge actuelle, mais le ripple est élevé sous 30 V (≈ 0,47 A crête-crête).
