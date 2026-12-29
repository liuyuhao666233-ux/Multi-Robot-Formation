from math import *
L=.36
def clip(x,m): return max(-m,min(m,x))
def follow(d,a,v):
    return max(0,min(.95,v+.9*(d-1.5))),clip(atan(2*L*sin(a)/max(.01,d)),radians(28))
def lead(t):
    return (.65 if t<26 else 0),atan(L*.42*sin((t-4)*pi/4)) if 4<=t<20 else 0
def observe(p,q):
    x,y=q[0]-p[0],q[1]-p[1]
    return hypot(x,y),atan2(y,x)-p[2],q[3]
