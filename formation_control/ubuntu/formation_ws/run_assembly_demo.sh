#!/usr/bin/env bash
# Isolated ROS/Gazebo project. Does not stop or modify old simulations.
set -eo pipefail
cd "$(dirname "$0")"
source /opt/ros/humble/setup.bash
export ROS_DOMAIN_ID=73
export IGN_PARTITION=formation_demo_73
export LIBGL_ALWAYS_SOFTWARE=1
export __EGL_VENDOR_LIBRARY_FILENAMES=/dev/null
export LP_NUM_THREADS=3
if [ -f "$HOME/sim_ws/fastdds_udp_only.xml" ]; then
  export FASTRTPS_DEFAULT_PROFILES_FILE="$HOME/sim_ws/fastdds_udp_only.xml"
fi
exec 9>.run.lock
flock -n 9 || { echo "Formation demo already running"; exit 1; }
python3 make_world_assembly.py
run=$(mktemp -d "$PWD/run.XXXXXX")
printf '%s\n' "$run" > "latest_assembly_${FORMATION_SEED:-1}"
echo "Run: $run"
server= bridge= gui= truth=
cleanup(){ for p in "$truth" "$bridge" "$server"; do [ -z "$p" ] || kill "$p" 2>/dev/null || true; done; wait "$truth" "$bridge" "$server" 2>/dev/null || true; }
trap cleanup EXIT
trap 'exit 130' INT TERM
ign gazebo -s -r "$PWD/formation_assembly.sdf" >"$run/server.log" 2>&1 & server=$!
args=()
for i in 1 2 3; do
  args+=("/car$i/cmd_vel@geometry_msgs/msg/Twist]ignition.msgs.Twist" "/car$i/odom@nav_msgs/msg/Odometry[ignition.msgs.Odometry" "/car$i/imu@sensor_msgs/msg/Imu[ignition.msgs.IMU" "/car$i/fix@sensor_msgs/msg/NavSatFix[ignition.msgs.NavSat")
done
/opt/ros/humble/lib/ros_gz_bridge/parameter_bridge "${args[@]}" >"$run/bridge.log" 2>&1 & bridge=$!
if [ "${1:-}" = "--gui" ]; then
  export DISPLAY="${DISPLAY:-:0}"
  export XAUTHORITY="${XAUTHORITY:-/run/user/1000/gdm/Xauthority}"
  ign gazebo -g >"$run/gui.log" 2>&1 & gui=$!
  # Server and client remain separate; GUI is terminated with the demo.
  trap 'if [ -n "$gui" ]; then kill "$gui" 2>/dev/null || true; fi; cleanup' EXIT
fi
sleep 4
python3 truth_logger_v2.py "$run/truth.csv" >"$run/truth.log" 2>&1 & truth=$!
python3 formation_node_assembly.py --log "$run/formation.csv" >"$run/controller.log" 2>&1
