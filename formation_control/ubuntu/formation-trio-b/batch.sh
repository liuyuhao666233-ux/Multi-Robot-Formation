set -e
bash compile.sh
for group in "$@"; do
 echo start $group
 GROUP=$group bash run.sh
 d=$(cat current)
 echo $group > $d/group
 python3 audit.py $d
done
echo done
