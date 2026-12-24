"""Shift every aerial onto the lidar, locally.  $GP geo/ground/register.py
Compares grassiness (NDVI, or greenness for 2007) with the lidar's own reflectance of ground points (grass bright, paving dark), both blind to sun shadow.
Local correlation for all shifts within 2 m, Gaussian windows of 14 m, best shift per 4 m cell, smoothed by confidence.
-> ~/scratch/ground2/reg_<year>.npz (dx, dy in metres on a 4 m grid: the picture point for ground x is x + dx), <year>.npy = registered bands, 0.25 m, uint8; 2012h.npy, 2007h.npy at 0.125 m"""
import os, sys, numpy as np, torch, rasterio, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch.nn.functional as TF
from heights import sep, gauss1, O, D, R, W, H, X0, Y1, log
dev = "cuda"
def ground_intensity():
    f = O+"/gint.npy"
    if os.path.exists(f): return torch.tensor(np.load(f), device=dev), torch.tensor(np.load(O+"/gsup.npy"), device=dev)
    A = np.load(O+"/pts.npz"); g = A["g"]; B = np.load(O+"/bmask.npy"); ix = np.clip(((g[:, 0]-X0)/R).astype(int), 0, W-1); iy = np.clip(((Y1-g[:, 1])/R).astype(int), 0, H-1); k = ~B[iy, ix]
    i = torch.tensor(iy[k]*W+ix[k], device=dev); v = torch.tensor(np.log(np.clip(A["gi"][k], 60, 12000)), device=dev); n = torch.zeros(W*H, device=dev).index_add_(0, i, torch.ones_like(v)); s = torch.zeros(W*H, device=dev).index_add_(0, i, v)
    g1 = gauss1(.3); a = sep(s.view(H, W), g1, g1); b = sep(n.view(H, W), g1, g1); g2 = gauss1(1.2); a2 = sep(s.view(H, W), g2, g2); b2 = sep(n.view(H, W), g2, g2); w = (b/1.0).clamp(max=1); v = w*a/(b+1e-6)+(1-w)*a2/(b2+1e-6)
    sup = (b > .3).float(); np.save(f, v.cpu().numpy()); np.save(O+"/gsup.npy", sup.cpu().numpy()); return v, sup
def feature(y, res=R):
    d = rasterio.open(f"{D}/ortho/{y}.tif"); s = (min(d.count, 4), int(3000/res), int(3500/res)); a = d.read(list(range(1, s[0]+1)), out_shape=s, resampling=rasterio.enums.Resampling.cubic if res >= d.res[0] else rasterio.enums.Resampling.cubic); return a
def grassy(a):
    t = (torch.tensor(a, device=dev).float()/255)**2.2+.006
    return (t[3]-t[0])/(t[3]+t[0]) if len(t) == 4 else (2*t[1]-t[0]-t[2])/(t.sum(0))*3
def warp(a, dx, dy, res):
    """a (bands, h, w) sampled at x + dx: field on a 4 m grid"""
    b, h, w = a.shape; out = np.empty_like(a)
    for j0 in range(0, h, 3000):  # strips, to keep memory low
        n = min(3000, h-j0); yy = (torch.arange(j0, j0+n, device=dev)+.5)*res; xx = (torch.arange(w, device=dev)+.5)*res; gy = yy/3000*2-1; gx = xx/3500*2-1; G = torch.stack(torch.meshgrid(gy, gx, indexing="ij")[::-1], -1)[None]
        u = TF.grid_sample(torch.stack([dx, dy])[None], G, mode="bilinear", padding_mode="border", align_corners=False)[0]; G = G.clone(); G[0, ..., 0] += u[0]/3500*2; G[0, ..., 1] -= u[1]/3000*2
        p0 = max(j0-40, 0); p1 = min(j0+n+40, h); s = torch.tensor(a[:, p0:p1], device=dev).float()[None]; G[0, ..., 1] = ((G[0, ..., 1]+1)/2*h-p0)/(p1-p0)*2-1
        out[:, j0:j0+n] = TF.grid_sample(s, G, mode="bicubic", padding_mode="border", align_corners=False)[0].clamp(0, 255).round().byte().cpu().numpy()
    return out
if __name__ == "__main__":
    I, sup = ground_intensity(); hp = lambda v, w, s: v-sep(v*w, gauss1(s), gauss1(s))/(sep(w, gauss1(s), gauss1(s))+1e-3); A = hp(I, sup, 8.)*sup; A = A.clamp(-1.5, 1.5); sup_ = sup; q = 16; M = 8
    pool = lambda v: TF.avg_pool2d(v[None, None], q)[0, 0]; g4 = gauss1(14., r=R*q); sm = lambda v: sep(v, g4, g4); A2 = sm(pool(A*A)); log("lidar feature")
    for y in sys.argv[1:] or ["2023", "2018", "2015", "2012", "2007"]:
        a = feature(y); B = grassy(a).clamp(-.6, 1); B = hp(B, sup_, 8.); n = 2*M+1; S = torch.zeros(n, n, H//q, W//q, device=dev)
        for i in range(-M, M+1):
            for j in range(-M, M+1):
                b = torch.roll(B, (-j, -i), (0, 1))*sup_; S[j+M, i+M] = sm(pool(A*b))/(A2*sm(pool(b*b))+1e-9).sqrt()
        v, k = S.view(n*n, -1).max(0); jj, ii = (k//n).clamp(1, n-2), (k % n).clamp(1, n-2); f = lambda j, i: S.view(n*n, -1).gather(0, (j*n+i)[None])[0]; c = f(jj, ii); l, r, u, d = f(jj, ii-1), f(jj, ii+1), f(jj-1, ii), f(jj+1, ii); cx, cy = (2*c-l-r).clamp(min=1e-4), (2*c-u-d).clamp(min=1e-4)
        dx = ((ii-M)+.5*(r-l)/cx)*R; dy = -((jj-M)+.5*(d-u)/cy)*R; w = ((c-.45)/.4).clamp(0, 1)**2*(torch.minimum(cx, cy)/.02).clamp(0, 1); w[(k//n == 0) | (k//n == n-1) | (k % n == 0) | (k % n == n-1)] = 0; dx, dy, w, c = (t.view(H//q, W//q) for t in (dx, dy, w, c))
        ok = w > .05; print(y, "peak correlation %.2f, cells used %.2f, shift east %.2f north %.2f, spread %.2f %.2f" % (float(c[ok].median()), float(ok.float().mean()), float(dx[ok].median()), float(dy[ok].median()), float((dx[ok]-dx[ok].median()).abs().median()), float((dy[ok]-dy[ok].median()).abs().median())), flush=True)
        for it, s in enumerate((60., 45., 35.)):  # robust smoothing: outliers against the last field lose weight
            g = gauss1(s, r=R*q); ww = w if it == 0 else w*torch.exp(-.5*(((dx-fx)**2+(dy-fy)**2)/.3**2)); m = sep(ww, g, g); pr = .02*float(g.sum()**2)*.2; mx, my = float((dx*w).sum()/w.sum()), float((dy*w).sum()/w.sum()); fx = (sep(dx*ww, g, g)+pr*mx)/(m+pr); fy = (sep(dy*ww, g, g)+pr*my)/(m+pr)
        print("   field east %.2f..%.2f north %.2f..%.2f" % tuple(float(t) for t in (fx.quantile(.02), fx.quantile(.98), fy.quantile(.02), fy.quantile(.98)))); np.savez(f"{O}/reg_{y}.npz", dx=fx.cpu().numpy(), dy=fy.cpu().numpy(), w=w.cpu().numpy(), c=c.cpu().numpy())
        np.save(f"{O}/{y}.npy", warp(a, fx, fy, R)); del S
        if y in ("2012", "2007"): np.save(f"{O}/{y}h.npy", warp(feature(y, .125), fx, fy, .125))
        log(y)
