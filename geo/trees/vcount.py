"""Numbered trees of the finished census over the summer and the October 2024 aerial (nearly straight down here), to count by eye.
  python vcount.py x0 y0 x1 y1 out.jpg scale"""
import sys, numpy as np, cv2, rasterio
from rasterio.windows import from_bounds
from cfg import *
x0, y0, x1, y1 = map(float, sys.argv[1:5]); out = sys.argv[5]; S_ = float(sys.argv[6]); D = np.load(f"{OUT}/trees.npz"); x, y, h, r, ev, iv, sp = [D[k] for k in ("x", "y", "h", "r", "ev", "inv", "sp")]; W, H = int((x1-x0)*S_), int((y1-y0)*S_); T = []
q = np.nonzero((x > x0) & (x < x1) & (y > y0) & (y < y1) & (h > 2.5))[0]; q = q[np.lexsort((x[q], -y[q]))]
for lay, dot in (("naip_201909", True), ("naip_202410", True)):
    with rasterio.open(f"{ORT}/{lay}.tif") as s: a = s.read([1, 2, 3], window=from_bounds(x0, y0, x1, y1, s.transform)).transpose(1, 2, 0)[..., ::-1]
    a = np.ascontiguousarray(np.clip(cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC).astype("f4")*1.25, 0, 255).astype("uint8"))
    for n, i in enumerate(q):
        c = (int((x[i]-x0)*S_), int((y1-y[i])*S_)); cv2.circle(a, c, max(2, int(r[i]*S_)), (255, 255, 255) if iv[i] else (0, 230, 255), 1, cv2.LINE_AA); cv2.putText(a, str(n), (c[0]-6, c[1]+4), 0, .33, (255, 255, 255), 1, cv2.LINE_AA)
    T.append(a)
cv2.imwrite(out, np.hstack(T), [1, 90]); print(len(q), "trees; from the inventory", int(iv[q].sum()), "; above 6 m", int((h[q] > 6).sum()))
for n, i in enumerate(q): print(n, sp[i], "h %.1f r %.1f" % (h[i], r[i]), "inventory" if iv[i] else "lidar only", end=" | ")
