import sys,random
sys.path.insert(0,'0')
from score import *
groups={}
out=open('results.csv','w')
print('run,dx_m,method,seed,mean_cm,peak_cm,peak_heading_deg,pass_2cm,peak_time_s,min_center_m,over_2cm_s',file=out)
for root in [Path(str(i)) for i in range(5)]+[Path('../trio-fusion3012')/str(i) for i in range(5)]:
 for f in sorted(root.glob('run.*/mode')):
    d=f.parent
    dx=float((d/'dx').read_text())
    method=f.read_text().strip()
    if method=='B':continue
    if method not in ('C','D','E'):
        if float(method)!=2:continue
        method='A'
    else:
        gains=[float(z.split()[1]) for z in (d/'gain').read_text().splitlines()]
        assert len(gains)==38
        p=0
        for j,k in enumerate(gains):
            p+=(.0009 if method=="E" else 1/64) if j else 0
            assert abs(k-(.2 if method=='B' else p/(1+p)))<1e-6
            p*=1-k
    sig=2
    seed=30120+int(root.name)
    r,hz=read(d)
    for ts in [[x[0] for x in r],[float(z[0]) for z in csv.reader(open(d/'clock.csv'))]]:
        assert len(ts)==3800 and all(abs(x-i*.01)<.002 for i,x in enumerate(ts)),d
    if sig:
        rng=random.Random(seed)
        data=list(csv.reader(open(d/'noise.csv')))
        assert len(data)==152,d
        for i,(t,j,k,e) in enumerate(data):
            assert abs(float(t)-i//4)<.002 and int(j)==1+i%4//2 and int(k)==i%2 and float(e)==rng.gauss(0,sig/100),d
    errs=[errors(z,dx) for z in r]
    e=[v*100 for z in errs for v in z[:2]]
    h=max(abs(m.degrees(m.remainder(z[3+3*i]-ref(z[0],*offsets(dx)[i])[0],2*m.pi))) for z in r for i in (1,2))
    a=st.mean(e),max(e),h,int(max(e)<=2)
    groups.setdefault((method,dx),[]).append(a)
    print(d,dx,method,seed,*a,r[e.index(max(e))//2][0],min(z[2] for z in errs),sum(max(z[:2])>.02 for z in errs)/100,sep=',',file=out)
for key,g in sorted(groups.items()):
 a,b,c,q=zip(*g)
 print(*key,len(g),*[round(x,4) for x in (st.mean(a),max(b),max(c),sum(q),min(b))])
