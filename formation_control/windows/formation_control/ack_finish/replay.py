import csv,json,sys
from pathlib import Path
def get(d):
    r=list(csv.reader(open(Path(d)/'truth.csv')))[1:]
    start=float(next(csv.reader(open(Path(d)/'1.csv')))[1])
    return [[round(float(p[0])-start,3)]+[round(float(x),5) for x in p[1:]] for p in r]
s="""<!doctype html><meta charset=utf-8><title>编队回正对比</title><style>body{margin:3% auto;width:94%;max-width:1100px;background:#101e2b;color:#effaff;font:16px system-ui}canvas{width:100%;background:#163044;border-radius:12px}input{width:85%;accent-color:#62dfc4}p{color:#b3cedd}button{padding:8px 20px;border:0;border-radius:6px;background:#62dfc4}</style>
<h2>三车出弯回正 · Gazebo 轨迹</h2><p>虚线为目标车道 Y = 2.75 m　箭头为实际车头方向　拖动可回看</p>
<button>重播</button> <input type=range min=0 max=42 step=.05 value=42><main></main><script>
let rows=DATA,s=document.querySelector('input'),timer
let cards=rows.map((r,i)=>{let m=document.querySelector('main'),p=document.createElement('p'),c=document.createElement('canvas');m.append(p,c);c.width=1150;c.height=235;return [p,c.getContext('2d')]})
function draw(){rows.forEach((r,i)=>{let [h,c]=cards[i],p=r.findLast(q=>q[0]<=+s.value)||r[0];h.textContent=(i?'回正后':'原方案')+'　'+p[0].toFixed(1)+' s　车头角度（1 / 2 / 3 号） '+[4,7,10].map(j=>(p[j]*180/Math.PI).toFixed(2)+'°').join('  /  ')
c.clearRect(0,0,1150,235);c.strokeStyle='#7394ad';c.setLineDash([6,6]);c.beginPath();c.moveTo(0,72);c.lineTo(1150,72);c.stroke();c.setLineDash([])
for(let j of [2,1,0]){let k=2+j*3;c.strokeStyle=c.fillStyle=['#60e2c2','#ffbd54','#84aeff'][j];c.lineWidth=2;c.beginPath();for(let q of r){if(q[0]>p[0])break;c.lineTo(150+43*q[k],190-43*q[k+1])}c.stroke();c.save();c.translate(150+43*p[k],190-43*p[k+1]);c.rotate(-p[k+2]);c.fillRect(-5,-7,24,14);c.fillStyle='#071828';c.font='bold 14px sans-serif';c.fillText('➜',0,5);c.restore()}})}
s.oninput=()=>{clearInterval(timer);draw()};document.querySelector('button').onclick=()=>{clearInterval(timer);s.value=0;timer=setInterval(()=>{s.value=+s.value+.1;draw();if(+s.value>=42)clearInterval(timer)},50)};draw()</script>"""
Path('finish.html').write_text(s.replace('DATA',json.dumps([get(x) for x in sys.argv[1:]])))
