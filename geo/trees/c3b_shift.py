"""Census step 3b, part one: where does a tall crown really appear in each aerial?
An ordinary orthophoto draws a crown of height h at (x, y) + h*(kx, ky): it leans away from the camera. (kx, ky) changes slowly inside one
flight strip and jumps at the seams. For windows of 250 m every 125 m, (kx, ky) is the shift that lets the crown map explain the picture best
(R2 of a small regression crown mask ~ colour and texture). Outliers go by a weighted median over the neighbours. -> out/shift2.pkl"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"): os.environ[v] = "1"
import numpy as np, rasterio, sys, time, pickle, glob, concurrent.futures as cf
from rasterio.windows import from_bounds
from scipy import ndimage as ndi
from numba import njit
from cfg import *
LAY = {"s23": ("2023", 3), "cir": ("2023_cir", 3), "201909": ("naip_201909", 4), "202110": ("naip_202110", 4), "202210": ("naip_202210", 4), "202410": ("naip_202410", 4)}
STEP, WIN = 125, 250; GX, GY = (AREA[2]-AREA[0])//STEP, (AREA[3]-AREA[1])//STEP
def read(name, b, n):
    with rasterio.open(f"{ORT}/{name}.tif") as s:
        a = s.read(list(range(1, n+1)), window=from_bounds(*b, s.transform), boundless=True, fill_value=0).astype("f4")
    f = a.shape[1]//int(b[3]-b[1]); return a.reshape(n, a.shape[1]//f, f, a.shape[2]//f, f)
@njit(cache=True)
def disk(H, W, X, Y, R, x0, y1):
    m = np.zeros((H, W), np.float32)
    for n in range(len(X)):
        x, y, r = X[n], Y[n], R[n]*.95
        for j in range(max(0, int(y1-y-r)), min(H, int(y1-y+r)+1)):
            for i in range(max(0, int(x-r-x0)), min(W, int(x+r-x0)+1)):
                if (x0+i+.5-x)**2+(y1-j-.5-y)**2 < r*r: m[j, i] = 1
    return m
def window(t):
    gx, gy = t; cx, cy = AREA[0]+(gx+.5)*STEP, AREA[1]+(gy+.5)*STEP; b = (cx-WIN/2, cy-WIN/2, cx+WIN/2, cy+WIN/2); x0, y1 = b[0], b[3]
    s = (np.abs(X-cx) < WIN/2+15) & (np.abs(Y-cy) < WIN/2+15) & (H_ > 6) & (R_ > 1.4); x, y, h, r = X[s], Y[s], H_[s], R_[s]; o = {}
    for key, (name, n) in LAY.items():
        o[key] = (0., 0., 0.)
        if len(x) < 12: continue
        Q = read(name, b, n); mu = Q.mean((2, 4)); ok = mu[:3].sum(0) > 6
        if ok.mean() < .6: continue
        sd = ndi.uniform_filter(Q.std((2, 4)).mean(0), 3); lum = mu[:3].mean(0); m5 = ndi.uniform_filter(mu, (0, 5, 5))
        w = (ok & (lum > (78 if key in ("s23", "cir") else 44))).ravel()            # shadows are dark and lie beside every tree: leave them out
        if w.sum() < 8000: continue
        F = np.stack([np.ones_like(sd), *(mu/255), *((mu/255)**2), sd/40, (sd/40)**2, *(m5/255)]).reshape(3+3*n, -1)[:, w]; C = np.linalg.pinv(F @ F.T+np.eye(len(F))*1e-2)
        def score(k):
            m = disk(WIN, WIN, x+h*.75*k[0], y+h*.75*k[1], r, x0, y1).ravel()[w]; m = m-m.mean(); c = F @ m; return float(c @ C @ c/max((m*m).sum(), 1))
        g = np.arange(-.4, .401, .1); S = {(a, c): score((a, c)) for a in g for c in g}; k = max(S, key=S.get); med = np.median(list(S.values()))
        for st in (.05, .025): cand = [(k[0]+a*st, k[1]+c*st) for a in (-1, 0, 1) for c in (-1, 0, 1)]; v = [score(c) for c in cand]; k = cand[int(np.argmax(v))]
        o[key] = (k[0], k[1], max(v)-med if max(abs(k[0]), abs(k[1])) < .39 else 0.)
    return t, o
def crowns():
    R = [r for f in sorted(glob.glob(f"{OUT}/crown/*.pkl")) for r in pickle.load(open(f, "rb")) if not r.get("unseen")]
    return [np.array([r[k] for r in R], float) for k in ("cx", "cy", "h", "r")]
def wmed(v, w): o = np.argsort(v); c = np.cumsum(w[o]); return v[o][np.searchsorted(c, c[-1]/2)]
if __name__ == "__main__":
    t0 = time.time(); X, Y, H_, R_ = crowns(); print(len(X), "crowns", flush=True); G = {k: np.zeros((3, GY, GX)) for k in LAY}
    with cf.ProcessPoolExecutor(12) as ex:                                          # forked: the crown arrays are shared
        for (gx, gy), o in ex.map(window, [(i, j) for i in range(GX) for j in range(GY)], chunksize=8):
            for k, v in o.items(): G[k][:, gy, gx] = v
    print("windows", round(time.time()-t0), "s", flush=True); out = {}
    for k, g in G.items():
        s = np.zeros((2, GY, GX))
        for j in range(GY):
            for i in range(GX):
                a, b, c, d = max(j-3, 0), j+4, max(i-3, 0), i+4; jj, ii = np.mgrid[a:min(b, GY), c:min(d, GX)]; w = (g[2, a:b, c:d]**2*np.exp(-((jj-j)**2+(ii-i)**2)/5.)).ravel()+1e-9
                s[0, j, i], s[1, j, i] = wmed(g[0, a:b, c:d].ravel(), w), wmed(g[1, a:b, c:d].ravel(), w)
        out[k] = np.stack([ndi.gaussian_filter(s[0], .7), ndi.gaussian_filter(s[1], .7)]); m = g[2] > .02
        print(k, "clear windows %.2f" % m.mean(), "typical gain %.3f" % np.median(g[2][m]) if m.any() else "", "rms to smooth %.3f" % np.sqrt(np.mean((g[:2]-out[k])[:, m]**2)) if m.any() else ""); print("  kx", np.round(out[k][0][::8, ::6], 2).tolist()); print("  ky", np.round(out[k][1][::8, ::6], 2).tolist(), flush=True)
    pickle.dump(dict(step=STEP, raw=G, k=out), open(f"{OUT}/shift2.pkl", "wb")); print("SHIFT_DONE", round(time.time()-t0), "s")
