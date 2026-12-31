import numpy as np
from pathlib import Path
for f in sorted(Path('.').glob('*/current')):
 b=f.parent;d=b/f.read_text().strip()
 c=np.loadtxt(d/'clock.csv',delimiter=',',ndmin=2)
 if not len(c):continue
 r=np.loadtxt(d/'truth.csv',delimiter=',',skiprows=1);r=r[r[:,0]>=c[0,1]-.002][:len(c)]
 q=np.loadtxt(d/'targets.csv',delimiter=',',ndmin=2)[:len(r),1:]
 x,y,h=r[:,2::3],r[:,3::3],r[:,4::3]
 u,v,w=map(float,(b/'geometry').read_text().split())
 gap=np.hypot(np.maximum(abs(x+.18*np.cos(h)-u)-.16,0),np.maximum(abs(y+.18*np.sin(h)-v)-w/2,0))-.32
 e=np.hypot(x-x[:,0:1],y-q)
 print(b,len(c),np.round([gap.min() if w else 0,r[:,1].min(),x[-1,0],e.max()*100,e[-1].max()*100,*abs(y-[0,.9,-.9]).max(0)],4))