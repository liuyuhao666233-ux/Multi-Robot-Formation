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
import random
rng=random.Random(int(os.environ['SEED']))
sigma=float(os.environ['CM'])/100
noise=open(sys.argv[1]+'/noise.csv','w',buffering=1)
old={}
coef=(.012523-.28138j,-.020489+.258862j,-.01879-.043435j,-.001066-.00005257j,.003812-.00002921j,.028082+.100616j,-.106805+.004924j)
sensor=None;lastfix=-1; P=0.; method=os.environ["METHOD"]
gyro={};initial=offsets(float(os.environ['DX']))
pos=[list(q) for q in initial];prevdist=None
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
    gyro[i]=msg.angular_velocity.z; q=msg.orientation; yaw[i]=2*m.atan2(q.z,q.w)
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
        if sensor is None:sensor=FrontOdom(sys.argv[1]+'/truth.csv.wheel')
        ds=sensor.update(now)
        if prevdist is None:prevdist=ds
        if int(t+1e-6)>lastfix:
            with open(sys.argv[1]+'/truth.csv','rb') as stream:
                stream.seek(max(0,stream.seek(0,2)-16000))
                obs=next(list(map(float,z.split(b','))) for z in reversed(stream.readlines()) if z.endswith(b'\n') and z[:1].isdigit() and len(z.split(b','))==11 and float(z.split(b',')[0])<=now+1e-6)
            age=now-obs[0]
            assert age<.05
            P+=max(0,t-lastfix)*(.0025 if method=="D" else .0006)**2 if lastfix>=0 else 0.
            gain=.2 if method=="B" else P/(P+sigma**2)
            P*=(1-gain)
            lastfix=int(t+1e-6)
            with open(sys.argv[1]+"/gain","a") as gf:print(t,gain,file=gf)
            for j in (1,2):
                speed=ref(t,*initial[j])[1]
                for k,func in enumerate((m.cos,m.sin)):
                    err=rng.gauss(0,sigma)
                    print(t,j,k,err,sep=',',file=noise)
                    measured=err+pos[0][k]+obs[2+3*j+k]-obs[2+k]+(age-.01)*(speed*func(yaw[j+1])-V*func(yaw[1]))
                    pos[j][k]+=gain*(measured-pos[j][k])
        for i,p in enumerate(pub):
            x,y=initial[i];h=yaw[i+1]
            row=sensor.last[1+i*6:7+i*6]
            steer=(row[4]+row[5])/2
            ph,ps,left,right=old.get(i,(h,steer,row[0],row[1]))
            dl=.065*(row[0]-left);dr=.065*(row[1]-right)
            old[i]=(h,steer,row[0],row[1])
            step=ds[i]-prevdist[i]
            turn=step*m.tan(steer)/L
            features=(m.remainder(h-ph,2*m.pi),turn,steer-ps,step,abs(turn),dr-dl,step-(dr+dl)/2)
            delta=(step+sum(c*x for c,x in zip(coef,features)))*complex(m.cos(h),m.sin(h))
            pos[i][0]+=delta.real
            pos[i][1]+=delta.imag
            a,v,w=ref(t,x,y)
            wp=ref(t+.02,x,y)[2];wm=ref(t-.02,x,y)[2]
            # approx inverse of steering servo, plus yaw/rate damping
            vdot=(ref(t+.02,x,y)[1]-ref(t-.02,x,y)[1])/.04
            ff=w+((wp-wm)/.04-w*vdot/v)/(1+(L*w/v)**2)
            desired=ff+3.5*m.remainder(a-h,2*m.pi)+1.8*(w-gyro[i+1])
            if i:
                lh=yaw[1]+.01*gyro[1]
                ex=pos[0][0]+x*m.cos(lh)-y*m.sin(lh)-pos[i][0]
                ey=pos[0][1]+x*m.sin(lh)+y*m.cos(lh)-pos[i][1]
                along=ex*m.cos(h)+ey*m.sin(h)
                lat=ey*m.cos(h)-ex*m.sin(h)
                v+=max(-.06,min(.06,1.7*along))
                desired=ff+8*m.remainder(a-h,2*m.pi)+3.8*(w-gyro[i+1])+15*lat
            limit=v*m.tan(.48)/L
            cmd=Twist();cmd.linear.x=v;cmd.angular.z=max(-limit,min(limit,desired));p.publish(cmd)
            print(t,i+1,v,cmd.angular.z,a,h,ds[i],*pos[i],sep=',',file=log)
        prevdist=ds
        print(t,now,sep=',',file=f,flush=True)
    if last<T-.1: raise RuntimeError('simulation stalled')
finally:
 for _ in range(8):
    for p in pub:p.publish(Twist())
    time.sleep(.025)
 node.destroy_node();rclpy.shutdown()
