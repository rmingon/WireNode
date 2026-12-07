# WireNode — firmware v1 (CH32V317)

Squelette du firmware de la carte haute : Ethernet 10/100, DHCP, mDNS, NTP,
MQTT Discovery pour Home Assistant, page web de configuration, OTA avec
retour arrière, bouton. Modbus RTU, comptage d'impulsions et 1-Wire sont des
stubs dont l'interface est posée.

> **Tout le brochage est dans `board/pins_wirenode_v1_proto.h`** et nulle part
> ailleurs. Il est aligné sur les schémas v1 (`hardware/kicad/README.md`,
> « Affectation des broches »). Le matériel n'est pas encore fabriqué.

## Choix techniques

| Sujet | Choix | Pourquoi |
|---|---|---|
| Toolchain | GCC RISC-V « upstream » (`gcc-riscv64-unknown-elf` 13 + picolibc, paquets Ubuntu) | Installable en une commande en CI, reproductible, sans compte ni IDE. `-march=rv32imac_zicsr_zifencei -mabi=ilp32`. xPack (`riscv-none-elf-`) et MounRiver (`riscv-wch-elf-`) restent utilisables via `-DRISCV_PREFIX=`. |
| Interruptions | Attribut standard `interrupt("machine")`, HPE désactivé | Évite l'extension `WCH-Interrupt-fast` propre au GCC de WCH. Coût : quelques cycles par ISR, sans importance ici. |
| Build | CMake + Ninja | Standard, CI simple. |
| SDK | StdPeriph WCH (`openwch/ch32v307`, révision figée) | Seul SDK officiel couvrant le V317. Récupéré au build par `scripts/fetch_deps.sh`, **pas copié dans le dépôt** : sa licence (« used for microcontroller manufactured by WCH ») n'est pas OSI. |
| Pile TCP/IP | **lwIP 2.2.1** (NO_SYS, API raw) | Voir ci-dessous. |
| RTOS | Aucun : boucle coopérative | Suffisant pour la v1, RAM préservée. |
| Horloge | HSE 8 MHz → **SYSCLK 144 MHz** (HCLK 144, APB2 144, APB1 72) | Requis pour l'Ethernet du V317. Le PHY exige HSE 8 MHz (PLL3 ×12,5 = 100 MHz). MDC = 144/62 = 2,3 MHz (< 2,5 MHz). Flash SPI à 18 MHz. Effacement/programmation de la flash interne avec HCLK/2 (règle WCH > 120 MHz). |

### lwIP plutôt que WCHNET

- **Open source (BSD)** : cohérent avec la certification OSHWA visée. WCHNET n'est
  livré qu'en binaire (`libwchnet.a`), compilé avec le GCC de WCH.
- **Briques prêtes** : client MQTT, répondeur mDNS, SNTP, httpd, DHCP, DNS
  (avec résolution `.local`). Avec WCHNET il faut écrire MQTT, mDNS et HTTP
  au-dessus de sockets.
- **v2 (API native ESPHome)** : besoin d'un serveur TCP 6053 et de Noise ;
  l'API raw lwIP s'y prête et le code est auditable.
- Coût : écrire le pilote MAC/PHY (`app/eth_ch32v317.c`, ~200 lignes, séquence
  reprise du pilote WCH) et ~25 Ko de flash en plus. Aujourd'hui :
  **appli ≈ 107 Ko / 240 Ko, RAM ≈ 51 Ko / 64 Ko** (dont 14 Ko de tas lwIP,
  15 Ko de pbufs, 9 Ko de tampons DMA).

## Arborescence

```
firmware/
  CMakeLists.txt, cmake/        build et toolchain
  scripts/fetch_deps.sh         SDK WCH + lwIP (révisions figées)
  scripts/mkimage.py            image OTA .wnimg + image usine
  ld/                           scripts de liens (memory.ld = carte mémoire)
  common/                       partagé bootloader/appli : startup, CRC, W25Q,
                                bloc de contrôle OTA, flash interne, en-tête d'image
  board/                        couche matérielle + pins_<carte>.h
  bootloader/                   bootloader OTA (16 Ko)
  app/                          application (réseau, MQTT, web, OTA, E/S)
  tests/                        test hôte du format d'image
```

## Carte mémoire

Flash interne (option octets utilisateur **FLASH-256K + RAM-64K**, à programmer
une fois en production avec WCH-LinkUtility) :

| Adresse | Taille | Contenu |
|---|---|---|
| 0x00000 | 16 Ko | bootloader |
| 0x04000 | 240 Ko | application |

Flash SPI W25Q16 (2 Mo) :

| Adresse | Taille | Contenu |
|---|---|---|
| 0x000000 | 2 × 4 Ko | bloc de contrôle OTA (copies A/B, séquence + CRC) |
| 0x002000 | 2 × 4 Ko | configuration (copies A/B) |
| 0x004000 | 4 Ko | compteurs d'impulsions (à venir) |
| 0x010000 | 256 Ko | slot *staging* (image reçue) |
| 0x050000 | 256 Ko | slot *backup* (image précédente) |
| 0x090000 | ~1,4 Mo | libre (assets web, journaux, v2) |

## OTA et retour arrière

1. `POST /update` avec le fichier `.wnimg` (en-tête 64 o : magic, id matériel,
   taille, CRC-32, version). L'appli l'écrit en flux dans le slot *staging*,
   vérifie l'en-tête puis relit le CRC depuis la flash.
2. Bloc de contrôle → `PENDING`, redémarrage.
3. Bootloader : sauvegarde l'image courante dans *backup* (`COPYING`), copie
   *staging* en flash interne, vérifie, passe en `TRIAL`.
4. L'appli confirme (`CONFIRMED`) après 60 s « saine » (lien + IP, et MQTT
   connecté s'il est activé). Le watchdog (~4 s) est armé par le bootloader.
5. Après 3 démarrages sans confirmation, le bootloader restaure *backup*.
   Une coupure à n'importe quelle étape reprend au bon état (copies A/B,
   état `COPYING` rejoué).

Une image flashée par SWD reçoit un en-tête synthétique à la première OTA, donc
le retour arrière marche dès la première mise à jour.

**Limites v1** : intégrité par CRC seulement (pas de signature) ; l'upload est
protégé seulement si un mot de passe web est défini. Signature Ed25519 à
ajouter avant toute diffusion publique d'images.

## Home Assistant (MQTT Discovery)

Identifiant : `wirenode-xxxxxx` (3 derniers octets de la MAC). Broker par défaut
`homeassistant.local:1883`. Messages retenus sur
`homeassistant/<composant>/wirenode-xxxxxx/<objet>/config` :

| Entité | Composant | État / commande |
|---|---|---|
| Input 1-4 | `binary_sensor` | `<id>/input/N` ON/OFF |
| Counter 1-4 | `sensor` (total_increasing) | `<id>/counter/N` |
| Output 1-2 | `switch` | `<id>/output/N`, commande `<id>/output/N/set` |
| Uptime | `sensor` (diagnostic) | `<id>/uptime` |
| Restart | `button` | `<id>/restart` |

Disponibilité : `<id>/status` online/offline (LWT). Republication complète
quand HA publie `online` sur `homeassistant/status`.

## Page web

`http://wirenode-xxxxxx.local/` (annoncée en mDNS `_http._tcp`) : état,
sorties, réseau (DHCP ou IP fixe), MQTT, mot de passe, mise à jour,
redémarrage. API : `GET /status.json`, `POST /config`, `/output`, `/update`,
`/reboot`. Les POST exigent `Authorization: Basic admin:<mdp>` si un mot de
passe est défini.

## Bouton

- appui court (< 2 s) : redémarrage ;
- appui long (≥ 5 s, la LED d'état clignote vite, relâcher pour valider) :
  DHCP, nom d'hôte par défaut et mot de passe web effacé. MQTT conservé.

## Compiler

```sh
sudo apt install gcc-riscv64-unknown-elf picolibc-riscv64-unknown-elf cmake ninja-build
cmake -S firmware -B firmware/build -G Ninja   # lance fetch_deps.sh si besoin
cmake --build firmware/build
```

Sorties dans `firmware/build/` : `wirenode-factory.bin` (bootloader + appli, à
flasher en 0x0 par SWD avec WCH-LinkE), `wirenode-app.wnimg` (OTA),
`.elf/.hex/.map`. La CI (`.github/workflows/firmware.yml`) compile à chaque
push et publie ces fichiers en artefacts.

Autre carte / brochage : `-DWIRENODE_BOARD=<nom>` → `board/pins_<nom>.h`.

## État

| Fonction | État |
|---|---|
| Démarrage, horloges, tick, watchdog, console UART | fait |
| Pilote MAC/PHY 10/100 (polling, DMA chaîné) | fait, **à valider sur carte** |
| DHCP / IP fixe, DNS, mDNS, SNTP | fait |
| MAC depuis 24AA02E48 (repli : adresse locale dérivée de l'UID) | fait |
| Configuration persistante (flash SPI A/B) | fait |
| MQTT + Discovery, commandes sorties, restart | fait |
| Page web + API | fait |
| OTA + bootloader + rollback | fait, **à valider sur carte** |
| Bouton court/long | fait |
| Entrées : anti-rebond + comptage par scrutation 1 ms | provisoire (passer en EXTI/timer + sauvegarde des compteurs) |
| Modbus RTU maître | stub (UART, DE, CRC16) |
| 1-Wire | stub (reset/présence) |
| Console USB-C (CDC) | à faire (console sur UART en attendant) |

## À vérifier sur le premier proto

- Lien Ethernet avec plusieurs switchs : le pilote WCH ajoute une logique
  d'inversion de polarité P/N (`WCHNET_AccelerateLink`) non reprise ici.
- Temps d'effacement de la W25Q16 pendant l'upload (bloquant, watchdog nourri).
- Octets utilisateur SRAM_CODE_MODE réellement à 256K/64K.
- Diviseur MDC /62 (CR = 001) : absent du SDK, codage Synopsys à confirmer dans le RM.
- I2C1 avec PCLK1 = 72 MHz : le SDK plafonne le champ FREQ à 60 MHz. À vérifier
  dans le RM ; sinon passer APB1 à /4 (36 MHz).
