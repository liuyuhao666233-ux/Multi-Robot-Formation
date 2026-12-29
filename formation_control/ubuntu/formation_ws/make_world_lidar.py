"""Add three planar laser sensors and a cylinder to the existing V3 world."""
from pathlib import Path
import xml.etree.ElementTree as E
root=Path(__file__).resolve().parent
tree=E.parse(root/"formation_v3.sdf")
w=tree.getroot().find("world")
w.append(E.fromstring('<plugin filename="ignition-gazebo-sensors-system" name="ignition::gazebo::systems::Sensors"><render_engine>ogre2</render_engine></plugin>'))
for m in w.findall("model"):
    n=m.attrib["name"]
    if n not in ("car1","car2","car3"):continue
    link=m.find("link")
    link.append(E.fromstring(f'''<sensor name="lidar" type="gpu_lidar"><pose>0 0 .12 0 0 0</pose><topic>/{n}/scan</topic><always_on>true</always_on><update_rate>10</update_rate>
<lidar><scan><horizontal><samples>360</samples><resolution>1</resolution><min_angle>-3.14159265359</min_angle><max_angle>3.14159265359</max_angle></horizontal></scan><range><min>.12</min><max>10</max><resolution>.01</resolution></range></lidar></sensor>'''))
w.append(E.fromstring('''<model name="test_obstacle"><static>true</static><pose>3 0 .4 0 0 0</pose><link name="body"><collision name="collision"><geometry><cylinder><radius>.4</radius><length>.8</length></cylinder></geometry></collision><visual name="visual"><geometry><cylinder><radius>.4</radius><length>.8</length></cylinder></geometry><material><ambient>.8 .18 .15 1</ambient><diffuse>.8 .18 .15 1</diffuse></material></visual></link></model>'''))
tree.write(root/"formation_lidar.sdf",encoding="utf-8",xml_declaration=True)
