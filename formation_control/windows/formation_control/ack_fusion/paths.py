import os,random
from math import *
name=os.environ.get('ROUTE','corner')
rng=random.Random(37)
segments={'corner':[(4,pi/2),(3,0),(4,-pi/2),(3,0),(4,pi/2)],'circle':[(18,2*pi)],'eight':[(18,2*pi),(18,-2*pi)],'random':[(3,rng.uniform(-1.2,1.2)) for _ in range(8)]}[name]
end=4+sum(t for t,_ in segments)+7
def driver(t,p):
    s=t-4;ang=w=0
    for duration,turn in segments:
        if s<0:break
        if s<duration:
            w=turn/duration;ang+=s*w;break
        ang+=turn;s-=duration
    return min(.65,max(0,.45*(end+1.45-t))),atan(.36*max(-1,min(1,(w+1.3*sin(ang-p[2]))/.65)))
# Stretch time by curvature while preserving reference distance and heading.
import bisect
base_end=end
times=[0.];ratios=[]
for n in range(end*100+1):
    s=n/100-4
    k=0.
    for duration,turn in segments:
        if s<0:break
        if s<duration:
            k=abs(turn/duration)/.65
            break
        s-=duration
    ratios.append(1-min(.33,k*.55))
raw=ratios[:]
for n in range(110,len(raw)-110):
    ratios[n]=sum(raw[n-100:n+101])/201
for ratio in ratios[:-1]:times.append(times[-1]+.01/ratio)
def clock(t):
    if t>=times[-1]:return base_end+t-times[-1],1.
    n=max(0,bisect.bisect_right(times,t)-1)
    return n*.01+(t-times[n])*ratios[n],ratios[n]
if os.getenv("MODE")=="joint":end=times[-1]
def paced(t,p):
    ref,r=clock(t)
    v,b=driver(ref,p)
    if ref>=base_end:v=min(.65,max(0,.45*(base_end+1.45-ref)))
    return r*v,b
