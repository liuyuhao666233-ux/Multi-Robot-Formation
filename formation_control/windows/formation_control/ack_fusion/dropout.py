from math import *
import csv
from pathlib import Path
def load(f):
    with f.open() as h:return [list(map(float,r)) for r in csv.reader(h) if r and r[0]!='stamp']
with open("dropouts.csv","w") as h:
    w=csv.writer(h)
    w.writerow("run route last_t age true_gap_m bearing_deg range_m".split())
    for d in sorted(Path('.').glob('run.??????')):
        if not (d/'3.csv').exists():continue
        if (d/'mode').read_text().strip()!='fusion':continue
        data=load(d/'3.csv')
        if not data:continue
        a=data[-1]
        if a[1]-a[9]<.29:continue
        p=min(load(d/'truth.csv'),key=lambda r:abs(r[0]-a[1]))
        x,y=p[5]-p[8],p[6]-p[9]
        offset=.15 if (d/'scene').exists() and 'center' in (d/'scene').read_text() else .36
        u=x*cos(p[10])+y*sin(p[10])-offset
        v=y*cos(p[10])-x*sin(p[10])
        r=[d.name,(d/'route').read_text().strip(),*[round(k,4) for k in (a[0],a[1]-a[9],hypot(x,y),degrees(atan2(v,u)),hypot(u,v))]]
        print(*r);w.writerow(r)
