"""Plan view of the survey with footprints on top.  look_plan.py x0 y0 x1 y1 out.jpg [px per m] [footprint json]"""
import sys, os, json, numpy as np, cv2
from points import Points, OUT
x0, y0, x1, y1 = map(float, sys.argv[1:5]); out = sys.argv[5]; s = float(sys.argv[6]) if len(sys.argv) > 6 else 4; F = sys.argv[7] if len(sys.argv) > 7 else os.path.expanduser("~/scratch/buildings/footprints.json")
P = Points(); W, H = int((x1-x0)*s), int((y1-y0)*s); g = .5; w, h = int((x1-x0)/g), int((y1-y0)/g)
import points as pm
j = np.arange(int(y0-pm.Y0), int(y1-pm.Y0)); ix = np.concatenate([np.arange(P.start[r*pm.W+int(x0-pm.X0)], P.start[r*pm.W+int(x1-pm.X0)]) for r in j])
X = P.xyz[ix]; hag = np.load(f"{OUT}/hag.npy", mmap_mode="r")[ix]; ro = np.load(f"{OUT}/rough.npy", mmap_mode="r")[ix]; nz = np.load(f"{OUT}/nz.npy", mmap_mode="r")[ix]
k = ((y1-X[:, 1])/g).astype(int).clip(0, h-1)*w+((X[:, 0]-x0)/g).astype(int).clip(0, w-1)
def top(m):
    z = np.full(w*h, -1e9); np.maximum.at(z, k[m], X[m, 2]); return z.reshape(h, w)
roof = (ro < 12) & (hag > 1.8); Z = top(roof); A = top(np.ones(len(X), bool)); g0 = top(hag < 1); im = np.zeros((h, w, 3), np.uint8)
t = A > -1e8; im[t] = (60, 60, 60); veg = (A > -1e8) & (Z < -1e8) & (A-np.where(g0 > -1e8, g0, A) > 2); im[veg] = (50, 90, 50)
r = Z > -1e8; hh = np.zeros_like(Z); base = np.nanmedian(np.where(g0 > -1e8, g0, np.nan)); q = np.clip((Z-base+5)/35, 0, 1); hsv = np.stack([(120*(1-q)), np.full_like(q, 170), np.full_like(q, 235)], -1).astype(np.uint8); im[r] = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)[r]
im = cv2.resize(im, (W, H), interpolation=cv2.INTER_NEAREST)
for b in json.load(open(F)):
    c = b["c"]
    if not (x0-60 < c[0] < x1+60 and y0-60 < c[1] < y1+60): continue
    for q in b["poly"]: cv2.polylines(im, [np.array([[(x-x0)*s, (y1-y)*s] for x, y in q]).round().astype(int)], True, (255, 255, 255), 1, cv2.LINE_AA)
    if b.get("name"): cv2.putText(im, b["name"][:22], (int((c[0]-x0)*s)-40, int((y1-c[1])*s)), 0, .4, (0, 255, 255), 1, cv2.LINE_AA)
cv2.imwrite(out, im, [1, 88])
