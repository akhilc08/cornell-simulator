"""Where people walk: OSM footways joined into a network, the real width of every stretch from the surface map, doors, and a library of plausible walks between buildings.
   $GEO art/people/paths.py [gen_dir]   ->  gen/life/paths.{json,bin.z}   and a picture in ~/scratch/people/paths.jpg"""
import sys, os, json, zlib, math
import numpy as np, rasterio
from pyproj import Transformer
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra, connected_components
from scipy.spatial import cKDTree
from shapely.geometry import Polygon, Point
ROOT = os.path.expanduser('~/far-above'); sys.path.insert(0, ROOT + '/geo'); from frame import PROJ, CORE
GEN = sys.argv[1] if len(sys.argv) > 1 else ROOT + '/web/public/gen/life'; rng = np.random.default_rng(7)
els = json.load(open(ROOT + '/data/raw/osm_core.json'))['elements']; T = Transformer.from_crs('EPSG:4326', PROJ, always_xy=True)
def xy(g): x, y = T.transform([p['lon'] for p in g], [p['lat'] for p in g]); return np.stack([x, y], 1)
COST = {'footway': 1., 'pedestrian': .95, 'path': 1.25, 'cycleway': 1.05, 'steps': 1.12, 'living_street': 1.3, 'service': 1.7, 'residential': 1.9, 'track': 1.6, 'unclassified': 2.6, 'tertiary': 3.2, 'secondary': 5, 'primary': 6}
nid, pos, edges, seen = {}, [], [], set()
for e in els:
    t = e.get('tags', {}); h = t.get('highway')
    if e['type'] != 'way' or h not in COST or t.get('access') in ('no', 'private') or t.get('foot') == 'no' or t.get('indoor') == 'yes' or t.get('footway') == 'link' and False: continue
    if t.get('layer', '0').startswith('-') or t.get('tunnel') in ('yes',): continue
    P = xy(e['geometry']); ids = []
    for n, p in zip(e['nodes'], P):
        if n not in nid: nid[n] = len(pos); pos.append(p)
        ids.append(nid[n])
    c = COST[h] * (0.92 if t.get('footway') == 'sidewalk' else 1); road = h not in ('footway', 'pedestrian', 'path', 'cycleway', 'steps'); steps = h == 'steps'; bikes = h in ('cycleway',) or road
    for a, b in zip(ids[:-1], ids[1:]):
        if a != b and (min(a, b), max(a, b)) not in seen: seen.add((min(a, b), max(a, b))); edges.append((a, b, c, road, steps, t.get('footway') == 'crossing', t.get('tunnel') == 'building_passage' or t.get('covered') == 'yes'))
pos = np.array(pos); E = np.array([(a, b) for a, b, *_ in edges]); cost = np.array([e[2] for e in edges]); road = np.array([e[3] for e in edges]); steps = np.array([e[4] for e in edges]); cross = np.array([e[5] for e in edges])
L = np.linalg.norm(pos[E[:, 0]] - pos[E[:, 1]], axis=1)
# --- width: walk out sideways on the surface map until the paving ends
WALK = np.zeros(64, bool); WALK[[8, 9, 10, 13, 14, 15, 17, 24, 25, 27]] = True
with rasterio.open(os.path.expanduser('~/data/world/ground/surface.tif')) as f: S = f.read(1); aff = ~f.transform
def cls(p): c = aff * (p[..., 0], p[..., 1]); i = np.clip(np.floor(c[1]).astype(int), 0, S.shape[0] - 1); j = np.clip(np.floor(c[0]).astype(int), 0, S.shape[1] - 1); return S[i, j]
half = np.zeros((len(E), 2), np.float32)
for k, (a, b) in enumerate(E):
    if L[k] < .05: half[k] = .9; continue
    d = (pos[b] - pos[a]) / L[k]; n = np.array([-d[1], d[0]]); q = pos[a] + np.outer(np.linspace(.15, .85, 5), pos[b] - pos[a]); ok = WALK | (np.arange(64) == 11) | (np.arange(64) == 12) if road[k] else WALK
    for s, sg in enumerate((1, -1)):
        r = np.arange(.25, 6.01, .25); c = ok[cls(q[:, None] + (sg * r)[None, :, None] * n)]; w = np.where(c.all(1), 6., r[np.argmin(c, 1)] - .25); half[k, s] = np.median(w)
bad = half.sum(1) < 1.; half[bad] = .8; half = np.clip(half, 0.1, 5.)
print('nodes', len(pos), 'edges', len(E), 'km %.1f' % (L.sum() / 1000), 'median width %.2f' % np.median(half.sum(1)), 'unpaved %.0f%%' % (100 * bad.mean()))
# --- keep the biggest connected piece
w = L * cost * (1 + .35 * cross); G = coo_matrix((np.r_[w, w], (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(len(pos),) * 2).tocsr(); _, lab = connected_components(G, False); main = np.argmax(np.bincount(lab)); inside = (pos[:, 0] > CORE[0] + 30) & (pos[:, 0] < CORE[2] - 30) & (pos[:, 1] > CORE[1] + 30) & (pos[:, 1] < CORE[3] - 30)
good = (lab == main) & inside; deg = np.bincount(E.ravel(), minlength=len(pos)); print('main piece', good.sum(), 'pieces', lab.max() + 1)
# --- doors: entrances and dead ends beside a building
B = json.load(open(ROOT + '/data/refs/index.json')) if os.path.exists(ROOT + '/data/refs/index.json') else None; B = B['buildings'] if isinstance(B, dict) and 'buildings' in B else B; B = list(B.values()) if isinstance(B, dict) else B
poly = {}
for e in els:
    if e['type'] == 'way' and 'building' in e.get('tags', {}) and len(e['geometry']) > 3: poly[e['id']] = (Polygon(xy(e['geometry'])), e['tags'])
walk = np.zeros(len(pos), bool); walk[E[~road].ravel()] = True; cand = np.flatnonzero(good & walk); tree = cKDTree(pos[cand]); ent = {nid[e['id']] for e in els if e['type'] == 'node' and 'entrance' in e.get('tags', {}) and e['id'] in nid}
KIND = dict(lib=['olin-library', 'uris-library', 'mann-library', 'kroch'], hub=['willard-straight-hall', 'cornell-store', 'kennedy-hall', 'statler-hall', 'klarman-hall', 'duffield-hall', 'goldwin-smith-hall', 'uris-hall', 'cornell-health', 'day-hall'], res=[b['slug'] for b in B if b['group'] in ('west', 'north')], sport=['barton-hall', 'teagle-hall', 'helen-newman-hall', 'noyes-center', 'bartels-hall', 'lynah-rink'])
places = []
def add(name, P, weight, kind):
    c = np.array(P.centroid.coords[0]); near = cand[tree.query_ball_point(c, math.sqrt(P.area) * .9 + 30)]; d = np.array([P.distance(Point(pos[i])) for i in near]) if len(near) else np.array([])
    sel = [i for i, q in zip(near, d) if q < 9 and (deg[i] == 1 or i in ent)]
    if not sel and len(near): o = np.argsort(d)[:3]; sel = [near[j] for j in o if d[j] < 28]
    if sel: places.append(dict(name=name, w=weight, kind=kind, doors=[int(i) for i in sel], c=c))
used = set()
for b in B:
    s = b['slug']; ids = b['osm'] if isinstance(b['osm'], list) else [b['osm']]; ps = [poly[int(str(i).split('/')[-1])][0] for i in ids if str(i).split('/')[-1].isdigit() and int(str(i).split('/')[-1]) in poly]; used |= {int(str(i).split('/')[-1]) for i in ids if str(i).split('/')[-1].isdigit()}
    quad = 2.0 if b['group'] == 'arts-quad' else 1.; P = max(ps, key=lambda p: p.area) if ps else Point(b['centre']).buffer(math.sqrt(b['area'] / math.pi)); k = 'lib' if s in KIND['lib'] else 'hub' if s in KIND['hub'] else 'res' if s in KIND['res'] else 'sport' if s in KIND['sport'] else 'class'
    add(s, P, quad * math.sqrt(b['area']) * dict(lib=2.4, hub=2.2, res=.9, sport=.7, **{'class': 1.})[k], k)
for i, (P, t) in poly.items():
    if i not in used and P.area > 260 and P.is_valid and CORE[0] < P.centroid.x < CORE[2] and CORE[1] < P.centroid.y < CORE[3]:
        x, y = P.centroid.coords[0]; town = y < -520 or x < -430 or y > 600; add(t.get('name', f'b{i}'), P, math.sqrt(P.area) * (.55 if t.get('amenity') or t.get('shop') else .16 if town else .35), 'town' if town else 'class')
stops = [nid[e['id']] for e in els if e['type'] == 'node' and e.get('tags', {}).get('highway') == 'bus_stop' and e['id'] in nid]; bs = [xy([e])[0] for e in els if e['type'] == 'node' and e.get('tags', {}).get('highway') == 'bus_stop']
for p in bs:
    d, j = tree.query(p)
    if d < 12: places.append(dict(name='bus', w=9., kind='bus', doors=[int(cand[j])], c=p))
print('places', len(places), 'doors', sum(len(p['doors']) for p in places), {k: sum(1 for p in places if p['kind'] == k) for k in ('lib', 'hub', 'class', 'res', 'sport', 'town', 'bus')})
# --- walks
W0 = np.array([p['w'] for p in places]); C = np.array([p['c'] for p in places]); D = np.linalg.norm(C[:, None] - C[None], axis=2); kinds = np.array([p['kind'] for p in places]); A = W0[None] * np.exp(-D / 420.) * (D > 70); A *= np.where((kinds[:, None] == 'bus') & (kinds[None] == 'bus'), 0, 1) * np.where((kinds[:, None] == 'town') & (kinds[None] == 'town'), .4, 1); A /= A.sum(1, keepdims=True)
core = np.exp(-np.maximum(0, np.hypot(C[:, 0] - 120, C[:, 1] + 20) - 260) / 420.); O = W0 * (.25 + .75 * core); O /= O.sum()
N = 4200; oi = rng.choice(len(places), N, p=O); routes = []; src = {}
for i in oi: src.setdefault(int(rng.choice(places[i]['doors'])), []).append(int(i))
sl = list(src); jit = 1 + rng.random(len(w)) * .12; G = coo_matrix((np.r_[w * jit, w * jit], (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(len(pos),) * 2).tocsr()
for c in range(0, len(sl), 64):
    dd, pr = dijkstra(G, False, sl[c:c + 64], return_predecessors=True)
    for r, s in enumerate(sl[c:c + 64]):
        for i in src[s]:
            j = rng.choice(len(places), p=A[i]); t = int(rng.choice(places[j]['doors']))
            if t == s or not np.isfinite(dd[r, t]) or dd[r, t] > 1900: continue
            path = [t]
            while path[-1] != s: path.append(int(pr[r, path[-1]]))
            routes.append(path[::-1])
eid = {}; [eid.__setitem__((int(a), int(b)), k) or eid.__setitem__((int(b), int(a)), -k - 1) for k, (a, b) in enumerate(E)]
use = np.zeros(len(E)); ln = []
for r in routes:
    k = [eid[(a, b)] for a, b in zip(r[:-1], r[1:])]; k = [q if q >= 0 else -q - 1 for q in k]; use[k] += 1; ln.append(L[k].sum())
print('walks', len(routes), 'mean length %.0f m' % np.mean(ln), 'on roads %.1f%%' % (100 * (use * L)[road].sum() / (use * L).sum()), 'on steps %.1f%%' % (100 * (use * L)[steps].sum() / (use * L).sum()))
keep = np.flatnonzero(use > 0); nodes = np.unique(E[keep]); m = -np.ones(len(pos), int); m[nodes] = np.arange(len(nodes)); em = -np.ones(len(E), int); em[keep] = np.arange(len(keep))
blob = [np.round((pos[nodes] + 2000) * 16).astype(np.uint16).T.tobytes(), m[E[keep]].astype(np.uint16).T.tobytes(), np.round(half[keep] * 40).astype(np.uint8).T.tobytes(), (road[keep] * 1 + steps[keep] * 2 + cross[keep] * 4).astype(np.uint8).tobytes()]
lens = np.array([len(r) - 1 for r in routes], np.uint16); seq = np.concatenate([[(em[eid[(a, b)]] * 2) if eid[(a, b)] >= 0 else em[-eid[(a, b)] - 1] * 2 + 1 for a, b in zip(r[:-1], r[1:])] for r in routes]).astype(np.uint16); blob += [lens.tobytes(), seq.tobytes()]
raw = b''.join(blob); open(GEN + '/paths.bin.z', 'wb').write(zlib.compress(raw, 9)); json.dump(dict(nodes=len(nodes), edges=len(keep), walks=len(routes), steps=len(seq), offset=2000, scale=16), open(GEN + '/paths.json', 'w')); print('paths.bin.z %.0f kB' % (os.path.getsize(GEN + '/paths.bin.z') / 1e3))
# picture
import cv2
im = np.full((1500, 1750, 3), 25, np.uint8); f = lambda p: tuple(int(v) for v in np.round([(p[0] + 1500) / 2, (1500 - p[1]) / 2]))
for k in np.argsort(use): v = min(1., math.sqrt(use[k] / 260.)); cv2.line(im, f(pos[E[k, 0]]), f(pos[E[k, 1]]), (60, 60, 60) if use[k] == 0 else (int(60 + 40 * v), int(90 + 165 * v), int(110 + 145 * v)), 1 if use[k] < 60 else 2, cv2.LINE_AA)
for p in places: [cv2.circle(im, f(pos[i]), 2, (80, 80, 255), -1) for i in p['doors']]
cv2.imwrite(os.path.expanduser('~/scratch/people/paths.jpg'), im)

# --- places where people stop: lawns to sit on, corners to talk at, things to photograph, steps to search for seats
from scipy.ndimage import distance_transform_edt
tj = json.load(open(ROOT + '/web/public/gen/trees/trees.json')); dt = np.dtype({'names': list(tj['fields']), 'formats': [v[0] if isinstance(v, list) else v['type'] for v in tj['fields'].values()], 'offsets': [v[1] if isinstance(v, list) else v['offset'] for v in tj['fields'].values()], 'itemsize': tj['stride']}); tr = np.fromfile(ROOT + '/web/public/gen/trees/trees.bin', dt); un = tj['units']
def unit_of(k): u = un.get(k, 1); return u if isinstance(u, (int, float)) else (u.get('scale', 1) if isinstance(u, dict) else 1)
tx, ty = tr['x'].astype(float) * unit_of('x'), tr['y'].astype(float) * unit_of('y')
if abs(np.median(tx)) > 5000 or tx.max() - tx.min() > 9000: tx, ty = tx / 10, ty / 10
if tx.min() >= 0: tx, ty = tx + tj['origin'][0], ty + tj['origin'][1]
print('trees x %.0f..%.0f y %.0f..%.0f' % (tx.min(), tx.max(), ty.min(), ty.max())); TT = cKDTree(np.stack([tx, ty], 1)); used_ = np.flatnonzero(use > 0); mid = (pos[E[used_, 0]] + pos[E[used_, 1]]) / 2
R0, st = 4, .25 * 4; sub = S[::R0, ::R0]; g0 = np.array([~aff * (0, 0)]).ravel(); lawn = np.isin(sub, [1, 2]); free = distance_transform_edt(lawn) * st
def world(i, j): x, y = (~aff) * (j * R0 + 2, i * R0 + 2); return x, y
# zone: box, spacing, how many at the best hour, facing (degrees clockwise from north, None = anywhere)
ZONES = [('quad', (2, 62, 104, 352), 7.5, 26, None), ('slope', (-190, -45, -48, 330), 9, 16, 272), ('straight', (-62, -92, -30, -45), 7, 4, None), ('uris-lawn', (-60, -30, -20, 60), 8, 4, 270), ('ag', (478, 92, 712, 168), 11, 12, None), ('eng', (86, -445, 240, -345), 9, 9, None), ('west', (-330, -90, -205, 160), 12, 8, None), ('north', (560, 600, 860, 830), 14, 10, None), ('beebe', (520, 470, 760, 560), 14, 5, 0), ('bailey', (372, 108, 440, 160), 8, 4, None)]
spots = dict(lawn=[], talk=[], photo=[], steps=[], zones=[z[0] for z in ZONES], best=[z[3] for z in ZONES])
for zi, (name, (x0, y0, x1, y1), gap, best, face) in enumerate(ZONES):
    a, b = aff * (x0, y1), aff * (x1, y0); i0, i1, j0, j1 = int(a[1] / R0), int(b[1] / R0), int(a[0] / R0), int(b[0] / R0); ii, jj = np.nonzero(free[i0:i1, j0:j1] > 2.6); order = rng.permutation(len(ii)); got = []
    for o in order:
        x, y = world(ii[o] + i0, jj[o] + j0); x += rng.random() - .5; y += rng.random() - .5
        if TT.query((x, y))[0] < 1.6 or (got and np.min(np.hypot(*(np.array(got) - (x, y)).T)) < gap): continue
        got.append((x, y)); spots['lawn'].append([round(x, 2), round(y, 2), zi, -1 if face is None else face])
        if len(got) > best * 4: break
    print('lawn', name, len(got))
wide = half[used_].sum(1); busy = use[used_] / use.max(); cp = np.exp(-np.hypot(mid[:, 0] - 60, mid[:, 1] - 60) / 420); pr = busy ** .5 * cp * (wide > 2.6) * (~road[used_]) * (~steps[used_]) * (~cross[used_]) * (L[used_] > 2.5); pr /= pr.sum(); got = []
for k in rng.choice(len(used_), 1400, p=pr):
    e = used_[k]; t = .2 + .6 * rng.random(); a, b = pos[E[e, 0]], pos[E[e, 1]]; d = (b - a) / L[e]; n = np.array([-d[1], d[0]]); s = 1 if rng.random() < .5 else -1; hw = half[e, 0] if s > 0 else half[e, 1]; p = a + (b - a) * t + n * s * (hw - .35 + rng.random() * .9)
    if S[tuple(np.clip(np.array((aff * tuple(p))[::-1]).astype(int), 0, np.array(S.shape) - 1))] in (5, 11, 12, 22, 23, 24) or TT.query(p)[0] < 1.1 or (got and np.min(np.hypot(*(np.array(got) - p).T)) < 9): continue
    got.append(tuple(p)); spots['talk'].append([round(float(p[0]), 2), round(float(p[1]), 2)])
    if len(got) >= 170: break
print('talk', len(got))
# standing point, what they look at (x, y)
spots['photo'] = [[80, 163.5, 95.6, 165.5], [84.5, 169, 95.6, 165.5], [-9, 160.5, -19.8, 160.2], [30, 62, 0, 0], [16, -46, 0, 0], [-60, 96, -320, 150], [-58, 226, -330, 260], [52, 200, 0, 0], [60, 330, 82, 371]]
spots['steps'] = [dict(n='goldwin', b=[86, 152, 112, 181]), dict(n='morrill', b=[-12, 104, 0, 132]), dict(n='mcgraw', b=[-14, 194, 0, 222]), dict(n='white', b=[-16, 284, -2, 312]), dict(n='sibley', b=[58, 340, 108, 356]), dict(n='lincoln', b=[100, 276, 114, 304]), dict(n='olin', b=[40, 48, 96, 64]), dict(n='uris', b=[-50, -14, -8, 12]), dict(n='tjaden', b=[-16, 356, -4, 380]), dict(n='straight', b=[-34, -132, -20, -88]), dict(n='sage', b=[30, -60, 74, -14]), dict(n='bailey', b=[384, 150, 430, 172]), dict(n='slope-top', b=[-60, 60, -40, 330])]
json.dump(spots, open(GEN + '/spots.json', 'w'), separators=(',', ':')); print('spots', {k: len(v) for k, v in spots.items()}, '%.0f kB' % (os.path.getsize(GEN + '/spots.json') / 1e3))
