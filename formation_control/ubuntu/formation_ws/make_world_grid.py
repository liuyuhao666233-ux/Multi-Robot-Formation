"""Build reproducible open, multi-obstacle or narrow-corridor scenes."""
import os,xml.etree.ElementTree as E
from pathlib import Path
root=Path(__file__).resolve().parent
scene=os.getenv("FORMATION_SCENE","multi")
tree=E.parse(root/"formation_lidar.sdf");w=tree.getroot().find("world")
for m in list(w.findall("model")):
    if m.get("name")=="test_obstacle":w.remove(m)
def add(name,x,y,kind,params):
    if kind=="cylinder":geom=f"<cylinder><radius>{params[0]}</radius><length>.8</length></cylinder>"
    else:geom=f"<box><size>{params[0]} {params[1]} .8</size></box>"
    w.append(E.fromstring(f'<model name="{name}"><static>true</static><pose>{x} {y} .4 0 0 0</pose><link name="body"><collision name="collision"><geometry>{geom}</geometry></collision><visual name="visual"><geometry>{geom}</geometry><material><ambient>.8 .2 .15 1</ambient><diffuse>.8 .2 .15 1</diffuse></material></visual></link></model>'))
if scene=="multi":
    add("obs1",2.7,0,"cylinder",(.38,))
    add("obs2",4.8,1.3,"cylinder",(.38,))
elif scene=="corridor":
    add("wall_left",4.1,1.17,"box",(3.6,.24))
    add("wall_right",4.1,-1.17,"box",(3.6,.24))
elif scene!="open":raise ValueError(scene)
tree.write(root/"formation_grid.sdf",encoding="utf-8",xml_declaration=True)
