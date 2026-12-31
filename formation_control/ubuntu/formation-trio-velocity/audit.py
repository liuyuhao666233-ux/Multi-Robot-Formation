from score import *
for marker in sorted(Path('.').glob('run.*/mode'),key=lambda x:x.stat().st_mtime):
 d=marker.parent
 dx=float((d/'dx').read_text())
 rows,hz=read(d)
 sig=list(csv.reader(open(d/'signals.csv')))
 e=[];dr=[];head=[]
 for k in range(0,len(sig),3):
    a,b,c=[list(map(float,z)) for z in sig[k:k+3]]
    r=rows[min(len(rows)-1,round(a[0]*100))]
    for i,z in enumerate([b,c],1):
        dr.append(100*m.hypot(z[-2]-a[-2]-r[1+i*3]+r[1],z[-1]-a[-1]-r[2+i*3]+r[2]))
 for r in rows:
    e.extend(100*x for x in errors(r,dx)[:2])
    for i in (1,2):head.append(abs(m.degrees(m.remainder(r[3+i*3]-ref(r[0],*offsets(dx)[i])[0],2*m.pi))))
 print(d,marker.read_text().strip(),dx,*[round(x,3) for x in (hz,st.mean(e),max(e),max(head),max(dr),rows[e.index(max(e))//2][0],m.degrees(rows[1900][3]),m.degrees(rows[-1][3]))])
