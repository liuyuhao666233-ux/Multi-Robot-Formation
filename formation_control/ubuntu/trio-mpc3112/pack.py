from pathlib import Path
import csv,sys,json,zlib,base64,math,statistics
for name in sys.argv[1:]:
 b=Path(name);d=b/(b/'current').read_text().strip()
 read=lambda f:list(csv.reader(open(d/f)))
 clock=read('clock.csv')
 assert len(clock)==2700
 t0=float(clock[0][1])
 rows=[list(map(float,z[2:])) for z in read('truth.csv')[1:] if 0<=float(z[0])-t0<27]
 assert len(rows)==2700
 ms=[float(z[1]) for z in read('mpc.csv')]
 print(name,len(ms),round(statistics.mean(ms),3),round(max(ms),3))
 def frame(z):
    x,y,h=z[:3]
    return [round(x*10000) for x in z]+[round(10000*math.hypot(z[i]-x+s*math.sin(h),z[i+1]-y-s*math.cos(h))) for i,s in [(3,.9),(6,-.9)]]
 out=[frame(z) for z in rows]
 print('BEGIN'+base64.b64encode(zlib.compress(json.dumps([list(map(float,(b/'geometry').read_text().split())),out[::10],max(max(z[-2:]) for z in out),d.name]).encode())).decode()+'END')
