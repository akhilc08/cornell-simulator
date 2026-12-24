"""Parts made for Tjaden Hall. Others are welcome to them.

  rocks(g, F, R, ...)        rock-faced stones, all at once: a rectangle each, broken faces, pitched edges (about 24 triangles a stone)
  frusta(g, F, R, ...)       the same with plain dressed faces (10 triangles)
  rocky(b, wall, ...)        every stone the shader draws on a kit wall gets its own broken face, in register with the texture
  coursed(b, wall, zs, ...)  a proud base in level courses, stone by stone, cut round the openings
  run(b, path, prof, ...)    a string course or cornice in single stones, optionally with a rock-faced front
  quoins(b, A, B, z0, z1)    long and short corner stones with drafted margins
  slates(b, F, poly, ...)    a slope laid slate by slate, any pattern of colours
  Sash                       sash window with a shouldered lintel, or a blind round arch with a carved name or lattice
  ring_of(...)               arch stones of two colours with rough panels
  medallion(b, F, who)       plaque with a portrait in relief (carved here from hand-drawn outlines)
  hood_dormer, foliate, arc_text"""
import math, os, sys
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box as sbox
from kit import *
from kit.core import *
from kit.core import seg, tri2d
from kit import profiles as pf
from kit.building import Cut
from kit.openings import glazed, panes
from kit.parts import glyphs
from kit_ext.fine.windows import FineWindow
from kit_ext.fine.core import relief
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'materials'))

BUFF, ROCK, CREAM = 'sandstone_buff_smooth', 'sandstone_buff_rock', 'limestone_smooth'
FAR = ('llenroc_rockface', (.47, .31, .40))   # the wall in one piece, for LOD1 and LOD2: same sizes of stone, the colour of Medina sandstone
JOINT = ('stucco', (.205, .124, .124))        # pink mortar, seen between the single stones of LOD0
RED = (BUFF, (.42, .325, .45))                 # dressed red stone (sandstone_red is too orange for it)
RROCK = (ROCK, (.46, .355, .50))               # the same, broken
# colours of the wall stones, albedo, and how many of each
STONES = arr([(.060, .041, .049), (.082, .052, .061), (.102, .060, .065), (.142, .088, .092), (.075, .057, .066), (.130, .084, .062)]); SHARE = [.21, .37, .25, .09, .075, .005]
TRIM = (.62, .65, .85)                       # the yellow of the project's buff stone taken down to Tjaden's greyish buff
PAINT = ('paint_smooth', '#522d37')           # maroon of doors, windows and dormers
LEAD = ('aluminium', '#b9bdc0')
SIDE = Frame((0, 0, 0), (0, 0, 1), (0, 1, 0))  # x = out of the wall, y = up, z = along the wall (to the left)


def keep_mortar():
    """The exporter drops wall triangles that hardly any ray can leave from. Mortar between single stones is just that, so big mortar faces stay."""
    from kit import export
    if hasattr(export.visible, 'mortar'): return
    old = export.visible
    def visible(b, P, I, GP, GI):
        v = old(b, P, I, GP, GI); o = 0; own = np.zeros(len(P), bool); mid = MATID['stucco']
        for c in b.g.op:
            own[o:o + len(c[0])] = c[4][0] == mid; o += len(c[0])
        a = np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1) / 2; return v | (own[I[:, 0]] & (a > .003))
    visible.mortar = True; export.visible = visible


def vary(r, n, k=.07, hue=.025):
    """n colours of stone round white."""
    v = .94 + r.uniform(-k, k * .85, (n, 1)); return np.clip(v * (1 + r.uniform(-hue, hue, (n, 3))), 0, 1)


def vnormals(P, I, n):
    t = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); N = np.zeros((n, 3))
    for k in range(3):
        for a in range(3): N[:, a] += np.bincount(I[:, k], t[:, a], n)
    return unit(N)


# ------------------------------------------------------------------ stones
def rocks(g, F, R, amp=.04, mat=ROCK, tint=None, w=None, uvo=None, sub=(2, 1), edge=.022, base=-.0015, low=.3, jit=.22, warp=None, crisp=False, lift=0.):
    """R: n rectangles (x0, y0, x1, y1) in the plane of F. amp: usual height of the broken face. sub: how finely it is broken. warp(x, y) bends the sheet (arches).
    uvo: texture shift of a wall whose stones these are; None = every stone cut from its own piece of rock. w: weathering, number or f(x, y)."""
    R = arr(R).reshape(-1, 4); n = len(R)
    if not n: return
    r = g.rng; nx, ny = sub; W, H = R[:, 2] - R[:, 0], R[:, 3] - R[:, 1]; A = amp * r.uniform(.65, 1.35, n) * np.clip(np.sqrt(np.minimum(W, H) / .22), .55, 1.25); c3 = lambda v: v[:, None, None]
    eu = np.minimum(edge * r.uniform(.7, 1.5, n), .2 * W)[:, None]; ev = np.minimum(edge * r.uniform(.6, 1.3, n), .24 * H)[:, None]
    X = np.concatenate([R[:, :1], R[:, :1] + eu + (W[:, None] - 2 * eu) * np.linspace(0, 1, nx + 1), R[:, 2:3]], 1); Y = np.concatenate([R[:, 1:2], R[:, 1:2] + ev + (H[:, None] - 2 * ev) * np.linspace(0, 1, ny + 1), R[:, 3:4]], 1); X = np.repeat(X[:, None], ny + 3, 1); Y = np.repeat(Y[..., None], nx + 3, 2)
    if nx > 1: X[:, 1:-1, 2:-2] += r.uniform(-jit, jit, X[:, 1:-1, 2:-2].shape) * c3(W / nx)
    if ny > 1: Y[:, 2:-2, 1:-1] += r.uniform(-jit, jit, Y[:, 2:-2, 1:-1].shape) * c3(H / ny)
    k = 4; e4 = lambda v: v[:, :, None, None]; c = A[:, None] * r.uniform(.55, 1.45, (n, k)); gx, gy = r.normal(0, .12, (n, k)), r.normal(-.03, .22, (n, k)); px, py = R[:, :1] + W[:, None] * r.random((n, k)), R[:, 1:2] + H[:, None] * r.random((n, k))
    Z = (e4(c) + e4(gx) * (X[:, None] - e4(px)) + e4(gy) * (Y[:, None] - e4(py))).min(1); Z = Z * (1 + low * (1 - 2 * (Y - c3(R[:, 1])) / c3(H))); Z = np.clip(Z, .14 * c3(A), 1.7 * c3(A))
    Z[:, 1] *= r.uniform(.45, 1., Z[:, 1].shape); Z[:, -2] *= r.uniform(.3, .85, Z[:, -2].shape); Z[:, :, 1] *= r.uniform(.4, .95, Z[:, :, 1].shape); Z[:, :, -2] *= r.uniform(.4, .95, Z[:, :, -2].shape); Z[:, 0] = Z[:, -1] = base; Z[:, :, 0] = Z[:, :, -1] = base; Z = Z + lift
    m = (ny + 3) * (nx + 3); q = np.arange(m).reshape(ny + 3, nx + 3); a, b, c_, d = [v.ravel() for v in (q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1])]; Zf = Z.reshape(n, -1); s = ((Zf[:, a] + Zf[:, c_]) >= (Zf[:, b] + Zf[:, d]))[..., None]
    I = np.concatenate([np.where(s, np.stack([a, b, c_], 1), np.stack([a, b, d], 1)), np.where(s, np.stack([a, c_, d], 1), np.stack([b, c_, d], 1))], 1) + np.arange(n)[:, None, None] * m; I = I.reshape(-1, 3); x, y = X.ravel(), Y.ravel()
    ww = g.base if w is None else w(x, y) if callable(w) else w; uv = np.stack([x, y], 1) + (np.repeat(r.uniform(0, 3, (n, 2)), m, 0) if uvo is None else arr(uvo)); P = np.stack([*(warp(x, y) if warp else (x, y)), Z.ravel()], 1); t = np.repeat(vary(r, n) if tint is None else np.broadcast_to(arr(tint), (n, 3)), m, 0)
    if crisp: Q = P[I].reshape(-1, 3); f = unit(np.cross(Q[1::3] - Q[::3], Q[2::3] - Q[::3])); j = I.ravel(); g.add(Q, np.repeat(f, 3, 0), uv[j], np.arange(len(Q)).reshape(-1, 3), mat, t[j], ww[j] if np.ndim(ww) else ww, F)
    else: g.add(P, vnormals(P, I, len(P)), uv, I, mat, t, ww, F)


def frusta(g, F, R, out=.012, c=.006, mat=RED, tint=None, w=None, uvo=None, spread=.003, base=-.0015, warp=None):
    """Dressed stones: flat fronts a hair out of line, chamfered to the joint. 10 triangles each."""
    R = arr(R).reshape(-1, 4); n = len(R)
    if not n: return
    r = g.rng; d = np.maximum(base + .004, out + r.uniform(-spread, spread, n)); e = np.minimum(c, .2 * np.minimum(R[:, 2] - R[:, 0], R[:, 3] - R[:, 1])); x0, y0, x1, y1 = R.T; o = np.zeros(n) + base; V = lambda a, z: np.stack([np.stack([x0 + a, y0 + a, z], 1), np.stack([x1 - a, y0 + a, z], 1), np.stack([x1 - a, y1 - a, z], 1), np.stack([x0 + a, y1 - a, z], 1)], 1)
    A, B = V(0 * e, o), V(e, d); t = vary(r, n, .05) if tint is None else np.broadcast_to(arr(tint), (n, 3)); sh = r.uniform(0, 3, (n, 1, 2)) if uvo is None else arr(uvo); wf = lambda Q: g.base if w is None else w(Q[..., 0].ravel(), Q[..., 1].ravel()) if callable(w) else w; k = np.arange(n)[:, None] * 4; I2 = np.concatenate([k + [0, 1, 2], k + [0, 2, 3]])
    bend = lambda Q: Q.reshape(-1, 3) if warp is None else np.c_[np.stack(warp(Q[..., 0].ravel(), Q[..., 1].ravel()), 1), Q[..., 2].ravel()]
    g.add(bend(B), (0, 0, 1), (B[..., :2] + sh).reshape(-1, 2), I2, mat, np.repeat(t, 4, 0), wf(B), F)
    for i, nn in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
        j = (i + 1) % 4; Q = np.stack([A[:, i], A[:, j], B[:, j], B[:, i]], 1); m = unit(np.stack([np.full(n, nn[0] * 1.), np.full(n, nn[1] * 1.), e / np.maximum(d - o, .003)], 1)); N = np.stack([m, m, unit(m + [0, 0, 1.]), unit(m + [0, 0, 1.])], 1).reshape(-1, 3)
        if warp is not None: P = bend(Q).reshape(-1, 4, 3); f = unit(np.cross(P[:, 1] - P[:, 0], P[:, 3] - P[:, 0])); N = np.repeat(f, 4, 0)
        g.add(bend(Q), N, (Q[..., :2] + sh).reshape(-1, 2), I2, mat, np.repeat(t, 4, 0), wf(Q), F)


def holes_of(w, pad=.012):
    """Everything the stones of a wall must keep clear of: openings and the trim round them."""
    H = [poly(q.ring + [u, v]) for op, u, v in w.ops for q in op.cuts(0)] + [poly(q.ring + [u, v]) for q, u, v in w.holes]; H = [shapely.unary_union(H).buffer(pad, join_style='mitre')] if H else []
    Z = [shapely.affinity.translate(op.zone(), u, v) for op, u, v in w.ops if getattr(op, 'zone', None)]; return shapely.unary_union(H + Z + list(getattr(w, 'keep', []))) if H or Z or getattr(w, 'keep', None) else Polygon()


def ashlar(r, L, H, c=.086):
    """Random ashlar over L x H metres: stones of 2 to 4 modules high and up to 7 long, on a net of lines that is itself uneven. -> (x0, y0, x1, y1)"""
    nx, ny = max(2, int(round(L / c))), max(2, int(round(H / c))); X = np.linspace(0, L, nx + 1); Y = np.linspace(0, H, ny + 1); X[1:-1] += r.uniform(-.2, .2, nx - 1) * c; Y[1:-1] += r.uniform(-.2, .2, ny - 1) * c; O = np.zeros((ny, nx), bool); out = []; hs = r.choice([1, 2, 3, 4], 4 * nx * ny // 3 + 9, p=[.07, .44, .37, .12]); k = 0
    for j in range(ny):
        i = 0
        while i < nx:
            if O[j, i]: i += 1; continue
            e = i
            while e < nx and not O[j, e]: e += 1
            h = min(hs[k], ny - j); k += 1; h = h + 1 if ny - j - h == 1 else h; w = int(round(h * r.uniform(.8, 2.3))) if h > 1 else r.integers(2, 6); w = max(2, min(w, 7)); w = e - i if e - i - w < 2 else w
            while h > 1 and O[j:j + h, i:i + w].any(): h -= 1
            O[j:j + h, i:i + w] = True; out.append((X[i], Y[j], X[i + w], Y[j + h])); i += w
    return arr(out)


def colours(r, n, warm=0., plain=False):
    """Tints that turn the broken buff stone into n stones of the wall. warm: number or one per stone, 0 mauve .. 1 pink."""
    k = r.choice(len(STONES), n, p=arr(SHARE) / sum(SHARE)); k = np.where(k == 5, 1, k) if plain else k; c = STONES[k] * (1 + r.uniform(-.17, .17, (n, 1))) * (1 + r.uniform(-.045, .045, (n, 3))); w = np.broadcast_to(np.asarray(warm, float), (n,))[:, None]; c = c * (1 - w) + (c * [1.42, 1.32, 1.26] + .006) * w; return np.clip(c / arr(MATBY[ROCK]['albedo']), 0, 1)


def rocky(b, w, v0=None, v1=None, u0=None, u1=None, amp=.036, joint=.0042, fine=True, warm=0., sub=None, crisp=False, coarse=.17):
    """Single stones on a kit wall, laid here (the wall behind shows only as mortar). Call any time: it runs when the walls are finished. fine=False: ten triangles a stone, for sides few people see. warm: colour, may be f(height)."""
    if b.lod: return
    def job():
        if not getattr(w, 'stained', 0): w.stained = 1; w.drips += [(u + x, hw, v + y, k, ln) for op, u, v in w.ops if hasattr(op, 'stains') for x, hw, y, k, ln in op.stains()]
        g = b.g; r = g.rng; lo, hi = w.z0 if v0 is None else v0, max(q[1] for q in w.top) if v1 is None and w.top else w.z1 if v1 is None else v1; a, c = max(w.cut[0], 0 if u0 is None else u0), min(w.L - w.cut[1], w.L if u1 is None else u1); O = Polygon(w.outline()).intersection(sbox(a, lo, c, hi)); H = holes_of(w); shapely.prepare(O); shapely.prepare(H); A, C = [], []
        for p, q, s, t in ashlar(r, c - a, hi - lo, .109 if fine else coarse) + [a, lo, a, lo]:
            R = (p + joint, q + joint, s - joint, t - joint); B = sbox(*R)
            if shapely.contains(O, B) and not shapely.intersects(H, B): A.append(R); continue
            for z in polys(B.intersection(O).difference(H)):
                x0, y0, x1, y1 = bbox(z[0])
                if x1 - x0 < .03 or y1 - y0 < .03 or abs(area(z[0])) < .0018: continue
                if abs(area(z[0])) > .985 * (x1 - x0) * (y1 - y0) and len(z) == 1: A.append((x0 + .003, y0 + .003, x1 - .003, y1 - .003))
                else: C.append(z)
        A = arr(A); tone_ = lambda y: warm(y) if callable(warm) else warm; wt = lambda x, y: w.weather(x, y)
        for z in C: y = bbox(z[0]); g.plate(Polygon(z[0], z[1:]).buffer(-.002).simplify(.012), 0., amp * r.uniform(.3, .8), ROCK, w.F, chamfer=(.018, .018), uv=tuple(r.uniform(0, 3, 2)), tint=colours(r, 1, tone_(arr([(y[1] + y[3]) / 2])))[0], w=.4)
        if not len(A): return
        W, Hh = A[:, 2] - A[:, 0], A[:, 3] - A[:, 1]; ym = (A[:, 1] + A[:, 3]) / 2; T = colours(r, len(A), tone_(ym), not fine)
        if not fine: frusta(g, w.F, A, amp * .75, .022, ROCK, T, wt, None, amp * .5); return
        far = ym - lo > 1.7; big = (W > .42).astype(int) + 2 * far
        for k, s in enumerate(sub or ((2, 1), (3, 1), (1, 1), (2, 1))): i = big == k; rocks(g, w.F, A[i], amp, ROCK, T[i], wt, None, s, crisp=crisp)
    b.extras.append(job)


def cuts_in(lo, hi, holes):
    """Free stretches between lo and hi once the (a, b) in holes are taken out."""
    out = [(lo, hi)]
    for a, b in sorted(holes): out = [q for p in out for q in ((p[0], min(p[1], a)), (max(p[0], b), p[1])) if q[1] - q[0] > .03]
    return out


def lengths(r, L, lo, hi, shift=0.):
    """Joints that divide L into stones between lo and hi long."""
    n = max(1, int(round(L / ((lo + hi) / 2)))); t = r.uniform(lo, hi, n); return np.concatenate([[0], np.cumsum(t / t.sum() * L)])


def coursed(b, w, zs, out=.15, top=None, ends=(True, True), size=(.26, .62), amp=.042, mat=RROCK, tint=(.98, .98, .98), fine=True, u0=None, u1=None, holes=(), foot=.1, sub=None, foot_z=None):
    """Base of a wall that stands `out` proud: level courses zs of rock-faced blocks, cut round the wall's openings. ends: that end is an outer corner, the course runs round it.
    foot: the lowest course stands out that much more. holes: more openings (u0, v0, u1, v1)."""
    g = b.g; lod = b.lod; a, c = (-out if ends[0] else 0.) if u0 is None else u0, (w.L + out if ends[1] else w.L) if u1 is None else u1; zs = sorted(zs); lo, hi = zs[0], zs[-1] if top is None else top
    H = [(u + q.ring[:, 0].min(), v + q.ring[:, 1].min(), u + q.ring[:, 0].max(), v + q.ring[:, 1].max()) for op, u, v in w.ops for q in op.cuts(0)] + list(holes); H = [h for h in H if h[1] < hi and h[3] > lo]; P = sbox(a, lo, c, hi).difference(shapely.unary_union([sbox(*h).buffer(.006, join_style='mitre') for h in H])) if H else sbox(a, lo, c, hi)
    wf = lambda X: np.clip(lerp(.8, .42, np.clip((X - w.gv.min()) / .9, 0, 1)), 0, 1) if hasattr(w, 'gv') else .5
    if lod: g.plate(P, -.02, out, FAR, w.F, bevel=0, w=.5, sides=lod == 1); return
    g.plate(P.intersection(sbox(a + .014 * ends[0], lo, c - .014 * ends[1], hi)), -.02, out - .006, JOINT, w.F, bevel=0, w=.55); r = g.rng; A = []
    for z0, z1 in zip(zs[:-1], zs[1:]):
        for p, q in cuts_in(a, c, [(h[0], h[2]) for h in H if h[1] < z1 - .02 and h[3] > z0 + .02]):
            J = p + lengths(r, q - p, *size); A += [(x0 + .005, z0 + .005, x1 - .005, z1 - .005) for x0, x1 in zip(J[:-1], J[1:])]
        for h in H:   # little stones over and under an opening that ends inside a course
            for y0, y1 in ((z0, min(z1, h[1])), (max(z0, h[3]), z1)):
                if .04 < y1 - y0 < z1 - z0 - .02 and h[1] < z1 and h[3] > z0: A.append((h[0] + .005, y0 + .005, h[2] - .005, y1 - .005))
    A = arr(A); F = w.F.at(0, 0, out - .004); T = vary(r, len(A), .12, .05) * tint; T = np.where(r.random((len(A), 1)) < .16, T * .72, T); T = np.where(r.random((len(A), 1)) < .04, T * [1., .95, .7], T); gz = w.b.ground(*w.xy(w.L / 2, out)); wt = lambda x, y: np.clip(lerp(.78, .40, np.clip((y - gz) / .8, 0, 1)), 0, 1)
    if not fine: frusta(g, F, A, amp * .7, .02, mat, T, wt, None, amp * .4);
    else:
        W = A[:, 2] - A[:, 0]
        for lo_, hi_, s in ((0, .36, sub or (2, 1)), (.36, 9, (sub[0] + 1, sub[1]) if sub else (3, 1))): i = (W >= lo_) & (W < hi_); rocks(g, F, A[i], amp, mat, T[i], wt, None, s, edge=.02)
    if foot:   # the lowest course: long blocks, a little further out, with a sloping top
        z1 = foot_z if foot_z is not None else gz + .24; e0, e1 = (a - foot if ends[0] else a), (c + foot if ends[1] else c)
        for p, q in cuts_in(e0, e1, [(h[0], h[2]) for h in H if h[1] < z1 - .05]):
            J = p + lengths(r, q - p, .5, 1.1)
            for x0, x1 in zip(J[:-1], J[1:]): g.sweep([(x0 + .004, 0), (x1 - .004, 0)], [(0, gz - .35), (out + foot, gz - .35), (out + foot, z1 - .07), (out - .01, z1)], mat, F=Frame(w.F.o, w.F.A[0], -w.F.A[2], w.F.A[1]), bevel=.006, tint=vary(r, 1, .1)[0] * tint, w=.7)
            rocks(g, w.F.at(0, 0, out + foot - .003), [(x0 + .012, gz - .3, x1 - .012, z1 - .08) for x0, x1 in zip(J[:-1], J[1:])], amp * .7, mat, vary(r, len(J) - 1, .1) * tint, .72, None, (2, 1))


def stones_on(path, closed, r, lo, hi, corner=.32, at=None):
    """Cut a polyline into stones; corners are turned by one stone. -> list of (points, straight)"""
    P = arr(path); S = seg(P, closed); n = len(S); out = []
    turn = lambda i: abs((lambda p, q: p[0] * q[1] - p[1] * q[0])(unit(S[i - 1][1] - S[i - 1][0]), unit(S[i][1] - S[i][0]))) > .15
    cor = [(turn(i) if (closed or i) else False) for i in range(n)] + [turn(0) if closed else False]; L = [np.linalg.norm(b - a) for a, b in S]; cut = [min(corner * r.uniform(.8, 1.3), .4 * min(L[i - 1], L[i])) if cor[i] else 0. for i in range(n)]; cut.append(cut[0] if closed else 0.)
    for i in range(n):
        a, b = S[i]; d = (b - a) / L[i]; c0, c1 = cut[i], cut[i + 1]
        if cor[i]: p = S[i - 1]; dp = unit(p[1] - p[0]); out.append((arr([a - dp * c0, a, a + d * c0]), False))
        if L[i] - c0 - c1 > .05: J = c0 + lengths(r, L[i] - c0 - c1, lo, hi); out += [(arr([a + d * x0, a + d * x1]), True) for x0, x1 in zip(J[:-1], J[1:])]
    return out


def run(b, path, prof, z=0., mat=BUFF, closed=False, size=(.45, .85), joint=.005, rock=None, tint=TRIM, w=.5, F=None, amp=.022, slip=.0025, corner=.32, rmat=ROCK, rtint=None, simple=None):
    """A moulded course laid in single stones along a plan line (outside on the right). prof as for g.sweep. rock=(v0, v1, a): that part of the front, a out from the line, is left rock-faced."""
    g = b.g; pr = arr(prof)
    if b.lod == 2: return
    if b.lod or simple: g.sweep(path, pr if simple is None else simple, mat, F, z=z, closed=closed, tint=tint, w=w, bevel=0); return
    r = g.rng; mid = pr.mean(0); hh = max(np.ptp(pr[:, 1]), .02); g.sweep(path, (pr - mid) * [1, 1 - .012 / hh] + mid - [.007, 0], JOINT, F, z=z, closed=closed, w=.6, bevel=0, caps=False)
    for P, straight in stones_on(path, closed, r, *size, corner):
        P = P.copy(); d0, d1 = unit(P[1] - P[0]), unit(P[-1] - P[-2]); P[0] += d0 * joint / 2; P[-1] -= d1 * joint / 2; t = vary(r, 1, .09, .03)[0] * tint; q = pr + r.normal(0, slip, 2) * [1, .4]; g.sweep(P, q, mat, F, z=z, tint=t, w=w, bevel=.004)
        if rock:
            v0, v1, a = rock
            for A, B in seg(P, False):
                L = np.linalg.norm(B - A)
                if L < .12: continue
                W = Frame.wall(A, B, z).at(0, 0, a + q[0, 0] - pr[0, 0]) if F is None else F * Frame.wall(A, B, z).at(0, 0, a); lo, hi = .014 if straight or A is P[0] else 0., .014
                rocks(g, W, [(lo, v0, L - hi, v1)], amp, rmat, t if rtint is None else t * rtint, w, None, (2 if L > .5 else 1, 1), edge=.018, base=-.001)


def quoins(b, A, B, z0, z1, course=.25, long=.40, short=.25, out=.014, amp=.022, fine=True, sides='AB', tint=TRIM, first=0):
    """Corner stones where wall A ends and wall B begins (seen from outside, A on the left): drafted margins round a rough panel, long on one face where short on the other."""
    g = b.g; n = max(1, int(round((z1 - z0) / course))); h = (z1 - z0) / n
    if b.lod == 2: return
    if b.lod: m = (long + short) / 2; [g.plate(rect(*q), 0, .015, BUFF, W.F, sides=False, bevel=0, tint=tint) for k, W, q in (('A', A, (A.L - m, z0, A.L + .015, z1)), ('B', B, (-.015, z0, m, z1))) if k in sides]; return
    j = .004; mr = .03; RA, RB, PA, PB = [], [], [], []; T = vary(g.rng, n, .09, .035) * tint; k = (np.arange(n) + first) % 2 == 0; y = z0 + np.arange(n) * h
    la, lb = np.where(k, long, short) * g.rng.uniform(.94, 1.06, n), np.where(k, short, long) * g.rng.uniform(.94, 1.06, n)
    RA = np.stack([A.L - la, y + j, np.full(n, A.L + out), y + h - j], 1); RB = np.stack([np.full(n, -out), y + j, lb, y + h - j], 1)
    A.keep = getattr(A, 'keep', []) + [sbox(A.L - l - .004, yy, A.L + 1, yy + h) for l, yy in zip(la, y)]; B.keep = getattr(B, 'keep', []) + [sbox(-1, yy, l + .004, yy + h) for l, yy in zip(lb, y)]
    for c, W, R in (('A', A, RA), ('B', B, RB)):
        if c not in sides: continue
        S = R.copy(); S[:, 0 if c == 'B' else 2] += 0
        frusta(g, W.F, S, out, .004, BUFF, T, .42, None, 0, base=-.01); P = R + [mr, mr, -mr, -mr]
        if fine: rocks(g, W.F.at(0, 0, out), P, amp, ROCK, T, .5, None, (1, 1), edge=.016, base=.0005)


# ------------------------------------------------------------------ slates
GREY = arr([[.275, .345, .40], [.31, .37, .41], [.245, .315, .37], [.36, .415, .45], [.21, .27, .32]])   # times limestone_smooth: grey-green, light grey, blue-grey
WARM = arr([[.36, .325, .335], [.33, .30, .31], [.40, .37, .37]])                                            # buff and pinkish ones
SMAT, SRED = CREAM, 'sandstone_red'


def slates(b, F, P, e=.157, size=(.225, .375), red=None, colour=None, warm=.28, t=.011, w=.36, v0=0., scale=None, back=True, wide=None, cell=None):
    """Slates on the polygon P of the plane F (x along the eave, y up the slope): e = what shows of each course. red(row, x, y) -> bool array: which are red. colour(row, x, y, tint) -> tint.
    cell=(width, shift): slates of one width in strict half-bond, needed for patterns; then scale(row, x, y) -> bool: slates with a rounded end."""
    g = b.g; P = poly(P)
    if P.is_empty: return
    if b.lod:   # plain sheets: the mean colour, stripes as flat strips
        x0, y0, x1, y1 = P.bounds; g.plate(P, -.03, 0, SMAT, F, bevel=0, sides=False, tint=(GREY.mean(0) * (1 - warm) + WARM.mean(0) * warm) * .93, w=w)
        if red is not None:
            n = int((y1 - v0) / e) + 2; k = np.arange(n); on = red(k, np.full(n, (x0 + x1) / 2), v0 + (k + .5) * e) if cell is None else np.zeros(n, bool); i = 0
            while i < n:
                if on[i]:
                    j = i
                    while j < n and on[j]: j += 1
                    g.plate(P.intersection(sbox(x0 - 1, v0 + i * e, x1 + 1, v0 + j * e)), 0, .006 if b.lod == 1 else .02, SRED, F, bevel=0, sides=False, tint=(.72, .47, .51), w=w); i = j
                else: i += 1
        return
    r = g.rng; x0, y0, x1, y1 = P.bounds; rows = np.arange(int(math.floor((y0 - v0) / e)), int(math.ceil((y1 - v0) / e))); X0, X1, K = [], [], []
    for k in rows:
        if cell: c, s = cell; i = np.arange(math.floor((x0 - s) / c) - 1, math.ceil((x1 - s) / c) + 1); a = s + (i + .5 * (k % 2)) * c; X0.append(a); X1.append(a + c)
        else: n = int((x1 - x0) / (sum(size) / 2)) + 3; q = x0 - r.uniform(0, size[1]) + np.concatenate([[0], np.cumsum(r.uniform(*size, n))]); X0.append(q[:-1]); X1.append(q[1:])
        K.append(np.full(len(X0[-1]), k))
    X0, X1, K = map(np.concatenate, (X0, X1, K)); Y0 = v0 + K * e; keep = (X1 > x0) & (X0 < x1); X0, X1, K, Y0 = X0[keep], X1[keep], K[keep], Y0[keep]; n = len(K); gap = .0022 + r.uniform(0, .0016, n); a, c = X0 + gap, X1 - gap; lo = Y0 - r.uniform(0, .006, n) - .004 * (r.random(n) < .06); hi = Y0 + e + .012; mx, my = (X0 + X1) / 2, Y0 + e / 2
    B = shapely.box(a, np.maximum(lo, y0 - .03), c, np.minimum(hi, y1)); shapely.prepare(P); Pb = P.buffer(.012, join_style='mitre'); shapely.prepare(Pb); inn = shapely.contains(Pb, B); part = shapely.intersects(P, B) & ~inn
    T = GREY[r.integers(0, len(GREY), n)]; hot = r.random(n) < warm; T = np.where(hot[:, None], WARM[r.integers(0, len(WARM), n)], T) * (1 + r.uniform(-.11, .10, (n, 1))); T = np.where(r.random((n, 1)) < .03, T * .62, T); R = np.zeros(n, bool) if red is None else np.asarray(red(K, mx, my), bool)
    if colour is not None: T = colour(K, mx, my, T)
    T = np.clip(np.where(R[:, None], arr([.78, .52, .56]) * (1 + r.uniform(-.2, .02, (n, 1))), T), 0, 1); S = np.zeros(n, bool) if scale is None else np.asarray(scale(K, mx, my), bool)
    d0 = t + r.uniform(-.0025, .004, (n, 2)); up = .0035
    for col, mat in ((False, SMAT), (True, SRED)):
        i = np.nonzero(inn & (R == col) & ~S)[0]
        if len(i):
            z = lambda v, h: np.broadcast_to(np.stack(np.broadcast_arrays(v, h), -1), (len(i), 2)); V = np.stack([np.stack([a[i], lo[i], d0[i, 0]], 1), np.stack([c[i], lo[i], d0[i, 1]], 1), np.stack([c[i], hi[i], np.full(len(i), up)], 1), np.stack([a[i], hi[i], np.full(len(i), up)], 1)], 1); N = unit(np.stack([-(d0[i, 1] - d0[i, 0]) / (c[i] - a[i]), (d0[i].mean(1) - up) / e, np.ones(len(i))], 1)); k = np.arange(len(i))[:, None] * 4
            g.add(V.reshape(-1, 3), np.repeat(N, 4, 0), V[..., :2].reshape(-1, 2) + np.repeat(r.uniform(0, 3, (len(i), 2)), 4, 0), np.concatenate([k + [0, 1, 2], k + [0, 2, 3]]), mat, np.repeat(T[i], 4, 0), w, F)
        i = np.nonzero(inn & (R == col) & S)[0]
        if len(i):   # rounded ends
            m = len(i); W = c[i] - a[i]; q = [(0, 1), (0, .42), (.17, .14), (.5, .0), (.83, .14), (1, .42), (1, 1)]; V = np.stack([np.stack([a[i] + W * u, Y0[i] - .012 + (e + .02) * v, np.full(m, t * 1.5 + (up - t * 1.5) * v)], 1) for u, v in q], 1); k = np.arange(m)[:, None] * 7; g.add(V.reshape(-1, 3), unit(arr([0, .06, 1.])), V[..., :2].reshape(-1, 2) + np.repeat(r.uniform(0, 3, (m, 2)), 7, 0), np.concatenate([k + [0, j, j + 1] for j in range(1, 6)]), mat, np.repeat(T[i], 7, 0), w, F)
    for i in np.nonzero(part)[0]:
        for q in polys(B[i].intersection(P)):
            if abs(area(q[0])) < 2e-4: continue
            V, I = tri2d(q); z = up + (t - up) * np.clip(1 - (V[:, 1] - lo[i]) / e, 0, 1); g.add(np.c_[V, z], unit(arr([0, .05, 1.])), V + r.uniform(0, 3, 2), I, SRED if R[i] else SMAT, T[i], w, F)
    if back: g.plate(P, -.03, -.001, ('metal_dark', (.75, .75, .75)), F, bevel=0, sides=True, w=.3)      # with its edges: at the eaves one looked in between front and back, and through the roof


def slope_frame(p0, p1, z0, q, z1):
    """Frame of a roof plane: eave from p0 to p1 (outside on the right) at z0, and one point q in plan where it has risen to z1. -> frame, metres of slope per metre of height"""
    p0, p1, q = arr(p0), arr(p1), arr(q); d = unit(p1 - p0); n = arr([-d[1], d[0]]); run = float((q - p0) @ n); s = math.hypot(run, z1 - z0); return Frame((*p0, z0), (*d, 0), (*(n * run / s), (z1 - z0) / s)), s / (z1 - z0)


# ------------------------------------------------------------------ carved words
def arc_text(g, F, text, R, h, z, mat=CREAM, tint=(.44, .42, .38), font='text', track=.09, arc=None, up=True):
    """Letters cut into a face along an arc of radius R about F's origin, read from outside. arc: degrees the word may fill."""
    L = [(glyphs(c, h, font, 0) if c != ' ' else ([], h * .32)) for c in text]; wd = [q[1] for q in L]; tot = sum(wd) + track * h * (len(L) - 1); k = 1. if arc is None else min(1., rad(arc) * R / tot); x = -tot / 2
    for (G, w_) in L:
        a = (x + w_ / 2) * k / R; x += w_ + track * h; f = F.turn(-math.degrees(a)).at(0, R, 0) if up else F.turn(math.degrees(a)).at(0, -R, 0)
        for q in G: g.plate(shapely.affinity.scale(q, k, 1, origin=(0, 0)).simplify(.0028), z - .001, z + .0014, mat, f, sides=False, bevel=0, tint=tint, w=.7)


def line_text(g, F, text, h, z, mat=CREAM, tint=(.44, .42, .38), font='text', track=.06, proud=.0014, w=.7, **k):
    for q in glyphs(text, h, font, track)[0]: g.plate(q.simplify(.0006), z - .001, z + proud, mat, F, sides=proud > .003, bevel=0, tint=tint, w=w, **k)


# ------------------------------------------------------------------ arches, lintels, windows
def ring_of(g, c, r0, r1, n=7, z=.012, first=0, a0=-90., a1=90., rough=True, amp=.02, mats=((BUFF, ROCK, TRIM), (RED, RROCK, (.80, .84, .9))), depth=.05, F=None, gap=.004):
    """Arch stones about height c between radii r0 and r1, from a0 to a1 degrees clockwise from the crown, two colours in turn, each with a rough panel inside a smooth margin."""
    A = np.linspace(a0, a1, n + 1); rm = (r0 + r1) / 2; lod = g.lod; Fc = (F or WORLD).at(0, c, 0)
    if lod: g.plate(np.concatenate([np.stack([r1 * np.sin(np.radians(q := np.linspace(a0, a1, 7))), r1 * np.cos(np.radians(q))], 1), np.stack([r0 * np.sin(np.radians(q[::-1])), r0 * np.cos(np.radians(q[::-1]))], 1)]), 0, z, BUFF, Fc, sides=False, bevel=0, tint=arr(TRIM) * .85); return
    pol = lambda x, y: (y * np.sin(x / rm), y * np.cos(x / rm)); R = []; T = []; M = []
    for i in range(n):
        m, k, t = mats[(i + first) % 2]; q = np.radians(np.linspace(A[i], A[i + 1], 4)); q[0] += gap / 2 / r0; q[-1] -= gap / 2 / r0; col = vary(g.rng, 1, .08, .03)[0] * t; ring = np.concatenate([np.stack([r1 * np.sin(q), r1 * np.cos(q)], 1), np.stack([r0 * np.sin(q[::-1]), r0 * np.cos(q[::-1])], 1)]); g.plate(ccw(ring), -depth, z + g.rng.uniform(-.002, .002), m, Fc, bevel=.005, tint=col, w=.42)
        if rough: a = np.radians(A[[i, i + 1]]) * rm; mg = .026; rocks(g, Fc.at(0, 0, z + .004), [(a[0] + mg * rm / r0 * .8, r0 + mg, a[1] - mg * rm / r0 * .8, r1 - mg)], amp, k, col, .48, None, (1, 1), edge=.014, base=.0005, warp=pol)


def lintel(g, w, h, H=.25, ext=.12, mat=BUFF, tint=TRIM, rough=False, depth=.17, step=.05, sh=.11, out=.014):
    """Stone over an opening w wide whose clear height is h: its underside steps up between two small shoulders."""
    a, b = w / 2, w / 2 + ext
    if g.lod: g.plate(rect(-b, h - step, b, h + H - step), 0, .015, mat, sides=False, bevel=0, tint=tint); return
    q = pf.curve((-a + sh - .035, h - step), (-a + sh, h), -.5, 3); S = np.concatenate([[(-b, h - step)], q, (q * [-1, 1])[::-1], [(b, h - step), (b, h - step + H), (-b, h - step + H)]]) - [0, .006]; t = vary(g.rng, 1, .07)[0] * tint; g.plate(ccw(S), -depth, out, mat, bevel=.006, tint=t, w=.45)
    if rough: rocks(g, WORLD.at(0, 0, out), [(-b + .04, h + .035, b - .04, h - step + H - .03)], .02, ROCK, t, .55, None, (4, 1), edge=.016, base=.0005)


class NoStrut:
    """Stands in for the dice while an air conditioner is drawn: none here has struts."""
    def random(s, *a): return .99
    def uniform(s, a=0, b=1, n=None): return (a + b) / 2 if n is None else np.full(n, (a + b) / 2)


class Sash(FineWindow):
    """Tjaden's window. top: 'lintel', 'lunette' (lintel, then a blind half round with a name), 'lattice' (half round straight on the window), 'arch' (the window itself is round-headed, boarded in the head), None.
    h = clear height to the raised underside of the lintel. low: panes of the lower sash if they differ. unit: an air conditioner under the head."""
    def __init__(s, w, h, lights=(2, 1), low=None, top='lintel', name=None, H=.25, lmat='buff', rough=False, ring=.255, own=False, unit=False, seven=7, ext=.12, plain=False, simple=False, **k):
        k = dict(dict(recess=.17, sill=None, frame=PAINT, reveal=(BUFF, (.42, .29, .36))), **k); super().__init__(w, h, 'round' if top == 'arch' else 'flat', lights=lights, kind='sash', **k); s.light_detail = simple; s.__dict__.update(low=low, top=top, name=name, H=H, lmat=lmat, rgh=rough, ringw=ring, own=own, unit=unit, seven=seven, ext=ext, plain=plain); s.vary = False; s.margin = .02; s.rl = w / 2 + (.0 if top == 'lunette' else 0.)
    def base(s): return s.h - .05 + s.H if s.top == 'lunette' else s.h if s.top == 'lattice' else s.h - s.w / 2       # foot of the half round
    def cuts(s, lod):
        C = super().cuts(lod)
        if lod == 0 and s.top in ('lunette', 'lattice'): C.append(Cut(np.concatenate([[(-s.rl, s.base()), (s.rl, s.base())], arch(2 * s.rl, s.base(), 'round', None, 8)[1:-1]]), .11, 0, (BUFF, arr(TRIM) * .9)))
        return C
    def zone(s):
        Z = []; a = s.w / 2 + s.ext
        if s.top in ('lintel', 'lunette'): Z.append(sbox(-a - .004, s.h - .054, a + .004, s.h - .05 + s.H + .004))
        if s.top in ('lunette', 'lattice', 'arch'): R = (s.rl if s.top != 'arch' else s.w / 2) + s.ringw + .006; Z.append(Polygon(np.concatenate([[(-R, s.base()), (R, s.base())], arch(2 * R, s.base(), 'round', None, 10)[1:-1]])))
        if s.own: Z.append(sbox(-s.w / 2 - .14, -.15, s.w / 2 + .14, .002))
        return shapely.unary_union(Z) if Z else Polygon()
    def stains(s): e = s.w / 2 + .06; return [(-e, .05, -.02, .72, 1.0), (e, .05, -.02, .72, .9), (0, s.w * .42, -.02, .5, .6)]
    def drips(s): return []
    def fill(s, g, lod):
        if s.top == 'arch' and lod == 0:   # boarded half round over a square-headed sash
            r = s.w / 2; hh = s.h - r - .02; q = FineWindow(s.w, hh, 'flat', kind='sash', lights=s.lights, recess=s.recess, sill=None, frame=s.frame, blind=s.blind_, open=s.open); FineWindow.fill(q, g, lod); z = -s.recess; g.plate(np.concatenate([[(-r, hh), (r, hh)], arch(s.w, s.h - r, 'round', None, 8)]), z - .08, z - .02, s.frame); P = np.concatenate([[(r - .04, hh + .05)], arch(s.w - .08, s.h - r, 'round', None, 7), [(-r + .04, hh + .05)]]); g.sweep(P, [(0, 0), (.04, 0), (.04, .035), (0, .03)], s.frame, z=z - .022, turn=40, bevel=0); g.box(-r + .002, r - .002, hh, hh + .055, z - .1, z + .015, s.frame, bevel=.005, skip='lrd'); return
        if lod == 0 and s.low: s.two(g)
        else: super().fill(g, lod)
        if s.unit and lod == 0: s.cooler_(g)
    def two(s, g):
        """Different panes above and below: draw the window twice, keep the right half of each."""
        for lights, lo in ((s.lights, False), (s.low, True)):
            p = Geo(0, int(g.rng.integers(1 << 30)), g.base, g.bevel); p.default, p.sty, p.wallmat = g.default, g.sty, g.wallmat; q = FineWindow(s.w, s.h, 'flat', kind='sash', lights=lights, recess=s.recess, sill=None, frame=s.frame, blind=s.blind_, meet=s.meet); FineWindow.fill(q, p, 0); ym = .018 + (s.h - .018) * s.meet
            for i, (P, N, T, C, M, I) in enumerate(p.op): k = (P[I][:, :, 1].mean(1) < ym) == lo; p.op[i] = (P, N, T, C, M, I[k])
            for i, c in enumerate(p.gl): k = (c[0][c[8]][:, :, 1].mean(1) < ym) == lo; p.gl[i] = (*c[:8], c[8][k])
            g.merge(p)
    def cooler_(s, g):
        k = s.unit if isinstance(s.unit, dict) else {}; y = k.get('y', s.h - .47); s.ac = k.get('k', 1.3); keep = g.rng; g.rng = NoStrut(); s.cooler(g, -s.w / 2 + .05, s.w / 2 - .05, y, k.get('d', .41), -s.recess + .02); g.rng = keep; s.ac = None
    def trimwork(s, g, lod):
        m, t = (BUFF, TRIM) if s.lmat == 'buff' else (RED, (.93, .97, 1.)); y = s.base()
        if s.top in ('lintel', 'lunette'): lintel(g, s.w, s.h, s.H, s.ext, m, t, s.rgh, s.recess)
        if s.top == 'arch': ring_of(g, y, s.w / 2 + .004, s.w / 2 + s.ringw, s.seven, rough=not s.plain)
        if s.top in ('lunette', 'lattice'):
            r = s.rl; D = np.concatenate([[(-r, y), (r, y)], arch(2 * r, y, 'round', None, (8, 3)[min(lod, 1)])[1:-1]])
            if lod: g.plate(D, 0, .012, CREAM, sides=False, bevel=0, tint=(.92, .92, .9)); ring_of(g, y, r, r + s.ringw, s.seven); return
            g.plate(D, -.16, -.108, CREAM, sides=False, bevel=0, tint=vary(g.rng, 1, .04)[0] * [.98, .97, .94], w=.55); ring_of(g, y, r + .003, r + s.ringw, s.seven, rough=not s.plain)
            if s.name: h = .088; arc_text(g, WORLD.at(0, y, 0), s.name, r - .075 - h / 2, h, -.108, arc=min(150, 17 * len(s.name) + 6))
            if s.top == 'lattice': s.lattice(g, y, r)
        if s.own:   # separate sill
            e = s.w / 2 + .13; g.sweep([(-e, 0), (e, 0)], [(-s.recess - .02, -.06), (-.02, -.15), (.055, -.15), (.07, -.125), (.07, -.02), (-s.recess, .012)], BUFF, F=Frame((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), tint=vary(g.rng, 1, .08)[0] * TRIM, w=.6, caps=lod == 0, bevel=.006)
    def lattice(s, g, y, r):
        """Incised diamonds, a dot in each."""
        c = .118; D = Polygon(np.concatenate([[(-r, y + .035), (r, y + .035)], arch(2 * r - .02, y, 'round', None, 10)[1:-1]])); dark = (.52, .5, .45); L = []
        for k in range(-9, 10):
            for sg in (-1, 1): L.append(LineString([(k * c - 2 * sg, y - 2), (k * c + 2 * sg, y + 2)]))
        for q in polys(shapely.unary_union(L).buffer(.0035, cap_style='flat').intersection(D)): g.plate(Polygon(q[0], q[1:]), -.109, -.1072, CREAM, sides=False, bevel=0, tint=dark, w=.6)
        for i in range(-5, 6):
            for j in range(0, 9):
                p = ((i + .5 * (j % 2)) * c + 0, y - .0 + (j + .5 * 0) * c / 2 + c * .0)
                if (i * 2 + (j % 2) + j) % 2 == 0 and D.buffer(-.03).contains(Point(p)): g.plate(ngon(*p, .009, 5), -.109, -.1068, CREAM, sides=False, bevel=0, tint=dark, w=.6)
        g.box(-r * .72, r * .72, y + .001, y + .032, -.12, -.085, BUFF, tint=arr(TRIM) * .9, bevel=.005, skip='d')


# ------------------------------------------------------------------ portraits
def smooth_closed(P, k=4):
    """Catmull-Rom through a closed outline."""
    P = arr(P); n = len(P); t = np.linspace(0, 1, k, endpoint=False)[:, None]; out = []
    for i in range(n): a, b, c, d = P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(out)


# Heads face right, chin to crown about one unit; drawn by hand after the look of the portraits. face: brow, nose, lips, chin, throat, bust; hair on top of it.
FACE = [(.10, .56), (.27, .50), (.33, .36), (.345, .26), (.335, .21), (.385, .10), (.435, .01), (.425, -.03), (.36, -.055), (.375, -.10), (.36, -.13), (.375, -.165), (.35, -.20), (.335, -.225), (.355, -.28), (.325, -.345), (.24, -.375), (.13, -.355), (.075, -.40), (.07, -.52), (.10, -.66), (.02, -.74), (-.16, -.70), (-.40, -.55), (-.46, -.46), (-.30, -.36), (-.20, -.20), (-.24, .02), (-.22, .30), (-.10, .50)]
HAIR = dict(
    dalton=[(.30, .47), (.33, .40), (.25, .38), (.20, .30), (.12, .28), (.09, .16), (.06, .06), (.00, .10), (-.05, .0), (-.12, -.10), (-.22, -.18), (-.32, -.15), (-.40, -.04), (-.42, .14), (-.36, .34), (-.24, .50), (-.06, .60), (.14, .59)],
    curls=[(.28, .52), (.36, .42), (.30, .33), (.22, .34), (.16, .24), (.10, .18), (.07, .04), (-.02, .02), (-.08, -.10), (-.20, -.20), (-.34, -.20), (-.44, -.08), (-.46, .14), (-.40, .36), (-.26, .54), (-.04, .64), (.16, .62)],
    long=[(.16, .52), (.10, .44), (.04, .30), (.05, .14), (.03, .0), (.05, -.14), (.0, -.30), (-.06, -.44), (-.20, -.50), (-.36, -.46), (-.46, -.30), (-.47, -.06), (-.44, .18), (-.36, .38), (-.22, .50), (-.04, .565)],
    wig=[(.20, .53), (.18, .42), (.10, .36), (.06, .24), (.04, .12), (-.02, .06), (.0, -.06), (-.08, -.14), (-.22, -.18), (-.36, -.12), (-.44, .02), (-.44, .22), (-.36, .42), (-.20, .55), (.02, .60)],
    bald=[(.02, .30), (.06, .20), (.05, .06), (-.02, .04), (-.08, -.08), (-.20, -.16), (-.34, -.12), (-.40, .0), (-.40, .18), (-.32, .32), (-.18, .38)])
WHO = {'dalton': ('dalton', 1, 0, 'JOHN DALTON', '1766 - 1844'), 'berzelius': ('curls', 1, 1, 'JÖNS BERZELIUS', '1779 - 1848'), 'franklin': ('long', -1, 0, 'BENJAMIN FRANKLIN', '1706 - 1790'), 'm1': ('wig', 1, 0, None, None), 'm2': ('curls', -1, 1, None, None), 't1': ('wig', -1, 0, None, None), 't2': ('dalton', -1, 0, None, None), 'e1': ('bald', 1, 1, None, None), 'e2': ('wig', 1, 0, None, None), 'e3': ('curls', 1, 0, None, None)}


def head_field(kind, beard, seed, n=112):
    """Height of a head in low relief over the square -1..1."""
    from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
    r = np.random.default_rng(seed); x = np.linspace(-1, 1, n); X, Y = np.meshgrid(x, x); px = 2 / (n - 1); mask = lambda P: shapely.contains_xy(P, X, Y); blob = lambda cx, cy, a, b, t=0.: np.exp(-((((X - cx) * math.cos(t) + (Y - cy) * math.sin(t)) / a) ** 2 + ((-(X - cx) * math.sin(t) + (Y - cy) * math.cos(t)) / b) ** 2))
    face, hair = Polygon(smooth_closed(FACE)).buffer(0), Polygon(smooth_closed(HAIR[kind])).buffer(0); f, h = mask(face), mask(hair); pill = lambda m, R: np.sqrt(np.clip(1 - (1 - np.clip(edt(m) * px / R, 0, 1)) ** 2, 0, 1)); Z = .62 * pill(f | h, .24)
    Z = Z + .30 * blob(-.02, .10, .30, .42) * (f | h); Z -= .16 * blob(.225, .185, .075, .042, -.1); Z += .075 * blob(.24, .245, .10, .026, -.25); Z += .05 * blob(.232, .175, .036, .022)                       # skull, eye socket, brow, lid
    Z += .09 * blob(.13, .03, .12, .10) - .07 * blob(.20, -.10, .035, .10, .35); Z += .10 * blob(.36, .02, .05, .07) - .05 * blob(.32, -.02, .03, .03); Z -= .06 * blob(.335, -.128, .05, .010); Z += .05 * blob(.335, -.10, .04, .016) + .05 * blob(.33, -.155, .04, .018); Z += .06 * blob(.29, -.28, .07, .06)   # cheek, nose wing, mouth, chin
    Z -= .22 * blob(.0, -.40, .10, .05, .5) * (Y < -.30); Z += .10 * blob(-.12, -.50, .16, .16) - .05 * blob(-.02, -.55, .03, .16, .25)                                                                            # shadow under the jaw, neck muscle
    E = blob(-.035, .03, .045, .085, -.15); Z += .11 * E - .12 * blob(-.03, .03, .020, .045, -.15)                                                                                                                  # ear
    # hair: locks that follow a flow round the skull, a few loose curls
    ang = np.arctan2(Y - .05, X + .05); rr = np.hypot(X + .05, Y - .05); q = gf(r.normal(size=(n, n)), 5); q /= q.std(); lk = np.sin((9 if kind != 'long' else 4) * ang * 2 + 20 * (rr if kind != 'long' else X * 1.6) + 1.6 * q); hz = gf(h.astype(float), .8); C = 0
    if kind in ('curls', 'wig', 'dalton'):
        for _ in range(46 if kind == 'curls' else 26):
            for _ in range(60):
                cx, cy = r.uniform(-.48, .36), r.uniform(-.2, .64)
                if hair.contains(Point(cx, cy)): break
            s = r.uniform(.045, .085); d = np.hypot(X - cx, Y - cy) / s; C = np.maximum(C, np.exp(-d ** 2 * 1.1) * (.7 + .5 * np.cos(d * 5.5 + r.uniform(0, 6)))) if np.ndim(C) else np.exp(-d ** 2 * 1.1)
    Z += hz * (.12 + .055 * lk + .14 * (C if np.ndim(C) else 0))
    if beard: bm = Polygon(smooth_closed([(.10, -.10), (.22, -.16), (.33, -.20), (.36, -.27), (.35, -.40), (.24, -.48), (.12, -.42), (.04, -.26), (.02, -.08)])); Z = np.maximum(Z, .5 * pill(mask(bm), .12) + .25) * 1. if False else Z + gf(mask(bm).astype(float), 1.) * (.09 + .07 * np.sin(28 * X + 14 * Y + 2 * q))
    m = (f | h) if not beard else (f | h | mask(bm)); Z = np.where(m, np.maximum(Z, .10), 0); return X, Y, gf(Z, .55)


def medallion(b, F, who, R=.31, half=.41, plaque=True, tris=800, tint=TRIM):
    """Square plaque with a sunk roundel, lettered rim and a head in profile. R: outer radius of the roundel."""
    g = b.g; kind, side, beard, name, years = WHO[who]
    if b.lod == 2: return
    if b.lod: plaque and g.plate(rect(-half, -half, half, half), 0, .012, BUFF, F, sides=False, bevel=0, tint=tint); g.plate(circle(0, 0, R, 12), .012, .016, CREAM, F, sides=False, bevel=0, tint=(1, .93, .72)); return
    Y = (1., .87, .60)
    if plaque: g.plate(sbox(-half, -half, half, half).difference(Polygon(circle(0, 0, R, 40))), -.03, .012, BUFF, F, bevel=.005, tint=vary(g.rng, 1, .05)[0] * tint, w=.4)
    g.lathe([(R, .012), (R - .004, -.03), (R - .012, -.032), (R - .02, -.022), (R - .068, -.020), (R - .078, -.026), (R - .085, -.045)][::1], CREAM, F, seg_=40, bevel=0, smooth=25, tint=Y, w=.4); r1 = R - .086; g.lathe([(r1, -.045), (r1 * .8, -.054), (r1 * .4, -.058), (0, -.058)], CREAM, F, seg_=36, bevel=0, smooth=60, tint=Y, w=.42)
    def head(p):
        X, V, Z = head_field(kind, beard, hash(kind) % 97 + 3 if False else sum(map(ord, who))); s = r1 * 1.02 * 1.22; k = np.nonzero(Z.max(0) > .01)[0]; j = np.nonzero(Z.max(1) > .01)[0]; sl = np.s_[max(j[0] - 1, 0):j[-1] + 2, max(k[0] - 1, 0):k[-1] + 2]; X, V, Z = X[sl], V[sl], Z[sl]
        relief(p, X * s, V * s + .012, Z * .052 - .0585, CREAM, None, Y, .38, tris=tris)
    p = b.cached(('head', who, R), head); g.merge(p if side > 0 else mirrored(p, b), F)
    if name: arc_text(g, F, name, R - .044, .034, -.0208, tint=(.40, .33, .22), arc=130)
    if years: arc_text(g, F, years, R - .044, .030, -.0208, tint=(.40, .33, .22), up=False)


def mirrored(p, b):
    q = b.part(); q.op = [(P * [-1, 1, 1], N * [-1, 1, 1], T, C, M, I[:, ::-1]) for P, N, T, C, M, I in p.op]; q.src = dict(p.src); return q


# ------------------------------------------------------------------ columns
def leaf(p, F, w, h, curl, mat, tint, lobes=5, n=9, m=7, th=.0):
    """A carved leaf standing on a bell: midrib, lobed edge, tip rolling over. x across, y up, z out."""
    t = np.linspace(0, 1, n); u = np.linspace(-1, 1, m); P = []
    for q in t:
        wd = w / 2 * (.42 + .75 * math.sin(math.pi * min(1, q * .92 + .1)) ** .9) * (1 - .55 * max(0, q - .72) / .28) * (1 + .13 * math.sin(q * math.pi * lobes)); a = max(0, q - .55) / .45; y = h * (q * .92 if q < .55 else .506 + .42 * math.sin(a * 1.9)); z = curl * (.12 * q + (1 - math.cos(a * 2.2)) * .62)
        P.append([(x * wd, y - abs(x) * h * .045, z + w * .10 * (1 - x * x) - w * .06 * abs(math.sin(x * math.pi * 1.5)) + .004) for x in u])
    p.skin(P, mat, F, closed=False, tint=tint, w=.5)


def foliate(p, r, h, W, mat=BUFF, tint=TRIM, knobs=True, n=20):
    """Leafy capital from a shaft of radius r to an abacus 2W wide, foot at 0, h high in all."""
    if p.lod: p.lathe([(r, 0), (W * .92, h * .82)], mat, seg_=6, bevel=0, tint=tint); p.box(-W, W, -W, W, h * .82, h, mat, bevel=0, tint=tint); return
    ha = h * .17; p.lathe([(r, -.02), (r + .016, -.014), (r + .02, .0), (r + .016, .014), (r + .001, .02)], mat, seg_=n, bevel=0, smooth=60, tint=tint); th = (np.arange(n) + .5) * TAU / n; R = []
    for t in np.linspace(0, 1, 5): k = 2 + 4 * t ** 2; q = r * 1.0 + (W * .74 - r) * t ** 2.1; s = (abs(np.cos(th)) ** k + abs(np.sin(th)) ** k) ** (-1 / k); R.append(np.stack([q * s * np.cos(th), q * s * np.sin(th), np.full(n, .015 + (h - ha - .015) * t)], 1))
    p.skin(R, mat, w=.6, tint=arr(tint) * .82); hb = h - ha
    for i in range(8): a = 45 * i; big = i % 2 == 1; leaf(p, Frame().turn(a) * Frame((r + .004, 0, .012 + (0 if not big else hb * .06)), (0, 1, 0), (0, 0, 1)), r * (1.02 if not big else 1.12), hb * (.66 if not big else .98), (W - r) * (.62 if not big else 1.12), mat, tint)
    for i in range(4):
        f = Frame().turn(45 + 90 * i); c = f.p((W * 1.17, 0, h - ha - h * .10))
        if knobs: p.ball(tuple(c), h * .092, mat, n=8, squash=.9, tint=tint, w=.5); [p.ball(tuple(f.p((W * 1.17 + h * .06 * math.cos(q), h * .075 * math.sin(q), h - ha - h * .13))), h * .038, mat, n=5, tint=tint) for q in (-1., 0, 1.)]
    A = np.concatenate([[q @ arr([[math.cos(k), math.sin(k)], [-math.sin(k), math.cos(k)]]) for q in pf.curve((W, -W * .94), (W, W * .94), -.07, 4)] for k in np.arange(4) * math.pi / 2]); p.prism(offset(ccw(A), -.02), h - ha, h - ha * .55, mat, bottom=True, tint=tint, smooth=30, bevel=.004); p.prism(A, h - ha * .6, h, mat, bottom=True, tint=tint, smooth=30, bevel=.005)


def shaft_base(p, r, h, mat=BUFF, tint=TRIM, n=20, spread=1.45):
    """Attic base of height h under a shaft of radius r, foot at 0."""
    R = r * spread; p.lathe(np.concatenate([pf.curve((R * .97, 0), (R * .97, h * .38), .8, 5), [(r * 1.2, h * .42)], pf.curve((r * 1.17, h * .45), (r * 1.1, h * .64), -.6, 3), pf.curve((r * 1.13, h * .66), (r * 1.13, h * .92), .8, 4), [(r + .003, h * .95), (r, h)]]), mat, seg_=n if p.lod == 0 else 6, bevel=0, smooth=60, tint=tint, w=.5)


# ------------------------------------------------------------------ dormers
def hood_dormer(p, slate_red=None, blind=None, half=1.30, tip=0., apex=2.08, back=(-2.05, -1.2), wz=.84):
    """Tjaden's dormer. Local wall frame: x right, y up from the hood's tip level (campus z 15.27), z out from the face of its posts. back: how far the ridge and the eaves run back into the slope."""
    lod = p.lod; m = PAINT; zg = .50; sl = apex / half; y0 = -1.77; yw = -.02; T = arr([(-half, tip), (half, tip), (0, apex)])
    if lod == 2: p.plate(rect(-.82, y0, .82, .3), -1.4, 0, m); p.plate(T, back[0], zg, m, side=(CREAM, GREY.mean(0) * .9)); p.glass(rect(-.41, -1.62, .41, .1), .02, (.82, 1.72), lights=(2, 2), bar=.04, frame=.05, color=PAINT[1]); return
    if lod == 1:
        p.plate(rect(-.82, y0, .82, .3), -1.6, 0, m); p.glass(rect(-.41, -1.62, .41, .1), .02, (.82, 1.72), org=(-.41, -1.62), lights=(2, 2), bar=.03, frame=.06, color=PAINT[1], blind=blind); p.plate(T, zg - .05, zg, m, back=True); p.box(-.9, .9, y0 - .13, y0, -.1, .11, m, skip='d')
        for sg in (-1, 1): q = arr([(sg * half, tip, zg), (0, apex, zg), (0, apex, back[0]), (sg * half, tip, back[1])]); p.face(q, (CREAM, GREY.mean(0) * .93), n=(sg * sl, 1, 0)); p.face(q - [0, .04, 0], m, n=(-sg * sl, -1, 0)); p.box(sg * .74 - .05, sg * .74 + .05, -.45, .34, 0, .38, m, bevel=0)
        return
    # posts with chamfered arrises, wall between them, window set back
    F = FineWindow(.93, 1.86, 'flat', kind='sash', lights=(2, 1), recess=.14, sill=None, frame=m, blind=blind, subsill=False); f = WORLD.at(0, y0 + .02, -.05); F.fill(sub := Geo(0, int(p.rng.integers(1 << 30)), p.base, p.bevel), 0) if False else None
    q = Geo(0, int(p.rng.integers(1 << 30)), p.base, p.bevel); q.default, q.sty, q.wallmat = p.default, p.sty, p.wallmat; F.fill(q, 0); p.merge(q, f)
    p.plate(sbox(-.80, y0, .80, .34).difference(sbox(-.468, y0 - 1, .468, y0 + 1.885)), -.22, -.05, m, bevel=.006)
    for sg in (-1, 1):
        for a, c, y1 in ((.50, .82, .34),): x0, x1 = sorted((sg * a, sg * c)); p.box(x0, x1, y0, y1, -.12, 0, m, bevel=.012, skip='db'); p.box(x0 + .055, x1 - .055, y0 + .22, y1 - .75, -.003, .008, m, bevel=.006, skip='b')
        p.plate(arr([(-.05, y0), (-.05, .32), (back[1] - .25, .32), (-.42, y0 + .0 - .02)]) if False else arr([(-.06, y0 - .1), (-.06, .34), (-1.6, .34)]), -sg * .79 - .015, -sg * .79 + .015, m, SIDE, back=True, bevel=0)              # cheeks
    p.sweep([(-.87, 0), (.87, 0)], [(-.12, -.15), (.045, -.15), (.055, -.125), (.09, -.115), (.105, -.09), (.105, -.045), (.12, -.035), (.12, -.01), (-.1, .012)], m, F=Frame((0, y0 + .02, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), bevel=.004)       # sill
    # gable: rakes, tie, king post, boarded panels
    k = (half ** 2 + apex ** 2) ** .5; dn = arr([-apex, -half]) / k; ins = lambda d: ccw(arr([(-half + d * k / apex * 1., tip), (half - d * k / apex, tip), (0, apex - d * k / half)])); ty = .345
    tri = Polygon(T); inner = Polygon(ins(.205)).intersection(sbox(-9, ty + .145, 9, 9)); L, R = [inner.intersection(sbox(*q)) for q in ((-9, -9, -.075, 9), (.075, -9, 9, 9))]; body = tri.intersection(sbox(-9, ty, 9, 9)).union(tri.difference(Polygon(ins(.20)))).difference(L.buffer(-.0)).difference(R); p.plate(body, zg - .055, zg, m, bevel=.007)
    for pan in (L, R):
        q = tidy(polys(pan)[0][0]); p.sweep(ccw(q), [(0, 0), (-.012, -.002), (-.016, -.014), (-.03, -.02), (-.03, -.032)], m, z=zg, closed=True, bevel=0, smooth=30); x0, _, x1, _ = bbox(q); X = np.arange(x0, x1, .092)
        for a, c in zip(X, np.append(X[1:], x1)):
            for z in polys(pan.buffer(-.012).intersection(sbox(a + .0015, -9, c - .0015, 9))): p.plate(z[0], zg - .05, zg - .034, m, bevel=.003, sides=False, tint=vary(p.rng, 1, .05)[0])
    p.plate(offset(T, -.012), zg - .075, zg - .055, m, sides=False, front=False, back=True, bevel=0)
    rk = arr([(half + .012, tip - .02), (0, apex), (-half - .012, tip - .02)]); p.sweep(rk, [(0, zg - .06), (-.05, zg + .0), (-.05, zg + .022), (-.012, zg + .035), (.012, zg + .035), (.022, zg + .02), (.022, zg - .06)][::-1], m, turn=5, bevel=.004)                         # barge mould
    # roof: slates on two slopes, soffit boards, ridge roll, lead at the foot
    for sg in (-1, 1):
        A = arr([sg * (half + .03), tip - .03 * sl * 0 + .02, 0]); up = unit([-sg * half, apex, 0]); W = Frame((sg * half, tip + .025, 0), (0, 0, -sg * 1.), up); Lk = k; zf = zg + .045; Q = [(-sg * zf, 0), (-sg * back[1], 0), (-sg * back[0], Lk), (-sg * zf, Lk)]; slates(p_as_b(p), W, Q, red=slate_red, warm=.22)
        p.plate(ccw(arr([(-sg * (zg - .06), -.01), (-sg * (back[1] + .1), -.01), (-sg * (back[0] + .1), Lk), (-sg * (zg - .06), Lk)])), -.075, -.05, m, W, back=True, bevel=0)
    p.tube([(0, apex + .035, zg + .05), (0, apex + .035, back[0])], .028, LEAD, n=6)
    # struts in pairs, each with a stepped foot
    for x in (-.755, -.515, .515, .755):
        q = np.concatenate([[(0, -.36), (.06, -.36)], pf.curve((.07, -.33), (zg - .10, ty - .10), -.30, 5), [(zg - .05, ty - .02), (zg - .05, ty + .06), (zg - .15, ty + .06)], pf.curve((zg - .19, ty - .06), (0, -.20), .24, 5)]); p.plate(q, -x - .043, -x + .043, m, SIDE, back=True, bevel=.007); p.box(x - .048, x + .048, ty - .075, ty + .012, zg - .155, zg - .005, m, bevel=.01); [p.box(x - .05, x + .05, y, y + .075, -.02, z, m, bevel=.016) for y, z in ((-.44, .055), (-.355, .085))]


class p_as_b:
    """Lets the slater work on a loose part."""
    def __init__(s, g): s.g, s.lod = g, g.lod
