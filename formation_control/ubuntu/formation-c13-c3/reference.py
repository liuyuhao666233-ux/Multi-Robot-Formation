from math import *
from collections import deque
class Reference:
    def __init__(self):
        self.points=deque(maxlen=2000)
        self.index=0
        self.speed=.65
        self.speeds=deque(maxlen=2000)
    def add(self,x,y,v=.65):
        if not self.points or hypot(x-self.points[-1][0],y-self.points[-1][1])>=.025:
            self.points.append((x,y))
            self.speeds.append(v)
    def steer(self,x,y,yaw,look=.45):
        pts=list(self.points)
        if len(pts)<2:return None
        # Search locally around the last projection, never jump across a crossing.
        lo=max(0,self.index-3);hi=min(len(pts)-1,self.index+40)
        best=None
        for j in range(lo,hi):
            a,b=pts[j],pts[j+1];dx=b[0]-a[0];dy=b[1]-a[1]
            ll=dx*dx+dy*dy
            if ll<1e-10:continue
            u=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/ll))
            px=a[0]+u*dx;py=a[1]+u*dy
            score=hypot(x-px,y-py)
            if best is None or score<best[0]:best=(score,j,px,py)
        if best is None:return None
        _,j,px,py=best;self.index=max(self.index,j)
        a,b=pts[j],pts[j+1]
        u=min(1.,hypot(px-a[0],py-a[1])/max(1e-9,hypot(b[0]-a[0],b[1]-a[1])))
        self.speed=(1-u)*self.speeds[j]+u*self.speeds[j+1]
        remaining=look
        for b in pts[j+1:]:
            d=hypot(b[0]-px,b[1]-py)
            if d>=remaining:
                px+=(b[0]-px)*remaining/d;py+=(b[1]-py)*remaining/d
                break
            remaining-=d;px,py=b
        dx=px-x;dy=py-y;d=hypot(dx,dy)
        if d<.08:return None
        alpha=remainder(atan2(dy,dx)-yaw,tau)
        if abs(alpha)>pi/2:return None
        return max(-radians(28),min(radians(28),atan(2*.36*sin(alpha)/d)))
