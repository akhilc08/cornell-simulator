"""The drawn map: contours from the lidar, every measured tree, water, paths and walls from OpenStreetMap (ODbL), outlines of the named halls slid onto the lidar.
Run on the forge: $GEO web/src/ui/make_map.py   -> web/public/data/map.bin.z   (zlib; uint32 header length, header JSON, then Int16 in units of 0.1 m from the header's origin)
Lines are delta coded: count, x, y, dx, dy, dx, dy ... A layer of areas holds rings; rings of one area share a group number in the header only where it matters (holes work by even-odd filling)."""
import json, sys, os, math, zlib, glob, collections, numpy as np, rasterio, cv2, contourpy
sys.path.insert(0, 'geo'); from frame import PROJ
from pyproj import Transformer
from shapely.geometry import LineString, Polygon, MultiPolygon, box, Point
from shapely.ops import linemerge, unary_union, polygonize
from scipy.ndimage import gaussian_filter
T = Transformer.from_crs(4326, PROJ, always_xy=True); X0, Y0, X1, Y1 = -3300, -1600, 2000, 2900; B = box(X0, Y0, X1, Y1); D = os.path.expanduser('~/data/')
els = {}
for f in ('osm_wide', 'osm_core'):
    for e in json.load(open(f'data/raw/{f}.json'))['elements']: els[(e['type'], e['id'])] = e
def pts(g): x, y = T.transform([p['lon'] for p in g if p], [p['lat'] for p in g if p]); return list(zip(x, y))
def polys(g): return [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon' and not p.is_empty]
def lines(g): return [l for l in (g.geoms if hasattr(g, 'geoms') else [g]) if l.geom_type == 'LineString' and l.length > 0]
def area(e):
    if e['type'] == 'way': p = pts(e.get('geometry') or []); return Polygon(p).buffer(0) if len(p) > 3 and math.dist(p[0], p[-1]) < 2 else None
    out = [LineString(pts(m['geometry'])) for m in e.get('members', []) if m.get('geometry') and m.get('role') in ('outer', '') and len(m['geometry']) > 1]; inn = [LineString(pts(m['geometry'])) for m in e.get('members', []) if m.get('geometry') and m.get('role') == 'inner' and len(m['geometry']) > 1]
    a = unary_union(list(polygonize(unary_union(out)))) if out else None; b = unary_union(list(polygonize(unary_union(inn)))) if inn else None; return None if a is None else a.difference(b) if b else a

OX, OY = (X0 + X1) // 2, (Y0 + Y1) // 2; data = []; layers = {}
def put(name, seqs, **extra):
    a = len(data); n = 0
    for q in seqs:
        q = np.round((np.asarray(q, 'f8')[:, :2] - [OX, OY]) * 10).astype(int); keep = np.r_[True, np.any(np.diff(q, axis=0) != 0, 1)]; q = q[keep]
        if len(q) < 2: continue
        d = np.diff(q, axis=0); assert np.abs(d).max() < 32768 and np.abs(q[0]).max() < 32768, name
        data.append(len(q)); data.extend(q[0].tolist()); data.extend(d.ravel().tolist()); n += 1
    layers[name] = dict(at=a, len=len(data) - a, n=n, **extra)
def rings(ps): return [r.coords for p in ps for r in [p.exterior, *p.interiors]]

# height: the ground as drawn inside CORE, the national model outside it, 4 m
g0 = rasterio.open(D + 'valley/dem13_L0.tif'); H = g0.read(1).astype('f4'); c = rasterio.open(D + 'world/ground/terrain.tif').read(1); c = cv2.resize(c, (875, 750), interpolation=cv2.INTER_AREA)
r0, c0 = int((7168 - 1500) / 4), int((-1500 + 8192) / 4); w = np.zeros((750, 875), 'f4'); w[12:-12, 12:-12] = 1; w = gaussian_filter(w, 5); H[r0:r0 + 750, c0:c0 + 875] = c * w + H[r0:r0 + 750, c0:c0 + 875] * (1 - w)
i0, i1, j0, j1 = int((7168 - Y1) / 4) - 2, int((7168 - Y0) / 4) + 2, int((X0 + 8192) / 4) - 2, int((X1 + 8192) / 4) + 2; Z = gaussian_filter(H[i0:i1, j0:j1], 1.5); xs = -8192 + (np.arange(j0, j1) + .5) * 4; ys = 7168 - (np.arange(i0, i1) + .5) * 4
cg = contourpy.contour_generator(xs, ys, Z); fine, bold = [], []
for z in range(120, 420, 5):
    for l in cg.lines(z):
        if len(l) < 8: continue
        L = LineString(l); L = L.simplify(.9)
        for q in lines(L.intersection(B)):
            if q.length > 60: (bold if z % 25 == 0 else fine).append(q.coords)
put('contour', fine); put('index', bold)

# water
W = []
for e in els.values():
    t = e.get('tags') or {}
    if t.get('natural') == 'water' or t.get('waterway') == 'riverbank': a = area(e); W += polys(a.intersection(B)) if a is not None and a.intersects(B) else []
s = rasterio.open(D + 'world/ground/surface.tif').read(1); m = (cv2.resize((s == 22).astype('u1') * 255, (3500, 3000), interpolation=cv2.INTER_AREA) > 110).astype('u1'); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), 'u1')); cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
for q in cs:
    if cv2.contourArea(q) > 60 and len(q) > 4: p = Polygon([(-1500 + x + .5, 1500 - y - .5) for x, y in q[:, 0]]).buffer(0); W += polys(p.buffer(1.2).buffer(-1.2))
creek = [LineString(pts(e['geometry'])) for e in els.values() if e['type'] == 'way' and (e.get('tags') or {}).get('waterway') in ('stream', 'river', 'canal') and len(e.get('geometry') or []) > 1]
W = unary_union([w.buffer(.3) for w in W]); wet = W.buffer(2); cl = [q for l in creek if l.intersects(B) for q in lines(l.intersection(B).difference(wet))]; W = [Polygon(p.exterior.simplify(1.1), [i.simplify(1.1) for i in p.interiors if Polygon(i).area > 80]) for p in polys(W) if p.area > 120]
put('water', rings(W)); put('creek', [l.simplify(1.2).coords for l in lines(linemerge(cl)) if l.length > 25] if cl else [])
shore = []                                                                                # water-lining: lines that echo the shore, wider and wider apart
for p in W:
    if p.area < 9000: continue
    d = 0
    for k, step in enumerate((3, 4, 5.5, 7.5, 10, 13.5, 18, 24, 32, 42, 55)):
        d += step; q = p.buffer(-d, join_style=1)
        if q.is_empty: break
        shore += [np.asarray(r.simplify(.8 + k * .15).coords) for u in polys(q) for r in [u.exterior] if u.area > 500]
put('shore', shore)

# buildings: the named halls (docs/notes/refs.md), then everything else in OSM
idx = {i['slug']: i for i in json.load(open('data/refs/index.json'))} if os.path.exists('data/refs/index.json') else {}; halls, slugs, mine = [], [], []
for slug in sorted(idx):
    f = f'data/refs/{slug}/measure.json'
    if not os.path.exists(f): continue
    j = json.load(open(f)); fp = j.get('footprint_osm') or j['footprint']; rough = not j.get('footprint_osm')                       # OSM outlines are drawn by hand and square; the lidar ones carry noise
    ps = [Polygon(r[0], r[1:]) if isinstance(r[0][0], (list, tuple)) else Polygon(r) for r in fp]; ps = [u for p in ps for u in polys(p.buffer(0))]; ps = polys(unary_union([p.buffer(.05) for p in ps]))
    for p in ps:
        q = p.buffer(1.7, join_style=2).buffer(-3.4, join_style=2).buffer(1.7, join_style=2) if rough else p; q = q if q.area > .8 * p.area else p
        for u in polys(q.simplify(.9 if rough else .35)): halls.append(u); slugs.append(slug)
        mine.append(p.buffer(1))
U = unary_union(mine) if mine else Polygon(); town = []; near = []
for (ty, i), e in els.items():
    t = e.get('tags') or {}
    if ty == 'node' or not t.get('building'): continue
    a = area(e)
    if a is None or a.is_empty or not a.intersects(B) or a.area < 38: continue
    if a.intersection(U).area > .35 * a.area: continue
    c_ = a.centroid; camp = (-560 < c_.x < 1500 and -700 < c_.y < 1300 and (a.area > 700 or 'ornell' in str(t.get('operator', '')) + str(t.get('name', '')) or t.get('building') in ('university', 'dormitory', 'college')))
    (near if camp else town).extend(p.simplify(.7) for p in polys(a.buffer(0)))
hr, hs = [], []
for u, sl in zip(halls, slugs):
    for r in [u.exterior, *u.interiors]: hr.append(r.coords); hs.append(sl)
put('hall', hr, slugs=hs); put('campus', rings(near)); put('town', rings(town))

# ways
cls = collections.defaultdict(list)
for (ty, i), e in els.items():
    t = e.get('tags') or {}; h = t.get('highway')
    if ty != 'way' or len(e.get('geometry') or []) < 2: continue
    L = LineString(pts(e['geometry']))
    if not L.intersects(B): continue
    if t.get('railway') == 'rail': cls['rail'].append(L)
    if t.get('leisure') in ('pitch', 'track', 'stadium') and L.is_ring: cls['field'].append(L)
    if h in ('motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'motorway_link', 'trunk_link', 'primary_link', 'secondary_link', 'tertiary_link'): cls['major'].append(L)
    elif h in ('residential', 'unclassified', 'living_street'): cls['minor'].append(L)
    elif h == 'service' and t.get('service') not in ('parking_aisle', 'driveway'): cls['lane'].append(L)
    elif h == 'steps': cls['steps'].append(L)
    elif h in ('footway', 'path', 'pedestrian', 'cycleway', 'track') and t.get('footway') != 'crossing': cls['path'].append(L)
for k, tol, mn in (('major', 1.2, 8), ('minor', 1.2, 8), ('lane', 1.1, 15), ('path', .8, 9), ('steps', .4, 1.5), ('rail', 1.5, 20), ('field', .6, 30)):
    q = cls[k]; q = lines(linemerge(q)) if k not in ('field', 'steps') and q else q; put(k, [u.simplify(tol).coords for l in q for u in lines(l.intersection(B)) if u.length > mn])

# every measured tree, x y and crown radius
t = json.load(open('web/public/gen/trees/trees.json')); raw = np.frombuffer(open('web/public/gen/trees/trees.bin', 'rb').read(), 'u1').reshape(t['count'], t['stride']); f = lambda k: np.ascontiguousarray(raw[:, t['fields'][k][1]:t['fields'][k][1] + int(np.dtype(t['fields'][k][0]).itemsize)]).view(t['fields'][k][0]).ravel()
x = f('x') * .1 + t['origin'][0]; y = f('y') * .1 + t['origin'][1]; r = f('r') * .06; ev = (f('flags') & 2) > 0; ok = (x > X0) & (x < X1) & (y > Y0) & (y < Y1) & (r > 1.1); q = np.stack([np.round((x[ok] - OX) * 10), np.round((y[ok] - OY) * 10), np.round(r[ok] * 10) * np.where(ev[ok], -1, 1)], 1).astype(int)
o = np.lexsort((q[:, 0] // 640, q[:, 1] // 640)); q = q[o]; a = len(data); data.extend(np.stack([q[:, 0], q[:, 1], q[:, 2]], 0).ravel().tolist()); layers['tree'] = dict(at=a, len=len(q) * 3, n=len(q))
# road names, each on its straightest long stretch: x, y, angle in degrees, metres of room, name
named = collections.defaultdict(list)
for (ty, i), e in els.items():
    t = e.get('tags') or {}
    if ty == 'way' and t.get('name') and t.get('highway') in ('trunk', 'primary', 'secondary', 'tertiary', 'residential', 'unclassified', 'pedestrian') and len(e.get('geometry') or []) > 1: named[t['name']].append(LineString(pts(e['geometry'])))
roads = []
for nm, ls in named.items():
    done = []
    for L in lines(linemerge(ls)) if len(ls) > 1 else ls:
        for want in (len(nm) * 11, len(nm) * 7.5):
            hit = False
            for a in np.arange(0, max(1, L.length - want), 12):
                A, M, C = (L.interpolate(a + want * f) for f in (0, .5, 1)); ch = math.dist((A.x, A.y), (C.x, C.y))
                if L.length < want or ch < want * .994 or not B.contains(M) or any(math.dist((M.x, M.y), q) < 420 for q in done): continue
                an = math.degrees(math.atan2(C.y - A.y, C.x - A.x)); an = an - 180 if an > 90 else an + 180 if an < -90 else an; done.append((M.x, M.y)); roads.append([round(M.x), round(M.y), round(an, 1), round(want), nm]); hit = True
            if hit: break
falls = [[*map(round, T.transform(e['lon'], e['lat']) if e['type'] == 'node' else np.mean(pts(e['geometry']), 0)), (e.get('tags') or {}).get('name', '')] for e in els.values() if (e.get('tags') or {}).get('waterway') == 'waterfall']
head = json.dumps(dict(unit=.1, origin=[OX, OY], box=[X0, Y0, X1, Y1], layers=layers, roads=roads, falls=[v for v in falls if X0 < v[0] < X1 and Y0 < v[1] < Y1]), separators=(',', ':')).encode(); head += b' ' * ((-len(head)) % 4); body = np.array(data, 'i4'); assert np.abs(body).max() < 32768; blob = np.uint32(len(head)).tobytes() + head + body.astype('<i2').tobytes(); z = zlib.compress(blob, 9); open('web/public/data/map.bin.z', 'wb').write(z)
print(len(roads), 'road names', {k: v['n'] for k, v in layers.items()}, {k: v['len'] * 2 // 1024 for k, v in layers.items()}, 'KB raw', len(blob) // 1024, 'zipped', len(z) // 1024)
