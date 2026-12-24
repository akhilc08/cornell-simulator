"""Ground and canopy height for the valley, from lidar where it exists and 3DEP elsewhere.
Writes ~/data/valley/{ground,chm,bldh}_L0.tif (2 m), {ground,chm}_L1.tif (8 m), ground_L2.tif (32 m).  python geo/valley/build_height.py"""
import numpy as np, rasterio, cv2, time
from scipy import ndimage as ndi
from rasterio.warp import reproject, Resampling
from grid import *
import vec
t0 = time.time(); log = lambda *a: print(f"{time.time()-t0:5.0f}s", *a, flush=True)
def rd(f): return rasterio.open(f).read(1)
def wr(n, a, l, r=None, dt="float32"):
    with rasterio.open(f"{W}/{n}.tif", "w", **profile(l, r, dtype=dt)) as o: o.write(a.astype(dt), 1)
def shrink(a, k): h, w = a.shape; return a.reshape(h//k, k, w//k, k).mean((1, 3))
def grow(a, shape): return cv2.resize(a.astype("float32"), (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC)
def pushpull(v, m, smooth=1.5):
    """Smooth fill of v where m is false, from coarser and coarser averages."""
    V, M = [np.where(m, v, 0).astype("float32")], [m.astype("float32")]
    while min(V[-1].shape) > 4:
        a, b = V[-1], M[-1]; h, w = a.shape; a = np.pad(a, ((0, h & 1), (0, w & 1))); b = np.pad(b, ((0, h & 1), (0, w & 1)))
        V.append(shrink(a, 2)*4); M.append(shrink(b, 2)*4); n = np.maximum(M[-1], 1e-6); s = M[-1] > 0; V[-1] = np.where(s, V[-1]/n, 0); M[-1] = np.minimum(M[-1], 1)
        V[-1] = V[-1]*M[-1]
    r = np.where(M[-1] > 0, V[-1]/np.maximum(M[-1], 1e-6), 0); r[M[-1] <= 0] = r[M[-1] > 0].mean() if (M[-1] > 0).any() else 0
    for a, b in zip(V[-2::-1], M[-2::-1]):
        up = cv2.resize(r, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR); w = np.clip(b, 0, 1); r = np.where(w > 0, a/np.maximum(b, 1e-6), 0)*w + up*(1-w)
    return r
def ground(l, dem):
    d = np.load(f"{W}/ept_{l}.npz"); gn, gz = d["gn"], d["gz"]; m = gn > 0; g = np.where(m, gz/np.maximum(gn, 1), 0)
    # drop returns that stand well above or below what is around them (misclassified roofs, noise)
    med = ndi.median_filter(np.where(m, g, dem), 5); bad = m & (np.abs(g-med) > (2.5 if l == "L0" else 6)); m &= ~bad
    bias = np.median((g-dem)[m]); log(l, "ground cells", round(float(m.mean()), 3), "minus 3DEP, median", round(float(bias), 3), "rejected", int(bad.sum()))
    r = pushpull(g-dem-bias, m)                 # fill the difference, so that gaps follow 3DEP
    dist = ndi.distance_transform_edt(~m)*LEVELS[l][4]; w = np.clip(1-(dist-30)/120, 0, 1); g2 = dem+bias+r*w
    return np.where(m, g, g2).astype("float32"), d, bias
def leafy(v, b, r=2, keep=0.8):
    """The flight was in leafless spring: crowns are thin and full of pits. In leaf they are wider and close up. v canopy, b buildings."""
    y, x = np.mgrid[-r:r+1, -r:r+1]; d = (x*x+y*y <= r*r+1).astype("uint8"); no = cv2.dilate((b > 2).astype("uint8"), np.ones((3, 3), "uint8")) > 0
    c = cv2.morphologyEx(v, cv2.MORPH_CLOSE, d); c[c < 4] = 0; o = np.maximum(v, np.where(no, 0, c*keep)); cross = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3)); w = cv2.dilate(v, cross)*.68; o = np.maximum(o, np.where(no | (w < 4), 0, w))
    m = (o > 1).astype("float32"); g = cv2.GaussianBlur(o*m, (0, 0), .75)/np.maximum(cv2.GaussianBlur(m, (0, 0), .75), .05); return np.where(m > 0, .35*o+.65*g, o).astype("float32")
def leaves():
    c, b = rd(f"{W}/chm_L0.tif"), rd(f"{W}/bldh_L0.tif"); lone = (c > 0) & (ndi.uniform_filter((c > 1.2).astype("float32"), 3)*9 < 2.5); c[lone] = 0        # poles and birds in fields
    o = leafy(c, b); wr("can_L0", o, "L0"); log("canopy cover over 3 m", float((c > 3).mean()), "in leaf", float((o > 3).mean()), "mean height in woods", float(c[c > 8].mean()), float(o[o > 8].mean()))
if __name__ == "__main__" and "leaves" in __import__("sys").argv: leaves()
elif __name__ == "__main__":
    # L0
    s0 = size("L0")[::-1]; dem = grow(rd(f"{W}/dem13_L0.tif"), s0); g, d, bias = ground("L0", dem)
    with rasterio.open(os.path.expanduser("~/data/world/dtm.tif")) as s:
        c = np.full(s0, np.nan, "float32"); reproject(rasterio.band(s, 1), c, dst_transform=transform("L0"), dst_crs=PROJ, resampling=Resampling.average, dst_nodata=np.nan)
    ok = np.isfinite(c); log("CORE dtm minus ours", np.nanpercentile((c-g)[ok], [1, 10, 50, 90, 99]).round(2)); g = np.where(ok, c, g)
    dsm = d["dsm"]; has = d["tn"] > 0; veg = np.clip(1-d["gn"]/np.maximum(d["tn"], 1), 0, 1); h = np.where(has, dsm-g, 0); h[(h > 55) | (h < 0)] = 0
    # wires and birds: high cells without high neighbours
    nb = ndi.uniform_filter((h > 3).astype("float32"), 3)*9; wire = (h > 5) & (nb < 4); h[wire] = 0; log("wires", int(wire.sum()))
    B = vec.buildings(); bm = vec.raster([b.buffer(1.2) for b in B], "L0", all_touched=False) > 0; log("buildings", len(B), "cells", int(bm.sum()))
    bh = np.where(bm, h, 0); wr("bldh_L0", bh, "L0"); wr("dsmh_L0", h, "L0")
    v = np.where(bm, 0, h); v[v < 0.6] = 0
    # crowns seen from a leafless flight are full of pits: close them, keep edges
    cl = ndi.grey_closing(v, 3); v = np.where(v > 0, np.maximum(v, cl*0.85), np.where(ndi.uniform_filter((v > 2).astype("float32"), 3) > 0.6, cl*0.8, 0))
    wr("chm_L0", v, "L0"); wr("ground_L0", g, "L0"); log("L0 forest share", float((v > 4).mean()), "p50 p90 p99 of canopy", np.percentile(v[v > 4], [50, 90, 99]))
    # L1
    dem1 = rd(f"{W}/dem13_L1.tif"); g1, d1, b1 = ground("L1", dem1); h1 = np.where(d1["tn"] > 0, d1["dsm"]-g1, 0); h1[(h1 > 60) | (h1 < 1.5)] = 0
    cov = rd(f"{W}/cover_L1.tif"); h1 = np.where((cov == 10) | (ndi.uniform_filter((cov == 10).astype("float32"), 3) > 0.3), h1, 0)
    x0, y0, x1, y1, _ = LEVELS["L1"]; X0, Y0, X1, Y1, _ = LEVELS["L0"]; j, i = int((y1-Y1)/8), int((X0-x0)/8); n = int((X1-X0)/8)
    g1[j:j+n, i:i+n] = shrink(g, 4); h1[j:j+n, i:i+n] = v.reshape(n, 4, n, 4).max((1, 3))*0.5+shrink(v, 4)*0.5
    wr("ground_L1", g1, "L1"); wr("chm_L1", h1, "L1"); log("L1 forest share", float((h1 > 4).mean()))
    g2 = rd(f"{W}/dem13_L2.tif")+b1; x0, y0, x1, y1, _ = LEVELS["L2"]; X0, Y0, X1, Y1, _ = LEVELS["L1"]; j, i = int((y1-Y1)/32), int((X0-x0)/32); n = int((X1-X0)/32); g2[j:j+n, i:i+n] = shrink(g1, 4)
    wr("ground_L2", g2, "L2"); log("done")
