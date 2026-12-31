# Multi-Robot-Formation · 小车编队实验

宿舍台式机负责 Gazebo 仿真，笔记本负责算法分析、代码审查与结果复核。仿真代码已导入。

## 从这里开始
1. 阅读 [协作约定](AGENTS.md) 和 [交接记录](HANDOVER.md)。
2. 在宿舍电脑将仓库克隆到独立目录。在原工程外建分支 import/gazebo-baseline，保持原有 ROS 包布局。原工程已有 Git 历史时先核对分支和远端，保留历史，避免直接覆盖。
3. 导入源码、构建清单、模型、场景、启动脚本和参数。检查 git status --ignored，确认自建模型没有被忽略。
4. 在宿舍复现实验，填写交接记录和 [实验模板](experiments/TEMPLATE.md)，发起合并请求。
5. 笔记本复核环境、控制逻辑和数据后再合并。每次接手先查看 [任务](TASKS.md)。

本项目与 Jetson 迷宫竞速工程独立。首个可复现基线以实际仿真记录为准。


## 2026-12-29 导入基线

上文为建库时的约定。当前分支已经导入 [编队工程](formation_control/README.md)。接手请读 [中文交接文档](formation_control/docs/交接文档.md) 和 [五车实验复核](experiments/gazebo-baseline.md)。仅用于仿真。

最新三车仿真入口见 [三车编队更新](formation_control/docs/三车编队更新.md)。
