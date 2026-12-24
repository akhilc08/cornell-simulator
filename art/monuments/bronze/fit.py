"""Closed surface of a statue that agrees with stereo (position), with the read surface directions (form of folds, face, hands) and with the outlines. Darkroom, torch:
   ./py fit.py white start.npz out.npz [finest mm]                       whole figure
   ./py fit.py white out.npz head.npz 2 box=x0,x1,y0,y1,z0,z1 its=700      one part, finer, from the whole one
start.npz from carve.py: G signed distance, K stereo distance, conf its trust. Works on a voxel grid, coarse to fine; every step casts rays from the photographs' cameras."""
import sys, os, math, time, numpy as np, torch, torch.nn.functional as F
BOX = next((np.array([float(v) for v in a[4:].split(',')]).reshape(3, 2) for a in sys.argv if a.startswith('box=')), None); LR = next((float(a[3:]) for a in sys.argv if a.startswith('lr=')), .08); BL = next((float(a[3:]) for a in sys.argv if a.startswith('bl=')), .7); ITS = next((int(a[4:]) for a in sys.argv if a.startswith('its=')), 700); sys.argv = [a for a in sys.argv if a[:4] not in ('box=', 'its=') and a[:3] not in ('lr=', 'bl=')]
w, src, out = sys.argv[1:4]; fin = float(sys.argv[4]) if len(sys.argv) > 4 else 3.; H = os.path.expanduser('~/scratch/monuments'); B = os.path.expanduser('~/scratch/bronze'); dev = 'cuda'; torch.manual_seed(1)
CF = dict(white=dict(base=.20), ezra=dict(base=.16, head=(0, 0, 2.7))); CF_ALL = CF; CF = CF[w]
def cams(w):
    D = f'{H}/{w}/dense'; A = np.load(f'{H}/{w}_align.npz'); R, o, c = A['R'], A['o'], A['c']; C = {int(l.split()[0]): [float(v) for v in l.split()[2:]] for l in open(f'{D}/sparse/cameras.txt') if l[0] != '#'}; L = [l for l in open(f'{D}/sparse/images.txt') if l[0] != '#'][::2]; V = {}
    for a in L:
        q = a.split(); x = [float(v) for v in q[1:5]]; W, X, Y, Z = x; Rw = np.array([[1 - 2 * (Y * Y + Z * Z), 2 * (X * Y - Z * W), 2 * (X * Z + Y * W)], [2 * (X * Y + Z * W), 1 - 2 * (X * X + Z * Z), 2 * (Y * Z - X * W)], [2 * (X * Z - Y * W), 2 * (Y * Z + X * W), 1 - 2 * (X * X + Y * Y)]]); t = np.array([float(v) for v in q[5:8]]); V[q[9][:4]] = (Rw @ R.T, Rw @ (o + R.T @ c) + t, *C[int(q[8])])
    return V                                                                                                                                                     # x_cam = R x + t; w h fx fy cx cy
def T(a): return torch.tensor(np.asarray(a), dtype=torch.float32, device=dev)
class Grid:
    def __init__(s, S, org, vox): s.S, s.org, s.vox = S, T(org), vox; s.n = T([S.shape[2], S.shape[1], S.shape[0]])
    def __call__(s, X, S=None): g = (X - s.org) / s.vox * 2 / (s.n - 1) - 1; return F.grid_sample((s.S if S is None else S)[None, None], g.view(1, 1, 1, -1, 3), align_corners=True, padding_mode='border').view(X.shape[:-1])
    def grad(s, X):
        h = s.vox; e = torch.eye(3, device=dev) * h; return torch.stack([s(X + e[k]) - s(X - e[k]) for k in range(3)], -1) / (2 * h)
def blur(S, sig):
    r = int(3 * sig + 1); x = torch.arange(-r, r + 1, device=dev).float(); k = torch.exp(-x * x / 2 / sig / sig); k /= k.sum(); S = S[None, None]
    for a in range(3): sh = [1, 1, 1, 1, 1]; sh[2 + a] = -1; pd = [0] * 6; pd[(2 - a) * 2] = pd[(2 - a) * 2 + 1] = r; S = F.conv3d(F.pad(S, pd, mode='replicate'), k.view(sh))
    return S[0, 0]
def resample(S, vox, v2, n=None):
    n = n or [int((q - 1) * vox / v2) + 1 for q in S.shape]; ax = [torch.arange(q, device=dev) * v2 / vox * 2 / (p - 1) - 1 for q, p in zip(n, S.shape)]; out = torch.empty(n, device=dev)
    for i in range(0, n[0], 16): z, y, x = torch.meshgrid(ax[0][i:i + 16], ax[1], ax[2], indexing='ij'); out[i:i + 16] = F.grid_sample(S[None, None], torch.stack([x, y, z], -1)[None], align_corners=True, padding_mode='border')[0, 0]
    return out
def rays(v, u, y): R, t, W, H_, fx, fy, cx, cy = v; d = torch.stack([(u + .5 - cx) / fx, (y + .5 - cy) / fy, torch.ones_like(u)], -1); d = d / d.norm(dim=-1, keepdim=True); Rt = T(R); return (-Rt.T @ T(t)).expand(len(u), 3), d @ Rt
def cast(G, o, d, lo, hi, step, near=None):
    """First crossing into the bronze along each ray, and the smallest distance met on the way. No gradient."""
    with torch.no_grad():
        inv = 1 / torch.where(d.abs() < 1e-6, torch.full_like(d, 1e-6), d); a, b = (lo - o) * inv, (hi - o) * inv; t0 = torch.minimum(a, b).amax(1).clamp(min=.05); t1 = torch.maximum(a, b).amin(1); n = int(math.ceil(float((t1 - t0).clamp(min=0).max()) / step)) + 1; n = min(n, 1100); hit = torch.zeros(len(o), dtype=torch.bool, device=dev); th = t0.clone(); mn = torch.full((len(o),), 9., device=dev); tm = t0.clone(); pv = torch.full((len(o),), 1., device=dev); K = 64
        for i in range(0, n, K):
            t = t0[:, None] + torch.arange(i, min(i + K, n), device=dev)[None] * step; X = o[:, None] + d[:, None] * t[..., None]; s = G(X); s = torch.where(t <= t1[:, None], s, torch.full_like(s, .05)); q = torch.cat([pv[:, None], s[:, :-1]], 1); c = (q > 0) & (s <= 0); any_ = c.any(1); j = c.float().argmax(1); r = torch.arange(len(o), device=dev); s1, s0 = s[r, j], q[r, j]; tt = t[r, j] - step * (-s1) / (s0 - s1).clamp(min=1e-6); new = any_ & ~hit; th = torch.where(new, tt, th)
            zz = X[..., 2]; sm = torch.where(zz > CF['base'], s, torch.full_like(s, 9.)); m, k = sm.min(1); up = (m < mn) & ~hit; mn = torch.where(up, m, mn); tm = torch.where(up, t[r, k], tm); hit |= any_; pv = s[:, -1]
            if hit.all(): break
        return hit, th, mn, tm
def observed(D, G, lo, hi, v2):
    """1 where some photograph looks at the surface with a usable direction, 0 where nobody does."""
    nz, ny, nx = [int(q // 4) + 2 for q in G.S.shape]; A = torch.zeros(nz * ny * nx, device=dev)
    for q in D:
        i = torch.randperm(len(q['df']), device=dev)[:60000]; o = q['o'].expand(len(i), 3)
        h, t, _, _ = cast(G, o, q['df'][i], lo, hi, max(v2, .005)); h &= q['wn'][i] > .15; X = (o + q['df'][i] * t[:, None])[h]; k = ((X - G.org) / (4 * v2)).round().long(); A.index_add_(0, (k[:, 2].clamp(0, nz - 1) * ny + k[:, 1].clamp(0, ny - 1)) * nx + k[:, 0].clamp(0, nx - 1), torch.ones(len(k), device=dev))
    A = F.max_pool3d(((A.view(nz, ny, nx) > 1.5).float())[None, None], 3, 1, 1); return F.interpolate(A, size=G.S.shape, mode='nearest')[0, 0].half()
def tidy(S, vox, sdf=True):
    """One body without crumbs or bubbles; distances made true again."""
    from scipy import ndimage as ndi
    a = S.cpu().numpy(); I = a < 0; l, n = ndi.label(I); c = np.bincount(l.ravel()); c[0] = 0; I2 = l == c.argmax(); l, n = ndi.label(~np.pad(I2, 1)); c = np.bincount(l.ravel()); c[0] = 0; I2 = ~(l == l[0, 0, 0])[1:-1, 1:-1, 1:-1]; ch = I2 != I; print('crumbs and bubbles removed, voxels', int(ch.sum()), flush=True)
    if not sdf: a = np.where(ch, np.where(I2, -vox, vox), a); return T(a)
    e = (ndi.distance_transform_edt(~I2) - ndi.distance_transform_edt(I2)) * vox; e -= np.sign(e) * vox * .5; near = (abs(e) < 1.3 * vox) & ~ch; return T(np.where(near, np.clip(a, -1.5 * vox, 1.5 * vox), e).astype('f4')).clamp(-.06, .06)
def main():
    z = dict(np.load(src)); big = None
    if BOX is not None:
        i = [slice(int((BOX[k][0] - z['org'][k]) / z['vox']), int((BOX[k][1] - z['org'][k]) / z['vox']) + 2) for k in range(3)]; i = tuple(i[::-1]); big = Grid(blur(T(z['S']), .6), z['org'], float(z['vox'])); z['G'] = z['S'][i]; q = np.load(src.replace('.npz', '_start.npz')) if os.path.exists(src.replace('.npz', '_start.npz')) else np.load(f'{B}/{w}_start.npz'); j = [slice(int((BOX[k][0] - q['org'][k]) / q['vox']), int((BOX[k][1] - q['org'][k]) / q['vox']) + 3) for k in range(3)]; j = tuple(j[::-1]); o0 = z['org'] + np.array([a.start for a in i[::-1]]) * z['vox']; oq = q['org'] + np.array([a.start for a in j[::-1]]) * float(q['vox']); g = Grid(T(z['G']), o0, float(z['vox'])); n = q['K'][j].shape; ax = [torch.arange(m, device=dev) * float(q['vox']) + float(o) for m, o in zip(n, oq[::-1])]; Z, Y, X = torch.meshgrid(*ax, indexing='ij'); z = dict(G=g(torch.stack([X, Y, Z], -1)).cpu().numpy(), K=q['K'][j], conf=q['conf'][j], org=oq, vox=q['vox'])
    V = cams(w); G0, K0, C0 = T(z['G']), T(z['K']), T(z['conf']); org, vox = z['org'], float(z['vox']); lo, hi = T(org) + .002, T(org + (np.array(z['G'].shape[::-1]) - 1) * vox) - .002; hb = hi.clone(); lb = lo.clone(); D = []
    skip = set((sys.argv[5] if len(sys.argv) > 5 else '').split(','))
    Gs = big or Grid(blur(G0, 1.0), org, vox); Cg = Grid(C0, org, vox); bl_, bh_ = (lo, hi) if big is None else (T(z['org']) * 0 - 5, T(z['org']) * 0 + 5); La, Ha = (lo, hi) if big is None else (big.org + .002, big.org + (big.n - 1) * big.vox - .002)
    for n, v in V.items():
        f = f'{B}/{w}/n_{n}.npz'
        if n in skip or not os.path.exists(f): continue
        q = np.load(f); N = T(q['N']); N = N / N.norm(dim=2, keepdim=True).clamp(min=1e-5); N = N * T([1, -1, -1]); fg = T(q['fg']); h_, w_ = fg.shape; yy, xx = torch.meshgrid(torch.arange(h_, device=dev).float(), torch.arange(w_, device=dev).float(), indexing='ij'); o, d = rays(v, xx.reshape(-1), yy.reshape(-1)); hit, th = [], []
        for i in range(0, len(o), 200000): a = cast(Gs, o[i:i + 200000], d[i:i + 200000], La, Ha, .005); hit.append(a[0]); th.append(a[1])
        hit, th = torch.cat(hit), torch.cat(th); X = o + d * th[:, None]; nn = F.normalize(Gs.grad(X), dim=1); nc = (nn @ T(v[0]).T).view(h_, w_, 3); hit = hit.view(h_, w_); cf = Cg(X).view(h_, w_) * hit; inb = (((X > lo + .01) & (X < hi - .01)).all(1).view(h_, w_) & hit); iv = 1 / torch.where(d.abs() < 1e-6, torch.full_like(d, 1e-6), d); ta, tb = (lo - o) * iv, (hi - o) * iv; thru = (torch.minimum(ta, tb).amax(1) < torch.maximum(ta, tb).amin(1)).view(h_, w_); pick = torch.ones_like(hit) if big is None else inb | (thru & ~hit); Pn = N; agree = (nc * N).sum(2)
        # the reader's slow drift is taken out: broad direction from stereo, form from the picture
        px = v[4] * .05 / float(th.view(h_, w_)[hit].median()) if hit.any() else 20; ok = (cf.clamp(min=.3 if big is not None else 0) * hit * (agree > .3)).clamp(0, 1); s = max(px, 6); k = int(2.5 * s) * 2 + 1; g = torch.exp(-(torch.arange(k, device=dev) - k // 2).float() ** 2 / 2 / s / s); bl = lambda a: F.conv2d(F.conv2d(a.permute(2, 0, 1)[:, None], g.view(1, 1, -1, 1), padding=(k // 2, 0)), g.view(1, 1, 1, -1), padding=(0, k // 2))[:, 0].permute(1, 2, 0); den = bl(ok[..., None]); dl = bl((nc - N) * ok[..., None]) / (den + .02 * g.sum() ** 2); N = F.normalize(N + dl, dim=2)
        # a wrong outline (chair seen from behind, trunks in front) is not used
        inside = F.avg_pool2d((hit & (X.view(h_, w_, 3)[..., 2] > CF['base'])).float()[None, None], 2 * int(px * .7) + 1, 1, int(px * .7))[0, 0] > .995; bad = F.max_pool2d((inside & (fg < .5)).float()[None, None], 2 * int(px) + 1, 1, int(px))[0, 0] > 0; rows = (~(F.max_pool2d((inside & (fg < .5)).float()[None, None], 8 * int(px) + 1, 1, 4 * int(px))[0, 0] > 0)); outm = (fg < .04) & rows; near = F.max_pool2d(hit.float()[None, None], 2 * int(px * 1.5) + 1, 1, int(px * 1.5))[0, 0] > 0
        w_n = (fg.clamp(0, 1) if True else 1) * torch.where(cf > .3, (agree.clamp(0, 1) + .2).clamp(0, 1), .6 * torch.ones_like(fg)); a = nc[..., 2]; use = near & ((fg > .5) | (hit & ~rows));  wn = torch.where(fg > .5, w_n, .5 * w_n.clamp(min=.4)) * use; i = torch.nonzero((near & pick).view(-1)).ravel()
        if len(i) < 400: continue
        D.append(dict(n=n, v=v, o=o[0].clone(), d=d[i].half() * 1., df=d[i], N=(N.view(-1, 3)[i] @ T(v[0])), wn=wn.view(-1)[i], out=outm.view(-1)[i], inn=(fg > .97).view(-1)[i], px=v[4] / float(th.view(h_, w_)[hit].median()))); D[-1].pop('d')
        print(n, 'px/m', round(D[-1]['px']), 'rays', len(i), 'agree', round(float(agree[cf > .5].mean()), 3), 'outline used', round(float((outm & near).sum() / near.sum()), 3), 'wrong', round(float((inside & (fg < .5)).float().sum() / inside.float().sum().clamp(min=1)), 3), flush=True); del N, nc, X, o, d
    pw = np.array([len(q['df']) * min(q['px'] / 250, 1.6) ** 1.0 for q in D]); pw /= pw.sum(); S = blur(G0, .8); cur = vox; rg = np.random.default_rng(2); KK, CC = K0 * (C0 > 0), C0
    for v2, its, lr in ([(8, 500, .10), (5, 700, .08)] + ([(fin, 700, .06)] if fin < 5 else []) if BOX is None else [(max(4, fin), ITS // 3, LR), (fin, ITS, LR)]):
        v2 /= 1000; S = tidy(resample(S, cur, v2), v2, sdf=v2 > .0045) if BOX is None else resample(S, cur, v2); cur = v2; ob = observed(D, Grid(S, org, v2), lo, hi, v2); Kd, Cd = resample(K0, vox, v2, list(S.shape)), resample(C0, vox, v2, list(S.shape)); S = torch.nn.Parameter(S); G = Grid(S, org, v2); m1, m2 = torch.zeros_like(S), torch.zeros_like(S); po = max(2, int(round(.016 / v2))); cd = F.avg_pool3d(Cd[None, None], po); kd = F.avg_pool3d((Kd * Cd)[None, None], po) / cd.clamp(min=1e-3); fz = F.avg_pool3d((Cd * (Kd.abs() < .012))[None, None], po); t_ = time.time(); print('grid', tuple(S.shape), 'pool', po, flush=True); logs = []
        for it in range(its):
            n = 90000 if v2 > .004 or BOX is not None else 70000; j = rg.choice(len(D), 6, p=pw, replace=False); L = 0; P = []
            for a in j:
                q = D[a]; i = torch.randint(len(q['df']), (n // 6,), device=dev); P.append((q['o'].expand(len(i), 3), q['df'][i], q['N'][i], q['wn'][i], q['out'][i], q['inn'][i]))
            o, d, N, wn, om, im = [torch.cat(x) for x in zip(*P)]; hit, th, mn, tm = cast(G, o, d, lo, hi, v2 * 1.4); X = o + d * th[:, None]; h = hit & (wn > 0) & (X[:, 2] > .0); x = X[h]; g0 = Grid.grad(G, x); nn = F.normalize(g0, dim=1); off = (torch.rand(len(x), 1, device=dev) * 3 - 1.5) * v2; n2 = F.normalize(G.grad(x + nn.detach() * off), dim=1); gz = ((-(d[h] * N[h]).sum(1)) / .35).clamp(0, 1); ww = wn[h] * gz; e1 = 1 - (nn * N[h]).sum(1); e2 = 1 - (n2 * N[h]).sum(1); rb = lambda e: e / (1 + e / .35).detach(); ln = (ww * (rb(e1) + .6 * rb(e2))).sum() / ww.sum().clamp(min=1)
            k = om & (mn < v2 * .5); xo = (o + d * tm[:, None])[k]; lo_ = F.relu(v2 * .6 - G(xo)).sum() / v2 / max(int(om.sum()), 1) if k.any() else 0.; k = im & ~hit & (mn < .06); xi = (o + d * tm[:, None])[k]; li = F.relu(G(xi) + v2 * .3).sum() / v2 / max(int(im.sum()), 1) if k.any() else 0.
            ds = F.avg_pool3d(S[None, None], po) - kd; ld = (fz * (ds * ds / (.0025 ** 2)).clamp(max=9)).sum() / fz.sum()
            z0 = int(rg.integers(0, max(S.shape[0] - 96, 1))); s = S[z0:z0 + 96]; bd = (s.detach()[1:-1, 1:-1, 1:-1].abs() < 5 * v2); gx, gy, gz_ = (s[1:-1, 1:-1, 2:] - s[1:-1, 1:-1, :-2]) / 2 / v2, (s[1:-1, 2:, 1:-1] - s[1:-1, :-2, 1:-1]) / 2 / v2, (s[2:, 1:-1, 1:-1] - s[:-2, 1:-1, 1:-1]) / 2 / v2; le = (((gx * gx + gy * gy + gz_ * gz_ + 1e-9).sqrt() - 1) ** 2 * bd).sum() / bd.sum().clamp(min=1); lap = (s[2:, 1:-1, 1:-1] + s[:-2, 1:-1, 1:-1] + s[1:-1, 2:, 1:-1] + s[1:-1, :-2, 1:-1] + s[1:-1, 1:-1, 2:] + s[1:-1, 1:-1, :-2] - 6 * s[1:-1, 1:-1, 1:-1]) / v2; wl = 1 + 9 * (1 - ob[z0:z0 + 96][1:-1, 1:-1, 1:-1].float()); ll = (lap.abs() * bd * wl).sum() / bd.sum().clamp(min=1)
            L = 8 * ln + 1.5 * lo_ + 1.5 * li + .06 * ld + .15 * le + .03 * ll; g, = torch.autograd.grad(L, S)
            with torch.no_grad():
                g = blur(g, (1.0 if it < its * .6 else .7) if BOX is None else BL); m1.mul_(.9).add_(g, alpha=.1); m2.mul_(.98).addcmul_(g, g, value=.02); r = lr * v2 * min(1, it / 30) * (1 - .85 * max(0, it / its - .5) * 2); mm = blur(m2, 2.0) if it % 10 == 0 or it < 20 else mm; S -= r * (m1 / (mm.sqrt() + 1e-3 * mm.sqrt().max() + 1e-20)).clamp(-3, 3); S.clamp_(-.06, .06)
            if it % 100 == 0 or it == its - 1: print(it, 'direction', round(float(ln.detach()), 4), 'outside', round(float(lo_), 4), 'inside', round(float(li), 4), 'stereo', round(float(ld), 3), 'eik', round(float(le), 3), 'lap', round(float(ll), 3), 's', round(time.time() - t_), flush=True)
        S = tidy(S.detach(), v2, False) if BOX is None else S.detach(); del m1, m2, G; torch.cuda.empty_cache(); np.savez(out, S=S.cpu().numpy().astype('f4'), C=Cd.cpu().numpy().astype('f2'), org=org, vox=v2)
if __name__ == '__main__': main()
