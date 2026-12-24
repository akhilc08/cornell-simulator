"""Places around the landmarks: the builder's side. One place = one Python file in art/sites/, campus metres throughout (x east, y north, z NAVD88 up).

    from lib import *
    INFO = dict(slug='bailey-plaza', name='Bailey Plaza', box=(360, 100, 450, 160))
    def build(s):
        s.pave(ring, rows(ring, 90, (.45, .6, .75), (.8, 2.0), s.rng), mat='concrete_precast', colour=BLUESTONE)
        s.put('bollard_granite', x, y, yaw)

Build and look: see the top of lib_tool.py. Formats and rules: docs/notes/sites.md.
s.g draws what stands up (all the kit's primitives: box prism plate sweep lathe tube skin ball face), s.f draws what lies flat (paving, casts no shadow)."""
import json, math, os, sys, zlib
import numpy as np
import shapely
import shapely.affinity as aff
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box as sbox
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [p for p in (os.path.join(ROOT, 'art'), HERE) if p not in sys.path]
from kit.core import *            # Geo, Frame, arr, unit, rgb, rect, circle, offset, polys, tri2d, MATBY, MATID ...
from kit.core import seg, seg_normals

CELL = 40.0
# material -> class of the ground job (geo/ground/classes.py)
CLASS_OF = dict(asphalt_path=10, asphalt_road=11, brick_paver=13, bluestone_paver=14, bluestone_smooth=14, granite_grey=14, limestone_smooth=14, cobble=14, precast_paver=27, gravel=8, mulch=5, dirt=6, leaf_litter=5, wood_weathered=25)
JOINT_DEPTH = .007


# ------------------------------------------------------------------ outlines and layouts
def ring_of(g): return poly_(g).exterior.coords
def poly_(g):
    """ring, shapely polygon or list of them -> shapely (valid)"""
    if hasattr(g, 'geom_type'): p = g
    elif len(g) and np.ndim(g[0]) == 2: p = unary_union([poly_(q) for q in g])
    else: p = Polygon(arr(g)[:, :2])
    return p if p.is_valid else p.buffer(0)
def rot2(P, deg, o=(0, 0)): c, k = math.cos(rad(deg)), math.sin(rad(deg)); P = arr(P) - o; return np.stack([P[..., 0] * c - P[..., 1] * k, P[..., 0] * k + P[..., 1] * c], -1) + o
def pieces(g, size=14.):
    """Convex pieces that cover a region: cut into squares, squares that are not convex into triangles."""
    p = poly_(g); out = []
    if p.is_empty: return out
    x0, y0, x1, y1 = p.bounds
    for i in range(int((x1 - x0) / size) + 1):
        for j in range(int((y1 - y0) / size) + 1):
            q = p.intersection(sbox(x0 + i * size, y0 + j * size, x0 + (i + 1) * size, y0 + (j + 1) * size))
            for R in polys(q):
                if abs(area(R[0])) < .02: continue
                if len(R) == 1 and Polygon(R[0]).convex_hull.area - abs(area(R[0])) < 1e-4: out.append(tidy(R[0], 1e-3, 1e-5)); continue
                V, I = tri2d(R); out += [V[t] for t in I if abs(area(V[t])) > .004]
    return out
def path_of(P, close=False):
    """Smooth curve through points (Catmull-Rom), about every 25 cm."""
    P = arr(P); n = len(P); out = []
    for i in range(n if close else n - 1):
        a, b, c, d = (P[(i - 1) % n], P[i], P[(i + 1) % n], P[(i + 2) % n]) if close else (P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n - 1)]); k = max(2, int(np.linalg.norm(c - b) / .25))
        for t in np.arange(k) / k: out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not close: out.append(P[-1])
    return arr(out)
def strip(path, a, b, close=False):
    """Region between two parallels of a path: a and b metres to its right."""
    P = arr(path); A, B = offset(P, a, close), offset(P, b, close); return poly_(np.concatenate([A, B[::-1]])) if not close else poly_(B if abs(b) > abs(a) else A).symmetric_difference(poly_(A if abs(b) > abs(a) else B))


def rows(region, deg, widths, lengths, rng, o=None, mix=None):
    """Flags in parallel courses. deg: direction of the long joints. widths: list of course widths (mix: how often), lengths: (shortest, longest). -> list of rings, not yet clipped"""
    p = poly_(region); o = arr(p.centroid.coords[0]) if o is None else arr(o); q = rot2(arr(p.envelope.exterior.coords), -deg, o) if p.geom_type != 'MultiPolygon' else rot2(np.concatenate([arr(k.exterior.coords) for k in p.geoms]), -deg, o)
    q = rot2(np.concatenate([arr(k.exterior.coords) for k in (p.geoms if hasattr(p, 'geoms') else [p])]), -deg, o); (x0, y0), (x1, y1) = q.min(0), q.max(0); out = []; y = y0 - rng.uniform(0, max(widths)); prev = arr([])
    while y < y1:
        w = float(rng.choice(widths, p=mix)); x = x0 - rng.uniform(0, lengths[1]); ends = [x]
        while x < x1:
            for _ in range(8):   # no joint within 12 cm of one in the course before
                L = rng.uniform(*lengths) if rng.random() < .8 else rng.uniform(lengths[0], .5 * (lengths[0] + lengths[1]))
                if not len(prev) or np.abs(prev - (x + L)).min() > .12: break
            out.append([(x, y), (x + L, y), (x + L, y + w), (x, y + w)]); x += L; ends.append(x)
        prev = arr(ends); y += w
    return list(rot2(arr(out), deg, o))
def tiles(region, w, h, deg=0, o=(0, 0), bond=0.):
    """Regular slabs w by h. bond .5 = running bond along w."""
    p = poly_(region); q = rot2(np.concatenate([arr(k.exterior.coords) for k in (p.geoms if hasattr(p, 'geoms') else [p])]), -deg, o) - arr(o); (x0, y0), (x1, y1) = q.min(0), q.max(0); out = []
    for j in range(math.floor(y0 / h), math.ceil(y1 / h)):
        s = (j * bond % 1.) * w
        for i in range(math.floor((x0 - s) / w), math.ceil((x1 - s) / w)): out.append([(i * w + s, j * h), ((i + 1) * w + s, j * h), ((i + 1) * w + s, (j + 1) * h), (i * w + s, (j + 1) * h)])
    return list(rot2(arr(out) + arr(o), deg, o))
def along(path, width, lengths, rng, side=0., close=False):
    """One course of stones following a path: width across, lengths (shortest, longest). side: metres to the right of the path where the course is centred."""
    L = LineString(np.concatenate([path, path[:1]]) if close else path); A, B = offset(arr(path), side - width / 2, close), offset(arr(path), side + width / 2, close); la, lb = LineString(np.concatenate([A, A[:1]]) if close else A), LineString(np.concatenate([B, B[:1]]) if close else B); t = [0.]
    while t[-1] < 1: t.append(t[-1] + rng.uniform(*lengths) / L.length)
    t = arr(t) / t[-1]; out = []
    for a, b in zip(t[:-1], t[1:]):
        k = np.linspace(a, b, max(2, int(L.length * (b - a) / .5) + 1)); p = arr([la.interpolate(v, normalized=True).coords[0] for v in k]); q = arr([lb.interpolate(v, normalized=True).coords[0] for v in k]); out.append(np.concatenate([p, q[::-1]]) if len(k) > 2 and abs(LineString(p).length - np.linalg.norm(p[-1] - p[0])) > 2e-3 else arr([p[0], p[-1], q[-1], q[0]]))
    return out


class Fractal:
    """Tiling cloud noise: n(x, y, size) is about -1..1 with features of `size` metres. The same at every level and on every run."""
    def __init__(s, seed=3, n=512):
        r = np.random.default_rng(seed); q = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None] ** 2; q[0, 0] = 1; s.n = n; s.T = []
        for _ in range(4): z = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) / q ** .8 * (q > (1.5 / n) ** 2)).real; s.T.append(z / z.std() / 2.1)
    def __call__(s, x, y, size=1., k=0):
        u, v = np.asarray(x, float) / size * 24 + 71.3 * k, np.asarray(y, float) / size * 24 + 29.1 * k; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; T, n = s.T[k % 4], s.n
        return (T[j % n, i % n] * (1 - a) + T[j % n, (i + 1) % n] * a) * (1 - b) + (T[(j + 1) % n, i % n] * (1 - a) + T[(j + 1) % n, (i + 1) % n] * a) * b
CLOUD = Fractal()


# ------------------------------------------------------------------ colours: linear base colours, turned into tints of the material they are laid in
def palette(*c):
    """palette((weight, '#rrggbb', spread), ...): colour of a stone = one entry, a little lighter or darker"""
    w = arr([q[0] for q in c]); C = arr([rgb(q[1]) for q in c]); s = arr([q[2] if len(q) > 2 else .12 for q in c])
    def draw(n, rng): k = rng.choice(len(w), n, p=w / w.sum()); return C[k] * np.exp(rng.normal(0, 1, (n, 1)) * s[k][:, None]) * np.exp(rng.normal(0, .02, (n, 3)))
    draw.mean = (C * w[:, None]).sum(0) / w.sum(); return draw
def tint_for(mat, c):
    """Vertex colour that turns this material into colour c (it can only darken: choose a light material)."""
    a = arr(MATBY[mat]['albedo']); return np.clip(arr(c) / a, 0, 1)
BLUESTONE = palette((5, '#8b9392', .10), (3, '#7e888b', .10), (2.2, '#969a90', .09), (1.2, '#8c8179', .10), (.9, '#867b80', .10), (.7, '#a19275', .12), (.35, '#9b8465', .12))
BLUESTONE_BLUE = palette((5, '#87908f', .08), (4, '#7d888c', .08), (1, '#8f938b', .08))
CONCRETE = palette((3, '#aca596', .035), (1, '#a49c8d', .04), (1, '#b2ab9d', .035))
CONCRETE_OLD = palette((3, '#9d968a', .05), (1, '#918a7e', .05), (1, '#a69f93', .05))
GRANITE = palette((3, '#a9a8a3', .05), (1, '#9d9c98', .05), (1, '#b3b1aa', .05))


# ------------------------------------------------------------------ survey
class Survey:
    """Ground of one place, cut out of the shared grids by lib_tool.py (gen: ~/scratch/sites/<slug>.npz)."""
    def __init__(s, slug):
        for d in (os.environ.get('FA_SITE_SURVEY', ''), os.path.expanduser('~/scratch/sites')):
            f = os.path.join(d, slug + '.npz')
            if d and os.path.exists(f): break
        else: raise SystemExit(f'no survey for {slug}: use lib_tool.py, it fetches one')
        q = np.load(f); s.Z, s.x0, s.y1, s.r = q['z'].astype(float), float(q['x0']), float(q['y1']), float(q['r']); s.G1 = q['g1'].astype(float); s.gx0, s.gy0 = float(q['gx0']), float(q['gy0']); s.cls = q['cls']; s.cr = float(q['cr'])
        from scipy import ndimage as ndi
        s.S = {k: ndi.gaussian_filter(s.Z, k / s.r, mode='nearest') for k in (.8, 1.6)}
    def bil(s, A, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); h, w = A.shape; i = np.clip((x - s.x0) / s.r - .5, 0, w - 1.001); j = np.clip((s.y1 - y) / s.r - .5, 0, h - 1.001); a, c = i.astype(int), j.astype(int); u, v = i - a, j - c
        return (A[c, a] * (1 - u) + A[c, a + 1] * u) * (1 - v) + (A[c + 1, a] * (1 - u) + A[c + 1, a + 1] * u) * v
    def base(s, box, step=2.):
        """The coarse heights the browser compares with today's ground."""
        x0, y0 = math.floor(box[0] / step) * step, math.floor(box[1] / step) * step; w, h = int(math.ceil((box[2] - x0) / step)) + 1, int(math.ceil((box[3] - y0) / step)) + 1; X, Y = np.meshgrid(x0 + np.arange(w) * step, y0 + np.arange(h) * step)
        i = np.clip((X - s.gx0).round().astype(int), 0, s.G1.shape[1] - 1); j = np.clip((Y - s.gy0).round().astype(int), 0, s.G1.shape[0] - 1); z = s.G1[j, i]; z0 = float(np.floor(z.min())); return dict(x0=x0, y0=y0, step=step, w=w, h=h, z0=z0, cm=((z - z0) * 100).round(1).ravel().tolist())


# ------------------------------------------------------------------ the place
class Site:
    def __init__(s, slug, lod=0, info=None, survey=None):
        s.slug, s.lod, s.info = slug, lod, info or {}; s.box = s.info['box']; s.rng = np.random.default_rng(zlib.crc32(slug.encode())); s.sv = survey or Survey(slug)
        s.g = Geo(lod, zlib.crc32(slug.encode()), .3, .006); s.f = Geo(lod, zlib.crc32(slug.encode()) + 1, .2, .004); s.g.default = 'concrete_precast'; s.f.default = 'concrete_precast'
        s.d = Geo(lod, zlib.crc32(slug.encode()) + 2, .2, .003); s.d.default = 'paint_smooth'      # marks on ground that is not ours: z = height above whatever is drawn there, laid down in the browser
        s.outlines = []
        s.cards, s.cuts, s.items, s.solids, s.picks, s.beds, s.prints, s.decals, s.logs, s.level = [], [], {}, [], [], [], [], [], [], []; s.ddecals = []
        for k in ('box_', 'prism', 'plate', 'sweep', 'lathe', 'tube', 'skin', 'ball', 'face'): setattr(s, k.rstrip('_') if k != 'box_' else 'block', getattr(s.g, k.rstrip('_')))
    def warn(s, t): s.logs.append(t) if t not in s.logs else None

    # ---- ground
    def z(s, x, y, smooth=.8):
        """Ground height. smooth: 0 as surveyed, .8 or 1.6 metres (paving is laid flatter than a survey is). Levels set with s.set_level win."""
        q = s.sv.bil(s.sv.S[smooth] if smooth else s.sv.Z, x, y)
        for p, f in s.level:
            m = shapely.contains_xy(p, x, y)
            if np.any(m): q = np.where(m, f(np.asarray(x, float), np.asarray(y, float)), q)
        return q if np.ndim(q) else float(q)
    def set_level(s, region, z):
        """Inside this region the paving lies at height z, a number or a plane [a, b, c]: a x + b y + c."""
        f = (lambda x, y: np.full(np.shape(x), float(z))) if np.ndim(z) == 0 else (lambda x, y: z[0] * x + z[1] * y + z[2]); p = poly_(region).buffer(.02); shapely.prepare(p); s.level.append((p, f)); return s
    def fit(s, region, step=.5):
        """Plane through the ground of a region: [a, b, c]."""
        p = poly_(region); x0, y0, x1, y1 = p.bounds; X, Y = (q.ravel() for q in np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step))); m = shapely.contains_xy(p, X, Y); X, Y = X[m], Y[m]; Z = s.sv.bil(s.sv.Z, X, Y); A = np.c_[X - X.mean(), Y - Y.mean(), np.ones(len(X))]; w = np.ones(len(X))
        for _ in range(6): c = np.linalg.lstsq(A * w[:, None], Z * w, rcond=None)[0]; e = Z - A @ c; w = 1 / (1 + (e / .03) ** 2)
        return [float(c[0]), float(c[1]), float(c[2] - c[0] * X.mean() - c[1] * Y.mean())]
    def at(s, x, y, yaw=0, up=0., z=None): """Frame standing on the ground, x along yaw (degrees from east), z up."""; return Frame((x, y, (s.z(x, y) if z is None else z) + up)).turn(yaw)

    # ---- paving
    def pave(s, region, stones, mat='concrete_precast', colour=CONCRETE, lift=.014, joint=.006, bevel=.0035, depth=JOINT_DEPTH, bed=('dirt', '#6d6455'), lip=.0012, card=True, cut=True, grain=True, dirt=.10, smooth=.8, name='stone', turn=None):
        """Lay stones (rings) in a region. Each is its own block: bevelled, a hair off level, its own colour and its own piece of the texture. bed: what is seen in the joints."""
        P = poly_(region)
        if P.is_empty: return s
        Q = shapely.polygons([arr(r)[:, :2] for r in stones]) if len({len(r) for r in stones}) == 1 else np.array([Polygon(arr(r)[:, :2]) for r in stones]); shapely.prepare(P); inside = shapely.covers(P, Q); hit = shapely.intersects(P, Q) & ~inside; groups = {}; cut_ = []
        for q in Q[inside]: r = arr(q.exterior.coords)[:-1]; r = r if area(r) > 0 else r[::-1]; groups.setdefault(len(r), []).append(r)
        for q in shapely.intersection(Q[hit], P):
            for R in polys(q):
                if abs(area(R[0])) < .003 or 2 * abs(area(R[0])) / Polygon(R[0]).length < .02: continue
                r = tidy(R[0], .004, 1e-6)
                if len(r) < 3: continue
                if len(R) == 1 and Polygon(r).convex_hull.area - abs(area(r)) < 1e-4: groups.setdefault(len(r), []).append(r)
                else: V, I = tri2d(R); cut_ += [V[t] for t in I if abs(area(V[t])) > 5e-4] if len(R) > 1 else [r]
        for n, R in groups.items(): s._slabs(arr(R), mat, colour, lift, joint, bevel, depth, lip, grain, dirt, smooth, turn)
        for r in cut_:   # a notch in it: triangles would show, so bevel its outline as a whole
            c = tint_for(mat, colour(1, s.rng)[0]); o = s.rng.uniform(0, 3, 2); s._odd(r, mat, c, lift, joint, bevel, depth, smooth, o)
        if s.lod == 0 and bed: s.sheet(P, bed[0], tint_for(bed[0], rgb(bed[1])), lift - depth - .035, 1.5, smooth)      # deep, for the same reason as in cast()
        if card: s.card(P, mat, tint_for(mat, getattr(colour, 'mean', rgb('#9a958a'))), lift, smooth)
        if cut: s.cut(P)
        return s

    def _slabs(s, Q, mat, colour, lift, joint, bevel, depth, lip, grain, dirt, smooth, turn=None):
        """Q: (k, n, 2) convex rings, counterclockwise."""
        k, n = Q.shape[:2]; d = unit(np.roll(Q, -1, 1) - Q); nr = np.stack([d[..., 1], -d[..., 0]], -1); m = (np.roll(nr, 1, 1) + nr) / np.maximum(1 + (np.roll(nr, 1, 1) * nr).sum(-1), .35)[..., None]
        size = np.linalg.norm(np.roll(Q, -1, 1) - Q, axis=2).min(1); j = np.minimum(joint / 2, .2 * size)[:, None, None]; b = np.minimum(bevel, .2 * size)[:, None, None]; lod = s.lod; A = Q - m * j if lod == 0 else Q; B = A - m * b; c = Q.mean(1); r = s.rng
        L = np.linalg.norm(np.roll(Q, -1, 1) - Q, axis=2); e = L.argmax(1); a = np.arctan2(d[np.arange(k), e, 1], d[np.arange(k), e, 0]) if turn is None else np.full(k, rad(turn)); a = a + (r.integers(0, 2, k) * math.pi if grain else r.integers(0, 4, k) * math.pi / 2); ca, sa = np.cos(a), np.sin(a); o = r.uniform(0, 6, (k, 2))
        uv = lambda X: np.stack([(X[..., 0] - c[:, None, 0]) * ca[:, None] + (X[..., 1] - c[:, None, 1]) * sa[:, None], -(X[..., 0] - c[:, None, 0]) * sa[:, None] + (X[..., 1] - c[:, None, 1]) * ca[:, None]], -1) + o[:, None]
        tl = r.normal(0, lip, (k, 2)) / np.maximum(L.max(1), .2)[:, None] * 2; up = r.normal(0, lip * .7, k); top = lambda X: s.z(X[..., 0], X[..., 1], smooth) + lift + (up[:, None] + ((X - c[:, None]) * tl[:, None]).sum(-1) if lod == 0 else 0)
        zb = top(B); gx = (s.z(c[:, 0] + .3, c[:, 1], smooth) - s.z(c[:, 0] - .3, c[:, 1], smooth)) / .6 + tl[:, 0]; gy = (s.z(c[:, 0], c[:, 1] + .3, smooth) - s.z(c[:, 0], c[:, 1] - .3, smooth)) / .6 + tl[:, 1]; U = unit(np.stack([-gx, -gy, np.ones(k)], 1))
        C = tint_for(mat, colour(k, r))[:, None].repeat(n, 1); C = C * np.exp(s.grime(B, dirt))[..., None] if dirt else C; fan = np.array([(0, i, i + 1) for i in range(1, n - 1)])
        if lod: s.f.add(np.concatenate([B if lod == 0 else A, top(A)[..., None]], -1).reshape(-1, 3), U.repeat(n, 0), uv(A).reshape(-1, 2), (fan[None] + n * np.arange(k)[:, None, None]).reshape(-1, 3), mat, C.reshape(-1, 3)); return
        za = top(A) - depth; NA = unit(np.concatenate([(np.roll(nr, 1, 1) + nr) * .55, np.full((k, n, 1), .55)], -1)); P = np.concatenate([np.concatenate([B, zb[..., None]], -1), np.concatenate([A, za[..., None]], -1)], 1); N = np.concatenate([U[:, None].repeat(n, 1), NA], 1); T = np.concatenate([uv(B), uv(A)], 1); ring = np.array([q for i in range(n) for q in ((n + i, n + (i + 1) % n, (i + 1) % n), (n + i, (i + 1) % n, i))]); I = np.concatenate([fan, ring])
        s.f.add(P.reshape(-1, 3), N.reshape(-1, 3), T.reshape(-1, 2), (I[None] + 2 * n * np.arange(k)[:, None, None]).reshape(-1, 3), mat, np.concatenate([C, C * .72], 1).reshape(-1, 3))

    def cast(s, region, mod=(1.8, 1.8), deg=0., o=None, colour=CONCRETE, mat='concrete_walk', lift=.014, joint=.007, bevel=.007, depth=.011, dirt=1., cell=.17, lip=.0015, tilt=.0010, chips=.05, smooth=.8, off=0., card=True, cut=True, bed='#5d564a', w=.2):
        """Concrete walk poured in bays: mod = (along deg, across). Every bay is one stiff slab with tooled edges and lies on one bay of the texture; its colour is laid on in 17 cm steps: dirt along the joints, wear in the middle, blotches, runs, spills. dirt: 0 new .. 2 filthy."""
        P = poly_(region); r = s.rng; o = arr(P.envelope.exterior.coords[0]) if o is None else arr(o); e = arr([math.cos(rad(deg)), math.sin(rad(deg))]); f = arr([-e[1], e[0]]); M = MATBY[mat].get('module') or mod[1]; mean = getattr(colour, 'mean', rgb('#aaa396'))
        if card: s.card(P, mat, tint_for(mat, mean), lift, smooth)
        if cut: s.cut(P)
        L = lambda X: np.stack([(X - o) @ e, (X - o) @ f], -1); G = lambda Q: o + Q[..., :1] * e + Q[..., 1:2] * f
        if s.lod:
            V, I = s.mesh2(P, (2.4, 5.)[s.lod - 1]); q = L(V); z = s.z(V[:, 0], V[:, 1], smooth) + lift; C = np.clip(tint_for(mat, mean) * np.exp(.10 * dirt * CLOUD(V[:, 0], V[:, 1], 5.) - .03 * dirt)[:, None], 0, 1); s.f.add(np.c_[V, z], (0, 0, 1), np.stack([q[:, 1] / mod[1], q[:, 0] / mod[0]], 1) * M, I, mat, C, w); return s
        q = L(np.concatenate([arr(k.exterior.coords) for k in (P.geoms if hasattr(P, 'geoms') else [P])])); a, h = mod; P2 = shapely.transform(P, L); shapely.prepare(P2)
        for j in range(math.floor(q[:, 1].min() / h + 1e-6), math.ceil(q[:, 1].max() / h - 1e-6)):
            sh = (j % 2) * off * a
            for i in range(math.floor((q[:, 0].min() - sh) / a + 1e-6), math.ceil((q[:, 0].max() - sh) / a - 1e-6)):
                x0, y0 = i * a + sh, j * h; B = sbox(x0, y0, x0 + a, y0 + h); c0 = colour(1, r)[0]; k = r.integers(0, 30, 2); up, t = r.normal(0, lip), r.normal(0, tilt, 2); ch = r.random(4) < chips; cs = r.uniform(.015, .055, (4, 2)); sd = r.uniform(0, 99)
                if not P2.intersects(B): continue
                whole = P2.buffer(1e-4).covers(B)
                if whole and ch.any(): K = [(x0, y0), (x0 + a, y0), (x0 + a, y0 + h), (x0, y0 + h)]; B = Polygon([p for n_ in range(4) for p in ([K[n_]] if not ch[n_] else [arr(K[n_]) + unit(arr(K[n_ - 1]) - K[n_]) * cs[n_, 0], arr(K[n_]) + unit(arr(K[(n_ + 1) % 4]) - K[n_]) * cs[n_, 1]])])
                for R in polys(B if whole else P2.intersection(B)):
                    if abs(area(R[0])) < .004 or 2 * abs(area(R[0])) / Polygon(R[0]).length < .02: continue
                    s._bay(R, (x0, y0, a, h), G, mat, M, c0, k, lift + up, t, joint, bevel, depth, dirt, cell, smooth, sd, w)
        if bed: s.sheet(P, 'dirt', tint_for('dirt', rgb(bed)), lift - depth * .8 - .035, 1.5, smooth)      # deep: a bay is a stiff plane, the bed follows the ground, and where the ground is humped it came up through the slab
        return s
    def _bay(s, R, box, G, mat, M, c0, k, lift, t, joint, bevel, depth, dirt, cell, smooth, sd, w):
        """One slab: rings in the walk's own metres (outer, holes), box = its bay."""
        from kit.building import grid
        x0, y0, a, h = box; R = [tidy(q, .003, 1e-7) for q in R]; A = [offset(q, -joint / 2) for q in R]; B = [offset(q, -bevel) for q in A]
        if not Polygon(B[0], B[1:]).is_valid or area(B[0]) <= 0: B = A
        X = np.concatenate(A); W = G(X); z = s.z(W[:, 0], W[:, 1], smooth); m = X.mean(0)
        if len(X) > 3 and abs(area(R[0])) > .25: e = np.linalg.lstsq(np.c_[X - m, np.ones(len(X))], z, rcond=None)[0]
        else: g_ = G(arr([m, m + [.3, 0], m + [0, .3]])); q = s.z(g_[:, 0], g_[:, 1], smooth); e = arr([(q[1] - q[0]) / .3, (q[2] - q[0]) / .3, q[0]])
        H = lambda Q: (Q - m) @ (e[:2] + t) + e[2] + lift; o3 = G(arr([[0, 0], [1, 0], [0, 1]])); up = unit(np.cross(np.append(o3[1] - o3[0], e[0] + t[0]), np.append(o3[2] - o3[0], e[1] + t[1]))); uv = lambda Q: np.stack([(k[0] + (Q[:, 1] - y0) / h) * M, (k[1] + (Q[:, 0] - x0) / a) * M], 1)
        gx, gy = (np.concatenate([[-9], q0 + np.concatenate([[.045], np.linspace(.13, L_ - .13, max(2, int(round((L_ - .26) / cell)) + 1)), [L_ - .045]]), [9999]]) for q0, L_ in ((x0, a), (y0, h)))
        V, I = grid(Polygon(B[0], B[1:]), gx, gy)
        if not len(I): return
        d = np.minimum(np.minimum(V[:, 0] - x0, x0 + a - V[:, 0]), np.minimum(V[:, 1] - y0, y0 + h - V[:, 1])).clip(0); Q = G(V); x, y = Q[:, 0], Q[:, 1]; n1, n2, n3 = CLOUD(x, y, 1.3, 1), CLOUD(x + sd, y, .5, 2), CLOUD(x, y, 6., 3)
        l = dirt * (-.10 * np.exp(-d / .035) * (1 + .7 * n2) - .05 * np.exp(-d / .14) + .055 * n1 + .035 * n2 + .07 * n3 - .16 * np.clip(CLOUD(x, y, 2.3, 2) - 1.05, 0, 1)); warm = dirt * (.030 * n1 - .025 * n3); C = np.clip(tint_for(mat, c0) * np.exp(l[:, None] + warm[:, None] * [1., .1, -1.2]), 0, 1); s.f.add(np.c_[Q, H(V)], up, uv(V), I, mat, C, w)
        for r_, b_ in zip(A, B):      # tooled edge: round arris down into the joint
            n = len(r_); dd = unit(np.roll(r_, -1, 0) - r_); nr = np.stack([dd[:, 1], -dd[:, 0]], 1); na = unit(np.roll(nr, 1, 0) + nr); f3 = lambda v: v[:, :1] * np.append(o3[1] - o3[0], 0) + v[:, 1:2] * np.append(o3[2] - o3[0], 0); NA = unit(f3(na) + [0, 0, .45]); c = tint_for(mat, c0) * math.exp(-.16 * min(1, dirt)); I = [q for i in range(n) for q in ((n + i, n + (i + 1) % n, (i + 1) % n), (n + i, (i + 1) % n, i))]
            s.f.add(np.concatenate([np.c_[G(b_), H(b_)], np.c_[G(r_), H(r_) - depth]]), np.concatenate([np.tile(up, (n, 1)), NA]), np.concatenate([uv(b_), uv(r_)]), I, mat, np.concatenate([np.tile(c, (n, 1)), np.tile(c * .62, (n, 1))]), w)

    def soil(s, path, w0=.12, w1=.5, side=1, mat='sand', tint='#85765f', lift=.004, seed=0, step=.12, lump=.012, over=.10, smooth=.8):
        """The bare strip where a walk meets grass: trodden soil of ragged width (w0 to w1 metres) along the right-hand side of a path (side -1: left), spilling `over` the slab in places. Grass stays off it."""
        L = LineString(path); n = max(3, int(L.length / step)); t = np.linspace(0, L.length, n + 1); C = arr([L.interpolate(q).coords[0] for q in t]); nr = (offset(C, 1., False) - C) * side; k = np.clip(.5 + .55 * CLOUD(t, t * 0 + seed * 7.7, 5.) + .28 * CLOUD(t, t * 0 + seed * 3.1, .7, 1), 0, 1); end = np.minimum(1, np.minimum(t, L.length - t) / .8); wo = (w0 + (w1 - w0) * k) * end + .01; wi = over * np.clip(CLOUD(t, t * 0 + 5 + seed, 1.6, 2) - .1, 0, 1) * end + .004
        if s.lod: return s
        O, In = C + nr * wo[:, None], C - nr * wi[:, None]; P = Polygon(np.concatenate([In, O[::-1]])).buffer(0); F = [(-1., -.0005, In), (0., .009, C), (.35, lump, C + nr * (wo * .35)[:, None]), (.75, lump * .8, C + nr * (wo * .75)[:, None]), (1., -.012, O)]
        V, N_, I = [], [], []
        for i, (_, h, q) in enumerate(F): b = (h + (lump * .9 * CLOUD(q[:, 0], q[:, 1], .22, 1) + lump * .8 * CLOUD(q[:, 0], q[:, 1], .6, 2)) * (0 < i < 4)) + (.016 if i < 2 else lift); V.append(np.c_[q, s.z(q[:, 0], q[:, 1], smooth) + b])
        V = arr(V); a = np.arange((n + 1) * 5).reshape(5, n + 1); q = a[:-1, :-1].ravel(), a[:-1, 1:].ravel(), a[1:, 1:].ravel(), a[1:, :-1].ravel(); I = np.concatenate([np.stack([q[0], q[1], q[2]], 1), np.stack([q[0], q[2], q[3]], 1)]); W = V.reshape(-1, 3); fn = np.cross(W[I[:, 1]] - W[I[:, 0]], W[I[:, 2]] - W[I[:, 0]]); fn *= np.sign(fn[:, 2:]) + (fn[:, 2:] == 0); N_ = np.zeros_like(W); [np.add.at(N_, I[:, j], fn) for j in range(3)]
        c = tint_for(mat, rgb(tint)); C_ = np.clip(c * np.exp(.22 * CLOUD(W[:, 0], W[:, 1], .8, 3) + .12 * CLOUD(W[:, 0], W[:, 1], .2))[:, None], 0, 1); s.f.add(W, unit(N_), W[:, :2], I, mat, C_)
        G = Polygon(np.concatenate([C, O[::-1]])).buffer(0); s.card(G, mat, c, .006, smooth); return s

    def _odd(s, r, mat, c, lift, joint, bevel, depth, smooth, o):
        r = arr(r); r = r if area(r) > 0 else r[::-1]; A = offset(r, -joint / 2) if s.lod == 0 else r; B = offset(A, -bevel) if s.lod == 0 else A
        if s.lod == 0 and not (Polygon(B).is_valid and area(B) > 0): B = A
        V, I = tri2d([B]); z = lambda X: s.z(X[:, 0], X[:, 1], smooth) + lift; s.f.add(np.c_[V, z(V)], (0, 0, 1), V + o, I, mat, c)
        if s.lod == 0:
            n = len(r); d = unit(np.roll(A, -1, 0) - A); nr = np.stack([d[:, 1], -d[:, 0]], 1); NA = unit(np.c_[(np.roll(nr, 1, 0) + nr) * .55, np.full(n, .55)]); I = [q for i in range(n) for q in ((n + i, n + (i + 1) % n, (i + 1) % n), (n + i, (i + 1) % n, i))]; s.f.add(np.concatenate([np.c_[B, z(B)], np.c_[A, z(A) - depth]]), np.concatenate([np.tile([0, 0, 1.], (n, 1)), NA]), np.concatenate([B, A]) + o, I, mat, np.concatenate([np.tile(c, (n, 1)), np.tile(c * .72, (n, 1))]))

    def grime(s, X, amount):
        """Slow light and dark over the whole place: traffic, salt, damp. log of the brightness."""
        x, y = X[..., 0], X[..., 1]; q = np.zeros(x.shape); r = np.random.default_rng(7)
        for k, w in ((.09, .5), (.23, .35), (.61, .3), (1.7, .22)):
            for _ in range(3): a, p, t = r.uniform(0, TAU), r.uniform(0, TAU), k * r.uniform(.7, 1.4) * TAU; q = q + w * np.sin((x * math.cos(a) + y * math.sin(a)) * t / 1.7 + p + 1.3 * np.sin((x * math.sin(a) - y * math.cos(a)) * t / 3.1 + p * 2))
        return q * amount * .45

    def mesh2(s, region, step):
        """A region cut along a grid, so that it can follow the ground: vertices and triangles."""
        P = poly_(region); x0, y0, x1, y1 = P.bounds; from kit.building import grid; return grid(P, np.arange(math.floor(x0 / step), math.ceil(x1 / step) + 1) * step, np.arange(math.floor(y0 / step), math.ceil(y1 / step) + 1) * step)
    def sheet(s, region, mat, tint=None, lift=0., step=1.5, smooth=.8, geo=None):
        """A thin skin on the ground: joint filler, asphalt, mulch, gravel."""
        V, I = s.mesh2(region, step)
        if not len(I): return s
        gx = (s.z(V[:, 0] + .3, V[:, 1], smooth) - s.z(V[:, 0] - .3, V[:, 1], smooth)) / .6; gy = (s.z(V[:, 0], V[:, 1] + .3, smooth) - s.z(V[:, 0], V[:, 1] - .3, smooth)) / .6; (geo or s.f).add(np.c_[V, s.z(V[:, 0], V[:, 1], smooth) + lift], unit(np.c_[-gx, -gy, np.ones(len(V))]), V, I, mat, tint); return s
    def card(s, region, mat, tint=(1, 1, 1), lift=.014, smooth=.8, z=None):
        """Say that people walk here, and that no grass grows here."""
        if s.lod: return s
        s.outline(region, mat); V, I = s.mesh2(region, 2.5)
        if len(I): h = s.z(V[:, 0], V[:, 1], smooth) + lift if z is None else (np.full(len(V), float(z)) if np.ndim(z) == 0 else z[0] * V[:, 0] + z[1] * V[:, 1] + z[2]); s.cards.append((np.c_[V, h], I, mat_id(mat), arr(tint)))
        return s
    walk = card
    def outline(s, region, mat):
        """Tell the ground job where a surface really ends (gen/sites/outlines.json). card() does it for everything that is laid here; call it for a path that the terrain draws but that you have traced better."""
        if s.lod == 0: s.outlines += [dict(cls=CLASS_OF.get(mat, 9), rings=[q.round(3).tolist() for q in R]) for R in polys(poly_(region)) if abs(area(R[0])) > .3]
        return s
    def cut(s, region, inset=.03):
        """Let the drawn ground down under this region."""
        if s.lod == 0: s.cuts += pieces(poly_(region).buffer(-inset, join_style='mitre'))
        return s

    # ---- things
    def put(s, name, x, y, yaw=0., scale=1., z=None, up=0.):
        """A copy of a part, standing on the ground (see lib_parts.py)."""
        if s.lod == 0: s.items.setdefault(name, []).append([round(float(x), 3), round(float(y), 3), round(float(s.z(x, y) if z is None else z), 3), round(float(yaw) % 360, 1), round(float(scale), 3), round(float(up), 3)])
        return s
    def solid(s, ring, z0, z1): s.solids.append((arr(poly_(ring).exterior.coords)[:-1], float(z0), float(z1))); return s
    def pick(s, id, name, ring, z0, z1): s.picks.append(dict(id=id, name=name, poly=arr(poly_(ring).exterior.coords)[:-1].round(2).tolist(), y0=round(float(z0), 2), y1=round(float(z1), 2))); return s
    def bed(s, region, plant=None, h=None, mat='mulch', tint=None, lift=.0, **k):
        """Planting bed: mulch from here, plants from the grass job, which reads place.json `beds`: outline, plant, height, spacing."""
        if s.lod < 2: s.sheet(region, mat, tint, lift, 1.0, .8)
        if s.lod == 0:
            for R in polys(poly_(region)): s.beds.append(dict(poly=R[0].round(2).tolist(), plant=plant, h=h, **k))
        return s

    def wall(s, path, h, t, mat='llenroc_ashlar', top=None, coping=None, cap_h=.09, over=.03, foot=.5, close=False, tint=None, lengths=(.8, 1.5), solid=True, cap_tint=None, w=None):
        """Low wall along a path, t thick to the right of it. h: height above the ground at every point; top: one level top instead (number or list per point). coping: material of the capstones, laid in single lengths."""
        P = arr(path); n = len(P); zg = s.z(P[:, 0], P[:, 1]); zt = zg + h if top is None else np.broadcast_to(arr(top), n).astype(float); g = s.g; A, B = P, offset(P, t, close); ch = cap_h if coping else 0; u = 0.; lod = s.lod
        idx = range(n if close else n - 1); smooth = 25
        NA, _ = seg_normals(A, close, smooth); NB, _ = seg_normals(B, close, smooth)
        for i in idx:
            j = (i + 1) % n; L = float(np.linalg.norm(P[j] - P[i])); zl = min(zg[i], zg[j]) - foot
            for R, N, sg in ((A, -NA, 1), (B, NB, 1)):
                a, b = R[i], R[j]; q = arr([(*a, zg[i] - foot), (*b, zg[j] - foot), (*b, zg[j] + min(.35, (zt[j] - ch - zg[j]) * .5)), (*a, zg[i] + min(.35, (zt[i] - ch - zg[i]) * .5)), (*b, zt[j] - ch), (*a, zt[i] - ch)]); ww = arr([.75, .75, .32, .32, .6, .6]) if w is None else np.full(6, w)
                g.add(q, np.concatenate([np.repeat(N[i][[0]], 1, 0), N[i][[1]], N[i][[1]], N[i][[0]], N[i][[1]], N[i][[0]]]) @ arr([[1, 0, 0], [0, 1, 0]]), np.c_[[u, u + L, u + L, u, u + L, u], q[:, 2]], [(0, 1, 2), (0, 2, 3), (3, 2, 4), (3, 4, 5)], mat, tint, ww)
            u += L
        if not close:
            for i, sg in ((0, -1), (n - 1, 1)):
                d = unit(P[1] - P[0] if i == 0 else P[-1] - P[-2]) * sg; q = arr([(*A[i], zg[i] - foot), (*B[i], zg[i] - foot), (*B[i], zt[i] - ch), (*A[i], zt[i] - ch)]); g.add(q, (*d, 0), np.c_[[0, t, t, 0], q[:, 2]], [(0, 1, 2), (0, 2, 3)], mat, tint, .45 if w is None else w)
        if coping: s.coping(P, t, zt, coping, cap_h, over, lengths, close, cap_tint)
        else: q = np.stack([np.c_[A, zt], np.c_[B, zt]], 1); g.skin(q.transpose(1, 0, 2), mat, closed=close, smooth=20, tint=tint)
        if solid and lod == 0:
            for i in idx: j = (i + 1) % n; s.solids.append((arr([A[i], A[j], B[j], B[i]]), float(min(zg[i], zg[j]) - .3), float(max(zt[i], zt[j]))))
        return s
    def coping(s, path, t, z, mat='bluestone_smooth', h=.09, over=.03, lengths=(.8, 1.5), close=False, tint=None, colour=None, bevel=.008, joint=.006):
        """Capstones, one by one, on a wall t thick to the right of the path; z: height of their top at every point."""
        P = arr(path); z = np.broadcast_to(arr(z), len(P)).astype(float); L = LineString(np.concatenate([P, P[:1]]) if close else P); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.concatenate([P, P[:1]]) if close else P, axis=0), axis=1))]); zz = np.append(z, z[0]) if close else z
        for r in along(P, t + 2 * over, lengths, s.rng, t / 2, close):
            q = arr(r); q = q if area(q) > 0 else q[::-1]; zv = arr([np.interp(L.project(Point(v)), d, zz) for v in q]); c = (1 if colour is None else tint_for(mat, colour(1, s.rng)[0])) * (1 if tint is None else arr(tint)) * np.exp(s.rng.normal(0, .05)); s.slab(q, zv + s.rng.normal(0, .0015 if s.lod == 0 else 0), h, mat, c, bevel, joint)
        return s
    def slab(s, ring, z, h, mat, tint=None, bevel=.006, joint=0., geo=None, skirt=True, w=None):
        """One block with a top at z (a number or one per corner), h thick, all upper edges bevelled."""
        g = geo or s.g; q = arr(ring); q = q if area(q) > 0 else q[::-1]; n = len(q); z = np.broadcast_to(arr(z), n).astype(float); lod = s.lod; A = offset(q, -joint / 2) if joint and lod == 0 else q; b = bevel if lod == 0 else 0; B = offset(A, -b) if b else A; o = g.uvo(mat); d = unit(np.roll(A, -1, 0) - A); nr = np.stack([d[:, 1], -d[:, 0]], 1); T = 1. if tint is None else tint
        V, I = tri2d([B]); e = np.linalg.lstsq(np.c_[A - A.mean(0), np.ones(n)], z, rcond=None)[0]; up = unit([-e[0], -e[1], 1.]); g.add(np.c_[B, z], up, B + o, I, mat, T, w); L = np.linalg.norm(np.roll(A, -1, 0) - A, axis=1); u = np.concatenate([[0], np.cumsum(L)])
        for i in range(n):
            j = (i + 1) % n; a, c = A[i], A[j]; N = (*nr[i], 0)
            if b: m = unit(arr([*nr[i], 0]) + up); g.add([(*a, z[i] - b), (*c, z[j] - b), (*B[j], z[j]), (*B[i], z[i])], [N, N, up, up], arr([(u[i], -b), (u[i + 1], -b), (u[i + 1], 0), (u[i], 0)]) + o, [(0, 1, 2), (0, 2, 3)], mat, T, w)
            if skirt: g.add([(*a, z[i] - h), (*c, z[j] - h), (*c, z[j] - b), (*a, z[i] - b)], N, arr([(u[i], -h), (u[i + 1], -h), (u[i + 1], -b), (u[i], -b)]) + o, [(0, 1, 2), (0, 2, 3)], mat, T, w)
        return s
    def kerb(s, path, w=.15, h=.13, mat='granite_grey', lengths=(1.2, 2.4), colour=GRANITE, close=False, down=.35, bevel=.012):
        """Kerbstones laid in single lengths, w wide to the right of the path, standing h above the ground on its left."""
        P = arr(path); L = LineString(np.concatenate([P, P[:1]]) if close else P)
        for r in along(P, w, lengths, s.rng, w / 2, close): q = arr(r); s.slab(q, s.z(q[:, 0], q[:, 1]) + h + s.rng.normal(0, .002), h + down, mat, tint_for(mat, colour(1, s.rng)[0]), bevel, .008)
        return s
    def crack(s, path, w=.004, mat='dirt', tint='#3a352d', lift=.0155, wander=.03, smooth=.8):
        """A hairline crack along a path: a dark ribbon that wanders and breaks off."""
        if s.lod: return s
        P = path_of(path); k = len(P); r = s.rng; a = np.cumsum(r.normal(0, wander * .35, k)); a -= np.linspace(a[0], a[-1], k); b = a + r.normal(0, wander * .12, k); q = offset(P, 1., False) - P; C = P + q * b[:, None]; h = w * (.35 + 1.1 * r.random(k)) * np.minimum(1, np.minimum(np.arange(k), np.arange(k)[::-1]) / 3 + .15); A, B = C + q * h[:, None], C - q * h[:, None]; z = s.z(C[:, 0], C[:, 1], smooth) + lift
        V = np.concatenate([np.c_[A, z], np.c_[B, z]]); i = np.arange(k - 1); s.f.add(V, (0, 0, 1), V[:, :2] * 3, np.concatenate([np.stack([i, i + 1, k + i + 1], 1), np.stack([i, k + i + 1, k + i], 1)]), mat, tint_for(mat, rgb(tint)) if isinstance(tint, str) else tint); return s
    def mark(s, region, colour, mat='paint_smooth', up=.004, step=.4, wear=0., w=.2, geo=None):
        """Something painted, spilt or let into ground that somebody else draws (the terrain's asphalt, a lawn): laid on it in the browser. up: metres above it. wear: share that has gone."""
        V, I = s.mesh2(region, step)
        if len(I): c = tint_for(mat, rgb(colour)); C = np.clip(c * np.exp(s.grime(V, .22) + s.rng.normal(0, .03, len(V)))[:, None], 0, 1); s.d.add(np.c_[V, np.full(len(V), up)], (0, 0, 1), V, I, mat, C, w)
        return s
    def decal(s, name, x, y, yaw=0., scale=1., tint=(1, 1, 1), on='card', lift=.0152, up=.0025, smooth=.8, lod=0, stretch=1.):
        """A picture from the atlas of lib_decals.py laid flat, centred on (x, y), its own `up` pointing along yaw + 90. on='card': on paving of this place (lift as in pave), on='ground': on whatever the terrain draws there."""
        if s.lod > lod: return s
        import lib_decals; u0, v0, u1, v1, w, h = lib_decals.RECTS[name]; w, h = w * scale * stretch, h * scale; s.decal_atlas = lib_decals.ATLAS; nx, ny = max(1, math.ceil(w / .7)), max(1, math.ceil(h / .7)); X = np.linspace(-w / 2, w / 2, nx + 1); Y = np.linspace(-h / 2, h / 2, ny + 1)
        q = rot2(np.stack(np.meshgrid(X, Y), -1).reshape(-1, 2), yaw) + [x, y]; z = np.full(len(q), up) if on == 'ground' else s.z(q[:, 0], q[:, 1], smooth) + lift; P = np.c_[q, z]; n = nx + 1; L = s.ddecals if on == 'ground' else s.decals; U = np.linspace(u0, u1, nx + 1); V = np.linspace(v1, v0, ny + 1)
        for j in range(ny):
            for i in range(nx): k = j * n + i; L.append((P[[k, k + 1, k + n + 1, k + n]], (0, 0, 1), (U[i], V[j + 1], U[i + 1], V[j]), tint))
        return s
    def blot(s, x, y, r, mat, tint, lift=.0165, squash=1., yaw=0., smooth=.8, n=14, rough=.18):
        """A flat irregular spot: patch, gum, spill."""
        if s.lod: return s
        t = np.arange(n) * TAU / n; q = r * (1 + s.rng.normal(0, rough, n)); P = rot2(np.stack([q * np.cos(t), q * np.sin(t) * squash], 1), yaw) + [x, y]; P = np.concatenate([[[x, y]], P]); s.f.add(np.c_[P, s.z(P[:, 0], P[:, 1], smooth) + lift], (0, 0, 1), P + s.rng.uniform(0, 3, 2), [(0, i + 1, (i + 1) % n + 1) for i in range(n)], mat, tint_for(mat, rgb(tint)) if isinstance(tint, str) else tint); return s


PARTS = {}
def part(name, near=14, mid=45, reach=150, solids=None, **k):
    """Decorator: @part('bollard_granite') def _(g): g.box(...)   g is a kit Geo in the part's own metres (x right, y back, z up, standing on z = 0); g.lod is 0, 1 or 2."""
    def f(fn): PARTS[name] = dict(fn=fn, near=near, mid=mid, reach=reach, solids=[dict(poly=np.round(arr(p), 3).tolist(), h=h) for p, h in (solids or [])], **k); return fn
    return f


# ------------------------------------------------------------------ export
def buffers(g, weld=True):
    """Chunks of a Geo -> one clean set of vertices. None when empty."""
    O = g.op
    if not O: return None
    o = 0; I = []
    for c in O: I.append(c[5] + o); o += len(c[0])
    P, N, T, C, M = (np.concatenate([c[k] for c in O]) for k in range(5)); I = np.concatenate(I); A = np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1); I = I[A > 1e-7]; C = np.clip(C, 0, 1)
    if weld:
        k = np.concatenate([np.round(P * 5000), np.round(N * 100), np.round(T * 1000), np.round(C * 255), M[:, None]], 1).astype(np.int64); h = np.zeros(len(k), np.uint64)
        for j in range(k.shape[1]): h = (h ^ k[:, j].astype(np.uint64)) * np.uint64(1099511628211) ; h ^= h >> np.uint64(29)
        _, first, inv = np.unique(h, return_index=True, return_inverse=True); P, N, T, C, M = (q[first] for q in (P, N, T, C, M)); I = inv.ravel()[I]
    return dict(P=P, N=unit(N), T=T, C=C, M=M, I=I)
def take(B, keep):
    """Some triangles of a buffer, with only the vertices they need."""
    I = B['I'][keep]; u, inv = np.unique(I, return_inverse=True); return dict(P=B['P'][u], N=B['N'][u], T=B['T'][u], C=B['C'][u], M=B['M'][u], I=inv.reshape(-1, 3), **({'T1': B['T1'][u]} if 'T1' in B else {}))
