from pathlib import Path
s=Path('../validate10/node10.py').read_text()
s=s.replace('from paths import paced,end,clock','import json\nfrom pathlib import Path\nroot=Path(sys.argv[2])')
s=s[:s.index('end=8')]+'''def drive():
    try:
        stamp,v,b=json.loads((root/'drive').read_text())
        if time.monotonic()-stamp<.35:return True,v,b
    except (OSError,ValueError):pass
    return False,0.,0.
'''+s[s.index('seed=int'):]
s=s.replace('while time.monotonic()-start<180:', 'while rclpy.ok():').replace('        if t>end+6:break','').replace('speed,b=paced(t,p) if i==1 else follow(d,a,v)','armed,speed,b=drive()').replace('        if t>end+4:speed=0.','').replace('        m=Twist();','        if not armed:speed=b=0.\n        m=Twist();')
s=s[:s.index('        print(t,p[4]')]+'''        tmp=root/f"state{i}.tmp"
        tmp.write_text(json.dumps([time.monotonic(),t,p[0]-1.5*(i-1),p[1],p[2],p[3],d,b,armed]))
        tmp.replace(root/f'state{i}')
'''+s[s.index('finally:'):]
Path('car.py').write_text(s)
s=Path('../validate10/test.sh').read_text().replace('exec 9>.lock','export H=.27 D=1.5 DELAY=0 ROS_LOCALHOST_ONLY=1\nexec 9>.lock').replace('flock -w 8','flock -w 4')
s=s[:s.index('echo "$out";')]+'''echo "$out"
echo "$out" > current
'''+s[s.index('pids=()'):]
s=s[:s.index('sleep 1')]+'''python3 server.py "$out" >"$out/http.log" 2>&1 & pids+=($!)
sleep 3
for i in 1 2 3;do python3 car.py "$i" "$out" >"$out/$i.log" 2>&1 & pids+=($!);done
wait -n
'''
s=s.replace('trap cleanup EXIT','trap cleanup EXIT\ntrap "exit 0" HUP INT TERM')
Path('run.sh').write_text(s)
