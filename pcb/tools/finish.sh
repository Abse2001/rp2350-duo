#!/usr/bin/env bash
# Router output -> routed circuit.json -> checks -> fabrication files.
# Usage: tools/finish.sh route/maze_outX.txt [fanout_paths] [srj_fan]
set -euo pipefail
cd "$(dirname "$0")/.."
MAZE=${1:?maze output}
FAN=${2:-route/fanout_paths_v9.json}
SRJ=${3:-route/srj_fan_v9.json}
mkdir -p out fab
SRJ="$SRJ" python3 tools/maze_post.py "$MAZE" route/out_maze.json
OUTER_GND=1 bun tools/inject.ts "${PLACED:-route/placed2.json}" "$FAN" route/out_maze.json "$SRJ" out/raw.circuit.json
python3 tools/prune_pours.py out/raw.circuit.json out/routed.circuit.json
echo "== geometric verification"
python3 tools/verify.py out/routed.circuit.json --json out/verify.json | tee out/verify.txt
echo "== tscircuit checks"
timeout 900 bun tools/drc.ts out/routed.circuit.json out/drc.json | tee out/drc.txt
echo "== tsci check shorts"
timeout 600 npx tsci check shorts out/routed.circuit.json 2>&1 | tail -n 20 | tee out/shorts.txt || true
echo "== export"
rm -f fab/gerbers.zip
timeout 600 npx tsci export out/routed.circuit.json -f gerbers -o "$PWD/fab/gerbers.zip" 2>&1 | tail -n 3
python3 tools/jlc_fab.py out/routed.circuit.json fab/
bun tools/snap.ts out/routed.circuit.json out/routed.svg
ls -la fab
