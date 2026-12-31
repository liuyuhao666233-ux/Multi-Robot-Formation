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
from front import FrontOdom
sensor=None
gyro={};initial=offsets(float(os.environ['DX']))
pos=[list(q) for q in initial];prevdist=None
stamps={}; prev={};dist=[0.,0.,0.]; pose={}; prevhead={}; targetlog={}
yaw={}
def tick(i,msg):
    pt=msg.pose.pose.position
    q=msg.pose.pose.orientation
    pose[i]=(pt.x,pt.y,2*m.atan2(q.z,q.w),msg.twist.twist.linear.x,msg.twist.twist.linear.y)
    xy=pt.x,pt.y
    if i in prev:dist[i-1]+=m.dist(xy,prev[i])
    prev[i]=xy
    ts=msg.header.stamp
    stamps[i]=ts.sec+ts.nanosec*1e-9
subs=[node.create_subscription(Odometry,f'/car{i}/odom',lambda msg,i=i:tick(i,msg),qos_profile_sensor_data) for i in (1,2,3)]
def heading(i,msg):
    gyro[i]=msg.angular_velocity.z; q=msg.orientation; yaw[i]=2*m.atan2(q.z,q.w)
subs.extend(node.create_subscription(Imu,f"/car{i}/imu",lambda msg,i=i:heading(i,msg),qos_profile_sensor_data) for i in (1,2,3))
start=time.monotonic(); t0=None; last=-1
try:
 with open(sys.argv[1]+'/clock.csv','w') as f, open(sys.argv[1]+'/signals.csv','w') as log:
    while time.monotonic()-start<200:
        rclpy.spin_once(node,timeout_sec=.1)
        if len(yaw)<3 or len(stamps)<3 or len(pose)<3 or not all(p.get_subscription_count() for p in pub):continue
        now=min(stamps.values())
        if t0 is None:t0=now+1.
        t=now-t0
        if t<0 or t<=last:continue
        if t>=T:break
        last=t
        if sensor is None:sensor=FrontOdom(sys.argv[1]+'/truth.csv.wheel')
        ds=sensor.update(now)
        if prevdist is None:prevdist=ds
        leader=pose[1]; lx,ly,lh=leader[:3]
        omega=ref(t,0.,0.)[2]
        vx=V*m.cos(lh);vy=V*m.sin(lh)
        for i,p in enumerate(pub):
            if i==0:
                cmd=Twist();cmd.linear.x=V;cmd.angular.z=max(-.45,min(.45,omega));p.publish(cmd)
                print(t,1,V,cmd.angular.z,lh,lh,ds[i],lx,ly,sep=',',file=log)
                continue
            ox,oy=initial[i]
            tx=lx+ox*m.cos(lh)-oy*m.sin(lh);ty=ly+ox*m.sin(lh)+oy*m.cos(lh)
            ex=tx-pose[i+1][0];ey=ty-pose[i+1][1]
            rvx=vx-omega*(ox*m.sin(lh)+oy*m.cos(lh))+2.0*ex
            rvy=vy+omega*(ox*m.cos(lh)-oy*m.sin(lh))+2.0*ey
            speed=m.hypot(rvx,rvy)
            desired=m.atan2(rvy,rvx)
            h=yaw[i+1]
            ff=ref(t,ox,oy)[2]
            angular=ff+3.0*m.remainder(desired-h,2*m.pi)+1.2*(ff-gyro[i+1])
            limit=max(.1,speed)*m.tan(.489)/L
            cmd=Twist();cmd.linear.x=max(.12,min(.8,speed));cmd.angular.z=max(-limit,min(limit,angular));p.publish(cmd)
            print(t,i+1,cmd.linear.x,cmd.angular.z,desired,h,ds[i],pose[i+1][0],pose[i+1][1],ex,ey,sep=',',file=log)
        prevdist=ds
        print(t,now,sep=',',file=f,flush=True)
    if last<T-.1: raise RuntimeError('simulation stalled')
finally:
 for _ in range(8):
    for p in pub:p.publish(Twist())
    time.sleep(.025)
 node.destroy_node();rclpy.shutdown()
