import xml.etree.ElementTree as ET,sys
from plan import offsets
tree=ET.parse('base.sdf')
for i,(x,y) in enumerate(offsets(float(sys.argv[1])),1):
    tree.find(f"world/model[@name='car{i}']/pose").text=f'{x} {y} 0 0 0 0'
tree.find('world').append(ET.fromstring('<model name="block0"><static>true</static><pose>3.2 -0.9 .35 0 0 0</pose><link name="solid"><visual name="visual"><geometry><box><size>.32 0.35 .7</size></box></geometry></visual><collision name="collision"><geometry><box><size>.32 0.35 .7</size></box></geometry></collision></link></model>'))
tree.find('world').append(ET.fromstring('<model name="block1"><static>true</static><pose>7.5 2.27 .35 0 0 0</pose><link name="solid"><visual name="visual"><geometry><box><size>.32 2 .7</size></box></geometry></visual><collision name="collision"><geometry><box><size>.32 2 .7</size></box></geometry></collision></link></model>'))
tree.find('world').append(ET.fromstring('<model name="block2"><static>true</static><pose>7.5 -2.27 .35 0 0 0</pose><link name="solid"><visual name="visual"><geometry><box><size>.32 2 .7</size></box></geometry></visual><collision name="collision"><geometry><box><size>.32 2 .7</size></box></geometry></collision></link></model>'))
tree.find('world').append(ET.fromstring('<model name="block3"><static>true</static><pose>11 0.9 .35 0 0 0</pose><link name="solid"><visual name="visual"><geometry><box><size>.32 0.32 .7</size></box></geometry></visual><collision name="collision"><geometry><box><size>.32 0.32 .7</size></box></geometry></collision></link></model>'))
tree.write('trio.sdf')
