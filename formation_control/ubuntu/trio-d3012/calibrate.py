import sys
sys.path.insert(0,'0')
from score import *
import numpy as np
def calc(d,i):
 r=np.array(read(d)[0])
 z=np.loadtxt(d/'signals.csv',delimiter=',')[i::3]
 x,y,h=r[:,1+3*i:4+3*i].T
 a=z[:,5]
 u=np.diff(x)+1j*np.diff(y)
 ds=np.diff(z[:,6])
 q=u*np.exp(-1j*a[1:])-ds
 return ds,np.diff(h),q,a,h
def block(d,i):
 ds,w,q,a,h=calc(d,i)
 rate=np.diff(a)
 # smooth derivative with past 0.30 s
 g=np.convolve(rate,np.ones(30)/30)[:len(rate)]
 dg=g-np.r_[0,g[:-1]]
 v=np.convolve(ds,np.ones(30)/30)[:len(ds)]*100
 t0=float(open(d/'clock.csv').readline().split(',')[1])
 z=np.loadtxt(d/'truth.csv.wheel',delimiter=',')
 z=z[np.searchsorted(z[:,0],t0+np.arange(3800)*.01-1e-6),1+6*i:7+6*i]
 st=z[:,4:].mean(axis=1)
 steer=np.diff(st)
 fwd=ds*np.tan(st[1:])/.36
 rear=np.diff(z[:,:2],axis=0)*.065
 diff=np.diff(rear,axis=1)[:,0]
 M=np.stack([rate,fwd,steer,ds,abs(fwd),diff,ds-rear.mean(axis=1),fwd*(v-.5),steer*(v-.5)],axis=1)
 return np.cumsum(M*np.exp(1j*a[1:,None]),axis=0),np.cumsum(q*np.exp(1j*a[1:]))
dirs=[Path('../formation-trio-velocity/run.AiDFDH'),Path('../formation-trio-row3012/run.zTjKli')]+[p.parent for p in Path('../trio-fusion3012').glob('*/run.*/mode') if p.read_text().strip()=='C']
data=[[block(d,i) for i in range(3)] for d in dirs]
for j in [7]:
 A,b=map(np.concatenate,zip(*(r for g in data[:2] for r in g)))
 c=np.linalg.lstsq(A[:,:j],b,rcond=1e-5)[0]
 print(j,c)
 for k in (0,-1.5):
    group=[g for g,d in zip(data[2:],dirs[2:]) if float((d/'dx').read_text())==k]
    vals=[]
    for g in group:
        e=[b-A[:,:j]@c for A,b in g]
        vals.append(max(abs(x-e[0]).max() for x in e[1:])*100)
    print(k,np.round(vals,2))