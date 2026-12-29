set -e
for MODE in history imu;do
 for ROUTE in corner circle eight random;do
 export MODE ROUTE
 echo "$MODE $ROUTE"
 bash run.sh || { sleep 3; bash run.sh; }
 sleep 1
 done
done
