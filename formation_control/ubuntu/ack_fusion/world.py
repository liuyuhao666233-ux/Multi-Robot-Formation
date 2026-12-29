from xml.etree import ElementTree as ET
def link(name,x,y,z,shape='',rot=0,m=.1,I=.00025):
    geo=f'<geometry>{shape}</geometry>' if shape else ''
    body=f'<collision name="c">{geo}</collision><visual name="v">{geo}</visual>' if shape else ''
    return f'<link name="{name}"><pose>{x} {y} {z} {rot} 0 0</pose><inertial><mass>{m}</mass><inertia><ixx>{I}</ixx><iyy>{I}</iyy><izz>{I}</izz></inertia></inertial>{body}</link>'
def joint(n,a,b,axis,limits=''):
    return f'<joint name="{n}" type="revolute"><parent>{a}</parent><child>{b}</child><axis><xyz expressed_in="__model__">{axis}</xyz>{limits}</axis></joint>'
def car(i,x):
    s=f'<model name="car{i}"><pose>{x} 0 0 0 0 0</pose>'+link('base',.18,0,.125,'<box><size>.54 .215 .07</size></box>',0,3,.06)
    for a,y in [('l',.14),('r',-.14)]:
        s+=link(a,.36,y,.065)+joint('steer'+a,'base',a,'0 0 1','<limit><lower>-.65</lower><upper>.65</upper><effort>10</effort></limit>')
        for k,u,parent in [('rear',0,'base'),('front',.36,a)]:
            s+=link(k+a,u,y,.065,'<cylinder><radius>.065</radius><length>.04</length></cylinder>',-1.570796327)+joint(k+a+'j',parent,k+a,'0 1 0')
    return s+f"""<plugin filename="ignition-gazebo-ackermann-steering-system" name="ignition::gazebo::systems::AckermannSteering">
    <left_joint>rearlj</left_joint><right_joint>rearrj</right_joint>
    <left_steering_joint>steerl</left_steering_joint><right_steering_joint>steerr</right_steering_joint>
    <wheel_base>0.36</wheel_base><wheel_separation>0.28</wheel_separation><kingpin_width>0.28</kingpin_width><wheel_radius>0.065</wheel_radius><steering_limit>0.489</steering_limit>
    <topic>/car{i}/cmd_vel</topic><odom_topic>/car{i}/odom</odom_topic><odom_publish_frequency>50</odom_publish_frequency></plugin></model>"""
s="""<sdf version="1.8"><world name="convoy"><light name="sun" type="directional"><direction>0.1 0 -1</direction><diffuse>1 1 1 1</diffuse></light><model name="floor"><static>true</static>"""+link('floor_link',0,0,-.05,'<box><size>60 30 .1</size></box>')+'</model>'+''.join(car(i,x) for i,x in enumerate([0,-1.7,-3.05],1))+'</world></sdf>'
ET.fromstring(s)
open('convoy.sdf','w').write(s)
root=ET.fromstring(s)
w=root.find('world')
ET.SubElement(ET.SubElement(w,"physics",name="physics",type="ignored"),"real_time_factor").text="2.0"
for name in ['Physics','UserCommands','SceneBroadcaster','Imu']:
    file={'UserCommands':'user-commands','SceneBroadcaster':'scene-broadcaster'}.get(name,name.lower())
    ET.SubElement(w,'plugin',filename='ignition-gazebo-'+file+'-system',name='ignition::gazebo::systems::'+name)
for i in range(1,4):
    w.find(f"model[@name='car{i}']/link[@name='base']").append(ET.fromstring(f'<sensor name="imu" type="imu"><always_on>true</always_on><update_rate>50</update_rate><topic>/car{i}/imu</topic></sensor>'))
ET.ElementTree(root).write('convoy.sdf')
