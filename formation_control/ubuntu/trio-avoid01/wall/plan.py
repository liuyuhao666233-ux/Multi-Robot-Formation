import math as m
V=.5
T=27.
L=.36
begin=None
side=0
def path(t):
    if begin is None:return 0.,0.,0.
    D=8.7
    for start,sign in ((begin,side),(begin+D+4,-side)):
        u=t-start
        if 0<=u<D:
            q=m.pi/D
            return sign*.82*m.sin(q*u)**2,sign*.82*q*m.sin(2*q*u),sign*1.64*q*q*m.cos(2*q*u)
    return 0.,0.,0.
def ref(t,x,y):
    a,w,dw=path(t)
    u=V-w*y; v=w*x
    return a+m.atan2(v,u),m.hypot(u,v),w+x*V*dw/(u*u+v*v)
def offsets(dx):return [(0.,0.),(dx,.9),(dx,-.9)]
