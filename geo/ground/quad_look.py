"""Arts Quad seen three ways: aerial, aerial with fitted outlines, classes.  $GP geo/ground/quad_look.py [x0 y0 x1 y1 scale year]  -> ~/scratch/ground2/ql.jpg"""
import os, sys, pickle, numpy as np, cv2, rasterio
from rasterio.windows import from_bounds
O = os.path.expanduser("~/scratch/ground2"); a = sys.argv[1:]; x0, y0, x1, y1 = [float(v) for v in a[:4]] if len(a) > 3 else (-10, 60, 140, 310); s = float(a[4]) if len(a) > 4 else 5; yr = a[5] if len(a) > 5 else "2012"
with rasterio.open(os.path.expanduser(f"~/data/ortho/{yr}.tif")) as f: A = f.read((1, 2, 3), window=from_bounds(x0, y0, x1, y1, f.transform)).transpose(1, 2, 0)
W, H = int((x1-x0)*s), int((y1-y0)*s); A = cv2.resize(A[..., ::-1].copy(), (W, H), interpolation=cv2.INTER_CUBIC); B = A.copy(); C = np.zeros_like(A)
px = lambda p: np.round((np.asarray(p)[:, :2]-[x0, y1])*[s, -s]).astype(np.int32)
N = np.load(O+"/cls.npy", mmap_mode="r")[int((1500-y1)*4):int((1500-y0)*4), int((x0+1500)*4):int((x1+1500)*4)]; g = np.random.default_rng(3); pal = g.integers(40, 255, (32, 3)); pal[1] = (60, 140, 60); pal[6] = (30, 60, 140); pal[5] = (0, 0, 220); pal[10] = (200, 200, 200); pal[9] = (255, 255, 255); C = cv2.resize(pal[N].astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST)
for k in pickle.load(open(O+"/strips.pkl", "rb")):
    p = px(k["mid"])
    if ((p > 0) & (p < [W, H])).all(1).any():
        for e in ("left", "right"): cv2.polylines(B, [px(k[e])], False, (0, 0, 255) if k["cls"] == 10 else (255, 160, 0), 1, cv2.LINE_AA)
        m = p[len(p)//2]; cv2.putText(B, "%.1f" % k["w"], tuple(int(v) for v in m), 0, .45, (0, 255, 255), 1, cv2.LINE_AA)
cv2.imwrite(O+"/ql.jpg", np.hstack([A, B, C]), [1, 90])
