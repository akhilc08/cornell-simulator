"""Write gen/trees/species.json from the raw trees, the palettes and the texture facts, and pack the models. usage: kit.py [--nopack] [species...]"""
import sys, os, json, glob, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from species import SPECIES; from palette import P
H = os.path.expanduser('~/'); RAW = H + 'scratch/trees/raw/'; TEX = H + 'scratch/trees/tex/'; OUT = H + 'far-above/web/public/gen/trees/'
import cv2, numpy as np
MEAN = {}
def mean(l):
    if l not in MEAN: x = cv2.imread(f'{TEX}{l}_0a.0.png', -1).astype(float) / 255; c = x[..., 2::-1][x[..., 3] > .5]; MEAN[l] = [round(float(v), 4) for v in (((c + .055) / 1.055) ** 2.4).mean(0)]
    return MEAN[l]
a = [x for x in sys.argv[1:] if x != '--nopack']; files = []; S = {}
for k, s in SPECIES.items():
    v = []
    for i in range(len(s['v'])):
        f = f'{k}_{i + 1}'
        if os.path.exists(f'{RAW}{f}.json') and os.path.exists(f"{TEX}{s['leaf']}.json"):
            v.append(json.load(open(f'{RAW}{f}.json')))
            if not a or k in a: files.append(f)
    if v: m = json.load(open(f"{TEX}{s['leaf']}.json")); S[k] = dict(name=s['name'], latin=s['latin'], kind=s['kind'], evergreen=bool(s['kind'] == 'conifer' or s.get('evergreen')), leaf=s['leaf'], bark=s['bark'], variants=v, palette=dict(P[k], lum=m['lum'], mean=mean(s['leaf'])))
imp = json.load(open(OUT + 'impostors.json')) if os.path.exists(OUT + 'impostors.json') else dict(layers={})
rows = []
for k, s in S.items():
    own = [v for v in s['variants'] if v['file'] in imp['layers']]
    for v in s['variants']:
        o = v if v in own else min(own, key=lambda q: abs(q['h'] / q['r'] - v['h'] / v['r']) + .02 * abs(q['h'] - v['h'])) if own and v['form'] != 'hedge' else None; v['impostor'] = len(rows) if o else -1
        if o: rows.append([imp['layers'][o['file']], round(v['r'] / o['r'], 4), round(v['h'] / o['h'], 4)])
if '--nopack' not in sys.argv:
    for i in range(0, len(files), 12): subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pack.mjs'), *files[i:i + 12]], check=True)
json.dump(dict(version=2, impostor=dict({k: v for k, v in imp.items() if k != 'layers'}, rows=rows), species=S), open(OUT + 'species.json', 'w'), separators=(',', ':')); print(len(S), 'species,', sum(len(s['variants']) for s in S.values()), 'variants')
