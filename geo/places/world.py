"""The campus as numbers, for testing where a camera may be: ground, survey surface, every tree the app draws. Runs on the forge ($GEO)."""
import json, os
import numpy as np, rasterio
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; W = Path(os.path.expanduser('~/data/world')); E0, N0, RES = -1500., 1500., .5
GEN = Path(os.environ.get('FA_GEN', ROOT / 'web/public/gen'))   # another folder with trees/, props/, bridges/ when working on a machine without them

def _r(p):
    with rasterio.open(p) as d: return d.read(1)
class World:
    def __init__(s, trees=True):
        s.ground = _r(W / 'ground/terrain.tif' if (W / 'ground/terrain.tif').exists() else W / 'dtm.tif'); s.dtm = _r(W / 'dtm.tif'); s.dsm = np.maximum(_r(W / 'dsm.tif'), s.dtm)
        wl = W / 'ground/water_level.tif'
        if wl.exists(): a = _r(wl); s.ground = np.where(np.isfinite(a) & (a > 50), np.maximum(s.ground, a), s.ground)
        s.h, s.w = s.dtm.shape; sf = W / 'ground/surface.tif'
        with rasterio.open(sf) as d: c = d.read(1)   # 0.25 m classes, 23 = building
        c = (c == 23); s.house = (c[::2, ::2] | c[1::2, ::2] | c[::2, 1::2] | c[1::2, 1::2])[:s.h, :s.w]
        s.solid = np.where(s.house, s.dsm, s.dtm)    # houses and ground, no trees
        if trees: s._trees()
        s._things()
    def _trees(s):
        g = GEN / 'trees'; t = json.loads((g / 'trees.json').read_text()); raw = np.frombuffer((g / 'trees.bin').read_bytes(), 'u1').reshape(-1, t['stride'])
        u16 = lambda o: raw[:, o].astype('f8') + 256. * raw[:, o + 1]; i8 = lambda o: raw[:, o].astype('i1').astype('f8')
        s.tx = t['origin'][0] + .1 * u16(0); s.ty = t['origin'][1] + .1 * u16(2); s.tz = 100 + .01 * u16(4); s.th = .2 * raw[:, 6]; s.tr = .06 * raw[:, 7]; s.tb = .1 * raw[:, 8]
        s.tx = s.tx + .05 * i8(22); s.ty = s.ty + .05 * i8(23)
        from scipy.spatial import cKDTree
        s.kd = cKDTree(np.c_[s.tx, s.ty])
    def _things(s):
        """Lamp posts, signs, poles, statues: whatever is thin enough to swing past a lens."""
        from scipy.spatial import cKDTree
        q = []; f = GEN / 'props/placements.json'
        if f.exists():
            d = json.loads(f.read_text())
            for k in ('lamps', 'stops', 'signals', 'busstops', 'boards', 'flagpoles', 'bluelights', 'postboxes', 'hydrants', 'bins'): q += [(t['x'], t['y']) for t in d.get(k, [])]
        q += [(-19.8, 160.2), (95.7, 165.6), (15.5, 7.5), (461, -249), (118, -298), (-204, -577)]; s.kt = cKDTree(np.array(q))
    def thing(s, p):
        return s.kt.query(np.atleast_2d(np.asarray(p, 'f8'))[:, :2])[0]
    def at(s, a, e, n):
        """Bilinear sample of a raster at campus metres."""
        c = np.clip((np.asarray(e, 'f8') - E0) / RES - .5, 0, s.w - 1.001); r = np.clip((N0 - np.asarray(n, 'f8')) / RES - .5, 0, s.h - 1.001)
        c0, r0 = c.astype(int), r.astype(int); fc, fr = c - c0, r - r0
        return (a[r0, c0] * (1 - fc) + a[r0, c0 + 1] * fc) * (1 - fr) + (a[r0 + 1, c0] * (1 - fc) + a[r0 + 1, c0 + 1] * fc) * fr
    def win(s, a, e, n, r):
        c0, c1 = int((e - r - E0) / RES), int((e + r - E0) / RES) + 1; r0, r1 = int((N0 - n - r) / RES), int((N0 - n + r) / RES) + 1
        return a[max(r0, 0):max(r1, 1), max(c0, 0):max(c1, 1)]
    def crown(s, p, pad=0.):
        """How far each point (k,3) is from the nearest crown surface, metres; negative = inside leaves. Crowns are ellipsoids from the lowest leaf to the top."""
        p = np.atleast_2d(np.asarray(p, 'f8')); out = np.full(len(p), 99.)
        for i, near in enumerate(s.kd.query_ball_point(p[:, :2], 14 + pad)):
            if not near: continue
            j = np.array(near); r = np.maximum(s.tr[j], .5); lo = s.tz[j] + s.tb[j]; hi = s.tz[j] + s.th[j]; hz = np.maximum((hi - lo) / 2, .5); d = np.hypot(p[i, 0] - s.tx[j], p[i, 1] - s.ty[j])
            k = np.sqrt((d / r) ** 2 + ((p[i, 2] - (lo + hi) / 2) / hz) ** 2); out[i] = np.min((k - 1) * np.minimum(r, hz))
        return out
    def trunk(s, p):
        p = np.atleast_2d(np.asarray(p, 'f8')); d, _ = s.kd.query(p[:, :2]); return d
    def sees(s, cam, pts, skip, step=1., leaves=True):
        """Which of pts (k,3) can be seen from cam: a straight line over ground and houses and, with leaves, past every crown. The last `skip` metres do not count (the thing itself)."""
        cam = np.asarray(cam, 'f8'); pts = np.atleast_2d(np.asarray(pts, 'f8')); d = pts - cam; L = np.hypot(d[:, 0], d[:, 1]); m = int(max(L.max() / step, 2)); t = (np.arange(1, m) / m)[None, :]
        e = cam[0] + d[:, :1] * t; n = cam[1] + d[:, 1:2] * t; z = cam[2] + d[:, 2:] * t; use = (t * L[:, None] < L[:, None] - skip) & (t * L[:, None] > 1.0)
        hit = ((s.at(s.solid, e, n) > z + .25) & use).any(1)
        if leaves:
            o = np.flatnonzero(~hit)
            if len(o):
                k = use[o]; q = np.c_[e[o][k], n[o][k], z[o][k]]; r = np.repeat(np.arange(len(o)), k.sum(1))
                if len(q): hit[o[np.unique(r[s.inleaf(q)])]] = True
        return ~hit
    def inleaf(s, q, k=7):
        """True where a point is inside one of the k nearest crowns."""
        _, j = s.kd.query(q[:, :2], k=k); r = np.maximum(s.tr[j], .5) * .92; lo = s.tz[j] + s.tb[j]; hi = s.tz[j] + s.th[j]; hz = np.maximum((hi - lo) / 2, .5)
        return ((((q[:, :1] - s.tx[j]) ** 2 + (q[:, 1:2] - s.ty[j]) ** 2) / r ** 2 + ((q[:, 2:] - (lo + hi) / 2) / hz) ** 2) < 1).any(1)
