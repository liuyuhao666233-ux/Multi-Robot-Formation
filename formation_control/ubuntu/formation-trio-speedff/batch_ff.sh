#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
for shape in horizontal triangle; do
 if [ "$shape" = horizontal ]; then dx=0; else dx=-1.5; fi
 for mode in fixed ff; do
  if [ "$mode" = ff ]; then export SPEED_FF=1; else export SPEED_FF=0; fi
  export DX=$dx
  python3 spawn.py "$dx"
  echo start "$shape $mode"
  timeout -k 6 165 bash run.sh
  out=$(cat current); echo "$dx,$shape,$mode" > "$out/meta.csv"; echo "$out"
 done
done
echo DONE
