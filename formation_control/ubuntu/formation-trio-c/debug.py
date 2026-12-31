import csv,sys
from pathlib import Path
p=Path(sys.argv[1])
def read(f):return [list(map(float,l)) for l in csv.reader(f)]
with open(p/'truth.csv') as f: next(f); a=read(f)
with open(p/'signals.csv') as f:b=read(f)
with open(p/'clock.csv') as f:t0=float(next(csv.reader(f))[1])
for k in range(5100,5400,30):
 t,x,y,z,*_=b[k]; r=min(a,key=lambda r:abs(r[0]-t-t0))
 print(round(t,2),*[round(v,4) for v in (r[8]-r[2]+3,r[9],r[10],z-b[5100][3]-x+b[5100][1]-.03858)])
