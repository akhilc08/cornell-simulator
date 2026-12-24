"""Second UV set for a finished building: charts, their texel size, packing, and what lies under every texel.

Big surfaces: the kit's first UV set already unrolls them in metres (walls, mouldings along their run, columns round their axis), so a chart is a
connected piece of that. Everything small (single stones, sills, frames, letters): all faces that look the same way are drawn together as an elevation,
in layers where they stand behind each other, so that a wall of a thousand modelled stones is one picture and not a thousand charts with margins.
The outermost vertices of a chart lie on texel centres, so a bar one centimetre wide costs one row of texels. Charts wider than a few texels get a gutter."""
import math, os, time
import numpy as np
import numba as nb


@nb.njit(cache=True)
def _find(p, i):
    while p[i] != i: p[i] = p[p[i]]; i = p[i]
    return i


@nb.njit(cache=True)
def _cluster(n, a, S, E, order, cone):
    """Merge faces over shared edges, flattest first, as long as the merged cone stays narrow. S: area-weighted normal sums."""
    p = np.arange(n); ang = np.zeros(n)
    for k in order:
        i, j = _find(p, E[k, 0]), _find(p, E[k, 1])
        if i == j: continue
        m = S[i] + S[j]; L = math.sqrt(m @ m)
        if L < 1e-14: p[j] = i; continue
        m = m / L; w = 0.
        for q in (i, j):
            l = math.sqrt(S[q] @ S[q])
            if l > 1e-14: w = max(w, ang[q] + math.acos(min(1., max(-1., (S[q] @ m) / l))))
        if w > cone: continue
        if a[i] < a[j]: i, j = j, i
        p[j] = i; S[i] = S[i] + S[j]; a[i] += a[j]; ang[i] = w
    for i in range(n): p[i] = _find(p, i)
    return p


def faces(P, I):
    g = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); A = np.linalg.norm(g, axis=1); return g / np.maximum(A, 1e-12)[:, None], A / 2


def weld(key):
    """One number per distinct row of integers."""
    h = np.zeros(len(key), np.uint64)
    with np.errstate(over='ignore'):
        for k in key.astype(np.int64).astype(np.uint64).T: h = (h ^ k) * np.uint64(0x9E3779B97F4A7C15); h ^= h >> np.uint64(29)
    return np.unique(h, return_inverse=True)[1].ravel()


def pairs(key, I):
    """Faces that share an edge, by welded vertex key."""
    J = weld(key)[I]; n = len(I); f = np.tile(np.arange(n), 3); e = np.sort(np.concatenate([J[:, [0, 1]], J[:, [1, 2]], J[:, [2, 0]]]), axis=1); q = e[:, 0] != e[:, 1]; e, f = e[q], f[q]
    o = np.argsort(e[:, 0] * (e.max() + 1) + e[:, 1], kind='stable'); e, f = e[o], f[o]; return np.concatenate([np.stack([f[:-k][s], f[k:][s]], 1) for k in (1, 2, 3) for s in [(e[:-k] == e[k:]).all(1)]])


def renumber(c): _, c = np.unique(c, return_inverse=True); return c.ravel()


@nb.njit(cache=True)
def _layers(T, Z, order, W, H, most, tol):
    """Draw faces into layers of an elevation, nearest first. T: corners in cells, Z: their depth in metres. A face joins a layer where nothing else lies in front of or behind it;
    small ones may share cells with a neighbour in about the same plane. Returns layer per face (-1: none) and one of its cells."""
    n = len(T); out = np.full(n, -1, np.int64); cell = np.zeros(n, np.int64); D = np.full((most, H, W), np.nan, np.float32)
    for i in order:
        ax, ay, bx, by, cx, cy = T[i, 0, 0], T[i, 0, 1], T[i, 1, 0], T[i, 1, 1], T[i, 2, 0], T[i, 2, 1]; det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay); mx, my = (ax + bx + cx) / 3, (ay + by + cy) / 3; ci, cj = min(W - 1, max(0, int(mx))), min(H - 1, max(0, int(my))); mz = (Z[i, 0] + Z[i, 1] + Z[i, 2]) / 3
        x0, x1 = max(0, int(math.ceil(min(ax, bx, cx) - .5))), min(W - 1, int(math.floor(max(ax, bx, cx) - .5))); y0, y1 = max(0, int(math.ceil(min(ay, by, cy) - .5))), min(H - 1, int(math.floor(max(ay, by, cy) - .5)))
        for L in range(most):
            full = 0; same = 0; clash = 0
            if abs(det) > 1e-9:
                for y in range(y0, y1 + 1):
                    for x in range(x0, x1 + 1):
                        v = ((x + .5 - ax) * (cy - ay) - (cx - ax) * (y + .5 - ay)) / det; w = ((bx - ax) * (y + .5 - ay) - (x + .5 - ax) * (by - ay)) / det
                        if v < 0 or w < 0 or v + w > 1: continue
                        full += 1; z = Z[i, 0] * (1 - v - w) + Z[i, 1] * v + Z[i, 2] * w; o = D[L, y, x]
                        if not np.isnan(o):
                            if abs(o - z) > tol: clash += 1
                            else: same += 1
                    if clash: break
            if full == 0:
                o = D[L, cj, ci]
                if not np.isnan(o) and abs(o - mz) > tol: clash = 1
            if clash or same > .34 * full: continue
            out[i] = L; cell[i] = cj * W + ci
            if full == 0: D[L, cj, ci] = mz if np.isnan(D[L, cj, ci]) else D[L, cj, ci]
            else:
                for y in range(y0, y1 + 1):
                    for x in range(x0, x1 + 1):
                        v = ((x + .5 - ax) * (cy - ay) - (cx - ax) * (y + .5 - ay)) / det; w = ((bx - ax) * (y + .5 - ay) - (x + .5 - ax) * (by - ay)) / det
                        if v < 0 or w < 0 or v + w > 1: continue
                        if np.isnan(D[L, y, x]): D[L, y, x] = Z[i, 0] * (1 - v - w) + Z[i, 1] * v + Z[i, 2] * w
                        cell[i] = y * W + x
            break
    return out, cell, D


@nb.njit(cache=True)
def _skyline(w, h, W):
    """Bottom-left packing. Returns x, y per box and the height used."""
    n = len(w); X = np.zeros(n, np.int64); Y = np.zeros(n, np.int64); cap = W + 2; sx = np.zeros(cap, np.int64); sy = np.zeros(cap, np.int64); sw = np.zeros(cap, np.int64); m = 1; sw[0] = W; top = 0
    for i in range(n):
        best = 1 << 60; bx = by = bk = -1; bw = 1 << 60
        for k in range(m):
            if sx[k] + w[i] > W: break
            y = 0; r = w[i]; q = k
            while r > 0: y = max(y, sy[q]); r -= sw[q]; q += 1
            if y + h[i] < best or (y + h[i] == best and sw[k] < bw): best = y + h[i]; bx, by, bk, bw = sx[k], y, k, sw[k]
        X[i], Y[i] = bx, by; top = max(top, by + h[i])
        for q in range(m, bk, -1): sx[q], sy[q], sw[q] = sx[q - 1], sy[q - 1], sw[q - 1]
        sx[bk], sy[bk], sw[bk] = bx, by + h[i], w[i]; m += 1; q = bk + 1
        while q < m:
            over = sx[q - 1] + sw[q - 1] - sx[q]
            if over <= 0: break
            if over < sw[q]: sx[q] += over; sw[q] -= over; break
            for r in range(q, m - 1): sx[r], sy[r], sw[r] = sx[r + 1], sy[r + 1], sw[r + 1]
            m -= 1
        q = 0
        while q < m - 1:
            if sy[q] == sy[q + 1]:
                sw[q] += sw[q + 1]
                for r in range(q + 1, m - 1): sx[r], sy[r], sw[r] = sx[r + 1], sy[r + 1], sw[r + 1]
                m -= 1
            else: q += 1
    return X, Y, top


@nb.njit(cache=True)
def _free(occ, most, side, least):
    """The biggest empty rectangles of a sheet, one after the other (each is marked as used). Rows of x, y, w, h."""
    H, W = occ.shape; out = np.zeros((most, 4), np.int64); n = 0; up = np.zeros((H, W), np.int32)
    for i in range(W):
        for j in range(H): up[j, i] = 0 if occ[j, i] else (up[j - 1, i] + 1 if j else 1)
    best = np.zeros((H, 4), np.int64); stack = np.zeros(W + 1, np.int64); dirty = np.ones(H, np.bool_)
    while n < most:
        for j in range(H):
            if not dirty[j]: continue
            dirty[j] = False; m = 0; ba = 0; best[j] = 0
            for i in range(W + 1):
                h = up[j, i] if i < W else 0
                while m and up[j, stack[m - 1]] >= h:
                    m -= 1; t = up[j, stack[m]]; l = stack[m - 1] + 1 if m else 0; w = i - l
                    if t >= side and w >= side and t * w > ba: ba = t * w; best[j, 0], best[j, 1], best[j, 2], best[j, 3] = l, j - t + 1, w, t
                stack[m] = i; m += 1
        k = -1; ba = least
        for j in range(H):
            a = best[j, 2] * best[j, 3]
            if a > ba: ba = a; k = j
        if k < 0: break
        x, y, w, h = best[k]; out[n] = best[k]; n += 1
        for i in range(x, x + w):
            for j in range(y, y + h): up[j, i] = 0
            j = y + h
            while j < H and up[j, i] > 0: up[j, i] = min(up[j, i], up[j - 1, i] + 1); dirty[j] = True; j += 1
        for j in range(y, y + h): dirty[j] = True
        for j in range(H):   # rows whose best one was cut
            if best[j, 2] and best[j, 0] < x + w and best[j, 0] + best[j, 2] > x and best[j, 1] < y + h and best[j, 1] + best[j, 3] > y: dirty[j] = True
    return out[:n]


@nb.njit(cache=True)
def _closest(px, py, T):
    """Nearest point of a triangle in the plane: squared distance and barycentrics."""
    ax, ay, bx, by, cx, cy = T; d00 = (bx - ax) ** 2 + (by - ay) ** 2; d01 = (bx - ax) * (cx - ax) + (by - ay) * (cy - ay); d11 = (cx - ax) ** 2 + (cy - ay) ** 2; d20 = (px - ax) * (bx - ax) + (py - ay) * (by - ay); d21 = (px - ax) * (cx - ax) + (py - ay) * (cy - ay); D = d00 * d11 - d01 * d01
    if D > 1e-12:
        v = (d11 * d20 - d01 * d21) / D; w = (d00 * d21 - d01 * d20) / D
        if v >= 0 and w >= 0 and v + w <= 1: return 0., 1 - v - w, v, w
    best = 1e30; r = (1e30, 1., 0., 0.); X = ((ax, ay, bx, by), (bx, by, cx, cy), (cx, cy, ax, ay))
    for k in range(3):
        x0, y0, x1, y1 = X[k]; ex, ey = x1 - x0, y1 - y0; l = ex * ex + ey * ey; t = min(1., max(0., ((px - x0) * ex + (py - y0) * ey) / l)) if l > 1e-14 else 0.; qx, qy = x0 + t * ex - px, y0 + t * ey - py; d = qx * qx + qy * qy
        if d < best: best = d; r = (d, 1 - t, t, 0.) if k == 0 else (d, 0., 1 - t, t) if k == 1 else (d, t, 0., 1 - t)
    return r


@nb.njit(cache=True, parallel=True)
def _raster(UV, first, faces_, X, Y, W_, H_, W, H, reach):
    """For every texel of every chart: the nearest face of that chart and the nearest point on it. dist (squared, texels) > 0 outside the faces. twice: texels under more than one face."""
    tri = np.full((H, W), -1, np.int32); bar = np.zeros((H, W, 2), np.float32); dist = np.full((H, W), 1e9, np.float32); twice = np.zeros(len(X), np.int64)
    for c in nb.prange(len(X)):
        for k in range(first[c], first[c + 1]):
            f = faces_[k]; t = UV[f]; T = (t[0, 0], t[0, 1], t[1, 0], t[1, 1], t[2, 0], t[2, 1])
            x0 = max(X[c], int(math.floor(min(T[0], T[2], T[4]) - .5 - reach))); x1 = min(X[c] + W_[c] - 1, int(math.ceil(max(T[0], T[2], T[4]) - .5 + reach))); y0 = max(Y[c], int(math.floor(min(T[1], T[3], T[5]) - .5 - reach))); y1 = min(Y[c] + H_[c] - 1, int(math.ceil(max(T[1], T[3], T[5]) - .5 + reach)))
            for j in range(y0, y1 + 1):
                for i in range(x0, x1 + 1):
                    d, a, b, e = _closest(i + .5, j + .5, T)
                    if d == 0. and dist[j, i] == 0. and min(a, b, e) > .02: twice[c] += 1
                    if d < dist[j, i]: dist[j, i] = d; tri[j, i] = f; bar[j, i, 0] = b; bar[j, i, 1] = e
    return tri, bar, dist, twice


@nb.njit(cache=True, parallel=True)
def _cut(B, first, faces_, d, gain, least, act):
    """Best straight cut of every chart between its faces: 1 for faces on the far side, 0 when cutting saves too little. B: face boxes x0 y0 x1 y1."""
    side = np.zeros(len(B), np.int64)
    for c in nb.prange(len(first) - 1):
        n = first[c + 1] - first[c]
        if n < 2 or not act[c]: continue
        f = faces_[first[c]:first[c + 1]]; b = B[f]; X0, Y0, X1, Y1 = b[:, 0].min(), b[:, 1].min(), b[:, 2].max(), b[:, 3].max(); m = d[c] * 3; full = (X1 - X0 + m) * (Y1 - Y0 + m); best = full; ba = -1; bt = 0.
        for ax in range(2):
            o = np.argsort(b[:, ax] + b[:, ax + 2]); L = np.empty(n); a0 = a1 = 1e18; a2 = a3 = -1e18
            for i in range(n): q = b[o[i]]; a0, a1, a2, a3 = min(a0, q[0]), min(a1, q[1]), max(a2, q[2]), max(a3, q[3]); L[i] = (a2 - a0 + m) * (a3 - a1 + m)
            a0 = a1 = 1e18; a2 = a3 = -1e18
            for i in range(n - 1, 0, -1):
                q = b[o[i]]; a0, a1, a2, a3 = min(a0, q[0]), min(a1, q[1]), max(a2, q[2]), max(a3, q[3]); t = L[i - 1] + (a2 - a0 + m) * (a3 - a1 + m); u, v = b[o[i - 1]], b[o[i]]
                if t < best and v[ax] + v[ax + 2] > u[ax] + u[ax + 2] + 1e-6: best = t; ba = ax; bt = v[ax] + v[ax + 2]
        if ba >= 0 and full - best > max(gain * full, least * d[c] * d[c]):
            for i in range(n):
                if b[i, ba] + b[i, ba + 2] >= bt: side[f[i]] = 1
    return side


@nb.njit(cache=True, parallel=True)
def _pick(tri, bar, dist, W, H, K, seed):
    """K places on the surface inside every texel, from a raster three times as fine. Returns count, face, barycentrics per texel."""
    n = np.zeros(W * H, np.int32); f = np.full((W * H, K), -1, np.int32); b = np.zeros((W * H, K, 2), np.float32)
    for j in nb.prange(H):
        cy = np.zeros(9, np.int64); cx = np.zeros(9, np.int64); r = (j * 7919 + seed) % 2147483647
        for i in range(W):
            m = 0
            for y in range(3 * j, 3 * j + 3):
                for x in range(3 * i, 3 * i + 3):
                    if tri[y, x] >= 0 and dist[y, x] < .3: cy[m] = y; cx[m] = x; m += 1
            if not m: continue
            q = j * W + i; n[q] = m; r = (r * 48271 + i) % 2147483647; o = r % m
            for k in range(K): c = (o + k * m // K) % m if m >= K else (o + k) % m; f[q, k] = tri[cy[c], cx[c]]; b[q, k, 0] = bar[cy[c], cx[c], 0]; b[q, k, 1] = bar[cy[c], cx[c], 1]
    return n, f, b


def min_rect(Q):
    """Angle that makes the bounding box of 2-D points smallest, and that area."""
    from scipy.spatial import ConvexHull
    try: h = Q[ConvexHull(Q).vertices]
    except Exception: d = Q - Q.mean(0); i = np.argmax((d * d).sum(1)); return math.atan2(d[i, 1], d[i, 0]), 0.
    e = np.roll(h, -1, 0) - h; a = np.unique(np.round(np.arctan2(e[:, 1], e[:, 0]) % (math.pi / 2), 4)); c, s = np.cos(a), np.sin(a); x = np.outer(c, h[:, 0]) + np.outer(s, h[:, 1]); y = -np.outer(s, h[:, 0]) + np.outer(c, h[:, 1]); A = np.ptp(x, 1) * np.ptp(y, 1); i = int(np.argmin(A)); return a[i], A[i]


LOOSE = float(os.environ.get('LOOSE', .25))
T0 = [time.time()]
def lap(what):
    if os.environ.get('LAP'): t = time.time(); print(f'      {t - T0[0]:6.2f}  {what}'); T0[0] = t


class Atlas:
    """After __init__: W, H; uv per face corner in texels; c chart per face; d metres per texel, box x, y, w and gutter g per chart."""

    def __init__(s, pos, P, I, T, texel, budget, width=2048, cone=50, scale=1., group=None):
        """pos: integer positions (for welding), P: metres, T: UV 0 in metres. texel(z, normal) -> metres per texel. budget: texels in all."""
        lap('-'); s.P, s.I = P, I; s.fn, s.A = faces(P, I); s.n0 = len(I); C = P[I].mean(1); s.want = texel(C[:, 2], s.fn) * scale; s.C = C
        # how true is UV 0? stretch of each face in both directions
        t = T[I].astype(float); e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; det = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; a, b = P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]; k = np.where(abs(det) < 1e-12, 1e-12, det)[:, None]; du, dv = (a * e2[:, 1:] - b * e1[:, 1:]) / k, (b * e1[:, :1] - a * e2[:, :1]) / k
        lu, lv = np.linalg.norm(du, axis=1), np.linalg.norm(dv, axis=1); sh = abs((du * dv).sum(1)) / np.maximum(lu * lv, 1e-12); true = (np.minimum(lu, lv) > .62) & (np.maximum(lu, lv) < 1.6) & (sh < .45) | (s.A < 1e-6)
        sg = np.sign(det * 1e6); E = pairs(np.c_[pos, np.round(T * 1000)].astype(np.int64), I); q = true[E[:, 0]] & true[E[:, 1]] & (sg[E[:, 0]] == sg[E[:, 1]]); from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        c = connected_components(coo_matrix((np.ones(q.sum()), (E[q, 0], E[q, 1])), shape=(len(I),) * 2), directed=False)[1]; s.q = t; s.pos = pos; s.cone = cone; s.grp = np.zeros(len(I), int) if group is None else group; s.flat = np.zeros(len(I), bool)
        # big and well filled: keep it. The rest is drawn as elevations
        lap('uv0 pieces'); s.c = renumber(c if group is None else c * (int(group.max()) + 1) + group); s.box(); loose = ~true | (s.area < LOOSE)[s.c]; c, left = s.elevations(s.c, loose); lap('elevations'); s.c = renumber(s.lay_flat(c, left) if left.any() else c); lap(f'{left.sum()} left, laid flat'); s.box(); s.divide(); lap('divide'); s.turn(); lap('turn')
        for _ in range(2):   # a chart that folds over itself in UV 0 is laid out by its planes instead
            s.fit(budget, width); lap('fit'); tw = s.raster(0)[3]; lap('test'); bad = (tw > 3 + .01 * s.w.prod(1)) & ~s.flatc()
            if not bad.any(): break
            s.c = renumber(s.lay_flat(s.c, bad[s.c])); s.box(); s.divide(); s.turn(); lap('repair')
        s.fit(budget, width); lap('fit')

    def elevations(s, c, which):
        """Sort faces by the way they look and draw each lot as one picture. Returns chart numbers and what did not fit."""
        from scipy.ndimage import binary_dilation, label
        f = np.nonzero(which)[0]; fn = s.fn[f]; v = abs(fn[:, 2]) < .5; a = np.arctan2(fn[v, 1], fn[v, 0]) * 4; w = s.A[f][v]; turn = math.atan2((np.sin(a) * w).sum(), (np.cos(a) * w).sum()) / 4 if len(a) else 0.; c = c.copy(); top = c.max() + 1; left = np.zeros(len(which), bool)
        dirs = [(math.cos(turn + k * math.pi / 4), math.sin(turn + k * math.pi / 4), 0.) for k in range(8)] + [(0, 0, 1.), (0, 0, -1.)] + [(math.cos(turn + k * math.pi / 4) * .7071, math.sin(turn + k * math.pi / 4) * .7071, .7071) for k in range(8)]; dirs = np.array(dirs); bias = np.array([1.02, 1., 1.02, 1., 1.02, 1., 1.02, 1., 1.02, 1.02] + [.99] * 8); flat, fm = s.flats(f, fn); cls = np.argmax(fm @ dirs.T * bias, 1); cls = s.majority(f, cls, fn, dirs); band = np.digitize(s.want[f], [.047, .062, .085, .115]); lo_, hi_ = np.full(flat.max() + 1, 99), np.zeros(flat.max() + 1, int); np.minimum.at(lo_, flat, band); np.maximum.at(hi_, flat, band); zf = s.C[f, 2]; z0, z1 = np.full(len(lo_), 1e9), np.full(len(lo_), -1e9); np.minimum.at(z0, flat, zf); np.maximum.at(z1, flat, zf); band = np.where((z1 - z0)[flat] < 1.5, lo_[flat], band); cls = s.whole(flat, cls, s.A[f]); X = s.P[s.I[f]]
        for k in range(len(dirs)):
            n = dirs[k]; u = np.array([-math.sin(turn + (k % 8) * math.pi / 4), math.cos(turn + (k % 8) * math.pi / 4), 0.]) if k not in (8, 9) else np.array([math.cos(turn), math.sin(turn), 0.]); w = np.cross(n, u)
            for g in range(5):
                j = np.nonzero((cls == k) & (band == g))[0]
                if not len(j): continue
                Q = np.stack([X[j] @ u, X[j] @ w], 2); z = X[j] @ n; d = float(np.median(s.want[f[j]])); lo = Q.reshape(-1, 2).min(0); e = np.ceil((Q.reshape(-1, 2).max(0) - lo) / d).astype(int) + 2; most = int(min(12, max(1, 1.2e8 // (e[0] * e[1])))); L, cell, D = _layers((Q - lo) / d + .5, z, np.argsort(-z.max(1), kind='stable'), int(e[0]), int(e[1]), most, .085); s.q[f[j]] = Q; s.flat[f[j]] = True; left[f[j[L < 0]]] = True
                for l in range(L.max() + 1):
                    m = np.nonzero(L == l)[0]
                    if not len(m): continue
                    y, x = cell[m] // int(e[0]), cell[m] % int(e[0]); r = max(int((np.ptp(Q[m], axis=1) / d).max()) + 4, 4); y0, x0 = max(0, y.min() - r), max(0, x.min() - r); B, nb_ = label(binary_dilation(~np.isnan(D[l, y0:y.max() + r, x0:x.max() + r]), np.ones((3, 3), bool), iterations=2), np.ones((3, 3), int)); c[f[j[m]]] = top + B[y - y0, x - x0]; top += nb_ + 1
        return c, left

    def flats(s, f, fn):
        """Flat pieces: faces joined over edges that do not bend. They must not be torn into charts of their own, or a stone face shows a ruler-straight step. Returns piece and its mean normal per face."""
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        E = pairs(s.pos, s.I[f]); k = (fn[E[:, 0]] * fn[E[:, 1]]).sum(1) > .995; g = s.coarse_of(f); k &= g[E[:, 0]] == g[E[:, 1]]; c = connected_components(coo_matrix((np.ones(k.sum()), (E[k, 0], E[k, 1])), shape=(len(f),) * 2), directed=False)[1]; m = np.zeros((c.max() + 1, 3)); np.add.at(m, c, fn * s.A[f][:, None]); m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-12); return c, m[c]

    def coarse_of(s, f): return s.grp[f]

    @staticmethod
    def whole(piece, cls, A):
        """One answer for every flat piece: that of its largest share."""
        K = cls.max() + 1; w = np.bincount(piece * K + cls, A, (piece.max() + 1) * K).reshape(-1, K); return w.argmax(1)[piece]

    def majority(s, f, cls, fn, dirs):
        """A rounded stone, a glazing bar, a chamfered block look one way as a whole. Faces that are not seen edge-on from there, or hardly reach back, stay with the rest. Saves charts and vertices."""
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        E = pairs(s.pos, s.I[f]); c = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(len(f),) * 2), directed=False)[1]; K = len(dirs); w = np.bincount(c * K + cls, s.A[f], (c.max() + 1) * K).reshape(-1, K); lead = w.argmax(1)[c]; n = dirs[lead]; deep = np.ptp((s.P[s.I[f]] * n[:, None]).sum(2), axis=1); return np.where(((fn * n).sum(1) > .3) | (deep < .035), lead, cls)

    def flatc(s): o = np.zeros(s.n, bool); np.logical_or.at(o, s.c, s.flat); return o

    def lay_flat(s, c, which):
        """Cluster these faces by direction and project each cluster on its plane."""
        f = np.nonzero(which)[0]; E = pairs(s.pos, s.I[f]); fn, A = s.fn[f], s.A[f]; d = (fn[E[:, 0]] * fn[E[:, 1]]).sum(1); k = d > math.cos(math.radians(62)); E, d = E[k], d[k]; p = renumber(_cluster(len(f), A.copy(), fn * A[:, None], E, np.argsort(-d, kind='stable'), math.radians(s.cone)))
        n = p.max() + 1; m = np.zeros((n, 3)); np.add.at(m, p, fn * A[:, None]); m[np.linalg.norm(m, axis=1) < 1e-12] = (0, 0, 1); m /= np.linalg.norm(m, axis=1, keepdims=True); up = np.where(abs(m[:, 2:]) < .92, [[0, 0, 1.]], [[0, 1., 0]]); u = np.cross(up, m); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(m, u)
        X = s.P[s.I[f]]; s.q[f] = np.stack([(X * u[p][:, None]).sum(2), (X * v[p][:, None]).sum(2)], 2); s.flat[f] = True; c = c.copy(); c[f] = c.max() + 1 + p; return c

    def box(s):
        s.n = s.c.max() + 1; o = np.argsort(s.c, kind='stable'); s.faces = o; s.first = np.searchsorted(s.c[o], np.arange(s.n + 1)); lo = np.full((s.n, 2), 1e9); hi = -lo; k = np.repeat(s.c, 3); np.minimum.at(lo, k, s.q.reshape(-1, 2)); np.maximum.at(hi, k, s.q.reshape(-1, 2)); s.lo, s.ext = lo, hi - lo; s.d = np.full(s.n, 1e9); np.minimum.at(s.d, s.c, s.want); s.area = np.bincount(s.c, s.A, s.n)

    def divide(s):
        """Cut charts that are tall (each band of storeys gets its own texel size) or mostly empty (rings, frames)."""
        z0 = np.full(s.n, 1e9); z1 = -z0; np.minimum.at(z0, s.c, s.C[:, 2]); np.maximum.at(z1, s.c, s.C[:, 2]); s.c = renumber(np.where((z1 - z0)[s.c] > 4, s.c * 8 + 1 + np.digitize(s.want, [.047, .062, .085]), s.c * 8)); s.box()
        B = np.concatenate([s.q.min(1), s.q.max(1)], 1)
        act = s.ext.prod(1) / s.d ** 2 > 40
        for _ in range(12):
            h = _cut(B, s.first, s.faces, s.d, .07, 30., act); w = s.ext / s.d[:, None]; bare = (s.area < .22 * s.ext.prod(1)) & (w.prod(1) > 900) & (np.bincount(s.c, h, s.n) == 0) & (np.diff(s.first) > 1)
            if bare.any(): ax = np.argmax(s.ext, 1)[s.c]; m = (B[np.arange(len(B)), ax] + B[np.arange(len(B)), ax + 2]) / 2; h |= bare[s.c] & (m > (s.lo + s.ext / 2)[s.c, ax])
            if not h.any(): break
            hot = np.zeros(s.n, bool); np.logical_or.at(hot, s.c, h > 0); old = s.c; s.c = renumber(s.c * 2 + h); s.box(); act = np.zeros(s.n, bool); act[s.c] = hot[old]

    def turn(s):
        """Crooked in its box: turn it if that saves a lot."""
        w = s.ext / s.d[:, None]
        for i in np.nonzero((s.area < .7 * s.ext.prod(1)) & (w.min(1) > 2.5) & (w.prod(1) > 500))[0]:
            f = s.faces[s.first[i]:s.first[i + 1]]; Q = s.q[f].reshape(-1, 2); a, A = min_rect(Q)
            if A < .75 * s.ext[i].prod(): r = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); s.q[f] = s.q[f] @ r
        s.box()

    def size(s, k):
        d = s.d * k; e = s.ext / d[:, None]; w = np.where(e < .4, 1, np.ceil(e - .15) + 1).astype(np.int64); g = np.where(w.min(1) > 40, 2, np.where(w.min(1) > 2, 1, 0)); return w, g

    def place(s, x, y, w, g):
        """Corner positions in texels: the box of a chart spans the centres of its first and last texel."""
        sc = np.where(w > 1, (w - 1) / np.maximum(s.ext, 1e-9), 0); s.x, s.y, s.w, s.g, s.sc = x, y, w, g, sc; o = (np.stack([x, y], 1) + .5)[s.c][:, None]; s.uv = (s.q - s.lo[s.c][:, None]) * sc[s.c][:, None] + o

    def fit(s, budget, width):
        k = s.k if hasattr(s, 'k') else 1.
        for turn in range(9):
            w, g = s.size(k); b = w + 2 * g[:, None]; W = max(width, int(b[:, 0].max() + 3) // 4 * 4); area = b.prod(1); x, y = np.zeros(s.n, np.int64), np.zeros(s.n, np.int64)
            big = area > 1500; rest = np.nonzero(~big)[0]; o = np.nonzero(big)[0]; o = o[np.lexsort((-b[o, 0], -b[o, 1]))]; top = 0
            if len(o): X, Y, top = _skyline(b[o, 0], b[o, 1], W); x[o], y[o] = X + g[o], Y + g[o]
            rest = rest[np.lexsort((-b[rest, 0], -b[rest, 1]))]
            if len(o) and top > 64:   # the small ones go into windows and corners of the big ones first
                s.W, s.H = W, int(top); s.place(x, y, w, g); keep = np.zeros(s.n, bool); keep[o] = True; F = np.concatenate([s.faces[s.first[i]:s.first[i + 1]] for i in o]); fi = np.concatenate([[0], np.cumsum(np.diff(s.first)[o])]); d = _raster(s.uv.astype(np.float64), fi, F, x[o] - g[o], y[o] - g[o], b[o, 0], b[o, 1], W, int(top), 2.)[2]; R = _free(d < 3.2, 700, 5, 120); left = np.ones(len(rest), bool)
                for rx, ry, rw, rh in R:
                    c = rest[left]; fits = np.nonzero((b[c, 0] <= rw) & (b[c, 1] <= rh))[0]
                    if not len(fits): continue
                    cum = np.cumsum(area[c[fits]]); fits = fits[:max(1, np.searchsorted(cum, rw * rh * 1.6))]; X, Y, _ = _skyline(b[c[fits], 0], b[c[fits], 1], int(rw)); q = Y + b[c[fits], 1] <= rh; m = c[fits[q]]; x[m], y[m] = rx + X[q] + g[m], ry + Y[q] + g[m]; left[np.nonzero(left)[0][fits[q]]] = False
                rest = rest[left]
            if len(rest): X, Y, t = _skyline(b[rest, 0], b[rest, 1], W); x[rest], y[rest] = X + g[rest], Y + g[rest] + top; top += t
            H = max(16, (int(top) + 15) // 16 * 16); f = W * H / budget
            if (.93 < f < 1.02) or (f <= 1.02 and k <= 1.) or top <= 64 or turn == 8 and f < 1.05: break
            k = max(1., k * math.sqrt(f) * (1.004 if f > 1 else 1.0))
        s.W, s.H, s.k = W, H, k; s.place(x, y, w, g)

    def front_first(s):
        """Faces of one chart may share a few texels (_layers allows it within a few centimetres). The first one drawn keeps them: let that be the one in front. Before, a big wall
        buried behind a stone could take all texels of a small triangle of that stone, which then showed the blackness of the buried wall with a ruler-straight edge."""
        n = np.stack([np.bincount(s.c, s.fn[:, k] * s.A, minlength=s.n) for k in range(3)], 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); z = np.einsum('ijk,ik->ij', s.P[s.I], n[s.c]).mean(1); s.faces = s.faces[np.lexsort((-z[s.faces], s.c[s.faces]))]

    def raster(s, reach=1.5):
        """tri, barycentrics (b, c), squared distance in texels, overlaps per chart; charts with a gutter are drawn into it as well."""
        s.front_first()
        return _raster(s.uv.astype(np.float64), s.first, s.faces, s.x - s.g, s.y - s.g, s.w[:, 0] + 2 * s.g, s.w[:, 1] + 2 * s.g, s.W, s.H, reach)

    def samples(s, K=4):
        """K points per texel, spread over what the texel covers, so that a thin dark joint weighs as much as it is wide."""
        o = np.stack([s.x, s.y], 1); one = s.w == 1; e = np.maximum(s.ext, 1e-9); uv = np.where(one[s.c][:, None], 3 * o[s.c][:, None] + .3 + 2.4 * (s.q - s.lo[s.c][:, None]) / e[s.c][:, None], 3 * s.uv); t, b, d, _ = _raster(uv.astype(np.float64), s.first, s.faces, 3 * (s.x - s.g), 3 * (s.y - s.g), 3 * (s.w[:, 0] + 2 * s.g), 3 * (s.w[:, 1] + 2 * s.g), 3 * s.W, 3 * s.H, .8); return _pick(t, b, d, s.W, s.H, K, 11)

    def split(s, raw):
        """New vertices where a vertex is used by several charts. raw: attribute arrays. Returns raw, I, uv in 0..1."""
        k = s.I.ravel() * s.n + np.repeat(s.c, 3); u, first, inv = np.unique(k, return_index=True, return_inverse=True); v = s.I.ravel()[first]; return {q: a[v] for q, a in raw.items()}, inv.reshape(-1, 3), s.uv.reshape(-1, 2)[first] / (s.W, s.H)
