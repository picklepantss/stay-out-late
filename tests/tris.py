import json,struct,sys
for f in sys.argv[1:]:
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); a=j['accessors']; t={}
    for m in j['meshes']:
        t[m['name']]=sum((a[p['indices']]['count'] if 'indices' in p else a[p['attributes']['POSITION']]['count'])//3 for p in m['primitives'])
    print(f.split('/')[-1], sum(t.values()), sorted(t.items(), key=lambda x:-x[1])[:9])
