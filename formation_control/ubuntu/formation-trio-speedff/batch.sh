set -e
for DX in "$@";do
 export DX
 python3 spawn.py "$DX"
 echo start "$DX"
 timeout -k 6 165 bash run.sh
 out=$(cat current)
 echo "$DX" > "$out/dx"
 echo "$out"
done
echo done
