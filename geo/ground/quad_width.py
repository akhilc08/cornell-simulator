"""How wide are the walks of the Arts Quad really? Mean brightness profile across every strip, straightened on its own middle line, in each aerial.  $GP geo/ground/quad_width.py"""
import os, pickle, numpy as np, rasterio, cv2
from scipy import ndimage as ndi
O = os.path.expanduser("~/scratch/ground2"); Q = (-12, 62, 122, 308); T = np.arange(-5, 5.01, .1); out = {}
F = {y: rasterio.open(os.path.expanduser(f"~/data/ortho/{y}.tif")) for y in ("2007", "2012", "2015", "2018", "2023")}
for n, k in enumerate(pickle.load(open(O+"/strips.pkl", "rb"))):
    m = k["mid"]; ins = (m[:, 0] > Q[0]) & (m[:, 0] < Q[2]) & (m[:, 1] > Q[1]) & (m[:, 1] < Q[3])
    if ins.sum() < 15 or k["cls"] not in (9, 10): continue
    d = np.gradient(m, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; nn = np.stack([-d[:, 1], d[:, 0]], 1); s = np.zeros(len(m), bool); s[4:-4] = 1; s &= ins; P = m[s][:, None]+nn[s][:, None]*T[None, :, None]; o = []; row = []
    for y, f in F.items():
        a = f.transform.a; x0, y1 = P[..., 0].min()-2, P[..., 1].max()+2; w = f.read((1, 2, 3), window=rasterio.windows.from_bounds(x0, P[..., 1].min()-2, P[..., 0].max()+2, y1, f.transform)).astype(float); g = 1.0*w[0]+.0*w[1]+.6*w[2]-.6*w[1]
        v = ndi.map_coordinates(g, [(y1-P[..., 1])/a-.5, (P[..., 0]-x0)/a-.5], order=1, mode="nearest"); c = v[:, np.abs(T) < .8].mean(1); 
        # line up every cross-section on its own (the fitted middle may wander), then average
        p = np.median(v, 0); 
        for _ in range(3):
            q = ndi.gaussian_filter1d(ndi.gaussian_filter1d(v, 3, axis=0), 1, axis=1); sh = [max(range(-8, 9), key=lambda h: np.corrcoef(np.roll(r, h)[10:-10], p[10:-10])[0, 1]) for r in q]; p = np.median([np.roll(r, h) for r, h in zip(v, sh)], 0)
        top = p[np.abs(T) < .7].mean(); lo_, hi_ = p[(T < -2.8) & (T > -4.2)].mean(), p[(T > 2.8) & (T < 4.2)].mean(); i0 = len(T)//2
        def edge(z, b):
            h = (top+b)/2; j = 0
            while j < len(z)-1 and (z[j] > h) == (top > b): j += 1
            return j*.1
        L, R_ = edge(p[i0::-1], lo_), edge(p[i0:], hi_); row.append("%s %.1f(%+.0f)" % (y, L+R_, top-(lo_+hi_)/2)); o.append((L+R_, top-(lo_+hi_)/2))
    g = [w for w, c in o if c > 20 and 2 < w < 6]; out[n] = float(np.clip(np.median(g) if g else k["w"]*1.25, 2.9, 4.2)) if not 2313 <= n <= 2314 else k["w"]
    print("%.1f " % out[n], end=""); print("%4d cls %2d fit %.2f len %3.0f mid (%.0f,%.0f) | " % (n, k["cls"], k["w"], k["s"][-1], *m[s].mean(0))+"  ".join(row))
import json; json.dump(out, open(O+"/quad_width.json", "w"))
