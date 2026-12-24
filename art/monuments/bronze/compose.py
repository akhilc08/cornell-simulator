"""Measured figure + rebuilt base and chair -> one closed surface.  Darkroom, torch:
   ./py compose.py white body.npz out.npz [head.npz ...] [--vox 2.5]
Flat parts are solids bounded by height maps in metres (mouldings by measure, low relief from relief.npz). Where the figure lies on them (sleeve, robe, cushion, shoes) the measured surface stays,
where they are bare the stereo's rough skin is taken off and the clean part shows."""
import sys, os, math, numpy as np, torch, torch.nn.functional as F, cv2
from scipy import ndimage as ndi
a = sys.argv; w, body, out = a[1:4]; extra = [q for q in a[4:] if q.endswith('.npz')]; vox = float(a[a.index('--vox') + 1]) / 1000 if '--vox' in a else .0025; sys.argv = ['x', w, 'a', 'b']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from fit import Grid, T, blur
dev = 'cuda'; B = os.path.expanduser('~/scratch/bronze'); ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); smin = lambda a, b, k: torch.minimum(a, b) - F.relu(k - (a - b).abs()) ** 2 / (4 * k)
class Face:
    """A plane with a height map: u along, v up, heights outward (metres), 1 mm cells."""
    def __init__(s, O, U, W, flip=False):
        s.O = np.array(O, float); U, W = np.array(U) - s.O, np.array(W) - s.O; s.lu, s.lw = np.linalg.norm(U), np.linalg.norm(W); s.eu, s.ew = U / s.lu, W / s.lw; s.en = np.cross(s.eu, s.ew); s.en *= (-1 if flip else 1) / np.linalg.norm(s.en); s.nx, s.ny = int(s.lu * 1000), int(s.lw * 1000); s.u, s.v = np.meshgrid((np.arange(s.nx) + .5) / 1000, (np.arange(s.ny) + .5) / 1000); s.h = np.zeros((s.ny, s.nx), 'f4')
    def box(s, u0, u1, v0, v1, h, soft=.002, op='set'):
        m = np.clip(np.minimum(np.minimum(s.u - u0, u1 - s.u), np.minimum(s.v - v0, v1 - s.v)) / soft + .5, 0, 1); s.h = s.h * (1 - m) + h * m if op == 'set' else s.h + h * m; return m
    def lines(s, along, a0, a1, prof, fixed=None):
        """Moulding: prof = [(position across, height)...] linear between."""
        p = np.array(prof); c, l = (s.v, s.u) if along == 'u' else (s.u, s.v); m = np.clip(np.minimum(l - a0, a1 - l) / .002 + .5, 0, 1) * ((c >= p[0, 0]) & (c <= p[-1, 0])); s.h = s.h * (1 - m) + np.interp(c, p[:, 0], p[:, 1]) * m
    def beads(s, along, a0, a1, c0, r, pitch, h, base):
        c, l = (s.v, s.u) if along == 'u' else (s.u, s.v); n = max(int(round((a1 - a0) / pitch)), 1); q = (l - a0) / (a1 - a0) * n; d = np.hypot((q - np.floor(q) - .5) * (a1 - a0) / n / 1.15, c - c0) / r; m = (l > a0) & (l < a1) & (abs(c - c0) < r * 1.25); s.h = np.where(m, base + h * np.sqrt(np.clip(1 - d * d, 0, 1)), s.h)
    def sample(s, X, big=1.):
        """(signed distance to the height surface, u, v) of points."""
        Y = X - T(s.O); u, v, n = Y @ T(s.eu), Y @ T(s.ew), Y @ T(s.en); g = torch.stack([u / s.lu * 2 - 1, v / s.lw * 2 - 1], -1).view(1, 1, -1, 2); H = F.grid_sample(T(s.h)[None, None], g, align_corners=False, padding_mode='border').view(u.shape); return n - H, u, v, n
    def heights(s, G, hi=.16, lo=-.05, n=106):
        """First crossing of the measured surface coming from outside."""
        v, u = torch.meshgrid(torch.linspace(0, s.lw, s.ny // 4, device=dev), torch.linspace(0, s.lu, s.nx // 4, device=dev), indexing='ij'); P = T(s.O) + u[..., None] * T(s.eu) + v[..., None] * T(s.ew); H = torch.full(u.shape, lo, device=dev); done = torch.zeros_like(H, dtype=torch.bool); 
        for t in np.linspace(hi, lo, n): q = (G(P + T(s.en) * float(t)) < 0) & ~done; H[q] = float(t); done |= q
        return H.cpu().numpy()
def fringe(f, u0, u1, v0, v1, seed, rel=None, depth=.012):
    """Hanging tassels: cords of uneven width, two layers, knotted at the top."""
    r = np.random.default_rng(seed); x = u0; h = np.full(f.h.shape, -.0045, 'f4'); k = 0; top = v1 - .002
    while x < u1:
        wd = r.uniform(.009, .017); bend = r.normal(0, .0022, 4); t = np.clip((f.v - v0) / (v1 - v0), 0, 1); c = x + wd / 2 + bend[0] * np.sin(t * 3 + bend[1] * 900) + bend[2] * (1 - t) * 1.5; ww = wd * (.62 + .10 * np.sin(t * 9 + k)) * (1 - .22 * ss(.86, .95, t) + .2 * ss(.95, .99, t)); d = (f.u - c) / ww; lift = r.uniform(-.004, .0015); cord = np.where(abs(d) < 1, lift + .0075 * np.sqrt(np.clip(1 - d * d, 0, 1)) + .0011 * np.cos(d * 7 + bend[3] * 700 + t * 5), -1); h = np.maximum(h, cord); x += wd * r.uniform(.8, 1.05); k += 1
    m = np.clip(np.minimum(np.minimum(f.u - u0, u1 - f.u), np.minimum(f.v - v0, top - f.v)) / .003 + .5, 0, 1); f.h = f.h * (1 - m) + (h - .004) * m
def opened(S, v, name, r=.011):
    """Threads and spikes thinner than two centimetres go (never on the head)."""
    if 'legs' not in name and 'low' not in name: return S
    I = np.pad(S.cpu().numpy() < 0, 6, mode='edge'); d = ndi.distance_transform_edt(I) * v; k = d > r; o = ndi.distance_transform_edt(~k) * v; q = T((o - r).astype('f4'))[6:-6, 6:-6, 6:-6]; return torch.maximum(S, blur(q, .7) - .0035)
def interp(t, P): P = T(P); i = torch.searchsorted(P[:, 0].contiguous(), t.contiguous().clamp(0, .9999), right=True).clamp(1, len(P) - 1); k = ((t.clamp(0, 1) - P[i - 1, 0]) / (P[i, 0] - P[i - 1, 0])).clamp(0, 1); return P[i - 1, 1] + (P[i, 1] - P[i - 1, 1]) * k
def shoe(X, heel, toe, up, seed=0.):
    """A laced boot of 1865: heel block, thin welted sole, creased vamp. heel, toe: ends of the sole."""
    H, Tt = T(heel), T(toe); L = float((Tt - H).norm()); a_ = (Tt - H) / L; u = T(up); u = u - a_ * (u @ a_); u /= u.norm(); s_ = torch.linalg.cross(a_, u); q = X - H; t = (q @ a_) / L; z = q @ u; y = q @ s_; tc = t.clamp(0, 1); w_ = interp(tc, [(0, .055), (.03, .092), (.12, .118), (.35, .108), (.62, .165), (.78, .158), (.90, .118), (.97, .065), (1, .02)]) * L; top = interp(tc, [(0, .20), (.05, .30), (.14, .40), (.26, .42), (.36, .345), (.46, .265), (.60, .20), (.75, .165), (.88, .135), (.96, .10), (1, .055)]) * L; bot = .035 * L; hh = (top - bot) / 2; c = (top + bot) / 2; crease = .006 * torch.exp(-((tc - .62) / .10) ** 2) * torch.sin(tc * 95) * (z > c); lace = .0035 * torch.exp(-((y / (.028 * L)) ** 2)) * torch.sin(tc * 210).clamp(-.3, 1) * ((tc > .30) & (tc < .56)) * (z > c); w2 = w_ * (1 - .22 * ((z - bot) / (top - bot)).clamp(0, 1) ** 2); r = ((y.abs() / w2) ** 2.4 + ((z - c).abs() / hh) ** 2.4).clamp(min=1e-9) ** (1 / 2.4); over = (t - tc).abs() * L; d = (r - 1) * torch.minimum(w2, hh) + over - crease - lace
    sole = torch.maximum(torch.maximum(y.abs() - w_ - .008, (z - .022 * L).abs() - .020 * L), over); heelb = torch.maximum(torch.maximum(y.abs() - w_ - .004, torch.maximum(z - .04 * L, -z - .055 * L)), torch.maximum(-t * L - .004, (t - .25) * L)); return torch.minimum(smin(d, sole, .004), heelb)
def hanging(D, X):
    """White's free foot: trouser hem, ankle, laced boot with sole and heel, set to points met in two photographs (2 to 8 mm)."""
    Hh, Tt, hf, hl = [np.array(q) for q in ((-.545, -.420, .463), (-.880, -.621, .517), (-.676, -.496, .739), (-.555, -.374, .537))]; d = (Tt - Hh) / np.linalg.norm(Tt - Hh); s_ = np.cross(d, [0, 0, 1.]); s_ /= np.linalg.norm(s_); n = np.cross(hf - hl, s_); n /= np.linalg.norm(n); n *= np.sign(n @ d); up = np.cross(s_, d); up *= np.sign(up[2]); up = up + .10 * s_; up /= np.linalg.norm(up)
    q = X - T(Hh); t = (q @ T(d)) / float(np.linalg.norm(Tt - Hh)); hp = (X - T((hf + hl) / 2)) @ T(n); sg = lambda A, B, r: (lambda e, w: (X - T(A) - e[..., None] * w).norm(dim=-1) - r)(((X - T(A)) @ T(B - A) / float((B - A) @ (B - A))).clamp(0, 1), T(B - A)); carve = torch.maximum(torch.maximum(sg(Hh, Tt, .150), -hp), -(t + .06)); D = torch.maximum(D, -carve); mid = (hf + hl) / 2; a0, a1 = np.array([-.592, -.446, .560]), mid - n * .055; tail = torch.maximum(torch.maximum((X[..., 0] + .545).abs() - .095, (X[..., 1] + .40).abs() - .125), torch.maximum(X[..., 2] - .532, .345 - X[..., 2])); D = torch.maximum(D, -tail); D = torch.maximum(D, -torch.maximum(sg(a0 + n * .06, a1, .066), -hp - .035)); tc = t.clamp(0, 1); Y = X + T(up) * (.026 * 4 * tc * (1 - tc))[..., None]; b = shoe(Y, tuple(Hh), tuple(Tt), tuple(up)); return torch.minimum(D, smin(b, sg(a0, a1, .050), .030))
def poly(x, y, P):
    """Signed distance to a footprint (inside negative)."""
    P = T(P); d = torch.full_like(x, 9.); ins = torch.zeros_like(x, dtype=torch.bool)
    for i in range(len(P)): a_, b_ = P[i - 1], P[i]; e = b_ - a_; t = (((x - a_[0]) * e[0] + (y - a_[1]) * e[1]) / (e @ e)).clamp(0, 1); d = torch.minimum(d, torch.hypot(x - a_[0] - e[0] * t, y - a_[1] - e[1] * t)); ins ^= ((a_[1] > y) != (b_[1] > y)) & (x < (b_[0] - a_[0]) * (y - a_[1]) / (b_[1] - a_[1] + 1e-12) + a_[0])
    return torch.where(ins, -d, d)
FEET = dict(plant=((-.42, -.19, .222), (-.83, -.235, .216), (0, 0, 1)), hang=None)
def white(R):
    N, S, K, L = Face((-.3, .513, .2), (.7, .443, .2), (-.3, .513, 1.35), True), Face((.6, -.438, .2), (-.3, -.503, .2), (.6, -.438, 1.35), True), Face((.605, -.55, .6), (.605, .55, .6), (.715, -.55, 1.85)), Face((.58, -.55, .2), (.58, .55, .2), (.58, -.55, .72)); g = lambda k, amp, s=1.2, lim=.012: np.clip(cv2.GaussianBlur(R[k], (0, 0), s) * amp, -lim, lim)
    for f, k, X in ((N, 'north', lambda u: u), (S, 'south', lambda u: .905 - u)):                                               # X: distance from the front corner line; both sides built the same way
        A = lambda p, q: tuple(sorted((X(p), X(q)))); U = X(f.u); ng = lambda *q: q
        def bx(p, q, v0, v1, h, soft=.002): f.box(*A(p, q), v0, v1, h, soft)
        def ln(p, q, prof): f.lines('u', *A(p, q), prof)
        f.h[:] = 0; bx(.095, .815, .345, .42, -.006); ln(.095, .815, [(.283, -.006), (.285, .002), (.300, .002), (.302, -.003), (.338, -.003), (.340, .003), (.350, .003), (.353, -.006)]); f.beads('u', *A(.10, .81), .320, .0105, .0165, .0075, -.003); ln(.095, .815, [(.412, -.006), (.415, .006), (.421, .008), (.428, .006), (.431, -.002)])
        bx(.10, .81, .431, .895, -.004); f.beads('u', *A(.112, .80), .4445, .0055, .0125, .005, -.004); f.beads('u', *A(.112, .80), .882, .0055, .0125, .005, -.004); [f.beads('v', .452, .876, X(q), .0055, .0125, .005, -.004) for q in (.120, .788)]
        m = f.box(*A(.134, .775), .458, .868, .003, .002); m = f.box(*A(.143, .766), .467, .859, -.009, .004); f.h += m * (g(k, 1.15, 1.6, .011) + .002)
        ln(.095, .815, [(.893, -.004), (.896, .005), (.905, .007), (.912, .002), (.918, .002), (.921, -.004)]); bx(.10, .81, .922, .985, -.006, .003); f.h += np.clip(np.minimum(np.minimum(U - .1, .81 - U), np.minimum(f.v - .925, .98 - f.v)) / .004, 0, 1) * g(k, .8, 1.6, .005); ln(.095, .815, [(.985, -.004), (.988, .006), (1.01, .008), (1.02, .004), (1.15, .004)])
        fringe(f, *A(.10, .86), .004, .283, 7 if k == 'north' else 8); c = .815 + .055 * ss(.27, 0, f.v) ** 1.5; m = np.clip((U - c) / .002 + .5, 0, 1); f.h = f.h * (1 - m) + (.004 + .004 * np.clip(1 - abs(U - c - .008) / .006, 0, 1) - .003 * (abs(U - c - .03) < .004)) * m                   # back leg, swept out at the foot
        m = np.clip((.097 - U) / .002 + .5, 0, 1); ring = sum(np.exp(-((f.v - q) / .0045) ** 2) for q in (.085, .19, .208, .44, .58, .598)); f.h = f.h * (1 - m) + (.006 + .006 * np.clip(ring, 0, 1) + .003 * ss(.02, 0, abs(f.v - .045)) - .003 * ((abs(U - .072) < .012) & (f.v > .22) & (f.v < .56) & (abs(f.v - .43) > .03))) * m                                      # front post
    k = K; k.h[:] = 0; fr = lambda e, h, soft=.0022: k.box(.105 + e, .985 - e, (.035 + e * .4), 1.128 - e, h, soft); fr(.052, .003); fr(.060, -.003); fr(.069, .004); fr(.080, -.002); fr(.088, -.008); m = np.clip(np.minimum(np.minimum(k.u - .2, .885 - k.u), np.minimum(k.v - .08, 1.03 - k.v)) / .02, 0, 1); k.h += m * g('back', 1.25, 1.8, .013)
    l = L; l.h[:] = 0; l.box(.17, .915, .455, .52, -.002); l.lines('u', .17, .915, [(.284, -.008), (.286, .001), (.302, .001), (.304, -.004), (.336, -.004), (.338, .001), (.345, .001), (.347, 0)]); l.beads('u', .175, .91, .320, .0105, .0165, .0075, -.004); fringe(l, .17, .915, .004, .283, 9)
    return N, S, K, L
def main():
    z = dict(np.load(body))
    FEET['plant'] = ((-.455, -.135, .220), (-.805, -.285, .217), (0, 0, 1))                                      # toe where four photographs meet the tread, heel under the ankle
    G = Grid(T(z['S']), z['org'], float(z['vox'])); R = np.load(f'{B}/relief.npz'); N, S, K, L = white(R)
    # what is bare: the measured skin lies on the plane
    E = []
    Q = Face((.55, .447, .6), (.55, -.447, .6), (.66, .447, 1.85), False)                                          # the back's front side
    Tp = Face((-.88, -.62, .2), (.80, -.62, .2), (-.88, .62, .2))
    rise = lambda f, a, b, v0, v1: a + (b - a) * np.clip((v1 - np.linspace(0, f.lw, f.ny // 4)[:, None]) / (v1 - v0), 0, 1)
    for f, tol, win in ((N, rise(N, .020, .075, .10, .27), (.03, .95, 0, 1.02)), (S, rise(S, .020, .075, .10, .27), (.0, .87, 0, 1.0)), (Q, .05, (0, .89, .62, 1.2)), (Tp, .03, (0, 1.7, 0, 1.3))):
        H = f.heights(G); u, v = np.meshgrid(np.linspace(0, f.lu, H.shape[1]), np.linspace(0, f.lw, H.shape[0])); m = (H < tol) & (u > win[0]) & (u < win[1]) & (v > win[2]) & (v < win[3]); m = ndi.binary_closing(ndi.binary_opening(m, iterations=2), iterations=3); l_, n = ndi.label(m); c = np.bincount(l_.ravel()); c[0] = 0; m = c[l_] > 400; m = ndi.binary_dilation(m, iterations=1); print('bare share', round(float(m.mean()), 3)); m = m & (f is not Tp); E.append((f, T(cv2.GaussianBlur(m.astype('f4'), (0, 0), .8)), float(np.max(tol))))
        if f in (N, S) or f is Q: um, vm = np.meshgrid(np.linspace(0, f.lu, m.shape[1]), np.linspace(0, f.lw, m.shape[0])); fm = (vm < .72) & (um > (.075 if f is N else -.1)) & (um < (1.0 if f is N else .835)) if f is not Q else (vm > 1.07); E.append((f, T(cv2.GaussianBlur(fm.astype('f4'), (0, 0), .8)), .15 if f is not Q else .045))
    lo, hi = np.array([-1.10, -.76, -.004]), np.array([.90, .80, 2.18]); n = np.ceil((hi - lo) / vox).astype(int); print('grid', n, flush=True); O = np.empty((n[2], n[1], n[0]), 'f4'); X1, Y1 = [torch.arange(q, device=dev) * vox + float(l) for q, l in zip(n[:2], lo)]; pr = T([(.05, 0), (.05, .040), (.044, .046), (.016, .056), (.005, .066), (0, .078), (0, .118), (.004, .126), (.013, .130), (.015, .138), (.013, .145), (.008, .148), (.018, .152), (.020, .160), (.018, .167), (.012, .170), (.021, .174), (.023, .184), (.020, .193), (.013, .200)]); ex = [(Grid(opened(T(q['S']), float(q['vox']), f), q['org'], float(q['vox'])), q) for f, q in ((f, np.load(f)) for f in extra)]
    for k0 in range(0, n[2], 24):
        Z1 = torch.arange(k0, min(k0 + 24, n[2]), device=dev) * vox + float(lo[2]); zz, yy, xx = torch.meshgrid(Z1, Y1, X1, indexing='ij'); X = torch.stack([xx, yy, zz], -1).view(-1, 3); x, y, zc = X.T; D = G(X)
        for g, q in ex:                                                                                            # finer parts, feathered in
            a0, a1 = g.org, g.org + (g.n - 1) * g.vox; e = torch.minimum(X - a0, a1 - X).amin(1); m = ((e - .012) / .03).clamp(0, 1); D = torch.where(m > 0, D * (1 - m) + g(X) * m, D)
        sp = shoe(X, *FEET['plant']); pt = FEET['plant']; rob = torch.minimum(poly(x, y, [(-.47, .0), (-.505, .10), (-.515, .20), (-.485, .33), (-.43, .44), (-.31, .525), (-.18, .525), (-.18, -.10), (-.36, -.10), (-.40, -.04)]), poly(x, y, [(-.38, -.30), (-.42, -.40), (-.41, -.50), (-.36, -.56), (-.24, -.56), (-.20, -.3)])) + .005 * torch.sin(58 * (x + y)) * torch.cos(31 * (y - x)); fp = torch.minimum(rob, torch.minimum(-.25 - x, poly(x, y, [(-.40, -.20), (-.60, -.28), (-.66, -.22), (-.60, -.08), (-.42, -.06)]))); gp = ((zc - .335) / .06).clamp(0, 1); D = torch.maximum(D, torch.where(zc < .395, fp - gp * .35 - .0 * x, torch.full_like(x, -1.))); D = smin(D, torch.maximum(rob + .006 + (zc - .20) * .10, zc - .345), .030); D = smin(D, torch.maximum(torch.maximum(-.385 - x, (y + .16).abs() - .20), zc - .56), .02); D = torch.maximum(D, -torch.maximum(torch.maximum(x + .44, -.80 - x), torch.maximum(torch.maximum(-.345 - y, y + .25), torch.maximum(.30 - zc, zc - .54)))); D = smin(D, sp, .012); fz = ((X > T([-1.02, -.80, .36])) & (X < T([-.42, -.26, .86]))).all(-1); D[fz] = hanging(D[fz], X[fz]);
        for f, m, tol in E:
            _, u, v, nn = f.sample(X); g = torch.stack([u / f.lu * 2 - 1, v / f.lw * 2 - 1], -1).view(1, 1, -1, 2); b = F.grid_sample(m[None, None], g, align_corners=True, padding_mode='zeros').view(-1); cut = torch.minimum(torch.minimum((b - .5) * .02, tol + .012 - nn), nn + .045); D = torch.maximum(D, cut)
        kb = K.sample(X)[3]; D = torch.maximum(D, torch.where(zc > .66, kb + .045, x - .56)); D = torch.maximum(D, torch.minimum(x - .47, zc - 1.69)); D = torch.maximum(D, torch.minimum(torch.minimum(kb + .12, zc - 1.52), torch.minimum((y + .003).abs() - .425, x - .50)))
        dN, dS, dK, dL = [f.sample(X)[0] for f in (N, S, K, L)]; flare = .045 * ((.42 - zc) / .22).clamp(0, 1) ** 2
        # seat block with the arms standing on it, corner legs, back slab
        nN, nS, nK = N.sample(X)[3], S.sample(X)[3], K.sample(X)[3]; mx = lambda *q: torch.stack(q).amax(0); mn = lambda *q: torch.stack(q).amin(0); topz = zc - torch.where(x > .02, 1.20, 1.125); room = mx(nN + .095, nS + .095, mn(.85 - zc, x + .10)); arm = mx(dN, dS, -.252 - x, topz, x - .565, -room)
        leg = mx(dN, dS, x - .605 - flare, .515 - x, zc - .72, mn(y + .385, .375 - y)); low = mx(dL, dN, dS, zc - .72, .50 - x); slab = mx(dK, -(nK + .055), -.447 - y, y - .440, zc - 1.722, .58 - zc); edge = mn(y + .447, .440 - y); slab = torch.maximum(slab, .004 - torch.maximum(edge, (nK + .0275).abs() - .007).clamp(min=0) - 1e-3); chair = torch.maximum(mn(arm, low, leg, slab), .19 - zc)
        # base: moulded on three sides, plain block under the feet
        zk = zc.clamp(0, .2); i = torch.searchsorted(pr[:, 1].contiguous(), zk.contiguous()).clamp(1, len(pr) - 1); t = ((zk - pr[i - 1, 1]) / (pr[i, 1] - pr[i - 1, 1]).clamp(min=1e-5)).clamp(0, 1); d = pr[i - 1, 0] + (pr[i, 0] - pr[i - 1, 0]) * t; q = torch.stack([torch.maximum(-.765 - x, x - .772) - d, (y - .003).abs() - .585 - d], -1); bs = q.amax(1); ba = torch.maximum(bs, zc - .2); fy = (y - .003).abs(); fx = -.872 + .012 * (fy / .3) ** 2 + .11 * ((fy - .36) / .12).clamp(0, 1) ** 2; blk = torch.maximum(torch.maximum(fx - x - .008 * ((.03 - zc) / .03).clamp(0, 1), fy - .478), torch.maximum(zc - .196, x + .3)); tread = torch.maximum(torch.maximum(fx + .028 - x, (y + .125).abs() - .245), torch.maximum(zc - .216, x + .3)); base = torch.minimum(torch.minimum(ba, blk), tread)
        fig = torch.maximum(D, .20 - zc); s = smin(torch.minimum(fig, smin(chair, base, .004)), torch.minimum(fig, chair), .001); O[k0:k0 + 24] = s.view(zz.shape).clamp(-.03, .03).cpu().numpy()
    O[0] = np.maximum(O[0], .001); np.savez(out, S=O, org=lo, vox=vox); print('written')
if __name__ == '__main__': main()
