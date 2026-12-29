import xml.etree.ElementTree as E
tree=E.parse('convoy.sdf')
w=tree.find('world')
w.find('physics/real_time_factor').text='1'
w.append(E.fromstring('<plugin filename="ignition-gazebo-sensors-system" name="ignition::gazebo::systems::Sensors"><render_engine>ogre2</render_engine></plugin>'))
for i in range(1,4):
 link=w.find(f"model[@name='car{i}']/link[@name='base']")
 link.append(E.fromstring('<visual name="reflector"><pose>-.18 0 .105 0 0 0</pose><geometry><cylinder><radius>.085</radius><length>.18</length></cylinder></geometry></visual>'))
 if i>1:
    link.append(E.fromstring(f"""<sensor name="local" type="gpu_lidar"><pose>.18 0 .13 0 0 0</pose><topic>/car{i}/scan</topic><always_on>true</always_on><update_rate>15</update_rate>
<lidar><scan><horizontal><samples>321</samples><resolution>1</resolution><min_angle>-1.3962634</min_angle><max_angle>1.3962634</max_angle></horizontal></scan><range><min>.12</min><max>2.1</max><resolution>.002</resolution></range></lidar></sensor>"""))
tree.write('radar.sdf')
for sensor in w.findall(".//sensor[@name='local']"):
    sensor.find('pose').text='-.03 0 .13 0 0 0'
tree.write('center.sdf')
