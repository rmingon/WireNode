#!/usr/bin/env bash
# Récupère les dépendances externes du firmware, à des révisions figées.
#  - SDK WCH CH32V30x/V317 (périphériques StdPeriph + core) : openwch/ch32v307
#  - lwIP 2.2.1
# Les sources ne sont pas copiées dans le dépôt : la licence des fichiers WCH
# (« used for microcontroller manufactured by WCH ») n'est pas une licence OSI.
set -euo pipefail

HERE="$(cd "$(dirname "$0")/.." && pwd)"
DEPS="${DEPS_DIR:-$HERE/deps}"

WCH_REPO="https://github.com/openwch/ch32v307.git"
WCH_REV="8b3699d9e4eafc3102e382b74266a1165a2bb584"   # 2026-10-19
LWIP_REPO="https://github.com/lwip-tcpip/lwip.git"
LWIP_REV="STABLE-2_2_1_RELEASE"

mkdir -p "$DEPS"

fetch_wch() {
  local dst="$DEPS/wch-ch32v30x"
  if [ -f "$dst/.rev" ] && [ "$(cat "$dst/.rev")" = "$WCH_REV" ]; then
    echo "SDK WCH déjà présent ($WCH_REV)"; return
  fi
  rm -rf "$dst" "$DEPS/.wch-tmp"
  git init -q "$DEPS/.wch-tmp"
  git -C "$DEPS/.wch-tmp" remote add origin "$WCH_REPO"
  git -C "$DEPS/.wch-tmp" config core.sparseCheckout true
  cat > "$DEPS/.wch-tmp/.git/info/sparse-checkout" <<SP
/EVT/EXAM/SRC/Core/
/EVT/EXAM/SRC/Peripheral/
/EVT/EXAM/ETH/MAC_RAW/User/system_ch32v30x.c
/EVT/EXAM/ETH/MAC_RAW/User/system_ch32v30x.h
SP
  git -C "$DEPS/.wch-tmp" fetch -q --depth 1 --filter=blob:none origin "$WCH_REV"
  git -C "$DEPS/.wch-tmp" checkout -q FETCH_HEAD
  mkdir -p "$dst/system"
  cp -r "$DEPS/.wch-tmp/EVT/EXAM/SRC/Core" "$DEPS/.wch-tmp/EVT/EXAM/SRC/Peripheral" "$dst/"
  # system_ch32v30x.c de l'exemple Ethernet : HSE 8 MHz -> SYSCLK 96 MHz
  # (MDC = HCLK/42 = 2,3 MHz < 2,5 MHz ; à 144 MHz il faudrait un autre diviseur)
  cp "$DEPS/.wch-tmp/EVT/EXAM/ETH/MAC_RAW/User/system_ch32v30x."[ch] "$dst/system/"
  rm -rf "$DEPS/.wch-tmp"
  echo "$WCH_REV" > "$dst/.rev"
  echo "SDK WCH récupéré ($WCH_REV)"
}

fetch_lwip() {
  local dst="$DEPS/lwip"
  if [ -f "$dst/.rev" ] && [ "$(cat "$dst/.rev")" = "$LWIP_REV" ]; then
    echo "lwIP déjà présent ($LWIP_REV)"; return
  fi
  rm -rf "$dst"
  git -c advice.detachedHead=false clone -q --depth 1 --branch "$LWIP_REV" "$LWIP_REPO" "$dst"
  rm -rf "$dst/.git"
  echo "$LWIP_REV" > "$dst/.rev"
  echo "lwIP récupéré ($LWIP_REV)"
}

fetch_wch
fetch_lwip
