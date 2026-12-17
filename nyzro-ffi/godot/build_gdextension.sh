#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GODOT_CPP_DIR="${1:-}"
BUILD_DIR="${2:-build-gdext}"
if [ -z "$GODOT_CPP_DIR" ]; then
  echo "Usage: $0 <path-to-godot-cpp> [build-dir]" >&2
  exit 1
fi
cmake -S "$SCRIPT_DIR" -B "$BUILD_DIR" -DCMAKE_BUILD_TYPE=Release -DGODOT_CPP_DIR="$GODOT_CPP_DIR" -DNyzroSDK_DIR="$SCRIPT_DIR/../cmake"
cmake --build "$BUILD_DIR" --config Release -j"$(nproc 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 4)"
echo "Built Nyzro Godot 4 GDExtension into $BUILD_DIR"
