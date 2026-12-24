"""Crowns over the aerial: python v3.py x0 y0 x1 y1 out.jpg [scale] [layer]"""
import sys, numpy as np, cv2, rasterio, pickle
from rasterio.windows import from_bounds
from cfg import *
x0, y0, x1, y1 = map(float, sys.argv[1:5]); S_ = float(sys.argv[6]) if len(sys.argv) > 6 else 5; lay = sys.argv[7] if len(sys.argv) > 7 else "2023"
W, H = int((x1-x0)*S_), int((y1-y0)*S_)
with rasterio.open(f"{ORT}/{lay}.tif") as s: a = cv2.resize(s.read(window=from_bounds(x0, y0, x1, y1, s.transform))[:3].transpose(1, 2, 0)[..., ::-1], (W, H), interpolation=cv2.INTER_CUBIC)
a = np.ascontiguousarray(a); n = 0
for ix, iy in tiles():
    f = f"{OUT}/crown/{ix}_{iy}.pkl"
    if not os.path.exists(f) or ix*500 > x1 or ix*500+500 < x0 or iy*500 > y1 or iy*500+500 < y0: continue
    for t in pickle.load(open(f, "rb")):
        if not (x0 < t["x"] < x1 and y0 < t["y"] < y1): continue
        p = (int((t["x"]-x0)*S_), int((y1-t["y"])*S_))
        if t.get("unseen"): cv2.drawMarker(a, p, (255, 0, 255), cv2.MARKER_TILTED_CROSS, 7, 1); continue
        n += 1; c = (int((t["cx"]-x0)*S_), int((y1-t["cy"])*S_)); col = (0, 230, 0) if t["evf"] > .5 else ((0, 200, 255) if t["inv"] else (255, 220, 60))
        cv2.circle(a, c, int(t["r"]*S_), col, 1, cv2.LINE_AA); cv2.circle(a, p, 2, (255, 255, 255) if t["inv"] else col, -1); cv2.putText(a, "%.0f" % t["h"], (p[0]+3, p[1]-2), 0, .32, (255, 255, 255), 1, cv2.LINE_AA)
cv2.imwrite(sys.argv[5], a, [1, 88]); print(n, "crowns drawn")
