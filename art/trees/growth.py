"""Broadleaf growth: a tree grows year by year, buds compete for real sky light, vigour flows from the root to the buds
(Borchert-Honda), shaded branches are shed, and limbs sag under their own weight. After Palubicki et al. 2009, with a physical
sky-light grid instead of the shadow pyramid, and a soft species envelope that the crown grows into. z is up, metres."""
import numpy as np
from numba import njit

@njit(cache=True, fastmath=True)
def sky_light(D, vs, k, dirs, w):
    """D[z,y,x] leaf area density (m2/m3). Returns share of the sky seen by each voxel and the mean light vector."""
    nz, ny, nx = D.shape
    T = np.zeros((nz, ny, nx), np.float32); L = np.zeros((nz, ny, nx, 3), np.float32)
    for m in range(len(dirs)):
        dx, dy, dz = dirs[m]; ox = dx / dz; oy = dy / dz; ds = vs / dz
        prev = np.ones((ny, nx), np.float32); cur = np.ones((ny, nx), np.float32)
        for z in range(nz - 1, -1, -1):
            if z < nz - 1:
                for y in range(ny):
                    fy = y + oy; iy = int(np.floor(fy)); ty = fy - iy
                    for x in range(nx):
                        fx = x + ox; ix = int(np.floor(fx)); tx = fx - ix; s = 0.
                        for a in range(2):
                            for b in range(2):
                                yy = iy + a; xx = ix + b; ww = (ty if a else 1 - ty) * (tx if b else 1 - tx)
                                if yy < 0 or xx < 0 or yy >= ny or xx >= nx: s += ww
                                else: s += ww * prev[yy, xx] * np.exp(-k * D[z + 1, yy, xx] * ds)
                        cur[y, x] = s
            for y in range(ny):
                for x in range(nx):
                    c = cur[y, x] * w[m]; T[z, y, x] += c; L[z, y, x, 0] += c * dx; L[z, y, x, 1] += c * dy; L[z, y, x, 2] += c * dz; prev[y, x] = cur[y, x]
    return T, L

def sky_dirs(rings=((1, 0.), (6, 34.), (9, 60.), (6, 76.))):
    d = []; w = []
    for n, a in rings:
        a = np.radians(a)
        for i in range(n): d.append([np.sin(a) * np.cos(6.28318 * (i + .5 * (n % 2)) / n), np.sin(a) * np.sin(6.28318 * (i + .5 * (n % 2)) / n), np.cos(a)]); w.append(1. / n * {0.: .10}.get(a, np.sin(a)))
    w = np.array(w); return np.array(d), (w / w.sum()).astype(np.float64)

@njit(cache=True, fastmath=True)
def _norm(x, y, z):
    l = 1. / max(np.sqrt(x * x + y * y + z * z), 1e-9); return x * l, y * l, z * l

@njit(cache=True, fastmath=True)
def _perp(dx, dy, dz, rx, ry, rz):
    q = dx * rx + dy * ry + dz * rz; return _norm(rx - q * dx, ry - q * dy, rz - q * dz)

@njit(cache=True, fastmath=True)
def _rot(dx, dy, dz, rx, ry, rz, a):
    c = np.cos(a); s = np.sin(a); cx = dy * rz - dz * ry; cy = dz * rx - dx * rz; cz = dx * ry - dy * rx
    return rx * c + cx * s, ry * c + cy * s, rz * c + cz * s

@njit(cache=True, fastmath=True)
def grow(seed, K, H, R, base, clear, prof, lob, il0, il1, alpha, lam_t, lam_b, lead, a_lo, a_hi, a_tw, opp, dist, w_light, up_t, up_b, up_tw, wob, shed, leafA, fork_h, fork_n, fork_a, fork_s, stems, stem_r, stem_lean, vs, dirs, dw, nmax, dorm, tmin, gap, MAXN):
    np.random.seed(seed)
    P = np.zeros((MAXN, 3), np.float64); D = np.zeros((MAXN, 3), np.float64); Rf = np.zeros((MAXN, 3), np.float64); par = np.full(MAXN, -1, np.int32); mn = np.full(MAXN, -1, np.int32)
    la = np.full(MAXN, -2, np.int32); lb = np.full(MAXN, -2, np.int32); od = np.zeros(MAXN, np.int16); born = np.zeros(MAXN, np.int16); tip = np.zeros(MAXN, np.bool_); dead = np.zeros(MAXN, np.bool_); ln = np.zeros(MAXN, np.float32); ang = np.zeros(MAXN, np.float32)
    N = 0; ext = R * 1.35; nx = int(2 * ext / vs) + 3; nz = int((H * 1.12) / vs) + 3; org = -ext
    for s in range(stems):
        az = 6.28318 * s / stems + np.random.uniform(-.4, .4); o = 0. if stems == 1 else stem_r * np.random.uniform(.7, 1.2); le = 0. if stems == 1 else stem_lean * np.random.uniform(.5, 1.4)
        P[N, 0] = o * np.cos(az); P[N, 1] = o * np.sin(az); D[N] = _norm(le * np.cos(az), le * np.sin(az), 1.); Rf[N] = _perp(D[N, 0], D[N, 1], D[N, 2], np.cos(az), np.sin(az), .01); tip[N] = True; N += 1
    np_ = len(prof); forked = np.zeros(8, np.bool_)
    nk = 12; KX = np.zeros((nk, 4))                 # smooth 3D noise: poorer and richer parts of the crown, so that limbs form separate masses
    for i in range(nk):
        a, b, c = _norm(np.random.normal(), np.random.normal(), np.random.normal() * .8); q = 6.28318 / (R * np.random.uniform(.55, 1.15)); KX[i, 0] = a * q; KX[i, 1] = b * q; KX[i, 2] = c * q; KX[i, 3] = np.random.uniform(0, 6.28)
    def env(x, y, z, g, o):
        h = H * g; b = base * g * .9; t = (z - b) / max(h - b, 1e-3)
        if t > 1.03 or z < 0: return 0.
        q = min(max(t, 0.), 1.) * (np_ - 1); i = min(int(q), np_ - 2); w = prof[i] + (prof[i + 1] - prof[i]) * (q - i); th = np.arctan2(y, x)
        w *= R * g * (1 + lob[0] * np.cos(2 * th + lob[1]) + lob[2] * np.cos(3 * th + lob[3] + 3 * t) + lob[4] * np.cos(5 * th + lob[5] - 4 * t)); w = max(w, .35 * vs + .10 * R * g)
        r = np.sqrt(x * x + y * y) / w; e = min(max((1.06 - r) / .22, 0.), 1.); f = min(max((1.03 - t) / .10, 0.), 1.); 
        if gap > 0 and o > 0:
            v = 0.
            for i in range(nk): v += np.cos(KX[i, 0] * x + KX[i, 1] * y + KX[i, 2] * z + KX[i, 3])
            v = v / 2.45; e *= 1. - gap * min(max((v + .1) / .9, 0.), 1.)
        return e * f * (1. if t > 0 or o == 0 else max(0., 1. + t * 6.))
    for k in range(K):
        g = min(1., ((k + 2.) / (K * .86)) ** .85); il = il0 + (il1 - il0) * min(1., max(0., (k / K - .35) / .55))
        G = np.zeros((nz, nx, nx), np.float32); iv = 1. / vs
        for i in range(N):
            if dead[i] or not (tip[i] or k - born[i] < 2): continue
            x = int((P[i, 0] - org) * iv); y = int((P[i, 1] - org) * iv); z = int(P[i, 2] * iv)
            if 0 <= x < nx and 0 <= y < nx and 0 <= z < nz: G[z, y, x] += leafA * max(ln[i], .12) * iv * iv * iv
        T, L = sky_light(G, vs, .5, dirs, dw)
        def_ = 0
        Q = np.zeros(N, np.float64); Qm = np.zeros(N, np.float64); Ql = np.zeros(N, np.float64); Qa = np.zeros(N, np.float64); sz = np.ones(N, np.float64)
        for i in range(N - 1, -1, -1):
            if dead[i]: continue
            x = min(max(int((P[i, 0] - org) * iv), 0), nx - 1); y = min(max(int((P[i, 1] - org) * iv), 0), nx - 1); z = min(max(int(P[i, 2] * iv), 0), nz - 1)
            q = T[z, y, x] * env(P[i, 0], P[i, 1], P[i, 2], g, od[i])
            if q < tmin: q = 0.
            if tip[i]: Qm[i] += q
            if k - born[i] > dorm:
                if la[i] == -1: la[i] = -2
                if lb[i] == -1: lb[i] = -2
            if la[i] == -1: Ql[i] += q * .8; Qa[i] += q * .8
            if lb[i] == -1: Ql[i] += q * .8
            Q[i] = Qm[i] + Ql[i]
            p = par[i]
            if p >= 0:
                lat = (la[p] == i or lb[p] == i)
                if lat and k - born[i] > 2:
                    zb = P[p, 2]; kill = Q[i] / sz[i] < shed or (od[p] == 0 and zb < clear * min(1., g * 1.12) and k > K * .25) or (od[p] == 0 and zb < clear * .6 * g)
                    if kill:
                        dead[i] = True
                        if la[p] == i: la[p] = -2
                        else: lb[p] = -2
                        continue
                if lat:
                    Ql[p] += Q[i]
                    if la[p] == i: Qa[p] += Q[i]
                else: Qm[p] += Q[i]
                sz[p] += sz[i]
        for i in range(N):
            if par[i] >= 0 and dead[par[i]]: dead[i] = True
        V = np.zeros(N, np.float64); N0 = N; rootQ = 0.
        for i in range(stems): rootQ += Q[i]
        for i in range(stems): V[i] = alpha * Q[i]
        for i in range(N0):
            if dead[i]: continue
            v = V[i]; t = P[i, 2] / H
            if v <= 0: continue
            lam = (lam_t if t < lead * g else .5 * (lam_t + lam_b)) if od[i] == 0 else lam_b
            if od[i] == 0 and fork_n > 0 and P[i, 2] > clear: lam = lam_b - .015
            a = lam * Qm[i]; b = (1 - lam) * Ql[i]; vm = v * a / max(a + b, 1e-9); vl = v - vm
            va = vl * Qa[i] / max(Ql[i], 1e-9); vb = vl - va
            if mn[i] >= 0: V[mn[i]] = vm
            if la[i] >= 0: V[la[i]] = va
            if lb[i] >= 0: V[lb[i]] = vb
            for side in range(3):
                if side == 0:
                    if not tip[i]: continue
                    vv = vm
                elif side == 1:
                    if la[i] != -1: continue
                    vv = va
                else:
                    if lb[i] != -1: continue
                    vv = vb
                n = int(vv)
                if n == 0 and vv > .55 and np.random.random() < vv - .3: n = 1
                if n < 1 or N + nmax + 8 > MAXN: continue
                nn = min(n, nmax if od[i] == 0 or k < K * .6 else max(2, nmax - 2)); l = il * (.75 + .5 * min(vv / nn, 1.5)) * np.random.uniform(.8, 1.2)
                dx, dy, dz = D[i, 0], D[i, 1], D[i, 2]; rx, ry, rz = Rf[i, 0], Rf[i, 1], Rf[i, 2]; o = od[i]
                if side > 0:
                    o = od[i] + 1; sg = 1. if side == 1 else -1.; A = ang[i]; ca = np.cos(A); sa = np.sin(A) * sg
                    dx, dy, dz = _norm(dx * ca + rx * sa, dy * ca + ry * sa, dz * ca + rz * sa)
                    # planar shoots lie flat, the others keep a random roll
                    if dist and o > 1: rx, ry, rz = _perp(dx, dy, dz, -dy, dx, 1e-3)
                    else: rx, ry, rz = _perp(dx, dy, dz, np.random.normal(), np.random.normal(), np.random.normal())
                j = i
                for q in range(nn):
                    x = min(max(int((P[j, 0] - org) * iv), 0), nx - 1); y = min(max(int((P[j, 1] - org) * iv), 0), nx - 1); z = min(max(int(P[j, 2] * iv), 0), nz - 1)
                    lx, ly, lz = _norm(L[z, y, x, 0], L[z, y, x, 1], L[z, y, x, 2]); up = up_t if o == 0 else (up_b if o < 3 else up_tw); wl = 0. if o == 0 else w_light; wo = wob * (.35 if o == 0 else 1.)
                    dx, dy, dz = _norm(dx + wl * lx + wo * np.random.normal(), dy + wl * ly + wo * np.random.normal(), dz + wl * (lz - .55) + up + wo * np.random.normal())
                    m = N; N += 1; P[m, 0] = P[j, 0] + dx * l; P[m, 1] = P[j, 1] + dy * l; P[m, 2] = max(P[j, 2] + dz * l, .12); D[m, 0] = dx; D[m, 1] = dy; D[m, 2] = dz
                    rx, ry, rz = _perp(dx, dy, dz, rx, ry, rz); rx, ry, rz = _rot(dx, dy, dz, rx, ry, rz, 1.5708 if opp else (3.14159 + np.random.normal() * .25 if dist and o > 0 else 2.39996 + np.random.normal() * .3)); Rf[m, 0] = rx; Rf[m, 1] = ry; Rf[m, 2] = rz
                    par[m] = j; od[m] = o; born[m] = k; ln[m] = l; la[m] = -1; lb[m] = -1 if opp else -2
                    th = min(max((P[m, 2] - base) / (H - base), 0.), 1.); ang[m] = (a_lo + (a_hi - a_lo) * th if o == 0 else a_tw) + np.random.normal() * .13
                    if q == 0 and side == 1: la[i] = m
                    elif q == 0 and side == 2: lb[i] = m
                    else:
                        mn[j] = m; tip[j] = False
                    j = m
                tip[j] = True
                # the trunk divides into limb leaders at the fork height
                if o == 0 and fork_n > 0 and P[j, 2] > fork_h:
                    s0 = j
                    while par[s0] >= 0: s0 = par[s0]
                    if not forked[s0]:
                        forked[s0] = True; tip[j] = False; az = np.random.uniform(0, 6.28)
                        fn = fork_n
                        prevj = j
                        for f in range(fn):
                            if f > 0:                # the leader goes on, the limbs leave the trunk one below the other
                                for _ in range(fork_s if f > 1 or fork_s > 1 else 0):
                                    if par[prevj] >= 0 and P[par[prevj], 2] > clear * .9: prevj = par[prevj]
                            ph = az + 2.39996 * f + np.random.normal() * .2; fa = fork_a * (np.random.uniform(.08, .30) if f == 0 else (.62 + .52 * f / max(fn - 1, 1)) * np.random.uniform(.86, 1.14)); m = N; N += 1
                            ex, ey, ez = _norm(np.sin(fa) * np.cos(ph) + D[j, 0] * .5, np.sin(fa) * np.sin(ph) + D[j, 1] * .5, np.cos(fa)); P[m, 0] = P[prevj, 0] + ex * il; P[m, 1] = P[prevj, 1] + ey * il; P[m, 2] = P[prevj, 2] + ez * il
                            D[m, 0] = ex; D[m, 1] = ey; D[m, 2] = ez; Rf[m] = _perp(ex, ey, ez, np.random.normal(), np.random.normal(), np.random.normal()); par[m] = prevj; od[m] = 1; born[m] = k; ln[m] = il; la[m] = -1; lb[m] = -1 if opp else -2; ang[m] = a_tw; tip[m] = True
                            if mn[prevj] == -1: mn[prevj] = m; od[m] = 0 if fork_s > 1 else 1
                            elif la[prevj] < 0: la[prevj] = m
                            elif lb[prevj] < 0: lb[prevj] = m
                            else: dead[m] = True; tip[m] = False
        for i in range(N):
            if par[i] >= 0 and dead[par[i]]: dead[i] = True
    return P[:N], par[:N], od[:N], born[:N], dead[:N], ln[:N]

@njit(cache=True)
def tree_sums(par, w):
    s = w.copy()
    for i in range(len(par) - 1, -1, -1):
        if par[i] >= 0: s[par[i]] += s[i]
    return s

@njit(cache=True)
def pipe(par, r0, e):
    a = np.zeros(len(par))
    for i in range(len(par) - 1, -1, -1):
        if a[i] == 0: a[i] = r0 ** e
        if par[i] >= 0: a[par[i]] += a[i]
    return a ** (1. / e)

@njit(cache=True, fastmath=True)
def sag(P, par, rad, leaf, amount, limit, up):
    """Bends every segment by its real bending moment: wood of 900 kg/m3, E = 8 GPa, leaves of `leaf` kg per tip. amount 1 = all of the elastic sag."""
    N = len(par); m = np.zeros(N); c = np.zeros((N, 3)); kids = np.zeros(N, np.int32); V = np.zeros((N, 3)); l = np.zeros(N)
    for i in range(N):
        if par[i] >= 0: V[i] = P[i] - P[par[i]]; l[i] = np.sqrt((V[i] ** 2).sum()); kids[par[i]] += 1
    for i in range(N - 1, -1, -1):
        w = 900 * 3.1416 * rad[i] ** 2 * l[i] + (leaf if kids[i] == 0 else 0.); m[i] += w; c[i] += w * P[i]
        if par[i] >= 0: m[par[i]] += m[i]; c[par[i]] += c[i]
    th = np.zeros((N, 3)); Q = P.copy(); lim = np.zeros(N)
    for i in range(N):
        p = par[i]
        if p < 0: continue
        cx = c[i, 0] / m[i] - P[p, 0]; cy = c[i, 1] / m[i] - P[p, 1]; M = m[i] * 9.81; I = 8e9 * 3.1416 * rad[i] ** 4 / 4; f = amount * M * l[i] / I
        # rotation axis = arm x down, carried on to all children
        ax = -cy * f; ay = cx * f; a = np.sqrt(ax * ax + ay * ay)
        if a > .22: ax *= .22 / a; ay *= .22 / a
        th[i, 0] = th[p, 0] + ax; th[i, 1] = th[p, 1] + ay; a = np.sqrt(th[i, 0] ** 2 + th[i, 1] ** 2)
        if a > limit: th[i, 0] *= limit / a; th[i, 1] *= limit / a; a = limit
        v0, v1, v2 = V[i, 0], V[i, 1], V[i, 2]
        if a > 1e-5:
            kx = th[i, 0] / a; ky = th[i, 1] / a; s = np.sin(a); co = np.cos(a); d = (kx * v0 + ky * v1) * (1 - co)
            v0, v1, v2 = v0 * co + ky * v2 * s + kx * d, v1 * co - kx * v2 * s + ky * d, v2 * co + (kx * v1 - ky * v0) * s
        Q[i, 0] = Q[p, 0] + v0; Q[i, 1] = Q[p, 1] + v1; Q[i, 2] = Q[p, 2] + v2
    return Q
