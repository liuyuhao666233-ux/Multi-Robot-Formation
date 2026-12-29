"""Generate a self-contained Fortress SDF arena with 3 4WD vehicles."""
from pathlib import Path
from formation_core import Pose
import os,random
rng=random.Random(int(os.getenv("FORMATION_SEED","1")))
SPAWNS=(Pose(0,0,0),Pose(rng.uniform(-3.8,-2.6),rng.uniform(1.7,2.6),0),Pose(rng.uniform(-3.8,-2.6),rng.uniform(-2.6,-1.7),0))

def inertia(m, ixx, iyy, izz):
    return f"<inertial><mass>{m}</mass><inertia><ixx>{ixx}</ixx><iyy>{iyy}</iyy><izz>{izz}</izz><ixy>0</ixy><ixz>0</ixz><iyz>0</iyz></inertia></inertial>"

def geom(kind, detail):
    return f"<geometry><{kind}>{detail}</{kind}></geometry>"

def material(c):
    return f"<material><ambient>{c} 1</ambient><diffuse>{c} 1</diffuse></material>"

def robot(index, p):
    name = f"car{index}"
    color = ("0.15 0.55 0.95", "0.2 0.8 0.35", "0.95 0.45 0.1")[index-1]
    box = geom("box", "<size>0.44 0.28 0.13</size>")
    parts = [f"""<model name="{name}"><pose>{p.x} {p.y} 0 0 0 {p.yaw}</pose>
    <link name="base"><pose>0 0 0.17 0 0 0</pose>{inertia(8,.065,.14,.18)}
      <collision name="chassis">{box}</collision>
      <visual name="chassis_visual">{box}{material(color)}</visual>
      <visual name="nose"><pose>0.17 0 0.077 0 0 0</pose>{geom("box","<size>0.08 0.12 0.024</size>")}{material("1 1 1")}</visual>
      <sensor name="imu" type="imu"><always_on>true</always_on><update_rate>50</update_rate><topic>/{name}/imu</topic></sensor>
      <sensor name="navsat" type="navsat"><always_on>true</always_on><update_rate>10</update_rate><topic>/{name}/fix</topic></sensor>
    </link>"""]
    joints = {"left": [], "right": []}
    for end, x in (("front",.16),("rear",-.16)):
        for side,y in (("left",.18),("right",-.18)):
            n=f"{end}_{side}"
            cylinder=geom("cylinder","<radius>0.09</radius><length>0.055</length>")
            parts.append(f"""<link name="{n}"><pose>{x} {y} 0.095 0 0 0</pose>
            {inertia(.55,.0012,.00223,.0012)}
            <collision name="tire"><pose>0 0 0 1.57079632679 0 0</pose>{cylinder}
              <surface><friction><ode><mu>0.9</mu><mu2>0.45</mu2></ode></friction></surface>
            </collision>
            <visual name="tire_visual"><pose>0 0 0 1.57079632679 0 0</pose>{cylinder}{material("0.07 0.07 0.09")}</visual>
            </link>
            <joint name="{n}_joint" type="revolute"><parent>base</parent><child>{n}</child>
              <axis><xyz>0 1 0</xyz><limit><lower>-1e16</lower><upper>1e16</upper><effort>20</effort><velocity>12</velocity></limit></axis>
            </joint>""")
            joints[side].append(f"<{side}_joint>{n}_joint</{side}_joint>")
    parts.append(f"""<plugin filename="ignition-gazebo-diff-drive-system" name="ignition::gazebo::systems::DiffDrive">
    {''.join(joints['left']+joints['right'])}
    <wheel_separation>0.36</wheel_separation><wheel_radius>0.09</wheel_radius>
    <topic>/{name}/cmd_vel</topic><odom_topic>/{name}/odom</odom_topic>
    <tf_topic>/{name}/tf</tf_topic><frame_id>{name}/odom</frame_id><child_frame_id>{name}/base</child_frame_id>
    <odom_publish_frequency>30</odom_publish_frequency>
    <max_linear_velocity>0.5</max_linear_velocity><min_linear_velocity>-0.35</min_linear_velocity>
    <max_angular_velocity>1.1</max_angular_velocity><min_angular_velocity>-1.1</min_angular_velocity>
    </plugin></model>""")
    return '\n'.join(parts)

world=f"""<?xml version="1.0"?>
<sdf version="1.8"><world name="formation">
  <physics name="physics" type="ignored"><max_step_size>0.002</max_step_size><real_time_factor>1</real_time_factor></physics>
  <plugin filename="ignition-gazebo-physics-system" name="ignition::gazebo::systems::Physics"/>
  <plugin filename="ignition-gazebo-user-commands-system" name="ignition::gazebo::systems::UserCommands"/>
  <plugin filename="ignition-gazebo-scene-broadcaster-system" name="ignition::gazebo::systems::SceneBroadcaster"/>
  <plugin filename="ignition-gazebo-imu-system" name="ignition::gazebo::systems::Imu"/>
  <plugin filename="ignition-gazebo-navsat-system" name="ignition::gazebo::systems::NavSat"/>
  <spherical_coordinates><surface_model>EARTH_WGS84</surface_model><world_frame_orientation>ENU</world_frame_orientation><latitude_deg>0</latitude_deg><longitude_deg>0</longitude_deg><elevation>0</elevation><heading_deg>0</heading_deg></spherical_coordinates>
  <light name="sun" type="directional"><pose>0 0 10 0 0 0</pose><diffuse>0.9 0.9 0.9 1</diffuse><direction>-0.5 0.2 -1</direction></light>
  <model name="ground"><static>true</static><link name="ground">
    <collision name="plane"><geometry><plane><normal>0 0 1</normal><size>80 80</size></plane></geometry></collision>
    <visual name="plane_visual"><geometry><plane><normal>0 0 1</normal><size>80 80</size></plane></geometry>{material("0.65 0.69 0.73")}</visual>
  </link></model>
  {''.join(robot(i,p) for i,p in enumerate(SPAWNS,1))}
</world></sdf>"""
Path(__file__).with_name("formation_assembly.sdf").write_text(world,encoding="utf-8")
