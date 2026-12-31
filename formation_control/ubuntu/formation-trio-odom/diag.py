import math,csv,sys,bisect
from pathlib import Path
p=Path(sys.argv[1])
def data(name):
 with open(p/name) as f:
    if name=='truth.csv':next(f)
    return [list(map(float,r)) for r in csv.reader(f)]
o=data('signals.csv');r=data('truth.csv');c=data('clock.csv')
s=c[0][1]-c[0][0];ts=[a[0] for a in r]
k=bisect.bisect_left(ts,s)
for j in range(3):
 i=2+3*j
 x=y=0;out=[]
 for n in range(1,len(o)):
    a,b=r[k+n-1],r[k+n]
    dl=o[n][1+j]-o[n-1][1+j]
    x+=dl*math.cos(o[n][4+j])-(b[i]-a[i])
    y+=dl*math.sin(o[n][4+j])-(b[i+1]-a[i+1])
    if n%100==0 or n==len(o)-1:
        out.append((round(n/100,2),round(x*100,2),round(y*100,2)));x=y=0
 print(j+1,[a for a in out if abs(a[1])>.25 or abs(a[2])>.25])
