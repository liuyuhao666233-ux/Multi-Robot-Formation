set -e
for MODE in joint;do
 for ROUTE in random corner circle eight;do
 export MODE ROUTE
 echo "$MODE $ROUTE"
 bash run.sh || { sleep 3; bash run.sh; }
 sleep 1
 done
done
