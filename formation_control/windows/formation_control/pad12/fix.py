from pathlib import Path
import shutil
for name in ['car.py','server.py','index.html']:
 p=Path(name)
 orig=Path('before_timeout_fix')/name
 orig.parent.mkdir(exist_ok=True)
 if not orig.exists():shutil.copy2(p,orig)
 s=orig.read_text()
 if name=='car.py':
    s=s.replace('def drive():','''fault_file=root/f"halt{i}"
def paused(reason):
    pub.publish(Twist())
    if not fault_file.exists():
        fault_file.write_text(reason)
        (root/'latched').touch()
        print(time.monotonic(),i,reason,flush=True)
    (root/'drive').unlink(missing_ok=True)
def drive():
    if (root/'latched').exists():return False,0.,0.''')
    s=s.replace('            if t0 is not None or time.monotonic()-start>15:',"""            if t0 is not None:
                paused('odom')
                continue
            if time.monotonic()-start>15:""").replace('            if t0 is not None or time.monotonic()-start>20:',"""            if t0 is not None:
                paused('scan' if q is None or p[4]-seen>.35 else 'speed')
                continue
            if time.monotonic()-start>20:""")
    s=s.replace('        t=p[4]-t0','''        if fault_file.exists():
            if i>1 and (p[4]-seen>.14 or p[4]-vtime>.16):
                pub.publish(Twist())
                continue
            fault_file.unlink(missing_ok=True)
            print(time.monotonic(),i,'received fresh data',flush=True)
        t=p[4]-t0''')
    if Path('testing').exists():s=s.replace('    stamp=m.header','    if i==3 and (root/"simulate_loss").exists():return\n    stamp=m.header')
 elif name=='server.py':
    s=s.replace('    if now-last>.35 or not cars:stop()',"""    faults=[]
    for f in root.glob('halt[1-5]'):
        try:faults.append([f.name[-1],f.read_text()])
        except FileNotFoundError:pass
    latch=root/'latched'
    if now-last>.35 or not cars or faults or latch.exists():stop()""").replace("elif op=='arm' and cars and not token:","""elif op=='arm' and cars and not token and not faults:
        latch.unlink(missing_ok=True)
        if any(root.glob('halt[1-5]')):
            latch.touch()
            return dict(cars=[],active=False)""").replace('return dict(cars=cars,active=',"return dict(faults=faults,latched=latch.exists(),cars=cars,active=")
 else:
    s=s.replace(' draw(r.cars)',""" if(r.faults?.length){
    $('link').textContent='保护停车'
    $('status').textContent=r.faults.map(([i,f])=>i+' 号车'+({scan:'雷达观测',speed:'前车速度',odom:'里程计'}[f]||'信号')+'超时').join(' · ')
 }else if(r.latched){$('status').textContent=connected?'观测恢复 · 松开所有按键，再按住空格或 L1':'保护停车 · 正在等待传感器'}
 draw(r.cars)""")
 p.write_text(s)
