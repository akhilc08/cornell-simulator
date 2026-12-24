"""Finds every car, van and bus in an aerial and measures its heading, size and paint.
  detect.py <year> [upsample] [weights]     reads ~/data/ortho/<year>.tif, writes ~/scratch/vehicles/det/<year>.json
Boxes come from an oriented detector trained on aerial pictures (used as a measuring tool only, nothing of it ships).
Each hit: x, y (campus metres), yaw (degrees anticlockwise from east, modulo 180), l, w (metres), score, cls, rgb (median of the roof, display values)."""
import sys, os, json, numpy as np, rasterio, torch, cv2
from rasterio.windows import Window
from ultralytics import YOLO

year = sys.argv[1]; up = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
src = rasterio.open(f"/home/ubuntu/data/ortho/{year}.tif"); T = src.transform; px = T.a
W, H = src.width, src.height
os.chdir(os.path.expanduser("~/scratch/vehicles")); os.makedirs("det", exist_ok=True)
model = YOLO(sys.argv[3] if len(sys.argv) > 3 else "yolo11x-obb.pt"); names = model.names
want = {k for k, v in names.items() if "vehicle" in v}
SZ = 1024; step_src = int(SZ / up); stride = int(step_src * 0.75)
tiles = [(c, r) for r in range(0, H, stride) for c in range(0, W, stride)]
hits = []
def flush(batch, meta):
    for res, (c, r) in zip(model.predict(batch, imgsz=SZ, conf=0.12, iou=0.4, device=0, verbose=False, max_det=1500), meta):
        o = res.obb
        if o is None or len(o) == 0: continue
        b = o.xywhr.cpu().numpy(); s = o.conf.cpu().numpy(); k = o.cls.cpu().numpy().astype(int)
        for (cx, cy, w, h, a), sc, kk in zip(b, s, k):
            if kk not in want: continue
            # drop hits that touch the tile edge, the overlapping neighbour has them whole
            m = max(w, h) / 2 + 2
            if (cx < m and c > 0) or (cy < m and r > 0) or (cx > SZ - m and c + step_src < W) or (cy > SZ - m and r + step_src < H): continue
            X = T.c + (c + cx / up) * px; Y = T.f - (r + cy / up) * px
            L, B, ang = (w, h, a) if w >= h else (h, w, a + np.pi / 2)
            hits.append([float(X), float(Y), float(np.degrees(-ang)) % 180, float(L / up * px), float(B / up * px), float(sc), names[kk]])
batch, meta = [], []
for c, r in tiles:
    a = src.read([1, 2, 3], window=Window(c, r, step_src, step_src), boundless=True, fill_value=0).transpose(1, 2, 0)
    if a.max() == 0: continue
    batch.append(cv2.resize(a[..., ::-1], (SZ, SZ), interpolation=cv2.INTER_CUBIC)); meta.append((c, r))
    if len(batch) == 16: flush(batch, meta); batch, meta = [], []
if batch: flush(batch, meta)
print("raw", len(hits))
# one box per car: greedy by score, distance to an accepted one under 60% of the mean width along either axis
hits.sort(key=lambda h: -h[5]); keep = []; grid = {}
def corners(h, g=0.0):
    a = np.radians(h[2]); u = np.array([np.cos(a), np.sin(a)]); v = np.array([-u[1], u[0]]); c = np.array(h[:2])
    return np.array([c + u * h[3] / 2 * s + v * h[4] / 2 * t for s, t in ((1, 1), (-1, 1), (-1, -1), (1, -1))], np.float32)
def inter(a, b):
    r, p = cv2.intersectConvexConvex(corners(a), corners(b)); return r / max(1e-6, min(a[3] * a[4], b[3] * b[4]))
for h in hits:
    k = (int(h[0] // 12), int(h[1] // 12)); near = [q for i in (-1, 0, 1) for j in (-1, 0, 1) for q in grid.get((k[0] + i, k[1] + j), [])]
    if any(inter(h, q) > 0.35 for q in near): continue
    grid.setdefault(k, []).append(h); keep.append(h)
out = []
for h in keep:
    # paint: the brighter-than-glass middle of the box, median colour over an inner strip
    a = np.radians(h[2]); u = np.array([np.cos(a), np.sin(a)]); v = np.array([-u[1], u[0]]); P = []
    for s in np.linspace(-0.42, 0.42, 22):
        for t in np.linspace(-0.3, 0.3, 7):
            q = np.array(h[:2]) + u * s * h[3] + v * t * h[4]; c, r = int((q[0] - T.c) / px), int((T.f - q[1]) / px)
            if 0 <= c < W and 0 <= r < H: P.append((c, r))
    P = np.array(P); c0, r0 = P.min(0); c1, r1 = P.max(0) + 1
    a = src.read([1, 2, 3], window=Window(c0, r0, c1 - c0, r1 - r0)); col = a[:, P[:, 1] - r0, P[:, 0] - c0].T.astype(float)
    lum = col.mean(1); o = np.argsort(lum)
    out.append(dict(x=round(h[0], 2), y=round(h[1], 2), yaw=round(h[2], 1), l=round(h[3], 2), w=round(h[4], 2), s=round(h[5], 3), cls=h[6].split()[0],
                    rgb=[int(v) for v in np.median(col[o[len(o) // 2:]], 0)], dark=[int(v) for v in np.median(col[o[:len(o) // 3]], 0)]))
json.dump(out, open(f"det/{year}.json", "w")); print(year, len(out), {c: sum(o["cls"] == c for o in out) for c in ("small", "large")})
