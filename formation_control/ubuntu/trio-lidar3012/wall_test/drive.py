import rclpy,sys,time,statistics,math
from sensor_msgs.msg import LaserScan
from rclpy.qos import qos_profile_sensor_data
rclpy.init()
node=rclpy.create_node('wall_check')
r=[]
sub=node.create_subscription(LaserScan,'/car1/scan',lambda z:r.append(z.ranges[270]),qos_profile_sensor_data)
start=time.monotonic()
while len(r)<45 and time.monotonic()-start<35:rclpy.spin_once(node,timeout_sec=.2)
print(len(r),statistics.mean(r),statistics.stdev(r),flush=True)
open(sys.argv[1]+'/center.txt','w').write(str(r))
assert len(r)==45 and abs(statistics.mean(r)-1.5)<.03
node.destroy_node()
rclpy.shutdown()
