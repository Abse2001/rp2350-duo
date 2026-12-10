#!/usr/bin/env bash
# Copy the two finished boards into this panel package unchanged (no re-route, no edits):
# index.tsx, sheets/, imports/, lib/ and board-data/ (saved copper, vias, pours, silkscreen).
set -euo pipefail
cd "$(dirname "$0")/.."
for pair in "s3:../pcb-rp2354b-s3" "antenna:../pcb-antenna"; do
  dst=${pair%%:*}; src=${pair#*:}
  rm -rf "$dst"; mkdir -p "$dst"
  cp -r "$src/index.tsx" "$src/sheets" "$src/imports" "$src/lib" "$src/board-data" "$dst/"
  echo "$dst <- $src ($(cd "$src" && git log -1 --format=%h -- .))"
done
# Board centres in the 1 x 2 grid: (55 mm board + 3 mm gap) / 2 = 29 mm either side of the panel centre.
python3 tools/shift_pours.py s3/board-data -29
python3 tools/shift_pours.py antenna/board-data 29
