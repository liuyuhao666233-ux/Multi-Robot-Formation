set -e
for n in 1 2; do
 bash smooth.sh
 d=$(cat current)
 echo S > $d/group
 python3 audit.py $d
 python3 measure.py $d
 python3 verify.py $d
done
