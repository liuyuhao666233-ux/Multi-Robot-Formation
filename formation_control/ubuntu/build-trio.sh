#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")"
for src in formation-trio-a1 formation-trio-velocity; do
  (cd "$src" && bash compile.sh)
done
while IFS= read -r -d '' f; do
  d=$(dirname "$f")
  case "$d" in
    formation-trio-a1|formation-trio-velocity) continue ;;
    formation-trio-b|formation-trio-c) src=formation-trio-a1 ;;
    *) src=formation-trio-velocity ;;
  esac
  cp "$src/libRecorder.so" "$d/libRecorder.so"
done < <(find formation-trio-* trio-* -name run.sh -print0)
