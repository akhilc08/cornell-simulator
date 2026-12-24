"""Parts of the sciences group: curtain walls on measured lines, panelled skins with open joints, rusticated strips, laboratory roofscape.
    from kit import *
    from kit_ext import sciences as sc

  sc.Grid(X, Y, ...)            curtain wall whose mullions stand on measured lines (uneven spacing welcome), solid panels per cell
  sc.skin(b, wall, us, vs, mat) panels with real joints over a kit wall, cut round its openings. Give the wall itself the colour of the joint at LOD0
  sc.rustic(b, wall, u, ...)    pilaster strip of drafted blocks (Baker Laboratory)
  sc.thin(b, 'llenroc_ashlar')  stands the courses of a masonry texture closer: thin-bedded walls from the same stone
  sc.stack, sc.sunshade, sc.hood_lamp, sc.canopy, sc.rail"""
import math
import numpy as np
import shapely
from shapely.geometry import LineString, Polygon, box as sbox
from kit import *
from kit import openings, profiles as pf
from kit.core import WORLD, area, bbox, ccw, offset, poly, polys, seg, unit, MATBY
from kit.openings import tone


# ------------------------------------------------------------------ curtain walls
class Grid(openings.Opening):
    """Curtain wall on measured lines. X, Y: mullion centres from the lower left corner, metres (first and last are the edges).
    solid(i, j) -> None for glass or a material for an opaque panel. rows: groups of rows that light the same room, [(0, 2), (2, 4)]. per: columns to a room.
    vmull, hmull: widths; cap: how far they stand in front of the glass; hcap for the level ones. heavy: {column line: (width, cap, material)} for the big fins."""
    def __init__(s, X, Y, mull=.06, hmull=None, depth=.13, cap=.05, hcap=None, mat=('aluminium', '#dcdedd'), recess=.08, solid=None, rows=None, per=None, lit=None, blind=None, reveal=None, heavy=None, edge=True, skip_v=(), skip_h=(), bottom=True, proud=.0, frost=0):
        s.X, s.Y = arr(X) - (X[0] + X[-1]) / 2, arr(Y) - Y[0]; s.w, s.h = float(X[-1] - X[0]), float(Y[-1] - Y[0]); s.mull, s.hm, s.depth, s.cap, s.hcap, s.mat, s.recess = mull, hmull or mull, depth, cap, cap * .7 if hcap is None else hcap, mat, recess
        s.solid = solid or (lambda i, j: None); s.rows = rows or [(j, j + 1) for j in range(len(Y) - 1)]; s.lit, s.blind, s.reveal, s.heavy, s.edge, s.skip_v, s.skip_h, s.bottom, s.proud, s.frost = lit, blind, reveal, heavy or {}, edge, set(skip_v), set(skip_h), bottom, proud, frost
        d = np.diff(s.X); s.even = d.max() < d.min() * 1.06; s.per = per or max(1, int(round(4.2 / d.mean()))); s.margin = 0.
    def cuts(s, lod): return [Cut(rect(-s.w / 2, 0, s.w / 2, s.h), max(s.recess, .001), 0, s.reveal, bottom=s.bottom)]
    def drips(s): return []
    def draw(s, g, lod):
        z = -s.recess if lod < 2 else 0; X, Y = s.X, s.Y; n = len(X) - 1; col = s.mat[1] if isinstance(s.mat, (tuple, list)) else MATBY[s.mat]['albedo']
        for j in range(len(Y) - 1):   # solid panels: runs of one material in a row are one plate, except at LOD0 where every panel is its own
            i = 0
            while i < n:
                m = s.solid(i, j); k = i + 1
                if m is None: i = k; continue
                while lod and k < n and s.solid(k, j) == m: k += 1
                g.plate(rect(X[i], Y[j], X[k], Y[j + 1]), z - .06, z - .012, m, sides=False, bevel=0, tint=tone(g, .025) if lod == 0 else None); i = k
        for a, c in s.rows:
            for i0 in range(0, n, s.per if s.even else 1):
                i1 = min(n, i0 + (s.per if s.even else 1)); ok = [i for i in range(i0, i1) if any(s.solid(i, j) is None for j in range(a, c))]
                if not ok: continue
                R = [rect(X[i], Y[j], X[i + 1], Y[j + 1]) for i in ok for j in range(a, c) if s.solid(i, j) is None]; full = len(R) == (i1 - i0) * (c - a); bar = s.mull if lod else 0
                g.panes += 1; g.glass(rect(X[i0], Y[a], X[i1], Y[c]) if full else [Polygon(r) for r in R], z - .02, (X[i1] - X[i0], Y[c] - Y[a]), org=(X[i0], Y[a]), lights=(i1 - i0, c - a), room=g.panes, bar=bar, frame=bar * .5, color=col, lit=s.lit, blind=s.blind, frost=s.frost)
        if lod:
            if lod == 1:
                for i, (w, cap, m) in s.heavy.items(): g.box(X[i] - w / 2, X[i] + w / 2, 0, s.h, z - .02, z + cap, m or s.mat, skip='dub')
            return
        for i, x in enumerate(X):
            if i in s.skip_v: continue
            w, cap, m = s.heavy.get(i, (s.mull, s.cap, None)); a, c = (x, x + w / 2) if i == 0 and s.edge and i not in s.heavy else (x - w / 2, x) if i == n and s.edge and i not in s.heavy else (x - w / 2, x + w / 2); g.box(a, c, 0, s.h, z - s.depth, z + cap, m or s.mat, bevel=.003, skip='d')
        for j, y in enumerate(Y):
            if j in s.skip_h: continue
            w = s.hm; a, c = (y, y + w / 2) if j == 0 else (y - w / 2, y) if j == len(Y) - 1 else (y - w / 2, y + w / 2); g.box(-s.w / 2, s.w / 2, a, c, z - s.depth + .005, z + s.hcap, s.mat, bevel=.003, skip='lr')


# ------------------------------------------------------------------ panels with joints
def skin(b, w, us, vs, mat, out=.022, gap=.014, tint=.018, crook=.0012, keep=None, v0=None, v1=None, bevel=.004, grow=.0, pick=None):
    """Panels on a kit wall between the lines us and vs (wall metres), cut round every opening. Only at LOD0: give the wall w.mat = the panel's own material at the other levels.
    keep: shapely area to stay inside. pick(i, j) -> material or None for the default; False leaves the panel out."""
    if b.lod: return w
    def run():
        g = b.g; r = g.rng; P = Polygon(w.outline()).buffer(0); H = [poly(c.ring + [u, v]) for op, u, v in w.ops for c in op.cuts(0)] + [poly(c.ring + [u, v]) for c, u, v in w.holes]
        if H: P = P.difference(shapely.unary_union(H).buffer(grow, join_style='mitre') if grow else shapely.unary_union(H))
        if keep is not None: P = P.intersection(keep)
        if v0 is not None or v1 is not None: P = P.intersection(sbox(-99, -99 if v0 is None else v0, 999, 999 if v1 is None else v1))
        U, V = [np.unique(np.round(np.r_[a, x, c], 4)) for a, x, c in ((-1, us, w.L + 1), (P.bounds[1] - 1, vs, P.bounds[3] + 1))]; shapely.prepare(P)
        for j in range(len(V) - 1):
            for i in range(len(U) - 1):
                c = P.intersection(sbox(U[i], V[j], U[i + 1], V[j + 1])); m = pick(i - 1, j - 1) if pick else None
                if m is False: continue
                for R in polys(c):
                    q = Polygon(R[0], R[1:]).buffer(-gap / 2, join_style='mitre')
                    for S in polys(q):
                        if abs(area(S[0])) > .004: g.plate(Polygon(S[0], S[1:]), 0, out + r.uniform(-crook, crook), m or mat, F=w.F, bevel=bevel, tint=tone(g, tint))
    b.extras.append(run); return w


def lines(L, n=None, pitch=None, start=0.): return start + np.arange(0, (n or int((L - start) / pitch) + 1) + 1) * (pitch or (L - start) / n)


# ------------------------------------------------------------------ stone
def thin(b, mat, k=1.9):
    """Courses of a masonry texture stand k times closer. Wraps b.finish, so it also reaches what openings draw."""
    fin = b.finish; i = core.MATID[mat]
    def run():
        fin()
        for c in b.g.op:
            m = c[4] == i
            if m.all(): c[2][:, 1] *= k
            elif m.any(): c[2][m, 1] *= k
        return b
    b.finish = run


def rustic(b, w, u, width=.92, v0=0., v1=10., course=.47, out=.055, joint=.03, mat=None, tint=None):
    """Strip of drafted blocks standing a little proud: every block has its bed joints cut back. u: centre."""
    g = b.g; m = mat or b.sty['trim']; F = w.F
    if b.lod: g.box(u - width / 2, u + width / 2, v0, v1, -.02, out, m, F=F, skip='b'); return
    n = max(1, int(round((v1 - v0) / course))); c = (v1 - v0) / n; g.plate(rect(u - width / 2 + .012, v0, u + width / 2 - .012, v1), -.04, out - joint, m, F=F, bevel=0, w=.55)
    for i in range(n):
        a = v0 + i * c; g.plate(rect(u - width / 2, a + joint * .45, u + width / 2, a + c - joint * .45), -.02, out + g.rng.uniform(-.002, .002), m, F=F, chamfer=(.016, .02), corner=.004, tint=tone(g, .055))


def frame_flat(g, w, h, sw, z0=-.05, z1=.02, mat=None, step=.0, sill=None):
    """Flat stone surround in four pieces round an opening w x h that stands on y = 0."""
    m = mat or g.sty['trim']; a, b_ = w / 2, w / 2 + sw; s = sw if sill is None else sill
    for R in (rect(-b_, h, b_, h + sw), rect(-b_, -s, b_, 0), rect(-b_, 0, -a, h), rect(a, 0, b_, h)): g.plate(R, z0, z1, m, bevel=.008, tint=tone(g, .05))


# ------------------------------------------------------------------ laboratory roofs, sunshades, lamps
STEEL = ('aluminium', '#c6c9ca')


def stack(b, x, y, z, r=.5, h=3.5, mat=None, kind='pipe', band=True, turn=0):
    """Fume exhaust. pipe: straight steel stack with a rim and stays; cone: short spun nozzle on a square curb; fan: strobic fan with a wind band."""
    g = b.g; m = mat or STEEL; F = Frame((x, y, z)).turn(turn); n = [22, 10, 6][b.lod]
    if kind == 'pipe':
        g.lathe([(r * 1.25, 0), (r * 1.25, .12), (r, .16), (r, h), (r * .93, h), (r * .93, h - .5)] if b.lod == 0 else [(r, 0), (r, h), (0, h)], m, F, seg_=n, bevel=0)
        if b.lod == 0:
            g.lathe([(0, h - .45), (r * .94, h - .45)][::-1], ('metal_dark', (.25, .25, .25)), F, seg_=n, bevel=0)
            for k in (.36, .72) if band else (): g.lathe([(r, h * k - .03), (r + .025, h * k - .03), (r + .025, h * k + .03), (r, h * k + .03)], m, F, seg_=n, bevel=0)
    elif kind == 'cone':
        a = r * 1.35; g.box(-a, a, -a, a, 0, h * .22, m, F=F, skip='d'); P = [(r * 1.28, h * .22), (r * 1.02, h * .42), (r * .98, h), (r * .86, h), (r * .84, h * .55)]
        g.lathe(P if b.lod == 0 else [P[0], P[1], P[2], (0, h)], m, F, seg_=n, bevel=0, smooth=30)
        if b.lod == 0: g.lathe([(0, h * .56), (r * .86, h * .56)][::-1], ('metal_dark', (.2, .2, .2)), F, seg_=n, bevel=0)
    else:
        g.lathe([(r * .9, 0), (r * .9, h * .3), (r * 1.2, h * .36), (r * 1.2, h * .5), (r * .55, h * .62), (r * .55, h * .8)], m, F, seg_=n, bevel=0, smooth=30); g.lathe([(r * .8, h * .72), (r * .8, h), (r * .74, h), (r * .74, h * .74)] if b.lod == 0 else [(r * .8, h * .72), (r * .8, h), (0, h)], m, F, seg_=n, bevel=0)
    return b


def sunshade(b, w, u0, u1, v, out=.95, arms=None, blades=6, mat=('paint_smooth', '#e9ebeb')):
    """Row of louvre blades on curved brackets above a window band. u0, u1, v in wall metres; arms: positions of the brackets."""
    g = b.g; F = w.F; arms = arr(arms if arms is not None else np.linspace(u0, u1, max(2, int(round((u1 - u0) / 1.6)) + 1)))
    if b.lod == 2: return
    if b.lod: g.box(u0, u1, v - .03, v + .03, .02, out, mat, F=F, skip='b'); return
    def arm(p):
        T = np.linspace(0, 1, 7); up = np.stack([.02 + T * out, .10 + .10 * T - .16 * T ** 3], 1); lo = np.stack([.02 + T * out, -.12 + .16 * T - .02 * T ** 2], 1); p.plate(ccw(np.concatenate([lo, up[::-1]])), -.012, .012, mat, F=Frame((0, 0, 0), (0, 0, 1), (0, 1, 0)), back=True, bevel=.002, smooth=30)
    q = b.cached(('sunarm', round(out, 2), str(mat)), arm)
    for u in arms: g.merge(q, F.at(u, v))
    for k in range(blades):
        t = (k + .7) / (blades + .2); G = F.at(0, v + .02 + .10 * t - .1 * t ** 3, .02 + t * out).turn(-32, 'x'); g.box(u0, u1, -.004, .004, -.055, .055, mat, F=G, bevel=0)


def hood_lamp(b, x, y, z, r=.2, F=None):
    """Small downlight can."""
    b.g.lathe([(0, .0), (r, .0), (r, .18), (0, .18)], ('paint_smooth', '#efece2'), F or Frame((x, y, z)), seg_=14); b.lamp(x, y, z - .1, .5); return b


def rail(b, P, h=1.05, post=1.8, mid=(.55,), r=.021, mat=STEEL, closed=False):
    """Pipe rail along a roof edge."""
    if b.lod == 0: b.railing(P, h=h, step=0, post=post, r=r, mat=mat, rails=mid, closed=closed)
    elif b.lod == 1:
        for q in (h, *mid): b.g.tube(arr(P) + [0, 0, q], r * 1.3, mat, n=3, closed=closed)
    return b


def canopy(b, F, w, d, t=.35, mat=('metal_dark', (1.6, 1.4, 1.2)), under=('stucco', '#cfcabd'), lights=0):
    """Flat canopy on a wall frame: lower left back corner at F, d out from the wall."""
    g = b.g; g.box(0, w, 0, t, -.02, d, mat, F=F, bevel=.012, skip='b')
    if b.lod == 0: g.box(.12, w - .12, -.012, .01, .02, d - .12, under, F=F, bevel=0, skip='ub')
    for i in range(lights if b.lod == 0 else 0): p = F.p(((i + .5) * w / lights, -.02, d * .55)); b.lamp(*p, .6); g.lathe([(0, 0), (.09, 0), (.09, .02)], ('paint_smooth', '#fff6e0'), Frame(p, (1, 0, 0), (0, -1, 0)), seg_=12)
    return b


# ------------------------------------------------------------------ brick with dark flecks
def flecks(b, w, per=4.2, mat=('bluestone_smooth', (.30, .27, .26)), v0=None, v1=None, size=(.194, .058), course=.067733, module=.2032):
    """Scattered burnt bricks, lying exactly on the bond the shader draws. LOD0 only."""
    if b.lod: return w
    def run():
        g = b.g; r = g.rng; P = Polygon(w.outline()).buffer(-.06); lo, hi = (w.z0 if v0 is None else v0), (max(w.ends) if v1 is None else v1); P = P.intersection(sbox(0, lo, w.L, hi)); H = [poly(c.ring + [u, v]).buffer(.03) for op, u, v in w.ops for c in op.cuts(0)]
        if H: P = P.difference(shapely.unary_union(H))
        n = int(P.area * per * 1.02)
        if n < 1: return
        q = np.unique(np.stack([r.integers(0, int(w.L / module) + 1, 3 * n), r.integers(0, int((hi - lo) / course) + 1, 3 * n)], 1), axis=0); q = q[r.permutation(len(q))]; row = q[:, 1] + int(math.ceil((lo - w.m.v0) / course)); y = w.m.v0 + (row + .5) * course; k = np.floor(w.u0 / module); x = (q[:, 0] + k + .5 + .5 * (row % 2)) * module - w.u0
        ok = shapely.contains_xy(P, x - size[0] / 2, y) & shapely.contains_xy(P, x + size[0] / 2, y); x, y = x[ok][:n], y[ok][:n]; m = len(x)
        if not m: return
        a, h = size[0] / 2, size[1] / 2; V = np.stack([np.stack([x - a, y - h], 1), np.stack([x + a, y - h], 1), np.stack([x + a, y + h], 1), np.stack([x - a, y + h], 1)], 1).reshape(-1, 2); t = np.repeat(r.uniform(.7, 1.5, m), 4)[:, None] * rgb(mat[1]); g.add(np.c_[V, np.full(4 * m, .0025)], (0, 0, 1), V, (np.array([[0, 1, 2, 0, 2, 3]]) + 4 * np.arange(m)[:, None]).reshape(-1, 3), mat[0], t, .2, w.F)
    b.extras.append(run); return w
