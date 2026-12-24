"""How far is each aerial from the lidar at ground level?  Sub-pixel phase correlation of edge pictures in windows of open, flat ground.
Compares lidar intensity (asphalt dark, grass bright) with NIR or green, prints the median shift and its spread, writes align.json."""
import os, sys, json, numpy as np, rasterio, cv2
from rasterio.windows import from_bounds
from scipy import ndimage as ndi
D = os.path.expanduser("~/data"); R = 0.25
def rd(f, b, box, r=R):
    d = rasterio.open(f); x0, y0, x1, y1 = box
    return d.read(b, window=from_bounds(x0, y0, x1, y1, d.transform), out_shape=(int((y1-y0)/r), int((x1-x0)/r)), resampling=rasterio.enums.Resampling.bilinear).astype(np.float32)
def edge(a, s=1.2):
    a = ndi.gaussian_filter(a, s); gx, gy = ndi.sobel(a, 1), ndi.sobel(a, 0); m = np.hypot(gx, gy); return m
def ncc_shift(a, b, m, rmax=16):
    """best integer+parabola shift (dx,dy pixels) that moves b onto a, masked"""
    best = None; S = np.zeros((2*rmax+1, 2*rmax+1)); a0 = np.where(m, a-a[m].mean(), 0)
    for dy in range(-rmax, rmax+1):
        for dx in range(-rmax, rmax+1):
            bb = np.roll(b, (dy, dx), (0, 1)); v = bb[m]; v = v-v.mean(); S[dy+rmax, dx+rmax] = (a0[m]*v).sum()/np.sqrt((a0[m]**2).sum()*(v**2).sum()+1e-9)
    j, i = np.unravel_index(S.argmax(), S.shape)
    if 0 < i < 2*rmax and 0 < j < 2*rmax:
        px = 0.5*(S[j, i-1]-S[j, i+1])/(S[j, i-1]-2*S[j, i]+S[j, i+1]); py = 0.5*(S[j-1, i]-S[j+1, i])/(S[j-1, i]-2*S[j, i]+S[j+1, i])
    else: px = py = 0
    return (i-rmax+px)*R, (j-rmax+py)*R, S.max()
if __name__ == "__main__":
    wins = [(x, y, x+120, y+120) for x in range(-1400, 1900, 240) for y in range(-1400, 1400, 240)]
    dsm, dtm = rasterio.open(D+"/world/dsm.tif"), rasterio.open(D+"/world/dtm.tif"); import concurrent.futures as cf
    def one(w, f, b):
        it = np.clip(rd(D+"/world/inten.tif", 1, w), 0, 6000); h = rd(D+"/world/dsm.tif", 1, w)-rd(D+"/world/dtm.tif", 1, w)
        m = ndi.binary_erosion(h < 0.4, iterations=4); m[:20] = m[-20:] = False; m[:, :20] = m[:, -20:] = False
        if m.mean() < 0.35: return None
        o = rd(f, b, w); return (*w[:2], *ncc_shift(edge(np.log(it+200)), edge(np.log(o+20)), m))
    out = {}
    for n, b in (("2023", 4), ("2018", 4), ("2015", 4), ("2012", 4), ("2007", 1), ("naip_2024", 4), ("naip_2022", 4), ("naip_2021", 4), ("naip_2019", 4), ("naip_2015", 4)):
        f = f"{D}/ortho/{n}.tif"
        if not os.path.exists(f): continue
        with cf.ProcessPoolExecutor(12) as ex: r = [v for v in ex.map(one, wins, [f]*len(wins), [b]*len(wins)) if v and v[4] > 0.35]
        if not r: print(n, "no windows"); continue
        A = np.array(r); q = np.percentile(A[:, 2:4], [25, 50, 75], axis=0)
        print(n, len(r), "windows  shift east %.2f north %.2f m   quartiles e %.2f..%.2f n %.2f..%.2f   ncc %.2f" % (q[1, 0], -q[1, 1], q[0, 0], q[2, 0], -q[2, 1], -q[0, 1], np.median(A[:, 4])), flush=True); out[n] = A.tolist()
    json.dump(out, open(D+"/ortho/align.json", "w"))
