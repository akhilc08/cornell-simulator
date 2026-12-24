"""Contact sheet of models against survey points: plan with residuals (grey good, red above, blue below) and two elevations.
look_fit.py out.jpg id id ...   or   look_fit.py out.jpg worst|random|big n [min area] [max area]"""
import sys, json, numpy as np, cv2, reconstruct as R, model as M
from shapely.geometry import Polygon
rows = {}
for l in open(R.S+"/models.jsonl"): r = json.loads(l); rows[r["id"]] = r
names = {b["id"]: b["name"] or b["addr"] for b in json.load(open(R.S+"/footprints.json"))}
a = sys.argv[2:]
if a[0] in ("worst", "random", "big"):
    lo, hi = (float(a[2]) if len(a) > 2 else 60), (float(a[3]) if len(a) > 3 else 1e9); c = [r for r in rows.values() if "fit" in r and lo <= r["area"] < hi]
    if a[0] == "worst": c.sort(key=lambda r: max(r["fit"][4], r["roofer"][4] if r["src"] == "roofer" else 0)); c = c[:int(a[1])]
    elif a[0] == "big": c.sort(key=lambda r: -r["area"]); c = c[:int(a[1])]
    else: c = [c[i] for i in np.random.default_rng(int(a[4]) if len(a) > 4 else 5).permutation(len(c))[:int(a[1])]]
    a = [r["id"] for r in c]
W, H = 480, 620; tiles = []
for i in a:
    r = rows[i]; im = np.full((H, W, 3), 255, np.uint8); tiles.append(im); f = r["f"]; F = Polygon(r["F"][0], r["F"][1:]); b = F.bounds; c = M.to_world([[(b[0]+b[2])/2, (b[1]+b[3])/2]], f)[0]; rad = np.hypot(b[2]-b[0], b[3]-b[1])/2+4
    X, att, hag, rough, nz = R.gather(c[0]-rad, c[1]-rad, c[0]+rad, c[1]+rad); u, v = M.to_local(X, f); z = X[:, 2]; k = (u > b[0]-3) & (u < b[2]+3) & (v > b[1]-3) & (v < b[3]+3) & (hag > 1.2) & (att[:, 0] != 2); u, v, z, ro = u[k], v[k], z[k], rough[k]
    faces = [(Polygon(g[0], g[1:]), np.array(P), p) for g, P, p in r.get("faces", [])]; zz = M.height(faces, u, v) if faces else np.full(len(u), np.nan); d = z-zz
    s = min((W-20)/(b[2]-b[0]+6), 330/(b[3]-b[1]+6)); T = lambda p: tuple(np.round([10+(p[0]-b[0]+3)*s, 30+(b[3]+3-p[1])*s]).astype(int).tolist())
    for q, (x, y) in enumerate(zip(u, v)):
        e = d[q]; col = (200, 200, 120) if not np.isfinite(e) else (150, 150, 150) if abs(e) < .25 else (0, 0, 230) if e > 0 else (230, 60, 0)
        cv2.circle(im, T((x, y)), 1 if ro[q] >= 16 else 2, col, -1, cv2.LINE_AA)
    for g, P, p in faces: cv2.polylines(im, [np.array([T(q) for q in g.exterior.coords])], True, (0, 110, 0), 1, cv2.LINE_AA)
    cv2.polylines(im, [np.array([T(q) for q in F.exterior.coords])], True, (0, 0, 0), 1, cv2.LINE_AA)
    for p in r.get("parts", []): cv2.putText(im, p["t"], T(((p["r"][0]+p["r"][1])/2-1, (p["r"][2]+p["r"][3])/2)), 0, .36, (160, 0, 160), 1, cv2.LINE_AA)
    z0 = min(r["g"])-1; y0 = H-20; zs = min(s, 200/(max(z.max() if len(z) else z0+5, z0+6)-z0))
    for ax, (A, B, x0, w) in enumerate(((u, v, 10, b[2]-b[0]+6), (v, u, W//2+20, b[3]-b[1]+6))):
        sx = min(zs, (W/2-20)/w)
        for q in range(len(A)):
            if np.isfinite(d[q]): cv2.circle(im, (int(x0+(A[q]-(b[ax]-3))*sx), int(y0-(z[q]-z0)*sx)), 1, (170, 170, 170), -1); cv2.circle(im, (int(x0+(A[q]-(b[ax]-3))*sx), int(y0-(zz[q]-z0)*sx)), 1, (0, 110, 0), -1)
        cv2.line(im, (x0, y0-int(sx)), (x0+int(w*sx), y0-int(sx)), (0, 0, 0), 1)
    cv2.putText(im, f"{i} {names.get(i, '')[:26]} {r['area']:.0f}m2 {r.get('src')}", (6, 13), 0, .4, (0, 0, 0), 1, cv2.LINE_AA); cv2.putText(im, f"fit {r.get('fit', [0]*5)[4]:.2f} roofer {r.get('roofer', [0]*5)[4]:.2f} cover {r['cover']} bare {r['bare']}", (6, 26), 0, .36, (90, 90, 90), 1, cv2.LINE_AA); im[-1] = 0; im[:, -1] = 0
n = 4 if len(tiles) > 6 else 3; tiles += [np.full((H, W, 3), 255, np.uint8)]*(-len(tiles) % n); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(tiles[i:i+n]) for i in range(0, len(tiles), n)]), [1, 88])
