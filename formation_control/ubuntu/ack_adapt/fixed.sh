set -e
for MODE in fixed47;do
 for ROUTE in corner random circle eight;do
 export MODE ROUTE
 echo "$MODE $ROUTE"
 bash run.sh || { sleep 3; bash run.sh; }
 sleep 1
 done
done
