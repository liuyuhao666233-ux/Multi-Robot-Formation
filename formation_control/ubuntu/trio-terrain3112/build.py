from pathlib import Path
import shutil,json
b=Path('v3_side');root=Path('../trio-terrain3112');root.mkdir()
shutil.copy(__file__,root/'build.py')
s=(b/'drive.py').read_text().replace('box=None','box=[]')
a=s.index('                # Estimate');z=s.index('                sol=True',a)
s=s[:a]+"""                # Extract separate front faces in the shared odometry frame.
                cloud=[]
                for j in range(3):
                    h=yaw[j+1]; c=m.cos(h); sn=m.sin(h)
                    for X,Y in supported(j):
                        x=(X+.36)*c-Y*sn+pos[j][0]
                        y=(X+.36)*sn+Y*c+pos[j][1]
                        if x>pos[0][0]+1.15:cloud.append((x,y))
                box=[r for r in box if r[0]>pos[0][0]-.85]
                while len(cloud)>=5:
                    front=min(x for x,y in cloud)
                    face=sorted(y for x,y in cloud if x<front+.115)
                    cloud=[(x,y) for x,y in cloud if x>=front+.115]
                    if len(face)<5:continue
                    groups=[[]]
                    for y in face:
                        if groups[-1] and y-groups[-1][-1]>.14:groups.append([])
                        groups[-1].append(y)
                    for g in groups:
                        if len(g)<5 or g[-1]-g[0]<.06:continue
                        lo,hi=g[0]-.025,g[-1]+.025
                        for ix,(bx,by,w) in enumerate(box):
                            if abs(bx-front-.16)<.4 and abs(by-(lo+hi)/2)<w/2+(hi-lo)/2+.12:
                                lo=min(lo,by-w/2);hi=max(hi,by+w/2)
                                box[ix]=(bx,(lo+hi)/2,hi-lo);break
                        else:box.append((front+.16,(lo+hi)/2,hi-lo))
"""+s[z:]
plan=(b/'plan.py').read_text().replace('    if box:\n        bx,by,w=box','    for bx,by,w in box:').replace('T=27.','T=31.')
gate=lambda x,h:[(x,h+1,2),(x,-h-1,2)]
cases={'zig':[(3.2,.9,.36),(6.9,-.9,.36),(10.6,.9,.36)],'gate':gate(4,1.27)+gate(6,1.27),'mix':[(3.2,-.9,.35)]+gate(7.5,1.27)+[(11,.9,.32)],'stop':[(3,.9,.35)]+gate(8,.75),'offset':[(3.4,2.05,2.66),(8.3,-2.05,2.66)]}
for i,(name,geom) in enumerate(cases.items()):
 d=root/name;d.mkdir()
 for n in ['base.sdf','batch','front.py','libRecorder.so']:shutil.copy(b/n,d)
 (d/'drive.py').write_text(s);(d/'plan.py').write_text(plan)
 (d/'run.sh').write_text((b/'run.sh').read_text().replace('DOMAIN_ID=75','DOMAIN_ID='+str(85+i)))
 spawn=(b/'spawn.py').read_text()
 line=next(l for l in spawn.splitlines() if 'block' in l)
 blocks=[line.replace('block','block'+str(j)).replace('3 0.9 .35',f'{x} {y} .35').replace('.32 0.36',f'.32 {w}') for j,(x,y,w) in enumerate(geom)]
 (d/'spawn.py').write_text(spawn.replace(line,'\n'.join(blocks)))
 (d/'geometry').write_text(json.dumps(geom))
(root/'launch').write_text('for i in zig gate mix stop offset;do (cd $i; bash batch >log 2>&1) & done; wait\n')