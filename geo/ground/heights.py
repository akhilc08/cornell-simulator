"""Bare earth for drawing, 0.25 m.  $GP geo/ground/heights.py   needs pts.npz (points.py)
1 drop ground points on or beside roofs, 2 local plane fits at five widths, widest that still agrees with the finer ones, 3 membrane under buildings and in gaps,
4 fill pits and cut bumps beside walls, 5 gorge profile carried through under bridges, 6 water bed.
-> ~/scratch/ground2/z0.npy (float32, 12000 x 14000, row 0 north, cell centres), bmask.npy (building cells)"""
import os, sys, json, numpy as np, torch, rasterio, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rasterio.features import rasterize
from rasterio.transform import from_origin
from shapely.geometry import Polygon
from shapely.ops import unary_union
from scipy import ndimage as ndi
import torch.nn.functional as TF
O = os.path.expanduser("~/scratch/ground2"); D = os.path.expanduser("~/data"); R = 0.25; W, H = 14000, 12000; X0, Y1 = -1500., 1500.; dev = "cuda"; T0 = time.time()
def log(*a): print("%5.1fs" % (time.time()-T0), *a, flush=True)
# Standing above ground in OSM but not a roof to stand clear of: the store is under a lawn.
GROUND_ROOFS = {"w199734708"}
def footprints():
    F = [f for f in json.load(open(os.path.expanduser("~/scratch/buildings/footprints.json"))) if -1520 < f["c"][0] < 2020 and -1520 < f["c"][1] < 1520]
    return [(f, Polygon(f["poly"][0], f["poly"][1:]).buffer(0)) for f in F]
def heroes():
    P = []; b = os.path.expanduser("~/far-above/data/refs")
    for s in sorted(os.listdir(b)):
        f = f"{b}/{s}/measure.json"
        if s != "cornell-store" and os.path.exists(f):
            m = json.load(open(f))
            if m.get("footprint_source", "").startswith("lidar"): P.append((s, Polygon(m["footprint"][0], m["footprint"][1:]).buffer(0)))
    return P
def gauss1(s, r=R, order=0):
    k = int(np.ceil(3*s/r)); t = torch.arange(-k, k+1, device=dev, dtype=torch.float32)*r; g = torch.exp(-.5*(t/s)**2); return g*(t**order)
def sep(a, gy, gx):
    a = a[None, None]; a = TF.conv2d(TF.pad(a, (0, 0, len(gy)//2, len(gy)//2)), gy.view(1, 1, -1, 1)); return TF.conv2d(TF.pad(a, (len(gx)//2, len(gx)//2, 0, 0)), gx.view(1, 1, 1, -1))[0, 0]
def planefit(n, z, s):
    """weighted plane through cell means (n points at height z per cell) -> value at the cell centre, slope x, slope y, residual sd, weight"""
    g0, g1, g2 = gauss1(s), gauss1(s, order=1), gauss1(s, order=2); nz = n*z
    S = sep(n, g0, g0); Sx = sep(n, g0, g1); Sy = sep(n, g1, g0); Sxx = sep(n, g0, g2); Syy = sep(n, g2, g0); Sxy = sep(n, g1, g1)
    Sz = sep(nz, g0, g0); Sxz = sep(nz, g0, g1); Syz = sep(nz, g1, g0); Szz = sep(nz*z, g0, g0); e = 1e-6
    mx, my, mz = Sx/(S+e), Sy/(S+e), Sz/(S+e); cxx, cyy, cxy = Sxx/(S+e)-mx*mx, Syy/(S+e)-my*my, Sxy/(S+e)-mx*my; cxz, cyz, czz = Sxz/(S+e)-mx*mz, Syz/(S+e)-my*mz, Szz/(S+e)-mz*mz
    lam = (0.12*s)**2; cxx = cxx+lam; cyy = cyy+lam; det = cxx*cyy-cxy*cxy; a = (cxz*cyy-cyz*cxy)/det; b = (cyz*cxx-cxz*cxy)/det
    k = torch.exp(-.5*(mx*mx+my*my)/(.8*s)**2); v = mz-k*(a*mx+b*my); r = (czz-a*cxz-b*cyz).clamp(min=0).sqrt(); return v, a, b, r, S  # no far extrapolation at the rim of the data
def bin_mean(ix, iy, z, wt=None, W=W, H=H):
    k = iy*W+ix; n = torch.zeros(W*H, device=dev); s = torch.zeros(W*H, device=dev); w = torch.ones_like(z) if wt is None else wt
    n.index_add_(0, k, w); s.index_add_(0, k, z*w); return n.view(H, W), torch.where(n > 0, s/n.clamp(min=1e-9), torch.zeros_like(s)).view(H, W)
def membrane(z, known, it=(60, 60, 80, 120, 200, 400, 800)):
    """Laplace fill of unknown cells from the known ones, coarse to fine"""
    zs, ms = [z*known], [known.float()]
    while min(zs[-1].shape) > 120 and len(zs) < len(it):
        m = TF.avg_pool2d(ms[-1][None, None], 2, ceil_mode=True)[0, 0]; q = TF.avg_pool2d((zs[-1]*ms[-1])[None, None], 2, ceil_mode=True)[0, 0]; ok = m > 0; zs.append(torch.where(ok, q/m.clamp(min=1e-9), torch.zeros_like(q))); ms.append(ok.float())
    u = None
    for l in range(len(zs)-1, -1, -1):
        k, zz = ms[l] > 0, zs[l]
        if u is None: n = (zz*ms[l]).sum()/ms[l].sum(); u = torch.where(k, zz, n.expand_as(zz))
        else: u = TF.interpolate(u[None, None], size=zz.shape, mode="bilinear", align_corners=False)[0, 0]; u = torch.where(k, zz, u)
        for _ in range(it[l]):
            p = TF.pad(u[None, None], (1, 1, 1, 1), mode="replicate")[0, 0]; u = torch.where(k, zz, .25*(p[:-2, 1:-1]+p[2:, 1:-1]+p[1:-1, :-2]+p[1:-1, 2:]))
    return u
def solve(n, zc, sig=(.35, .6, 1.0, 1.7, 2.8), tol=.022):
    """n points per cell at mean height zc -> smooth but edge-keeping surface, and how well it is supported"""
    f = None; has = n > 0; hi = torch.where(has, zc, torch.full_like(zc, -1e4)); lo = torch.where(has, zc, torch.full_like(zc, 1e4))
    for i, s in enumerate(sig):
        v, a, b, r, S = planefit(n, zc, s); ne = S  # effective number of points
        k = 2*int(np.ceil(1.6*s/R))+1; mx = TF.max_pool2d(hi[None, None], k, 1, k//2)[0, 0]; mn = -TF.max_pool2d(-lo[None, None], k, 1, k//2)[0, 0]; v = torch.where(mx > -1e3, torch.minimum(torch.maximum(v, mn-.05), mx+.05), v); ne = torch.where(mx > -1e3, ne, torch.zeros_like(ne))
        if f is None: f = v; sup = ne; ok = ne > 1.5; res = r; continue
        ok2 = ne > 2.0; d = (v-f).abs(); w = torch.exp(-.5*(d/(tol*(1+3/(sup+.5).sqrt())))**2)*torch.exp(-.5*(r/(.035+.02*s))**2)
        w = sep(w, gauss1(.4), gauss1(.4))/gauss1(.4).sum()**2; w = torch.where(ok, w, ok2.float()); f = torch.where(ok, f+(v-f)*w, torch.where(ok2, v, f)); sup = torch.maximum(sup, ne*w); ok = ok | ok2
    return f, ok
def strips(fn, *a, rows=2400, m=44):
    """fn on horizontal bands with overlap, results kept in system memory: the card is shared"""
    H_ = a[0].shape[0]; out = None
    for j in range(0, H_, rows):
        p, q = max(j-m, 0), min(j+rows+m, H_); r = fn(*[t[p:q].to(dev) for t in a])
        if out is None: out = [torch.empty((H_,)+tuple(v.shape[1:]), dtype=v.dtype) for v in r]
        for o, v in zip(out, r): o[j:min(j+rows, H_)] = v[j-p:j-p+min(rows, H_-j)].cpu()
        del r; torch.cuda.empty_cache()
    return out
if __name__ == "__main__":
    A = np.load(O+"/pts.npz"); g = A["g"]; T = from_origin(X0, Y1, R, R); log("points", len(g))
    FP = footprints(); HP = heroes(); dtm0, dsm = (torch.tensor(rasterio.open(f"{D}/world/{q}.tif").read(1)) for q in ("dtm", "dsm"))
    lab = rasterize([(p.buffer(.6), i+1) for i, (f, p) in enumerate(FP)], out_shape=(6000, 7000), transform=from_origin(X0, Y1, .5, .5), dtype="int32"); nd = (dsm-dtm0).numpy(); drop = []
    # Buildings with real cover in the survey are cut out of the ground. New or buried ones keep the ground that was measured.
    # reference = median bare earth in a 4 m ring outside every footprint, so that a roof classed as ground does not vouch for itself
    dt, ii = ndi.distance_transform_edt(lab == 0, return_indices=True); ring = np.where((lab == 0) & (dt < 8), lab[ii[0], ii[1]], 0); out = np.nan_to_num(np.asarray(ndi.median(dtm0.numpy(), ring, np.arange(len(FP)+1))), nan=0); hi = np.nan_to_num(ndi.mean((dsm.numpy()-out[lab] > 2), lab, np.arange(1, len(FP)+1)))
    bl = [p for (f, p), c in zip(FP, hi) if f["id"] not in GROUND_ROOFS and (c > .45 or "crescent" in f["name"].lower())]; hp = [p for _, p in HP]
    bm = rasterize([(p.buffer(.35), 1) for p in bl+hp if not p.is_empty], out_shape=(H, W), transform=T, dtype="uint8").astype(bool); log("building cells", bm.mean(), "kept as ground:", [f["name"] for (f, p), c in zip(FP, hi) if f["name"] and (c <= .45 or f["id"] in GROUND_ROOFS)])
    np.save(O+"/bmask.npy", bm)
    P = torch.tensor(g, device=dev); ix = ((P[:, 0]-X0)/R).long().clamp(0, W-1); iy = ((Y1-P[:, 1])/R).long().clamp(0, H-1); B = torch.tensor(bm, device=dev); keep = ~B[iy, ix]; log("kept", float(keep.float().mean()))
    # Points beside a wall that belong to a roof edge: far above the low surface of their surroundings and touching dropped points of the same height
    P, ix, iy = P[keep], ix[keep], iy[keep]; z = P[:, 2]; near = torch.tensor(ndi.distance_transform_edt(~bm) < 12, device=dev)  # 3 m
    lo = torch.full((W*H,), 1e4, device=dev); lo.scatter_reduce_(0, iy*W+ix, z, "amin"); lo = lo.view(H, W); q = -TF.max_pool2d(-lo[None, None], 25, 1, 12)[0, 0]  # lowest within 3 m
    bad = near[iy, ix] & (z-q[iy, ix] > 2.2); log("roof edge points", int(bad.sum())); P, ix, iy, z = P[~bad], ix[~bad], iy[~bad], z[~bad]
    n, zc = (t.cpu() for t in bin_mean(ix, iy, z)); v, sx, sy = strips(lambda n, c: planefit(n, c, 1.0)[:3], n, zc); ic, jc = ix.cpu(), iy.cpu(); g3 = lambda t: t[jc, ic].to(dev); cx = X0+(ix+.5)*R; cy = Y1-(iy+.5)*R; gx, gy = g3(sx), g3(sy)
    z2 = z-(gx.clamp(-3, 3)*(P[:, 0]-cx)+(-gy).clamp(-3, 3)*(P[:, 1]-cy))  # plane fits use rows downwards as y
    # single points far off their neighbours (bushes, wires, multipath)
    e = (z2-g3(v)).abs(); st = (gx**2+gy**2).sqrt(); ok = e < .25+.6*st; log("outliers", int((~ok).sum())); n, zc = (t.cpu() for t in bin_mean(ix[ok], iy[ok], z2[ok])); del P, ix, iy, z, z2, e, st, gx, gy, cx, cy, near, lo, q, v, sx, sy; torch.cuda.empty_cache()
    f, sup = (t.to(dev) for t in strips(solve, n, zc)); f = torch.where(sup & ~B, f, torch.zeros_like(f)); log("solved", float(sup.float().mean()))
    u = membrane(f, sup & ~B); log("filled"); np.save(O+"/z_raw.npy", u.cpu().numpy()); del f; torch.cuda.empty_cache()
    # pits and bumps within 4 m of walls, measured against the surface without them
    dist = torch.tensor(ndi.distance_transform_edt(~bm).astype(np.float32)*R, device=dev); zone = (dist < 5) & ~B
    def mor(a, r, mx): k = 2*int(r/R)+1; return TF.max_pool2d(a[None, None], k, 1, k//2)[0, 0] if mx else -TF.max_pool2d(-a[None, None], k, 1, k//2)[0, 0]
    base = membrane(u, (dist > 4.0) & ~B, it=(40, 60, 80, 120, 200, 400, 800)); d = u-base; cl = mor(mor(d, 1.6, True), 1.6, False); op = mor(mor(d, 1.2, False), 1.2, True)
    pit = zone & (cl-d > .30); bump = zone & (d-op > .30); u2 = torch.where(pit, base+cl, torch.where(bump, base+op, u)); log("pits m2", float(pit.sum())*R*R, "bumps m2", float(bump.sum())*R*R)
    ch = (pit | bump).float(); w = sep(ch, gauss1(.3), gauss1(.3))/gauss1(.3).sum()**2; sm = sep(u2, gauss1(.4), gauss1(.4))/gauss1(.4).sum()**2; u2 = torch.where(B, u2, u2+(sm-u2)*(w*2).clamp(0, 1))
    u = membrane(u2, ~B, it=(40, 60, 80, 120, 200, 400, 800)); np.save(O+"/z0.npy", u.cpu().numpy()); log("done", float(u.min()), float(u.max()))
