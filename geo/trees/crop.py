"""Side by side crops of every layer for one place: python crop.py x0 y0 x1 y1 out.jpg [width] [layers...]"""
import sys, numpy as np, rasterio, cv2
from rasterio.windows import from_bounds
from cfg import *
x0, y0, x1, y1 = map(float, sys.argv[1:5]); out = sys.argv[5]; W = int(sys.argv[6]) if len(sys.argv) > 6 else 700
L = sys.argv[7:] or ["2023", "2023_cir", "naip_201909", "naip_202110", "naip_202210", "naip_202410"]
T = []
for n in L:
    try:
        with rasterio.open(f"{ORT}/{n}.tif") as s:
            a = s.read(window=from_bounds(x0, y0, x1, y1, s.transform), boundless=True, fill_value=0)[:3].transpose(1, 2, 0)[..., ::-1]
        a = cv2.resize(a, (W, int(W*(y1-y0)/(x1-x0))), interpolation=cv2.INTER_CUBIC); a = np.ascontiguousarray(a)
        cv2.putText(a, n, (8, 24), 0, .7, (0, 0, 0), 4); cv2.putText(a, n, (8, 24), 0, .7, (255, 255, 255), 1); T.append(a)
    except Exception as e: print(n, e)
C = 3 if len(T) > 4 else (2 if len(T) > 1 else 1)
while len(T) % C: T.append(np.zeros_like(T[0]))
cv2.imwrite(out, np.vstack([np.hstack(T[i:i+C]) for i in range(0, len(T), C)]), [1, 88])
