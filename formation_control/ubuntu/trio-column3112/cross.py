import numpy as np
from pathlib import Path

for b in sorted(Path('.').glob('[de]_*')):
 d=b/(b/'current').read_text().strip()
 c=np.loadtxt(d/'clock.csv',delimiter=',')
 r=np.loadtxt(d/'truth.csv',delimiter=',',skiprows=1);r=r[r[:,0]>=c[0,1]-.002][:len(c)]
 q=np.loadtxt(d/'targets.csv',delimiter=',')[:len(r),1:]
 x,y,h=r[:,2::3],r[:,3::3],r[:,4::3]
 def first(mask):return round(float(c[mask.argmax(),0]),2) if mask.any() else None
 print(b,[first(x[:,j]>=8) for j in range(3)],first(q[:,-1]>0),first((q[:,-1]>0)&(abs(q[:,4])<.001)),np.round(x[-1]-x[-1,0],4),np.round(y[-1],4))