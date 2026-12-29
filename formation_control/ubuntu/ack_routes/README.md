# 阿克曼三车多路线实验
Ubuntu 22.04 + Fortress + ROS 2 Humble，目录 ~/ack_routes。旧工程保留。先运行 python3 world.py 和 python3 lidar_world.py 生成场景（已经生成的可跳过）。关闭其他本项目实验后，在该目录内任选一行执行。

    ROUTE=corner MODE=history bash run.sh --gui
    ROUTE=eight MODE=imu bash run.sh --gui
    ROUTE=corner bash lidar.sh --gui

去掉 --gui 为后台物理仿真。corner 是交替左右的 3 个圆角直角弯。circle 是单圈。eight 是左、右相切双环，非严格交叉双纽线。random 是种子 37 的 8 段随机转向，每段 3 秒。路线以分段航向参考及角速度前馈控制，存在过冲和闭环位置误差。取消了旧 S 弯专用的 Y=2.75 m 车道和 2.5 cm 补偿，末段沿最终参考航向延伸，不要求车头统一向东。速度目标 0.65 m/s，初始后轴间距 1.70、1.35 m，目标 1.50 m。
imu 为直接追踪，history 为前车历史点跟随，取与前车当前位置相隔至少 0.82 m 的最近历史点。两组都融合 IMU 和轮速，并用已知初始位置对齐邻车坐标。bash batch.sh 依次运行这两组四条路线，启动失败时重试一次。
雷达模式使用前方 160 度、321 束、标称 15 Hz 的仿真 GPU 激光雷达，对准前车后轴上方的半径 8.5 cm 圆柱标记。通过测距及角度估计中心，按本车里程计和 IMU 转换到自身局部里程计系保存历史。接收紧邻前车速度标量，不订阅前车位置。假定空场、无干扰、标记已知，最近目标不等于身份识别。采用共享启动时间，雷达超过 0.35 秒未更新时停止，非实车安全系统。
每次运行生成 run.* 目录。1/2/3.csv 列为相对时间、仿真时间、估计 x/y、航向、速度、前车距、速度和转角指令；雷达版追加最近扫描时间戳。truth.csv 是独立世界位姿记录，不回传控制器。
python3 report.py 生成 metrics.csv 和 routes.html。第 5 秒至参考转向结束后 11 秒，跟随车到领航车过去 10 秒离散轨迹最近点距离的最大值作为轨迹偏差。车距指标取同一时段相邻车后轴直线距离相对 1.5 m 的最大绝对误差。没有按路径进度精确配对，不能完全消除自交歧义。python3 diagnostics.py 统计圆弧转角与闭合距离，雷达车距误差用控制时刻最近真值计算，含观测时延。不要把单次结果视为统计结论或实车验证。

执行 bash package.sh 生成回放、metrics.csv、checks.csv、diagnostics.txt 以及包含源码、原始日志和上述结果的 routes_experiment.zip。checks.csv 中 tail_mean_m 为尾车平均轨迹偏差，tail_p95_m 为 95 分位，final_motion_m 为最后 1 秒相对停车终点的最大位移。单独运行 python3 validate.py 前需要先执行 python3 report.py。预设实验无障碍物，未进行碰撞事件审计。两个里程计组物理实时因子目标为 2，GPU 雷达组为 1，时间均按仿真时钟统计。请使用新的目录运行其他试验，避免将重复样本误作单次结果。
