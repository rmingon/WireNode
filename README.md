<p align="center">
  <img src="docs/images/banner.webp" alt="WireNode: two stacked boards with screw terminals, a vertical RJ45 and USB-C (3D render)" width="100%">
</p>

<p align="center">
  <a href="https://github.com/rmingon/WireNode/actions/workflows/firmware.yml"><img src="https://github.com/rmingon/WireNode/actions/workflows/firmware.yml/badge.svg" alt="Firmware build"></a>
  <img src="https://img.shields.io/badge/status-pre--prototype-e8a33d" alt="Status: pre-prototype">
  <img src="https://img.shields.io/badge/MCU-CH32V317%20RISC--V-1b7a47" alt="MCU: CH32V317 RISC-V">
  <img src="https://img.shields.io/badge/KiCad-7%2B-314cb0" alt="KiCad 7 or later">
  <a href="LICENSE.md"><img src="https://img.shields.io/badge/license-CERN--OHL--S%20%7C%20Apache--2.0%20%7C%20CC%20BY--SA-555" alt="Licenses: CERN-OHL-S, Apache-2.0, CC BY-SA"></a>
</p>

<p align="center">
  <a href="#why-wirenode">Why WireNode</a> ·
  <a href="#hardware">Hardware</a> ·
  <a href="#firmware">Firmware</a> ·
  <a href="#home-assistant">Home Assistant</a> ·
  <a href="#build-the-firmware">Build</a> ·
  <a href="#roadmap">Roadmap</a>
</p>

WireNode is an open hardware I/O node that connects the low-voltage signals in your electrical panel to Home Assistant over a network cable. It reads meter pulses and contacts, switches 24 V loads, and has RS485 and 1-Wire buses. It fits a 22.5 mm DIN rail enclosure and announces its entities through MQTT Discovery, so there is no YAML to write.

> [!NOTE]
> **WireNode has not been built yet.** Both boards are fully routed and the firmware compiles in CI, but no prototype has been made or tested. Please don't order boards from these files yet.

## Highlights

- **Wired.** 10/100 Ethernet with the PHY inside the microcontroller. No Wi-Fi to configure or lose.
- **Made for the panel.** DIN rail format, 9–30 V supply, 16 screw terminals, ESD protection on the field wiring.
- **Useful I/O.** Four optically isolated inputs with pulse counters, two 24 V / 1 A outputs, RS485 and 1-Wire.
- **Shows up by itself.** MQTT Discovery, mDNS and a built-in configuration page.
- **Safe updates.** Over-the-air updates roll back to the previous firmware if the new one doesn't come up healthy.
- **PoE-ready.** The Ethernet centre taps are brought out for a future 802.3af power stage. Version 1 has no PoE.

## Why WireNode?

There are already good ways to get panel signals into Home Assistant. This is where WireNode is meant to fit:

| | WireNode v1 | ESP32 Ethernet board with ESPHome | Modbus I/O module |
|---|---|---|---|
| **Field wiring** | Isolated inputs, 24 V outputs and screw terminals on the boards | Depends on the board, often needs extra circuits | Usually built in |
| **Home Assistant** | MQTT Discovery, needs a broker | Native ESPHome integration | Modbus integration, registers described in YAML |
| **Custom logic** | Change the C firmware | Easy, in YAML | Usually none |
| **Wi-Fi and Bluetooth** | None | Usually available | Usually none |
| **Design files** | Open hardware and firmware | Depends on the board | Usually closed |
| **Maturity** | **Not built yet** | Proven, large community | Proven |

If you need something that works today, or want to write your own automations on the device, choose ESPHome. WireNode is for people who want one small, open, wired device for the panel, with the field circuits already included.

## Hardware

<p align="center">
  <img src="docs/images/boards-exploded.webp" alt="Exploded view of the two WireNode boards with labelled connectors, inputs, outputs and power supply" width="100%">
</p>

<sub>Rendered from the KiCad boards. Connector shapes are simplified. The microcontroller, flash and RS485 transceiver are on the underside of the upper board.</sub>

| | |
|---|---|
| **Microcontroller** | WCH CH32V317WCU6, 32-bit RISC-V at 144 MHz |
| **Network** | 10/100 Ethernet, vertical RJ45, factory MAC address in EEPROM (24AA02E48) |
| **Power** | 9–30 V DC on screw terminals, or USB-C on the bench |
| **Inputs** | 4 × 5–24 V, optically isolated, one shared common |
| **Outputs** | 2 × low-side MOSFET, 24 V / 1 A, each with its own clamp (TVS) for relays and valves |
| **Buses** | RS485 (Modbus RTU), 1-Wire with 3.3 V supply |
| **Storage** | 2 MB SPI flash for updates and settings |
| **Front panel** | 8 LEDs, 1 button |
| **Enclosure** | Euroclamp CEM22-H, 22.5 mm wide |
| **Boards** | Lower: 2 layers. Upper: 4 layers. Joined by a keyed 2×6 header |

> [!CAUTION]
> Low voltage only. Never connect mains (110/230 V) to any WireNode terminal.

### Terminals

| Connector | Board | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| **J1** | Lower | IN1 | IN2 | IN3 | IN4 |
| **J2** | Lower | COM (isolated) | OUT1 | OUT2 | GND |
| **J3** | Upper | V+ 9–30 V | GND | RS485 A | RS485 B |
| **J4** | Upper | GND | 1-Wire 3.3 V | 1-Wire DQ | GND |

Outputs switch to ground. Connect each load between its supply (30 V DC max) and OUT1 or OUT2. That supply must share its GND with WireNode. Each output clamps the coil kick locally, for on/off switching only: to drive an inductive load with PWM, fit a flyback diode across the load.

### How it fits together

```mermaid
flowchart LR
  subgraph field[Field wiring]
    PSU[9–30 V supply]
    IN[Meters, contacts]
    LOAD[24 V loads]
    RS[RS485 devices]
    OW[1-Wire sensors]
  end
  subgraph lower[Lower board]
    PWR[Protection, 5 V buck, 3.3 V LDO]
    OPTO[4 optocouplers]
    FET[2 MOSFETs]
  end
  subgraph upper[Upper board]
    MCU[CH32V317]
    XCVR[RS485 transceiver]
    MEM[SPI flash, MAC EEPROM]
    ETH[RJ45 with magnetics]
  end
  HA[MQTT broker and Home Assistant]
  PSU --> PWR -->|3.3 V| MCU
  IN --> OPTO --> MCU
  MCU --> FET --> LOAD
  RS <--> XCVR <--> MCU
  OW <--> MCU
  MCU <--> MEM
  MCU <--> ETH <-->|Ethernet| HA
```

### Design files

| | Schematic | KiCad project |
|---|---|---|
| Lower board: power, inputs, outputs | [PDF](hardware/kicad/lower/wirenode-lower.pdf) | [`hardware/kicad/lower`](hardware/kicad/lower) |
| Upper board: logic, network, buses | [PDF](hardware/kicad/upper/wirenode-upper.pdf) | [`hardware/kicad/upper`](hardware/kicad/upper) |

The [bill of materials](hardware/bom/wirenode-v1-bom-recap.md) lists LCSC part numbers and prices. The early estimate is about €15 per unit for 100 units, including enclosure, terminals and assembly. Dimensions and a STEP model are in [`hardware/mechanical`](hardware/mechanical).

## Firmware

The firmware is written in C on [lwIP](https://savannah.nongnu.org/projects/lwip/), without an RTOS. It builds with the standard RISC-V GCC toolchain.

| Feature | Status |
|---|---|
| DHCP or static IP, DNS, mDNS, NTP | Written |
| MQTT with Home Assistant discovery | Written |
| Web configuration page and HTTP API | Written |
| Over-the-air update with automatic rollback | Written |
| Button: short press reboots, 5 s press resets network settings | Written |
| Input states and pulse counters | Basic version, counts are lost at power-off |
| Modbus RTU master | Not yet, interface only |
| 1-Wire temperature sensors | Not yet, interface only |
| USB console | Not yet, serial console on test pads for now |

"Written" means that the code is complete and compiles. None of it has run on WireNode hardware yet. Memory layout, update process and technical choices are described in the [firmware documentation](firmware/README.md).

## Home Assistant

WireNode looks for an MQTT broker at `homeassistant.local:1883`. If your broker is elsewhere or needs a login, enter it once at `http://wirenode-xxxxxx.local/`, where `xxxxxx` is the end of the MAC address. These entities then appear on their own:

| Entity | Type | What it does |
|---|---|---|
| Input 1–4 | `binary_sensor` | State of each isolated input |
| Counter 1–4 | `sensor` | Pulses counted on each input |
| Output 1–2 | `switch` | Controls each MOSFET output |
| Uptime | `sensor` | Time since the last start |
| Restart | `button` | Restarts the node |

If WireNode drops off the network, Home Assistant marks its entities as unavailable.

> [!IMPORTANT]
> Set a web password on the configuration page. Without one, anyone on your network can change settings or upload firmware. In version 1, updates are checked for corruption but not signed.

## Build the firmware

On Ubuntu 24.04:

```sh
sudo apt install gcc-riscv64-unknown-elf picolibc-riscv64-unknown-elf cmake ninja-build
git clone https://github.com/rmingon/WireNode.git
cd WireNode
cmake -S firmware -B firmware/build -G Ninja
cmake --build firmware/build
```

The first run downloads the WCH SDK and lwIP at pinned versions. The results are in `firmware/build/`:

| File | Use |
|---|---|
| `wirenode-factory.bin` | Bootloader and application, for the first flash with a WCH-LinkE probe |
| `wirenode-app.wnimg` | Update file, to upload from the web page |

Each [CI run](https://github.com/rmingon/WireNode/actions/workflows/firmware.yml) also publishes the compiled files.

## Repository layout

```
WireNode/
├── firmware/          Bootloader, application, build scripts and tests
├── hardware/
│   ├── kicad/         Schematics, boards, libraries and fabrication files
│   ├── bom/           Bill of materials with LCSC references
│   └── mechanical/    Enclosure dimensions and 3D model
└── docs/images/       Pictures used on this page
```

## Roadmap

**Version 1**

- [x] Schematics for both boards
- [x] Board layout, with no electrical errors in KiCad's design checks
- [x] Firmware base: network, MQTT Discovery, web page, updates
- [ ] Measure the enclosure and confirm the board fit
- [ ] Build and test the first prototypes
- [ ] Modbus RTU, 1-Wire, saved pulse counters
- [ ] Getting started guide
- [ ] OSHWA certification

**Version 2**

- [ ] 802.3af PoE
- [ ] Native ESPHome API
- [ ] Qwiic / STEMMA QT connector

## Contributing

Reviews of the schematics and layout are especially useful before the first prototypes. The [open issues](https://github.com/rmingon/WireNode/issues) list the points that need a second pair of eyes. [Open a new one](https://github.com/rmingon/WireNode/issues/new) to report a problem or suggest a change.

## License

| Part | License |
|---|---|
| Hardware | [CERN-OHL-S-2.0](hardware/LICENSE) |
| Firmware | [Apache-2.0](firmware/LICENSE) |
| Documentation | [CC BY-SA 4.0](docs/LICENSE) |

You can build, modify and sell WireNode boards. If you distribute them, you must tell people where to find the design files, including your changes, under the same license. [LICENSE.md](LICENSE.md) lists what each license covers and the third-party parts, including the WCH SDK, which is downloaded at build time and is not open source.

---

<sub>WireNode is an independent project. It is not affiliated with or endorsed by Home Assistant, ESPHome or the Open Home Foundation. Product names belong to their respective owners.</sub>
