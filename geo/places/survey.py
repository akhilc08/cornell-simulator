#!/usr/bin/env python3
"""Heights and first viewpoints for every place, on the forge: $GEO geo/places/survey.py [slug ...]
Reads web/public/data/places.json (positions), cards.txt (`view` lines), writes geo/places/heights.json and views.json.
view line:  `from 235 at 60 up 1.7 fov 45 aim .4`  (camera seen from the place at that compass bearing, metres away, metres above ground, where to aim as a share of the height)
       or:  `cam e n z look e n z fov 50`  (z may be +1.7 for metres above the ground)"""
import json, re, sys
import numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from world import World, ROOT
from build import cards
HERE = Path(__file__).resolve().parent; W = World()
P = json.loads((ROOT / 'web/public/data/places.json').read_text())['places']; I = {b['slug']: b for b in json.loads((ROOT / 'data/refs/index.json').read_text())}; C = {c['slug']: c for c in cards()}
H = json.loads((HERE / 'heights.json').read_text()) if (HERE / 'heights.json').exists() else {}
V = json.loads((HERE / 'views.json').read_text()) if (HERE / 'views.json').exists() else {}
r1 = lambda x: round(float(x), 1)
inside = lambda p: -1490 < p['e'] < 1990 and -1490 < p['n'] < 1490

def height(p):
    e, n = p['e'], p['n']; b = I.get(p['slug'])
    if not inside(p): return dict(z=116.5 if p['kind'] == 'lake' else None, top=122 if p['kind'] == 'lake' else None)
    z = float(W.at(W.ground, e, n)); k = p['kind']
    if b:
        z = b['origin'][2]; t = b['top_above_ground']
        t = t if t and t > 6 else {'cis-building': 21, 'ginsburg-hall': 19, 'hu-shih-hall': 17, 'mcclintock-hall': 17}.get(p['slug'], 15)
        return dict(z=r1(z), top=r1(z + t))
    near = lambda a, r: float(np.nanmax(W.win(a, e, n, r)))
    top = {'statue': z + 4.5, 'gate': near(W.dsm, 4), 'building': near(W.dsm, 6), 'residence': near(W.dsm, 6), 'bridge': near(W.dsm, 3) + 1, 'falls': near(W.dtm, 40), 'gorge': near(W.dtm, 45), 'lake': z + 3, 'vanished': z + 12, 'garden': z + 6}.get(k, z + 6)
    if p['slug'] == 'cornell-chimes': z, top = 243.9, 294.6
    return dict(z=r1(z), top=r1(max(top, z + 3)))

def stand(e, n, up):
    """Height for a camera, or None where nobody can be: inside a house, in leaves, in the water, on a cliff edge."""
    g = float(W.at(W.ground, e, n)); s = W.win(W.solid, e, n, 1.5)
    if not s.size or W.win(W.house, e, n, 1.5).any() and s.max() > g + up - 1.5: return None
    if W.trunk([[e, n]])[0] < 1.2: return None
    q = W.win(W.dtm, e, n, 1.2)
    if up < 4 and q.max() - q.min() > 1.2: return None
    if W.crown([[e, n, g + up]])[0] < 1.0: return None
    return g + up

def find(p, h):
    """Best place to stand: sees most of the thing, not too close, light on the side we look at, eye level if at all possible."""
    e, n, z, top = p['e'], p['n'], h['z'], h['top']; b = I.get(p['slug']); hh = max(top - z, 3)
    if b:
        a = np.radians(b['rotation'] or 0); hw, hd = b['size'][0] / 2, b['size'][1] / 2; ux, uy = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
    else: hw = hd = {'statue': 1.2, 'gate': 4, 'garden': 14, 'quad': 40, 'vanished': 12, 'building': 10, 'residence': 12}.get(p['kind'], 8); ux, uy = np.array([1., 0]), np.array([0., 1])
    best = None
    for up in ((1.7,) if p['kind'] == 'statue' else (1.7, 5, 11, 20)):
        for az in range(0, 360, 10):
            v = np.array([np.sin(np.radians(az)), np.cos(np.radians(az))]); side = np.array([-v[1], v[0]]); wide = abs(ux @ side) * hw + abs(uy @ side) * hd; deep = abs(ux @ v) * hw + abs(uy @ v) * hd
            for k in (1.15, 1.5, 1.95, 2.5, 3.2):
                D = deep + k * max(wide, hh * .8, 3.2); ce, cn = e + v[0] * D, n + v[1] * D
                if not (-1450 < ce < 1950 and -1450 < cn < 1450): continue
                cz = stand(ce, cn, up)
                if cz is None: continue
                q = np.array([[*(np.array([e, n]) + side * wide * f + v * deep * .9), z + hh * g] for f in (-.85, -.45, 0, .45, .85) for g in (.15, .4, .65, .92)])
                see = W.sees([ce, cn, cz], q, skip=1.5).mean(); lit = np.cos(np.radians(az - 225))
                ang = 2 * np.degrees(np.arctan(max(wide / 1.55, hh * .62) / max(D - deep, 1))); fov = float(np.clip(ang * 1.18, 26, 62))
                s = see + .10 * lit - .05 * abs(k - 1.7) - {1.7: 0, 5: .16, 11: .26, 20: .38}[up] - .012 * max(0, ang * 1.18 - 62)
                if best is None or s > best[0]: best = (s, see, ce, cn, cz, fov, az, D, up)
    if not best: return None
    s, see, ce, cn, cz, fov, az, D, up = best
    aim = z + hh * (.42 if up < 4 else .3)
    return dict(p=[r1(ce), r1(cn), r1(cz)], l=[r1(e), r1(n), r1(aim)], fov=round(fov), how=f'auto see {see:.2f} from {az} at {D:.0f} up {up}')

def told(p, h, line):
    t = line.split(); z, top = h['z'], h['top']
    zz = lambda e, n, s: float(W.at(W.ground, e, n)) + float(s[1:]) if s[0] == '+' else float(s)
    if t[0] == 'cam':
        ce, cn = float(t[1]), float(t[2]); le, ln = float(t[5]), float(t[6]); return dict(p=[r1(ce), r1(cn), r1(zz(ce, cn, t[3]))], l=[r1(le), r1(ln), r1(zz(le, ln, t[7]))], fov=float(t[t.index('fov') + 1]), how='set')
    o = dict(zip(t[::2], t[1::2])); az = np.radians(float(o['from'])); D = float(o['at']); ce, cn = p['e'] + np.sin(az) * D, p['n'] + np.cos(az) * D
    return dict(p=[r1(ce), r1(cn), r1(float(W.at(W.ground, ce, cn)) + float(o.get('up', 1.7)))], l=[r1(p['e']), r1(p['n']), r1(z + (top - z) * float(o.get('aim', .42)))], fov=float(o.get('fov', 45)), how='set')

only = set(sys.argv[1:])
for p in P:
    s = p['slug']
    if only and s not in only: continue
    H[s] = height(p); line = C[s].get('view')
    if line: V[s] = told(p, H[s], line)
    elif inside(p) and p['kind'] in ('building', 'residence', 'statue', 'gate', 'garden', 'vanished'): V[s] = find(p, H[s])
    v = V.get(s)
    if v and inside(p):
        g = float(W.at(W.ground, v['p'][0], v['p'][1])); c = float(W.crown([v['p']])[0]); d = float(W.win(W.solid, v['p'][0], v['p'][1], 1).max())
        if v['p'][2] < g + 1.2 or c < .6 or (d > v['p'][2] - .3): print(f'{s:28} BLOCKED {v["how"]}: {v["p"][2]-g:.1f} m above ground, {c:.1f} m from leaves, survey surface {d-v["p"][2]:+.1f}')
        elif 'see' in v['how'] and float(v['how'].split()[2]) < .7: print(f'{s:28} poor {v["how"]}')
    elif not v: print(f'{s:28} no view yet ({p["kind"]})')
(HERE / 'heights.json').write_text(json.dumps(H, indent=0)); (HERE / 'views.json').write_text(json.dumps(V, indent=0)); print(len(H), 'heights', len(V), 'views')
