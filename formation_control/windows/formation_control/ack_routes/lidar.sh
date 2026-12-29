#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
export DISPLAY=:0 XAUTHORITY=/run/user/1000/gdm/Xauthority LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=3 MODE=lidar
source /opt/ros/humble/setup.bash
exec 9>.lock
flock -w 8 9 || exit 1
export ROS_DOMAIN_ID=$((90 + $$ % 10)) IGN_PARTITION=convoy_$$
ign sdf -k radar.sdf
out=$(mktemp -d run.XXXXXX)
echo "$out"; echo "${ROUTE:-corner}" > "$out/route"; echo "${MODE:-history}" > "$out/mode"
pids=()
trap 'for p in "${pids[@]}"; do kill "$p" 2>/dev/null || true; done' EXIT
ign gazebo -s -r radar.sdf >"$out/server.log" 2>&1 & pids+=($!)
args=()
for i in 1 2 3;do args+=("/car$i/imu@sensor_msgs/msg/Imu[ignition.msgs.IMU" "/car$i/cmd_vel@geometry_msgs/msg/Twist]ignition.msgs.Twist" "/car$i/odom@nav_msgs/msg/Odometry[ignition.msgs.Odometry");done
for i in 2 3; do args+=("/car$i/scan@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan"); done
/opt/ros/humble/lib/ros_gz_bridge/parameter_bridge "${args[@]}" >"$out/bridge.log" 2>&1 & pids+=($!)
if [[ $1 == --gui ]];then ign gazebo -g & pids+=($!);fi
sleep 1
sleep 2
python3 truth.py "$out/truth.csv" >"$out/truth.log" 2>&1 & pids+=($!)
sleep 1
for i in 1 2 3;do python3 radar.py "$i" "$out" >"$out/$i.csv" & pids+=($!);done
for i in 1 2 3;do wait -n || exit 1; done
