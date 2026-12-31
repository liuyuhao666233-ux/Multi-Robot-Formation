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
# integrate each car's planned speed separately: physical distance -> heading, curvature
curves=[]
for i in range(3):
    arc=[0.]; poses=[]; speeds=[]; curv=[]
    for k in range(5601):
        pose,v,w=reference(i,V*k/100)
        if k:arc.append(arc[-1]+.005*(v+speeds[-1]))
        poses.append(pose[2]);speeds.append(v);curv.append(w/v)
    curves.append((arc,poses,curv))
def at(i,x,col):
    arc=curves[i][0]; a=curves[i][col]
    j=max(1,min(len(a)-1,bisect.bisect_left(arc,x)))
    q=min(1,max(0,(x-arc[j-1])/(arc[j]-arc[j-1])))
    return a[j-1]+q*(a[j]-a[j-1])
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
            pose,v,w=reference(i,V*t)
            x=dist[i]; ref=at(i,x,1); wp=v*at(i,x+.45*v,2)
            w=wp+gain*m.remainder(ref-yaw[i+1],2*m.pi)
            lim=v*m.tan(.48)/L; w=max(-lim,min(lim,w))
            cmd=Twist(); cmd.linear.x=v;cmd.angular.z=w;p.publish(cmd)
        print(t,now,sep=',',file=f,flush=True)
    if last<53.9: raise RuntimeError('simulation stalled')
finally:
 for _ in range(8):
    for p in pub:p.publish(Twist())
    time.sleep(.025)
 node.destroy_node();rclpy.shutdown()
