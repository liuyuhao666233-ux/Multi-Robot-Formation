import math as m
V=.5
T=27.
L=.36
side=0
anchor=base=rate=slope=0.
def path(t):
    u=t-anchor
    return base+rate*u+.5*slope*u*u,rate+slope*u,slope
def ref(t,x,y):
    a,w,dw=path(t)
    return a,V-w*y,w
def offsets(dx):return [(0.,0.),(dx,.9),(dx,-.9)]
