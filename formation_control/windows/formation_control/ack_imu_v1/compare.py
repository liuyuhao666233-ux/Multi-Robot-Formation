from pathlib import Path
import csv,math,json,sys
def read(p):
    with p.open() as f:return [list(map(float,r)) for r in csv.reader(f) if r[0]!='stamp']
out=[]
for arg in sys.argv[1:]:
    d=Path(arg);r=read(d/'truth.csv')
    cs=[read(d/f'{i}.csv') for i in range(1,4)]
    assert all(a[-1][0]>31 for a in cs)
    assert all(abs(a[-1][5])<.02 for a in cs)
    assert all(r[-1][i]-r[0][i]>12 for i in (2,5,8))
    assert all(max(y[1]-x[1] for x,y in zip(a,a[1:]))<.15 for a in cs)
    assert r[-1][0]>=cs[0][0][1]+31.8
    t=cs[0][0][1]-cs[0][0][0]
    z=[p for p in r if 5<=p[0]-t<=30]
    g=[math.dist(p[i:i+2],p[i-3:i-1]) for p in z for i in (5,8)]
    err=[max(min(math.dist(p[i:i+2],q[2:4]) for q in r) for p in z if 8<=p[0]-t<=25) for i in (5,8)]
    loc=[math.dist(a[-1][2:4],min(r,key=lambda p:abs(a[-1][1]-p[0]))[i:i+2]) for a,i in zip(cs,[2,5,8])]
    name=(d/'mode').read_text().strip()
    print(name,d,[len(a) for a in cs],'end_pos_errors',*map(lambda x:round(x,4),loc),'track',*map(lambda x:round(x,4),err),'gap',round(min(g),4),round(max(g),4),'final_v',[round(a[-1][5],4) for a in cs])
    out.append(dict(name=name,r=[[round(x,4) for x in p] for p in r],t=t,err=err,loc=loc,g=g))
html="""<!doctype html><meta charset=utf-8><title>三车编队对照</title><style>body{background:#101e2c;color:#effaff;font:16px system-ui;width:min(94%,1120px);margin:3% auto}canvas{width:100%;background:#152d41;border-radius:12px}input{width:100%}p{color:#bcd2df}</style>
<h2>三车 S 弯 · Gazebo 世界位姿</h2><p>绿色 1 号　橙色 2 号　蓝色 3 号　｜　每格 1 m　｜　拖动时间轴同步回放</p>
<input type=range min=0 max=32 step=.05 value=32><output>32 s</output><main></main><script>
const runs=DATA,s=document.querySelector('input')
for(let a of runs.reverse()){
let m=document.querySelector('main'),h=document.createElement('p');m.append(h)
h.textContent=({raw:'轮速里程计',imu:'加入 IMU',history:'IMU + 前车轨迹'})[a.name]+'　领航车终点定位误差 '+(a.loc[0]*100).toFixed(1)+' cm　尾车最大轨迹偏差 '+(a.err[1]*100).toFixed(1)+' cm'
let c=document.createElement('canvas');c.width=1100;c.height=240;m.append(c);a.ctx=c.getContext('2d')}
function draw(){document.querySelector('output').textContent=s.value+' s'
for(let a of runs){let c=a.ctx;c.clearRect(0,0,1100,240);c.strokeStyle='#264357';for(let x=0;x<1100;x+=50)for(let y=0;y<240;y+=50)c.strokeRect(x,y,50,50)
for(let j of [2,1,0]){let x,y;c.strokeStyle=c.fillStyle=['#61edc6','#ffc35e','#80afff'][j];c.lineWidth=2;c.beginPath();for(let p of a.r){if(p[0]-a.t>+s.value)break;x=200+p[2+3*j]*50;y=200-p[3+3*j]*50;c.lineTo(x,y)}c.stroke();c.fillRect(x-6,y-5,12,10)}}}
s.oninput=draw;draw()</script>"""
Path('comparison.html').write_text(html.replace('DATA',json.dumps(out)))
