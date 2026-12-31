from pathlib import Path
import math as m,csv
for i in (0,1):
 for f in sorted(Path(str(i)).glob('run.*/dx')):
    d=f.parent
    data={(r[1],float(r[0])):r for r in csv.reader(open(d/'ranges.csv'))}
    a=[];dt=[]
    ys=[(float(z[0]),float(z[5])) for z in csv.reader(open(d/'signals.csv'))]
    for t,now,j,s,n,x,y in csv.reader(open(d/'hits.csv')):
        r=data[j,float(s)]
        h=ys[round(float(t)*100)*3+int(j)][1]
        p=-complex(float(x),float(y))*complex(m.cos(h),-m.sin(h))-.36
        ang=[float(r[2])+k*float(r[3]) for k in range(len(r)-4)]
        pts=[abs(m.degrees(u)) for u,v in zip(ang,map(float,r[4:])) if m.isfinite(v) and abs(v*complex(m.cos(u),m.sin(u))-p)<.17]
        a.append(max(pts));dt.append(float(now)-float(s))
    print(d,round(max(a),2),sum(x<=80 for x in a),len(a),round(min(dt),4),round(max(dt),4))