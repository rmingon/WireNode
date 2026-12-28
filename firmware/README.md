# WireNode firmware v1 (CH32V317)

Base firmware for the upper board: 10/100 Ethernet, DHCP, mDNS, NTP, MQTT
Discovery for Home Assistant, web configuration page, OTA updates with
rollback, button. Modbus RTU and 1-Wire are stubs with their interfaces in
place. Pulse counting has a basic version.

> **The whole pinout is in `board/pins_wirenode_v1_proto.h`** and nowhere else.
> It matches the v1 schematics (`hardware/kicad/README.md`, "Pin assignment").
> The hardware has not been built yet.

## Technical choices

| Topic | Choice | Why |
|---|---|---|
| Toolchain | Upstream RISC-V GCC (`gcc-riscv64-unknown-elf` 13 + picolibc, Ubuntu packages) | Installs with one command in CI, reproducible, no account or IDE needed. `-march=rv32imac_zicsr_zifencei -mabi=ilp32`. xPack (`riscv-none-elf-`) and MounRiver (`riscv-wch-elf-`) still work through `-DRISCV_PREFIX=`. |
| Interrupts | Standard `interrupt("machine")` attribute, HPE disabled | Avoids the `WCH-Interrupt-fast` extension, which only exists in WCH's GCC. Cost: a few cycles per ISR, which doesn't matter here. |
| Build | CMake + Ninja | Standard, simple CI. |
| SDK | WCH StdPeriph (`openwch/ch32v307`, pinned revision) | The only official SDK that covers the V317. Fetched at build time by `scripts/fetch_deps.sh`, **not copied into the repository**: its license ("used for microcontroller manufactured by WCH") is not OSI-approved. |
| TCP/IP stack | **lwIP 2.2.1** (NO_SYS, raw API) | See below. |
| RTOS | None: cooperative loop | Enough for v1, saves RAM. |
| Clock | 8 MHz HSE → **144 MHz SYSCLK** (HCLK 144, APB2 144, APB1 72) | Required for Ethernet on the V317. The PHY needs an 8 MHz HSE (PLL3 ×12.5 = 100 MHz). MDC = 144/62 = 2.3 MHz (< 2.5 MHz). SPI flash at 18 MHz. Internal flash is erased and programmed at HCLK/2 (WCH rule above 120 MHz). |

### Why lwIP and not WCHNET

- **Open source (BSD)**: consistent with the planned OSHWA certification. WCHNET
  only ships as a binary (`libwchnet.a`), built with WCH's GCC.
- **Ready-made parts**: MQTT client, mDNS responder, SNTP, httpd, DHCP, DNS
  (with `.local` resolution). With WCHNET, MQTT, mDNS and HTTP would have to be
  written on top of sockets.
- **v2 (native ESPHome API)**: needs a TCP server on port 6053 and Noise. The
  lwIP raw API suits this, and the code can be audited.
- Cost: writing the MAC/PHY driver (`app/eth_ch32v317.c`, ~200 lines, sequence
  taken from the WCH driver) and ~25 KB more flash. Today:
  **application ≈ 107 KB / 240 KB, RAM ≈ 51 KB / 64 KB** (including 14 KB of
  lwIP heap, 15 KB of pbufs and 9 KB of DMA buffers).

## Layout

```
firmware/
  CMakeLists.txt, cmake/        build and toolchain
  scripts/fetch_deps.sh         WCH SDK + lwIP (pinned revisions)
  scripts/mkimage.py            .wnimg OTA image + factory image
  ld/                           linker scripts (memory.ld = memory map)
  common/                       shared by bootloader and app: startup, CRC, W25Q,
                                OTA control block, internal flash, image header
  board/                        hardware layer + pins_<board>.h
  bootloader/                   OTA bootloader (16 KB)
  app/                          application (network, MQTT, web, OTA, I/O)
  tests/                        host test for the image format
```

## Memory map

Internal flash (user option bytes **FLASH-256K + RAM-64K**, programmed once in
production with WCH-LinkUtility):

| Address | Size | Content |
|---|---|---|
| 0x00000 | 16 KB | bootloader |
| 0x04000 | 240 KB | application |

W25Q16 SPI flash (2 MB):

| Address | Size | Content |
|---|---|---|
| 0x000000 | 2 × 4 KB | OTA control block (A/B copies, sequence + CRC) |
| 0x002000 | 2 × 4 KB | configuration (A/B copies) |
| 0x004000 | 4 KB | pulse counters (planned) |
| 0x010000 | 256 KB | *staging* slot (received image) |
| 0x050000 | 256 KB | *backup* slot (previous image) |
| 0x090000 | ~1.4 MB | free (web assets, logs, v2) |

## OTA and rollback

1. `POST /update` with the `.wnimg` file (64-byte header: magic, hardware ID,
   size, CRC-32, version). The application streams it into the *staging* slot,
   checks the header, then checks the CRC by reading the flash back.
2. Control block → `PENDING`, reboot.
3. Bootloader: saves the current image to *backup* (`COPYING`), copies *staging*
   to internal flash, verifies it and switches to `TRIAL`.
4. The application confirms (`CONFIRMED`) after 60 s in a healthy state (link +
   IP, and MQTT connected if enabled). The bootloader arms the watchdog (~4 s).
5. After 3 boots without confirmation, the bootloader restores *backup*.
   A power cut at any step resumes in the right state (A/B copies, `COPYING`
   state replayed).

An image flashed over SWD gets a synthetic header at the first OTA update, so
rollback works from the very first update.

**v1 limits**: integrity relies on a CRC only (no signature), and the upload is
protected only if a web password is set. Ed25519 signatures must be added before
any public release of images.

## Home Assistant (MQTT Discovery)

Identifier: `wirenode-xxxxxx` (last 3 bytes of the MAC address). Default broker:
`homeassistant.local:1883`. Retained messages on
`homeassistant/<component>/wirenode-xxxxxx/<object>/config`:

| Entity | Component | State / command |
|---|---|---|
| Input 1-4 | `binary_sensor` | `<id>/input/N` ON/OFF |
| Counter 1-4 | `sensor` (total_increasing) | `<id>/counter/N` |
| Output 1-2 | `switch` | `<id>/output/N`, command `<id>/output/N/set` |
| Uptime | `sensor` (diagnostic) | `<id>/uptime` |
| Restart | `button` | `<id>/restart` |

Availability: `<id>/status` online/offline (LWT). Everything is published again
when Home Assistant sends `online` on `homeassistant/status`.

## Web page

`http://wirenode-xxxxxx.local/` (announced over mDNS as `_http._tcp`): status,
outputs, network (DHCP or static IP), MQTT, password, update, reboot. API:
`GET /status.json`, `POST /config`, `/output`, `/update`, `/reboot`. POST
requests need `Authorization: Basic admin:<password>` if a password is set.

## Button

- short press (< 2 s): reboot;
- long press (≥ 5 s, the status LED blinks fast, release to confirm): back to
  DHCP, default hostname, web password cleared. MQTT settings are kept.

## Build

```sh
sudo apt install gcc-riscv64-unknown-elf picolibc-riscv64-unknown-elf cmake ninja-build
cmake -S firmware -B firmware/build -G Ninja   # runs fetch_deps.sh if needed
cmake --build firmware/build
```

Output in `firmware/build/`: `wirenode-factory.bin` (bootloader + application,
flash at 0x0 over SWD with a WCH-LinkE), `wirenode-app.wnimg` (OTA),
`.elf/.hex/.map`. CI (`.github/workflows/firmware.yml`) builds on every push and
publishes these files as artifacts.

Other board or pinout: `-DWIRENODE_BOARD=<name>` → `board/pins_<name>.h`.

## Status

"Done" means written and compiling. Nothing has run on WireNode hardware yet.

| Function | Status |
|---|---|
| Startup, clocks, tick, watchdog, UART console | done |
| 10/100 MAC/PHY driver (polling, chained DMA) | done, **to be validated on the board** |
| DHCP / static IP, DNS, mDNS, SNTP | done |
| MAC address from 24AA02E48 (fallback: local address derived from the UID) | done |
| Persistent configuration (SPI flash, A/B) | done |
| MQTT + Discovery, output commands, restart | done |
| Web page + API | done |
| OTA + bootloader + rollback | done, **to be validated on the board** |
| Short/long button press | done |
| Inputs: debounce + counting by 1 ms polling | temporary (move to EXTI/timer and save the counters) |
| Modbus RTU master | stub (UART, DE, CRC16) |
| 1-Wire | stub (reset/presence) |
| USB-C console (CDC) | to do (console on UART for now) |

## To check on the first prototype

- Ethernet link with several switches: the WCH driver adds P/N polarity
  inversion logic (`WCHNET_AccelerateLink`) that is not reproduced here.
- W25Q16 erase time during an upload (blocking, watchdog is fed).
- SRAM_CODE_MODE user option bytes really set to 256K/64K.
- MDC divider /62 (CR = 001): missing from the SDK, Synopsys encoding to be
  confirmed in the reference manual.
- I2C1 with PCLK1 = 72 MHz: the SDK caps the FREQ field at 60 MHz. Check the
  reference manual, otherwise set APB1 to /4 (36 MHz).
