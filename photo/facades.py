"""Rectified facades from many photographs (environment: ~/opt/bin/sp).
For one side of a building: a reference plane along the wall, a plane sweep in front of and behind it that finds, for every
patch, the depth at which the photographs agree (mean pairwise correlation of small windows), a small smooth correction of every
photograph's aim so that all of them register on the wall, and then a robust blend. People, trees and parked cars are seen at
different places from different cameras, so they drop out.
Writes ~/data/quad/facades/<slug>/facade_<side>.jpg (rulers in metres), _depth.png, .npz, .json"""
import sys, os, json, numpy as np, torch, cv2, time
import torch.nn.functional as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
Q = os.path.expanduser("~/data/quad"); OUT = f"{Q}/facades"; dev = "cuda"
# sessions of the archive: first characters of the date, hour range, sun azimuth and elevation in the middle of it, clear sky
SES = {"0305": ("2010:03:05", 0, 24, 218, 34, 1), "0306a": ("2010:03:06", 0, 13, 129, 27, 1), "0306p": ("2010:03:06", 13, 24, 255, 8, 1), "0315": ("2010:03:15", 0, 24, 262, 2, .3), "0420": ("2010:04:20", 0, 24, 255, 30, .7), "0819": ("2010:08:19", 0, 24, 150, 58, .7), "0302": ("2010:03:02", 0, 24, 250, 5, .1)}
class Cams:
    """Cameras and sparse points exported by sfm.py export: names, K (f, cx, cy, k1, k2), R, t, size."""
    def __init__(s, f=f"{Q}/sfm/cams.npz"):
        z = np.load(f, allow_pickle=True); s.name = [str(n) for n in z["name"]]; s.K = z["K"]; s.R = z["R"]; s.t = z["t"]; s.wh = z["wh"]; s.C = -np.einsum("nji,nj->ni", s.R, s.t); s.X = z["X"]; s.n = len(s.name); M = json.load(open(f"{Q}/sfm/meta.json")); s.ses = [next((k for k, v in SES.items() if M[n]["date"].startswith(v[0]) and v[1] <= int(M[n]["date"][11:13] or 0) < v[2]), "") for n in s.name]
def project(X, K, R, t):
    """X: (...,3) torch, returns pixel coordinates (first pixel centre at 0.5) and depth."""
    P = X @ R.T + t; z = P[..., 2]; p = P[..., :2] / z.clamp(min=1e-3)[..., None]; r2 = (p ** 2).sum(-1); d = 1 + K[3] * r2 + K[4] * r2 * r2; return torch.stack([K[0] * p[..., 0] * d + K[1], K[0] * p[..., 1] * d + K[2]], -1), z
def srgb2lin(x): return torch.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
def lin2srgb(x): x = x.clamp(0, 1); return torch.where(x <= .0031308, x * 12.92, 1.055 * x.clamp(min=1e-8) ** (1 / 2.4) - .055)
def box(x, k): return F.avg_pool2d(x, k, 1, k // 2, count_include_pad=False)
class Wall:
    """o: lower left corner seen from outside (x, y); u: along the wall to the right as seen from outside; w: width; z0, z1: elevations."""
    def __init__(s, o, u, w, z0, z1, own="", near=0.): s.own = own; s.near = near; s.o = np.array([o[0], o[1], z0], float); s.u = np.array([u[0], u[1], 0.]) / np.hypot(*u[:2]); s.n = np.array([s.u[1], -s.u[0], 0.]); s.w = float(w); s.h = float(z1 - z0); s.z0 = float(z0); s.T = [torch.tensor(v, device=dev, dtype=torch.float32) for v in (s.o, s.u, s.n, [0, 0, 1.])]
    def axes(s, ppm): W, H = int(round(s.w * ppm)), int(round(s.h * ppm)); return (torch.arange(W, device=dev) + .5) / ppm, s.h - (torch.arange(H, device=dev) + .5) / ppm
    def grid(s, ppm): x, y = s.axes(ppm); return s.T[0] + x[None, :, None] * s.T[1] + y[:, None, None] * s.T[3]
    def terms(s, x, y): a, b = x / s.w * 2 - 1, y / s.h * 2 - 1; return torch.stack([torch.ones_like(a), a, b, a * b, a * a, b * b], -1)
    def basis(s, ppm): x, y = s.axes(ppm); return s.terms(x[None].expand(len(y), -1), y[:, None].expand(-1, len(x)))
_E = None
def hidden(p, X, own, near=0.):
    """Is the straight line in plan from p to each X cut by another building's outline? (Klarman and Milstein were not there yet) near > 0: the building itself counts too, except in the last metres."""
    global _E
    if _E is None: from refs import footprints; _E = [(b["name"], np.vstack([r, r[:1]])) for b in footprints() if b["name"] not in ("Klarman Hall", "Milstein Hall") for r in [np.array(b["ring"])]]
    E = [r for n, r in _E if near > 0 or n != own]; E0, E1 = np.concatenate([r[:-1] for r in E]), np.concatenate([r[1:] for r in E]); v = X - p; e = E1 - E0; d = v[:, None, 0] * e[None, :, 1] - v[:, None, 1] * e[None, :, 0]; d = np.where(np.abs(d) < 1e-9, 1e-9, d); w = E0[None] - p; t = (w[..., 0] * e[None, :, 1] - w[..., 1] * e[None, :, 0]) / d; u = (w[..., 0] * v[:, None, 1] - w[..., 1] * v[:, None, 0]) / d; lim = 1 - near / np.maximum(np.linalg.norm(v, axis=1), near + 1e-3) if near > 0 else np.full(len(v), .995); return ((t > .001) & (t < lim[:, None]) & (u > 0) & (u < 1)).any(1)
class Shot:
    """One photograph on the GPU, with a smooth correction of its aim on the wall (metres along the wall and up, six terms each)."""
    def __init__(s, c, i, wall):
        im = cv2.imread(f"{Q}/img/{c.name[i]}", cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)[:, :, ::-1]; h, w = im.shape[:2]; im = cv2.copyMakeBorder(im, 0, -h % 8, 0, -w % 8, cv2.BORDER_REPLICATE); s.i, s.name, s.ses, s.wall = i, c.name[i], c.ses[i], wall; s.rgb = torch.from_numpy(im).to(dev).permute(2, 0, 1)[None]
        m = cv2.imread(f"{Q}/seg/{c.name[i][:-4]}.png", 0); s.seg = torch.from_numpy(m if m is not None else np.zeros((8, 8), np.uint8)).to(dev)[None, None].float(); s.K, s.R, s.t, s.C, s.wh, s.pad = (torch.tensor(np.array(v), device=dev, dtype=torch.float32) for v in (c.K[i], c.R[i], c.t[i], c.C[i], [w, h], [im.shape[1], im.shape[0]])); s.A = torch.zeros(6, 2, device=dev); s.lv = {}; s.open = None
        if isinstance(wall, Wall): a = np.linspace(0, wall.w, 128); s.open = torch.tensor(~hidden(c.C[i][:2], wall.o[:2] + a[:, None] * wall.u[:2] + .3 * wall.n[:2], wall.own, wall.near), device=dev, dtype=torch.float32)
    def level(s, q, lin=False):
        """The photograph averaged down to about one pixel per grid step; q: photo pixels per grid step."""
        l = int(np.clip(np.floor(np.log2(q / .85)), 0, 3)) if q > 1.7 else 0
        if lin: x = srgb2lin(s.rgb.float() / 255); return F.avg_pool2d(x, 2 ** l) if l else x
        if l not in s.lv: g = s.rgb.float().mean(1, keepdim=True) / 255; s.lv[l] = F.avg_pool2d(g, 2 ** l) if l else g
        return s.lv[l]
    def view(s, V): r = V - s.C; D = r.norm(dim=-1); cs = (r @ s.wall.T[2]).abs() / D; return s.K[0] / D * cs, cs      # photo pixels per metre of wall, cosine of the angle
    def warp(s, x, V, B=None):
        """Samples x and the labels on the surface V; labels 1 to 3 (sky, people, vehicles) are left out."""
        if B is not None: a = B @ s.A; V = V + a[..., :1] * s.wall.T[1] + a[..., 1:] * s.wall.T[3]
        p, z = project(V, s.K, s.R, s.t); ok = (z > .5) & (p > 0).all(-1) & (p < s.wh).all(-1)
        if s.open is not None: ok = ok & (F.interpolate(s.open[None, None], V.shape[1], mode="linear", align_corners=False)[0, 0] > .99)
        y = F.grid_sample(x, (p / s.pad * 2 - 1)[None], mode="bilinear", align_corners=False)[0]; k = F.grid_sample(s.seg, (p / s.wh * 2 - 1)[None], mode="nearest", align_corners=False)[0, 0]; s.sky = (k == 1) & ok; return y, ok & ~((k == 1) | (k == 2) | (k == 3)), k == 4
def choose(c, wall, maxn=60, use=None):
    """Photographs that see the wall well: in front, not too oblique, enough pixels per metre, spread so that every part is covered."""
    d = (c.C - wall.o) @ wall.n; best = []; g = np.array([[a, b] for a in np.linspace(.04, .96, 13) for b in (.15, .5, .85)]); X = wall.o + g[:, :1] * wall.w * wall.u + g[:, 1:] * wall.h * np.array([0, 0, 1.])
    for i in np.where((d > 3) & (d < 140))[0]:
        if use is not None and not use(i): continue
        P = X @ c.R[i].T + c.t[i]; q = P[:, :2] / np.maximum(P[:, 2:], 1e-3) * c.K[i][0] + c.K[i][1:3]; ok = (P[:, 2] > 1) & (q > 0).all(1) & (q < c.wh[i]).all(1)
        if ok.mean() < .08: continue
        ok[ok] = ~hidden(c.C[i][:2], X[ok][:, :2] + .3 * wall.n[:2], wall.own, wall.near)
        if ok.mean() < .06: continue
        r = X - c.C[i]; D = np.linalg.norm(r, axis=1); cs = np.abs(r @ wall.n) / D; s = np.where(ok, np.minimum(c.K[i][0] / D * cs, 90) * np.clip((cs - .2) / .5, 0, 1), 0)
        if s.max() >= 6: best.append((i, s))
    got = np.zeros(len(g)); pick = []; pool = dict(best)
    while pool and len(pick) < maxn:
        i = max(pool, key=lambda k: (pool[k] / (30 + got)).sum())
        if (pool[i] / (30 + got)).sum() < .15: break
        got += pool.pop(i); pick.append(i)
    return pick, got
def normal(y, ok, k):
    """Local mean and contrast taken out over windows of k grid steps."""
    o = box(ok.float()[None, None], k)[0, 0]; mu = box((y * ok)[None, None], k)[0, 0] / o.clamp(min=1e-3); sd = (box((y * y * ok)[None, None], k)[0, 0] / o.clamp(min=1e-3) - mu ** 2).clamp(min=0).sqrt(); q = ok & (o > .7) & (sd > .006); return torch.where(q, (y - mu) / (sd + .006), torch.zeros_like(mu)), q
def stack(S, V, B, ppm, k):
    Z, W = [], []
    for s in S: r, cs = s.view(V); y, ok, veg = s.warp(s.level(float(r.median()) / ppm), V, B); z, q = normal(y[0], ok, k); Z.append(z); W.append(q * (1 - .6 * veg.float()) * (r / ppm).clamp(.05, 1.3) * ((cs - .12) / .5).clamp(.02, 1))
    return torch.stack(Z), torch.stack(W)
def agree(S, V, B, ppm, k, full=False):
    """Mean pairwise correlation of small windows between all photographs at the surface V, and (full) how well each photo fits the consensus.
    k may be a pair of window sizes: the mean of both scores."""
    ks = k if isinstance(k, tuple) else (k,); Zs, Ws = stack(S, V, B, ppm, ks[-1]); out = []
    for k in ks:
        W2 = Ws; m1 = (Zs * Ws).sum(0) / Ws.sum(0).clamp(min=1e-3)
        for _ in range(2 if len(ks) > 1 else 3): u = m1 / box((m1 ** 2)[None, None], k)[0, 0].clamp(min=1e-4).sqrt(); cc = box((Zs * u)[:, None], k)[:, 0]; W2 = Ws * (cc - .1).clamp(min=0) ** 2; m1 = (Zs * W2).sum(0) / W2.sum(0).clamp(min=1e-4)
        sw, s2 = W2.sum(0), (W2 ** 2).sum(0); e = box((m1 ** 2)[None, None], k)[0, 0]; ne = sw ** 2 / s2.clamp(min=1e-8); pair = (e * sw ** 2 - s2) / (sw ** 2 - s2).clamp(min=1e-5); out.append(torch.where(ne > 1.6, pair.clamp(-1, 1) * (1 - torch.exp(-(ne - 1) / 2)), torch.zeros_like(pair)))
    c = sum(out) / len(out); return (c, cc * (Ws > 0)) if full else c
def sweep(S, wall, ppm, D, win, used=None):
    """Score of every depth in D. used: a depth map; depths that nothing in it comes near are skipped (score 0)."""
    X, B = wall.grid(ppm), wall.basis(ppm); odd = lambda w: max(int(w * ppm) // 2 * 2 + 1, 5); k = tuple(odd(w) for w in win) if isinstance(win, tuple) else odd(win); go = np.ones(len(D), bool)
    if used is not None: h = np.array([float((used - float(d)).abs().lt(.28).float().mean()) for d in D]); go = h > .002
    return torch.stack([agree(S, X + float(d) * wall.T[2], B, ppm, k) if g else torch.zeros(X.shape[:2], device=dev) for d, g in zip(D, go)])
def smooth(D, S, lam=.12, jump=.9, prior=None):
    """Semi-global smoothing in four directions: neighbouring depths cost lam, any bigger jump costs a constant. prior: extra cost, broadcast to S."""
    C = 1 - S; n = len(C); C = C + prior if prior is not None else C; A = torch.zeros_like(C)
    def run(C):          # C: depth, line, across
        L = torch.empty_like(C); p = C[:, 0]; L[:, 0] = p; big = torch.full_like(p[:1], 1e9)
        for y in range(1, C.shape[1]): mn = p.min(0).values; p = C[:, y] + torch.minimum(torch.minimum(p, mn + jump), torch.minimum(torch.cat([p[1:], big]), torch.cat([big, p[:-1]])) + lam) - mn; L[:, y] = p
        return L
    A += run(C); A += run(C.flip(1)).flip(1); T = C.transpose(1, 2); A += run(T).transpose(1, 2); A += run(T.flip(1)).flip(1).transpose(1, 2); i = A.argmin(0); k = i.clamp(1, n - 2); a, b, e = (A.gather(0, (k + o)[None])[0] for o in (-1, 0, 1)); off = ((a - e) / (2 * (a - 2 * b + e).clamp(min=1e-6))).clamp(-.5, .5); return float(D[0]) + (k + off) * float(D[1] - D[0]), S.gather(0, i[None])[0]
def median(a, k=5): return torch.from_numpy(cv2.medianBlur(a.float().cpu().numpy(), k)).to(dev)
_H = None
def envelope(wall, ppm, D):
    """Extra cost from the lidar: a point of the wall cannot hang in the free air in front of the building (trees do), and is seldom deep inside it."""
    global _H
    if _H is None:
        from align_lidar import lidar, DTM, BOX; from refs import footprints; from matplotlib.path import Path; from scipy.ndimage import maximum_filter; L, K = lidar(); one = K[:, 2] == 1; g = .25; W, H = int((BOX[2] - BOX[0]) / g), int((BOX[3] - BOX[1]) / g); a = np.full((H, W), -1e3, np.float32); m = np.zeros(len(L), bool)
        for b in footprints():
            if b["name"] not in ("Klarman Hall", "Milstein Hall"): r = Path(np.array(b["ring"])); m |= r.contains_points(L[:, :2]) | (one & (r.contains_points(L[:, :2], radius=1.1) | r.contains_points(L[:, :2], radius=-1.1)))
        P = L[m]; np.maximum.at(a, (((P[:, 1] - BOX[1]) / g).astype(int).clip(0, H - 1), ((P[:, 0] - BOX[0]) / g).astype(int).clip(0, W - 1)), P[:, 2]); _H = (torch.from_numpy(maximum_filter(a, 3)).to(dev)[None, None], BOX, g, W, H)
    a, BOX, g, W, H = _H; x, y = wall.axes(ppm); D = torch.as_tensor(np.asarray(D), device=dev, dtype=torch.float32)
    def top(e): p = wall.T[0][:2] + x[None, :, None] * wall.T[1][:2] + (D + e)[:, None, None] * wall.T[2][:2]; q = torch.stack([(p[..., 0] - BOX[0]) / g / W * 2 - 1, (p[..., 1] - BOX[1]) / g / H * 2 - 1], -1); return F.grid_sample(a, q[None], mode="nearest", align_corners=False)[0, 0]      # depth, along
    z = wall.z0 + y; f, i = top(-.3), top(1.1); low = z < wall.z0 + 4.2; return .7 * ((f[:, None] < z[None, :, None] - 1.) & ~low[None, :, None]) + (.12 if wall.own in ("Goldwin Smith Hall", "Olin Library") else .32) * (i[:, None] > z[None, :, None] + .3)
def habit(D, S, dep, cf, ppm, mu=.45):
    """Facades repeat along the wall and up it: a depth that is common at this height, or in this column, costs less than a one-off."""
    st = float(D[1] - D[0]); n = len(D); i = ((dep - float(D[0])) / st).round().long().clamp(0, n - 1); O = torch.zeros_like(S).scatter_(0, i[None], cf.clamp(min=0)[None] ** 1.5 + 1e-3); O = F.conv1d(O.permute(1, 2, 0).reshape(-1, 1, n), torch.tensor([[[.35, .8, 1, .8, .35]]], device=dev), padding=2).view(*dep.shape, n).permute(2, 0, 1)
    pool = lambda a, k: F.avg_pool1d(a[None], k, 1, k // 2)[0]; row, col = O.sum(2), O.sum(1); r, c = pool(row, int(.5 * ppm) // 2 * 2 + 1), pool(col, int(5 * ppm) // 2 * 2 + 1); r, c = (v / v.max(0, keepdim=True).values.clamp(min=1e-6) for v in (r, c)); k = int(5 * ppm) // 2 * 2 + 1; L = F.avg_pool2d(F.avg_pool2d(O[:, None], (k, 1), 1, (k // 2, 0)), (1, k), 1, (0, k // 2))[:, 0]; L = L / L.max(0, keepdim=True).values.clamp(min=1e-9)
    B = (L + .5 * c[:, None]).argmax(0); dd = torch.as_tensor(D, device=dev, dtype=torch.float32)[:, None, None] - float(D[0]) - B * st      # the wall that rules here: windows lie a little behind it, cornices a little in front
    return mu * (1 - torch.maximum(.8 * r[:, :, None] ** .5, c[:, None] ** .5)) + .4 * ((dd < -.5) | (dd > .85))
def align(S, wall, ppm, dep, reach=(.8, .5, .3, .2, .12), tile=3.2, say=""):
    """Register every photograph to the consensus of the others: shifts of tiles by correlation, then a smooth field of six terms.
    The average correction stays zero, so the facade as a whole keeps its surveyed place."""
    V = wall.grid(ppm) + dep[..., None] * wall.T[2]; B = wall.basis(ppm); H, W = V.shape[:2]; t = min(int(tile * ppm) // 2 * 2, H // 2 * 2, W // 2 * 2); st = t // 2; ys, xs = np.arange(0, max(H - t, 0) + 1, st), np.arange(0, max(W - t, 0) + 1, st); yy, xx = (torch.from_numpy(v.ravel()).to(dev) for v in np.meshgrid(ys, xs, indexing="ij")); T = wall.terms((xx + t / 2) / ppm, wall.h - (yy + t / 2) / ppm)
    cut = lambda a: a.unfold(0, t, st).unfold(1, t, st).reshape(-1, t, t); qual = torch.ones(len(S), device=dev); lam = torch.tensor([.02, .3, .3, 2, 2, 2.], device=dev)
    for R in reach:
        Z, w = stack(S, V, B, ppm, int(1.6 * ppm) // 2 * 2 + 1); w = w * qual[:, None, None]; tot, sw = (Z * w).sum(0), w.sum(0); r = max(int(round(R * ppm)), 2); mv = torch.zeros(len(S), 6, 2, device=dev); cov = torch.zeros(len(S), device=dev); res = []
        for k in range(len(S)):
            n = sw - w[k]; mM = (n > .03).float(); M = (tot - Z[k] * w[k]) / n.clamp(min=1e-3) * mM; M = M / box((M ** 2)[None, None], int(1.6 * ppm) // 2 * 2 + 1)[0, 0].clamp(min=.02).sqrt(); mk = (w[k] > 0).float(); fa, fm, fb, fn = (torch.fft.rfft2(cut(v), s=(2 * t, 2 * t)) for v in (Z[k], mk, M, mM)); ov = torch.fft.irfft2(fm.conj() * fn, s=(2 * t, 2 * t)); cc = torch.fft.irfft2(fa.conj() * fb, s=(2 * t, 2 * t)) / ov.clamp(min=.3 * t * t); cc = torch.roll(cc, (r, r), (1, 2))[:, :2 * r + 1, :2 * r + 1]; v, j = cc.reshape(len(cc), -1).max(1); jy, jx = j // (2 * r + 1), j % (2 * r + 1); frac = ov[:, 0, 0] / (t * t)
            iy, ix = jy.clamp(1, 2 * r - 1), jx.clamp(1, 2 * r - 1); a = torch.arange(len(cc), device=dev); g = lambda dy, dx: cc[a, iy + dy, ix + dx]; sub = lambda m, c, p: ((m - p) / (2 * (m - 2 * c + p)).clamp(max=-1e-6)).clamp(-.5, .5); d = torch.stack([(ix + sub(g(0, -1), g(0, 0), g(0, 1)) - r) / ppm, -(iy + sub(g(-1, 0), g(0, 0), g(1, 0)) - r) / ppm], 1); edge = (jy == 0) | (jy == 2 * r) | (jx == 0) | (jx == 2 * r); u = ((v - .12).clamp(min=0) ** 2) * frac * (~edge)
            if u.sum() < .02: qual[k] = .05; continue
            q = u; tol = max(.15 * R, .03)
            for _ in range(8): P = T * q[:, None]; m = torch.linalg.solve(T.T @ P + torch.diag(lam) * .15, P.T @ d); q = u / (1 + ((d - T @ m) / tol).pow(2).sum(1)) ** 2
            mv[k] = -m; cov[k] = q.sum(); qual[k] = ((v * q).sum() / q.sum()).clamp(.05, 1) ** 2 * 2; res.append(float(((d - T @ m).norm(dim=1) * q).sum() / q.sum()))
        for s, m in zip(S, mv): s.A += m
        g = (torch.stack([s.A for s in S]) * cov[:, None, None]).sum(0) / cov.sum().clamp(min=1e-3)
        for s in S: s.A -= g
        if say: print(f"  {say} reach {R:.2f} m: moved median {100*float(mv[:, 0].norm(dim=1).median()):.1f} cm, left over {100*np.median(res):.1f} cm, fit median {float((qual/2).sqrt().median()):.2f}", flush=True)
    return qual
def blend(S, wall, dep, ppm, fit, main):
    """Weighted robust mean in linear light, after matching every photo's exposure and colour to the consensus. main: session that sets the colour."""
    X, B = wall.grid(ppm), wall.basis(ppm); H, W = X.shape[:2]; up = lambda a, m="bilinear": F.interpolate(a[None, None].float(), (H, W), mode=m, align_corners=False)[0, 0]; V = X + up(dep)[..., None] * wall.T[2]; Y, Wt, info, side = [], [], [], []; sky, tot = torch.zeros(H, W, device=dev), torch.zeros(H, W, device=dev)
    for k, s in enumerate(S):
        res, cs = s.view(V); y, ok, veg = s.warp(s.level(float(res.median()) / ppm, True), V, B); top = y.max(0).values; sky += s.sky * res * cs ** 4; tot += (ok | s.sky) * res * cs ** 4; w = ok * (res / ppm).clamp(max=1.4) ** 2 * cs.clamp(min=.2) ** 9 * (1 - .85 * veg.float()) * (1 - .9 * ((top > .97) | (top < .004)).float()) * (.02 + ((up(fit[k]) - .2) / .5).clamp(0, 1) ** 2)
        if float(w.sum()) >= .0002 * H * W: Y.append(y.half().cpu()); Wt.append(w.float().cpu()); info.append(s); side.append(s.ses != main)
    Y = torch.stack(Y); Wt = torch.stack(Wt); side = torch.tensor(side); N = len(Y); Yl = Y[:, :, ::5, ::5].float().clamp(min=1e-4).to(dev); Wl = Wt[:, ::5, ::5].to(dev) * torch.where(side, .02, 1.).to(dev)[:, None, None]; G = torch.ones(N, 3, device=dev)
    for it in range(12):        # exposure and colour of each photo: robust ratio to the running consensus
        ll = (Yl * G[:, :, None, None]).log(); M = (ll * Wl[:, None]).sum(0) / Wl.sum(0).clamp(min=1e-12)
        for _ in range(2): r = Wl[:, None] / (1 + ((ll - M) / .25) ** 2); M = (ll * r).sum(0) / r.sum(0).clamp(min=1e-12)
        for k in range(N):
            q = Wl[k] > .3 * Wl[k].max()
            if q.sum() > 100: G[k] = torch.stack([(M[ch][q] - Yl[k, ch][q].log()).median() for ch in range(3)]).exp()
        G = G / G[~side.to(dev)].median(0).values if (~side).any() else G / G.median(0).values
    G = G.cpu(); out = torch.zeros(3, H, W); conf = torch.zeros(H, W); Wt = Wt * torch.where(side, .003, 1.)[:, None, None]
    for y0 in range(0, H, 128):
        q = slice(y0, y0 + 128); Z = (Y[:, :, q].float() * G[:, :, None, None]).to(dev); w = Wt[:, q].to(dev); m = (Z * w[:, None]).sum(0) / w.sum(0).clamp(min=1e-12); sc = (m.abs() * .3).clamp(min=.02)
        for _ in range(5): r = w / (1 + ((Z - m) / sc).pow(2).sum(1)) ** 2; m = (Z * r[:, None]).sum(0) / r.sum(0).clamp(min=1e-12)
        out[:, q] = m.cpu(); conf[q] = r.sum(0).cpu()
    return out, conf, info, (sky / tot.clamp(min=1e-6)).cpu()
def ruler(o, wall, ppm, title, ground):
    """Margins with metres along the wall and metres above the ground line (z in the world frame on the right)."""
    H, W = o.shape[:2]; m = 110; c = np.full((H + 2 * m, W + 2 * m, 3), 245, np.uint8); c[m:m + H, m:m + W] = o; ink = (40, 40, 40); f = cv2.FONT_HERSHEY_SIMPLEX
    for i in range(int(wall.w) + 1):
        x = m + int(round(i * ppm)); b = i % 5 == 0; L = 26 if b else 12
        for y, s in ((m + H, 1), (m, -1)): cv2.line(c, (x, y), (x, y + s * L), ink, 2 if b else 1)
        if b: cv2.putText(c, str(i), (x - 14, m + H + 58), f, .9, ink, 2, cv2.LINE_AA)
    for i in range(int(np.ceil(wall.z0 - ground)), int(wall.z0 + wall.h - ground) + 1):
        y = m + H - int(round((i + ground - wall.z0) * ppm)); b = i % 5 == 0; L = 26 if b else 12
        for x, s in ((m, -1), (m + W, 1)): cv2.line(c, (x, y), (x + s * L, y), ink, 2 if b else 1)
        if b: cv2.putText(c, str(i), (22, y + 10), f, .9, ink, 2, cv2.LINE_AA); cv2.putText(c, f"{i + ground:.0f}", (m + W + 32, y + 10), f, .7, ink, 1, cv2.LINE_AA)
    t = title.split("   "); wide = cv2.getTextSize("   ".join(t), f, 1.1, 2)[0][0] < W
    if wide: cv2.putText(c, "   ".join(t), (m, 62), f, 1.1, ink, 2, cv2.LINE_AA)
    else: [cv2.putText(c, l, (m, 26 + 26 * k), f, .62, ink, 1, cv2.LINE_AA) for k, l in enumerate((t[0] + "   " + t[-1], "   ".join(t[1:-1])))]
    return c
def run(slug, side, wall, c, ppm=60, use=None, d0=-2.5, d1=1.5, maxn=56, ground=None, say=True, main=None):
    t = time.time(); ids, _ = choose(c, wall, maxn, use)
    if len(ids) < 4: print(slug, side, "only", len(ids), "photographs", flush=True); return None
    cover = {k: choose(c, wall, 30, lambda i: c.ses[i] == k)[1] for k in SES}; lit = {k: max(0., wall.n[0] * np.sin(np.radians(v[3])) + wall.n[1] * np.cos(np.radians(v[3]))) * np.cos(np.radians(v[4])) * v[5] for k, v in SES.items()}; sc = {k: np.minimum(cover[k], 60).mean() / 60 * (.12 * SES[k][5] + lit[k]) for k in SES}; main = main or max(sc, key=sc.get)
    more, _ = choose(c, wall, 40, lambda i: c.ses[i] == main and i not in ids); ids = ids + more[:max(0, 40 - sum(c.ses[i] == main for i in ids))]; S = [Shot(c, i, wall) for i in ids]; note = lambda v: v if say else ""
    p1 = min(8., 900 / wall.w); D = np.arange(d0, d1 + 1e-6, .15)
    for step in range(2):          # coarse: where is what, and first registration
        V = sweep(S, wall, p1, D, 2.2); air = envelope(wall, p1, D); dep, cf = smooth(D, V, .2, 1.2, air); dep, cf = smooth(D, V, .25, 1.4, habit(D, V, dep, cf, p1) + air); dep = median(dep); align(S, wall, p1, dep, (1., .7, .5) if step == 0 else (.5, .35), 5., note("coarse"))
    p2 = min(20., 1600 / wall.w); size = tuple(wall.grid(p2).shape[:2]); dep = F.interpolate(dep[None, None], size, mode="bilinear", align_corners=False)[0, 0]; align(S, wall, p2, dep, (.5, .3, .2), 3.2, note("fine")); D = np.arange(d0, d1 + 1e-6, .05)
    for step in range(2):          # fine: all depths in 5 cm steps, with the habits of the building as a guide
        V = sweep(S[:38], wall, p2, D, (.6, 1.3), dep); air = envelope(wall, p2, D); dep, cf = smooth(D, V, .3, 1.4, air)
        for _ in range(2): dep, cf = smooth(D, V, .45, 1.6, habit(D, V, dep, cf, p2) + air)
        dep = median(dep, 5); align(S, wall, p2, dep, (.2, .12, .08), 3.2, note("last"))
    _, fit = agree(S, wall.grid(p2) + dep[..., None] * wall.T[2], wall.basis(p2), p2, int(.8 * p2) // 2 * 2 + 1, True); im, w, info, sky = blend(S, wall, dep, ppm, fit, main); os.makedirs(f"{OUT}/{slug}", exist_ok=True); ok = (w > .02) & (sky < .5); k = .75 / float(torch.quantile(im.max(0).values[ok][::37], .97)) if ok.any() else 1; o = (lin2srgb(im * k).permute(1, 2, 0).numpy() * 255).round().astype(np.uint8); o[(w < 1e-9).numpy()] = 40; o[(sky > .5).numpy()] = (176, 190, 204); b = f"{OUT}/{slug}/facade_{side}"; g = wall.z0 + .6 if ground is None else ground; n = sum(s.ses == main for s in info); cf = cf.cpu().numpy()
    cv2.imwrite(b + ".jpg", ruler(o[:, :, ::-1], wall, ppm, f"{slug}  {side} side   metres along the wall, metres above ground (right: elevation)   {len(info)} photographs, colour from {n} of {SES[main][0].replace(':', '-')}", g), [1, 90]); d8 = dep.cpu().numpy(); cv2.imwrite(b + "_depth.png", cv2.applyColorMap(np.clip((d8 - d0) / (d1 - d0) * 255, 0, 255).astype(np.uint8), cv2.COLORMAP_TURBO)); np.savez_compressed(b + ".npz", depth=d8.astype(np.float32), conf=cf.astype(np.float32), ppm=p2)
    json.dump(dict(px_per_m=ppm, margin_px=110, lower_left_xyz=wall.o.round(3).tolist(), along=wall.u.round(5).tolist(), outward=wall.n.round(5).tolist(), width_m=round(wall.w, 3), height_m=round(wall.h, 3), ground_z=round(g, 2), light=main, depth_colours=f"blue {-d0:.1f} m behind the plane, red {d1:.1f} m in front of it", agreement=round(float(np.median(cf)), 2), photos=[s.name for s in info]), open(b + ".json", "w"), indent=0)
    print(f"{slug} {side}: {len(info)} photographs ({n} of {main}), {o.shape[1]}x{o.shape[0]} px, agreement median {np.median(cf):.2f}, {time.time()-t:.0f} s", flush=True); return o
