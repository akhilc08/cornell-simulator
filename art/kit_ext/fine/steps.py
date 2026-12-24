"""Steps of single stones, cheek walls, handrails, area wells with gratings, boot scrapers, window wells. Plan frames: x right seen from outside, y into the building, z up."""
from .core import *


def tread(run, rise, kind='nosed', back=.03):
    """Section of one stone step, front at a = 0, top at b = 0."""
    d = -(run + back); lo = -rise - .015
    if kind == 'nosed': return arr([(d, lo), (0, lo), (0, -.040), (.018, -.034), (.024, -.020), (.022, -.008), (.013, -.001), (-.02, 0), (d, .002), (d, lo)])
    if kind == 'round': return arr([(d, lo), (0, lo), (0, -.028), *[(-.018 + .018 * math.cos(a), -.018 + .018 * math.sin(a)) for a in np.linspace(.1, math.pi / 2, 4)], (d, .002), (d, lo)])
    return arr([(d, lo), (0, lo), (0, 0), (d, .002), (d, lo)])


def steps(b, F, width, n, rise=.16, run=.32, mat='granite_grey', stone=1.5, kind='round', wear=.5, landing=0, landing_stone=None, cheek=0, cheek_mat=None, cheek_h=.12, round_=False, walk=True, grit=False, joint=.007):
    """A flight laid from single stones, going down away from the building; F at its top edge. Same arguments as b.steps(), plus stone (length), kind (nosed, round, square), wear, grit (dark non-slip strips)."""
    if b.lod: return b.steps(F, width, n, rise, run, mat, cheek=cheek, cheek_mat=cheek_mat, landing=landing, round_=round_, cheek_h=cheek_h, walk=walk)
    g = b.g
    if landing:
        k = max(1, int(round(landing / (landing_stone or .75)))); q = landing / k
        for i in range(k): lay(g, [(-width / 2, q * i - 0), (width / 2, q * i)], arr([(-q + .006, -.09), (0, -.09), (0, .0), (-q + .006, 0)]), mat, F, length=stone * .8, wear=wear * (.5 if i else 1), joint=joint, slip=.0012, z=0 if i else -.0006, bed=False)
        g.box(-width / 2 + .012, width / 2 - .012, .01, landing, -rise * n - .4, -.004, mortar(mat), F=F, skip='db', bevel=0)
    for i in range(n):
        z = -rise * i - (.0012 if not i and landing else 0)
        if round_: r = width / 2 + run * (i + 1); P = circle(0, 0, r, int(clamp(r * 12, 14, 40)), 180, 360); lay(g, P, tread(run, rise, kind), mat, F, z=z, length=stone, wear=wear, joint=joint, turn=20, rear=False)
        else: e = .002 * (i % 2); y = -run * (i + 1); lay(g, [(-width / 2 + e, y), (width / 2 - e, y)], tread(run, rise, kind, .03 if i else 0), mat, F, z=z, length=stone, wear=wear, joint=joint, slip=.002, rear=False)
        if grit and not round_: [g.box(-width / 2 + .12, width / 2 - .12, y + .045 + j * .03, y + .06 + j * .03, z + .001, z + .0038, ('metal_dark', (1.1, 1.1, 1.1)), F=F, bevel=0, skip='d') for j in range(3)]
    # the lowest stone's own front is the last riser; one more course finishes the flight on the ground
    if not round_: g.box(-width / 2 + .019, width / 2 - .019, -run * n + .02, .02, -rise * n - .35, -rise * n + .01, mortar(mat), F=F, skip='dbu', bevel=0); [g.box(-width / 2 + .014 + .004 * (i % 2), width / 2 - .014 - .004 * (i % 2), -run * (i + 1) + .02, .02, -rise * (i + 1), -rise * i - .02, mortar(mat), F=F, skip='dbuf', bevel=0) for i in range(n)]
    if cheek:
        L, H = run * n + .10, rise * n
        for sg in (-1, 1): cheek_wall(b, F * Frame((sg * (width / 2 + cheek / 2), 0, 0)), L, H, cheek, cheek_h, landing, cheek_mat or mat, wear)
    if walk:
        P = lambda x, y: tuple(F.p((x, y, 0))[:2])
        if landing: b.walk([P(-width / 2, 0), P(width / 2, 0), P(width / 2, landing), P(-width / 2, landing)], float(F.o[2]))
        if n: ex, ey = F.A[0][:2], F.A[1][:2]; k = rise / run; o = F.o; b.walk([P(-width / 2, -run * n), P(width / 2, -run * n), P(width / 2, 0), P(-width / 2, 0)], [float(ey[0] * k), float(ey[1] * k), float(o[2] - k * (ey @ o[:2]))])
    return b


def cheek_wall(b, F, L, H, w=.4, up=.12, landing=0, mat=None, wear=.3, end=.35, cap=.1, over=.035):
    """Wall beside a flight with a sloping coping in single stones. F at the top edge of the flight, centre of the wall."""
    g = b.g; S = F * Frame((0, 0, 0), (0, -1, 0), (0, 0, 1)); m = mat or b.sty['trim']; T = arr([(-landing, up), (0.05, up), (L, up - H + .1), (L + end, up - H + .1)]); body = np.concatenate([T - [0, cap], [(L + end, -H - .5), (-landing, -H - .5)]]); g.plate(ccw(body), -w / 2, w / 2, m, F=S, back=True, bevel=.008)
    pr = arr([(-cap, -w / 2 - over), (-cap, w / 2 + over), (-.012, w / 2 + over), (0, w / 2 + over - .012), (0, -w / 2 - over + .012), (-.012, -w / 2 - over), (-cap, -w / 2 - over)])[::-1]
    lay(g, T[::-1], pr, m, S, length=1.1, wear=wear, bevel=.004, turn=8)


# ------------------------------------------------------------------ rails
def handrail(b, path, h=.9, kind='steel', posts=None, r=.0215, mat=None, ends=True, step=1.5, pickets=False):
    """Free-standing handrail along a foot line in 3-D. steel (stainless rail on slim stems), pipe (painted pipe with a middle rail), iron (flat bar with a rounded cap and lambs-tongue ends, twisted or plain pickets), square."""
    P = arr(path); g = b.g; m = mat or {'steel': STEEL}.get(kind, b.sty['iron'])
    if b.lod == 2: return b
    up = arr([0, 0, h]); n = 10 if b.lod == 0 else 4; top = P + up
    if b.lod: pipe(g, top, r, m, n=4); [pipe(g, [p, p + up], r * .8, m, n=3) for p in (P[0], P[-1])]; return b
    if ends:   # run on level at the top and bottom, then turn down
        d0, d1 = unit((P[0] - P[1]) * [1, 1, 0]), unit((P[-1] - P[-2]) * [1, 1, 0]); a = [top[0] + d0 * .30 - [0, 0, .0]] if np.linalg.norm(d0) else []; c = [top[-1] + d1 * .30] if np.linalg.norm(d1) else []; top = arr(a + list(top) + c)
    if kind == 'iron':
        pipe(g, bentz(top), .012, m, n=4, square=True); T = bentz(top + [0, 0, .016]); pipe(g, T, .019, m, n=8)
        for e, q in ((top[0], top[1]), (top[-1], top[-2])): d = unit((e - q) * [1, 1, 0]); t = np.linspace(0, 1, 9); pipe(g, [e + d * .07 * math.sin(math.pi * k * .9) + [0, 0, .016 - .11 * k + .0 * k] for k in t], .017, m, n=7)
    else:
        pipe(g, bentz(top), r, m, n=n)
        if ends: pass
    if kind == 'pipe': pipe(g, P + up * .5, r * .9, m, n=n)
    for a, c in zip(P[:-1], P[1:]):
        L = np.linalg.norm(c - a)
        if L < .05: continue
        T = np.linspace(0, 1, max(1, int(round(L / step))) + 1) if posts is None else arr(posts); T = T[1:] if posts is None and a is not P[0] and np.linalg.norm(a - P[0]) > 1e-6 else T
        for t in T:
            p = a + (c - a) * t
            if kind == 'steel': g.lathe([(.045, 0), (.045, .006), (.0215, .008), (.0215, h - .10), (.018, h - .097), (.0085, h - .095), (.0085, h - .015)], m, Frame(tuple(p)), seg_=12, bevel=0, smooth=20)
            elif kind == 'iron': g.box(-.013, .013, -.013, .013, -.02, h, m, F=Frame(tuple(p)), bevel=.0015, skip='d'); g.lathe([(.034, 0), (.034, .008), (.024, .018), (.018, .022)], m, Frame(tuple(p)), seg_=10, bevel=0)
            else: pipe(g, [p - [0, 0, .03], p + up * .985], r * .95, m, n=n, square=kind == 'square'); g.lathe([(.05, 0), (.05, .007), (.025, .009)], m, Frame(tuple(p)), seg_=12, bevel=0)
        if pickets:
            k = max(1, int(L / .115)); pipe(g, [a + [0, 0, .1], c + [0, 0, .1]], .010, m, n=4, square=True)
            for t in (np.arange(k) + .5) / k: p = a + (c - a) * t; pipe(g, [p + [0, 0, .1], p + [0, 0, h - .005]], .0065, m, square=True, caps=False)
    return b


def bentz(P, ra=.06): from .roof import bent; return arr(bent(P, ra, 4)) if len(P) > 2 else arr(P)


def wallrail(w, a, c, h=.9, mat=None, r=.021, off=.06, step=1.2):
    """Handrail on brackets along a wall, from foot point a = (u, v) to c."""
    b = w.b; g = b.g; m = mat or b.sty['iron']
    if b.lod == 2: return w
    a, c = arr(a) + [0, h], arr(c) + [0, h]; d = unit(c - a); z = off + r; P = [(*a, .0), (*a, z), (*c, z), (*c, 0)]; pipe(g, arr([w.F.p(p) for p in P]) if b.lod else [w.F.p(p) for p in bentz(P, .05)], r, m, n=9 if b.lod == 0 else 4)
    if b.lod == 0:
        for t in spots(np.linalg.norm(c - a), step, .25): p = a + d * t; F = w.F.at(*p, 0); pipe(g, [(0, -.075, .004), (0, -.075, z * .7), (0, -.05, z), (0, -r * .8, z)], .0065, m, F, n=6); g.lathe([(.030, 0), (.030, .005), (.012, .009)], m, F.at(0, -.075, 0), seg_=12, bevel=0)
    return w


# ------------------------------------------------------------------ at the foot of walls
def well(w, u, W=2.0, out=.9, kind='grate', curb=.14, up=.12, mat=None):
    """Area well in front of a basement window: stone or concrete curb a hand above the ground, steel grating or a rail (kind='rail'), dark below. The ground itself is not opened, so it only works seen from above."""
    b = w.b; g = b.g; m = mat or b.sty['trim']; gz = max(b.ground(*w.xy(u + q * W / 2, o)) for q in (-1, 1) for o in (.1, out)); F = w.plan(u, gz)
    if b.lod == 2: return w
    P = [(-W / 2, 0), (-W / 2, -out), (W / 2, -out), (W / 2, 0)]; pr = arr([(-curb, -.3), (0, -.3), (0, up - .012), (-.012, up), (-curb + .008, up), (-curb, up - .008)])
    if b.lod: g.sweep(P, arr([(-curb, -.3), (0, -.3), (0, up), (-curb, up)]), m, F=F); return w
    lay(g, P, pr, m, F, length=1.0, wear=.5, bevel=.004); x0, x1, y0 = -W / 2 + curb, W / 2 - curb, -out + curb; g.plate(rect(x0, y0, x1, 0), 0, .012, ('metal_dark', (.12, .12, .12)), F=F, sides=False, bevel=0)
    if kind == 'grate': grating(b, F * Frame((0, 0, up - .034)), x0 + .004, y0 + .004, x1 - .004, -.004)
    else: handrail(b, [F.p(p) for p in ((-W / 2 + curb / 2, -.05, up), (-W / 2 + curb / 2, -out + curb / 2, up), (W / 2 - curb / 2, -out + curb / 2, up), (W / 2 - curb / 2, -.05, up))], .95, 'iron', ends=False, pickets=True)
    return w


def grating(b, F, x0, y0, x1, y1, pitch=.030, bar=.0048, deep=.032, mat=('metal_dark', (2.2, 2.1, 2.0))):
    """Welded bar grating, bearing bars along y, cross rods every 100 mm, banded edges."""
    g = b.g
    if b.lod: g.plate(rect(x0, y0, x1, y1), 0, deep, mat, F=F, bevel=0, tint=arr([.5] * 3)); return b
    n = max(2, int(round((x1 - x0) / pitch))); X = np.linspace(x0, x1, n + 1); [g.box(x - bar / 2, x + bar / 2, y0, y1, 0, deep, mat, F=F, bevel=0, skip='dfb') for x in X]; [g.box(x0, x1, y - .003, y + .003, deep - .009, deep - .001, mat, F=F, bevel=0, skip='dlr') for y in np.arange(y0 + .05, y1, .1)]; [g.box(x0 - .001, x1 + .001, y, y + .0055, 0, deep + .0006, mat, F=F, bevel=0, skip='d') for y in (y0 - .0055, y1)]
    return b


def scraper(b, x, y, z=None, turn=0):
    """Cast-iron boot scraper beside a door."""
    if b.lod: return b
    F = Frame((x, y, b.ground(x, y) if z is None else z)).turn(turn)
    def make(g):
        m = 'iron_black'; g.box(-.11, .11, -.004, .004, .055, .105, m, bevel=.0015)
        for q in (-1, 1): g.lathe([(.024, 0), (.024, .008), (.010, .02), (.009, .10), (.013, .115), (.009, .13), (.014, .142), (.010, .156), (0, .16)], m, Frame((q * .12, 0, 0)), seg_=10, bevel=0, smooth=50); t = np.linspace(0, 1, 12); pipe(g, [(q * (.12 + .035 * math.sin(k * 4.2) * (1 - .45 * k)), 0, .02 + .055 * k + .03 * math.sin(k * 5)) for k in t], .0045, m, n=5)
    place(b, ('scraper',), make, F); return b


def splash(b, F): b.g.box(-.17, .17, -.62, -.10, -.03, .045, 'concrete_precast', F=F, bevel=.01, skip='d'); return b
