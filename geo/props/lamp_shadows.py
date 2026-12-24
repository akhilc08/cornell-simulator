"""Lamp posts found by their shadows in the spring 2012 aerial (0.15 m, low morning sun from azimuth 125, 29 degrees up).
A lantern post 4.35 m tall throws a hair-thin line 7.9 m long towards the north-west, with the lantern as a small blob at its tip and nothing else around.
The picture is turned so that shadows lie level (tip left, foot right) and compared with a template: first a drawn one, then the mean of confirmed lamps.
   $GEO geo/props/lamp_shadows.py [--sheet]   -> ~/scratch/monuments/lamps_cand.json, lampsheet*.jpg (look at them, list the true ones in lamps_seen.json)"""
import json, math, os, sys
import cv2, numpy as np, rasterio, pyproj
from rasterio.windows import from_bounds
from scipy import ndimage as ndi
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree
H = os.path.expanduser('~'); sys.path.insert(0, f'{H}/far-above/geo'); from frame import PROJ
BOX = (-430, -560, 1120, 1060); DX, DY = -6.45, 4.45; LEN = math.hypot(DX, DY)
with rasterio.open(f'{H}/data/ortho/2012.tif') as r: w = from_bounds(*BOX, r.transform); a = r.read([1, 2, 3], window=w, boundless=True, fill_value=0).astype(np.float32); T = r.window_transform(w)
res = T.a; g = np.log(np.maximum(a.mean(0), 8)); h, w = g.shape; ang = math.degrees(math.atan2(DY, DX)); D = int(math.hypot(h, w)) + 4; M = cv2.getRotationMatrix2D((w / 2, h / 2), 180 - ang, 1); M[:, 2] += (D / 2 - w / 2, D / 2 - h / 2); iM = cv2.invertAffineTransform(M)
G = cv2.warpAffine(g, M, (D, D), flags=cv2.INTER_CUBIC, borderValue=float(np.median(g))); hp = np.clip(G - cv2.GaussianBlur(G, (0, 0), .55 / res), -.45, .25)
n = int(round(LEN / res)); L0, R0, HH = int(1.2 / res), int(1.2 / res), int(1.0 / res); th, tw = 2 * HH + 1, L0 + n + R0
t = np.zeros((th, tw), np.float32); t[HH - 0:HH + 1, L0 + 2:L0 + n] = -.22; t[HH - 1:HH + 2, L0 + 2:L0 + n] -= .06; t[HH - 1:HH + 2, L0 - 1:L0 + 4] = -.36; t[HH - 2:HH + 3, L0:L0 + 3] = -.30; t[HH - 1:HH + 2, L0 + n - 1:L0 + n + 2] = .15; t = cv2.GaussianBlur(t, (0, 0), .8); t -= cv2.GaussianBlur(t, (0, 0), .55 / res)
foot = lambda x, y: (M @ np.array([(x - T.c) / res, (T.f - y) / res, 1.]))
def peaks(t, lim, off=(L0 + n, HH)):
    m = cv2.matchTemplate(hp, t, cv2.TM_CCOEFF_NORMED); pk = (m == ndi.maximum_filter(m, (13, 23))) & (m > lim); y, x = np.nonzero(pk); return [(float(m[j, i]), i + off[0], j + off[1]) for j, i in zip(y, x)]
seeds = json.load(open(f'{H}/scratch/monuments/lamps_seen.json')) if os.path.exists(f'{H}/scratch/monuments/lamps_seen.json') else [(9.7, -28.5), (8.6, -63.4), (9.5, -107.4), (31.1, -12.3)]
P = peaks(t, .30); S = []       # low bar: the features below decide
for X, Y in seeds:
    p = foot(X, Y); q = [k for k in P if abs(k[1] - p[0]) < 12 and abs(k[2] - p[1]) < 9]
    if q: k = max(q); S.append(hp[k[2] - HH:k[2] + HH + 1, k[1] - L0 - n:k[1] + R0]); print('seed', (X, Y), 'drawn template', round(k[0], 2))
if False: t2 = np.mean(S, 0); t = .7 * t2 / np.abs(t2).max() + .3 * t / np.abs(t).max(); t = np.clip(t, -1, .5) * (.55 + .45 * np.exp(-((np.arange(th) - HH)[:, None] / 4.) ** 2)).astype(np.float32); P = peaks(t.astype(np.float32), .42)
with rasterio.open(f'{H}/data/world/dsm.tif') as r: nh = r.read(1); dt = r.transform
with rasterio.open(f'{H}/data/world/dtm.tif') as r: nh = nh - r.read(1)
crown = ndi.maximum_filter(np.where(ndi.minimum_filter(nh, 3) > 4.5, nh, 0), 5); E = json.load(open(f'{H}/far-above/data/raw/osm_core.json'))['elements']; tr = pyproj.Transformer.from_crs('EPSG:4326', PROJ, always_xy=True); W = [LineString([tr.transform(q['lon'], q['lat']) for q in e['geometry']]) for e in E if e['type'] == 'way' and 'highway' in e.get('tags', {}) and len(e.get('geometry', [])) > 1]; tree = STRtree(W); C = []
def feat(x, y):
    """Isolation of a run whose foot is at x, y: contrast of the line, clutter beside it, what goes on beyond the tip, how much the tip bulges."""
    best = None
    for dy in (-1, 0, 1):
        for tilt in (-2, -1, 0, 1, 2):                                                                                                                   # posts and lenses are never quite true
            X = np.arange(x - n, x); Yc = y + dy + np.round(tilt * (np.arange(n) / n - .5)).astype(int); v = hp[Yc, X]
            if best is None or -v.mean() > best[0]: best = (-v.mean(), X, Yc, v)
    c, X, Yc, v = best; band = np.concatenate([hp[Yc + k, X] for k in (-8, -7, -6, -5, -4, 4, 5, 6, 7, 8)]); clutter = float(np.sqrt((band ** 2).mean())); gaps = float((v > -.05).mean()); q = hp[Yc[0] - 7:Yc[0] + 8, x - n - 12:x - n - 3]; beyond = float(np.sqrt((np.minimum(q, 0) ** 2).mean())); tip = hp[Yc[0] - 3:Yc[0] + 4, x - n - 2:x - n + 4]; side = np.r_[hp[Yc[14:n - 12] - 2, X[14:n - 12]], hp[Yc[14:n - 12] + 2, X[14:n - 12]]].mean(); bulge = float(side - np.r_[tip[1], tip[5]].min(0 if tip.ndim == 1 else None).mean()) if False else float(side - (np.sort(tip[1:3].mean(0))[:3].mean() + np.sort(tip[4:6].mean(0))[:3].mean()) / 2); return float(c), clutter, gaps, beyond, bulge
for s, x, y in P:
    if not (n + 20 < x < D - 20 and 12 < y < D - 12): continue
    p = iM @ np.array([x, y, 1.]); X, Y = T.c + p[0] * res, T.f - p[1] * res; i, j = int((dt.f - Y) / -dt.e), int((X - dt.c) / dt.a)
    if not (0 <= i < nh.shape[0] and 0 <= j < nh.shape[1]): continue
    d = W[tree.nearest(Point(X, Y))].distance(Point(X, Y)); c, k, gaps, beyond, bulge = feat(x, y); q = min(c, .3) / (k + .02) * .1 - gaps * .9 - max(0, beyond - .03) * 5 + min(max(bulge, 0), .25) * 3
    if d < 12: C.append(dict(x=round(X, 2), y=round(Y, 2), s=round(q, 3), d=round(d, 1), crown=round(float(crown[i, j]), 1), f=[round(v, 3) for v in (c, k, gaps, beyond, bulge)]))
C = [c for c in C if c['s'] > .55 and c['f'][4] > .04 and c['f'][2] < .3]; C.sort(key=lambda o: -o['s']); keep = []
for o in C:
    if all((o['x'] - p['x']) ** 2 + (o['y'] - p['y']) ** 2 > 6 for p in keep): keep.append(o)
json.dump(keep, open(f'{H}/scratch/monuments/lamps_cand.json', 'w')); print('candidates', len(keep), 'near Ho Plaza', [(o['x'], o['y'], o['s']) for o in keep if -30 < o['x'] < 50 and -110 < o['y'] < 5])
if '--sheet' in sys.argv:
    col = np.stack([cv2.warpAffine(b, M, (D, D), flags=cv2.INTER_CUBIC) for b in a[::-1]], 2); s = 3; W2, H2 = int(11.5 / res), int(5.2 / res); tiles = []
    for i, o in enumerate(keep):
        p = foot(o['x'], o['y']); x, y = int(round(p[0])), int(round(p[1])); q = col[max(0, y - H2 // 2):y + H2 // 2, max(0, x - n - int(1.6 / res)):x - n - int(1.6 / res) + W2]; q = cv2.copyMakeBorder(q, 0, H2 // 2 * 2 - q.shape[0], 0, W2 - q.shape[1], cv2.BORDER_CONSTANT); lo, hi = np.percentile(q, [1, 99]); q = np.clip((q - lo) / max(hi - lo, 20) * 255, 0, 255).astype(np.uint8); q = cv2.resize(q, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); fx = int((n + 1.6 / res) * s); cv2.line(q, (fx, 0), (fx, 6), (0, 0, 255), 2); cv2.putText(q, f"{i} {o['x']:.0f},{o['y']:.0f} {o['s']:.2f}", (3, q.shape[0] - 5), 0, .42, (0, 255, 255), 1); tiles.append(cv2.copyMakeBorder(q, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=(0, 0, 0)))
    for k in range(0, len(tiles), 140):
        S = tiles[k:k + 140]; S += [np.zeros_like(tiles[0])] * (-len(S) % 10); cv2.imwrite(f'{H}/scratch/monuments/lampsheet{k // 140}.jpg', np.vstack([np.hstack(S[i:i + 10]) for i in range(0, len(S), 10)]), [1, 82])
