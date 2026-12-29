import csv,sys,math,pathlib
d=pathlib.Path(sys.argv[1])
def load(f,skip=0):
    return [list(map(float,r)) for r in list(csv.reader(open(d/f)))[skip:] if len(r)>=9]
c=[load(str(i)+'.csv') for i in range(1,4)]
r=load('truth.csv',1)
print('rows',*[len(a) for a in c],len(r))
for a in c:
    if a:print('end',*[round(x,3) for x in a[-1]])
if not r or not all(c):quit()
t=c[0][0][1]-c[0][0][0]
print('truth',r[0],r[-1])
z=[a for a in r if 5<=a[0]-t<=30]
for i in (5,8):
    g=[math.dist(a[i:i+2],a[i-3:i-1]) for a in z]
    print('gap min/max',min(g),max(g))
    print('track peak',max(min(math.dist(a[i:i+2],b[2:4]) for b in r) for a in z if 8<=a[0]-t<=25))
print('min center',min(a[1] for a in r),'leader y span',max(a[3] for a in r)-min(a[3] for a in r))
