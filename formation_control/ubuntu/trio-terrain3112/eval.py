from pathlib import Path
import numpy as np,json,base64,zlib
for b in sorted(Path('.').glob('*/current')):
 d=b.parent/b.read_text().strip()
 c=np.loadtxt(d/'clock.csv',delimiter=',',ndmin=2)
 if not len(c):continue
 r=np.loadtxt(d/'truth.csv',delimiter=',',skiprows=1);r=r[r[:,0]>=c[0,1]-.002][:len(c)]
 q=np.loadtxt(d/'targets.csv',delimiter=',',ndmin=2)[:len(r),1:]
 x,y,h=r[:,2::3],r[:,3::3],r[:,4::3]
 boxes=json.loads((b.parent/'geometry').read_text())
 gap=min((np.hypot(np.maximum(abs(x+.18*np.cos(h)-u)-.16,0),np.maximum(abs(y+.18*np.sin(h)-v)-w/2,0))-.32).min() for u,v,w in boxes)
 e=np.hypot(x-x[:,0:1],y-q)
 s=np.loadtxt(d/'safety.csv',delimiter=',',ndmin=2)
 print(d,len(c),np.round([gap,r[:,1].min(),x[-1,0],e.max()*100,e[:max(1,np.count_nonzero(s[:,3]))].max()*100,abs(y[-1]-[0,.9,-.9]).max(),s[-1,3]],4))
 if len(r)==3100:
    frames=np.column_stack([r[:,2:],e.max(1),abs(y-[0,.9,-.9]).max(1),q])
    data=[boxes,np.rint(frames[::10]*10000).astype(int).tolist(),round(e.max()*10000),d.name]
    (b.parent/'replay').write_text(base64.b64encode(zlib.compress(json.dumps(data).encode())).decode())