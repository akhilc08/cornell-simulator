"""Path-traced pictures of places before they go into the app. Used by lib_build.py --view name:x,y,z,tx,ty,tz[,fov]; z may be +1.6 (above the ground).
Draws the place, its parts, the surveyed ground, and the landmarks named with --with where they have been built on this machine."""
import json, os, subprocess, zlib
import numpy as np
import lib
from lib import *


def join(L):
    o = 0; R = {k: [] for k in 'PNTCMI'}
    for B in L:
        for k in 'PNTCM': R[k].append(B[k])
        R['I'].append(B['I'] + o); o += len(B['P'])
    return {k: np.concatenate(v) for k, v in R.items()}


def ground(sv, cuts):
    h, w = sv.Z.shape; X, Y = np.meshgrid(sv.x0 + (np.arange(w) + .5) * sv.r, sv.y1 - (np.arange(h) + .5) * sv.r); Z = sv.Z.copy(); P = unary_union([Polygon(c).buffer(.02) for c in cuts]) if cuts else None
    if P is not None: Z = np.where(shapely.contains_xy(P, X, Y), Z - .16, Z)
    gy, gx = np.gradient(sv.S[.8], sv.r); k = np.arange(h * w).reshape(h, w); a, b, c, d = k[:-1, :-1].ravel(), k[:-1, 1:].ravel(), k[1:, 1:].ravel(), k[1:, :-1].ravel(); return dict(P=np.stack([X, Y, Z], -1).reshape(-1, 3), N=unit(np.stack([-gx, gy, np.ones_like(gx)], -1)).reshape(-1, 3), I=np.concatenate([np.stack([a, d, c], 1), np.stack([a, c, b], 1)]))


def shoot(slugs, a, landmarks=()):
    out = os.path.expanduser('~/scratch/sites/look'); os.makedirs(out, exist_ok=True); L = []; Gs = []; sv = None; O = None; shapes = {}
    for s in slugs:
        D = dict(np.load(os.path.expanduser(f'~/scratch/sites/tmp/{s}.0.npz'))); info = json.load(open(os.path.expanduser(f'~/scratch/sites/tmp/{s}.info.json'))); sv = Survey(s)
        for n in ('opaque', 'flat'):
            if f'{n}_I' in D: L.append({k: D[f'{n}_{k}'] for k in 'PNTCMI'})
        if 'drape_I' in D: q = {k: D[f'drape_{k}'] for k in 'PNTCMI'}; q['P'] = q['P'] + np.c_[np.zeros((len(q['P']), 2)), sv.bil(sv.Z, q['P'][:, 0], q['P'][:, 1])]; L.append(q)
        for name, items in info['items'].items():
            if name not in lib.PARTS: continue
            if name not in shapes: import lib_build; g = Geo(0, zlib.crc32(name.encode()), .3, .004); g.default = 'iron_black'; g.prints = []; lib.PARTS[name]['fn'](g); shapes[name] = lib.buffers(g)
            B = shapes[name]
            for x, y, z, yaw, k, up in items: F = Frame((x, y, z + up)).turn(yaw); L.append(dict(B, P=F.p(B['P'] * k), N=F.v(B['N'])))
        O = arr([(sv.x0 + sv.Z.shape[1] * sv.r / 2), sv.y1 - sv.Z.shape[0] * sv.r / 2, float(np.median(sv.Z))]) if O is None else O; q = ground(sv, info['cut']); q['P'] = q['P'] - O; Gs.append(q)
    for s in landmarks:
        f = os.path.expanduser(f'~/scratch/hero/{s}/lod0.npz'); m = f'{lib.ROOT}/web/public/gen/heroes/manifest.json'
        if os.path.exists(f) and os.path.exists(m) and s in json.load(open(m))['heroes']: H = dict(np.load(f)); L.append({**{k: H[k] for k in 'PNTCMI'}, 'P': H['P'] + arr(json.load(open(m))['heroes'][s]['pos'])})
        else: print('  no landmark', s, 'here')
    B = join(L); B['P'] = B['P'] - O; e = np.zeros((0, 3)); np.savez(f'{out}/show.npz', **B, gP=e, gN=e, gT=e[:, :2], gS=e[:, :2], gC=np.zeros((0, 4)), gI=np.zeros((0, 3), int)); o = 0; I = []
    for q in Gs: I.append(q['I'] + o); o += len(q['P'])
    np.savez(f'{out}/ground.npz', P=np.concatenate([q['P'] for q in Gs]), N=np.concatenate([q['N'] for q in Gs]), I=np.concatenate(I)); V = []; W, H = (int(v) for v in a.size.split('x'))
    for v in a.view:
        name, q = v.split(':'); q = q.split(','); h = lambda x, y, z: float(z) if z[0] not in '+' else float(sv.bil(sv.Z, float(x), float(y))) + float(z); p = arr([float(q[0]), float(q[1]), h(*q[:3])]) - O; t = arr([float(q[3]), float(q[4]), h(*q[3:6])]) - O; V.append(dict(name=name, pos=p.tolist(), look=t.tolist(), fov=float(q[6]) if len(q) > 6 else 55, size=[W, H], out=f'{out}/{name}.jpg'))
    json.dump(dict(npz=f'{out}/show.npz', ground=f'{out}/ground.npz', materials=f'{lib.ROOT}/art/materials.json', tex=f'{lib.ROOT}/gen/tex/maps', views=V, spp=a.spp, sun=[float(v) for v in a.sun.split(',')]), open(f'{out}/job.json', 'w'))
    r = subprocess.run(['blender', '-b', '--factory-startup', '-P', f'{lib.ROOT}/art/kit/render.py', '--', f'{out}/job.json'], capture_output=True, text=True); bad = [v['name'] for v in V if not os.path.exists(v['out'])]
    print('pictures', [v['name'] for v in V], 'missing ' + str(bad) + r.stdout[-1500:] + r.stderr[-800:] if bad or r.returncode else 'done')
