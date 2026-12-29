# Three-car formation prototype
Stage 1: four-wheel skid-steer vehicle models, separate command/odom topics, centralized leader-follower feedback, triangle straight and turning, moving transitions to column and line. No LiDAR or obstacle avoidance in this first empty-arena demo. Initial positions are known; odometry is not ground truth. Wheel dimensions are provisional simulation values, not measured real vehicle dimensions.

Ubuntu: ~/formation_ws
Windows: D:\lab\formation_control
ROS 2 Humble / Gazebo Fortress. Isolated ROS_DOMAIN_ID 73 and IGN_PARTITION formation_demo_73. Existing maze workspace untouched.
Run: python3 test_core.py; bash run_demo.sh --gui
Without GUI: bash run_demo.sh
Read latest for run directory, controller.log and formation.csv. Separation guard is based on wheel odometry, not a certified safety or collision check. No real hardware operation.
Future: independent world-pose metrics, collision audit, robustness under slip, random assembly, autonomous formation change near narrow corridors, LiDAR avoidance and web UI.
DSH initial call failed because the headless profile has no API credential; see dsh_stderr.log on Windows. No key was read or copied.
