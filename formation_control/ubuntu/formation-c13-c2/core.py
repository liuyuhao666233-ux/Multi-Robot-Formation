from control import *
from collections import deque

class Controller:
    def __init__(self):
        self.state=(.32,0.,0.,-1.,deque(maxlen=160),None,0.)
    def step(self,i,p,q,seen,vel,t,armed,speed,b,h,d0,robust):
        back,kappa,heading,last_scan,trail,prev_t,filtered=self.state
        target=q
        age=max(0,p[4]-seen)
        if i>1 and robust and age>.10:
            step=min(.30,age)*min(.9,max(0,vel))
            target=(q[0]+step*cos(heading),q[1]+step*sin(heading),0)
        d,a,v=observe(p,(*target[:3],vel)) if i>1 else (0,0,0)
        dt=min(.1,t-prev_t) if prev_t is not None else .05
        prev_t=t
        if i==1:
            last_b=filtered
            rate=radians(60 if abs(b)<.001 else 38)
            filtered=last_b+clip(b-last_b,rate*dt) if armed else 0.
            b=filtered
            speed=min(speed,.65-.18*abs(b)/radians(13))
        elif i>1:
            b=follow(d,a,v)[1]
        if i>1:
            if seen>last_scan and (not trail or dist(q[:2],trail[-1][:2])>.022):
                last_scan=seen
                for old in reversed(trail):
                    if dist(old[:2],q[:2])>=.22:
                        yaw=atan2(q[1]-old[1],q[0]-old[0])
                        heading+=.55*remainder(yaw-heading,tau)
                        break
                trail.append((q[0],q[1],heading,vel))
                for old in reversed(trail):
                    chord=dist(q[:2],old[:2])
                    if chord>=.4:
                        kappa+=.2*(min(1.,2*abs(sin((heading-old[2])/2))/chord)-kappa)
                        break
            desired=min(.42,max(.16,d-1.04))
            back+=clip(desired-back,.025)
            ff=v*cos(heading-p[2]-a)/max(.8,cos(a))
            speed=max(0,min(.95,(ff+1.05*(d-d0))/(1+1.05*h)))
            for point in reversed(trail):
                if dist(point[:2],target[:2])>=back:
                    u,alpha,_=observe(p,point)
                    if u>.35 and cos(alpha)>0:b=follow(u,alpha,v)[1]
                    break

        speed=p[3]+clip(speed-p[3],.6*dt)
        if not armed:speed=b=0.
        self.state=(back,kappa,heading,last_scan,trail,prev_t,filtered)
        return speed,b,d
