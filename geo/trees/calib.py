"""NAIP display values -> surface reflectance, against Sentinel-2 (flown one day later in 2022; within days in 2024), on 24 m blocks of vegetation.
refl = a*(DN/255)^g + b per band. Both pictures are noisy (different sun, small misfit), so an ordinary least squares slope comes out too flat and
colours too dull: the slope here is the ratio of the spreads (reduced major axis), refined on the blocks that agree. Writes out/calib.json."""
import json, numpy as np, rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
from cfg import *
x0, y0, x1, y1 = AREA; Q = 24; W, H = (x1-x0)//Q, (y1-y0)//Q; tr = from_origin(x0, y1, Q, Q); out = {}
def grid(f, b, p=None, nod=None):
    with rasterio.open(f) as s:
        a = s.read(b).astype("f4"); a = np.where(a == 0, np.nan, a) if nod == 0 else a
        if p: a = (a/255)**p
        d = np.zeros((H, W), "f4"); reproject(a, d, src_transform=s.transform, src_crs=s.crs, dst_transform=tr, dst_crs=PROJ, resampling=Resampling.average, src_nodata=np.nan, dst_nodata=np.nan); return d
if __name__ == "__main__":
    for nm, s2 in (("202210", "s2_autumn"), ("202410", "s2_autumn24")):
        S = [grid(f"{HOME}/data/valley/{s2}_L0.tif", b)/1e4 for b in (1, 2, 3, 4)]; veg = (S[3]-S[0])/np.maximum(S[3]+S[0], 1e-3) > .35; out[nm] = []
        for b, c in enumerate("RGBN", 1):
            t = S[b-1]; best = None
            for g in (1.4, 1.6, 1.8, 2.0, 2.2, 2.4, 2.6):
                n = grid(f"{ORT}/naip_{nm}.tif", b, g, 0); k = np.isfinite(n) & np.isfinite(t) & (t > .003) & (t < .6) & veg; u, v = n[k], t[k]; w = np.ones(len(u), bool)
                for _ in range(12):
                    a_ = v[w].std()/u[w].std(); b_ = v[w].mean()-a_*u[w].mean(); e = (a_*u+b_-v)/np.sqrt(2); w = np.abs(e) < 3.0*np.median(np.abs(e))
                r = np.corrcoef(u[w], v[w])[0, 1]
                if best is None or r > best[4]: best = (g, float(a_), float(b_), float(np.median(np.abs(e))), float(r))
            out[nm].append(best); print(nm, c, "gamma %.1f gain %.3f offset %.4f  median err %.4f r %.3f" % best, "median refl %.3f" % np.nanmedian(t[veg]), "at DN 40/90/160/230:", [round(best[1]*(q/255)**best[0]+best[2], 4) for q in (40, 90, 160, 230)], flush=True)
    json.dump(out, open(f"{OUT}/calib.json", "w")); print("CALIB_DONE")
