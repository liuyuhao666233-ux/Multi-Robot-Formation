# 五车连续转弯复核 · 2026-12-29

宿舍端 Codex 在 import/gazebo-baseline 分支归档，基于 27ed0b3。历史实验于 2026-12-28 执行，原运行目录没有提供对应 Git 提交。当前提交保存的是运行目录快照，包括后续超时修复。未把修复前日志当成修复后重跑结果。

## 环境与命令

Ubuntu 22.04，ROS 2 Humble，Ignition Gazebo 6.18.0，Python 3.10，rclpy 3.3.22，ros_gz_bridge 0.244.26。直接使用 Python、Bash 和预装桥接器。SDF 只设置实时因子 1，未指定物理步长。固定转向序列，无显式随机种子。模型初始 x 为 0、−1.5、−3、−4.5、−6 m，y 和航向均为零，前轮转向、后轮驱动。启动前确认桌面会话和显示配置。

在仓库根目录执行以下命令，可用日志复核，无需启动 Gazebo。使用临时副本，避免覆盖原表。

```bash
set -e
cd formation_control/ubuntu/pad12
work=$(mktemp -d)
for id in run.Er6EKv run.yk1OHq; do
  cp -r "$id" "$work/"
  python3 analyze.py "$work/$id"
  cmp "$id/score.csv" "$work/$id/score.csv"
done
```

新仿真请另建目录复制 pad12 内容，在新副本运行 `bash trial.sh`，结束后运行 `python3 analyze.py "$(cat current)"`。trial.py 的记录长度以实际脚本为准。交互版使用 run.sh。不要在同一目录并行运行。传感器、仿真进度和调度有波动，新仿真不要求逐字节一致。

## 接口和评分

每车 /carN/odom 为 nav_msgs/Odometry，/carN/imu 为 sensor_msgs/Imu，/carN/cmd_vel 为 geometry_msgs/Twist。跟随车接收本车 /carN/scan 的 sensor_msgs/LaserScan 和直接前车 /carM/speed 的 std_msgs/Float64。IMU 50 Hz，扫描 15 Hz，控制约 20 Hz。前车速度随回调发布，不能把控制频率当作消息频率。横向跟踪在各车局部里程计系完成，无需统一 TF 树。时间依据传感器仿真戳、就绪文件约定的起点及保护用单调时钟。truth.py 只读 /world/convoy/dynamic_pose/info。

历史两次均为相同四转序列，区别是记录 30 和 36 秒。第 4 至 16 秒用领车约 5.91 m 轨迹评分。尾车最大偏差分别为 31.582、32.265 cm。最小两车模型位置间距约 1.500、1.499 m。未独立记录碰撞次数，无预先注册的收敛门限与保持时间。第一次结束尾车仍约 0.054 m/s，第二次约 0.00082 m/s。单次保护停机案例见 run.J7XdDA/3.log。详细指标见交接文档。

本次对两份原始日志运行上述复算，两份评分表均逐字节匹配。36 秒评分表 SHA-256 为 a3a10e19b885f42b28b2f3f030c230de7a2378d0b8cd26be55f84e807edd9e8d。全部日志校验见 formation_control/SHA256SUMS。下一步由笔记本独立复核横向偏差定义和数据，再决定是否合并。
