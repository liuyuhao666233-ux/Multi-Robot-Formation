"""Scan-derived single-obstacle detour and arc-length convoy reference.
Simulation prototype: isolated obstacle in otherwise open arena.
"""
import math,bisect
from formation_core import Pose,wrap,clamp,rotate
from formation_v2 import projected, separation
GAP=1.55
def plan_from_scan(pose,points):
    # Scan endpoints in leader-local coordinates. The forward object must be visible.
    front=[(x,y) for x,y in points if .6<x<6 and abs(y)<1.5]
    if len(front)<5:raise ValueError("No sufficiently observed forward obstacle")
    xmin=min(x for x,y in front);xmax=max(x for x,y in front)
    ymin=min(y for x,y in front);ymax=max(y for x,y in front)
    # Front-visible points do not reveal back surface: explicitly allow .9m unseen depth.
    end=max(xmax,xmin+.9)
    rise0=max(.15,xmin-2.25);rise1=xmin-.55
    if rise1-rise0<.7:raise ValueError("Insufficient approach room")
    fall0=end+.65;fall1=fall0+2.2
    height=ymax+1.20
    finish=fall1+2*GAP+1.
    return Route(pose,rise0,rise1,fall0,fall1,height,finish),(xmin,xmax,ymin,ymax)
class Route:
    def __init__(self,origin,a,b,c,d,h,finish):
        self.origin=origin;self.xs=[];self.ys=[];self.ss=[]
        n=math.ceil(finish/.025)
        for i in range(n+1):
            x=finish*i/n
            if x<a or x>d:y=0.
            elif x<b:y=h*(1-math.cos(math.pi*(x-a)/(b-a)))/2
            elif x<=c:y=h
            else:y=h*(1+math.cos(math.pi*(x-c)/(d-c)))/2
            self.ss.append(0. if i==0 else self.ss[-1]+math.hypot(x-self.xs[-1],y-self.ys[-1]))
            self.xs.append(x);self.ys.append(y)
        self.length=self.ss[-1]
    def at(self,s):
        if s<=0:x,y,a=s,0.,0.
        elif s>=self.length:x,y,a=self.xs[-1],0.,0.
        else:
            j=bisect.bisect_right(self.ss,s)
            q=(s-self.ss[j-1])/(self.ss[j]-self.ss[j-1])
            dx=self.xs[j]-self.xs[j-1];dy=self.ys[j]-self.ys[j-1]
            x=self.xs[j-1]+q*dx;y=self.ys[j-1]+q*dy;a=math.atan2(dy,dx)
        x,y=rotate(x,y,self.origin.yaw)
        return Pose(x+self.origin.x,y+self.origin.y,wrap(a+self.origin.yaw))
def goto(p,g,limit=.28):
    d=math.hypot(g.x-p.x,g.y-p.y)
    if d<.08:return 0.,clamp(1.8*wrap(g.yaw-p.yaw),-.8,.8)
    e=wrap(math.atan2(g.y-p.y,g.x-p.x)-p.yaw)
    sign=1.
    if abs(e)>math.pi/2:sign=-1.;e=wrap(e+math.pi)
    return sign*min(limit,.8*d)*max(0.,math.cos(e)),clamp(2.3*e,-1.,1.)
def tracking(p,g,speed):
    ux=speed*math.cos(g.yaw)+1.05*(g.x-p.x)
    uy=speed*math.sin(g.yaw)+1.05*(g.y-p.y)
    v=math.hypot(ux,uy);e=wrap(math.atan2(uy,ux)-p.yaw) if v>.025 else wrap(g.yaw-p.yaw)
    return min(.40,v)*max(0.,math.cos(e)),clamp(2.7*e,-1.1,1.1)
def obstacle_guard(p,c,points):
    if abs(c[0])<1e-6:return False
    # points in robot frame; check short-horizon arc in same frame.
    for t in (.2,.4,.6,.8,1.):
        q=projected(Pose(0,0,0),c,t)
        if any((x-q.x)**2+(y-q.y)**2<.58**2 for x,y in points):return True
    return False
