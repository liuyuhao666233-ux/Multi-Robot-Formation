# 三车空间域 A/B 对照（仿真专用）
Ubuntu 22.04 + ROS2 Humble + Gazebo Fortress。按顺序 bash batch.sh B A A B > batch.log 2>&1 然后 bash long.sh > long.log 2>&1。long.sh 等待 batch.log 的 done。独立目录复现以免覆盖日志。python3 verify.py run.?????? 校验，python3 full.py 计算变队误差。姿态记录器仅用于评分。IMU假设共同零航向；里程由 odom 平面坐标增量累计。初始后轴间隔 1.5 m。无外部位置反馈，单进程共用仿真时钟和缓冲，未测试网络。
变队按规划速度积分建立每辆车的弧长索引，速度仍按时间给定，角速度前馈使用前方 0.45v 米处曲率乘以本车计划速度。B另加1.35/s乘航向误差。full.py 以两辆车相对领车的平面偏移对比同时刻计划偏移，包含过渡段。audit.py 只看保持窗口。A/B组不等同于早期无预瞄时间开环。
纵列 LA/LB 以领车真实下发角速度和领车IMU航向建里程历史表。跟车查自身累计里程减初始间距，零阶保持。LB 加同一航向增益。pathscore.py 对领车第4到16秒的轨迹逐点取法线首次穿越，输出样本数、平均和峰值横向误差 cm、平均航向差度、最小模型参考点距离 m。两种场景指标不可直接比较。检查脚本由 MCO DeepSeek V4.1 Flash 协助后改写。
