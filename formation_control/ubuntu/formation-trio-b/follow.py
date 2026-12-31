from plan import *
import rclpy,sys,time,csv
from nav_msgs.msg import Odometry
from sensor_msgs.msg import Imu
from geometry_msgs.msg import Twist
from rclpy.qos import qos_profile_sensor_data
rclpy.init()
node=rclpy.create_node("trio_gazebo")
pub=[node.create_publisher(Twist,f'/car{i}/cmd_vel',1) for i in (1,2,3)]
import os,bisect
gain={'A':0.,'B':1.35}[os.environ['GROUP']]
T=26
hist=[]; angles=[]; turns=[]
def past(s,buf):
    if s<0:return 0.
    k=bisect.bisect_right(hist,s+1e-7)-1
    assert k>=0 and hist[-1]>=s-.01
    return buf[k]
stamps={}; prev={};dist=[0.,0.,0.]
yaw={}
def tick(i,msg):
    pt=msg.pose.pose.position
    xy=pt.x,pt.y
    if i in prev:dist[i-1]+=m.dist(xy,prev[i])
    prev[i]=xy
    ts=msg.header.stamp
    stamps[i]=ts.sec+ts.nanosec*1e-9
subs=[node.create_subscription(Odometry,f'/car{i}/odom',lambda msg,i=i:tick(i,msg),qos_profile_sensor_data) for i in (1,2,3)]
def heading(i,msg):
    q=msg.orientation; yaw[i]=2*m.atan2(q.z,q.w)
subs.extend(node.create_subscription(Imu,f"/car{i}/imu",lambda msg,i=i:heading(i,msg),qos_profile_sensor_data) for i in (1,2,3))
start=time.monotonic(); t0=None; last=-1
try:
 with open(sys.argv[1]+'/clock.csv','w') as f, open(sys.argv[1]+'/signals.csv','w') as log:
    while time.monotonic()-start<200:
        rclpy.spin_once(node,timeout_sec=.1)
        if len(yaw)<3 or len(stamps)<3 or not all(p.get_subscription_count() for p in pub):continue
        now=min(stamps.values())
        if t0 is None:t0=now+1.
        t=now-t0
        if t<0 or t<=last:continue
        if t>=T:break
        last=t
        print(t,*dist,*[yaw[j] for j in (1,2,3)],sep=",",file=log)
        for i,p in enumerate(pub):
            v=V
            if i==0:
                turn=1 if 4<=t<7 or 10<=t<13 else -1 if 7<=t<10 or 13<=t<16 else 0
                w=V*m.tan(m.radians(13)*turn)/L
                hist.append(dist[0]);angles.append(yaw[1]);turns.append(w)
            else:
                x=dist[i]-1.5*i
                w=past(x,turns)+gain*m.remainder(past(x,angles)-yaw[i+1],2*m.pi)
            lim=v*m.tan(.48)/L; w=max(-lim,min(lim,w))
            cmd=Twist(); cmd.linear.x=v;cmd.angular.z=w;p.publish(cmd)
        print(t,now,sep=',',file=f,flush=True)
    if last<25.9: raise RuntimeError('simulation stalled')
finally:
 for _ in range(8):
    for p in pub:p.publish(Twist())
    time.sleep(.025)
 node.destroy_node();rclpy.shutdown()
