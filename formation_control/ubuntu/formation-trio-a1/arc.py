from math import *
from plan import V,T
# symmetric two-arc lane changes. separate longitudinal phases
def reference(i,s):
    t=round(s/V,5);v=V;w=0.
    if i:
        for t0,sign in [(2,1),(45,-1)]:
            u=t-t0
            if 0<=u<6:
                w=sign*(1 if i==1 else -1)*(.619/3)*(1 if u<3 else -1)
        for t0,duration,dist in [(8,4,1.5 if i==2 else 0),(15,10,1.5),(28,10,-1.5),(40.99,4,-1.5 if i==2 else 0)]:
            u=(t-t0)/duration
            if 0<=u<1:v+=dist/(duration-.4)*min(1.,u*duration/.4,(1-u)*duration/.4)
    return None,v,w
