"""midpack.py <slug> <folder with the built level> <manifest.json> <out>: gives the middle level its own names and writes its mids.json entry."""
import sys,json,struct,shutil,os
slug,src,man,out=sys.argv[1:5]; os.makedirs(out,exist_ok=True); b=open(f'{src}/{slug}.lod0.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=b[20:20+n].decode().rstrip(' \0'); c=j.count(f'{slug}.weather.'); j=j.replace(f'{slug}.weather.',f'{slug}.mid.weather.').encode(); j+=b' '*(-len(j)%4); rest=b[20+n:]; o=b[:8]+struct.pack('<II',20+len(j)+len(rest),len(j))+b[16:20]+j+rest; open(f'{out}/{slug}.mid.glb','wb').write(o)
for k in '0m': shutil.copy2(f'{src}/{slug}.weather.{k}.ktx2',f'{out}/{slug}.mid.weather.{k}.ktx2')
g=json.loads(j); T={g['meshes'][q['mesh']]['name'] if 'name' in g['meshes'][q['mesh']] else q.get('name'):g['accessors'][g['meshes'][q['mesh']]['primitives'][0]['indices']]['count']//3 for q in g['nodes']}; m=json.load(open(man))['heroes'][slug]
e={slug:dict(file=f'heroes/{slug}.mid.glb',tris=sum(T.values()),kb=len(o)//1024,hash=m.get('hash') or str(m['lods'][0]['tris']))}; json.dump(e,open(f'{out}/mids.json','w')); print('map names changed',c,T,e)
