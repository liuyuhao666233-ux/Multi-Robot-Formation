import math as m
V=.25
T=38.
L=.36
# 5 s half-cosine entry and exit; 6 s constant yaw rate
def path(t):
    k=m.pi/22
    a=w=dw=0.
    for start,sign in ((2,1),(20,-1)):
        u=t-start
        if u<=0:continue
        if u>=16:a+=sign*m.pi/2;continue
        z=min(5,u,16-u)
        w=sign*k*(1-m.cos(m.pi*z/5))/2
        dw=sign*k*m.pi/10*m.sin(m.pi*z/5)*(1 if u<8 else -1)
        b=.5*(z-5/m.pi*m.sin(m.pi*z/5))
        a+=sign*k*(b if u<5 else u-2.5 if u<=11 else 11-b)
    return a,w,dw
def ref(t,x,y):
    a,w,dw=path(t)
    u=V-w*y; v=w*x
    return a+m.atan2(v,u),m.hypot(u,v),w+x*V*dw/(u*u+v*v)
def offsets(dx):return [(0.,0.),(dx,.9),(dx,-.9)]
