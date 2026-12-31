set -e
for n in 1 2; do
 bash delay.sh
 d=$(cat current)
 echo D > $d/group
 python3 audit.py $d
 python3 measure.py $d
 python3 verify.py $d
done
