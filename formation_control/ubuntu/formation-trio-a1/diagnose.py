from plan import *
import csv
with open("run.Mhf9lv/truth.csv") as f:
 next(f); rows=[list(map(float,l)) for l in csv.reader(f)]
with open("run.Mhf9lv/clock.csv") as f: clock=[list(map(float,l)) for l in csv.reader(f)]
t0=clock[0][1]-clock[0][0]
print(len(clock),max(y[0]-x[0] for x,y in zip(clock,clock[1:])))
a=[r for r in rows if r[0]>=t0]
for i in (1,2):
 j=2+3*i
 for t in (2,3,5,7,9,11,12,13,14,15,25,40,51,53.89):
  p,v,w=reference(i,V*t)
  r=a[round(t*100)]
  print(i+1,t,*[round(x,3) for x in (m.degrees(p[2]),m.degrees(r[j+2]),m.degrees(w),r[j+1])])
 print('integral',sum(reference(i,V*t)[2]*.01 for t,_ in clock[:1200]))
