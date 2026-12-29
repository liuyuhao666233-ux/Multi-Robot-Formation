from pathlib import Path
import xml.etree.ElementTree as ET
base=Path('../pad11')
tree=ET.parse(base/'radar.sdf'); w=tree.find('world')
for i in [4,5]:
 m=ET.fromstring(ET.tostring(w.find("model[@name='car3']"),encoding='unicode').replace('car3','car'+str(i)))
 m.find('pose').text=f'{-1.5*(i-1)} 0 0 0 0 0'
 w.append(m)
tree.write('radar.sdf')
for f in 'control.py channel.py car.py run.sh stop.sh server.py Start.cmd Stop.cmd index.html check.cjs keys.cjs'.split():
 s=(base/f).read_text().replace('18761','18762').replace('pad11','pad12').replace('ready[123]','ready[12345]').replace('len(flags)<3','len(flags)<5').replace('[1,2,3]','[1,2,3,4,5]').replace('in 2 3;','in 2 3 4 5;').replace('in 1 2 3;','in 1 2 3 4 5;').replace('90 + $$','50 + $$').replace('length===3','length===5').replace('length:3','length:5').replace('三车','五车').replace('GAZEBO / 03','GAZEBO / 05').replace("'03 跟随'","'03 跟随','04 跟随','05 尾车'").replace("'#8fb3ff'","'#8fb3ff','#e297ff','#ff907e'").replace('historyXY=[[],[],[]]','historyXY=[[],[],[],[],[]]').replace('repeat(3,1fr)','repeat(auto-fit,minmax(155px,1fr))')
 if f=='index.html':
    s=s.replace('525+65*(v-cars[0][2])','525+43*(v-cars[2][2])').replace('200-65*(v-cars[0][3])','200-43*(v-cars[2][3])').replace('Math.floor(cars[0]', 'Math.floor(cars[2]').replace('i=-9;i<=9','i=-13;i<=13').replace('领车居中','3 号车居中')
 Path(f).write_text(s)
s=Path('../ack10/truth.py').read_text().replace('"car3")','"car3","car4","car5")').replace('len(poses)!=3','len(poses)!=5').replace('range(1,4)','range(1,6)')
Path('truth.py').write_text(s)
s=Path('car.py').read_text().replace('        armed,speed,b=drive()', '''        if t>=30:break
        turn=1 if 4<=t<7 or 10<=t<13 else -1 if 7<=t<10 or 13<=t<16 else 0
        armed,speed,b=True,.65 if t<26 else 0.,radians(13)*turn''').replace('        tmp=root/f"state','        print(t,p[4],p[3],b,sep=",",flush=True)\n        tmp=root/f"state')
Path('trial.py').write_text(s)
s=Path('run.sh').read_text().replace('python3 server.py "$out"','python3 truth.py "$out/truth.csv"').replace('python3 car.py','python3 trial.py').replace('>"$out/$i.log" 2>&1','>"$out/$i.csv" 2>"$out/$i.log"').replace('wait -n','for i in 1 2 3 4 5; do wait -n; done')
Path('trial.sh').write_text(s)
