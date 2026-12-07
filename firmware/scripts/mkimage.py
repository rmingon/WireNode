#!/usr/bin/env python3
"""Génère l'image OTA (.wnimg) et l'image usine (bootloader + application).

.wnimg   = en-tête 64 octets (common/image.h) + wirenode-app.bin
factory  = wirenode-boot.bin complété à 0xFF jusqu'à APP_OFFSET + wirenode-app.bin
           (à flasher en 0x00000000 via WCH-LinkUtility / wlink / minichlink)
"""
import argparse
import struct
import sys
import zlib

IMAGE_MAGIC = 0x474D4E57
HDR_VERSION = 1
HW_ID = 0x0001
APP_OFFSET = 0x4000
APP_MAX = 240 * 1024
BOOT_MAX = 16 * 1024


def header(app: bytes, version: str) -> bytes:
    v = version.encode()[:23].ljust(24, b"\0")
    body = struct.pack("<IHHIII24s16s", IMAGE_MAGIC, HDR_VERSION, HW_ID, len(app),
                       zlib.crc32(app) & 0xFFFFFFFF, APP_OFFSET, v, b"\0" * 16)
    assert len(body) == 60
    return body + struct.pack("<I", zlib.crc32(body) & 0xFFFFFFFF)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", required=True)
    ap.add_argument("--boot", required=True)
    ap.add_argument("--version", required=True)
    ap.add_argument("--ota", required=True)
    ap.add_argument("--factory", required=True)
    a = ap.parse_args()

    app = open(a.app, "rb").read()
    boot = open(a.boot, "rb").read()
    if len(app) > APP_MAX:
        sys.exit(f"application trop grosse : {len(app)} > {APP_MAX}")
    if len(boot) > BOOT_MAX:
        sys.exit(f"bootloader trop gros : {len(boot)} > {BOOT_MAX}")

    with open(a.ota, "wb") as f:
        f.write(header(app, a.version) + app)
    with open(a.factory, "wb") as f:
        f.write(boot.ljust(APP_OFFSET, b"\xff") + app)
    print(f"app {len(app)} o ({100 * len(app) // APP_MAX} %), boot {len(boot)} o "
          f"({100 * len(boot) // BOOT_MAX} %), version {a.version}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
