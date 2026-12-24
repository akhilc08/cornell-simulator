"""Census step 2: decide which lidar returns are plants. Per 500 m tile (with 12 m overlap), local shape of the 14 nearest
neighbours plus how many pulses were split. Saves the plant returns of each tile: x y z hag score."""
import numpy as np, laspy, rasterio, concurrent.futures as cf, sys, time
from rasterio.windows import from_bounds
from scipy.spatial import cKDTree
from cfg import *
R = 0.5; ax0, ay0, ax1, ay1 = AREA; PAD = 12; VP = f"{OUT}/veg"; os.makedirs(VP, exist_ok=True)
def load(ix, iy):
    L = []; x0, y0 = ix*TILE-PAD, iy*TILE-PAD; x1, y1 = x0+TILE+2*PAD, y0+TILE+2*PAD
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            f = lidar_tile(ix+a, iy+b)
            if not os.path.exists(f) or os.path.getsize(f) < 5000: continue
            p = laspy.read(f); x, y = np.asarray(p.x), np.asarray(p.y); c = np.asarray(p.classification)
            m = (x >= x0) & (x < x1) & (y >= y0) & (y < y1) & (c != 7) & (c != 18)
            L.append(np.stack([x[m], y[m], np.asarray(p.z)[m], np.asarray(p.number_of_returns)[m].astype(float), np.asarray(p.return_number)[m].astype(float), c[m].astype(float), np.asarray(p.intensity)[m].astype(float)], 1))
    return np.concatenate(L) if L else np.zeros((0, 7))
def ras(name, q):
    with rasterio.open(f"{OUT}/{name}.tif") as s:
        a = s.read(1); return a[((ay1-q[:, 1])/R).astype(int).clip(0, a.shape[0]-1), ((q[:, 0]-ax0)/R).astype(int).clip(0, a.shape[1]-1)]
def job(t):
    ix, iy = t; P = load(ix, iy)
    if len(P) < 100: return t, 0, 0
    hag = P[:, 2]-ras("dtm", P); inb = ras("bld", P) > 0
    k = (hag > 0.35) & (hag < 60) & (P[:, 5] != 2) & (P[:, 5] != 17); Q = P[k]; h = hag[k]; ib = inb[k]
    if len(Q) < 50: return t, 0, 0
    tr = cKDTree(Q[:, :3]); d, n = tr.query(Q[:, :3], k=14, workers=1); C = Q[n, :3]; C = C-C.mean(1, keepdims=True)
    cov = np.einsum("nki,nkj->nij", C, C)/14; w, v = np.linalg.eigh(cov); l1 = np.maximum(w[:, 2], 1e-9)
    sca = w[:, 0]/l1; pla = (w[:, 1]-w[:, 0])/l1; lin = (w[:, 2]-w[:, 1])/l1; nz = np.abs(v[:, 2, 0]); rough = np.sqrt(np.maximum(w[:, 0], 0))   # rough = thickness of the local sheet, metres
    multi = (Q[:, 3] > 1).astype(float); mm = multi[n].mean(1); notlast = (Q[:, 4] < Q[:, 3]).astype(float)[n].mean(1); dens = d[:, -1]
    # plant likelihood: thick, scattered neighbourhoods and split pulses; roofs are thin sheets of single returns
    s = 1.3*np.clip((rough-0.07)/0.22, 0, 1)+0.9*np.clip((sca-0.02)/0.12, 0, 1)+1.2*np.clip((mm-0.15)/0.6, 0, 1)+0.5*np.clip(notlast/0.5, 0, 1)-1.25-0.45*ib
    s2 = s[n].mean(1); s2 = s2[n].mean(1)*0.6+s2*0.4
    core = (Q[:, 0] >= ix*TILE) & (Q[:, 0] < (ix+1)*TILE) & (Q[:, 1] >= iy*TILE) & (Q[:, 1] < (iy+1)*TILE)
    O = np.stack([Q[:, 0], Q[:, 1], Q[:, 2], h, s2, lin, rough, mm, ib, Q[:, 6], nz], 1)[core].astype("f4")
    np.save(f"{VP}/{ix}_{iy}.npy", O); return t, len(O), int((O[:, 4] > 0).sum())
if __name__ == "__main__":
    T = [tuple(map(int, a.split(","))) for a in sys.argv[1:]] or tiles(); t0 = time.time(); tot = np.zeros(2)
    with cf.ProcessPoolExecutor(12) as ex:
        for t, a, b in ex.map(job, T): tot += (a, b); print(t, a, b, round(time.time()-t0), "s", flush=True)
    print("C2_DONE", tot)
