#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
export DISPLAY=:0 XAUTHORITY=/run/user/1000/gdm/Xauthority LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=3 MODE=joint
source /opt/ros/humble/setup.bash
export H=.27 D=1.5 DELAY=0 ROS_LOCALHOST_ONLY=1
exec 9>.lock
flock -w 4 9 || exit 1
export ROS_DOMAIN_ID=$((100 + $$ % 10)) IGN_PARTITION=convoy_$$
export UDP_BASE=$((24000 + ($$ % 1000)*10))
scene=radar.sdf
if [ "${CENTER:-0}" = 1 ];then
 export LASER_X=.15
 scene=center.sdf
fi
sed "s/200<\/odom_publish_frequency>/$HZ<\/odom_publish_frequency>/g" template.sdf > radar.sdf
ign sdf -k "$scene"
out=$(mktemp -d run.XXXXXX)
echo "$out"
echo "$out" > current
echo $$ > "$out/pid"
pids=()
cleanup(){
 for p in "${pids[@]}"; do kill "$p" 2>/dev/null || true; done
 sleep 2
 for p in "${pids[@]}"; do if [ "$(readlink /proc/$p/cwd)" = "$PWD" ] && [ "$(ps -p "$p" -o ppid= | xargs)" = "$$" ];then kill -KILL "$p" 2>/dev/null || true; fi; done
 wait || true
}
trap cleanup EXIT
trap "exit 0" HUP INT TERM
echo "$scene" > "$out/scene"
export IGN_GAZEBO_SYSTEM_PLUGIN_PATH=$PWD POSEFILE=$PWD/$out/truth.csv POSEHZ=$RATE
ign gazebo -s -r "$scene" >"$out/server.log" 2>&1 & pids+=($!)
args=()
for i in 1 2 3 4 5;do args+=("/car$i/imu@sensor_msgs/msg/Imu[ignition.msgs.IMU" "/car$i/cmd_vel@geometry_msgs/msg/Twist]ignition.msgs.Twist" "/car$i/odom@nav_msgs/msg/Odometry[ignition.msgs.Odometry");done
for i in 2 3 4 5; do args+=("/car$i/scan@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan"); done
/opt/ros/humble/lib/ros_gz_bridge/parameter_bridge "${args[@]}" >"$out/bridge.log" 2>&1 & pids+=($!)
if [[ $1 == --gui ]];then ign gazebo -g & pids+=($!);fi
sleep 3
for i in 1 2 3 4 5;do python3 trial.py "$i" "$out" >"$out/$i.csv" 2>"$out/$i.log" & pids+=($!);done
for i in 1 2 3 4 5; do wait -n; done
