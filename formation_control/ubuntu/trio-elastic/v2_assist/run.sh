#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source /opt/ros/humble/setup.bash
export ROS_DOMAIN_ID=102 ROS_LOCALHOST_ONLY=1 IGN_PARTITION=trio_$$
export DISPLAY=${DISPLAY:-:0} XAUTHORITY=${XAUTHORITY:-/run/user/$(id -u)/gdm/Xauthority} LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=3
export IGN_GAZEBO_SYSTEM_PLUGIN_PATH=$PWD POSEHZ=100
out=$(mktemp -d run.XXXXXX)
echo "$out" > current
export POSEFILE=$PWD/$out/truth.csv
ign sdf -k trio.sdf
ign gazebo -s -r trio.sdf >"$out/server.log" 2>&1 & sim=$!
trap 'kill "$sim" ${bridge:+"$bridge"} 2>/dev/null || true; wait || true' EXIT
args=("/car1/scan@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan" "/car2/scan@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan" "/car3/scan@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan")
for i in 1 2 3; do args+=("/car$i/imu@sensor_msgs/msg/Imu[ignition.msgs.IMU" "/car$i/cmd_vel@geometry_msgs/msg/Twist]ignition.msgs.Twist" "/car$i/odom@nav_msgs/msg/Odometry[ignition.msgs.Odometry");done
/opt/ros/humble/lib/ros_gz_bridge/parameter_bridge "${args[@]}" >"$out/bridge.log" 2>&1 & bridge=$!
python3 drive.py "$out"
