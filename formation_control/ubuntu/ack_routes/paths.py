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
