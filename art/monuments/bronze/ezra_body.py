"""Ezra's figure as one sculpture: a single long coat from shoulder to hem, vest and trousers in its opening, stump, leaves and cloak as one mass. Forms are lofts through measured outlines
(profile.py: side view 2535, front view 5498); opening, lapels and pocket lines are drawn in the front photograph's picture plane. refine.py then lays the real folds on it.
   ./py ezra_body.py start ezra_b.npz [mm]     big shapes          ./py ezra_body.py final part.npz ... -- ezra_c.npz [mm]"""
import sys, os
_a = sys.argv; sys.argv = ['x', 'lib']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ezra_start import *; import cv2
V = cams('ezra'); C5 = V['5498']; rs = lambda t: (lambda q: q * q * (3 - 2 * q))(t.clamp(0, 1))
def pic(P, soft=2.6, S=8):
    """Polygon drawn in the front photograph (pixels of the enlarged sheet) -> soft mask over its picture plane."""
    m = np.zeros((int(C5[3]) * S, int(C5[2]) * S), 'u1'); q = np.array([[(333 + (u - 1293) / 3.667) * S, (182.5 + v / 3.667) * S] for u, v in P]); cv2.fillPoly(m, [np.round(q).astype(np.int32)], 255); return T(cv2.GaussianBlur(m.astype('f4') / 255, (0, 0), soft * S / 3.667))
def picd(P, S=6):
    """The same polygon as a signed distance in metres on the figure (positive inside)."""
    m = np.zeros((int(C5[3]) * S, int(C5[2]) * S), 'u1'); q = np.array([[(333 + (u - 1293) / 3.667) * S, (182.5 + v / 3.667) * S] for u, v in P]); cv2.fillPoly(m, [np.round(q).astype(np.int32)], 1); k = 1 / (S * 151.); d = cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - m, cv2.DIST_L2, 5); return T(cv2.GaussianBlur((d * k).astype('f4'), (0, 0), 1.5 * S))
def look(M, X): c = X @ T(C5[0]).T + T(C5[1]); g = torch.stack([(c[:, 0] / c[:, 2] * C5[4] + C5[6]) / C5[2] * 2 - 1, (c[:, 1] / c[:, 2] * C5[5] + C5[7]) / C5[3] * 2 - 1], -1)[None, None]; return F.grid_sample(M[None, None], g, align_corners=False, padding_mode='zeros')[0, 0, 0]
OPENP = [(1640, 300), (1655, 500), (1660, 560), (1653, 860), (1645, 1200), (1840, 1200), (1822, 960), (1800, 840), (1752, 690), (1724, 560), (1716, 505), (1738, 300)]; OPEN, OPENS = pic(OPENP), pic(OPENP, 15)
OPEND = picd(OPENP); LAPR = pic([(1636, 285), (1604, 330), (1610, 362), (1572, 352), (1566, 392), (1600, 455), (1655, 535), (1660, 480), (1643, 340)]); LAPL = pic([(1738, 290), (1772, 325), (1778, 360), (1812, 346), (1818, 382), (1784, 440), (1716, 530), (1714, 480), (1736, 350)])
SEAM = pic([(1533, 668), (1650, 662), (1650, 668), (1533, 675)], .8)
ZP = lambda *v: list(zip((.80, 1.10, 1.40, 1.65, 1.88, 2.05, 2.20, 2.34, 2.46), v)); _k = {}
from scipy.interpolate import PchipInterpolator
def curve(t, K, W):
    """Smooth line through given points (no kinks where sections meet)."""
    q = _k.setdefault((tuple(K), tuple(W)), None)
    if q is None: u = np.linspace(0, 1, 257); f = PchipInterpolator(K, W)(np.clip(u, K[0], K[-1])); f = cv2.GaussianBlur(np.pad(f, 30, mode='edge').astype('f4')[None], (0, 0), 7)[0][30:-30]; q = _k[(tuple(K), tuple(W))] = T(f)
    g = t.clamp(0, 1) * 256; i = g.floor().long().clamp(max=255); return q[i] + (q[i + 1] - q[i]) * (g - i)
interp = lambda t, P: curve(t, [p[0] for p in P], [p[1] for p in P]); prof = lambda z, *v: curve((z - .80) / 1.66, [(a_ - .80) / 1.66 for a_, _ in ZP(*v)], v)
def loft(X, off=0., drape=True):
    x, y, z = X.unbind(-1); xf = prof(z, .470, .478, .484, .488, .484, .470, .432, .385, .350); xb = prof(z, -.070, -.060, -.045, -.030, -.060, -.085, -.080, -.034, .050); yr = prof(z, -.405, -.385, -.352, -.322, -.312, -.318, -.345, -.372, -.190); yl = prof(z, .285, .270, .245, .232, .240, .252, .268, .245, -.010); cx, cy, rx, ry = (xf + xb) / 2, (yr + yl) / 2, (xf - xb) / 2, (yl - yr) / 2; q = ((x - cx) / rx).abs() ** 2.35 + ((y - cy) / ry).abs() ** 2.35; r = q.clamp(min=1e-9) ** (1 / 2.35); d = (r - 1) * torch.minimum(rx, ry)
    if drape: an = torch.atan2((y - cy) / ry, (x - cx) / rx); k = rs((1.75 - z) / .8); d = d - k * (.012 * torch.sin(an * 7.0 + .9 + .35 * torch.sin(z * 4)) + .005 * torch.sin(an * 15 + 1.2 * torch.sin(z * 3))) * (1 - .55 * torch.exp(-(an / .8) ** 2))
    return d + off
def smax_(p, q, k): return -smin(-p, -q, k)
def torso(X):
    """Coat shell with its opening, lapels lying flat on it, vest behind."""
    x, y, z = X.unbind(-1); d = loft(X); fr = rs((x - .22) / .08); sd = torch.minimum(look(OPEND, X), (x - .25) * .8); lap = torch.maximum(look(LAPR, X), look(LAPL, X)) * fr * rs((z - 1.80) / .05); seam = look(SEAM, X) * fr; bt = mn(*[((y - yy) ** 2 + (z - zz) ** 2).sqrt() for yy, zz in ((-.200, 1.925), (-.204, 1.755), (-.210, 1.545))]); d = d - .013 * lap + .004 * seam * (lap < .3) - .0065 * (1 - (bt / .0125) ** 2).clamp(min=0).sqrt() * (x > .3)
    shell = smax_(mx(d, -(d + .034), .868 + .010 * torch.sin(y * 9) - z), sd, .006); full = smax_(mx(d + .002, 1.78 - z), sd, .006); vb = mn(*[((y + .068 - .003 * i) ** 2 + (z - 1.965 + .083 * i) ** 2).sqrt() for i in range(6)]); ve = loft(X, .021, False) - .0045 * (1 - (vb / .0095) ** 2).clamp(min=0).sqrt() * (x > .3) - .0025 * torch.exp(-((y + .088) / .004) ** 2) + .003 * torch.sin(z * 42 + 2 * torch.sin(y * 24)) * torch.sin(y * 26 - z * 7); vest = mx(ve, 1.462 + .22 * (y - .02).abs() - z); return mx(mn(shell, full, vest), z - 2.47)
def torsoed(X): return rs((.062 - look(OPEND, X).abs()) / .022) * rs((X[..., 0] - .22) / .08)
def legs(X):
    """Trousers: soft long folds, weight on the left leg, broken once over each boot."""
    x, y, z = X.unbind(-1); o = []
    for P, s_ in ((((.205, -.115, 1.50), (.215, -.150, 1.15), (.205, -.170, .82), (.165, -.172, .56), (.125, -.168, .36), (.110, -.168, .245)), 1), (((.190, .070, 1.50), (.165, .090, 1.15), (.130, .100, .82), (.075, .098, .56), (.020, .092, .36), (.005, .090, .245)), -1)):
        t = ((1.50 - z) / 1.255).clamp(0, 1); K = [(1.50 - p[2]) / 1.255 for p in P]; cx = interp(t, list(zip(K, [p[0] for p in P]))); cy = interp(t, list(zip(K, [p[1] for p in P]))); rx = interp(t, list(zip(K, (.150, .134, .116, .104, .098, .106)))); ry = interp(t, list(zip(K, (.150, .122, .106, .096, .090, .094)))); an = torch.atan2((y - cy) / ry, (x - cx) / rx); r = (((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2).clamp(min=1e-9).sqrt(); f = .0075 * torch.exp(-((an - .15 * s_) / .22) ** 2) * rs((1.3 - z) / .3) + .006 * torch.sin(an * 4 + s_ + 1.8 * z) + .003 * torch.sin(an * 9 - 3 * z)
        for z0, tl, a0, h, w_ in ((.46, .10, .5, .016, .030), (.385, -.12, -.5, .018, .026), (.315, .06, .2, .014, .022)): f = f + h * torch.exp(-((z - z0 - tl * torch.sin(an - a0)) / w_) ** 2) * (.55 + .45 * torch.cos(an - a0)) - .5 * h * torch.exp(-((z - z0 + .035 - tl * torch.sin(an - a0)) / w_) ** 2) * (.55 + .45 * torch.cos(an - a0))
        o.append(mx((r - 1) * torch.minimum(rx, ry) - f, .238 + .045 * torch.exp(-(an / .8) ** 2) - z, z - 1.56))
    return smin(o[0], o[1], .035)
BIG = None
def growth(X):
    """Stump, oak leaves and the cloak over the stele: one mass growing out of the ground."""
    global BIG
    if BIG is None:
        r = np.random.default_rng(1868); BIG = []
        for i in range(74): h = r.uniform(.52, 1.40); a_ = r.uniform(-.9, 2.2); b_ = .075 - .11 * max(h - .7, 0); c = np.array([b_ + .5 * .0, .375, h]); n = np.array([np.cos(a_), np.sin(a_), r.uniform(-.2, .5)]); n /= np.linalg.norm(n); t = np.array([r.normal(0, .7), r.normal(0, .5), -1 + r.normal(0, .8)]); t -= n * (t @ n); t /= np.linalg.norm(t); BIG.append((c + n * [1.05, 1.0, 0] * r.uniform(.118, .150), n, t, r.uniform(.055, .095), r.uniform(.2, .7)))
        for i in range(34): h = r.uniform(.70, 1.33); n = np.array([r.normal(.1, .3), 1., r.uniform(-.1, .4)]); n /= np.linalg.norm(n); t = np.array([r.normal(-.3, .6), 0, -1 + r.normal(0, .8)]); t -= n * (t @ n); t /= np.linalg.norm(t); BIG.append((np.array([.06 - abs(r.normal(0, .11)), .528, h]), n, t, r.uniform(.05, .085), r.uniform(.2, .6)))
    x, y, z = X.unbind(-1); t = ((z - .18) / 1.24).clamp(0, 1); cx = interp(t, [(0, .125), (.12, .120), (.38, .085), (.7, .035), (1, .0)]); rr = interp(t, [(0, .215), (.05, .165), (.15, .135), (.38, .118), (.62, .128), (1, .120)]); an = torch.atan2(y - .365, x - cx); w1 = .016 * torch.sin(an * 5 + 5 * torch.sin(z * 3.1) + 1) + .010 * torch.sin(an * 11 + 9 * z) + .012 * torch.sin(z * 19 + 3 * torch.sin(an * 2)) * torch.sin(an * 3 + 2) + .005 * torch.sin(an * 23 - 17 * z) * torch.sin(z * 47); m = mx(torch.hypot(x - cx, y - .365) - rr - w1, z - 1.44, .175 - z); m = smin(m, cap(X, (.19, .27, .60), (.275, .235, .72), .042, .024), .03); m = smin(m, box(X, -.135, .03, .20, .515, .17, 1.43, .04), .05); L = torch.full_like(x, .05)
    for c, n, t_, l_, cu in BIG:
        q = X - T(c); k = (q.abs() < l_ * 1.4).all(-1)
        if not k.any(): continue
        q = q[k]; u, m_ = q @ T(t_), q @ T(n); v = q @ T(np.cross(n, t_)); ww = (1 - (u / l_) ** 2).clamp(min=0).sqrt() * l_ * .60 * (.76 + .30 * torch.cos(u / l_ * 9.5)); e = torch.maximum(v.abs() - ww, u.abs() - l_); m_ = m_ + (cu * v * v + .5 * cu * u * u) / l_ + .10 * l_ * torch.sin(u / l_ * 3 + 1) + .05 * l_ * torch.cos(v / l_ * 9); vein = .003 * torch.exp(-(v / .0035) ** 2); L[k] = torch.minimum(L[k], smin(-torch.minimum(-e * .7, torch.full_like(e, 1.)), m_.abs() - .006 - vein, .001) if False else torch.maximum(e * .7, m_.abs() - .0065 - vein))
    return smin(m, L, .014)
def drape(X):
    """The cloak: heaped on the stele, falling behind his right leg in big folds, its hem turned over at the bottom."""
    x, y, z = X.unbind(-1); f = .012 * torch.sin(y * 34 + 4 * torch.sin(z * 9) + x * 26) + .007 * torch.sin(y * 71 + 3 * torch.sin(x * 21)); heap = smin(ell(X, (-.195, .325, 1.455), (.125, .165, .105)), ell(X, (-.090, .24, 1.445), (.11, .15, .060)), .05) - f; t = ((1.40 - z) / 1.22).clamp(0, 1); cy = interp(t, [(0, .02), (.15, -.12), (.4, -.225), (.62, -.285), (.82, -.305), (1, -.310)]); cx = interp(t, [(0, -.070), (.4, -.060), (.65, -.040), (1, -.020)]); ry = interp(t, [(0, .17), (.2, .155), (.45, .135), (.66, .138), (.85, .142), (1, .150)]); rx = interp(t, [(0, .055), (.4, .072), (.66, .098), (.9, .108), (1, .115)]); an = torch.atan2((y - cy) / ry, (x - cx) / rx); r = (((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2).clamp(min=1e-9).sqrt(); w_ = an * 2.6 + 1.5 * t + .5; ridge = 1 - 2 * (torch.sin(w_) * .5 + .5) ** 1.6; g = (.25 + .9 * t) * (.024 * ridge + .006 * torch.sin(an * 7 - 4 * t + 1)) + .003 * torch.sin(z * 23 + an * 5) * torch.sin(an * 9 + z * 8); fall = mx((r - 1) * torch.minimum(rx, ry) - g.clamp(-.007, .016), z - 1.42, .172 - z)
    fall = None
    for A_, M_, B_, r0, r1, r2 in (((-.085, -.05, 1.34), (-.065, -.19, .85), (-.040, -.26, .15), .052, .058, .066), ((-.085, -.13, 1.33), (-.060, -.285, .80), (-.015, -.345, .15), .046, .054, .062), ((-.082, -.19, 1.29), (-.050, -.365, .74), (.025, -.425, .15), .034, .046, .052), ((-.092, -.21, 1.27), (-.092, -.395, .72), (-.070, -.440, .15), .030, .040, .048)):
        sw = .010 * torch.sin(z * 8 + 40 * A_[1]); Y = X - torch.stack([sw * .6, sw, 0 * sw], -1); c_ = smin(cap(Y, A_, M_, r0, r1), cap(Y, M_, B_, r1, r2), .02); fall = c_ if fall is None else smin(fall, c_, .022)
    fall = mx(fall - .0025 * torch.sin(y * 95 + 9 * torch.sin(z * 5)) * rs((1.2 - z) / .3), .172 - z)
    return smin(smin(heap, fall, .05), box(X, -.125, -.03, -.28, .27, .17, 1.26, .03), .05)
def sheets(X):
    """Papers over the stump's edge, soft, curling outward at the bottom, in a few layers."""
    x, y, z = X.unbind(-1); s = ((1.49 - z) / .45).clamp(0, 1.1); o = []
    for i in range(6): f = i / 5; xc = .285 + .040 * rs(s / .30) + .035 * s + .060 * (s - .45).clamp(min=0) ** 1.5 * 2.2 * (1 - .75 * f) - .018 * f + .009 * torch.sin(y * 19 + .7 * i + 2 * s) * s; yw = .118 - .012 * f; yc = .305 + .012 * f - .035 * s * s; o.append(mx((x - xc).abs() - .0045, (y - yc).abs() - yw, z - 1.482, 1.050 + .018 * i + .10 * (y - .30) * s + .012 * torch.sin(y * 40 + i * 2) - z) * .8)
    top = box(X, -.06, .292, .19, .425, 1.438, 1.482, .012) - .003 * torch.sin(x * 40 + y * 25); return smin(mn(*o), top, .008)
def arms(X):
    """Sleeve cores only, for the first surface; the measured sleeves replace them."""
    b = None
    for A, Q, r0, r1 in (((.110, -.300, 2.270), (.085, -.490, 1.88), .104, .094), ((.085, -.490, 1.88), (.294, -.588, 1.566), .094, .068), ((.095, .190, 2.265), (.02, .370, 1.86), .104, .092), ((.02, .370, 1.86), (.205, .300, 1.575), .092, .068)): c = cap(X, A, Q, r0, r1); b = c if b is None else smin(b, c, .03)
    return b
def handr(X):
    """His right hand: back of the hand up, four fingers closed over the stick's head and the hat's brim, thumb along the brim."""
    c = np.array([.340, -.606, 1.512]); f = np.array([.80, -.42, -.42]); f /= np.linalg.norm(f); a = np.array([.46, .88, 0.]); a -= f * (a @ f); a /= np.linalg.norm(a); u = np.cross(f, a); u *= np.sign(u[2]); P = lambda i, j, k: tuple(c + a * i + f * j + u * k); d = cap(X, (.272, -.578, 1.600), P(0, -.020, .004), .034, .035); d = smin(d, cap(X, P(-.024, -.006, .006), P(.024, -.006, .006), .027, .025), .02); q = X - T(c)
    for i, (o, l) in enumerate(((-.034, .92), (-.012, 1.0), (.011, .97), (.032, .84))): k1, k2, k3, k4 = P(o * .9, .014, .016), P(o * 1.02, .014 + .036 * l, .008), P(o * 1.0, .018 + .044 * l, -.022), P(o * .95, .004 + .036 * l, -.046 * l); d = smin(d, mn(cap(X, k1, k2, .0155, .0142), cap(X, k2, k3, .0142, .0128), cap(X, k3, k4, .0128, .0108)), .006); d = smin(d, ell(X, k1, (.0165, .0165, .0165)), .006)
    return smin(d, mn(cap(X, P(.030, -.022, -.004), P(.052, .010, -.014), .0175, .0155), cap(X, P(.052, .010, -.014), P(.058, .040, -.024), .0155, .0120)), .010)
NECK = None
def neckline(X):
    """Shirt and coat collar: a folded band round the neck, high behind, running down into the lapels."""
    global NECK
    if NECK is None:
        from scipy.interpolate import CubicSpline; Q = np.array([(.388, -.172, 2.285), (.340, -.200, 2.440), (.272, -.206, 2.515), (.195, -.180, 2.558), (.160, -.114, 2.572), (.195, -.048, 2.558), (.272, -.022, 2.515), (.340, -.028, 2.440), (.388, -.056, 2.285)]); NECK = CubicSpline(np.linspace(0, 1, 9), Q)(np.linspace(0, 1, 61))
    out = NECK - np.array([.25, -.118, 0]); out[:, 2] = 0; out /= np.linalg.norm(out, axis=1, keepdims=True); near = ((X > T([.02, -.34, 2.08])) & (X < T([.50, .10, 2.66]))).all(-1); f = torch.full(X.shape[:-1], .05, device=dev)
    if near.any():
        Y = X[near]; rows = [NECK + out * (.002 + .046 * u ** .9) + np.array([0, 0, .006 * np.sin(u * 3.1) - .115 * u ** 1.15]) for u in np.linspace(0, 1, 23)]; g = torch.full((len(Y),), .05, device=dev)
        for r_ in rows:
            for i in range(60): g = torch.minimum(g, cap(Y, tuple(r_[i]), tuple(r_[i + 1]), .0095))
        f[near] = g
    slope = z_(X) - (2.558 - .70 * (X[..., 0] - .16)); core = smax_(cap(X, (.215, -.114, 2.28), (.248, -.114, 2.60), .100, .080), slope, .010); shirt = cap(X, (.292, -.112, 2.20), (.268, -.112, 2.470), .092, .070) - .0022 * torch.sin(X[..., 1] * 150 + 14 * z_(X)); shirt = smin(shirt, cap(X, (.300, -.170, 2.08), (.280, -.158, 2.40), .078, .062), .02); shirt = smin(shirt, cap(X, (.296, -.158, 2.36), (.268, -.142, 2.485), .070, .064), .015); return smin(smin(f, core, .012), shirt, .010)
def z_(X): return X[..., 2]
def body(X): d = smin(torso(X), arms(X), .022); d = smin(d, ell(X, (.20, -.10, 2.34), (.085, .095, .16)), .04); return mn(smin(d, handl(X), .012), legs(X))
def whole(X): return mn(body(X), growth(X), drape(X), sheets(X))
def main():
    a = _a; mode = a[1]; mm_ = [q for q in a[2:] if q.replace('.', '').isdigit()]; v = float(mm_[0]) / 1000 if mm_ else .004; lo, n, ax = grid(LO, HI, v); S = np.empty((n[2], n[1], n[0]), 'f4'); H = np.load(f'{B}/ezra_heade.npz'); GH = Grid(T(H['S']), H['org'], float(H['vox'])); old = np.load(f'{B}/ezra_up.npz'); GO = Grid(blur(T(old['S']), 2.0), old['org'], float(old['vox'])); GS = [Grid(blur(T(q['S']), 1.7), q['org'], float(q['vox'])) for q in map(np.load, a[2:a.index('--')])] if '--' in a else []; out = a[a.index('--') + 1] if '--' in a else a[2]; print('grid', n, flush=True)
    for k in range(0, n[2], 16):
        Z, Y, Xx = torch.meshgrid(ax[2][k:k + 16], ax[1], ax[0], indexing='ij'); X = torch.stack([Xx, Y, Z], -1).view(-1, 3); x, y, z = X.T; D = smin(body(X), cap(X, (.150, -.15, 2.345), (.105, -.320, 2.285), .078, .092), .05); D = smin(D, neckline(X), .035); D0 = D; R = mn(growth(X), drape(X), sheets(X))
        # measured sleeves, shoulders and collar; the front of the chest stays drawn
        ar = arms(X); side = torch.maximum(rs((-.285 - y) / .05), rs((y - .225) / .04)) * rs((.055 - ar) / .02) * torch.where(y < 0, rs((z - 1.535) / .035), rs((z - 1.60) / .05)); sh = rs((z - 2.14) / .08) * (1 - rs((x - .20) / .06) * rs((2.36 - z) / .04) * rs((y + .27) / .03) * rs((.22 - y) / .03)); w_ = torch.maximum(side, sh) * rs((2.36 - z) / .05); go = GO(X); D = D + torch.minimum(torch.maximum(go - D, -.010 - .006 * rs((2.12 - z) / .06)), .010 + .012 * rs((2.12 - z) / .06)) * w_
        D = torch.minimum(D, R)
        # the read folds as relief on the drawn forms: at most a centimetre, less at edges and hem, hardly on leaves and papers
        rel = torch.zeros_like(D); wr = torch.zeros_like(D)
        for g in GS: e = torch.minimum(X - g.org, g.org + (g.n - 1) * g.vox - X).amin(1); m = rs((e - .012) / .03); rel = rel * (1 - m) + (g(X) - D) * m; wr = torch.maximum(wr, m)
        if GS: own = rs((.028 - (R - D)) / .02); pap = rs((.022 - sheets(X)) / .012); tors = torsoed(X); lapm = torch.maximum(look(LAPR, X), look(LAPL, X)) * rs((x - .22) / .05) * rs((z - 1.80) / .05); ves = torch.maximum(1.2 * lapm, rs(look(OPEND, X) / .02) * rs((x - .22) / .05) * rs((z - 1.44) / .03)).clamp(0, 1.3); lim = .0125 * (1 - .72 * ves) * (1 - .75 * own) * (.25 + .75 * rs(((z - .868).abs() - .012) / .05)) * (1 - tors).clamp(min=0) * (1 - pap); D = D + torch.minimum(torch.maximum(rel, -lim), lim) * wr * rs((2.40 - z) / .06)
        if mode == 'final':
            nr = rs((.022 - D.abs()) / .008); 
            fr = rs((x - .24) / .06); cb = mn(*[((y - yy) ** 2 + (z - zz) ** 2).sqrt() for yy, zz in ((-.200, 1.925), (-.204, 1.755), (-.210, 1.545))]); vb = mn(*[((y + .068 - .003 * i) ** 2 + (z - 1.965 + .083 * i) ** 2).sqrt() for i in range(6)]); D = D - nr * fr * (.0055 * (1 - (cb / .0125) ** 2).clamp(min=0).sqrt() + .004 * (1 - (vb / .0095) ** 2).clamp(min=0).sqrt())
        D = smin(D, GH(X), .004); ft = boots(X); D = smin(D, ft, .008); ht, st = hat(X), stick(X)
        if mode == 'final': D = torch.where((z < 1.5) & (st > 0) & (st < .010), torch.maximum(D, .010 - st), D); bare = ((x < -.128) & (z < 1.236)) | (z < .182); D = torch.where(bare, torch.maximum(D, torch.full_like(D, .02)), D)
        ax_ = T([.555, -.262, -.789]); hc = torch.maximum(cap(X, (.12, -.51, 1.82), (.330, -.605, 1.515), .125, .082), (X - T([.294, -.588, 1.566])) @ ax_); D = torch.where((y < -.43) & (z > 1.0) & (z < 1.62), torch.maximum(D, hc), D); D = smin(D, handr(X), .008); S[k:k + 16] = mn(D, stele(X), base(X), ht, st).view(Z.shape).clamp(-.05 if mode == 'start' else -.03, .05 if mode == 'start' else .03).cpu().numpy()
    S[0] = np.maximum(S[0], .001); np.savez(out, S=S, org=lo, vox=v); print('written', out)
if __name__ == '__main__': main()
