"""Ezra's head, sculpted in its own frame (life-size millimetres: x to his left, y forward, z up, origin between the pupils) and placed by features picked in four photographs.
Shaven upper lip, closed mouth, beard along the jaw and below the lip, hair in one wave falling to his right. refine.py then lays the photographs' form on it.
   ./py ezra_head.py place                    features, misses, scale and turn
   ./py ezra_head.py make ezra_h0.npz [mm]    the sculpture          ./py ezra_head.py join ezra_h0.npz ezra_h1.npz ezra_heade.npz [mm]   sculpture + read form, held to it"""
import sys, os
_a = sys.argv; sys.argv = ['x', 'lib']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ezra_start import *
from headwork_pick import meet
BOXH = ((.00, .60), (-.36, .14), (2.14, 2.98)); W5, W6, W4, W3 = '5498', '2536', '2540', '2535'
PICK = dict(eye_r=[(W5, 'head', 345, 284), (W4, 'head', 430, 304)], eye_l=[(W5, 'head', 437, 284), (W6, 'head', 265, 306)], nose=[(W5, 'head', 393, 352), (W4, 'head', 473, 379), (W6, 'head', 200, 352), (W3, 'head', 163, 380)], mouth=[(W5, 'head', 380, 393), (W4, 'head', 436, 414), (W6, 'head', 222, 405)],
    ear_r=[(W5, 'head', 201, 300), (W4, 'head', 248, 290)], ear_l=[(W6, 'head', 410, 278), (W3, 'head', 370, 287)], top=[(W5, 'head', 350, 84), (W4, 'head', 412, 106), (W6, 'head', 262, 98), (W3, 'head', 196, 104)])
LAND = dict(eye_r=(-29, 1, 0), eye_l=(29, 1, 0), nose=(0, 32, -42), mouth=(0, 15, -73), ear_r=(-83, -92, -8), ear_l=(83, -92, -8), top=(-6, -20, 139)); WT = dict(eye_r=1.5, eye_l=1.5, nose=3, mouth=2, ear_r=.7, ear_l=.7, top=.5)
def place():
    Q = {k: meet(v) for k, v in PICK.items()}; K = list(Q); A, B_, w_ = np.array([LAND[k] for k in K], float), np.array([Q[k] for k in K]), np.array([WT[k] for k in K]); w_ = w_ / w_.sum(); a, b = w_ @ A, w_ @ B_; U, S, Vt = np.linalg.svd(((B_ - b) * w_[:, None]).T @ (A - a)); D = np.diag([1, 1, -np.sign(np.linalg.det(U @ Vt))]); R = U @ D @ Vt                              # x left, y forward, z up is a mirrored frame
    s = (S * np.diag(D)).sum() / (w_ @ ((A - a) ** 2).sum(1)); t = b - s * R @ a
    print('times life', round(s * 1000, 3), 'looks', (R @ [0, 1, 0]).round(3), 'up', (R @ [0, 0, 1]).round(3), 'left over mm', {k: ((s * R @ np.array(LAND[k], float) + t - Q[k]) * 1000).round(0).tolist() for k in K}); return s, R, t
rs = lambda q: (lambda u: u * u * (3 - 2 * u))(q.clamp(0, 1)); smax = lambda p, q, k: -smin(-p, -q, k)
def E_(X, c, r): q = (X - T(c)) / T(r); k = q.norm(dim=-1); g = (q / T(r)).norm(dim=-1).clamp(min=1e-6); return k * (k - 1) / g
def tube(X, P, r, ripple=0., n=5, twist=0.):
    """Tapering lock through points, with strands running along it."""
    P = [T(p) for p in P]; L = len(P) - 1; best = torch.full(X.shape[:-1], 1e4, device=dev); rr = best.clone(); q_ = torch.zeros_like(X); tt = best.clone()
    for i in range(L): d = P[i + 1] - P[i]; t = ((X - P[i]) @ d / (d @ d)).clamp(0, 1); v = X - P[i] - t[..., None] * d; k = v.norm(dim=-1); m = k < best; best = torch.where(m, k, best); u = (i + t) / L; tt = torch.where(m, u, tt); q_ = torch.where(m[..., None], v, q_)
    rad = curve(tt, np.linspace(0, 1, len(r)).tolist(), list(r))
    if ripple: ax = P[-1] - P[0]; ax = ax / ax.norm(); e1 = torch.linalg.cross(ax, T([.3, .2, 1.])); e1 = e1 / e1.norm(); e2 = torch.linalg.cross(ax, e1); th = torch.atan2(q_ @ e1, q_ @ e2); rad = rad + ripple * torch.sin(n * th + twist * tt) * (rad / max(r))
    return best - rad
_k = {}
from scipy.interpolate import PchipInterpolator
def curve(t, K, W):
    q = _k.get((tuple(K), tuple(W)))
    if q is None: q = _k[(tuple(K), tuple(W))] = T(PchipInterpolator(K, W)(np.linspace(0, 1, 257)))
    g = t.clamp(0, 1) * 256; i = g.floor().long().clamp(max=255); return q[i] + (q[i + 1] - q[i]) * (g - i)
from scipy.interpolate import CubicSpline
def smooth_line(P, n=9): P = np.array(P, float); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return CubicSpline(u / u[-1], P)(np.linspace(0, 1, 2 * n))
def local(D, X, P, pad, f, k):
    """Adds a small part only where it is, so hundreds of curls stay cheap."""
    P = np.array(P); m = ((X > T(P.min(0) - pad)) & (X < T(P.max(0) + pad))).all(-1)
    if m.any(): D[m] = smin(D[m], f(X[m]), k)
    return D
def ear(X, sg):
    c = T((sg * 77., -96., -5.)); e, b = ear_(c + (X - c) / .76, sg); return e * .76, b * .76
def ear_(X, sg):
    """Big ear standing off the head: helix rolled over, bowl, lobe."""
    c, v = T((sg * 77., -96., -5.)), np.array([0, -.17, .985]); v /= np.linalg.norm(v); o = np.array([sg * .50, -.87, 0]); o -= v * (o @ v); o /= np.linalg.norm(o); n = np.cross(v, o); n *= np.sign(n[1]); q = X - c; p, z, m = q @ T(o), q @ T(v), q @ T(n); h, wd = 29., 17.; r = z / h; ww = wd * (1 + .16 * r) * torch.where(p > 0, 1., 1.1); rho = ((p / ww) ** 2 + r ** 2).clamp(min=1e-6).sqrt(); e = (rho - 1) * wd * 1.1; m = m + .10 * p * p / wd; plate = torch.maximum(e, m.abs() - 3.6); rim = ((e + 3.2) ** 2 + (m - 2.4) ** 2).sqrt() - 4.1; rim = torch.where((p > -10) | (r > .35), rim, torch.full_like(rim, 30.)); bw = (((p + 4) / 9.) ** 2 + ((z + 4) / 12) ** 2).clamp(min=1e-6).sqrt(); anti = ((bw - 1.25).abs() * 11 - 0).pow(2).add((m - 2.2) ** 2).sqrt() - 3.0; anti = torch.where((p > -4) & (e < -5), anti, torch.full_like(anti, 30.)); lobe = (((p + 5) / 9) ** 2 + ((z + 26) / 9) ** 2 + (m / 5) ** 2).clamp(min=1e-6).sqrt() * 5 - 5; d = smin(smin(smin(plate, rim, 2.), anti, 2.), lobe, 4.); tr = E_(torch.stack([p, z, m], -1), (-15, -5, 3), (5, 8, 5)); return smin(d, tr, 3.), smax(E_(torch.stack([p, z, m], -1), (-5, -4, 4.5), (7.5, 9.5, 5)), -m - 3, 1.)
def bone(X):
    """Skull, narrow long face, jaw."""
    d = E_(X, (0, -84, 40), (75, 93, 90)); d = smin(d, E_(X, (0, -38, 54), (60, 46, 56)), 26.); d = smin(d, E_(X, (0, -46, -30), (57, 49, 66)), 22.); return smin(d, E_(X, (0, -38, -84), (46, 43, 34)), 24.)
def face(X):
    x, y, z = X.unbind(-1); a = x.abs(); M = torch.stack([a, y, z], -1); d = bone(X)
    d = smin(d, E_(M, (41, -25, -27), (20, 18, 14)), 28.); d = smin(d, E_(M, (50, -50, -22), (13, 26, 11)), 30.)                             # cheekbone, running back to the ear
    d = smax(d, -E_(M, (74, 4, -58), (27, 26, 22)), 36.); d = smax(d, -E_(M, (78, -18, 34), (15, 28, 28)), 24.)                             # hollow cheek and temple
    d = smin(d, mn(cap(M, (10, 3., 11), (32, 1.5, 13.5), 5.5, 6.), cap(M, (32, 1.5, 13.5), (51, -13, 11.5), 6., 4.5)), 16.)                      # bony brow, straight and low
    d = smax(d, -E_(M, (28.5, 11, -3), (18, 18.5, 11)), 8.)
    ball = ((a - 29) ** 2 + (y + 14.5) ** 2 + (z + 2.) ** 2).sqrt(); u = (a - 29) / 13.5; up_, lo_ = 1.7 * (1 - u * u) - .5 * u - .4, -3.0 * (1 - .8 * u * u); lids = ball - 14.0; slit = torch.maximum(torch.maximum(z + 2. - up_, lo_ - z - 2.), u.abs() * 13.5 - 12.2); iris = torch.hypot(a - 28, z + 1.6); eye = ball - 12.5 + 1.7 * rs((3.4 - iris) / 1.4) + .5 * torch.exp(-((iris - 5.2) / .7) ** 2); d = smin(d, mn(smax(lids, -slit, .8), eye), 2.5); d = smin(d, E_(M, (29, -9, -12.5), (13, 6.5, 4.5)), 9.)
    nose = mn(cap(X, (0, 5, 6), (0, 14, -14), 5.8, 7.), cap(X, (0, 14, -14), (0, 24.5, -38), 7., 8.2)); nose = smin(nose, E_(X, (0, 23.5, -41), (9.8, 10, 8.5)), 5.); nose = smin(nose, E_(M, (12, 12.5, -43), (7.5, 10.5, 8)), 5.); nose = smin(nose, cap(M, (0, 6, -10), (16, 2, -40), 6.5, 8.5), 10.); d = smin(d, nose, 7.); d = smax(d, -E_(M, (7, 16, -50.5), (3.6, 5.5, 4.)), 2.)
    d = smin(d, E_(X, (0, -5, -63), (27, 16.5, 17)), 11.); d = smax(d, -cap(X, (0, 16.5, -51), (0, 14.5, -65), 2., 2.4), 4.)                         # bare upper lip and its groove
    up1 = mn(cap(M, (0, 9.4, -70.4), (13, 7., -71.4), 2.5, 2.3), cap(M, (13, 7., -71.4), (26, -.5, -73.8), 2.3, 1.4)); dn1 = mn(cap(M, (0, 8.0, -77.2), (13, 5.4, -78.2), 3.4, 2.9), cap(M, (13, 5.4, -78.2), (23, -.5, -77.8), 2.9, 1.4)); d = smin(d, mn(up1, dn1), 3.5); line = mn(cap(M, (0, 12.6, -73.4), (13, 9.8, -74.4), 1.1), cap(M, (13, 9.8, -74.4), (27, 1.8, -76.2), 1.1, 1.4)); d = smax(d, -line, 1.6); d = smax(d, -E_(X, (0, 12.5, -87), (18, 5.5, 4.)), 5.)
    d = smin(d, E_(M, (28, -8, -53), (9, 8, 15)), 18.); fold = mn(cap(M, (16.5, 13.5, -42), (25, 7.6, -56), 1.4, 2.), cap(M, (25, 7.6, -56), (32, 0., -74), 2., 1.4)); d = smax(d, -fold, 5.)                                        # deep fold from nose to mouth
    f = .45 * torch.exp(-((z - 38 - .004 * x * x) / 2.) ** 2) + .4 * torch.exp(-((z - 49 - .003 * x * x) / 2.) ** 2) + .3 * torch.exp(-((z - 60) / 2.) ** 2); d = d + f * rs((38 - a) / 16) * (y > -20); return smax(d, -cap(M, (5, 11.5, 7), (5.5, 10.5, 15), .5), 4.)
CURL = LOCK = None
def mass(X):
    """Under the curls: the beard hugs the jaw, runs down the throat, and hangs from the chin in a narrowing tuft that falls back towards the collar."""
    x, y, z = X.unbind(-1); q = torch.stack([x * .68, y, z], -1); d = E_(X, (0, -41, -84), (57, 54, 38)); d = smin(d, E_(torch.stack([x.abs(), y, z], -1), (53, -68, -42), (15, 19, 36)), 14.); d = smin(d, mn(cap(q, (0, -12, -108), (0, -19, -140), 26., 24.), cap(q, (0, -19, -140), (0, -17, -180), 24., 21.), cap(q, (0, -17, -180), (0, -10, -216), 21., 17.), cap(q, (0, -10, -216), (0, 13, -250), 17., 9.)), 16.); d = smin(d, tube(X, [(0, -58, -100), (0, -66, -150)], (46, 40)), 14.); l_ = torch.sin(x * .16 + 1.7 * torch.sin(z * .07)) * torch.sin(z * .15 + 1.4 * torch.sin(x * .09 + y * .06)); return d - 1.9 * l_
def rim(X): x, y, z = X.unbind(-1); return z - (-92 + .84 * (-y - 2).clamp(min=0) + 7 * rs((x.abs() - 22) / 10) + 2.5 * torch.sin(x * .35 + y * .28))                   # above 0: skin
def onto(f, P, k=8):
    """Points moved onto a surface, and its outward direction there."""
    P = T(P)
    for _ in range(k): e = torch.eye(3, device=dev) * .5; g = torch.stack([f(P + e[i]) - f(P - e[i]) for i in range(3)], -1); g = g / g.norm(dim=-1, keepdim=True).clamp(min=1e-6); P = P - g * f(P)[:, None]
    return P.cpu().numpy(), g.cpu().numpy()
def arcs():
    """Locks flowing down the cheek, round the chin and into the tuft: short and thin at the edge, longer and heavier below."""
    global CURL
    if CURL is not None: return CURL
    r = np.random.default_rng(1874); n = 3600; a = r.uniform(-2.1, 2.1, n); z = -24 - 230 * r.uniform(0, 1, n) ** 1.2; P = np.stack([70 * np.sin(a), -48 + 60 * np.cos(a), z], 1); P, N = onto(mass, P); e = rim(T(P)).cpu().numpy(); ok = (e < 1) & (P[:, 1] > -96) & (P[:, 2] > -252) & ~((P[:, 1] < -48) & (P[:, 2] < -112)); P, N, e = P[ok], N[ok], e[ok]; keep = []; g = np.clip(-e / 30, 0, 1); low = np.clip((-96 - P[:, 2]) / 45, 0, 1)
    for i in range(len(P)):
        if all(np.linalg.norm(P[i] - P[j]) > 4.2 + 2.2 * g[i] + 2.4 * low[i] for j in keep): keep.append(i)
    CURL = []
    for i in keep:
        p, m = P[i], N[i]; f = np.array([-.35 * p[0] / 60 * low[i] + r.normal(0, .30), .30 * (1 - low[i]) + r.normal(0, .2), -1.]); f -= m * (f @ m); f /= np.linalg.norm(f); w = np.cross(m, f); sz = r.choice([.7, 1., 1.45], p=[.35, .4, .25]); L_ = (8 + 9 * g[i] + 15 * low[i]) * sz; th = (1.1 + 1.0 * g[i] + 1.3 * low[i]) * (.6 + .4 * sz); q = np.linspace(0, 1, 9); ph = r.uniform(0, 6.3); am = L_ * r.uniform(.10, .22); hook = r.normal(0, .5) * L_ * .4; CURL.append((np.array([p + m * (-.9 + (.2 + 1.5 * g[i]) * np.sin(t * 2.6) + .7 * low[i] * np.sin(t * 5 + ph)) + f * L_ * (t - .35) + w * (am * np.sin(t * 5.2 + ph) + hook * t ** 3) for t in q]), th))
    print('locks of the beard', len(CURL)); return CURL
def beard(X):
    ed = rim(X); thin = rs(-ed / 26); d = smax(mass(X) + 2.6 * (1 - thin) - .8 * thin, ed * .45, 14.)
    for P, th in arcs(): d = local(d, X, P, th + 5, lambda Y, P=P, th=th: tube(Y, P, (th * .5, th * 1.15, th, th * .4), .25 * th, 4, 4.), 4.6)
    return d
def skull(X): return smin(E_(X, (0, -87, 40), (79, 96, 91)), E_(X, (0, -40, 56), (61, 48, 57)), 26.)
def cover(X, full=True):
    """Hair as a mass: nothing at the hairline, soon 25 mm over the forehead, close at sides and back. Returns distance and how much hair there is."""
    x, y, z = X.unbind(-1); a = x.abs(); line = 76 - .0045 * x * x + 3.5 * torch.sin(x * .11 + 1) + 1.6 * torch.sin(x * .31); front = torch.minimum(line - z, y + 45 - .28 * (z - 20) + 4 * torch.sin(z * .13)); low = -(z + 34 + .55 * (y + 95).clamp(min=0) + 26 * rs((-(y + 110)) / 30)); edge = smax(front, low, 8.); amt = rs(-edge / 18); top = rs((z - 78) / 34) * rs((y + 125) / 70) * (1 - .55 * rs((a - 38) / 24)); lump = torch.sin(x * .085 + 1.2 * torch.sin(y * .05)) * torch.sin(y * .07 + .8 * torch.sin(x * .06) + 1); th = 3.4 + (8.5 + 2.5 * lump) * top + 1.2 * lump; return skull(X) - amt * th + (1 - amt) * 3.2, edge
def hair(X):
    """Rough irregular locks laid over that mass: up and back from the forehead, leaning to his right, down and back at the sides."""
    global LOCK
    c, _ = cover(X)
    if LOCK is None:
        r = np.random.default_rng(7); LOCK = []; n = 4200; ph = r.uniform(-np.pi, np.pi, n); el = r.uniform(-.8, 1.55, n); P = np.stack([78 * np.cos(el) * np.cos(ph), -86 + 95 * np.cos(el) * np.sin(ph), 40 + 105 * np.sin(el)], 1); fn = lambda q: cover(q)[0]; P, N = onto(fn, P, 14); e = cover(T(P))[1].cpu().numpy(); ok = (e < -5) & np.isfinite(P).all(1); P, N, e = P[ok], N[ok], e[ok]; keep = []; up = np.clip((P[:, 2] - 70) / 40, 0, 1) * np.clip((P[:, 1] + 135) / 60, 0, 1)
        for i in range(len(P)):
            if all(np.linalg.norm(P[i] - P[j]) > 6.6 + 3.6 * up[i] for j in keep): keep.append(i)
        for i in keep:
            p, m, u = P[i], N[i], up[i]; f = np.array([-.55 * u + r.normal(0, .17), -.95 + r.normal(0, .12), .05 * u - .60 * (1 - u) + r.normal(0, .14)]); f -= m * (f @ m); f /= np.linalg.norm(f); w = np.cross(m, f); sz = r.choice([.7, 1., 1.5], p=[.3, .42, .28]); g = np.clip(-e[i] / 16, .25, 1); L_ = (17 + 15 * u) * sz * (.6 + .4 * g); th = (2.5 + 2.6 * u) * (.55 + .45 * sz) * g; a0 = r.uniform(0, 6.3); am = L_ * r.uniform(.06, .15); q = np.linspace(0, 1, 9); LOCK.append((np.array([p + m * (-1.7 + (1.5 + .9 * u) * np.sin(t * 2.7) * g) + f * L_ * (t - .35) + w * am * np.sin(t * 4.4 + a0) for t in q]), (th * .7, th * 1.05, th, th * .6)))
        print('locks', len(LOCK))
    for n_, (P, r_) in enumerate(LOCK): c = local(c, X, P, max(r_) + 6, lambda Y, P=P, r_=r_, n_=n_: tube(Y, P, r_, .20 * max(r_), 5, 3. + n_ % 3), 7.)
    return c
def head(X):
    """X in life millimetres."""
    f = face(X); b, h = beard(X), hair(X); nk = tube(X, [(0, -78, -40), (0, -80, -110), (0, -92, -190)], (46, 48, 54)); d = smin(f, nk, 14.)
    earz = torch.minimum(((X - T((79., -97., -5.))) / T((14., 17., 24.))).norm(dim=-1), ((X - T((-79., -97., -5.))) / T((14., 17., 24.))).norm(dim=-1)); h = torch.maximum(h, ((1.0 - earz) * 26).clamp(min=-60) - 2) if False else smax(h, (1.0 - earz) * 24, 5.); d = smin(d, h, 6.); d = smin(d, b, 6.)
    for sg in (-1, 1): e, bowl = ear(X, sg); d = smin(d, e, 3.5); d = smax(d, -bowl, 1.5)
    return d
def main():
    s, R, t = place()
    if _a[1] == 'place': return
    mm = float(_a[-1]) / 1000 if _a[-1].replace('.', '').isdigit() else .002; lo, n, ax = grid([b[0] for b in BOXH], [b[1] for b in BOXH], mm); S = np.empty((n[2], n[1], n[0]), 'f4')
    if _a[1] == 'join': h0, h1 = [Grid(T(q['S']), q['org'], float(q['vox'])) for q in map(np.load, _a[2:4])]
    for k in range(0, n[2], 12):
        Z, Y, X_ = torch.meshgrid(ax[2][k:k + 12], ax[1], ax[0], indexing='ij'); X = torch.stack([X_, Y, Z], -1).view(-1, 3); L = (X - T(t)) @ T(R) / s; near = E_(L, (0, -70, -20), (110, 125, 200)) < 60; d = torch.full((len(X),), .05, device=dev)
        if _a[1] == 'make':
            if near.any(): d[near] = head(L[near]) * float(s)
        else:
            a, b = h0(X), h1(X); l = L; skin = rs((l[:, 1] + 58) / 18) * rs((rim(l) + 1) / 5) * rs((78 - l[:, 2]) / 8); eyes_ = rs((21 - torch.hypot(l[:, 0].abs() - 29, (l[:, 2] + 1) * 1.7)) / 7) * (l[:, 1] > -30); lip = rs((9 - (l[:, 2] + 75).abs()) / 5) * (l[:, 0].abs() < 32) * (l[:, 1] > -12); lim = (.0030 + .0060 * skin) * (1 - .8 * eyes_) * (1 - .6 * lip); d = a + torch.minimum(torch.maximum(b - a, -lim), lim)
        S[k:k + 12] = d.view(Z.shape).clamp(-.05, .05).cpu().numpy()
    bad = ~np.isfinite(S); print('invalid', int(bad.sum()), np.argwhere(bad)[:3].tolist(), 'inside share', round(float((S < 0).mean()), 3)); S[bad] = .05
    np.savez(_a[4] if _a[1] == 'join' else _a[2], S=S, org=lo, vox=mm); print('written', S.shape)
if __name__ == '__main__': main()
