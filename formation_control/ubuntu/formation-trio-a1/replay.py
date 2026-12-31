import csv,sys,json
from pathlib import Path
d=Path(sys.argv[1])
with open(d/'clock.csv') as f:
 t,stamp=map(float,next(csv.reader(f)))
with open(d/'truth.csv') as f:
 next(f)
 rows=[[round(float(r[0])-stamp+t,3),*[round(float(v),5) for v in r[2:]]] for r in csv.reader(f) if stamp-t<=float(r[0])<stamp-t+54]
assert len(rows)>=5390
html="""<!doctype html><meta charset="utf-8"><title>三车变队 · Gazebo</title>
<style>body{background:#101c2b;color:#e4edf7;font:18px system-ui;max-width:1100px;margin:5vh auto;padding:2%}small{color:#87b8c9}canvas,input{width:100%}button{background:#b5e2ef;border:0;border-radius:6px;padding:10px 18px;margin-right:10px}p{font-variant-numeric:tabular-nums}</style>
<small>GAZEBO　/　A1　·　物理仿真轨迹回放</small><h2>三车动态变队　→</h2>
<canvas width="1100" height="490" id="c"></canvas>
<input type="range" min="0" value="0" id="bar"><p id="stat"></p>
<button onclick="play=!play">播放 / 暂停</button><button onclick="speed=speed==1?3:1;this.innerText=speed+'×'">1×</button>
<small>随领车移动的视窗　·　网格 0.5 m　·　车体为示意，位置与航向来自仿真记录</small>
<script>
let data=DATA,ctx=c.getContext('2d'),play=true,speed=1,k=0,last=performance.now();bar.max=data.length-1;bar.oninput=()=>{k=+bar.value;play=false};
function draw(now){
if(play)k=(k+(now-last)*speed/10)%data.length;last=now;let i=Math.floor(k),r=data[i];bar.value=i;
ctx.fillStyle='#162639';ctx.fillRect(0,0,1100,490);ctx.save();ctx.translate(760-r[1]*135,245);ctx.scale(135,-135);ctx.lineWidth=.006;ctx.strokeStyle='#365062';ctx.beginPath();
for(let u=-6;u<31;u+=.5){ctx.moveTo(u,-2);ctx.lineTo(u,2)}
for(let y=-2;y<=2;y+=.5){ctx.moveTo(-6,y);ctx.lineTo(31,y)}ctx.stroke();
let gap=99;for(let j=1;j<=7;j+=3){
for(let a=1;a<j;a+=3)gap=Math.min(gap,Math.hypot(r[a]-r[j],r[a+1]-r[j+1]));
ctx.strokeStyle=ctx.fillStyle=['#ffb769','#52dec6','#92adff'][(j-1)/3];ctx.lineWidth=.022;ctx.beginPath();
for(let n=Math.max(0,i-1000);n<=i;n+=3)ctx.lineTo(data[n][j],data[n][j+1]);ctx.stroke();
ctx.save();ctx.translate(r[j],r[j+1]);ctx.rotate(r[j+2]);ctx.fillRect(-.09,-.115,.54,.23);ctx.fillStyle='#0c1929';ctx.fillRect(.26,-.095,.07,.19);for(let x of [0,.36])for(let y of [-.14,.14])ctx.fillRect(x-.055,y-.024,.11,.048);
ctx.scale(1,-1);ctx.font='bold .14px sans-serif';ctx.fillText(1+(j-1)/3,.075,.05);ctx.restore()}
ctx.restore();stat.textContent=r[0].toFixed(2)+' s　｜　最近参考点间距 '+gap.toFixed(3)+' m　｜　2 号横向 '+r[5].toFixed(2)+' m　｜　3 号横向 '+r[8].toFixed(2)+' m';requestAnimationFrame(draw)}
requestAnimationFrame(draw)</script>"""
(d/'replay.html').write_text(html.replace('DATA',json.dumps(rows)))
