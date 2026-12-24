"""Census step 3c: trees felled since the lidar of May 2020. Where a crown stood there is now sunlit lawn or paving: lit and, unlike leaves, smooth from
pixel to pixel. g_<year> = [median roughness of the lit pixels in the inner crown over the median of living crowns that year, share that is lit].
Score = mean log roughness of both Octobers; r["gone"] is set where it is far below what living inventory trees show. python c3c_gone.py [pic] draws suspects."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
import numpy as np, pickle, sys, time, concurrent.futures as cf
from scipy import ndimage as ndi
from cfg import *
from c3b_colour import read, lean, LAY, PAD, R
YEARS = ("202210", "202410"); LIVE = {"202210": 8.3, "202410": 15.8}      # typical roughness of crowns, measured on inventory trees
def job(t):
    ix, iy = t; f = f"{OUT}/crown/{ix}_{iy}.pkl"; rec = pickle.load(open(f, "rb")); T = rec                    # trees the lidar missed have a provisional size from c3b_colour.py
    if not T: return t, 0
    b = (ix*TILE-PAD, iy*TILE-PAD, (ix+1)*TILE+PAD, (iy+1)*TILE+PAD); x0, y1 = b[0], b[3]
    for key in YEARS:
        A = read(*(LAY[key][0], b, 4)); lum = A[:3].mean(0); m = ndi.uniform_filter(lum, 3); sd = np.sqrt(np.maximum(ndi.uniform_filter(lum*lum, 3)-m*m, 0)); lit = lum > 62
        for r in T:
            kx, ky = lean(key, r["cx"], r["cy"]); rr = max(r["r"]*.6, .8); x, y = r["cx"]+r["h"]*.75*kx, r["cy"]+r["h"]*.75*ky
            i0, i1, j0, j1 = max(int((x-rr-x0)/R), 0), min(int((x+rr-x0)/R)+1, A.shape[2]), max(int((y1-y-rr)/R), 0), min(int((y1-y+rr)/R)+1, A.shape[1]); r["g_"+key] = None
            if i1 <= i0 or j1 <= j0: continue
            yy, xx = np.ogrid[j0:j1, i0:i1]; k = ((x0+(xx+.5)*R-x)**2+(y1-(yy+.5)*R-y)**2) < rr**2
            if not k.any() or lum[j0:j1, i0:i1][k].max() <= 0: continue
            l = lit[j0:j1, i0:i1] & k; r["g_"+key] = [round(float(np.median(sd[j0:j1, i0:i1][l]))/LIVE[key], 3) if l.sum() > 3 else 1., round(float(l.sum()/k.sum()), 3)]
    pickle.dump(rec, open(f, "wb")); return t, len(T)
if __name__ == "__main__":
    t0 = time.time()
    with cf.ProcessPoolExecutor(12) as ex: n = sum(r[1] for r in ex.map(job, tiles()))
    import glob; Q = [r for f in sorted(glob.glob(f"{OUT}/crown/*.pkl")) for r in pickle.load(open(f, "rb")) if not r.get("unseen") and r["h"] > 5 and r["r"] > 1.5 and all(r.get("g_"+k) for k in YEARS)]
    G = np.array([[r["g_202210"][0], r["g_202210"][1], r["g_202410"][0], r["g_202410"][1], r["inv"] is not None, r["cx"], r["cy"]] for r in Q]); iv = G[:, 4] > 0; score = np.where((G[:, 1] > .4) & (G[:, 3] > .4), .5*np.log(np.maximum(G[:, 0], .05))+.5*np.log(np.maximum(G[:, 2], .05)), 0)
    print("GONE_DONE", n, round(time.time()-t0), "s; crowns tested", len(Q), "score of inventory trees, percentiles 0.5 1 2 5 50", np.percentile(score[iv], [.5, 1, 2, 5, 50]).round(2), "others", np.percentile(score[~iv], [.5, 1, 2, 5, 50]).round(2))
    i = int(np.argmin(np.hypot(G[:, 5]-5.8, G[:, 6]-194.6))); print("number 63:", Q[i]["g_202210"], Q[i]["g_202410"], "score", score[i].round(2)); pickle.dump([(q["cx"], q["cy"], float(v)) for q, v in zip(Q, score)], open(f"{OUT}/gone.pkl", "wb"))
    if len(sys.argv) > 1:                                          # contact sheet: suspects at rising scores, 2019 beside 2022 and 2024
        import cv2, rasterio; from rasterio.windows import from_bounds
        o = np.argsort(score); core = (np.abs(G[:, 6]) < 1500) & (G[:, 5] > -1500) & (G[:, 5] < 2000); o = o[core[o]]; rows = []; row = []
        for lim in (-1.6, -1.4, -1.2, -1.05, -.9, -.8, -.7, -.6):
            c = [k for k in o if lim <= score[k] < lim+.1][:3]
            for k in c:
                x, y = G[k, 5], G[k, 6]; im = []
                for lay in ("naip_201909", "naip_202210", "naip_202410"):
                    with rasterio.open(f"{ORT}/{lay}.tif") as s: a = s.read([1, 2, 3], window=from_bounds(x-15, y-15, x+15, y+15, s.transform), boundless=True).transpose(1, 2, 0)[..., ::-1]
                    a = np.ascontiguousarray(cv2.resize(a, (160, 160), interpolation=cv2.INTER_CUBIC)); cv2.circle(a, (80, 80), int(Q[k]["r"]*160/30), (255, 255, 255), 1, cv2.LINE_AA); im.append(a)
                im = np.hstack(im); cv2.putText(im, "%.2f h%.0f%s" % (score[k], Q[k]["h"], " inv" if iv[k] else ""), (4, 14), 0, .45, (0, 255, 255), 1, cv2.LINE_AA); row.append(im)
                if len(row) == 3: rows.append(np.hstack(row)); row = []
        cv2.imwrite(sys.argv[1], np.vstack(rows), [1, 90])
