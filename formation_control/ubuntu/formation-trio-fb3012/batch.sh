#!/bin/bash
set -e
for mode in "$@"; do
 case "$mode" in ff) cp drive_ff.py drive.py;; equal) cp drive_equal.py drive.py;; esac
 export DX=-1.5
 python3 spawn.py "$DX"
 timeout -k 6 165 bash run.sh
 out=$(cat current); echo "$DX" > "$out/dx"; echo "$mode" > "$out/mode"; echo "$out"
done
