from control import *
import rclpy,time,sys
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist
i=int(sys.argv[1])
rclpy.init(args=[])
n=rclpy.create_node('local_car_'+str(i))
pub=n.create_publisher(Twist,f'/car{i}/cmd_vel',1)
data={}
def update(j,m):
    p=m.pose.pose;q=p.orientation
    data[j]=(p.position.x+[0,0,-1.7,-3.05][j],p.position.y,atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z)),m.twist.twist.linear.x,m.header.stamp.sec+m.header.stamp.nanosec*1e-9,time.monotonic())
ids=[i] if i==1 else [i,i-1]
subs=[n.create_subscription(Odometry,f'/car{j}/odom',lambda m,j=j:update(j,m),1) for j in ids]
start=time.monotonic();t0=None;last=-1
try:
    while time.monotonic()-start<100:
        rclpy.spin_once(n,timeout_sec=.05)
        if len(data)<len(ids) or any(time.monotonic()-p[-1]>.4 for p in data.values()):
            pub.publish(Twist())
            if t0 is not None or time.monotonic()-start>15:raise RuntimeError('stale odometry')
            continue
        p=data[i]
        if t0 is None:t0=p[4]
        t=p[4]-t0
        if t>32:break
        if t-last<.045:continue
        last=t
        d,a,v=observe(p,data[i-1]) if i>1 else (0,0,0)
        speed,b=lead(t) if i==1 else follow(d,a,v)
        if t>30:speed=0.
        dt=min(.1,t-prev_t) if "prev_t" in locals() else .05
        prev_t=t
        speed=p[3]+clip(speed-p[3],.6*dt)
        m=Twist();m.linear.x=float(speed);m.angular.z=speed*tan(b)/L;pub.publish(m)
        print(t,p[4],*p[:4],d,speed,b,sep=',',flush=True)
    else:raise RuntimeError('timeout')
finally:
    for _ in range(5):pub.publish(Twist());time.sleep(.04)
    n.destroy_node();rclpy.shutdown()
