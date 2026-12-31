import json,base64,zlib
r=json.loads(open('run.WxRFrB/replay.html').read().split('let data=')[1].split(',ctx=')[0])
print('BEGIN'+base64.b64encode(zlib.compress(json.dumps([[round(x*1000) for x in row] for row in r[::10]]).encode())).decode()+'END')
