set -e
for h in "$@";do
 echo start $h
 if HZ=$h bash trial.sh; then
 r=$(cat current)
 echo $h > $r/hz
 python3 analyze.py $r
 else echo failed $h; continue; fi
done
echo done
