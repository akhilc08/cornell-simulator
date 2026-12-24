"""October colour per species and per crown, from the f_* samples. python vcol.py            prints medians
  python vcol.py out.jpg scale x0,y0,x1,y1 ...   aerial left, crowns filled with their sampled sunlit reflectance right (same display curve on both)"""
import sys, pickle, glob, json, numpy as np, cv2, rasterio, collections
from rasterio.windows import from_bounds
from cfg import *
from species import key
C = json.load(open(f"{OUT}/calib.json")); R = [r for f in sorted(glob.glob(f"{OUT}/crown/*.pkl")) for r in pickle.load(open(f, "rb")) if not r.get("unseen")]
show = lambda c: (np.clip(c*3.2, 0, 1)**(1/2.2)*255).astype("uint8")
if len(sys.argv) < 3:
    G = collections.defaultdict(list)
    for r in R:
        if r["inv"] and r["h"] > 6 and r["r"] > 2 and r["f_202210"] and r["f_202410"]: G[key(r["inv"]["bot"], r["inv"]["com"])[1]].append(r["f_202210"][:7]+r["f_202410"][:7])
    for k, v in sorted(G.items(), key=lambda a: -len(a[1])):
        v = np.array(v); a, b = v[:, 0]/v[:, 1], v[:, 7]/v[:, 8]; print("%-14s n %4d  2022 rgb %s  R/G p10 %.2f med %.2f p90 %.2f  B/G %.2f sun %.2f | 2024 rgb %s R/G p10 %.2f med %.2f p90 %.2f | year to year r %.2f" % (k, len(v), np.median(v[:, :3], 0).round(3), *np.percentile(a, [10, 50, 90]), np.median(v[:, 2]/v[:, 1]), np.median(v[:, 6]), np.median(v[:, 7:10], 0).round(3), *np.percentile(b, [10, 50, 90]), np.corrcoef(np.log(a), np.log(b))[0, 1]))
    sys.exit()
out, S_ = sys.argv[1], float(sys.argv[2]); K = pickle.load(open(f"{OUT}/shift2.pkl", "rb")); rows = []
for a in sys.argv[3:]:
    x0, y0, x1, y1 = map(float, a.split(",")); W, H = int((x1-x0)*S_), int((y1-y0)*S_); row = []
    for lay in ("202210", "202410"):
        with rasterio.open(f"{ORT}/naip_{lay}.tif") as s: p = s.read([1, 2, 3], window=from_bounds(x0, y0, x1, y1, s.transform)).astype("f4")
        p = np.stack([np.clip(g_*(p[q]/255)**g+b, 0, 1) for q, (g, g_, b, *_r) in enumerate(C[lay][:3])], -1); p = cv2.resize(p, (W, H), interpolation=cv2.INTER_CUBIC); p = np.ascontiguousarray(show(p)[..., ::-1]); o = (p*.35).astype("uint8")
        for r in sorted((r for r in R if x0 < r["x"] < x1 and y0 < r["y"] < y1 and r["f_"+lay]), key=lambda r: r["h"]):
            c = show(np.array(r["f_"+lay][:3])*1.25)[::-1]; q = (int((r["cx"]-x0)*S_), int((y1-r["cy"])*S_)); cv2.circle(o, q, max(1, int(r["r"]*S_)), tuple(int(v) for v in c), -1, cv2.LINE_AA); cv2.circle(o, q, max(1, int(r["r"]*S_)), (20, 20, 20), 1, cv2.LINE_AA)
        row += [p, o]
    rows.append(np.vstack([np.hstack(row[:2]), np.hstack(row[2:])]))
cv2.imwrite(out, np.vstack(rows), [1, 88])
