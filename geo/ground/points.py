"""Lidar ground, water, bridge-deck and object points of CORE as flat arrays.  $GP geo/ground/points.py -> ~/scratch/ground2/pts.npz
g: x y z intensity (class 2 and 20), w: water (9), b: bridge deck (17), o: everything else within 3 m above the lidar's own bare earth (kerbside, steps, walls, cars, shrubs)"""
import os, glob, numpy as np, laspy, rasterio, concurrent.futures as cf
D = os.path.expanduser("~/data"); O = os.path.expanduser("~/scratch/ground2"); os.makedirs(O, exist_ok=True)
def tile(f):
    p = laspy.read(f); x, y, z = (np.asarray(v, np.float64) for v in (p.x, p.y, p.z)); c = np.asarray(p.classification); it = np.asarray(p.intensity).astype(np.float32)
    rn, nr = np.asarray(p.return_number), np.asarray(p.number_of_returns); out = {}
    dt = rasterio.open(D+"/world/dtm.tif"); i = np.clip(((x+1500)/.5).astype(int), 0, 6999); j = np.clip(((1500-y)/.5).astype(int), 0, 5999)
    a, b = i.min(), j.min(); w = dt.read(1, window=((b, j.max()+1), (a, i.max()+1))); h = z-w[j-b, i-a]
    for k, m in (("g", (c == 2)|(c == 20)), ("w", c == 9), ("b", c == 17), ("o", (c == 1)&(h < 3)&(h > -1))):
        q = np.stack([x[m], y[m], z[m]], 1).astype(np.float32); out[k] = q; out[k+"i"] = it[m]
        if k == "o": out["oh"] = h[m].astype(np.float32); out["on"] = (rn[m] == nr[m])
    return out
if __name__ == "__main__":
    with cf.ProcessPoolExecutor(8) as ex: R = list(ex.map(tile, sorted(glob.glob(D+"/lidar/t_*.laz"))))
    A = {k: np.concatenate([r[k] for r in R]) for k in R[0]}; np.savez(O+"/pts.npz", **A); print({k: v.shape for k, v in A.items()})
