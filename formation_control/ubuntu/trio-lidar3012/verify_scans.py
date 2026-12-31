from pathlib import Path
import csv,math
for b in [Path('0'),Path('1')]:
 d=b/(b/'current').read_text().strip()
 print(d)
 data=[[],[],[]]
 for row in csv.reader(open(d/'ranges.csv')):
    assert len(row)==545
    data[int(row[1])].append(float(row[0]))
 for i,a in enumerate(data):
    gaps=[y-x for x,y in zip(a,a[1:])]
    print(i+1,len(a),round(len(gaps)/(a[-1]-a[0]),2),round(max(gaps),3))
