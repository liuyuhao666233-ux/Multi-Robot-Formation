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
from sensor_msgs.msg import LaserScan
scans={}
raw=open(sys.argv[1]+'/ranges.csv','w',buffering=1)
def cb(j,msg):
    stamp=msg.header.stamp.sec+1e-9*msg.header.stamp.nanosec
    scans[j]=(stamp,msg)
    print(stamp,j,msg.angle_min,msg.angle_increment,*[round(x,5) for x in msg.ranges],sep=',',file=raw)
subs.extend(node.create_subscription(LaserScan,f'/car{j+1}/scan',lambda z,j=j:cb(j,z),qos_profile_sensor_data) for j in (0,1,2))
hits=open(sys.argv[1]+'/hits.csv','w',buffering=1)
import plan
events=open(sys.argv[1]+'/safety.csv','w',buffering=1)
cache={}
def points(j):
    stamp,msg=scans[j]
    if j not in cache or cache[j][0]!=stamp:
        pts=[]
        for n,r in enumerate(msg.ranges):
            if not .12<r<4:continue
            a=msg.angle_min+n*msg.angle_increment
            pts.append((r*m.cos(a),r*m.sin(a)))
        cache[j]=(stamp,pts)
    return cache[j][1]
targets=open(sys.argv[1]+'/targets.csv','w',buffering=1)
def supported(j):
    p=points(j)
    return [(x,y) for i,(x,y) in enumerate(p) if 0<i<len(p)-1 and m.dist(p[i-1],p[i])<.12 and m.dist(p[i],p[i+1])<.12]
lastplan=-1
box=[]
trace=open(sys.argv[1]+'/mpc.csv','w',buffering=1)
halt=None;stopped=False
blocked=False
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
        fresh=all(j in scans and -.10<=now-scans[j][0]<.24 for j in range(3))
        clear=5.
        source=-1
        if fresh:
            for j in range(3):
                for X,Y in points(j):
                    if 0<X<clear and abs(Y)<.25:
                        if plan.merge is not None and X<.6:
                            a=yaw[j+1];px=pos[j][0]+(X+.36)*m.cos(a)-Y*m.sin(a);py=pos[j][1]+(X+.36)*m.sin(a)+Y*m.cos(a)
                            if any(k!=j and m.hypot(px-pos[k][0],py-pos[k][1])<.132 for k in range(3)):continue
                        clear=X;source=j
            if int(t*5+1e-5)>lastplan and not stopped:
                lastplan=int(t*5+1e-5)
                start_cpu=time.perf_counter()
                # Extract separate front faces in the shared odometry frame.
                cloud=[]
                for j in range(3):
                    h=yaw[j+1]; c=m.cos(h); sn=m.sin(h)
                    for X,Y in supported(j):
                        x=(X+.36)*c-Y*sn+pos[j][0]
                        y=(X+.36)*sn+Y*c+pos[j][1]
                        if x>pos[0][0]+1.15:cloud.append((x,y))
                box=[r for r in box if r[0]>pos[0][0]-.85]
                while len(cloud)>=5:
                    front=min(x for x,y in cloud)
                    face=sorted(y for x,y in cloud if x<front+.115)
                    cloud=[(x,y) for x,y in cloud if x>=front+.115]
                    if len(face)<5:continue
                    groups=[[]]
                    for y in face:
                        if groups[-1] and y-groups[-1][-1]>.14:groups.append([])
                        groups[-1].append(y)
                    for g in groups:
                        if len(g)<5 or g[-1]-g[0]<.06:continue
                        lo,hi=g[0]-.025,g[-1]+.025
                        for ix,(bx,by,w) in enumerate(box):
                            if abs(bx-front-.16)<.4 and abs(by-(lo+hi)/2)<w/2+(hi-lo)/2+.12:
                                lo=min(lo,by-w/2);hi=max(hi,by+w/2)
                                box[ix]=(bx,(lo+hi)/2,hi-lo);break
                        else:box.append((front+.16,(lo+hi)/2,hi-lo))
                sol=True if plan.schedule(t,pos,box) else None
                if sol is None:blocked=True
                print(t,1000*(time.perf_counter()-start_cpu),int(sol is None),*(box or (0,0,0)),sep=',',file=trace)
        centers=[(p[0]+.18*m.cos(yaw[i+1]),p[1]+.18*m.sin(yaw[i+1])) for i,p in enumerate(pos)]
        if blocked or not fresh or clear<.53 or min(m.dist(centers[i],centers[j]) for i,j in [(0,1),(0,2),(1,2)])<.735:stopped=True
        scale=0. if stopped else min(1.,max(.25,(clear-.4)/1.25)) if blocked else 1.
        print(t,clear,source,scale,plan.side,int(blocked),int(fresh),sep=',',file=events)
        if sensor is None:sensor=FrontOdom(sys.argv[1]+'/truth.csv.wheel')
        ds=sensor.update(now)
        if prevdist is None:prevdist=ds
        if int(t+1e-6)>lastfix:
            lastfix=int(t+1e-6)
            for j in (1,2):
                if j not in scans:continue
                stamp,msg=scans[j]
                age=now-stamp
                if not -.025<=age<.15:continue
                rot=lambda ang:complex(m.cos(ang),m.sin(ang))
                h=yaw[j+1]
                peer=0
                if plan.merge and plan.merge[4][j]==2:
                    other=3-j
                    if pos[other][0]>pos[j][0]+.6 and abs(pos[other][1]-pos[j][1])<.6:peer=other
                dv=plan.traj(t,j)[1]*rot(h)-plan.traj(t,peer)[1]*rot(yaw[peer+1])
                pred=(complex(pos[peer][0]-pos[j][0],pos[peer][1]-pos[j][1])+dv*(age-.01))/rot(h)-.36
                pts=[]
                for n,r in enumerate(msg.ranges):
                    if not .12<r<4:continue
                    angle=msg.angle_min+n*msg.angle_increment
                    if abs(r*rot(angle)-pred)<.16:pts.append((angle,r))
                if len(pts)<5:continue
                angle=(pts[0][0]+pts[-1][0])/2
                centers=sorted(r*m.cos(u-angle)+m.sqrt(max(0,.085**2-(r*m.sin(u-angle))**2)) for u,r in pts)
                center=centers[len(centers)//2]*rot(angle)
                if abs(center-pred)>.08:continue
                rel=-(center+.36)*rot(h)+dv*(age-.01)
                print(t,now,j,stamp,len(pts),rel.real,rel.imag,sep=',',file=hits)
                for k,v in enumerate((rel.real,rel.imag)):
                    pos[j][k]+=(.46 if plan.merge else .12)*(pos[peer][k]+v-pos[j][k])
        if stopped and halt is None:halt=t
        print(t,*[v for j in range(3) for v in plan.traj(t if halt is None else halt,j)[3:]],0 if plan.merge is None else plan.merge[4][1],int(plan.release is not None),sep=',',file=targets)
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
            a,v,w,xd,yd=plan.traj(t,i)
            wp=plan.traj(t+.02,i)[2];wm=plan.traj(t-.02,i)[2]
            # approx inverse of steering servo, plus yaw/rate damping
            vdot=(plan.traj(t+.02,i)[1]-plan.traj(t-.02,i)[1])/.04
            ff=w+((wp-wm)/.04-w*vdot/v)/(1+(L*w/v)**2)
            desired=ff+3.5*m.remainder(a-h,2*m.pi)+1.8*(w-gyro[i+1])
            ex=pos[0][0]+xd-pos[i][0]
            ey=yd-pos[i][1]
            along=ex*m.cos(h)+ey*m.sin(h)
            lat=ey*m.cos(h)-ex*m.sin(h)
            v+=max(-.06,min(.06,1.7*along))
            desired=ff+8*m.remainder(a-h,2*m.pi)+3.8*(w-gyro[i+1])+15*lat
            limit=v*m.tan(.48)/L
            cmd=Twist();cmd.linear.x=v*scale;cmd.angular.z=scale*max(-limit,min(limit,desired));p.publish(cmd)
            print(t,i+1,v,cmd.angular.z,a,h,ds[i],*pos[i],sep=',',file=log)
        prevdist=ds
        print(t,now,sep=',',file=f,flush=True)
    if last<T-.1: raise RuntimeError('simulation stalled')
finally:
 for _ in range(8):
    for p in pub:p.publish(Twist())
    time.sleep(.025)
 node.destroy_node();rclpy.shutdown()
