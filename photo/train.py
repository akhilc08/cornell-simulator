"""Gaussian splat of the Arts Quad under snow, 5 and 6 March 2010 (environment: ~/opt/bin/sp).
One geometry, three sets of colour: 5 March afternoon is the memory that ships, 6 March morning and evening mostly help the shape.
Photographs are explained as radiance x exposure (from EXIF, gently corrected) x lens falloff + flare, through one learned camera curve,
so clouds of half-transparent splats are not needed to explain exposure changes. Ground depth comes from the lidar, sky is a separate map.
train.py --name a --steps 30000 --cap 2500000 [--long 1600]"""
import sys, os, time, json, argparse, numpy as np, torch, cv2, threading, queue, math
import torch.nn.functional as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gsplat import rasterization, MCMCStrategy
Q = os.path.expanduser("~/data/quad"); dev = "cuda"; C0 = .28209479177387814
def srgb2lin(x): return torch.where(x <= .04045, x / 12.92, ((x.clamp(min=.04045) + .055) / 1.055) ** 2.4)
def lin2srgb(x): return torch.where(x <= .0031308, x * 12.92, 1.055 * x.clamp(min=.0031308) ** (1 / 2.4) - .055)
def sh_rest(d):
    x, y, z = d.unbind(-1); return torch.stack([-.4886025 * y, .4886025 * z, -.4886025 * x, 1.0925485 * x * y, -1.0925485 * y * z, .3153916 * (3 * z * z - 1), -1.0925485 * x * z, .5462742 * (x * x - y * y)], -1)
def gauss(k=11, s=1.5): g = torch.exp(-(torch.arange(k, device=dev) - k // 2).float() ** 2 / (2 * s * s)); return g / g.sum()
G1 = gauss()
def blur(x): c = x.shape[1]; return F.conv2d(F.conv2d(x, G1.view(1, 1, 1, -1).expand(c, 1, 1, -1), padding=(0, 5), groups=c), G1.view(1, 1, -1, 1).expand(c, 1, -1, 1), padding=(5, 0), groups=c)
def ssim_map(a, b): ma, mb = blur(a), blur(b); va, vb, ab = blur(a * a) - ma * ma, blur(b * b) - mb * mb, blur(a * b) - ma * mb; return ((2 * ma * mb + 1e-4) * (2 * ab + 9e-4)) / ((ma * ma + mb * mb + 1e-4) * (va + vb + 9e-4))
class Ground:
    def __init__(s):
        from align_lidar import DTM; d = DTM(); s.a, s.b = d.t * (-400., 600.); c0, r0 = int(s.a), int(s.b); c1, r1 = (int(v) for v in d.t * (500., -400.)); s.z = torch.tensor(d.a[r0:r1, c0:c1], device=dev)[None, None].float(); s.x0, s.y0 = d.t.__invert__() * (c0, r0); s.w, s.h = (c1 - c0) * .5, (r1 - r0) * .5
    def __call__(s, x, y): g = torch.stack([(x - s.x0) / s.w * 2 - 1, (s.y0 - y) / s.h * 2 - 1], -1); return F.grid_sample(s.z, g.view(1, 1, -1, 2), align_corners=False, padding_mode="border").view(x.shape)
    def depth(s, K, R, t, W, H, k=8):
        """Distance along the optical axis to the lidar ground for every k-th pixel; nan where the ray misses or goes past 120 m."""
        y, x = torch.meshgrid(torch.arange(k // 2, H, k, device=dev) + .5, torch.arange(k // 2, W, k, device=dev) + .5, indexing="ij"); d = torch.stack([(x - K[1]) / K[0], (y - K[2]) / K[0], torch.ones_like(x)], -1) @ R; C = -R.T @ t; lo = torch.full_like(x, .6); hit = torch.zeros_like(x, dtype=torch.bool); z = lo.clone()
        for i in range(90):
            p = C + z[..., None] * d; below = p[..., 2] < s(p[..., 0], p[..., 1]) + .12; new = below & ~hit; hit |= new; lo = torch.where(hit, lo, z); z = torch.where(hit, z, z * 1.06 + .02)
        for i in range(14): m = (lo + z) / 2; p = C + m[..., None] * d; below = p[..., 2] < s(p[..., 0], p[..., 1]) + .12; z = torch.where(below, m, z); lo = torch.where(below, lo, m)
        return torch.where(hit & (z < 120), z, torch.nan)
class Views:
    def __init__(s, long=1600, sessions=(0, 1, 2)):
        z = np.load(f"{Q}/views.npz"); k = np.isin(z["session"], sessions); s.name = z["name"][k]; s.ses = z["session"][k]; s.K = z["K"][k].copy(); s.wh = z["wh"][k].copy(); s.ev = z["ev"][k]; s.R = z["R"][k]; s.t = z["t"][k]; s.date = z["date"][k]; s.long = long; s.n = len(s.name); s.f = np.minimum(1., long / s.wh.max(1)); s.fnum = z["fnum"][k]
        s.C = -np.einsum("nji,nj->ni", s.R, s.t); ev = s.ev.copy(); med = np.nanmedian(ev[s.ses == 0]) if (s.ses == 0).any() else np.nanmedian(ev); s.lg = np.where(np.isnan(ev), 0, (ev - med) * math.log(2)); s.img = [None] * s.n; s.seg = [None] * s.n
        from concurrent.futures import ThreadPoolExecutor
        def rd(i):
            b = f"{Q}/und/{s.name[i][:-4]}"; im = cv2.imread(b + ".jpg"); g = cv2.imread(b + ".png", 0); W, H = (s.wh[i] * s.f[i]).round().astype(int)
            if s.f[i] < 1: im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA); g = cv2.resize(g, (W, H), interpolation=cv2.INTER_NEAREST)
            s.K[i] = s.K[i] * [W / s.wh[i][0], W / s.wh[i][0], H / s.wh[i][1]]; s.wh[i] = W, H; s.img[i] = torch.from_numpy(im[:, :, ::-1].copy()); s.seg[i] = torch.from_numpy(g)
        with ThreadPoolExecutor(16) as ex: list(ex.map(rd, range(s.n)))
class Photo(torch.nn.Module):
    """How this camera turned light into a JPEG: exposure per picture, falloff, flare and one response curve."""
    def __init__(s, v):
        super().__init__(); n = v.n; s.lg0 = torch.tensor(v.lg, device=dev, dtype=torch.float32); s.dg = torch.nn.Parameter(torch.zeros(n, 3, device=dev)); s.fl = torch.nn.Parameter(torch.zeros(n, 3, 4, 6, device=dev)); s.vg = torch.nn.Parameter(torch.zeros(n, 2, device=dev)); s.lo, s.hi, s.k = -9., 3., 72
        e = torch.linspace(s.lo, s.hi, s.k, device=dev); x = 2 ** e; y = lin2srgb(1 - torch.exp(-1.15 * x)); s.y0 = torch.nn.Parameter(y[:1].log().expand(3, 1).clone()); s.dy = torch.nn.Parameter((y[1:] - y[:-1]).clamp(min=1e-5).log().expand(3, -1).clone()); s.dp = torch.nn.Parameter(torch.zeros(n, 6, device=dev))
    def curve(s, L):
        """L: (3,H,W) exposure. Piecewise linear in the logarithm of exposure, always rising."""
        c = torch.cat([s.y0.exp(), s.y0.exp() + s.dy.exp().cumsum(1)], 1); u = ((torch.log2(L.clamp(min=2 ** s.lo * 1.001)) - s.lo) / (s.hi - s.lo) * (s.k - 1)).clamp(0, s.k - 1.001); i = u.long(); f = u - i; q = c.gather(1, i.view(3, -1)).view_as(L); r = c.gather(1, i.view(3, -1) + 1).view_as(L); return q + (r - q) * f
    def forward(s, i, L, K):
        H, W = L.shape[1:]; y, x = torch.meshgrid(torch.linspace(-1, 1, H, device=dev) * H / W, torch.linspace(-1, 1, W, device=dev), indexing="ij"); r2 = (x * x + y * y) / 1.44; vg = 1 - torch.nn.functional.softplus(s.vg[i, 0] - 3) * r2 - torch.nn.functional.softplus(s.vg[i, 1] - 4) * r2 * r2
        fl = F.interpolate(F.relu(s.fl[i:i + 1] * .1), (H, W), mode="bicubic", align_corners=True)[0]; return s.curve((L * vg + fl.clamp(min=0)) * (s.lg0[i] + s.dg[i]).exp()[:, None, None])
    def pose(s, i, R, t):
        w, d = s.dp[i, :3] * .01, s.dp[i, 3:] * .1; a = w.norm() + 1e-9; k = w / a; Kx = torch.stack([torch.stack([torch.zeros_like(a), -k[2], k[1]]), torch.stack([k[2], torch.zeros_like(a), -k[0]]), torch.stack([-k[1], k[0], torch.zeros_like(a)])]); E = torch.eye(3, device=dev) + torch.sin(a) * Kx + (1 - torch.cos(a)) * Kx @ Kx; V = torch.eye(4, device=dev); return torch.cat([torch.cat([E @ R, (E @ t + d)[:, None]], 1), V[3:]], 0)
class Sky(torch.nn.Module):
    def __init__(s, n=3): super().__init__(); s.m = torch.nn.Parameter(torch.tensor([.45, .62, .85], device=dev).view(1, 3, 1, 1).expand(n, 3, 24, 96).clone())
    def forward(s, ses, d):
        az = torch.atan2(d[..., 0], d[..., 1]) / math.pi; el = torch.asin(d[..., 2].clamp(-1, 1)) / (math.pi / 2); g = torch.stack([az, 1 - 2 * ((el + .1) / 1.1).clamp(0, 1)], -1); m = F.pad(s.m[ses:ses + 1], (1, 1, 0, 0), mode="circular"); g = torch.stack([g[..., 0] * 96 / 98, g[..., 1]], -1); return srgb2lin(F.grid_sample(m, g[None], mode="bicubic", padding_mode="border", align_corners=False)[0].clamp(min=0))
def colours(P, C, ses):
    d = F.normalize(P["means"].detach() - C, dim=-1); c = .5 + C0 * P["sh0"] + (P["shN"] * sh_rest(d)[..., None]).sum(1)
    if ses: c = c + C0 * P["dses"][:, ses - 1]
    return srgb2lin(c.clamp(min=0))
def render(P, V, K, W, H, ses, depth=False, scale=1.):
    C = -V[:3, :3].T @ V[:3, 3]; Km = torch.tensor([[K[0], 0, K[1]], [0, K[0], K[2]], [0, 0, 1.]], device=dev); r, a, info = rasterization(P["means"], P["quats"], P["scales"].exp(), P["opacities"].sigmoid(), colours(P, C.detach(), ses), V[None], Km[None], W, H, near_plane=.15, packed=True, render_mode="RGB+ED" if depth else "RGB", eps2d=.3); return r[0], a[0, ..., 0], info
def rays(K, V, W, H): y, x = torch.meshgrid(torch.arange(H, device=dev) + .5, torch.arange(W, device=dev) + .5, indexing="ij"); return F.normalize(torch.stack([(x - K[1]) / K[0], (y - K[2]) / K[0], torch.ones_like(x)], -1) @ V[:3, :3], dim=-1)
def init_points(gr, v, extra=None, nfac=1300000):
    """Sparse points of the photographs, lidar on roofs and ground, and a thin far shell for the hills."""
    from align_lidar import lidar; z = np.load(f"{Q}/sfm/cams.npz", allow_pickle=True); q = (z["track"] >= 3) & (z["err"] < 1.6); X = [z["X"][q]]; rgb = [z["rgb"][q] / 255.]; rng = np.random.default_rng(0)
    if extra and os.path.exists(extra): e = np.load(extra); j = rng.permutation(len(e["X"]))[:nfac]; X.append(e["X"][j]); rgb.append(e["rgb"][j] / 255.)      # walls from the straightened facades
    L, K = lidar(); zt = gr(torch.tensor(L[:, 0], device=dev).float(), torch.tensor(L[:, 1], device=dev).float()).cpu().numpy(); h = L[:, 2] - zt; foot = json.load(open(f"{Q}/footprints.json")); from matplotlib.path import Path; inn = np.zeros(len(L), bool); new = np.zeros(len(L), bool)
    for b in foot: m = Path(np.array(b["ring"])).contains_points(L[:, :2]); (new if b["name"] in ("Klarman Hall", "Milstein Hall") else inn)[:] |= m
    k = inn & ~new & (h > 2.5); X.append(L[k]); rgb.append(np.full((k.sum(), 3), .35)); a, b = np.meshgrid(np.arange(-150, 215, .55), np.arange(-170, 410, .55)); a, b = a.ravel() + rng.uniform(-.25, .25, a.size), b.ravel() + rng.uniform(-.25, .25, b.size); g = gr(torch.tensor(a, device=dev).float(), torch.tensor(b, device=dev).float()).cpu().numpy()
    from scipy.spatial import cKDTree; near = cKDTree(v.C[:, :2]).query(np.stack([a, b], 1))[0] < 45; X.append(np.stack([a, b, g + .12], 1)[near]); rgb.append(np.full((near.sum(), 3), .8)); n = 60000; th, r, e = rng.uniform(0, 2 * np.pi, n), np.exp(rng.uniform(np.log(250), np.log(2500), n)), rng.uniform(-.07, .06, n); X.append(np.stack([r * np.cos(th), r * np.sin(th) + 150, 246 + r * e], 1)); rgb.append(np.full((n, 3), .5)); X, rgb = np.concatenate(X), np.concatenate(rgb); print("start points", len(X)); return X.astype(np.float32), rgb.astype(np.float32)
def make(X, rgb):
    from scipy.spatial import cKDTree; d = cKDTree(X).query(X, k=4, workers=-1)[0][:, 1:]; s = np.sqrt((d ** 2).mean(1)).clip(.01, None); far = np.linalg.norm(X[:, :2] - [30, 110], axis=1) > 245; s = np.where(far, s.clip(0, 40), s.clip(0, .5)); n = len(X); P = dict(means=torch.tensor(X), scales=torch.tensor(np.log(s * .7), dtype=torch.float32)[:, None].repeat(1, 3), quats=F.normalize(torch.randn(n, 4), dim=-1), opacities=torch.full((n,), math.log(.4 / .6)), sh0=(torch.tensor(rgb) - .5) / C0, shN=torch.zeros(n, 8, 3), dses=torch.zeros(n, 2, 3)); return torch.nn.ParameterDict({k: torch.nn.Parameter(t.to(dev)) for k, t in P.items()})
def main():
    a = argparse.ArgumentParser(); a.add_argument("--name", default="a"); a.add_argument("--steps", type=int, default=30000); a.add_argument("--cap", type=int, default=2500000); a.add_argument("--long", type=int, default=1600); a.add_argument("--aux", type=float, default=.45); a.add_argument("--extra", default=f"{Q}/facades/points.npz"); a.add_argument("--sessions", default="0,1,2"); a.add_argument("--resume"); a.add_argument("--oreg", type=float, default=.01); a.add_argument("--sreg", type=float, default=5e-4); a = a.parse_args(); out = f"{Q}/splat/{a.name}"; os.makedirs(out, exist_ok=True); torch.manual_seed(0); t0 = time.time()
    v = Views(a.long, [int(x) for x in a.sessions.split(",")]); gr = Ground(); can = np.where(v.ses == 0)[0]; test = can[7::40]; train = np.setdiff1d(np.arange(v.n), test); print("views", v.n, "canonical", len(can), "held out", len(test), f"{time.time()-t0:.0f} s", flush=True)
    Kt = torch.tensor(v.K, device=dev, dtype=torch.float32); Rt = torch.tensor(v.R, device=dev, dtype=torch.float32); tt = torch.tensor(v.t, device=dev, dtype=torch.float32); gd = [gr.depth(Kt[i], Rt[i], tt[i], *v.wh[i]).half().cpu() for i in range(v.n)]
    P = make(*init_points(gr, v, a.extra)); ph, sky = Photo(v), Sky(); L0 = 20.; lr = dict(means=1.6e-4 * L0, scales=5e-3, quats=1e-3, opacities=5e-2, sh0=2.5e-3, shN=2.5e-3 / 10, dses=2.5e-3); opt = {k: torch.optim.Adam([dict(params=P[k], lr=lr[k], name=k)], eps=1e-15, fused=True) for k in P}; oph = torch.optim.Adam([dict(params=[ph.dg], lr=2e-3), dict(params=[ph.fl], lr=5e-3), dict(params=[ph.vg], lr=5e-3), dict(params=[ph.y0, ph.dy], lr=1e-3), dict(params=[ph.dp], lr=2e-3), dict(params=sky.parameters(), lr=3e-3)], eps=1e-15); dec = .01 ** (1 / a.steps)
    st = MCMCStrategy(cap_max=a.cap, refine_start_iter=500, refine_stop_iter=int(a.steps * .8), refine_every=100, noise_lr=5e5 / L0 * .5); st.check_sanity(P, opt); ss = st.initialize_state(); q = queue.Queue(12); stop = threading.Event(); w = np.where(v.ses[train] == 0, 1., a.aux * (v.ses[train] == 0).sum() / max((v.ses[train] != 0).sum(), 1)); w /= w.sum(); rng = np.random.default_rng(0)
    def feed():
        while not stop.is_set():
            for i in rng.choice(train, 512, p=w):
                if stop.is_set(): return
                q.put((i, v.img[i].pin_memory(), v.seg[i].pin_memory(), gd[i].pin_memory()))
    threading.Thread(target=feed, daemon=True).start(); log = []; t1 = time.time()
    for step in range(a.steps):
        i, im, sg, g = q.get(); i = int(i); im = im.to(dev, non_blocking=True).permute(2, 0, 1).float() / 255; sg = sg.to(dev, non_blocking=True); g = g.to(dev, non_blocking=True).float(); H, W = im.shape[1:]; ses = int(v.ses[i]); V = ph.pose(i, Rt[i], tt[i]) if step > 2000 else torch.cat([torch.cat([Rt[i], tt[i][:, None]], 1), torch.eye(4, device=dev)[3:]]); r, al, info = render(P, V, Kt[i], W, H, ses, True); d = rays(Kt[i], V.detach(), W, H); L = r[..., :3].permute(2, 0, 1) + (1 - al) * sky(ses, d); pr = ph(i, L, Kt[i]); bad = (sg == 2) | (sg == 255) | ((sg == 3) & (ses != 0)); m = 1 - F.max_pool2d(bad[None, None].float(), 9, 1, 4)[0]; sk = (sg == 1)
        l1 = ((pr - im).abs() * m).mean(); ls = ((1 - ssim_map((pr * m)[None], (im * m)[None])[0]) * m).mean(); er = 1 - F.max_pool2d(1 - sk[None, None].float(), 7, 1, 3)[0, 0]; la = (al * er).mean(); gm = ((sg == 6) | (sg == 7))[4::8, 4::8][:g.shape[0], :g.shape[1]] & torch.isfinite(g); z = r[4::8, 4::8, 3][:g.shape[0], :g.shape[1]]; e = (torch.log(z.clamp(min=.1)) - torch.log(g.nan_to_num(1).clamp(min=.1))).abs(); ld = (F.relu(e - .04) * gm).mean() + ((1 - al[4::8, 4::8][:g.shape[0], :g.shape[1]]) * gm).mean() * .5
        loss = .8 * l1 + .2 * ls + .15 * la + .1 * ld + a.oreg * P["opacities"].sigmoid().mean() + a.sreg * P["scales"].exp().clamp(max=2.).mean() + 1e-4 * P["shN"].abs().mean() + 2e-3 * P["dses"].abs().mean() + .02 * ph.dg[i].pow(2).mean() + .004 * ph.fl[i].abs().mean() + .002 * ph.dp[i].pow(2).sum() + .05 * ((sky.m[ses, :, 1:] - sky.m[ses, :, :-1]).pow(2).mean() + (sky.m[ses, :, :, 1:] - sky.m[ses, :, :, :-1]).pow(2).mean()); st.step_pre_backward(P, opt, ss, step, info); loss.backward()
        for o in opt.values(): o.step(); o.zero_grad(set_to_none=True)
        oph.step(); oph.zero_grad(set_to_none=True); opt["means"].param_groups[0]["lr"] = lr["means"] * dec ** step; st.step_post_backward(P, opt, ss, step, info, lr=opt["means"].param_groups[0]["lr"]); log.append(float(l1.detach()) if step % 10 == 0 else 0)
        if step % 1000 == 999 or step == 200: print(f"step {step+1} l1 {np.mean([x for x in log[-1000:] if x]):.4f} splats {len(P['means'])} {(step+1)/(time.time()-t1):.1f} it/s", flush=True)
        if step + 1 in (7000, 15000, a.steps): save(P, ph, sky, v, out, step + 1); evaluate(P, ph, sky, v, test, Kt, Rt, tt, out, step + 1)
    stop.set(); print(f"done in {time.time()-t0:.0f} s", flush=True)
def save(P, ph, sky, v, out, step): torch.save(dict(P={k: t.detach().half() if k in ("shN", "dses") else t.detach() for k, t in P.items()}, photo=ph.state_dict(), lg0=ph.lg0, sky=sky.state_dict(), names=list(v.name), step=step), f"{out}/ck.pt")
@torch.no_grad()
def evaluate(P, ph, sky, v, test, Kt, Rt, tt, out, step):
    os.makedirs(f"{out}/test", exist_ok=True); ps = []; ssim = []
    for i in test:
        i = int(i); W, H = v.wh[i]; V = torch.cat([torch.cat([Rt[i], tt[i][:, None]], 1), torch.eye(4, device=dev)[3:]]); r, al, _ = render(P, V, Kt[i], W, H, 0); L = r.permute(2, 0, 1) + (1 - al) * sky(0, rays(Kt[i], V, W, H)); im = v.img[i].to(dev).permute(2, 0, 1).float() / 255; m = (v.seg[i].to(dev) != 2) & (v.seg[i].to(dev) != 255); sv = ph.dg[i].clone(); best = None
        for it in range(6):          # the exposure of a held-out photo is only known from EXIF; fit its gain, nothing else
            x = ph(i, L, Kt[i]); u = (im > .03) & (im < .95) & m; s = torch.stack([(srgb2lin(im[c][u[c]]).mean() / srgb2lin(x[c][u[c]].clamp(0, 1)).mean()).log() for c in range(3)]); ph.dg.data[i] += s.clamp(-1, 1)
        x = ph(i, L, Kt[i]).clamp(0, 1); ph.dg.data[i] = sv; ps.append(float(-10 * torch.log10(((x - im) ** 2)[:, m].mean()))); ssim.append(float(ssim_map(x[None], im[None])[0][:, m].mean())); cv2.imwrite(f"{out}/test/{v.name[i][:4]}.jpg", (torch.cat([im, x], 2).permute(1, 2, 0).cpu().numpy()[:, :, ::-1] * 255).astype(np.uint8), [1, 88])
    print(f"  held out at {step}: PSNR {np.mean(ps):.2f} SSIM {np.mean(ssim):.3f} over {len(ps)} photographs, worst {min(ps):.1f} best {max(ps):.1f}", flush=True)
if __name__ == "__main__": main()
