import sys
sys.path.insert(0,'0')
from score import *
print("id,dx,hz,updates,mean_cm,peak_cm,scan_mean_cm,scan_peak_cm,age_max_ms,min_points")
for i in range(2):
 for f in Path(str(i)).glob('run.*/dx'):
    d=f.parent
    rows,hz=read(d)
    dx=float(f.read_text())
    e=[v*100 for r in rows for v in errors(r,dx)[:2]]
    obs=[];ages=[];points=[]
    for t,now,j,stamp,n,x,y in csv.reader(open(d/'hits.csv')):
        r=rows[max(0,round(float(t)*100)-1)]
        k=int(j)*3
        obs.append(100*m.hypot(float(x)-r[k+1]+r[1],float(y)-r[k+2]+r[2]))
        ages.append(1000*(float(now)-float(stamp)));points.append(int(n))
    print(d,dx,hz,len(obs),*[round(x,4) for x in (st.mean(e),max(e),st.mean(obs),max(obs),max(ages),min(points))],sep=',')