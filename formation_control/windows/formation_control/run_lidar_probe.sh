#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")"
source /opt/ros/humble/setup.bash
export ROS_DOMAIN_ID=74 IGN_PARTITION=formation_lidar_74 LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=3
export DISPLAY="${DISPLAY:-:0}" XAUTHORITY="${XAUTHORITY:-/run/user/1000/gdm/Xauthority}"
unset __EGL_VENDOR_LIBRARY_FILENAMES
exec 9>.run.lock
flock -n 9 || { echo "Formation demo already running"; exit 1; }
python3 make_world_lidar.py
ign sdf -k formation_lidar.sdf
run=$(mktemp -d "$PWD/lidar.XXXXXX")
echo "$run" > latest_lidar
echo "Run: $run"
server= bridge=
cleanup(){ for p in "$bridge" "$server"; do [ -z "$p" ] || kill "$p" 2>/dev/null || true; done; wait "$bridge" "$server" 2>/dev/null || true; }
trap cleanup EXIT
trap 'exit 130' INT TERM
ign gazebo -s -r -v 3 "$PWD/formation_lidar.sdf" >"$run/server.log" 2>&1 & server=$!
args=()
for i in 1 2 3; do args+=("/car$i/scan@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan"); done
/opt/ros/humble/lib/ros_gz_bridge/parameter_bridge "${args[@]}" >"$run/bridge.log" 2>&1 & bridge=$!
python3 lidar_probe.py --log "$run/scan.csv" | tee "$run/probe.log"
