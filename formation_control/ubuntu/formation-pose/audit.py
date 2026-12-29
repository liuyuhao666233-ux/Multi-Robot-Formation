import csv,math,statistics as st
from pathlib import Path
def read(p,header=False):
 with p.open() as f:
  if header:next(f)
  return [list(map(float,l)) for l in csv.reader(f)]
out=[]
for root in [Path('.'),Path('../formation-pose-pair')]:
 for d in sorted(root.glob('run.*'),key=lambda p:p.stat().st_mtime):
  if not (d/'score.csv').exists():continue
  sc=read(d/'score.csv',True)
  if len(sc)!=4:continue
  assert all(r[1]==6 for r in sc)
  truth=read(d/'truth.csv',True)
  ts=[r[0] for r in truth]
  assert all(x<y for x,y in zip(ts,ts[1:]))
  fresh=[];pub=[];skews=[]
  for i in range(1,6):
   a=read(d/f'arc{i}.csv'); c=read(d/f'{i}.csv')
   assert len(a)==len(c) and a[-1][0]>31.8
   n=sum(r[0]<30 for r in a)
   a=a[:n]
   dt=a[-1][0]-a[0][0]
   pub.append((n-1)/dt)
   fresh.append((len(set(r[4] for r in a))-1)/dt)
   skews.extend(abs(x[4]-y[1])*1000 for x,y in zip(a,c))
  vals=[(len(ts)-1)/(ts[-1]-ts[0]),st.mean(pub),st.mean(fresh),sorted(skews)[int(.95*len(skews))],st.mean(r[2]*10 for r in sc),math.sqrt(st.mean((r[4]*10)**2 for r in sc)),max(r[3]*10 for r in sc)]
  out.append([str(d),*[round(v,3) for v in vals]])
  print(*out[-1])
with open('pose_summary.csv','w') as f:
 w=csv.writer(f);w.writerow('run source_hz pub_hz fresh_hz abs_stamp_diff_p95_ms mae_mm rms_mm max_mm'.split());w.writerows(out)