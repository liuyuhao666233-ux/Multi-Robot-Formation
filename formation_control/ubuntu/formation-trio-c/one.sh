set -e
bash run.sh
d=$(cat current)
echo C > $d/group
python3 audit.py $d
python3 verify.py $d
cat $d/events.csv
