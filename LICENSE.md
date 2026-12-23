# Licenses

Copyright 2026 rmingon and the WireNode contributors.

WireNode uses one license for each kind of work:

| Part | Files | License |
|---|---|---|
| Hardware | everything in [`hardware/`](hardware), except Markdown files | [CERN-OHL-S-2.0](hardware/LICENSE) (strongly reciprocal) |
| Firmware | everything in [`firmware/`](firmware) and [`.github/`](.github), except Markdown files | [Apache-2.0](firmware/LICENSE) |
| Documentation | Markdown files in the whole repository, and everything in [`docs/`](docs) | [CC BY-SA 4.0](docs/LICENSE) |

This summary is a guide. The license texts are what counts.

## Hardware notice

This source describes Open Hardware and is licensed under the CERN-OHL-S v2.

You may redistribute and modify this source and make products using it under the terms of the CERN-OHL-S v2 (https://ohwr.org/cern_ohl_s_v2.txt).

This source is distributed WITHOUT ANY EXPRESS OR IMPLIED WARRANTY, INCLUDING OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE. Please see the CERN-OHL-S v2 for applicable conditions.

Source location: https://github.com/rmingon/WireNode

As per CERN-OHL-S v2 section 4, should you produce hardware based on this source, you must where practicable maintain the Source Location visible on the external case of the product and on any other products you make using this source.

## Third-party material

The licenses above cover the WireNode work only. These items keep their own terms:

| Item | Where | Terms |
|---|---|---|
| KiCad symbols and standard footprints | copied into `hardware/kicad/lib`, the schematics and the boards | [CC BY-SA 4.0 with the KiCad libraries exception](https://www.kicad.org/libraries/license/) |
| Pad layouts of the LPJD1155BDNL and Hanxia USB-C footprints | `hardware/kicad/lib/WireNode.pretty` | based on the LCSC / EasyEDA library |
| Firmware dependencies | downloaded at build time, not stored here | see [`firmware/NOTICE`](firmware/NOTICE) |

## Name

These licenses do not give permission to use the WireNode name for modified products.
