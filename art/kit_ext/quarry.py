"""Rock-faced masonry as real geometry (tower job). Two tools:

  proud(b, wall, v0, v1, ...)   every stone the shader draws on a kit wall gets its own face, standing 0 to 4 cm proud and a hair crooked,
                                in register with the texture (art/materials/layout.py). About 10 triangles a stone, 150 a square metre. LOD0 only.
  block(g, F, d, x0, x1, y0, y1, ...)  one big pitched block with fracture planes, chiselled margins and half its joint: for plinths and bases, where people stand.

Also: pearl(r) a bead for bead-and-reel strings, strip(P, k, F) one side of a stepped square block."""
import math, os, sys
import numpy as np
import shapely
from shapely.geometry import box as sbox
from kit.core import *
from kit.openings import tone
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'materials'))
BLOCK, SMOOTH = 'sandstone_buff_rock', 'sandstone_buff_smooth'


def like(mat, target):
    """Material with the tint that brings its mean colour to `target` (linear rgb), whatever its texture is at the moment."""
    return (mat, tuple(np.clip(arr(target) / arr(MATBY[mat]['albedo']), 0, 1)))


class Noise:
    """Small smooth value noise."""
    def __init__(s, r, n=48): s.t = r.uniform(-1, 1, (n, n)); s.n = n; s.o = r.uniform(0, n, 2)
    def __call__(s, x, y, f=1.):
        x, y = np.asarray(x) * f + s.o[0], np.asarray(y) * f + s.o[1]; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = x - i, y - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); g = lambda p, q: s.t[p % s.n, q % s.n]
        return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b


def broken(r, w, h, amp, ledge=.8):
    """One pitched stone face over (x, y) from its lower left corner. A few broad fracture planes, a chiselled margin, and on most stones the
    'eyebrow': a wavy ledge in the lower third where the face hangs over and drops back. -> height function, ledge line (x) or None"""
    n = int(clamp(2 + w * h / .16, 3, 7)); px, py = r.uniform(0, w, n), r.uniform(0, h, n); gx, gy = r.normal(0, .075, n), r.normal(-.03, .15, n); c = amp * r.uniform(.72, 1.3, n); nz, nl = Noise(r), Noise(r); k = lambda v: v[:, None, None]
    has = r.random() < ledge and h > .2; y0, a1, st = h * r.uniform(.15, .34), min(.065, h * r.uniform(.05, .13)), amp * r.uniform(.45, .85); line = (lambda x: np.clip(y0 + a1 * nl(x, 0, 3.1) + .45 * a1 * nl(x, 9, 9.), .055, h * .55)) if has else None
    def f(x, y):
        q = (k(c) + k(gx) * (x - k(px)) + k(gy) * (y - k(py))).min(0) + amp * .22 * (.5 - y / h) + amp * (.17 * nz(x, y, 5.) + .10 * nz(x, y, 14.)); e = np.minimum(np.minimum(x, w - x) / .07, np.minimum((h - y) / .09, y / .045)) - .28; m = np.clip(e / .72, 0, 1); m = m * m * (3 - 2 * m)
        if has: d = y - line(x); s_ = np.clip((d + .008) / .02, 0, 1); sx = st * np.clip(.75 + .6 * nl(x, 4, 1.7), .15, 1.15) * np.clip(np.minimum(x, w - x) / .22 - .15, 0, 1); q = q + sx * (s_ * (.35 + .65 * np.exp(-np.maximum(d, 0) / .12)) - (1 - s_) * .45)
        return m * np.clip(q, .06 * amp, 2.1 * amp)
    return f, line


def block(g, F, d, x0, x1, y0, y1, amp=.055, ends=(False, False), edge=(None, None), cell=.095, mat=BLOCK, smooth=False, tint=None, lean=0., w=.4, joint=(.80, .82, .84), ledge=.8):
    """One block of a course in the plane z = d of F, with half of the joint round it. Blocks of one course share their rows at the joints and corners, so nothing gapes.
    ends: this end is a corner of the building; edge(y) = how far the arris stands out there (the same function for both faces closes the corner). lean: how far the top edge sits back."""
    grid = .095
    if g.mid: cell, grid = max(cell, .4), .3      # middle level: the same broken face on a wider grid
    r = g.rng; J, D, M = .009, .026, .036; W, Hh = x1 - x0, y1 - y0; t = tone(g, .085) if tint is None else tint
    lo = [(x0, 2)] if ends[0] else [(x0, 0), (x0 + J, 1)]; hi = [(x1, 2)] if ends[1] else [(x1 - J, 1), (x1, 0)]; p, q = lo[-1][0] + M, hi[0][0] - M; n = max(1, int(round((q - p) / cell))); X = lo + [(v, 1) for v in np.linspace(p, q, n + 1)] + hi
    xs = arr([a for a, _ in X]); jx = np.array([k == 0 for _, k in X]); nr = max(1, int(round((Hh - 2 * J - 2 * M) / grid))); u = J + M + (Hh - 2 * J - 2 * M) * np.linspace(0, 1, nr + 1); jy = np.r_[True, False, np.zeros(nr + 1, bool), False, True]
    f, line = broken(r, W, Hh, amp, ledge) if not smooth else ((lambda x, y: 0 * x), None); XX = np.broadcast_to(xs, (len(jy), len(xs))).copy(); YY = np.repeat(np.r_[0, J, u, Hh - J, Hh][:, None], len(xs), 1)
    if line is not None and nr >= 3:   # two rows hug the ledge, except near joints and corners where every stone keeps to the common rows
        yl = line(xs - x0); fade = np.clip(np.minimum(xs - x0, x1 - xs) / .10 - .35, 0, 1); kl = 1 if nr < 6 else 2; R = np.empty((nr + 1, len(xs)))
        for i in range(nr + 1): R[i] = lerp(u[0], yl - .009, i / kl) if i <= kl else lerp(yl + .013, u[-1], (i - kl - 1) / max(1, nr - kl - 1))
        YY[2:-2] = u[:, None] * (1 - fade) + R * fade
    e = .012; x_, y_ = XX - x0, YY; h = f(x_, y_); gx = (f(x_ + e, y_) - f(x_ - e, y_)) / (2 * e); gy = (f(x_, y_ + e) - f(x_, y_ - e)) / (2 * e); jj = jx[None, :] | jy[:, None]; h = np.where(jj, -D, h); PX = XX.copy()
    for i, fn, sg in ((0, edge[0], -1), (-1, edge[1], 1)):
        if ends[0 if i == 0 else 1]: q = np.where(jy, -D, fn(y0 + YY[:, i])); h[:, i] = q; PX[:, i] = xs[i] + sg * q
    P = np.stack([PX, y0 + YY, d + h - lean * YY / Hh], 2); N = unit(np.stack([-gx, -gy + lean / Hh, np.ones_like(gx)], 2)); N[jj] = (0, 0, 1)
    for i in (0, -1):
        if ends[0 if i == 0 else 1]: N[:, i] = unit([(-1 if i == 0 else 1) * .75, 0, 1.])
    n, m = XX.shape; q = np.arange(n * m).reshape(n, m); a, b, c, e_ = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); o = r.uniform(0, 3, 2); C = np.where(jj, .7, w); T = np.stack([PX, YY], 2) + o; tt = np.broadcast_to(t, (n * m, 3)).copy(); tt[jj.ravel()] = arr(t) * joint
    g.add(P.reshape(-1, 3), N.reshape(-1, 3), T.reshape(-1, 2), np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, e_], 1)]), mat, tt, C.ravel(), F)


MID_TONE = arr([.62, .62, .86, .62, .86, .86])      # the undersides of broken faces are always the darker ones


def lean(q, top):
    """Middle level (75 m and more): one face for each stone instead of ten to forty. q (N, 4, 3): its corners from lower left round to upper left, top (N, 3): its highest point. The face stands
    a little lower than that point and leans the way it lies. -> corners (N, 4, 3), triangles; multiply the colours of the six corners drawn by MID_TONE."""
    q = q.copy(); c = q[:, :, :2].mean(1); S = np.maximum(1e-3, q[:, 2, :2] - q[:, 0, :2]); k = 4 * (top[:, :2] - c) * top[:, 2:] / S ** 2; q[:, :, 2] = np.maximum(.002, .6 * top[:, 2:] + ((q[:, :, :2] - c[:, None]) * k[:, None]).sum(2)); return q, arr([(0, 1, 2), (0, 2, 3)]).astype(int)


def _patch():
    from kit import export
    if hasattr(export, '_visible'): return
    export._visible = export.visible
    def visible(b, P, I, GP, GI):
        v = export._visible(b, P, I, GP, GI); ch = getattr(b, 'keep_chunks', None)
        if ch: st = np.concatenate([[0], np.cumsum([len(c[0]) for c in b.g.op])]); ok = np.zeros(st[-1], bool); [ok.__setitem__(slice(st[i], st[i + 1]), True) for i in ch]; v = v | ok[I[:, 0]]
        return v
    export.visible = visible


def never_cull(b, w):
    """The wall behind proud stones shows only through joints, so the kit's visibility pass can miss it and leave a pinhole to the sky. Exempt it."""
    _patch(); ch = b.__dict__.setdefault('keep_chunks', set()); n = np.append(w.n, 0); o = np.append(w.p0, 0)
    for i, c in enumerate(b.g.op):
        if len(c[0]) and i not in ch and abs((c[0] - o) @ n).max() < 1e-4 and (c[1] @ n).min() > .9: ch.add(i)


def backing(b, fn):
    """fn() draws a plain dark surface behind open joints; it is exempt from culling too."""
    n = len(b.g.op); fn(); b.__dict__.setdefault('keep_chunks', set()).update(range(n, len(b.g.op))); _patch()


def proud(b, w, v0=None, v1=None, u0=None, u1=None, out=.014, spread=.011, tilt=.006, joint=.0085, chance=1., keep=None, tint=.05):
    """Give the stones of a rock-faced kit wall their own faces. Call it any time: it runs when the wall is finished and knows its openings and corners.
    out: mean projection (m), spread: how unequal, tilt: how crooked, chance: share of the stones that get one, keep(polygon) -> bool or polygon to cut."""
    if b.lod: return
    def run():
        import layout
        never_cull(b, w); g = b.g; r = g.rng; m = w.m; lo = w.z0 if v0 is None else v0; hi = w.z1 if v1 is None else v1; a = max(w.cut[0], 0 if u0 is None else u0); c = min(w.L - w.cut[1], w.L if u1 is None else u1); out_ = shapely.Polygon(w.outline()).intersection(sbox(a, lo, c, hi)); shapely.prepare(out_)
        H = [poly(q.ring + [u, v]) for op, u, v in w.ops for q in op.cuts(0)] + [poly(q.ring + [u, v]) for q, u, v in w.holes]; H = shapely.unary_union(H).buffer(.012, join_style='mitre') if H else shapely.Polygon(); H = H.union(keep) if keep is not None and hasattr(keep, 'geom_type') else H; shapely.prepare(H); A = []; j = joint
        for p, q, s, t, *_ in layout.stones(w.mat, w.u0, w.u0 + w.L, lo - m.v0, hi - m.v0):
            if chance < 1 and r.random() > chance: continue
            R = sbox(p - w.u0 + j, q + m.v0 + j, s - w.u0 - j, t + m.v0 - j)
            if shapely.contains(out_, R) and not shapely.intersects(H, R): A.append(R.bounds); continue
            R = R.intersection(out_).difference(H)
            for z in polys(R):
                if abs(area(z[0])) > .006 and min(np.ptp(z[0], axis=0)) > .035: g.plate([z], .0, max(.004, out + r.uniform(-spread, spread) * .6), w.mat, w.F, chamfer=(.012, .012), sides=not g.mid, uv=(w.u0, -m.v0), tint=tone(g, tint) if m.tint is None else tone(g, tint) * m.tint, w=.4)
        if not A: return
        A = arr(A); n = len(A); d = np.maximum(.003, out + r.uniform(-spread, spread, n)); x0, y0, x1, y1 = A.T; W, Hh = x1 - x0, y1 - y0; e = np.minimum(np.minimum(W, Hh) * .16, .028) * r.uniform(.7, 1.15, n); dz = d[:, None] + r.uniform(-tilt, tilt, (n, 4)); dz = np.maximum(dz, .002)
        B = np.stack([np.stack([x0, y0], 1), np.stack([x1, y0], 1), np.stack([x1, y1], 1), np.stack([x0, y1], 1)], 1); C = np.stack([np.stack([x0 + e, y0 + e * .55], 1), np.stack([x1 - e, y0 + e * .55], 1), np.stack([x1 - e, y1 - e], 1), np.stack([x0 + e, y1 - e], 1)], 1); C = C + r.uniform(-.006, .006, C.shape)
        if g.mid: C = B      # middle level: each stone is one face at its own depth and tilt, in its own colour
        T_ = np.broadcast_to((1 + r.uniform(-tint, tint, (n, 1))) * (1 + r.uniform(-.02, .02, (n, 3))), (n, 3)) * (1 if m.tint is None else m.tint); o = arr([w.u0, -m.v0]); f3 = lambda X, z: np.concatenate([X, z[..., None]], 2)
        nf = unit(np.stack([-(dz[:, 1] + dz[:, 2] - dz[:, 0] - dz[:, 3]) / (2 * W), -(dz[:, 2] + dz[:, 3] - dz[:, 0] - dz[:, 1]) / (2 * Hh), np.ones(n)], 1)); wt = lambda X: w.weather(X[..., 0].ravel(), X[..., 1].ravel())
        F_ = f3(C, dz).reshape(-1, 3); k = np.arange(n)[:, None] * 4; g.add(F_, np.repeat(nf, 4, 0), C.reshape(-1, 2) + o, np.concatenate([k + [0, 1, 2], k + [0, 2, 3]]), w.mat, np.repeat(T_, 4, 0), wt(C), w.F)
        for i, nn in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0)) if not g.mid else ()):
            i1 = (i + 1) % 4; Q = np.stack([f3(B[:, [i]], np.zeros((n, 1)) - .001)[:, 0], f3(B[:, [i1]], np.zeros((n, 1)) - .001)[:, 0], f3(C[:, [i1]], dz[:, [i1]])[:, 0], f3(C[:, [i]], dz[:, [i]])[:, 0]], 1); s_ = unit(np.stack([np.full(n, nn[0] * 1.), np.full(n, nn[1] * 1.), (e if i else e * .55) / np.maximum(d, .004)], 1)); s_ = unit(s_ + nf * .35); N = np.stack([s_, s_, unit(s_ + nf), unit(s_ + nf)], 1); UV = np.stack([B[:, i], B[:, i1], C[:, i1], C[:, i]], 1)
            g.add(Q.reshape(-1, 3), N.reshape(-1, 3), UV.reshape(-1, 2) + o, np.concatenate([k + [0, 1, 2], k + [0, 2, 3]]), w.mat, np.repeat(T_, 4, 0) * (.9 if i == 0 else 1), wt(UV), w.F)
    b.extras.append(run)


def pearl(r, mat=SMOOTH):
    """A bead stuck on a face: six triangles that shade like a ball."""
    def make(p): a = np.arange(6) * TAU / 6; P = np.concatenate([[(0, 0, r)], np.stack([r * np.cos(a), r * np.sin(a), 0 * a], 1)]); p.add(P, unit(P + [0, 0, r * .15]), P[:, :2], [(0, i + 1, (i + 1) % 6 + 1) for i in range(6)], mat, w=.5)
    return make


def strip(P, k, F=None):
    """One side of a stepped square block given as (half width, z): arguments for Geo.quads."""
    a = k * 90; F = F or Frame((0, 0, 0), (math.cos(rad(a)), math.sin(rad(a)), 0), (0, 0, 1)); P = arr(P); z = lambda h, y: F.p([(-h, y, h), (h, y, h)]); PA = arr([z(*p) for p in P[:-1]]); PB = arr([z(*p) for p in P[1:]]); d = P[1:] - P[:-1]; N = arr([F.v(unit((0, -q[0], q[1]))) for q in d]); t = lambda q: np.stack([np.stack([-q[:, 0], q[:, 1]], 1), np.stack([q[:, 0], q[:, 1]], 1)], 1)
    return PA, PB, N[:, None], N[:, None], t(P[:-1]), t(P[1:])
