# 编队仿真代码

Ubuntu 22.04、ROS 2 Humble、ros_gz_bridge、Gazebo Fortress 6 开发包、Python 3 和 g++。仅用于仿真。目录位于 formation_control/ubuntu。

- formation-unified 和 formation-unified-udp 为统一接口与 UDP 实验。
- formation-c13、formation-c13-c2、formation-c13-c3 为领车参考轨迹对照。
- formation-pure 和 formation-p1 为纯追踪与里程复刻，运行 bash trial.sh。
- formation-freq 为控制频率实验，运行 bash batch.sh 20 50 100 200。
- formation-pose 为位姿采样实验，运行 bash compile.sh && bash batch.sh 100 200 500。
- formation-pose-pair 为固定控制频率对照，运行 bash compile.sh && bash batch.sh 60 200 200 60。

检查显示环境和编译头文件路径，按顺序运行，结束后在 formation-pose 下执行 python3 audit.py。新增部分只含代码与模型，不附带运行数据、凭据或编译产物。
