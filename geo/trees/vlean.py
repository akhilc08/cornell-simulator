"""Do the estimated leans put crowns on their pictures? White = lidar position, yellow = moved by the lean from c3b_shift.py.
  python vlean.py out.jpg scale x0,y0,x1,y1 [more boxes]      one row per box, October 2022 left, October 2024 right"""
import sys, pickle, glob, numpy as np, cv2, rasterio
from rasterio.windows import from_bounds
from cfg import *
out, S_ = sys.argv[1], float(sys.argv[2]); D = pickle.load(open(f"{OUT}/shift2.pkl", "rb")); K, STEP = D["k"], D["step"]
for k, g in D["raw"].items():
    m = g[2] > .02; e = np.maximum(np.abs(g[0]), np.abs(g[1]))[m]; print(k, "clear windows", int(m.sum()), "share of them near the search limit %.2f" % (e > .33).mean())
R = [r for f in sorted(glob.glob(f"{OUT}/crown/*.pkl")) for r in pickle.load(open(f, "rb")) if not r.get("unseen")]
X, Y, H_, R_ = [np.array([r[k] for r in R], float) for k in ("cx", "cy", "h", "r")]; rows = []
for a in sys.argv[3:]:
    x0, y0, x1, y1 = map(float, a.split(",")); W, H = int((x1-x0)*S_), int((y1-y0)*S_); row = []
    q = np.nonzero((X > x0) & (X < x1) & (Y > y0) & (Y < y1) & (H_ > 6))[0]
    gi = ((X[q]-AREA[0])//STEP).astype(int).clip(0, K["202210"].shape[2]-1); gj = ((Y[q]-AREA[1])//STEP).astype(int).clip(0, K["202210"].shape[1]-1)
    for lay in ("202210", "202410"):
        with rasterio.open(f"{ORT}/naip_{lay}.tif") as s: p = s.read([1, 2, 3], window=from_bounds(x0, y0, x1, y1, s.transform)).transpose(1, 2, 0)[..., ::-1]
        p = np.ascontiguousarray(cv2.resize(p, (W, H), interpolation=cv2.INTER_CUBIC)); kx, ky = K[lay][0][gj, gi], K[lay][1][gj, gi]
        for n, i in enumerate(q):
            r = max(2, int(R_[i]*S_)); h = H_[i]*.75
            cv2.circle(p, (int((X[i]-x0)*S_), int((y1-Y[i])*S_)), r, (255, 255, 255), 1, cv2.LINE_AA)
            cv2.circle(p, (int((X[i]+kx[n]*h-x0)*S_), int((y1-Y[i]-ky[n]*h)*S_)), r, (0, 230, 255), 1, cv2.LINE_AA)
        cv2.putText(p, f"{lay}  lean {np.median(kx):.2f} {np.median(ky):.2f}", (8, 24), 0, .7, (0, 0, 0), 4); cv2.putText(p, f"{lay}  lean {np.median(kx):.2f} {np.median(ky):.2f}", (8, 24), 0, .7, (255, 255, 255), 1); row.append(p)
    print(a, len(q), "crowns above 6 m"); rows.append(np.hstack(row))
cv2.imwrite(out, np.vstack(rows), [1, 88])
