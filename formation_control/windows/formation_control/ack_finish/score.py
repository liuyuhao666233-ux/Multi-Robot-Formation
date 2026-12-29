import csv,sys,math,pathlib
for arg in sys.argv[1:]:
 d=pathlib.Path(arg)
 r=[list(map(float,a)) for a in list(csv.reader(open(d/'truth.csv')))[1:]]
 p=r[-1];ok=True
 print(arg)
 for j,i in enumerate([2,5,8],1):
    c=list(csv.reader(open(d/f'{j}.csv')))
    gap=math.dist(p[i:i+2],p[i-3:i-1]) if j>1 else 1.5
    drift=max(math.dist(q[i:i+2],p[i:i+2]) for q in r if q[0]>=p[0]-1)
    print(j,len(c),*[round(v,5) for v in (p[i],p[i+1],math.degrees(p[i+2]),gap,drift)],'est',c[-1][2:5])
    ok &= abs(p[i+1]-2.75)<.05 and abs(math.degrees(p[i+2]))<2 and abs(gap-1.5)<.05 and drift<.001 and p[i]>14
 print('PASS',ok)
