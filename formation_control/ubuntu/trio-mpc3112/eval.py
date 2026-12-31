import csv,math as m
from pathlib import Path
for b in sorted(Path('.').glob('*/current')):
 d=b.parent/b.read_text().strip()
 x,y,w=map(float,(b.parent/'geometry').read_text().split())
 c=list(csv.reader(open(d/'clock.csv')))
 if not c:continue
 t0=float(c[0][1])-float(c[0][0])
 r=[list(map(float,z)) for z in list(csv.reader(open(d/'truth.csv')))[1:] if 0<=float(z[0])-t0<27]
 s=list(csv.reader(open(d/'safety.csv')))
 if not r:continue
 gaps=[];e=[]
 for z in r:
    for i in (2,5,8):
        X,Y,h=z[i:i+3]
        gaps.append(m.hypot(max(0,abs(X+.18*m.cos(h)-x)-.16),max(0,abs(Y+.18*m.sin(h)-y)-w/2))-.32)
        if i!=2:
            dy=.9 if i==5 else -.9
            e.append(100*m.hypot(X-z[2]+dy*m.sin(z[4]),Y-z[3]-dy*m.cos(z[4])))
 print(d,len(c),len(r),s[-1][3:6],*[round(v,4) for v in (min(gaps) if w else 0,max(e),r[-1][2],r[-1][3],r[-1][4],max(abs(z[3]) for z in r),min(z[1] for z in r),max(abs(r[-1][i]-r[-101][i]) for i in (2,5,8)))])