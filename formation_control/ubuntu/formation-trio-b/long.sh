set -e
while ! grep -qx done batch.log; do sleep 2; done
for g in A B B A; do
 echo start L$g
 GROUP=$g bash follow.sh
 d=$(cat current)
 echo L$g > $d/group
 python3 pathscore.py $d
done
echo done
