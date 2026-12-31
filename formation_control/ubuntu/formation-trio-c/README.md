# 三车变队单次校准
Gazebo Fortress，ROS 2 Humble。仅限仿真。B 组参照相邻 formation-trio-b。相同三车规划、里程索引、100 Hz 控制、50 Hz IMU。每车每次切换只取一次仿真相对位移，由同一时刻两车模型位置相减，假设坐标轴对齐。此为理想相对观测，不能用来宣称真实雷达精度。其余用本车航向、角速度和相对行驶里程估计残余误差。校准期间额外启用速度与偏航控制，所以比较的是整个控制方案。
C 在 12/25/38/51 秒取样，drive.py。S 使用余弦速度修正和角速度限幅，smooth.py。D 在 C 基础上仅推迟最后一次取样至 51.8 秒，delay.py。每次总长 54 秒。先 bash compile.sh，再分别 bash one.sh、bash smoothbatch.sh、bash delaybatch.sh，最后 python3 finish.py。不要并行启动。评估文件 measure.py 中前四项为各段刚开始的偏差，接下来四项为每个保持段末 0.5 秒内最坏误差，最后为全程平均、全程峰值、旧评分窗口峰值（厘米）及最小模型参考点距离（米）。DeepSeek V4.1 Flash 经 MCO 协助写残差评分。历史 full.py 仅用于旧组。
