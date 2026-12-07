# Mécanique WireNode : boîtier Euroclamp CEM22-H

Statut : **cotes tirées des plans fabricant, à valider sur échantillon** (aucun STEP du boîtier n'est publié par Euroclamp).

## 1. Choix du boîtier : CEM22-H, et non CEM22-V

| | CEM22-V | **CEM22-H** (retenu) |
|---|---|---|
| Cartes | **1 carte verticale**, 1 à 1,2 mm, le long d'un flanc | **2 cartes horizontales** empilées |
| Borniers | ML254-5-S/D-LCS (picots coudés) | **ML254-5-V-L** (picots droits, version empilable) |
| Bornes | 16 (4 × 4, pas 5 mm) | 16 (4 × 4, pas 5 mm) |

Le texte commercial du CEM22-V parle de « 2 horizontal boards », mais son plan coté (vue de dessus, « p.c.b. / scheda ») montre une carte unique sur chant. L'architecture du projet (carte basse puissance / carte haute logique) correspond au CEM22-H.

Sources :
- Plan CEM22-H : <https://media.soselectronic.com/KatList/Euroclamp/CEM22-H.pdf>
- Plan CEM22-V : <https://media.soselectronic.com/KatList/Euroclamp/CEM22-V.pdf>
- Fiche et STEP ML254-5-V-L : <https://www.euroclamp.it/index.php/product-view?view=prodotto&id=572>, <https://www.euroclamp.it/dw/ML254-5-V-L.stp>

## 2. Cotes relevées (mm)

Hauteurs mesurées depuis le plan d'appui sur le rail DIN. Les valeurs entre parenthèses sont recalculées depuis le plan (±0,3).

| Élément | Valeur |
|---|---|
| Boîtier | 22,5 × 90 (98 avec pattes de clip) × 56,4 |
| Gradins extérieurs | 17,6 / 34 / 50,4 / 56,4 ; plateau du capot : 45 de long, centré |
| Épaisseur de carte dessinée | **1,0** |
| Sous la carte basse (jusqu'au fond) | 10,6 |
| Carte basse : dessous / dessus | (16,5) / (17,5) |
| **Jeu libre entre cartes** | **15,4** (16,4 de face supérieure à face supérieure) |
| Carte haute : dessous / dessus | (32,9) / (33,9) |
| **Dessus carte haute → dessous du capot** | **21,0** (capot ≈ 1,5 d'épaisseur) |
| Longueur carte basse / haute | (86,6) / (64,0), à confirmer |
| Largeur de carte | **non cotée**. Les borniers font 20 de large dans 22,5 : la carte fait probablement 20 à 20,5. Gabarit actuel : 20,0 |

### Borniers ML254-5-V-L (relevés sur le STEP)

- Corps 9,5 (profondeur) × 15,3 (hauteur) × 20 (4 pôles au pas de 5).
- Picots 0,8 × 1,0, dépassant de 3,5 sous le corps. Perçage 1,3, pastille 2,2 × 2,6.
- Axe des vis à 4,45 de la face câble ; **picots décalés de 0,55 vers l'intérieur** par rapport à l'axe des vis.
- Axes des vis (vue de dessus, depuis le centre) : rangée basse **±38,65** (entraxe 77,3), rangée haute **±27,35** (entraxe 54,7). Pôles à ±2,5 et ±7,5 du centre (3,75 + 5k depuis le flanc).
- Donc picots : carte basse à **±38,10**, carte haute à **±26,80**.

## 3. Budgets de hauteur des composants

| Face | Hauteur max. conseillée |
|---|---|
| Carte basse, Bottom | 3 (10,6 disponibles, mais garder de la marge pour le clip DIN) |
| Carte basse, Top (sous la carte haute) | 11 |
| Carte haute, Bottom | 3 |
| Carte haute, Top, sous le plateau du capot (\|x\| < 21) | 19 |
| Carte haute, Top, entre le plateau et les borniers hauts | ≈ 15 |

Les 11 + 3 mm des deux faces en regard laissent environ 1,4 mm de marge dans les 15,4 mm.

## 4. Liaison entre cartes : header 2×6 au pas de 2,54

Montage : **mâle à broches longues sur la carte basse (Top)**, **barrette femelle H 8,5 sur la carte haute (Bottom)**. La broche 1 est à la même position XY sur les deux cartes (l'empreinte femelle n'est pas miroitée).

Calcul de l'empilement :

```
dessus carte basse              17,5
+ plastique du mâle              2,5  -> 20,0
air                              4,4  -> 24,4 = face d'entrée de la femelle
femelle H 8,5                         -> 32,9 = dessous carte haute
broche côté contact 9,5 -> pointe à 29,5, soit 5,1 mm d'insertion
profondeur utile femelle ≈ 6,0 -> 0,9 mm de jeu d'enfoncement (cible 0,5 à 1)
```

Spécification d'achat :
- **Mâle** : 2×6, droit, plastique 2,5, longueur totale **15 mm** (queue 3 / plastique 2,5 / contact 9,5). Avec une carte de 1,0 mm, la queue dépasse de 2 mm sous la carte basse.
- **Femelle** : 2×6, droite, **H 8,5** (standard), traversante.
- Avant de commander, vérifier sur la fiche technique la répartition queue / contact du mâle et la profondeur d'insertion de la femelle. Si le mâle de 15 mm a une queue plus longue, la conserver et ajuster le contact à 9,0-9,5.
- Détrompage : **broche 12 retirée sur le mâle, alvéole 12 bouchée sur la femelle** (une broche coupée suffit). Les cartes rectangulaires peuvent se monter tournées de 180° : le détrompage est donc indispensable.
- Position actuelle du gabarit : centre à x = +14, y = 0 (côté opposé au RJ45).

## 5. RJ45 vertical (top-entry) sous le capot

Volume disponible : **21 mm** au-dessus de la carte haute, sous le plateau de 45 mm, sur 20 mm de large. Un RJ45 vertical de 16 × 17 × 16,7 rentre ; sa face d'entrée se trouve alors à environ 4,3 mm sous le capot (≈ 5,8 sous la surface extérieure). La fiche passe par une découpe d'environ 14,5 × 14 dans le capot (modification proposée par Euroclamp, ou fraisage). Le levier de la fiche reste accessible.

Pistes de références (à valider en fonction du stock LCSC) :
1. **Recommandé (PoE-ready, BOM la plus basse)** : RJ45 vertical 8P8C sans magnétique + transformateur 10/100 CMS 1CT:1CT séparé. Les points milieux côté ligne sont routés vers la zone PD non peuplée (v2) au lieu d'une terminaison Bob Smith figée. Les LEDs d'état sont de toute façon en face avant.
2. **MagJack vertical avec PoE** : LINK-PP LPJD0101BENL ou LPJD0514BENL (10/100, 802.3af, 16 × 16,8 × 16,7, LEDs vert/jaune). Rentre en hauteur, mais je ne les ai pas trouvés chez LCSC.
3. **À éviter pour le PoE-ready** : les MagJacks verticaux avec terminaison Bob Smith intégrée (« Bst circuit: Yes » sans PoE, par ex. LPJD4012BENL, LCSC C22457475). Leurs points milieux ne sont pas accessibles.

Enveloppe réservée dans le gabarit : 17 × 16,2, H max. 20, centre à x = -10, y = 0 (sous le plateau, côté opposé au header).

## 6. Fichiers

| Fichier | Rôle |
|---|---|
| `mechanical.json` | Toutes les cotes (source unique) |
| `gen_boards.py` | Génère les PCB KiCad (contours, borniers, header, enveloppe RJ45, notes) |
| `gen_mockup.py` | Maquette 3D d'encombrement en STEP (CadQuery) |
| `wirenode-stack.step` | Maquette générée : 2 cartes, 4 borniers, header, RJ45, plateau du capot |
| `wirenode-stack-side.png` | Vue de côté de la maquette |
| `../kicad/lower`, `../kicad/upper` | Gabarits de cartes (KiCad 7, ouvrables en KiCad 8) |
| `../kicad/lib/WireNode.pretty` | Empreintes ML254-5-V-L, header mâle et femelle 2×6 détrompés, enveloppe RJ45 |

Régénérer après modification de `mechanical.json` :

```
python3 hardware/mechanical/gen_boards.py
pip install cadquery && python3 hardware/mechanical/gen_mockup.py
```

## 7. Reste à valider sur échantillon

Commander 2 CEM22-H et 8 ML254-5-V-L (SOS electronic), puis mesurer :
1. La largeur et la longueur exactes des cartes, ainsi que les encoches ou ergots des glissières.
2. L'épaisseur de carte acceptée par les glissières : 1,0 au plan. Si 1,6 ne passe pas, commander en 1,0 chez JLCPCB.
3. La hauteur réelle sous le capot et la zone fraisable pour la découpe RJ45.
4. La présence de nervures internes (le plan montre un élément vertical vers x ≈ ±16).
