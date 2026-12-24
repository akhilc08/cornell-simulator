"""Puts the read form (folds, eyes, fingers) into a measured surface.  Darkroom, torch:
   ./py refine.py white in.npz out.npz <mm> x0,x1,y0,y1,z0,z1 [rounds] [reach mm]
Per round: which photographs see each point -> one agreed direction per point, sharp and frontal views first -> the distance grid whose slope is that direction, held to the measured
surface beyond `reach` (screened Poisson, solved with conjugate gradients in a band round the surface) -> outlines of the photographs add what sticks out and take what does not belong."""
import sys, os, numpy as np, torch, torch.nn.functional as F
a = sys.argv; w, src, out, mm = a[1], a[2], a[3], float(a[4]); BX = np.array([float(v) for v in a[5].split(',')]).reshape(3, 2); RD = int(a[6]) if len(a) > 6 else 5; REACH = float(a[7]) / 1000 if len(a) > 7 else .035; SFS = float(a[8]) if len(a) > 8 else 0.; sys.argv = ['x', w, 'a', 'b']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from fit import *; import fit; src, out = a[2], a[3]
VW = dict(white=lambda n: .08 if n[0] == '0' or n in ('1742', '1748', '1749', '3425') else .3 if n in ('1752', '3424', '1770', '2763', '2764', '2765', '2769') else 1., ezra=lambda n: 1. if n in ('2533', '2534', '2535', '2536', '2538', '2540', '2543', '5497', '5498', '4140') else 0. if n == '2542' else .25 if n in ('1539', '3914', '5501', '5502', '1859') else .06)[w]
LEAD = dict(white=('3426',), ezra=())[w] if a[4] in ('1.8', '1.5') else ()
import cv2, glob
def strands(Q):
    """How far fine light and dark counts as form at a point: hair and beard yes, skin hardly, cloth a little."""
    x, y, z = Q.unbind(-1); up = lambda a, b, v: ((v - a) / (b - a)).clamp(0, 1)
    if w == 'white': head = up(1.68, 1.72, z); skin = up(.24, .20, x) * up(1.80, 1.825, z) * up(2.02, 1.985, z + .45 * (y - .06).clamp(min=0) - .5 * (.0 - y).clamp(min=0)); hand = (((x + .27) / .14).abs() < 1) & (((y + .44) / .13).abs() < 1) & (z > .98) | (((x + .27) / .2).abs() < 1) & (((y - .10) / .22).abs() < 1) & (z > 1.0) & (z < 1.28); return torch.where(head > .5, 1 - .8 * skin, .38 + .5 * hand.float())
    hz = HZ; head = up(hz - .19, hz - .16, z); skin = up(.30, .335, x) * up(hz - .085, hz - .06, z) * up(hz + .105, hz + .085, z); return torch.where(head > .5, 1 - .8 * skin, .38 * torch.ones_like(x))
HZ = 2.69
def shade(l, nc, H):
    """Direction of light in a photograph (from its own surface) and the fine relief that the light shows, as a tilt along that direction."""
    I = l['I']; m = (H & (l['fg'] > .6)); 
    if int(m.sum()) < 400: return None
    A = torch.cat([nc[m], torch.ones_like(nc[m][:, :1])], 1); y = I[m]; ok = y < .97; c = torch.linalg.lstsq(A[ok], y[ok][:, None]).solution[:, 0]; b = c[:2]; q = float(b.norm()) / float(y[ok].std() + 1e-4); b = b / b.norm().clamp(min=1e-5); f = lambda a, s: T(cv2.GaussianBlur(a.cpu().numpy(), (0, 0), s)); s = max(l['pm'] * .013, 1.2); mf = m.float(); lo_ = f(I * mf, s) / (f(mf, s) + .02); hp = ((I - lo_) / (lo_ + .08)).clamp(-.8, .8) * mf; hp = f(hp, .55); return (hp[..., None] * b).float(), q
def follow(N, nc, ok, pm):
    """Small shifts between a photograph and the present surface (camera a pixel off, depth a centimetre off) are taken out before its reading is used."""
    A, Bq = [((q * .5 + .5) * 255).clamp(0, 255).byte().cpu().numpy() for q in (nc, N)]; k = max(1, int(round(420 / max(A.shape[0], 1)))) if A.shape[0] < 420 else 1; A, Bq = [cv2.resize(q, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC) for q in (A, Bq)]; m = ok.cpu().numpy().astype('u1'); m = cv2.resize(m, (A.shape[1], A.shape[0]), interpolation=cv2.INTER_NEAREST); mm_ = cv2.GaussianBlur(m.astype('f4'), (0, 0), 4 * k) + 1e-3; D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); fl = np.zeros((*A.shape[:2], 2), 'f4')
    for c in range(2): a_, b_ = [np.where(m > 0, q[..., c], 128).astype('u1') for q in (A, Bq)]; fl += D.calc(a_, b_, None) / 2
    sg = max(pm * .03 * k, 2.); fl = cv2.GaussianBlur(fl * m[..., None], (0, 0), sg) / (cv2.GaussianBlur(m.astype('f4'), (0, 0), sg)[..., None] + .05); lim = 2.5 * k; fl = np.clip(fl, -lim, lim); yy, xx = np.mgrid[:A.shape[0], :A.shape[1]].astype('f4'); fl = cv2.resize(fl, (N.shape[1], N.shape[0]), interpolation=cv2.INTER_AREA) / k; yy, xx = np.mgrid[:N.shape[0], :N.shape[1]].astype('f4'); return T(cv2.remap(N.cpu().numpy(), xx + fl[..., 0], yy + fl[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)), float(np.abs(fl).mean())
def redist(S, vox, n=24):
    s0 = S.clone(); sg = s0 / (s0 * s0 + vox * vox).sqrt()
    for _ in range(n):
        P = F.pad(S[None, None], (1,) * 6, mode='replicate')[0, 0]; c = S; g = 0
        for k in range(3):
            sl = [slice(1, -1)] * 3; lo_ = list(sl); hi_ = list(sl); lo_[k] = slice(0, -2); hi_[k] = slice(2, None); m, p = c - P[tuple(lo_)], P[tuple(hi_)] - c; pos = torch.maximum(m.clamp(min=0) ** 2, p.clamp(max=0) ** 2); neg = torch.maximum(m.clamp(max=0) ** 2, p.clamp(min=0) ** 2); g = g + torch.where(s0 > 0, pos, neg)
        S = S - .4 * sg * (g.sqrt() - vox)
    return S.clamp(-.05, .05)
H_ = os.path.expanduser('~/scratch/monuments')
def main():
    z = np.load(src); v = mm / 1000; big = Grid(T(z['S']), z['org'], float(z['vox'])); org = BX[:, 0]; n = np.ceil((BX[:, 1] - BX[:, 0]) / v).astype(int) + 1; ax = [torch.arange(int(q), device=dev) * v + float(o) for q, o in zip(n, org)]; S = torch.empty((n[2], n[1], n[0]), device=dev)
    for k in range(0, n[2], 32): Z, Y, X = torch.meshgrid(ax[2][k:k + 32], ax[1], ax[0], indexing='ij'); S[k:k + 32] = big(torch.stack([X, Y, Z], -1))
    lo, hi = T(org) + v, T(BX[:, 1]) - v; La, Ha = big.org + .002, big.org + (big.n - 1) * big.vox - .002; S = redist(S, v)
    if w == 'ezra' and BX[2, 1] > 2.9:                                                                                  # a skull behind the face, so that thin places do not break through
        for k in range(0, n[2], 32): Z, Y, X = torch.meshgrid(ax[2][k:k + 32], ax[1], ax[0], indexing='ij'); e = torch.stack([(X - .285) / .112, (Y + .12) / .088, (Z - 2.685) / .150], -1); S[k:k + 32] = torch.minimum(S[k:k + 32], (e.norm(dim=-1) - 1) * .088)
        S = redist(S, v)
    S0 = S.clone(); V = cams(w); L = []; print('grid', tuple(S.shape), flush=True)
    for nm, c in V.items():                                                                                          # the pictures' windows onto this part
        f = f'{B}/{w}/n_{nm}.npz'
        if not os.path.exists(f): continue
        k = np.array(np.meshgrid(*BX)).reshape(3, -1).T @ c[0].T + c[1]
        if (k[:, 2] < .3).any(): k = k[k[:, 2] > .3]
        if len(k) == 0: continue
        u, y = k[:, 0] / k[:, 2] * c[4] + c[6], k[:, 1] / k[:, 2] * c[5] + c[7]; x0, x1, y0, y1 = int(max(u.min(), 0)), int(min(u.max(), c[2])), int(max(y.min(), 0)), int(min(y.max(), c[3]))
        if x1 - x0 < 24 or y1 - y0 < 24: continue
        q = np.load(f); N = T(q['N'][y0:y1, x0:x1]) * T([1, -1, -1]); fg = T(q['fg'][y0:y1, x0:x1]); yy, xx = torch.meshgrid(torch.arange(y0, y1, device=dev).float(), torch.arange(x0, x1, device=dev).float(), indexing='ij'); o, d = rays(c, xx.reshape(-1), yy.reshape(-1)); H, D = [], []
        for i in range(0, len(o), 150000): r = cast(big, o[i:i + 150000], d[i:i + 150000], La, Ha, .005); H.append(r[0]); D.append(r[1])
        H, D = torch.cat(H), torch.cat(D); P = o + d * D[:, None]; ins = H & (P > lo).all(1) & (P < hi).all(1); pm = c[4] / float(np.median(k[:, 2])); L.append(dict(nm=nm, c=c, x0=x0, y0=y0, h=y1 - y0, w=x1 - x0, N=N / N.norm(dim=2, keepdim=True).clamp(min=1e-5), I=T(cv2.cvtColor(cv2.imread(glob.glob(f'{H_}/{w}/dense/images/{nm}*')[0]), cv2.COLOR_BGR2GRAY)[y0:y1, x0:x1].astype('f4') / 255) ** 2.0, fg=fg, o=o[0].clone(), d=d, occ=(H & ~ins & (D < 1e8)).view(y1 - y0, x1 - x0), D0=D.view(y1 - y0, x1 - x0), pm=pm, W=VW(nm) * min(pm / 250, 1.6) ** 2.2))
    print('photographs', len(L), flush=True); R9 = [T(l['c'][0]) for l in L]; tt = [T(l['c'][1]) for l in L]
    for rd in range(RD):
        G = Grid(S, org, v); acc, wa = None, None; band = S.abs() < 5 * v; ix = band.nonzero(); X = torch.stack([ax[0][ix[:, 2]], ax[1][ix[:, 1]], ax[2][ix[:, 0]]], 1); sv = S[band]; g = torch.cat([F.normalize(G.grad(X[i:i + 4000000]), dim=1) for i in range(0, len(X), 4000000)]); P = X - g * sv[:, None]; acc = torch.zeros_like(X); wa = torch.zeros(len(X), device=dev); wx = torch.zeros(len(X), device=dev); out_n = torch.zeros(len(X), device=dev); inn = torch.zeros_like(S); inw = torch.zeros_like(S); ag = []; shf = []
        for l, R, t in zip(L, R9, tt):
            c = l['c']; h_, w_ = l['h'], l['w']; H, D, mn, tm = [torch.cat(q) for q in zip(*[cast(G, l['o'].expand(len(e), 3), e, lo, hi, v * 1.5) for e in l['d'].split(120000)])]; Q = l['o'] + l['d'] * D[:, None]; zc = (Q @ R.T + t)[:, 2].view(h_, w_); H = H.view(h_, w_) & ~l['occ']; nc = F.normalize(G.grad(Q), dim=1) @ R.T; nc = nc.view(h_, w_, 3) * H[..., None]
            Nr = l['N']; 
            if rd >= 2 and l['nm'] not in LEAD and l['W'] > .02: Nr, sh = follow(Nr, nc, H & (l['fg'] > .3), l['pm']); shf.append(sh)
            if SFS > 0 and l['W'] > .2:
                sh_ = shade(l, nc, H)
                if sh_ is not None and sh_[1] > .25: kq = strands(Q).view(h_, w_)[..., None]; Nr = F.normalize(Nr + torch.cat([sh_[0], torch.zeros_like(sh_[0][..., :1])], 2) * kq * SFS, dim=2)
            s = max(l['pm'] * REACH * 1.1, 4); k = int(2.5 * s) * 2 + 1; e = torch.exp(-(torch.arange(k, device=dev) - k // 2).float() ** 2 / 2 / s / s); e /= e.sum(); bl = lambda q: F.conv2d(F.conv2d(q.permute(2, 0, 1)[:, None], e.view(1, 1, -1, 1), padding=(k // 2, 0)), e.view(1, 1, 1, -1), padding=(0, k // 2))[:, 0].permute(1, 2, 0); ok = (H & (l['fg'] > .3) & ((nc * Nr).sum(2) > .2)).float()[..., None]; N = F.normalize(Nr + bl((nc - Nr) * ok) / (bl(ok) + .03), dim=2)
            C = P @ R.T + t; u, y = C[:, 0] / C[:, 2] * c[4] + c[6] - .5 - l['x0'], C[:, 1] / C[:, 2] * c[5] + c[7] - .5 - l['y0']; gr = torch.stack([(u + .5) / w_ * 2 - 1, (y + .5) / h_ * 2 - 1], -1)[None, None]; inside = (u > 0) & (u < w_ - 1) & (y > 0) & (y < h_ - 1); sm = lambda q, m='bilinear': F.grid_sample(q[None, None].float() if q.ndim == 2 else q.permute(2, 0, 1)[None], gr, align_corners=False, mode=m, padding_mode='border')[0, :, 0].T
            dz = sm(torch.where(H, zc, torch.full_like(zc, 99.)), 'nearest')[:, 0]; nn = sm(N) @ R; vd = F.normalize(l['o'] - P, dim=1); cs = (g * vd).sum(1); cn = (nn * vd).sum(1); f = sm(l['fg'])[:, 0]; dot = (nn * g).sum(1); vis = inside & ((dz - C[:, 2]).abs() < .012 + 2 * v) & (cs > .08) & (cn > -.05); ww = vis * l['W'] * cs.clamp(0, 1) ** 1.3 * (.35 + .65 * f) * (dot > .0) * torch.where(P[:, 2] < .21, .3, 1.); wp = ww ** 3.5 * (1. if l['nm'] not in LEAD else 12.); acc += nn * wp[:, None]; wa += wp; wx = torch.maximum(wx, ww); ag.append(float(dot[vis].mean()) if vis.any() else 0)
            # outlines
            cv = X @ R.T + t; u, y = cv[:, 0] / cv[:, 2] * c[4] + c[6] - .5 - l['x0'], cv[:, 1] / cv[:, 2] * c[5] + c[7] - .5 - l['y0']; gr = torch.stack([(u + .5) / w_ * 2 - 1, (y + .5) / h_ * 2 - 1], -1)[None, None]; ins = (u > 1) & (u < w_ - 2) & (y > 1) & (y < h_ - 2); px = int(l['pm'] * .05); hh = l['D0'] < 1e8; full = (H | l['occ']); deep = F.avg_pool2d(full.float()[None, None], 2 * int(px * .6) + 1, 1, int(px * .6))[0, 0] > .99; bad = (F.max_pool2d((deep & (l['fg'] < .5)).float()[None, None], 4 * px + 1, 1, 2 * px)[0, 0] > 0); om = ((l['fg'] < .06) & ~bad).float()
            out_n += ins * (sm(om)[:, 0] > .97) * (X[:, 2] > .23) * l['W']
            m = ((l['fg'] > .95) & ~full & ~F.max_pool2d(bad.float()[None, None], 3, 1, 1)[0, 0].bool()).view(-1) & (mn < .03) & (mn > 0) & (l['W'] > .25)
            if m.any(): q = l['o'] + l['d'][m] * tm[m][:, None]; i = ((q - T(org)) / v).round().long(); inw.index_put_((i[:, 2].clamp(0, n[2] - 1), i[:, 1].clamp(0, n[1] - 1), i[:, 0].clamp(0, n[0] - 1)), torch.full((len(i),), float(l['W']), device=dev), accumulate=True)
        conf = (wx / .35).clamp(0, 1); own = F.normalize(torch.stack([blur((S if True else S), 2.0)[tuple(ix.T)]] * 1, 1), dim=1) if False else g; Sb = Grid(blur(S, 1.6), org, v); gs = torch.cat([F.normalize(Sb.grad(q), dim=1) for q in P.split(4000000)]); Nt = F.normalize(acc / wa.clamp(min=1e-9)[:, None] * conf[:, None] + gs * (1 - conf[:, None]) * .5, dim=1)
        NN = torch.zeros((3, *S.shape), device=dev); NN[:, band] = Nt.T; Wn = torch.zeros_like(S); Wn[band] = .25 + .75 * conf; inb = blur(inw, 1.2); tgt = blur(S0 if rd < 2 else .5 * (S0 + S), .1) if False else S0.clone(); lam = torch.full_like(S, (v / REACH) ** 2); ob = torch.zeros_like(S); ob[band] = (out_n > .5).float(); cut = (ob > 0) & (S < 1.2 * v); tgt[cut] = torch.maximum(S[cut], torch.zeros_like(S[cut])) + 1.2 * v; lam[cut] = .12; add = (inb > .02) & band & ~cut; tgt[add] = torch.minimum(S[add], torch.zeros_like(S[add])) - 1.0 * v; lam[add] = .12; nob = band & (Wn < .4); lam[nob] = (v / REACH) ** 2 * .3
        M = band.float(); E = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
        def ends(q, k): s1 = [slice(None)] * 3; s2 = list(s1); s1[k] = slice(0, -1); s2[k] = slice(1, None); return q[tuple(s1)], q[tuple(s2)]
        we = []; rhs = lam * tgt * M
        for k, comp in ((0, 2), (1, 1), (2, 0)):
            a0, a1 = ends(Wn, k); m0, m1 = ends(M, k); e = .5 * (a0 + a1) * ((m0 + m1) > 0) * torch.where((m0 * m1) > 0, 1., .5); n0, n1 = ends(NN[comp], k); t_ = torch.where(m0 * m1 > 0, .5 * (n0 + n1), n0 + n1) * v; we.append(e); x0, x1 = ends(rhs, k); x0 -= e * t_; x1 += e * t_
        def Ax(x):
            r = lam * x
            for k in range(3): p0, p1 = ends(x, k); d = we[k] * (p1 - p0); r0, r1 = ends(r, k); r0 -= d; r1 += d
            return r * M
        fixed = S * (1 - M); b = rhs * M
        for k in range(3): p0, p1 = ends(fixed, k); d = we[k] * (p1 - p0); b0, b1 = ends(b, k); b0 += d; b1 -= d
        b *= M; x = S * M; r = b - Ax(x); dia = lam.clone()
        for k in range(3): r0, r1 = ends(dia, k); r0 += we[k]; r1 += we[k]
        zr = r / dia; p = zr.clone(); rz = (r * zr).sum(); r00 = float(rz)
        for it in range(260):
            q = Ax(p); al = rz / (p * q).sum().clamp(min=1e-20); x += al * p; r -= al * q; zr = r / dia; r2 = (r * zr).sum()
            if float(r2) < r00 * 1e-7: break
            p = zr + r2 / rz * p; rz = r2
        mv = (x - S)[band].abs(); S = torch.where(band, x, S); S = redist(S, v, 14); print('round', rd, 'agree', round(float(np.mean([q for q in ag if q])), 3), 'seen', round(float((conf > .3).float().mean()), 3), 'moved mm', round(float(mv.mean()) * 1000, 2), 'cut', int(cut.sum()), 'added', int(add.sum()), 'steps', it, 'shift px', round(float(np.mean(shf)), 2) if shf else 0, flush=True); del NN, we, Wn, lam, tgt, rhs, b, x, r, p, zr, dia
    np.savez(out, S=S.cpu().numpy().astype('f4'), org=org, vox=v)
main()
