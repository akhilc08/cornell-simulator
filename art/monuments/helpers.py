"""Parts the monuments share: laid slabs, curved bars, rock-faced blocks, wrought-iron scrolls, inscriptions."""
import math
import numpy as np
from kit import *
from kit.core import soften, seg, unit as U_, rad as R_
from kit.openings import rock, tone


def slab(b, ring, z0, z1, mat, w=.55, bevel=.012, tint=None, lift=.0025, spread_=.06):
    """One paving stone or step stone on any outline, a little off in tone, height and level."""
    r = b.g.rng; t = 1 + r.uniform(-spread_, spread_); c = arr([t, t * (1 + r.uniform(-.015, .015)), t * (1 + r.uniform(-.03, .02))]) if tint is None else tint
    b.prism(ring, z0, z1 + r.uniform(-lift, lift), mat, bevel=bevel, corner=bevel * .8, tint=c, w=w)


def slabs(b, x0, x1, y0, y1, z0, z1, nx, ny, mat, joint=.006, w=.55, bevel=.012, F=None, bond=0, tilt=None):
    """A pavement, step or platform of separate stones. bond: 0 stacked, .5 running. tilt(x, y) adds to the height of each stone's middle."""
    r = b.g.rng
    if b.lod: b.box(x0, x1, y0, y1, z0, z1, mat, w=w, F=F); return
    ys = np.linspace(y0, y1, ny + 1); ys[1:-1] += r.uniform(-.02, .02, ny - 1) * (y1 - y0) / ny if ny > 1 else 0
    for j in range(ny):
        s = (x1 - x0) / nx; xs = np.linspace(x0, x1, nx + 1) + (bond * s if j % 2 else 0); xs = np.concatenate([[x0], xs[(xs > x0 + .2 * s) & (xs < x1 - .2 * s)], [x1]]); xs[1:-1] += r.uniform(-.06, .06, len(xs) - 2) * s
        for i in range(len(xs) - 1):
            g = joint / 2; a = (xs[i] + (g if i else 0), xs[i + 1] - (g if i < len(xs) - 2 else 0), ys[j] + (g if j else 0), ys[j + 1] - (g if j < ny - 1 else 0)); t = 1 + r.uniform(-.06, .06); h = tilt((a[0] + a[1]) / 2, (a[2] + a[3]) / 2) if tilt else 0
            b.box(*a, z0 + h, z1 + h + r.uniform(-.0025, .0025), mat, bevel=bevel, tint=arr([t, t * (1 + r.uniform(-.015, .015)), t * (1 + r.uniform(-.03, .02))]), w=w, skip='d', F=F)


def arcbar(g, C, e1, e2, e3, a0, a1, section, mat, n=None, bevel=.003, caps=True, tint=None, w=None, smooth=20):
    """Bar of constant section along a circle: points C + r (cos t e1 + sin t e2) + s e3 for section corners (r, s), listed round the section."""
    P = arr(section); P = P if area(P) > 0 else P[::-1]; P, N = soften(P, bevel if g.lod == 0 else 0, True, smooth); n = n or [96, 32, 14][g.lod]; t = np.radians(np.linspace(a0, a1, n + 1)); e1, e2, e3 = map(arr, (e1, e2, e3)); D = np.cos(t)[:, None] * e1 + np.sin(t)[:, None] * e2; S = seg(P); rm = P[:, 0].mean(); L = np.concatenate([[0], np.cumsum(np.linalg.norm(S[:, 1] - S[:, 0], axis=1))])
    for j in range(len(S)):
        q = lambda k: C + D * S[j, k, 0] + e3 * S[j, k, 1]; m = lambda k: D * N[j, k, 0] + e3 * N[j, k, 1]; A, B = q(0), q(1); NA, NB = m(0), m(1); two = lambda X: np.stack([X[:-1], X[1:]], 1); u = two(t[:, None] * rm)[:, :, 0]
        g.quads(two(A), two(B), two(NA), two(NB), np.stack([u, np.full_like(u, L[j])], 2), np.stack([u, np.full_like(u, L[j + 1])], 2), mat, tint, w)
    if caps:
        for k, sg in ((0, -1), (-1, 1)):
            T = (-np.sin(t[k]) * e1 + np.cos(t[k]) * e2) * sg * (1 if a1 > a0 else -1); g.face(C + D[k] * P[:, :1] + e3 * P[:, 1:], mat, n=T, tint=tint, w=w)


def scroll(cx, cy, r0, r1, a0, turns, n=30, sign=1):
    """Spiral in the plane, from radius r0 to r1."""
    t = np.linspace(0, 1, n); a = rad(a0) + sign * turns * 2 * math.pi * t; r = r0 + (r1 - r0) * t ** .8; return np.stack([cx + r * np.cos(a), cy + r * np.sin(a)], 1)


def flatbar(g, path, w, d, mat, F, z=0, taper=None, tint=None):
    """Wrought flat iron bent on edge: path in the plane of F, w across the plane's normal, d thickness in the plane."""
    P = arr(path); T = np.gradient(P, axis=0); T = T / np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); N = np.stack([-T[:, 1], T[:, 0]], 1); h = np.full(len(P), d / 2) if taper is None else d / 2 * arr(taper); A, B = P + N * h[:, None], P - N * h[:, None]; z0, z1 = z - w / 2, z + w / 2; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    t3 = lambda X, k: np.c_[X, np.full(len(X), k)]; two = lambda X: np.stack([X[:-1], X[1:]], 1); u = two(L[:, None])[:, :, 0]; uv = lambda v: np.stack([u, np.full_like(u, v)], 2); n3 = lambda X: two(np.c_[X, np.zeros(len(X))])
    g.quads(two(t3(A, z0)), two(t3(A, z1)), n3(N), n3(N), uv(0), uv(w), mat, tint, None, F); g.quads(two(t3(B, z0)), two(t3(B, z1)), n3(-N), n3(-N), uv(0), uv(w), mat, tint, None, F)
    for k, s in ((z1, 1), (z0, -1)): g.quads(two(t3(B, k)), two(t3(A, k)), arr([0, 0, s]), arr([0, 0, s]), uv(0), uv(d), mat, tint, None, F)


def rough_block(b, x0, x1, y0, y1, z0, z1, mat, bulge=.05, margin=.03, sides='lrfb', tint=None, w=None):
    """A block with drafted margins and a broken face on the given sides. Corner arrises stay true."""
    g = b.g; t = tone(g, .09) if tint is None else tint * tone(g, .06); b.box(x0, x1, y0, y1, z0, z1, mat, bevel=.012, tint=t, w=w)
    if g.lod: return
    for s, p, q in (('f', (x0, y0), (x1, y0)), ('r', (x1, y0), (x1, y1)), ('b', (x1, y1), (x0, y1)), ('l', (x0, y1), (x0, y0))):
        if s not in sides: continue
        W = Frame.wall(p, q, z0); L = math.dist(p, q); rock(g, rect(margin, margin, L - margin, z1 - z0 - margin), -.01, .004, mat, bulge=bulge, tint=t, w=w) if False else rockface(g, W, L, z1 - z0, mat, bulge, margin, t, w)


def rockface(g, F, L, H, mat, bulge, margin, tint, w):
    """Broken stone face: a fine height field with flat facets, zero at the margin."""
    r = g.rng; nx, ny = max(4, int(L / .055)), max(4, int(H / .055)); X, Y = np.meshgrid(np.linspace(margin, L - margin, nx + 1), np.linspace(margin, H - margin, ny + 1)); K = max(5, int(L * H * 26)); C = np.c_[r.uniform(0, L, K), r.uniform(0, H, K)]; Gx = r.normal(0, .34, (K, 2)); Hh = r.uniform(.35, 1, K) * bulge
    d = np.sqrt((X[..., None] - C[:, 0]) ** 2 + (Y[..., None] - C[:, 1]) ** 2); k = d.argmin(-1); Z = Hh[k] + ((X - C[k, 0]) * Gx[k, 0] + (Y - C[k, 1]) * Gx[k, 1]); e = np.minimum(np.minimum(X - margin, L - margin - X), np.minimum(Y - margin, H - margin - Y)); Z = np.clip(Z, .004, bulge * 1.35) * np.clip(e / .05, 0, 1) ** .55 + r.normal(0, .0022, Z.shape) * (e > 0)
    X = X + r.uniform(-.012, .012, X.shape) * (e > 0); Y = Y + r.uniform(-.012, .012, Y.shape) * (e > 0); q = np.arange((nx + 1) * (ny + 1)).reshape(ny + 1, nx + 1); a, b_, c, d_ = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); P = np.stack([X, Y, Z + .003], -1).reshape(-1, 3)
    I = np.concatenate([np.stack([a, b_, c], 1), np.stack([a, c, d_], 1)]); V = P[I].reshape(-1, 3); n = U_(np.cross(V[1::3] - V[::3], V[2::3] - V[::3])); g.add(V, np.repeat(n, 3, 0), V[:, :2] + g.uvo(mat), np.arange(len(V)).reshape(-1, 3), mat, tint, w, F)


def lettering(g, F, text, h, mat, font='sans', track=.05, z=.0005, tint=None):
    """Flat filled letters on a plane, for small engraved marks. x of F is the reading direction."""
    P, w = glyphs(text, h, font, track)
    for q in P: g.plate(q, 0, z, mat, F=F, bevel=0, sides=False, tint=tint)
    return w


def terrain(x0, y0, x1, y1):
    """The ground as drawn, campus metres: heights and the coordinates of their middles."""
    import os, rasterio
    from rasterio.windows import from_bounds
    with rasterio.open(os.path.expanduser('~/data/world/ground/terrain.tif')) as r:
        w = from_bounds(x0, y0, x1, y1, r.transform).round_offsets().round_lengths(); Z = r.read(1, window=w, boundless=True, fill_value=0).astype(float); t = r.window_transform(w)
    return Z, t.c + (np.arange(Z.shape[1]) + .5) * t.a, t.f + (np.arange(Z.shape[0]) + .5) * t.e


def cover(b, ring, clear=.03, q=97):
    """Plane z = a x + b y + c in the piece's own axes that lies just above the drawn ground inside an outline."""
    import shapely
    W = b.world(arr(ring)); Z, X, Y = terrain(W[:, 0].min() - 1, W[:, 1].min() - 1, W[:, 0].max() + 1, W[:, 1].max() + 1); X, Y = np.meshgrid(X, Y); P = b.local(np.stack([X.ravel(), Y.ravel()], 1)); m = shapely.contains_xy(Polygon_(ring), P[:, 0], P[:, 1]); A = np.c_[P[m], np.ones(m.sum())]; z = Z.ravel()[m] - b.origin[2]; k = np.ones(len(z), bool)
    for _ in range(6): s = np.linalg.lstsq(A[k], z[k], rcond=None)[0]; e = z - A @ s; k = e < np.percentile(e[k], 92)
    e = z - A @ s; s[2] += np.percentile(e, q) + clear; return s, float(e.max() - np.percentile(e, q))


def Polygon_(R):
    from shapely.geometry import Polygon as Pg
    return Pg(arr(R)[:, :2])
