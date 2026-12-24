"""Valley survey tiles with height above ground and roughness, for roofs.py.
  $GEO geo/buildings/valley_points.py     -> ~/scratch/buildings/valley/p_<ix>_<iy>.npz   (once, after fetch_valley.py)
  gather(x0, y0, x1, y1) gives the same five arrays as roofs.gather_core; ground(x, y) is the bare earth."""
import os, sys, glob, math, numpy as np, concurrent.futures as cf
from scipy.spatial import cKDTree
from scipy import ndimage as ndi
S = os.path.expanduser("~/scratch/buildings/valley"); T = 500; M = 12; G = 2.
def prepare(f):
    from classify import pca
    n = os.path.basename(f)[2:-4]; o = f"{S}/p_{n}.npz"
    if os.path.exists(o): return n, 0
    d = np.load(f); X = d["xyz"].astype("f8"); a = d["att"]
    if len(X) < 10: np.savez(o, xyz=X.astype("f4"), cl=a[:, 0], ret=a[:, 1], hag=np.zeros(len(X), "f4"), rough=np.full(len(X), 255, "u1"), gz=np.zeros((2, 2), "f4")); return n, len(X)
    ix, iy = map(int, n.split("_")); x0, y0 = ix*T-M, iy*T-M; w = int((T+2*M)/G); i = np.clip(((X[:, 0]-x0)/G).astype(int), 0, w-1); j = np.clip(((X[:, 1]-y0)/G).astype(int), 0, w-1); g = a[:, 0] == 2; gz = np.full((w, w), np.inf)
    np.minimum.at(gz, (j[g], i[g]), X[g, 2]); bad = ~np.isfinite(gz)
    if bad.all(): gz[:] = X[:, 2].min(); bad[:] = False
    k = ndi.distance_transform_edt(bad, return_distances=False, return_indices=True); gz = gz[tuple(k)]; gz = np.where(bad, ndi.gaussian_filter(gz, 2.5), gz).astype("f4")
    u = np.clip((X[:, 0]-x0)/G-.5, 0, w-1.001); v = np.clip((X[:, 1]-y0)/G-.5, 0, w-1.001); p, q = u.astype(int), v.astype(int); s, t = u-p, v-q; h = X[:, 2]-((gz[q, p]*(1-s)+gz[q, p+1]*s)*(1-t)+(gz[q+1, p]*(1-s)+gz[q+1, p+1]*s)*t)
    rough = np.full(len(X), 255, "u1"); m = np.flatnonzero(h > 1.2)
    if len(m) > 20:
        Y = X[m]-[x0, y0, 0]; dd, kk = cKDTree(Y).query(Y, k=10, workers=1); r, _ = pca(Y, kk, dd, 2.4); rough[m] = r
    c = (X[:, 1]-y0).astype(int)//10*1000+(X[:, 0]-x0).astype(int)//10; so = np.argsort(c, kind="stable"); np.savez(o, xyz=X[so].astype("f4"), cl=a[so, 0], ret=np.where(a[so, 2] == 1, 2, (a[so, 1] == a[so, 2]).astype("u1")).astype("u1"), hag=h[so].astype("f4"), rough=rough[so], gz=gz, cell=c[so].astype("i4")); return n, len(X)
_C = {}
def tile(ix, iy):
    k = (ix, iy)
    if k not in _C:
        if len(_C) > 5: _C.clear()
        try: d = np.load(f"{S}/p_{ix}_{iy}.npz"); _C[k] = {a: d[a] for a in d.files}
        except FileNotFoundError: _C[k] = None
    return _C[k]
def home(x0, y0, x1, y1): return math.floor((x0+x1)/2/T), math.floor((y0+y1)/2/T)
def gather(x0, y0, x1, y1):
    ix, iy = home(x0, y0, x1, y1); out = []; seen = [(ix, iy)]
    # big buildings reach into the next tiles
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            a, b = ix+dx, iy+dy
            if (dx or dy) and (x0 < a*T+T and x1 > a*T and y0 < b*T+T and y1 > b*T) and max(x1-x0, y1-y0) > 2*M+20: seen.append((a, b))
    for a, b in seen:
        d = tile(a, b)
        if d is None or "cell" not in d: continue
        j0, j1 = int(max(0, (y0-b*T+M)//10)), int(min((T+2*M)//10, (y1-b*T+M)//10)); L = [slice(np.searchsorted(d["cell"], j*1000+max(0, int((x0-a*T+M)//10))), np.searchsorted(d["cell"], j*1000+int((x1-a*T+M)//10)+1)) for j in range(j0, j1+1)]
        if not L: continue
        X = np.concatenate([d["xyz"][s] for s in L]).astype("f8"); k = (X[:, 0] >= x0) & (X[:, 0] <= x1) & (X[:, 1] >= y0) & (X[:, 1] <= y1)
        if (a, b) != (ix, iy): k &= (X[:, 0] >= a*T) & (X[:, 0] < a*T+T) & (X[:, 1] >= b*T) & (X[:, 1] < b*T+T)
        elif len(seen) > 1: k &= ~np.any([(X[:, 0] >= p*T) & (X[:, 0] < p*T+T) & (X[:, 1] >= q*T) & (X[:, 1] < q*T+T) for p, q in seen[1:] if tile(p, q) is not None] or [np.zeros(len(X), bool)], 0)
        out.append([X[k]]+[np.concatenate([d[n][s] for s in L])[k] for n in ("cl", "ret", "hag", "rough")])
    if not out: return np.zeros((0, 3)), np.zeros(0, "u1"), np.zeros(0, int), np.zeros(0, "f4"), np.zeros(0, "u1")
    r = [np.concatenate(c) for c in zip(*out)]; r[2] = r[2].astype(int); return tuple(r)
def ground(x, y):
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float)); d = tile(math.floor(x.mean()/T), math.floor(y.mean()/T)); a, b = math.floor(x.mean()/T)*T-M, math.floor(y.mean()/T)*T-M
    if d is None: return np.full(len(x), 120.)
    g = d["gz"]; w = g.shape[0]; u = np.clip((x-a)/G-.5, 0, w-1.001); v = np.clip((y-b)/G-.5, 0, w-1.001); p, q = u.astype(int), v.astype(int); s, t = u-p, v-q; return (g[q, p]*(1-s)+g[q, p+1]*s)*(1-t)+(g[q+1, p]*(1-s)+g[q+1, p+1]*s)*t
if __name__ == "__main__":
    F = sorted(glob.glob(f"{S}/v_*.npz"), key=lambda f: -os.path.getsize(f)); F = [f for f in F if ".tmp" not in f]
    with cf.ProcessPoolExecutor(10) as ex: R = list(ex.map(prepare, F, chunksize=2))
    print(len(R), "tiles", sum(r[1] for r in R)/1e6, "M points")
