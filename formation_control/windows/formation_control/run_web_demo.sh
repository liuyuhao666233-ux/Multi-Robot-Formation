#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")"
source /opt/ros/humble/setup.bash
export ROS_DOMAIN_ID=74 IGN_PARTITION=formation_lidar_74 LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=3
export DISPLAY="${DISPLAY:-:0}" XAUTHORITY="${XAUTHORITY:-/run/user/1000/gdm/Xauthority}"
unset __EGL_VENDOR_LIBRARY_FILENAMES
exec 9>.run.lock
flock -n 9 || { echo "Formation demo already running"; exit 1; }
python3 make_world_v3.py
python3 make_world_lidar.py
python3 make_world_grid.py
ign sdf -k formation_grid.sdf
run=$(mktemp -d "$PWD/web.XXXXXX")
echo "$run" > "latest_web_${FORMATION_SCENE:-multi}"
echo "Run: $run"
server= bridge= truth= gui=
cleanup(){ for p in "$gui" "$truth" "$bridge" "$server"; do [ -z "$p" ] || kill "$p" 2>/dev/null || true; done; wait "$gui" "$truth" "$bridge" "$server" 2>/dev/null || true; }
trap cleanup EXIT
trap 'exit 130' INT TERM
ign gazebo -s -r -v 3 "$PWD/formation_grid.sdf" >"$run/server.log" 2>&1 & server=$!
args=()
for i in 1 2 3; do args+=("/car$i/cmd_vel@geometry_msgs/msg/Twist]ignition.msgs.Twist" "/car$i/odom@nav_msgs/msg/Odometry[ignition.msgs.Odometry" "/car$i/imu@sensor_msgs/msg/Imu[ignition.msgs.IMU" "/car$i/fix@sensor_msgs/msg/NavSatFix[ignition.msgs.NavSat" "/car$i/scan@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan"); done
/opt/ros/humble/lib/ros_gz_bridge/parameter_bridge "${args[@]}" >"$run/bridge.log" 2>&1 & bridge=$!
if [ "${1:-}" = "--gui" ]; then ign gazebo -g -v 3 >"$run/gui.log" 2>&1 & gui=$!; fi
sleep 4
python3 truth_logger_v2.py "$run/truth.csv" >"$run/truth.log" 2>&1 & truth=$!
python3 formation_node_web.py --scene "${FORMATION_SCENE:-multi}" --log "$run/formation.csv" >"$run/controller.log" 2>&1
