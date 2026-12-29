from control import *
import csv
h=.05
def move(p,c):
    x,y,a,v,b=p
    v+=clip(c[0]-v,.6*h)
    b+=clip(c[1]-b,radians(60)*h)
    da=v*h*tan(b)/L
    return x+h*v*cos(a+da/2),y+h*v*sin(a+da/2),a+da,v,b
def run(delay,bias,angle):
    r=[[(x,0,0,0,0) for x in (0,-1.7,-3.05)]]
    for i in range(600):
        p=r[-1];old=r[max(0,i-delay)]
        cs=[lead(i*h)]
        for j in (1,2):
            d,a,v=observe(old[j],old[j-1])
            cs.append(follow(d+bias,a+radians(angle),v))
        r.append([move(q,c) for q,c in zip(p,cs)])
    e=max(abs(observe(p[j],p[j-1])[0]-1.5) for p in r[100:] for j in (1,2))
    # Nearest point on sampled leader track for car 3 during S bends
    path=[p[0][:2] for p in r]
    off=max(min(dist(p[2][:2],q) for q in path) for p in r[160:500])
    return round(e,4),round(off,4)
with open('results.csv','w') as f:
    w=csv.writer(f);w.writerow(['delay_s','range_bias_m','bearing_bias_deg','peak_gap_error_5_30_m','C3_peak_path_distance_8_25_m'])
    for k,b,a in [(0,0,0),(4,0,0),(0,-.3,0),(0,0,3),(4,0,3)]:
        row=[k*h,b,a,*run(k,b,a)];print(row);w.writerow(row)
