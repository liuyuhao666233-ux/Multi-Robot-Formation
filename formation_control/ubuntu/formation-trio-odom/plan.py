"""Straight leader, staged transitions. SI units. Rear axle reference."""
import math as m
V=.5
L=.36
T=54
START=[(0.,0.),(-1.5,0.),(-3.,0.)]
TRI=[(0.,0.),(-1.5,.9),(-1.5,-.9)]
ROW=[(0.,0.),(0.,.9),(0.,-.9)]
steps=[(2,START,TRI),(15,TRI,ROW),(28,ROW,TRI),(41,TRI,START)]
def reference(i,s):
    x,y=START[i]; dx=1.; dy=ddx=ddy=0.
    for t,a,b in steps:
        u=max(0.,min(1.,(s-V*t)/5.))
        q=u**3*(10+u*(-15+6*u))
        dq=30*u*u*(1-u)**2/5
        ddq=60*u*(1-u)*(1-2*u)/25
        h=b[i][0]-a[i][0]; k=b[i][1]-a[i][1]
        x+=h*q;y+=k*q;dx+=h*dq;dy+=k*dq;ddx+=h*ddq;ddy+=k*ddq
    speed=V*m.hypot(dx,dy)
    yaw_rate=V*(dx*ddy-dy*ddx)/(dx*dx+dy*dy)
    return (s+x,y,m.atan2(dy,dx)),speed,yaw_rate
