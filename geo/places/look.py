#!/usr/bin/env python3
"""Contact sheets of many views in the real app (runs on this Mac, renders on the forge).
  geo/places/look.py places [slug ...] [-o DIR] [--hour H] [--season S]      the `view` of each place
  geo/places/look.py tour <slug> [--every SEC] [-o DIR]                      a tour, one picture every SEC seconds with its own hour, season, weather and caption
Options: --size 640x360  --cols 5  --tag T  --only a,b  --skip a,b  --big (also keep the single pictures)"""
import json, os, subprocess, sys, shlex, random
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; F = str(ROOT / 'tools/forge')
a = sys.argv[1:]; o = {}; rest = []
i = 0
while i < len(a):
    if a[i] in ('--big',): o[a[i][2:]] = True
    elif a[i].startswith('-'): o[a[i].lstrip('-')] = a[i + 1]; i += 1
    else: rest.append(a[i])
    i += 1
w, h = [int(x) for x in o.get('size', '640x360').split('x')]; cols = int(o.get('cols', 5)); out = Path(o.get('o', '/private/tmp/claude-501/s/615895575180/scratchpad/places/pic')); out.mkdir(parents=True, exist_ok=True)
views = []
if rest[0] == 'list':   # a JSON file of { name, pos, look, fov, hour, season, weather }
    views = [dict(dict(fov=50, hour=15, season='autumn', weather='fair'), **v) for v in json.loads(Path(rest[1]).read_text())]
elif rest[0] == 'places':
    P = json.loads((ROOT / 'web/public/data/places.json').read_text())['places']
    for p in P:
        if (rest[1:] and p['slug'] not in rest[1:]) or not p['view']: continue
        v = p['view']; views.append(dict(name=p['slug'], pos=v['p'], look=v['l'], fov=v['fov'], hour=float(o.get('hour', v.get('hour', 15.2))), season=o.get('season', v.get('season', 'autumn')), weather=o.get('weather', 'fair')))
else:
    T = {t['slug']: t for t in json.loads((ROOT / 'web/public/data/tours.json').read_text())['tours']}[rest[1]]; step = float(o.get('every', 5))
    code = f"import('{ROOT}/geo/places/path.mjs').then(({{track}})=>{{const T=JSON.parse(require('fs').readFileSync(0));const o=[];T.shots.forEach((s,i)=>{{const f=track(s),n=Math.max(1,Math.round(s.seconds/{step}));for(let k=0;k<=n;k++){{const t=Math.min(s.seconds*k/n,s.seconds-1e-3),v=f(t);o.push({{shot:i,t,...v,season:s.season,weather:s.weather}})}}}});console.log(JSON.stringify(o))}})"
    for v in json.loads(subprocess.run(['node', '-e', code], input=json.dumps(T), capture_output=True, text=True, check=True).stdout):
        views.append(dict(name=f"{v['shot']+1}  {v['t']:.0f}s", pos=v['p'], look=v['l'], fov=v['fov'], hour=v['hour'], season=v['season'], weather=v['weather']))
if not views: sys.exit('no views')
if 'shots' in o: keep = {int(x) for x in o['shots'].split(',')}; views = [v for v in views if int(v['name'].split()[0]) in keep]
rid = f'places-{os.getpid()}-{random.randrange(9999)}'; d = f'/home/ubuntu/scratch/shots/{rid}'
ev = 'const W=' + json.dumps([v['weather'] for v in views]) + ';window.__pi=(window.__pi??-1)+1;__fa.setWeather(W[window.__pi]);'
job = dict(eval=ev, views=[{k: v[k] for k in ('pos', 'look', 'fov', 'hour', 'season')} for v in views], names=[f'{i:03d}' for i in range(len(views))], size=[w, h], dir=d, settle=int(float(o.get('settle', 25)) * 1000), timeout=240000, **{k: o[k] for k in ('only', 'skip', 'quality', 'flags') if k in o})
mk = '''
import json,sys,os
from PIL import Image,ImageDraw,ImageFont
d,cols,w,h=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); V=json.load(open(d+'/views.json')); f=sorted(x for x in os.listdir(d) if x[:3].isdigit() and x.endswith('.jpg'))
try: font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
except Exception: font=ImageFont.load_default()
per=cols*max(1,int(1500/(h*(1580/cols)/w)))
tw=1580//cols; th=round(tw*h/w)
for s in range(0,len(f),per):
    g=f[s:s+per]; R=(len(g)+cols-1)//cols; W=Image.new('RGB',(cols*tw,R*(th+20)),(20,20,20)); D=ImageDraw.Draw(W)
    for i,x in enumerate(g):
        X,Y=(i%cols)*tw,(i//cols)*(th+20); W.paste(Image.open(d+'/'+x).convert('RGB').resize((tw-3,th),Image.LANCZOS),(X,Y)); v=V[int(x[:3])]; D.text((X+4,Y+th+1),'%s  %.1fh %s'%(v['name'],v['hour'],v['season'][:3]),fill=(235,235,225),font=font)
    W.save(d+'/sheet%02d.jpg'%(s//per),quality=86)
'''
subprocess.run([F, 'run', f'mkdir -p {d} && cat > {d}/job.json'], input=json.dumps(job).encode(), stderr=subprocess.DEVNULL, check=True)
subprocess.run([F, 'run', f'cat > {d}/views.json'], input=json.dumps(views).encode(), stderr=subprocess.DEVNULL, check=True)
subprocess.run([F, 'run', f'cat > {d}/mk.py'], input=mk.encode(), stderr=subprocess.DEVNULL, check=True)
r = subprocess.run([F, 'run', f'node tools/shot.mjs shoot "$(cat {d}/job.json)" 2>&1 | tail -n {o.get("lines", 14)}; $GEO {d}/mk.py {d} {cols} {w} {h}; ls {d} | grep sheet'], stderr=subprocess.DEVNULL, capture_output=False)
tag = o.get('tag', rest[0] + ('-' + Path(rest[1]).stem if rest[0] in ('tour', 'list') else '')); loc = out / f'{tag}'; loc.mkdir(exist_ok=True)
for x in loc.glob('sheet*.jpg'): x.unlink()
subprocess.run(['bash', '-c', f'source /dev/null; IP=$({shlex.quote(F)} pull scratch/shots/{rid}/ {shlex.quote(str(loc))}/ 2>/dev/null)'])
if 'big' not in o:
    for x in loc.glob('[0-9][0-9][0-9]*.jpg'): x.unlink()
for x in ('job.json', 'views.json', 'mk.py'): (loc / x).unlink(missing_ok=True)
subprocess.run([F, 'run', f'rm -rf {d}'], stderr=subprocess.DEVNULL); print('->', loc, sorted(x.name for x in loc.glob('sheet*.jpg')))
