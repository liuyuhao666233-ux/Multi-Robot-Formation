import sys,csv,math as m,statistics as st
from pathlib import Path
d=Path(sys.argv[1])
with open(d/'clock.csv') as f:t,s=map(float,next(csv.reader(f)))
with open(d/'truth.csv') as f:
 next(f);rows=[list(map(float,r)) for r in csv.reader(f)]
assert rows[-1][0]-s+t>25.9
for j in (5,8):
 errs=[];heads=[]
 for n,p in enumerate(rows):
    if not 4<=p[0]-s+t<16:continue
    if n%3:continue
    x,y,h=p[2:5];c=m.cos(h);b=m.sin(h);prev=None
    for k in range(n,len(rows)):
        r=rows[k];dx,dy=r[j]-x,r[j+1]-y
        u=c*dx+b*dy;v=c*dy-b*dx
        if prev and prev[0]<0<=u:
            z=-prev[0]/(u-prev[0])
            errs.append(abs(prev[1]+z*(v-prev[1]))*100)
            heads.append(abs(m.degrees(prev[2]+z*(r[j+2]-prev[2])-h)))
            break
        prev=u,v,r[j+2]
 assert len(errs)>=399
 print(d,(d/'group').read_text().strip(),(j+1)//3,len(errs),*[round(x,4) for x in (st.mean(errs),max(errs),st.mean(heads),min(r[1] for r in rows))])
