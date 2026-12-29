#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
export DISPLAY=:0 XAUTHORITY=/run/user/1000/gdm/Xauthority LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=3 MODE=joint
source /opt/ros/humble/setup.bash
exec 9>.lock
flock -w 8 9 || exit 1
export ROS_DOMAIN_ID=$((90 + $$ % 10)) IGN_PARTITION=convoy_$$
scene=radar.sdf
if [ "${CENTER:-0}" = 1 ];then
 export LASER_X=.15
 scene=center.sdf
fi
ign sdf -k "$scene"
out=$(mktemp -d run.XXXXXX)
echo "$out"; echo "${ROUTE:-straight}" > "$out/route"; echo straight > "$out/mode"
echo "$DELAY $H $D" > "$out/config"
pids=()
cleanup(){
 for p in "${pids[@]}"; do kill "$p" 2>/dev/null || true; done
 sleep 2
 for p in "${pids[@]}"; do if [ "$(readlink /proc/$p/cwd)" = "$PWD" ] && [ "$(ps -p "$p" -o ppid= | xargs)" = "$$" ];then kill -KILL "$p" 2>/dev/null || true; fi; done
 wait || true
}
trap cleanup EXIT
echo "$scene" > "$out/scene"
ign gazebo -s -r "$scene" >"$out/server.log" 2>&1 & pids+=($!)
args=()
for i in 1 2 3;do args+=("/car$i/imu@sensor_msgs/msg/Imu[ignition.msgs.IMU" "/car$i/cmd_vel@geometry_msgs/msg/Twist]ignition.msgs.Twist" "/car$i/odom@nav_msgs/msg/Odometry[ignition.msgs.Odometry");done
for i in 2 3; do args+=("/car$i/scan@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan"); done
/opt/ros/humble/lib/ros_gz_bridge/parameter_bridge "${args[@]}" >"$out/bridge.log" 2>&1 & pids+=($!)
if [[ $1 == --gui ]];then ign gazebo -g & pids+=($!);fi
sleep 1
sleep 2
python3 truth.py "$out/truth.csv" >"$out/truth.log" 2>&1 & pids+=($!)
sleep 1
for i in 1 2 3;do python3 node10.py "$i" "$out" >"$out/$i.csv" 2>"$out/$i.log" & pids+=($!);done
for i in 1 2 3;do wait -n || exit 1; done
