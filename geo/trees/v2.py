"""Look at the plant / not plant split: python v2.py x0 y0 x1 y1 out.jpg [scale]"""
import sys, numpy as np, cv2, rasterio, glob
from rasterio.windows import from_bounds
from cfg import *
x0, y0, x1, y1 = map(float, sys.argv[1:5]); S_ = int(sys.argv[6]) if len(sys.argv) > 6 else 4
P = np.concatenate([np.load(f"{OUT}/veg/{ix}_{iy}.npy") for ix, iy in tiles() if ix*500 < x1 and ix*500+500 > x0 and iy*500 < y1 and iy*500+500 > y0 and os.path.exists(f"{OUT}/veg/{ix}_{iy}.npy")])
P = P[(P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 1] > y0) & (P[:, 1] < y1)]; W, H = int((x1-x0)*S_), int((y1-y0)*S_)
with rasterio.open(f"{ORT}/2023.tif") as s: a = cv2.resize(s.read(window=from_bounds(x0, y0, x1, y1, s.transform)).transpose(1, 2, 0)[..., ::-1], (W, H)).astype(float)*.55
P = P[np.argsort(P[:, 3])]; i, j = ((P[:, 0]-x0)*S_).astype(int), ((y1-P[:, 1])*S_).astype(int); v = P[:, 4] > 0; t = np.clip(P[:, 3]/28, .12, 1)
col = np.where(v[:, None], np.stack([60*t, 90+165*t, 40+60*t], 1), np.stack([40*t, 60*t, 120+135*t], 1))
for dj in range(2):
    for di in range(2): a[(j+dj).clip(0, H-1), (i+di).clip(0, W-1)] = col
cv2.imwrite(sys.argv[5], a.astype("uint8"), [1, 88]); print(len(P), v.mean())
