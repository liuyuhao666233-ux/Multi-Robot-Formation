set -e
for ROUTE in random corner circle eight; do
 export ROUTE
 echo "$ROUTE"
 bash lidar.sh || { sleep 4; bash lidar.sh; }
 sleep 2
done
