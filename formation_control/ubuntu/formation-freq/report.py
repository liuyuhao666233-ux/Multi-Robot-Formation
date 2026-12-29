from pathlib import Path
import csv,statistics as st
def rows(p):
 with p.open() as f:return list(csv.reader(f))
for d in sorted(Path('.').glob('run.*'),key=lambda p:p.stat().st_mtime):
 if not (d/'score.csv').exists():continue
 s=rows(d/'score.csv')[1:]
 if len(s)!=4:continue
 hz=int((d/'hz').read_text())
 rates=[];updates=[];delay=[];switch=[];delta=[]
 for i in range(1,6):
  a=[list(map(float,r)) for r in rows(d/f'arc{i}.csv')]
  assert a[-1][0]>31.8
  a=[r for r in a if r[0]<30]
  dt=a[-1][0]-a[0][0]
  rates.append((len(a)-1)/dt)
  updates.append((len(set(r[4] for r in a))-1)/dt)
  sw=[r[1] for l,r in zip(a,a[1:]) if l[2]!=r[2]]
  assert len(sw)==5
  if i==1:ref=sw
  else:delta.extend(abs(x-y)*100 for x,y in zip(sw,ref))

 print(d,hz,*(round(v,3) for v in [min(rates),max(rates),st.mean(updates),st.mean(delta),min(float(r[1]) for r in s),st.mean(float(r[2]) for r in s),max(float(r[3]) for r in s),float(s[-1][2])]))