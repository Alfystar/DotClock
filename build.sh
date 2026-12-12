#!/usr/bin/env bash
# Build (and optionally upload) a DOTKLOK sketch with the arduino-cli bundled in Arduino IDE 2.
#   ./build.sh v2              compile dotklok_v2
#   ./build.sh 1.5             compile dotklok_v1_5_1 (uses ./libraries)
#   ./build.sh v2 upload PORT  compile and upload, e.g. ./build.sh v2 upload /dev/ttyUSB0
# FQBN can be overridden: FQBN=arduino:avr:nano:cpu=atmega328old ./build.sh v2
set -euo pipefail
cd "$(dirname "$0")"

CLI="${ARDUINO_CLI:-$(command -v arduino-cli || echo /opt/arduino-ide/resources/app/lib/backend/resources/arduino-cli)}"
FQBN="${FQBN:-arduino:avr:nano:cpu=atmega328}"
CFG=(--config-dir "$HOME/.arduino15")

case "${1:-v2}" in
  v2)  SKETCH=dotklok_v2;      LIBS=() ;;
  1.5) SKETCH=dotklok_v1_5_1; LIBS=(--libraries libraries) ;;
  *)   echo "usage: $0 {v2|1.5} [upload PORT]" >&2; exit 1 ;;
esac

BUILD="build/$SKETCH"
"$CLI" compile "${CFG[@]}" -b "$FQBN" "${LIBS[@]}" --build-path "$BUILD" --warnings default "$SKETCH"

if [[ "${2:-}" == upload ]]; then
  PORT="${3:?serve la porta, es. /dev/ttyUSB0}"
  "$CLI" upload "${CFG[@]}" -b "$FQBN" -p "$PORT" --input-dir "$BUILD" "$SKETCH"
fi
