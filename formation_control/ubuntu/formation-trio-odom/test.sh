set -e
for mode in "$@"; do
 export FRONT=0
 if [ "$mode" = front ];then export FRONT=1;fi
 case "$mode" in stock|front) ;; *) exit 2;; esac
 echo start $mode
 timeout -k 8 180 bash run.sh
 d=$(cat current)
 echo "$mode" > $d/group
 python3 measure.py $d
done
