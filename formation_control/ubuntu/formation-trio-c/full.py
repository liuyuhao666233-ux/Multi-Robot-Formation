from plan import *
import csv,statistics as st
from pathlib import Path
with open('formation_metrics.csv','w') as out:
 w=csv.writer(out)
 w.writerow('run group mean_cm peak_cm mean_deg peak_deg min_gap_m'.split())
 for d in sorted(Path('.').glob('run.??????')):
    if not (d/'group').exists():continue
    g=(d/'group').read_text().strip()
    if g not in ('A','B'):continue
    with (d/'clock.csv').open() as f:t0,s=map(float,next(csv.reader(f)))
    pos=[];angle=[];gap=[]
    with (d/'truth.csv').open() as f:
        next(f)
        for row in csv.reader(f):
            r=list(map(float,row)); t=r[0]-s+t0
            if not 0<=t<54:continue
            gap.append(r[1])
            for i in (1,2):
                j=2+i*3
                p=reference(i,V*t)[0]
                pos.append(m.hypot(r[j]-r[2]-p[0]+V*t,r[j+1]-r[3]-p[1])*100)
                angle.append(abs(m.degrees(r[j+2]-p[2])))
    assert len(pos)>=10790
    result=[str(d),g,*[round(x,4) for x in (st.mean(pos),max(pos),st.mean(angle),max(angle),min(gap))]]
    print(*result);w.writerow(result)
