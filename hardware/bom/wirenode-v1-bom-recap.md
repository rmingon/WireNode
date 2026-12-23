# WireNode v1 : BOM chiffré et choix LCSC

Relevé des prix sur le catalogue JLCPCB Parts le 07/12/2026. Prix « 1+ » et « volume » (palier bobine JLC, ≈ 1 000 pcs). Conversion à 1 $ = 0,86 € (hypothèse, à ajuster).
Fichiers BOM au format JLCPCB : `wirenode-v1-carte-haute-bom-jlcpcb.csv`, `wirenode-v1-carte-basse-bom-jlcpcb.csv`. Toutes les pièces montées ont un code LCSC, passifs compris (complété le 23/12/2026). Pour les passifs, la colonne « volume » est le prix LCSC « à partir de » ou une estimation, indiquée en note. Hors JLC : borniers Euroclamp J1-J4 (achat séparé).

## 1. CH32V317 : vérification datasheet (CH32V303/305/307/317 DS V3.6)

- **PHY 10/100 intégré** avec Auto-MDIX (le CH32V307 n'a qu'un PHY 10M). Il faut seulement des magnétiques et un RJ45. VDD_ETH 3,2-3,45 V, VDD ≥ 3,0 V dès que l'USB ou l'Ethernet est utilisé.
- **Pas de double bank.** 480 Ko de flash au total, dont une zone sans état d'attente configurable (192/224/256/288 Ko, le reste en SRAM), et le reste en zone lente (données). Bootloader système de 28 Ko.
- Conséquence : selon la règle du cadrage, **flash SPI externe retenue**. Voir l'alternative au §4.
- Référence JLC : CH32V317WCU6 (QFN-68) **C49188393**, extended, 2,97 $ (1+) / 1,94 $ (260+), 2 853 en stock.

## 2. Choix par fonction

| Fonction | Réf. retenue | LCSC | Type | $ 1+ / vol. | Pourquoi |
|---|---|---|---|---|---|
| MCU | CH32V317WCU6 | C49188393 | Ext | 2,97 / 1,94 | décidé |
| Magnétiques | intégrés au magjack (voir RJ45) | - | - | - | **08/12/2026** : Ronan passe au magjack vertical. Le transfo discret H1102NLT (C20623173) est retiré. |
| RJ45 | Magjack vertical LINK-PP LPJD1155BDNL | C49274797 | Ext | ~3,6 (« à partir de ») | 08/12/2026. Magnétiques et Bob Smith intégrés, points milieux ligne PW+/PW- sur P9/P10, donc PoE-ready. 185 en stock seulement. Remplace le RJ45 nu C25168874 + H1102NLT. |
| Buck 9-30 V → 5 V | **LMR51606XDBVR** | C21260865 | Ext | 0,74 / 0,41 | Synchrone, 4-65 V, 0,6 A, SOT-23-6. Tient le clamp du TVS (53 V). AP64060 (40 V) écarté pour cette raison. |
| Inductance | SWPA4030S220MT 22 µH | C83472 | Ext | 0,056 / 0,035 | 400 kHz |
| TVS entrée | SMAJ33A | C113966 | Ext | 0,042 / 0,024 | Clamp 53 V < 65 V. Fait aussi crowbar avec la PTC en cas d'inversion. |
| Inversion polarité | SS34 | C8678 | **Basic** | 0,035 / 0,016 | Seuls ~150 mA passent par la diode (le courant des sorties revient par la borne GND). |
| PTC entrée | mSMD050-33V (0,5 A hold, 1 A trip, 33 V) | C70112 | Ext | 0,056 / 0,029 | Tient les 30 V après déclenchement en crowbar |
| LDO 3,3 V | ME6211C33M5G | C82942 | Ext | 0,054 / 0,031 | Après OR-ing 5 V (voir §3). Sur la carte basse depuis le 09/12 |
| OR-ing | B5819W ×2 | C8598 | **Basic** | 0,024 / 0,013 | 5V_EXT et VBUS |
| Optos | EL357N(C) ×4 | C42379244 | Ext | 0,055 / 0,033 | CTR 200-400 %, 3,75 kV |
| ESD entrées | SD24C ×4 | C502536 | Ext | 0,038 / 0,023 | Standoff 24 V. Passer à 30-36 V si on garantit 24 V +10 %. |
| MOSFET sorties | WST6066A ×2 | C148352 | Ext | 0,17 / 0,083 | 60 V, 120 mΩ à 2,5 V, piloté en direct à 3,3 V. AO3400A (basic, 30 V) écarté : trop juste en 24 V inductif. |
| Roue libre | M7 1 A 1 000 V ×2 | C115218 | Ext | 0,009 / 0,006 | Vers V_IN. Une Schottky 40 V ne tient pas le clamp à 53 V. Aucun équivalent basic chez JLC. |
| RS485 | SP3485EN-L/TR | C8963 | **Basic** | 0,23 / 0,11 | |
| ESD RS485 | PSM712 | C32677 | **Basic** | 0,34 / 0,18 | |
| 1-Wire | SRV05-4 + PTC 50 mA | C13612 + C20797 | Ext | 0,16 + 0,07 | ESD sur DQ et 3V3, sortie 3V3 limitée |
| EEPROM MAC | 24AA02E48T-I/OT | C38987 | Ext | 0,58 / 0,32 | décidé |
| Flash SPI | W25Q16JVSNIQ 16 Mbit | C2456211 | Ext | 1,12 / 0,66 | 2 Mo suffisent pour deux images + les assets web. W25Q32 C179173 : 1,50 / 0,94. |
| Quartz | **8 MHz** 20 pF ±10 ppm, 5032 | C115962 | **Basic** | 0,25 / 0,14 | DS : HSE 3-25 MHz, 8 MHz typique, tolérance ≤ 40 ppm sur le V317. Le nanoCH32V317 (Ethernet 100M actif) tourne en HSE 8 MHz. Pas de 8 MHz basic en 3225. |
| USB-C | 16P vertical SMD H10 (Hanxia) | C49261569 | Ext | 0,20 | 08/12/2026, remplace le C5178539 horizontal. |
| Bouton | TS-1187A | C318884 | **Basic** | 0,02 / 0,011 | |
| Liaison cartes | femelle 2×6 H 8,5 mm + mâle PZ254-2-06-Z-L13.8 | C2897407 + C3010532 | Ext | 0,26 + 0,17 / 0,17 + 0,10 | Le mâle de 15 mm prévu au gabarit n'existe pas chez JLC. Avec le 13,8 mm, l'insertion tombe à ~3,9 mm au lieu de 5,1 (longueur à vérifier sur la fiche). Sinon, un mâle de 15 mm acheté à part et soudé main. |

## 3. Incohérences avec le cadrage (à trancher)

1. **[Décidé le 07/12/2026 : 5 V sur le header] OR-ing USB-C contre 3,3 V sur le header.** Si le buck produit du 3,3 V sur la carte basse, on ne peut pas faire d'OR-ing propre avec un USB 5 V sur la carte haute : une diode fait tomber le 3,3 V sous les 3,2 V que demande VDD_ETH. **Proposition :** le buck sort du 5 V, c'est le **5 V qui monte** sur le header (une broche « 3V3 » devient « 5V »), puis OR-ing par 2 B5819W et LDO 3,3 V sur la carte haute. La carte basse n'a pas besoin de 3,3 V : les pull-ups des optos sont côté MCU et les grilles sont pilotées en 3,3 V. Le BOM est chiffré sur cette option. Variante : garder le 3,3 V et ajouter un interrupteur de charge ou une diode idéale côté USB (+0,15 € environ, plus complexe).
2. **« Magjack vertical PoE-ready ».** Rien en stock chez JLC. Proposition : transfo discret + RJ45 vertical nu. C'est plus PoE-ready qu'un magjack, car les centre-taps sont routables vers la zone non peuplée. Point ouvert 2 inchangé : vérifier la hauteur du RJ45 (13-16 mm) sous le capot.
3. **« Pièces basic en priorité ».** C'est tenable pour les passifs, la RS485, les diodes, le quartz et le bouton, mais il reste **22 références extended** (12 en bas, 10 en haut, recompté le 23/12/2026). MCU, transfo, EEPROM et flash n'ont pas d'équivalent basic. Coût : 3 $ par référence extended et par commande, soit environ 66 $ par lot.
4. **[Décidé le 07/12/2026 : flash externe conservée] Flash SPI.** La règle du cadrage l'impose, puisque le CH32V317 n'a pas de double bank. Pourtant, un OTA « copy-on-boot » tient dans la flash interne : appli ≤ ~220 Ko en zone rapide et image de staging en zone lente, avec un bootloader qui vérifie le CRC et reprend la copie après une coupure. Gain de 0,57 € en volume, au prix d'une marge plus faible pour la v2 (API ESPHome + Noise). Je garde la flash dans le BOM.
5. **[Décidé le 09/12/2026] Protection, OR-ing et LDO sur la carte basse.** F10 (PTC), D10 (TVS), D2/D3 (OR-ing buck/VBUS), U5 (LDO) et C20/C23 passent sur la carte basse. Header : pin 1 TV+ (V+ brut du bornier J3), pin 3 VBUS (USB-C vers le bas), pin 4 +3V3 (vers le haut). Coût inchangé, seule la répartition haute/basse bouge (≈ 0,15 € de la haute vers la basse).

## 4. Récapitulatif des coûts (€ / unité)

| Poste | Proto (5-10 u) | 100 u | 1 000 u |
|---|---|---|---|
| Électronique carte haute | 6,3 | ~4,9 | 3,8 |
| Électronique carte basse | 1,85 | ~1,4 | 1,0 |
| Boîtier CEM22-H (SOS Electronic) | 2,50 | 2,03 | 1,82 |
| 4 × bornier ML254-5-V-L (prix du ML254-5-S-LCS, même gamme 4 pôles, SOS) | 2,75 | 2,24 | 2,06 |
| 2 PCB (basse 2 couches, haute 4 couches ; prix encore calculés pour 2 × 2 couches, surcoût 4 couches à deviser) | ~1,5 | ~0,6 | ~0,3 |
| Assemblage JLC (frais extended, joints, THT) | ~10-15 | ~1,2 | ~0,5 |
| **Total** | **~25-30** | **~15,0** (12,4 avant magjack) | **~12,5** (9,5 avant magjack) |

**Depuis le passage au magjack (08/12/2026, ≈ +2,6 € à 100 u et +3 € à 1 000 u, estimation), la cible de 10-15 € est tout juste tenue à 100 unités (≈ 15 €)**, boîtier et borniers compris. L'électronique seule revient à 4,8 € (1 000 u) ou ~6,3 € (100 u). Le boîtier et les borniers (~4,3 € à 100 u) coûtent plus que le MCU et la flash réunis.

### Leviers d'économie

| Levier | Gain vol. | Risque |
|---|---|---|
| Supprimer la flash SPI (OTA copy-on-boot interne) | −0,57 € | marge firmware v2 |
| MAC depuis l'ID usine WCH au lieu de l'EEPROM | −0,28 € | à vérifier : OUI IEEE de WCH, unicité garantie ? Contraire à la décision actuelle |
| RJ45 CMS (C7421421) à la place du THT | +0,25 € de pièce, −0,2 à −0,4 € de THT | net ≈ 0 |
| W25Q16 → W25Q32 si besoin de plus de place | +0,28 € | – |

## 5. Points confirmés (07/12/2026)

- **Borniers** : ML254-5-V-L chiffré au prix du ML254-5-S-LCS (4 pôles, même gamme) chez SOS Electronic : 0,69 € (4+), 0,56 € (100+), 0,52 € (600+). Le prix exact de la variante V-L reste à demander à SOS ou à Euroclamp.
- **Quartz** : 8 MHz (voir tableau). Le schéma de l'EVT WCH n'a pas pu être consulté. La valeur s'appuie sur la datasheet et sur le devicetree Zephyr du nanoCH32V317.
- **PTC, roue libre, header mâle** : références LCSC dans le tableau.
- Reste ouvert : la hauteur du RJ45 et la largeur utile des cartes, à mesurer sur échantillon (voir le fil mécanique).
