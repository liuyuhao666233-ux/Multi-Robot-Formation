import xml.etree.ElementTree as ET,sys
from plan import offsets
tree=ET.parse('base.sdf')
for i,(x,y) in enumerate(offsets(float(sys.argv[1])),1):
    tree.find(f"world/model[@name='car{i}']/pose").text=f'{x} {y} 0 0 0 0'
tree.write('trio.sdf')
