"""Final trees over a picture: python v4.py x0 y0 x1 y1 out.jpg scale layer mode(species|fall|ever)"""
import sys, numpy as np, cv2, rasterio
from rasterio.windows import from_bounds
from cfg import *
x0, y0, x1, y1 = map(float, sys.argv[1:5]); S_ = float(sys.argv[6]); lay = sys.argv[7]; mode = sys.argv[8]; D = np.load(f"{OUT}/trees.npz"); W, H = int((x1-x0)*S_), int((y1-y0)*S_)
with rasterio.open(f"{ORT}/{lay}.tif") as s: a = cv2.resize(s.read(window=from_bounds(x0, y0, x1, y1, s.transform))[:3].transpose(1, 2, 0)[..., ::-1], (W, H), interpolation=cv2.INTER_CUBIC)
a = np.ascontiguousarray(a); b = a.copy(); q = np.nonzero((D["x"] > x0) & (D["x"] < x1) & (D["y"] > y0) & (D["y"] < y1))[0]; q = q[np.argsort(D["h"][q])]
x, y, h, r, sp, ev, fall, woods = [D[k] for k in ("x", "y", "h", "r", "sp", "ev", "fall", "woods")]; ks = sorted(set(sp)); pal = {k: tuple(int(v) for v in cv2.cvtColor(np.uint8([[[i*179//len(ks), 200+55*(i % 2), 255-60*(i % 3)]]]), cv2.COLOR_HSV2BGR)[0, 0]) for i, k in enumerate(ks)}
for i in q:
    p = (int((x[i]-x0)*S_), int((y1-y[i])*S_)); rad = max(1, int(r[i]*S_))
    if mode == "fall": c = tuple(int(v) for v in (np.clip(fall[i][::-1]*(1.0 if not ev[i] else 1), 0, 1)**(1/2.2)*255)) if fall[i].sum() > 0 else (255, 0, 255); cv2.circle(b, p, rad, c, -1, cv2.LINE_AA); cv2.circle(b, p, rad, (30, 30, 30), 1, cv2.LINE_AA)
    elif mode == "ever": cv2.circle(b, p, rad, (0, 255, 0) if ev[i] else (0, 140, 255), 1, cv2.LINE_AA)
    else: cv2.circle(b, p, rad, pal[sp[i]], 2, cv2.LINE_AA); cv2.putText(b, sp[i][:4]+("w" if woods[i] else ""), (p[0]-10, p[1]+3), 0, .3, (255, 255, 255), 1, cv2.LINE_AA)
cv2.imwrite(sys.argv[5], np.hstack([a, b]) if W < 1000 else b, [1, 88]); print(len(q))
