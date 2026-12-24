"""Morrill and White Hall, second pass (west-a). FineTwins is stone_row_a.Twins corrected and deepened with the matched photographs of docs/quadcams.json.

Measured (triangulated, 2 to 5 cm): the cornice stands 0.62 m out, not 0.87 (the lidar beam is half a metre wide); foot 13.14, top edge 14.07; brackets 0.44 apart;
dormer fronts lie 0.13 m behind the wall face, their keystones reach 16.2 and 15.25; chimneys are 2.2 x 1.1 m; the main stair is 2.2 m wide with 8 risers and posts
at +-2.05 m, 0.7 m high, balls 0.30 m across.
    from kit_ext import twins_fine as tf ;  t = tf.FineTwins(b, centre, Z, ...)     same calls as sr.Twins, plus main_stair(), stains(), rooms()"""
import math
import numpy as np
import shapely
from shapely.geometry import LineString, Polygon, box as sbox
from kit import *
from kit import parts as kp, profiles as pf
from kit.core import seg, MATID
from kit.openings import tone, UP
from kit_ext import stone_row_a as sr

SIDE = sr.SIDE
STONE = ('limestone_smooth', (.86, .87, .90))          # keystones, quoins, sills: pale grey-beige, washed; stains() darkens them where they are dirty
WOOD = ('paint_smooth', (.73, .575, .385))              # cream woodwork, against neutral slab and letters in photograph 2463
SASHC = ('paint_smooth', (.150, .062, .066)); LEAFC = ('paint_smooth', (.115, .066, .058)); DARK = ('paint_smooth', (.045, .036, .034))
GRANITE = ('granite_grey', (.27, .28, .31)); COPING = ('limestone_smooth', (.93, .97, 1.0)); BLOCK = ('bluestone_smooth', (.72, .74, .80)); SLATES = [(.64, .69, .82), (.74, .79, .92), (.82, .85, .92), (.80, .73, .70), (.66, .73, .72), (.70, .72, .80)]


def bez(*P, n=6):
    P = arr(P); t = np.linspace(0, 1, n + 1)[:, None]
    return (1 - t) ** 2 * P[0] + 2 * t * (1 - t) * P[1] + t * t * P[2] if len(P) == 3 else (1 - t) ** 3 * P[0] + 3 * t * (1 - t) ** 2 * P[1] + 3 * t * t * (1 - t) * P[2] + t ** 3 * P[3]


# ------------------------------------------------------------------ profiles, foot at 0
CORNICE = np.concatenate([[(0, 0), (.045, 0), (.045, .075), (.06, .08)], pf.curve((.066, .086), (.066, .155), .95, 5), [(.05, .165), (.05, .438), (.072, .45), (.084, .468), (.084, .497), (.53, .497), (.53, .482), (.54, .482), (.54, .585), (.553, .59), (.553, .612)], pf.cyma((.558, .616), (.622, .8), 8), [(.632, .806), (.632, .9), (.622, .925), (.56, .925)]])
TROUGH = arr([(.565, .92), (.53, .87), (.22, .865), (-.09, .955)])
ANNEX = np.concatenate([[(0, 0), (.028, 0), (.028, .055), (.045, .062)], pf.cyma((.05, .066), (.15, .17), 6), [(.162, .175), (.162, .212), (.19, .218), (.19, .262), (.18, .28), (0, .29)]])


def laid(b, R, prof, v, mat, closed=True, lo=.8, hi=1.6, joint=.006, jit=.003, rocky=0, face=None, simple=None, w=.5, top=.62, tint=None, keep=.34, lod=2, turn=16, var=.06):
    """A moulding along an outline, in lengths with open joints; corners are mitred, inner ones too, so nothing overlaps."""
    P = arr(prof)
    def draw():
        g = b.g
        if b.lod > lod: return
        mm = P[:, 1].mean(); wf = lambda X: np.where(X[..., 2] > v + mm, top, w)
        if b.lod: g.sweep(R, simple, mat, z=v, closed=closed, turn=turn, tint=tint, wf=wf); return
        for S in sr.pieces(R, closed, g.rng, lo, hi, keep):
            d0, d1 = unit(S[1] - S[0]), unit(S[-1] - S[-2]); S = S.copy(); S[0] += d0 * joint / 2; S[-1] -= d1 * joint / 2; t = tone(g, var) * (1 if tint is None else tint); j = g.rng.uniform(-jit, jit, 2); g.sweep(S, P + j, mat, z=v, turn=turn, tint=t, wf=wf, bevel=.005)
            if rocky:
                for i, (a, c) in enumerate(seg(S, False)):   # a face that ends at a corner grows or shrinks by the projection
                    L = np.linalg.norm(c - a); e = face[2] + j[0]; x0 = .02 - (e if i and _turn(S, i) > 0 else -e if i else 0); x1 = L - .02 + (e if i < len(S) - 2 and _turn(S, i + 1) > 0 else -e if i < len(S) - 2 else 0)
                    if x1 - x0 > .2: split_face(g, Frame.wall(a, c, v), x0, x1, face[0], face[1], e, rocky, mat, t)
    b.extras.append(draw)


def _turn(S, i): a, c = S[i] - S[i - 1], S[i + 1] - S[i]; return a[0] * c[1] - a[1] * c[0]


def split_face(g, F, x0, x1, y0, y1, z, amp, mat, t=None, w=.45, step=.16):
    """Split stone face on a dressed block: a chiselled margin, then a ledge that runs along the block, higher in its lower half."""
    r = g.rng; n = max(2, int(round((x1 - x0) / step))); X = np.linspace(x0, x1, n + 1); X[1:-1] += r.uniform(-.2, .2, n - 1) * (x1 - x0) / n; H = y1 - y0
    rows = [(0, 0), (.14, .75), (.42 + r.uniform(-.1, .12), 1.), (.72, .62), (1, 0)]; K = len(rows); P = np.zeros((K, n + 1, 3))
    for k, (f, h) in enumerate(rows): P[k, :, 0] = X; P[k, :, 1] = y0 + H * np.clip(f + (r.uniform(-.09, .09, n + 1) if 0 < k < K - 1 else 0), 0, 1); P[k, :, 2] = z + .001 + (amp * h * r.uniform(.45, 1.25, n + 1) if h else 0)
    P[:, 0, 2] = P[:, -1, 2] = z + .001
    if g.mid: P = P[[0, 2, 4]][:, [0, -1]]; P[1, :, 2] = z + .7 * amp; K, n = 3, 1      # middle level: only the ledge
    q = np.arange(K * (n + 1)).reshape(K, n + 1); a, b_, c, d = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); I = np.concatenate([np.stack([a, b_, c], 1), np.stack([a, c, d], 1)]); V = P.reshape(-1, 3)[I].reshape(-1, 3); f = unit(np.cross(V[1::3] - V[::3], V[2::3] - V[::3])); g.add(V, np.repeat(f, 3, 0), V[:, :2] + g.uvo(mat), np.arange(len(V)).reshape(-1, 3), mat, tone(g, .05) if t is None else t, w, F)


def bracket(mat):
    """Wooden bracket under the cornice, foot on the lower band, back on the frieze."""
    def make(g):
        w = .155
        if g.lod: g.box(-w / 2, w / 2, .11, .332, 0, .38, mat, skip='db'); return
        P = np.concatenate([[(0, 0), (.055, 0)], bez((.072, .005), (.11, .165), (.385, .0), (.388, .19), n=4 if g.mid else 9), [(.388, .264), (0, .264)]]); g.plate(P, -w / 2, w / 2, mat, F=SIDE, back=True, smooth=50, bevel=.008); g.box(-w / 2 - .02, w / 2 + .02, .258, .288, -.01, .405, mat, skip='db', bevel=.006); g.box(-w / 2 - .042, w / 2 + .042, .286, .338, -.01, .435, mat, skip='db', bevel=.008)
    return make


# ------------------------------------------------------------------ split bluestone, one face per stone of the texture
def faces(b, w, v0, v1, amp=.016, u0=0, u1=None, keep=None, edge=.03, least=.05):
    """Flat split faces in register with the wall texture: 1 to 3 cm proud, a crease along most of them, joints left open for the mortar. 16 triangles a stone."""
    def draw():
        g = b.g
        if b.lod or not w.on: return
        L = w.L if u1 is None else u1; m = w.mat if isinstance(w.mat, str) else w.mat[0]; o = arr([w.u0, -w.m.v0]); lo = max(v0, w.z0); S = sr._lay.stones(m, u0 + w.u0, L + w.u0, lo - w.m.v0, v1 - w.m.v0); r = g.rng
        X = shapely.unary_union([poly(c.ring + [u, v]).buffer(edge) for op, u, v in w.ops for c in op.cuts(0)] + [poly(q) for q in (keep or [])]) if w.ops or keep else Polygon(); R = arr([s[:4] for s in S]) - [*o, *o]; R[:, [0, 2]] = np.clip(R[:, [0, 2]], u0 + .012, L - .012); R[:, [1, 3]] = np.clip(R[:, [1, 3]], lo, v1); R = R[(R[:, 2] - R[:, 0] > .07) & (R[:, 3] - R[:, 1] > least)]
        gz = np.interp((R[:, 0] + R[:, 2]) / 2, w.gu, w.gv); R = R[R[:, 3] > gz - .1]
        if not X.is_empty: R = R[~shapely.intersects(X, shapely.box(*R.T))]
        N = len(R)
        if not N: return
        J = .007; x0, y0, x1, y1 = (R + [J, J, -J, -J]).T; W, H = x1 - x0, y1 - y0; ym = y0 + H * r.uniform(.3, .62, N); z = lambda k: amp * r.uniform(.45, 1.35, N) * k; c = np.minimum(.022, .22 * np.minimum(W, H))
        O = np.stack([np.stack([x0, y0], 1), np.stack([x1, y0], 1), np.stack([x1, ym], 1), np.stack([x1, y1], 1), np.stack([x0, y1], 1), np.stack([x0, ym], 1)], 1); O = np.concatenate([O, np.full((N, 6, 1), .0015)], 2); d = c[:, None] * r.uniform(.5, 1.6, (N, 6)); sx, sy = arr([1, -1, -1, -1, 1, 1]), arr([1, 1, 0, -1, -1, 0]); base = z(.7)
        I_ = np.stack([O[:, :, 0] + sx * d, O[:, :, 1] + sy * d * .8, np.stack([base * r.uniform(.6, 1.2, N), base * r.uniform(.6, 1.2, N), base + z(.75) * r.uniform(.2, 1, N), base * r.uniform(.3, 1., N), base * r.uniform(.3, 1., N), base + z(.75) * r.uniform(.2, 1, N)], 1)], 2)
        P = np.concatenate([O, I_], 1); i = np.arange(6); j = (i + 1) % 6; T = np.concatenate([np.stack([i, j, 6 + j], 1), np.stack([i, 6 + j, 6 + i], 1), [(6, 7, 8), (6, 8, 11), (11, 8, 9), (11, 9, 10)]])
        if g.mid: from kit_ext.quarry import lean, MID_TONE as TONE_; P, T = lean(O[:, [0, 1, 3, 4]], np.stack([(x0 + x1) / 2, ym, I_[:, :, 2].max(1)], 1))      # middle level: one face a stone
        V = P[:, T].reshape(-1, 3); n = unit(np.cross(V[1::3] - V[::3], V[2::3] - V[::3])); n = np.where(n[:, 2:] < 0, -n, n); f = unit(np.repeat(n, 3, 0) + [0, 0, .2]); g.add(V, f, V[:, :2] + o, np.arange(len(V)).reshape(-1, 3), w.mat, (1 if w.m.tint is None else arr(w.m.tint)) * np.tile(TONE_[:, None], (N, 1)) if g.mid else w.m.tint, w.weather(V[:, 0], V[:, 1]), w.F)
    b.extras.append(draw)


def ashlar(g, F, region, mat, course=.2, length=(.35, .75), out=.03, rocky=.03, joint=.008, back=None, smooth=False, var=.1):
    """Big dressed or rock-faced blocks filling a polygon in the plane of F, courses level, laid in bond."""
    r = g.rng; Q = poly(region); x0, y0, x1, y1 = Q.bounds; n = max(1, round((y1 - y0) / course)); h = (y1 - y0) / n
    if back: g.plate(Q, -.01, 0, back, F=F, sides=False, bevel=0)
    for i in range(n):
        x = x0 - r.uniform(0, length[1])
        while x < x1:
            L = r.uniform(*length); R = sbox(x + joint / 2, y0 + i * h + joint / 2, x + L - joint / 2, y0 + (i + 1) * h - joint / 2).intersection(Q); x += L
            for q in polys(R):
                if abs(area(q[0])) < .004: continue
                q = tidy(q[0]); t = tone(g, var); full = len(q) == 4 and abs(abs(area(q)) - np.prod(np.ptp(q, 0))) < 1e-4; g.plate(q, 0, out, mat, F=F, bevel=.012 if not rocky or not full else .006, tint=t, sides=True)
                if rocky and full and np.ptp(q[:, 0]) > .15: a, c = q.min(0), q.max(0); split_face(g, F, a[0] + .012, c[0] - .012, a[1] + .012, c[1] - .012, out, rocky * r.uniform(.7, 1.3), mat, t, step=.12)


# ------------------------------------------------------------------ the building
class FineTwins(sr.Twins):
    FOOT, TOPZ = 13.14, 14.07
    AC = {}                     # {(part, side, floor): [window numbers from the left, 0 to 6]} read from photographs

    def __init__(s, b, c, z, **k):
        k = dict(dict(cream=WOOD, trim=STONE, dress=('bluestone_smooth', (1.0, .98, .86)), slate=SLATES), **k); sr.SASH = SASHC; sr.LEAF = LEAFC; super().__init__(b, c, z, **k); xp, xc, yp, yc = s.xp, s.xc, s.yp, s.yc; s.ring = arr([(xp, -yp), (xp, -yc), (xc, -yc), (xc, yc), (xp, yc), (xp, yp), (-xp, yp), (-xp, yc), (-xc, yc), (-xc, -yc), (-xp, -yc), (-xp, -yp)]) + s.c; b.sty['door'] = LEAFC

    def pick(s, w): return w[0]

    def coolers(s):
        """Swap in the windows with an air conditioner where the photographs show one."""
        z = s.z
        for (part, side, fl), L in s.AC.items():
            w = {'s': s.sp, 'm': s.mid, 'n': s.np}[part][side]; c = w.L / 2; v = z[fl + '0']; W = {'g': s.w1, 'f': s.w2, 's': s.w3}[fl]; U = [c + q for q in ((-7.87, -5.52, -3.17, 0, 3.17, 5.52, 7.87) if part == 'm' else (-5.89, -4.38, -2.87, 0, 2.87, 4.38, 5.89))]
            if side in 'NS': U = [c - 2.15, c + 2.15]
            for n in L: w.ops[:] = [(W[1], u, y) if op is W[0] and abs(u - U[n]) < .3 and abs(y - v) < .1 else (op, u, y) for op, u, y in w.ops]

    # ---- stone and wood that runs round the house
    def stonework(s):
        s.coolers(); s.lines(); b, z, T = s.b, s.z, s.b.sty['trim']; q0 = z['wt']; C = b.sty['frame']; wt = [(-.02, 0), (.085, 0), (.09, .008), (.09, .25), (.075, .275), (0, .3)]; sc = [(-.02, 0), (.075, 0), (.08, .008), (.08, .17), (.07, .19), (0, .207)]; sq = lambda o, h, h0=0: [(0, h0), (o, h0), (o, h), (0, h)]
        laid(b, s.ring, wt, q0 - .3, T, rocky=.024, face=(.03, .225, .09), lo=.9, hi=1.6, simple=sq(.09, .29), var=.1)
        laid(b, s.ring, CORNICE, s.FOOT, C, lo=2.6, hi=4.4, joint=.003, jit=.001, keep=.7, w=.35, top=.45, simple=[(0, 0), (.06, 0), (.05, .49), (.54, .49), (.63, .82), (.63, .925), (0, .95)] if b.lod == 1 else [(0, .3), (.63, .62), (.63, .93), (0, .95)], var=.02)
        if b.lod < 2: b.extras.append(lambda: b.g.sweep(s.ring, TROUGH, 'lead', z=s.FOOT, closed=True, turn=16, bevel=0, w=.7, caps=False))
        b.extras.append(s.brackets)
        for v in ('f0', 's0'): laid_mid(b, s, sc, z[v] - .2, T)
        for m, inner in ((s.sp, 'N'), (s.np, 'S')):
            W = m.walls
            for i in range(4):
                A, B = W[i - 1], W[i]; k = dict(long=.8, short=.52, h=.41, out=.1, rocky=.03)
                if A is m[inner]: sr.quoins(b, A, B, q0, s.FOOT, amax=s.xp - s.xc - .02, **k)
                elif B is m[inner]: sr.quoins(b, A, B, q0, s.FOOT, bmax=s.xp - s.xc - .02, **k)
                else: sr.quoins(b, A, B, q0, s.FOOT, **k)
        for m in (s.sp, s.np, s.mid):
            for w in m.walls:
                if w.on and w.L > 1: faces(b, w, -2, q0 - .31); faces(b, w, q0 + .004, q0 + .78)

    def brackets(s):
        b = s.b
        if b.lod == 2: return
        q = b.cached('bracket', bracket(b.sty['frame'])); R = s.ring
        for i, (a, c) in enumerate(seg(R)):
            L = np.linalg.norm(c - a); lo = .72 if _turn(arr([R[i - 1], a, c]), 1) < 0 else .24; hi = .72 if _turn(arr([a, c, R[(i + 2) % len(R)]]), 1) < 0 else .24
            if L < 1: us = [.24] if lo < .5 else [L - .24]
            else: n = max(1, round((L - lo - hi) / .44)); us = np.linspace(lo, L - hi, n + 1)
            for u in us: b.g.merge(q, Frame.wall(a, c, s.FOOT + .165).at(float(u) + float(b.g.rng.uniform(-.004, .004)), 0, .05))

    def lines(s):
        for m in (s.sp, s.np, s.mid):
            for w in m.walls: w.drips.append((w.L / 2, w.L / 2, s.FOOT, .5, .9))

    # ---- roof
    def dormers(s, ends=True):
        b = s.b; wd = sr.RowWindow(.84, 1.4, 'round', rows=1, fw=.05, recess=.1); wd.st = None; f = 14.2; o = -.13; k = dict(w=1.2, ear=.17, depth=.95, cheek=('bluestone_smooth', (.55, .58, .68)))
        big = lambda w, u: (sr.hooded(b, w.F.at(u, f, o), wd, **k), s.returns(w.F.at(u, f, o)))
        for part in (s.sp, s.np):
            for side in 'EW': w = part[side]; c = w.L / 2; [big(w, c + u) for u in (-3.75, 0, 3.75)]; [s.little(w.F.at(c + u, f - .03, o + .02)) for u in (-6.0, 6.0)]
        for side in 'EW': w = s.mid[side]; c = w.L / 2; [big(w, c + u) for u in (-5.6, 0, 5.6)]; [s.little(w.F.at(c + u, f - .03, o + .02)) for u in (-7.8, -3.1, 3.1, 7.8)]
        if ends: [big(m[side], m[side].L / 2 + u) for m, side in ((s.sp, 'S'), (s.np, 'N')) for u in (-2.15, 2.15)]

    def returns(s, F):
        """The eave moulding of a dormer runs back along its cheeks into the slates."""
        g = s.b.g; C = s.b.sty['frame']
        if s.b.lod == 2: return
        for q in (-1, 1):
            a, c = sorted((q * .585, q * .77)); g.box(a, c, 1.2, 1.36, -.8, -.012, C, F=F, skip='f', bevel=.01); a, c = sorted((q * .585, q * .68)); g.box(a, c, 1.12, 1.205, -.72, -.012, C, F=F, bevel=.008) if s.b.lod == 0 else None

    def little(s, F): sr.oculus(s.b, F, arched=s.small == 'arched', r=.275, h=.62, cy=.53 if s.small == 'round' else .56, w=1.12, hood=.545, ear=.12, depth=.8, foot=s.small == 'round', keys=0)

    @property
    def dorm(s):
        D = super().dorm; B, S = arr(sr.BIG) * [.98, 1] + [0, .1], arr(sr.SMALL) * [.95, 1] + [0, .1]; return [(p, B if k is sr.BIG else S) for p, k in D]

    def chimneys(s, ys=(-9.11, 9.28), w=2.06, d=1.0, top=21.22):
        for y in ys: chimney(s.b, s.c[0], s.c[1] + y, w, d, s.rz(1.0, y) - .1, top)

    # ---- life behind the glass, dirt on the stone
    def rooms(s, share=.62, seed=5):
        """Most rooms have their white blinds half down. Runs last, on the finished glass."""
        r = np.random.default_rng(seed); K = {}
        for c in s.b.g.gl:
            C, T1, R = c[4], c[3], c[7]
            for q in np.unique(R):
                k = R == q
                if T1[k][0, 1] < 1.5 or not np.isnan(C[k][0, 2]): continue
                if q not in K: K[q] = float(r.choice([.2, .3, .42, .5, .58, .7, .9], p=[.12, .18, .2, .22, .14, .1, .04])) if r.random() < share else 0.
                C[k, 2] = K[q]

    def after(s, fns):
        """Run these when everything is drawn."""
        b = s.b; old = b.finish
        def fin(): old(); [f() for f in fns]; return b
        b.finish = fin


def laid_mid(b, s, prof, v, T):
    """Sill courses of the middle part: they run from pier to pier and die into the quoins."""
    for sg in (1, -1): laid(b, arr([(sg * s.xc, -sg * (s.yc - .0)), (sg * s.xc, sg * (s.yc - .0))]) + s.c, prof, v, T, closed=False, rocky=.018, face=(.03, .155, .08), lo=.8, hi=1.5, simple=[(0, 0), (.08, 0), (.08, .2), (0, .2)], lod=1, var=.09)


def chimney(b, x, y, w, d, z0, top):
    """Rock-faced stack: shaft with blind arches, low course, heavy rock band, block course, lead cap."""
    g, lod = b.g, b.lod; W = b.sty['wall']; R = rect(x - w / 2, y - d / 2, x + w / 2, y + d / 2); zs = top - .95; M = b.mass(R, zs, z0 - .6, wall=W, name='chimney', rough=False, tint=(.92, .9, .84)); M.is_part = True
    if lod < 2:
        for q in M.walls: n = 2 if q.L > 1.6 else 1; h = min(.95, zs - z0 - .3); q.put(blind(.42, h, 'round', recess=.09, trim=W), q.bays(n), zs - h - .12); faces(b, q, z0 - .3, zs, amp=.028)
    E = lambda o: offset(R, o); wall = ('llenroc_rockface', (.92, .9, .84)); z = zs
    for h, o, m, rocky in ((.25, .055, wall, .015), (.30, .15, wall, .05), (.33, .02, wall, .015)):
        g.prism(E(o), z + .003, z + h - .003, m, bottom=lod == 0, bevel=.015 if lod == 0 else 0, w=.55)
        if lod == 0:
            for a, c in seg(E(o)):
                L = np.linalg.norm(c - a); n = max(1, round(L / .75)); X = np.linspace(0, L, n + 1); F = Frame.wall(a, c, z)
                for p, q in zip(X[:-1], X[1:]): split_face(g, F, p + .02, q - .02, .025, h - .025, .001, rocky, m, tone(g, .1), step=.13)
        z += h
    g.prism(E(.06), z, z + .055, ('zinc', (1.25, 1.25, 1.25)), bottom=lod == 0, bevel=.008)
    if lod == 0: [g.lathe([(.13, .05), (.13, .19), (.105, .2), (.1, .06)], 'terracotta', Frame((x + u, y, z)), seg_=14) for u in (-.55, .0, .55)]


# ------------------------------------------------------------------ main stair
COPE = [(-.17, -.1), (.17, -.1), (.175, -.075), (.19, -.06), (.195, -.045), (.215, -.02), (.222, 0), (.222, .05), (.205, .085), (.15, .115), (.06, .13), (-.06, .13), (-.15, .115), (-.205, .085), (-.222, .05), (-.222, 0), (-.215, -.02), (-.195, -.045), (-.19, -.06), (-.175, -.075)]


def post(b, x, y, z, turn=0, h=.69, w=.46, ball=.15, mat=COPING):
    """Stair post: plinth, square shaft whose corners are cut off between a flared foot and small arches, eight-sided moulded cap, ball."""
    def make(g):
        a = w / 2; oc = lambda q, k: arr([(-q + k, -q), (q - k, -q), (q, -q + k), (q, q - k), (q - k, q), (-q + k, q), (-q, q - k), (-q, -q + k)])
        if g.lod: g.box(-a, a, -a, a, -.4, h, mat, skip='d'); g.ball((0, 0, h + ball * 1.3), ball, mat, n=6); return
        t = tone(g, .03); g.box(-a - .085, a + .085, -a - .085, a + .085, -.45, .13, mat, bevel=.012, tint=t); k = .115
        for q in range(4):   # each side: a face, and the cut corner to its right with spur and arch
            F = Frame().turn(90 * q) * Frame((0, -a, 0), (1, 0, 0), (0, 0, 1)); g.plate([(-a, .13), (a, .13), (a, .2), (a - k, .34), (a - k, h - .2), (-a + k, h - .2), (-a + k, .34), (-a, .2)], -.01, 0, mat, F=F, sides=False, bevel=0, tint=t)
            c = arr([[a - k, -a, 0], [a, -a + k, 0], [a, -a, 0]]); T = Frame().turn(90 * q); n = unit([1, -1, 0]); p = lambda i, zz: c[i] + [0, 0, zz]; g.face(T.p(arr([p(0, .34), p(1, .34), p(1, h - .3), p(0, h - .3)])), mat, n=T.v(n), tint=t * .95); g.face(T.p(arr([p(0, .34), p(2, .2), p(1, .34)])), mat, n=T.v(unit([1, -1, .9])), tint=t, w=.6)
            A = [p(0, h - .3)] + [p(0, h - .3) * (1 - u) + p(1, h - .3) * u + arr([0, 0, .07 * math.sin(math.pi * u)]) for u in np.linspace(0, 1, 7)[1:-1]] + [p(1, h - .3)]; g.face(T.p(arr(A + [p(1, h - .2), p(2, h - .2), p(0, h - .2)])[[*range(len(A)), len(A), len(A) + 2]]), mat, n=T.v(n), tint=t * .9); g.face(T.p(arr([p(0, h - .2), p(1, h - .2), p(2, h - .2)])), mat, n=(0, 0, -1), tint=t)
        g.sweep(oc(a, k * .8), [(0, 0), (.02, 0), (.028, .02), (.05, .035), (.055, .055), (.085, .07), (.1, .09), (.1, .14), (.085, .165), (.03, .19), (-.12, .2)], mat, z=h - .2, closed=True, turn=50, tint=t, w=.55, caps=False); g.prism(oc(a - .11, .05), h - .02, h + .001, mat, tint=t, w=.6)
        g.lathe([(.125, h - .01), (.125, h + .045), (.118, h + .052), (.085, h + .055), (.07, h + .075), (.075, h + .09)], mat, seg_=24, tint=t); g.ball((0, 0, h + .07 + ball * .95), ball, mat, n=26, tint=t)
    b.g.merge(b.cached(('post', h, w, ball, str(mat)), make), Frame((x, y, z)).turn(turn)); b.solid(rect(x - w / 2, y - w / 2, x + w / 2, y + w / 2), z, z + h)


def main_stair(b, w, u, v, n=8, width=2.2, landing=.5, run=.345, g_=None, extras=False):
    """Granite steps between limestone copings that rise in a swan neck to the wall and curl out to posts with balls (2025 photograph). w.F: x right, seen from outside."""
    g, lod = b.g, b.lod; D = landing + run * (n - 1); gz = b.ground(*w.xy(u, D + .3)) if g_ is None else g_; rise = (v - gz) / n; F = kp.plan(w, u, v, 0); a = width / 2; r = g.rng
    # steps: blocks 1.1 m long, pale joint under every nosing
    g.box(-a - .02, a + .02, -landing, .02, -rise - .02, 0, ('bluestone_smooth', (1.1, 1.0, .8)), F=F, bevel=.012, skip='b')
    if lod == 0:
        for i in range(n - 1):
            y1 = -landing - run * i + .03; y0 = -landing - run * (i + 1) - (.5 if i == n - 2 else .0) * 0; zt = -rise * (i + 1); X = [-a - .03, float(r.uniform(-.45, .45)), a + .03]
            for p, q in zip(X[:-1], X[1:]): t = tone(g, .05); g.box(p + .002, q - .002, y0 - .012, y1, zt - rise - .02, zt - .002, GRANITE, F=F, skip='db', bevel=.007, tint=t, w=.42)
            g.box(-a, a, y1 - .031, y1 - .022, zt, zt + .012, ('concrete_precast', (1, 1, 1)), F=F, bevel=.003, skip='b'); g.box(-a, a, y0 - .0135, y0 - .004, zt - .016, zt - .0005, ('concrete_precast', (.8, .8, .8)), F=F, bevel=.002)
    else: sr.treads(b, kp.plan(w, u, v, landing), width, n - 1, rise, run, GRANITE, None, walk=False)
    pl = F.p; P2 = lambda x, y: tuple(pl((x, y, 0))[:2]); b.walk([P2(-a, -landing), P2(a, -landing), P2(a, 0), P2(-a, 0)], v); k = rise / run; ey = F.A[1][:2]; o = kp.plan(w, u, v, landing).o; b.walk([P2(-a, -D), P2(a, -D), P2(a, -landing), P2(-a, -landing)], [float(ey[0] * k), float(ey[1] * k), float(o[2] - k * (ey @ o[:2]))])
    xc = a + .205; top = .10; low = gz - v + .60; yk, ye = -landing + .12, -D + .42; R = .5     # coping centre lines and heights of its middle, relative to the sill
    for s in (-1, 1):
        m = 9 if lod == 0 else 2; Q = [(xc, .01, top), (xc, yk + .24, top)] + [(xc, yk + .24 - .3 * t, top - .10 * t * t) for t in np.linspace(0, 1, 5 if lod == 0 else 2)[1:]]; s0 = Q[-1]; Q += [(xc, lerp(s0[1], ye, t), lerp(s0[2], low + .05, t)) for t in np.linspace(0, 1, m)[1:]]; c = (xc + R, ye - .02); Q += [(c[0] - R * math.cos(t), c[1] - R * math.sin(t), low + .05 * (1 - min(1, t * 1.6))) for t in np.linspace(0, math.pi / 2, 9 if lod == 0 else 3)[1:]]; xe, yy = c[0] + .16, c[1] - R; Q.append((xe, yy, low)); Q = arr(Q) * [s, 1, 1]; P = pl(Q)
        if lod == 2: continue
        prof = arr(COPE) if lod == 0 else arr([(-.2, -.1), (.2, -.1), (.22, .06), (0, .13), (-.22, .06)]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); cuts = [0, .62, .62 + (L[-1] - 1.5) * .5, L[-1] - .88, L[-1]] if lod == 0 else [0, L[-1]]; at = lambda q: arr([np.interp(q, L, P[:, i]) for i in range(3)])
        for q0, q1 in zip(cuts[:-1], cuts[1:]): e = .003 if lod == 0 else 0; Z_ = arr([at(q0 + e)] + [p for p, l in zip(P, L) if q0 + .03 < l < q1 - .03] + [at(q1 - e)]); sr.bar3(g, Z_, prof, COPING, tint=tone(g, .035), w=.55)
        # cheek walls: granite slabs inside and round the curl, rock-faced blocks outside
        for side in (-1, 1):
            dd = unit(np.gradient(P[:, :2], axis=0)); N = np.stack([dd[:, 1], -dd[:, 0]], 1) * side; A = P[:, :2] + N * .165; l2 = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]); outer = side == s
            for i in range(len(A) - 1): g.add([(*A[i], gz - .4), (*A[i + 1], gz - .4), (*A[i + 1], P[i + 1, 2] - .08), (*A[i], P[i, 2] - .08)], [(*N[i], 0), (*N[i + 1], 0), (*N[i + 1], 0), (*N[i], 0)], [(l2[i], 0), (l2[i + 1], 0), (l2[i + 1], P[i + 1, 2] - gz + .4), (l2[i], P[i, 2] - gz + .4)], [(0, 1, 2), (0, 2, 3)], GRANITE if not outer or lod else BLOCK, None, .5)
            if lod == 0:
                J = [q for q in np.arange(.55, l2[-1] - .2, .62)]
                if not outer or True:
                    for q in J if not outer else [x for x in J if x > l2[len(A) - 10]]: p = arr([np.interp(q, l2, A[:, i]) for i in (0, 1)]); nn = arr([np.interp(q, l2, N[:, i]) for i in (0, 1)]); zt = np.interp(q, l2, P[:, 2]) - .09; W_ = Frame((*p, gz - .1), (-nn[1], nn[0], 0), (0, 0, 1)); g.box(-.004, .004, 0, zt - gz + .1, -.01, .0025, ('concrete_precast', (.9, .9, .9)), F=W_, bevel=0)
        if lod == 0:   # outside face, from the wall to the start of the curl
            e0, e1 = pl((s * (xc + .165), 0, 0)), pl((s * (xc + .165), ye, 0)); G = Frame.wall(e0[:2], e1[:2], v) if s < 0 else Frame.wall(e1[:2], e0[:2], v); LL = abs(ye); prof_ = [(abs(q[1]), q[2] - .095) for q in Q if q[1] >= ye - 1e-6]; reg = arr([(0, gz - v - .1), (LL, gz - v - .1)] + prof_[::-1]); reg = reg if s < 0 else (reg * [-1, 1] + [LL, 0])[::-1]; hole = None
            if extras and s < 0: hole = sbox(.12, gz - v + .12, .98, gz - v + .52); g.plate(hole, -.02, .012, ('bluestone_smooth', (1.15, 1.2, 1.35)), F=G, bevel=.004)
            ashlar(g, G, poly(reg).difference(hole) if hole is not None else reg, BLOCK, course=.2, length=(.3, .75), out=.022, rocky=.035)
            if extras and s < 0: siamese(b, G.at(.42, gz - v + .88, .03)); gong(b, G.at(.86, gz - v + .84, .045)); g.tube([(1.12, gz - v + .24, 0), (1.12, gz - v + .24, .12), (1.12, gz - v + .19, .17)], .035, ('aluminium', '#9aa0a4'), F=G, n=12)
        p = pl((s * (xe + .16), yy, 0)); post(b, p[0], p[1], gz, turn=math.degrees(math.atan2(w.d[1], w.d[0]))); b.solid([P2(s * (xc - .17), 0), P2(s * (xc + .17), 0), P2(s * (xc + .17), ye - .3), P2(s * (xc - .17), ye - .3)][:: s], gz - .3, v + .2)
        rail(b, F, s * (a - .13), landing, D, rise, run, n, v - gz)
    if lod == 0: g.box(-.75, .75, -landing + .04, -.06, -.002, .012, ('canvas', (.05, .045, .042)), F=F, bevel=.004)   # door mat


def rail(b, F, x, landing, D, rise, run, n, H):
    """Black bar handrail: level over the landing, down the flight, curled brass-tipped end, round foot plates."""
    g = b.g
    if b.lod == 2: return
    I = ('iron_black', (1.3, 1.35, 1.4)); h = .92; q = [(x, -.06, h), (x, -landing - .06, h), (x, -D + .1, -H + rise + h - .03)]; e = arr(q[-1]); d = unit(e - arr(q[1])); q += [tuple(e + d * .1), tuple(e + d * .15 + arr([0, 0, -.05])), tuple(e + d * .12 + arr([0, 0, -.1]))]; P = [F.p(p) for p in q]
    g.tube(P, .017 if b.lod == 0 else .02, I, square=b.lod > 0, n=8)
    if b.lod: g.tube([F.p((x, -landing - .06, 0)), P[1]], .018, I, square=True); g.tube([F.p((x, -D + .1, -H + rise)), P[2]], .018, I, square=True); return
    g.tube([P[-2], P[-1]], .02, ('gold_leaf', (.55, .5, .4)), n=8)
    for y in [-.12, -landing - .06] + list(np.linspace(-landing - .06, -D + .1, 4)[1:]):
        i = max(0, math.ceil((-y - landing) / run - 1e-6)); zf = -rise * i if y < -landing else 0; zr = np.interp(-y, [0, landing + .06, D - .1], [h, h, -H + rise + h - .03]); g.box(x - .019, x + .019, y - .019, y + .019, zf, zr, I, F=F, bevel=.003, skip='u'); g.lathe([(.055, 0), (.055, .008), (.03, .016), (.02, .02)], I, F.at(x, y, zf), seg_=14)


def siamese(b, G):
    """Chrome fire-department connection: plate, two capped inlets on a branch."""
    g = b.g; c = ('aluminium', '#c9cdd0'); g.lathe([(.13, 0), (.13, .012), (.1, .02), (.045, .03)], c, G, seg_=22)
    for q in (-1, 1): g.tube([(0, 0, .02), (q * .05, -.01, .09), (q * .085, -.02, .17)], .042, c, F=G, n=14); H = Frame(G.p((q * .085, -.02, .165)), G.v(unit([.94, 0, -q * .34])), G.A[1]); g.lathe([(.052, 0), (.06, .01), (.06, .05), (.05, .06), (.05, .068), (.0, .068)], c, H, seg_=18); g.lathe([(.02, .066), (.02, .08), (0, .085)], ('paint_smooth', '#b3271f'), H, seg_=10)
def gong(b, G): b.g.lathe([(.03, 0), (.03, .05), (.105, .055), (.112, .075), (.1, .1), (.05, .118), (0, .122)], ('paint_smooth', '#c22a22'), G, seg_=22, smooth=60)


# ------------------------------------------------------------------ lantern over the east door
def lantern(b, F):
    """Four-sided lantern under a rusted copper roof, hung from a wrought arm with a brace and two chains. F: wall frame at the back plate; the arm is 0.63 m long."""
    if b.lod == 2: return
    g = b.g; I = ('iron_black', (1.2, 1.2, 1.2)); C = ('copper_brown', (1.25, .85, .75)); zl = .56; H = Frame(F.p((0, 0, zl)), F.A[0], -F.A[2], (0, 0, 1)); top = -.62; hh = .45; a, c = .185, .105
    body = [arr([(-q, -q, z), (q, -q, z), (q, q, z), (-q, q, z)]) for q, z in ((c, top - hh), (a, top))]
    if b.lod: g.box(-a, a, -a, a, top - hh, top + .1, C, F=H, bevel=0); return
    g.box(-.055, .055, -.2, .2, 0, .02, I, F=F, bevel=.005); g.box(-.017, .017, -.017, .017, .0, .66, I, F=F, bevel=.003); g.box(-.05, .05, -.02, .02, .63, .67, I, F=F, bevel=.004); g.tube([(0, -.17, .02), (0, -.26, .12), (0, -.2, .28), (0, -.02, .42)], .014, I, F=F, n=8); g.tube([(0, -.3 + .05 * math.cos(t), .1 + .05 * math.sin(t)) for t in np.linspace(-1.5, 3.4, 12)], .011, I, F=F, n=6)
    for q in (-1, 1):   # chains
        p0, p1 = arr([q * .62, .72, .06]), arr([0, .02, .46]); L = np.linalg.norm(p1 - p0); m = int(L / .042)
        for i in range(m): p = lerp(p0, p1, (i + .5) / m); d = unit(p1 - p0); e = unit(np.cross(d, (0, 0, 1) if i % 2 else (1, 0, 0))); g.tube([p - d * .02 - e * .008, p + d * .02 - e * .008, p + d * .02 + e * .008, p - d * .02 + e * .008], .0032, I, F=F, n=4, closed=True)
    g.tube([(0, 0, -.02), (0, 0, top + .28)], .016, I, F=H, n=8); g.lathe([(.03, top + .3), (.03, top + .33), (.016, top + .36)], I, H, seg_=8)
    pyr = lambda r0, z0, r1, z1, t: g.sweep(rect(-r0, -r0, r0, r0), [(0, z0 - .015), (.006, z0), (r1 - r0, z1)], C, F=H, closed=True, bevel=.003, turn=5, caps=False, tint=t)
    pyr(.25, top - .01, .075, top + .13, arr([1, 1, 1.])); g.prism(rect(-.25, -.25, .25, .25), top - .03, top - .02, I, F=H, bottom=True, bevel=0); g.box(-.07, .07, -.07, .07, top + .1, top + .19, I, F=H, bevel=.004); pyr(.125, top + .185, .02, top + .27, arr([.95, .9, .9])); [g.ball((q * .1, p * .1, top + .165), .014, I, H, n=8) for q in (-1, 1) for p in (-1, 1)]
    for i in range(4):
        j = (i + 1) % 4; P0, P1, P2_, P3 = body[0][i], body[0][j], body[1][j], body[1][i]; n = unit(np.cross(P1 - P0, P3 - P0)); W = np.linalg.norm(P2_ - P3); g.panes += 1; q = arr([P0, P1, P2_, P3]); q = q.mean(0) + (q - q.mean(0)) * .97 - n * .006
        g.gl.append((H.p(q), H.v(np.tile(n, (4, 1))), arr([(0, 0), (.21, 0), (.37, hh), (0, hh)]), np.tile([W, hh], (4, 1)).astype(float), np.tile([0, 1., 0, .55], (4, 1)), np.tile([1, 1, 0, 0.], (4, 1)), np.tile([.05, .05, .05], (4, 1)), np.full(4, g.panes), np.array([(0, 1, 2), (0, 2, 3)])))
        g.tube([P0, P3], .012, I, F=H, n=6, square=True); g.tube([P0, P1], .011, I, F=H, square=True); g.tube([P3, P2_], .014, I, F=H, square=True)
    g.sweep(rect(-c, -c, c, c), [(.004, top - hh), (-c * .55, top - hh - .05)][::-1], I, F=H, closed=True, bevel=0, turn=5, caps=False); g.ball((0, 0, top - hh - .065), .02, I, H, n=8); b.lamp(*H.p((0, 0, top - .25)), 1)


# ------------------------------------------------------------------ stains
def smooth(x, a, c): t = np.clip((x - a) / (c - a), 0, 1); return t * t * (3 - 2 * t)


def stains(b, c, shade, stone=('llenroc_rockface',), trim=('limestone_smooth', 'bluestone_smooth'), seed=4):
    """Paint the age of the walls into the vertex colours: shade(side, y, z) -> 0..1 share of the clean colour, side 'E' 'W' 'N' 'S'. Call through t.after()."""
    r = np.random.default_rng(seed); K = r.normal(0, 1, (7, 3)) / arr([[5.], [3.4], [2.6], [1.9], [1.3], [.9], [.6]]); ph = r.uniform(0, 6.3, 7); am = arr([.5, .45, .35, .28, .2, .14, .1]); wl = {MATID[k] for k in stone}; tr = {MATID[k] for k in trim}
    for i, q in enumerate(b.g.op):
        m = int(q[4][0])
        if m not in wl and m not in tr: continue
        P, N, C = q[0], q[1], q[3].copy(); n = np.sin(P @ K.T * 1.7 + ph) @ am * (1. if b.lod == 0 else .0); x, y = P[:, 0] - c[0], P[:, 1] - c[1]; ax = np.where(abs(x) / 7.55 > abs(y) / 25.2 * 1.0, np.where(x > 0, 0, 1), np.where(y > 0, 2, 3)); d = np.ones(len(P))
        for a, s in enumerate('EWNS'):
            k = ax == a
            if k.any(): d[k] = shade(s, y[k], P[k, 2])
        e = np.clip(d + .11 * n * (1.15 - d), .2, 1); e = e if m in wl else .42 + .58 * np.clip(e * 1.12 - .02, 0, 1); C[:, :3] *= np.stack([e, e ** .985, e ** .84], 1); b.g.op[i] = (*q[:3], C, *q[4:])
