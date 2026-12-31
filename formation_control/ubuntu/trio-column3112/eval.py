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
 X=x+.18*np.cos(h);Y=y+.18*np.sin(h)
 gaps=[(np.hypot(np.maximum(abs(X-u)-.16,0),np.maximum(abs(Y-v)-w/2,0))-.32).min() for u,v,w in boxes]
 sep=np.hypot(X-np.roll(X,1,axis=1),Y-np.roll(Y,1,axis=1)).min()
 e=np.hypot(x-x[:,0:1]-q[:,0:6:2],y-q[:,1:6:2])
 print(b.parent,len(c),*[round(float(a),4) for a in [min(gaps),min(gaps[-2:]),sep,x[-1,0],e.max()*100,e[-1].max()*100,q[-1,-2],q[-1,-1],np.argmax(e.max(1))/100]])
 if len(r)==(4700 if b.parent.name.startswith(("d_","e_")) else 4000):
    frames=np.column_stack([r[:,2:],e.max(1),x.max(1)-x.min(1),q])
    data=[boxes,np.rint(frames[::10]*10000).astype(int).tolist(),round(e.max()*10000),d.name]
    (b.parent/'replay').write_text(base64.b64encode(zlib.compress(json.dumps(data).encode())).decode())