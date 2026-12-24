"""Census step 3b, part two: sample every crown where it really appears in each aerial (leans from c3b_shift.py).
c_<layer> = display values: sunlit part, shaded part, spread (features for telling species apart)
f_<layer> = sunlit minus shaded reflectance R G B NIR, 20 and 80 percent of log(R/G) inside the crown, share in the sun, pixels, share that is plant, sunlit R G B
s2       = Sentinel-2 at the trunk: infrared index and brightness with snow on the ground, with bare branches, in summer"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
import json, numpy as np, rasterio, time, pickle, concurrent.futures as cf
from rasterio.windows import from_bounds
from scipy import ndimage as ndi
from cfg import *
import inv as INVM
from species import key as species_key, EVER
LAY = {"s23": ("2023", 3), "cir": ("2023_cir", 3), "201909": ("naip_201909", 4), "202110": ("naip_202110", 4), "202210": ("naip_202210", 4), "202410": ("naip_202410", 4)}
R = 0.5; PAD = 24; K = pickle.load(open(f"{OUT}/shift2.pkl", "rb")); STEP = K["step"]; K = K["k"]; C = json.load(open(f"{OUT}/calib.json"))
def read(name, b, n):
    with rasterio.open(f"{ORT}/{name}.tif") as s: a = s.read(list(range(1, n+1)), window=from_bounds(*b, s.transform), boundless=True, fill_value=0).astype("f4")
    return a.reshape(n, a.shape[1]//2, 2, a.shape[2]//2, 2).mean((2, 4)) if name.startswith("2023") else a
def lean(key, x, y):
    if key in ("s23", "cir"): return 0., 0.                         # bare branches: that search found shadows, not crowns
    k = K[key]; i = min(max(int((x-AREA[0])//STEP), 0), k.shape[2]-1); j = min(max(int((y-AREA[1])//STEP), 0), k.shape[1]-1); return k[0, j, i], k[1, j, i]
def reflect(A, key): return np.stack([np.clip(a*(A[q]/255)**g+b, .002, 1) for q, (g, a, b, *_r) in enumerate(C[key])])
def s2grid():
    o = []
    for n in ("snow", "bare", "summer"):
        with rasterio.open(f"{HOME}/data/valley/s2_{n}_L0.tif") as s: a = np.nan_to_num(s.read([1, 2, 3, 4]).astype("f4")/1e4); t = s.transform
        o += [(a[3]-a[0])/np.maximum(a[3]+a[0], .02), a[:3].mean(0)]
    return np.stack(o), t
def job(t):
    ix, iy = t; f = f"{OUT}/crown/{ix}_{iy}.pkl"; rec = pickle.load(open(f, "rb")); T = rec
    if not T: return t, 0
    for r in T:
        if r.get("unseen"): k = species_key(r["inv"]["bot"], r["inv"]["com"])[0]; r["h"], r["r"], r["base"] = INVM.size(r["inv"], k, k in EVER); r["cx"], r["cy"] = r["x"], r["y"]   # provisional size from the trunk, to see whether a crown is there
    b = (ix*TILE-PAD, iy*TILE-PAD, (ix+1)*TILE+PAD, (iy+1)*TILE+PAD); x0, y1 = b[0], b[3]
    S, st = s2grid(); q = np.array([[(st.f-r["cy"])/-st.e-.5, (r["cx"]-st.c)/st.a-.5] for r in T]).T; V = np.stack([ndi.map_coordinates(s, q, order=1, mode="nearest") for s in S], 1)
    for r, v in zip(T, V): r["s2"] = np.round(v, 4).tolist()
    for key, (name, n) in LAY.items():
        A = read(name, b, n); F = reflect(A, key) if key in C else None
        for r in T:
            r["c_"+key] = r["f_"+key] = None; kx, ky = lean(key, r["cx"], r["cy"]); h, rr = r["h"], max(r["r"]*.82, .7); x, y = r["cx"]+h*.75*kx, r["cy"]+h*.75*ky
            i0, i1, j0, j1 = max(int((x-rr-x0)/R), 0), min(int((x+rr-x0)/R)+1, A.shape[2]), max(int((y1-y-rr)/R), 0), min(int((y1-y+rr)/R)+1, A.shape[1])
            if i1 <= i0 or j1 <= j0: continue
            yy, xx = np.ogrid[j0:j1, i0:i1]; m = ((x0+(xx+.5)*R-x)**2+(y1-(yy+.5)*R-y)**2) < rr**2; m = m if m.any() else np.ones_like(m); v = A[:, j0:j1, i0:i1][:, m]; l = v[:3].sum(0)
            if (l <= 0).mean() > .2: continue
            o = np.argsort(l); hi, lo = v[:, o[int(len(o)*.55):]].mean(1), v[:, o[:max(1, int(len(o)*.2))]].mean(1); r["c_"+key] = np.round(np.concatenate([hi, lo, [v[:3].mean(0).std()]]), 1).tolist()
            if F is None: continue
            # Infrared is high for sunlit leaves whatever their colour, so it tells sun from shade without preferring pale pixels over red ones.
            # Sunlit minus shaded removes haze and skylight: what is left is the leaf's own colour in the sun.
            m2 = ((x0+(xx+.5)*R-x)**2+(y1-(yy+.5)*R-y)**2) < max(rr*.88, .6)**2; m2 = m2 if m2.sum() > 3 else m; w = F[:, j0:j1, i0:i1][:, m2]; N = w[3]; veg = (N-w[0])/(N+w[0]) > .1; nv = int(veg.sum())
            if nv < 3: continue
            hi = w[:, veg & (N >= np.percentile(N[veg], 50))]; lo = w[:, N <= np.percentile(N, 15)].mean(1); mh = hi.mean(1); lo = np.minimum(lo, .45*mh); d = np.maximum(mh-.85*lo, 1e-3); g = np.log(np.maximum(hi[0]-.85*lo[0], .003)/np.maximum(hi[1]-.85*lo[1], .003))
            r["f_"+key] = [*np.round(d, 4).tolist(), *np.round(np.percentile(g, [20, 80]), 3).tolist(), round(float((N > .13).mean()), 2), len(N), round(nv/len(N), 2), *np.round(mh[:3], 4).tolist()]
    pickle.dump(rec, open(f, "wb")); return t, len(T)
if __name__ == "__main__":
    t0 = time.time()
    with cf.ProcessPoolExecutor(12) as ex: n = sum(r[1] for r in ex.map(job, tiles()))
    print("C3B_DONE", n, round(time.time()-t0), "s")
