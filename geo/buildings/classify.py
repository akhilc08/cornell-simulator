"""The survey has no building class, so tell roofs from trees: local thickness and tilt of the point surface.
Adds to the point store: hag.npy (height above bare earth, m), rough.npy (rms distance to the local plane, cm, 255 = lone or ground), nz.npy (|normal z| x 255).
  $GEO geo/buildings/classify.py"""
import os, sys, numpy as np, rasterio, numba as nb, concurrent.futures as cf
from scipy.spatial import cKDTree
from points import Points, OUT, X0, Y0, X1, Y1, W, H
R = 0.5

@nb.njit(cache=True, fastmath=True)
def pca(P, idx, dist, rmax):
    n = len(idx); rough = np.full(n, 255, np.uint8); nz = np.zeros(n, np.uint8)
    for i in range(n):
        m = 0; cx = cy = cz = 0.0
        for k in range(idx.shape[1]):
            if dist[i, k] > rmax: break
            j = idx[i, k]; cx += P[j, 0]; cy += P[j, 1]; cz += P[j, 2]; m += 1
        if m < 5: continue
        cx /= m; cy /= m; cz /= m; C = np.zeros((3, 3))
        for k in range(m):
            j = idx[i, k]; a, b, c = P[j, 0]-cx, P[j, 1]-cy, P[j, 2]-cz
            C[0, 0] += a*a; C[0, 1] += a*b; C[0, 2] += a*c; C[1, 1] += b*b; C[1, 2] += b*c; C[2, 2] += c*c
        C[1, 0] = C[0, 1]; C[2, 0] = C[0, 2]; C[2, 1] = C[1, 2]
        w, v = np.linalg.eigh(C / m)
        rough[i] = min(254, int(np.sqrt(max(w[0], 0.0)) * 100 + 0.5)); nz[i] = int(abs(v[2, 0]) * 255)
    return rough, nz

def tile(t):
    x0, y0 = t; S, M = 250, 6; P = Points(); a = np.load(f"{OUT}/hag.npy", mmap_mode="r")
    # gather global indices row by row so results can be written back in place
    j = np.arange(max(0, y0-M-Y0), min(H, y0+S+M-Y0)); i0, i1 = max(0, x0-M-X0), min(W, x0+S+M-X0)
    ix = np.concatenate([np.arange(P.start[r*W+i0], P.start[r*W+i1]) for r in j]) if len(j) else np.zeros(0, int)
    h = a[ix]; ix = ix[(h > 1.2) & (h < 90)]
    if len(ix) < 20: return None
    X = P.xyz[ix].astype(np.float64); X[:, :2] -= (x0, y0)
    d, k = cKDTree(X).query(X, k=12, workers=1); r, n = pca(X, k, d, 2.2)
    q = (X[:, 0] >= 0) & (X[:, 0] < S) & (X[:, 1] >= 0) & (X[:, 1] < S); return ix[q], r[q], n[q]

if __name__ == "__main__":
    P = Points()
    with rasterio.open(os.path.expanduser("~/data/world/dtm.tif")) as s: D = s.read(1)
    N = len(P.xyz); hag = np.zeros(N, "f4")
    for a in range(0, N, 4_000_000):
        p = P.xyz[a:a+4_000_000]; u = (p[:, 0]-X0)/R-.5; v = (Y1-p[:, 1])/R-.5
        i = np.clip(np.round(u).astype(int), 0, D.shape[1]-1); j = np.clip(np.round(v).astype(int), 0, D.shape[0]-1); hag[a:a+len(p)] = p[:, 2]-D[j, i]
    np.save(f"{OUT}/hag.npy", hag); rough = np.full(N, 255, "u1"); nz = np.zeros(N, "u1")
    T = [(x, y) for x in range(X0, X1, 250) for y in range(Y0, Y1, 250)]
    with cf.ProcessPoolExecutor(12) as ex:
        for r in ex.map(tile, T):
            if r is not None: rough[r[0]] = r[1]; nz[r[0]] = r[2]
    np.save(f"{OUT}/rough.npy", rough); np.save(f"{OUT}/nz.npy", nz)
    print("above ground", (hag > 1.2).sum()/1e6, "M; smooth (<10 cm)", (rough < 10).sum()/1e6, "M")
