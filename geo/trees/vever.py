"""Evergreens of the finished census over the leaf-off infrared picture (evergreen = saturated red there), and October colours over October.
  python vever.py out.jpg scale x0,y0,x1,y1 [more]     left: infrared with evergreen crowns in white; middle: October aerial; right: every crown in the colour it will have"""
import sys, numpy as np, cv2, rasterio
from rasterio.windows import from_bounds
from cfg import *
out, S_ = sys.argv[1], float(sys.argv[2]); D = np.load(f"{OUT}/trees.npz"); x, y, h, r, ev, fall, fk = [D[k] for k in ("x", "y", "h", "r", "ev", "fall", "fk")]; rows = []
for a in sys.argv[3:]:
    x0, y0, x1, y1 = map(float, a.split(",")); W, H = int((x1-x0)*S_), int((y1-y0)*S_); im = []
    for lay in ("2023_cir", "naip_202210"):
        with rasterio.open(f"{ORT}/{lay}.tif") as s: p = s.read([1, 2, 3], window=from_bounds(x0, y0, x1, y1, s.transform)).transpose(1, 2, 0)[..., ::-1]
        im.append(np.ascontiguousarray(cv2.resize(p, (W, H), interpolation=cv2.INTER_AREA)))
    im.append((im[1]*.3).astype("uint8")); q = np.nonzero((x > x0) & (x < x1) & (y > y0) & (y < y1))[0]
    for i in q[np.argsort(h[q])]:
        c = (int((x[i]-x0)*S_), int((y1-y[i])*S_)); rad = max(1, int(r[i]*S_))
        if ev[i]: cv2.circle(im[0], c, rad, (255, 255, 255), 1, cv2.LINE_AA)
        col = (np.array([.035, .06, .025]) if ev[i] else fall[i] if fk[i] > .2 else np.array([.25, .25, .25])); cv2.circle(im[2], c, rad, tuple(int(v) for v in (np.clip(col[::-1]*1.5, 0, 1)**(1/2.2)*255)), -1, cv2.LINE_AA); cv2.circle(im[2], c, rad, (15, 15, 15), 1, cv2.LINE_AA)
    rows.append(np.hstack(im)); print(a, len(q), "trees, evergreen", int(ev[q].sum()))
cv2.imwrite(out, np.vstack(rows), [1, 88])
