set -e
for h in "$@";do
 echo start $h
 if RATE=$h HZ=200 bash trial.sh; then
 r=$(cat current)
 echo 200 > $r/hz; echo $h > $r/rate
 python3 analyze.py $r
 else echo failed $h; continue; fi
done
echo done
