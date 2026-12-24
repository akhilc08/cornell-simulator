"""Contact sheet of roof fits against survey points: plan with residuals (grey good, red above, blue below) and two side views.
Orange boxes are dormers, magenta rings chimneys, teal boxes porches, blue-grey boxes roof plant.
  $GEO geo/buildings/look_roofs.py out.jpg file.jsonl all|worst|random|big n [min area] [max area] [seed]
  $GEO geo/buildings/look_roofs.py out.jpg file.jsonl <id> <id> ...
file.jsonl is looked up in ~/scratch/buildings (models.jsonl, models_sel.jsonl, models_valley.jsonl)."""
import sys, json, numpy as np, cv2, roofs as R, model as M
from shapely.geometry import Polygon
S = R.S; name = sys.argv[2]; rows = {}
for l in open(f"{S}/{name}"):
    r = json.loads(l); rows[r["id"]] = r
names = {b["id"]: b["name"] or b["addr"] for b in json.load(open(f"{S}/footprints.json"))}
a = sys.argv[3:]

def score(r):
    return r["roofer"][4] if r.get("src") == "roofer" else r["fit"][4]

if a[0] in ("all", "worst", "random", "big"):
    n = int(a[1]); lo = float(a[2]) if len(a) > 2 else 60; hi = float(a[3]) if len(a) > 3 else 1e9
    c = [r for r in rows.values() if "fit" in r and lo <= r["area"] < hi]
    if a[0] == "worst": c.sort(key=score)
    elif a[0] == "big": c.sort(key=lambda r: -r["area"])
    elif a[0] == "random": c = [c[i] for i in np.random.default_rng(int(a[4]) if len(a) > 4 else 5).permutation(len(c))]
    a = [r["id"] for r in c[:n]]
if "valley" in name:
    import valley_points as VP
    gather = VP.gather
else: gather = R.gather_core

W, H = 400, 520; tiles = []
for i in a:
    r = rows[i]; im = np.full((H, W, 3), 255, np.uint8); tiles.append(im)
    if "F" not in r: cv2.putText(im, f"{i} no model", (6, 13), 0, .38, (0, 0, 200), 1, cv2.LINE_AA); continue
    f = r["f"]; F = Polygon(r["F"][0], r["F"][1:]); b = F.bounds
    c = M.to_world([[(b[0]+b[2])/2, (b[1]+b[3])/2]], f)[0]; rad = np.hypot(b[2]-b[0], b[3]-b[1])/2+4
    X, cl, last, hag, rough = gather(c[0]-rad, c[1]-rad, c[0]+rad, c[1]+rad); u, v = M.to_local(X, f); z = X[:, 2]
    k = (u > b[0]-3) & (u < b[2]+3) & (v > b[1]-3) & (v < b[3]+3) & (hag > 1.2) & (cl != 2) & (last > 0); u, v, z, ro = u[k], v[k], z[k], rough[k]
    faces = [(Polygon(g[0], g[1:]), np.array(P), p) for g, P, p in r.get("faces", [])]
    zz = M.height(faces, u, v) if faces else np.full(len(u), np.nan); d = z-zz
    s = min((W-20)/(b[2]-b[0]+6), 300/(b[3]-b[1]+6))
    T = lambda p: tuple(np.round([10+(p[0]-b[0]+3)*s, 30+(b[3]+3-p[1])*s]).astype(int).tolist())
    # plan: every point coloured by how far it is from the model
    for q, (x, y) in enumerate(zip(u, v)):
        e = d[q]; col = (200, 200, 120) if not np.isfinite(e) else (150, 150, 150) if abs(e) < .25 else (0, 0, 230) if e > 0 else (230, 60, 0)
        cv2.circle(im, T((x, y)), 1 if ro[q] >= 16 else 2, col, -1, cv2.LINE_AA)
    for g, P, p in faces: cv2.polylines(im, [np.array([T(q) for q in g.exterior.coords])], True, (0, 110, 0), 1, cv2.LINE_AA)
    cv2.polylines(im, [np.array([T(q) for q in F.exterior.coords])], True, (0, 0, 0), 1, cv2.LINE_AA)
    for m in r.get("dorm", []):
        o = np.array(m["out"], float); t = np.array([-o[1], o[0]])*m["w"]/2; q = np.array(m["at"])
        cv2.polylines(im, [np.array([T(x) for x in (q+t, q-t, q-t-o*m["depth"], q+t-o*m["depth"])])], True, (0, 140, 255), 2, cv2.LINE_AA)
    for m in r.get("chim", []): cv2.circle(im, T(m[:2]), 5, (200, 0, 200), 2, cv2.LINE_AA)
    for m in r.get("porch", []): q = m["rect"]; cv2.rectangle(im, T((q[0], q[3])), T((q[1], q[2])), (0, 170, 170), 2)
    for m in r.get("unit", []): cv2.rectangle(im, T((m[0], m[3])), T((m[1], m[2])), (180, 120, 0), 2)
    # two side views: survey grey, model green
    z0 = min(r["g"])-1; y0 = H-14; zs = min(s, 170/(max(np.percentile(z, 97) if len(z) else z0+5, z0+6)-z0))
    for ax, (A, x0, w) in enumerate(((u, 10, b[2]-b[0]+6), (v, W//2+20, b[3]-b[1]+6))):
        sx = min(zs, (W/2-20)/w)
        for q in range(len(A)):
            if not np.isfinite(d[q]) or z[q]-z0 >= 190/sx: continue
            px = int(x0+(A[q]-(b[ax]-3))*sx); cv2.circle(im, (px, int(y0-(z[q]-z0)*sx)), 1, (170, 170, 170), -1); cv2.circle(im, (px, int(y0-(zz[q]-z0)*sx)), 1, (0, 110, 0), -1)
        cv2.line(im, (x0, y0-int(sx)), (x0+int(w*sx), y0-int(sx)), (0, 0, 0), 1)
    cv2.putText(im, f"{i} {names.get(i, '')[:22]} {r['area']:.0f}m2 {r.get('src')}", (6, 13), 0, .38, (0, 0, 0), 1, cv2.LINE_AA)
    cv2.putText(im, f"fit {r.get('fit', [0]*5)[4]:.2f} roofer {r.get('roofer', [0]*5)[4]:.2f} cover {r['cover']} bare {r['bare']} "+",".join(p["t"] for p in r.get("parts", []))[:40], (6, 26), 0, .33, (90, 90, 90), 1, cv2.LINE_AA)
    im[-1] = 0; im[:, -1] = 0
n = 4 if len(tiles) > 6 else 3; tiles += [np.full((H, W, 3), 255, np.uint8)]*(-len(tiles) % n)
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(tiles[i:i+n]) for i in range(0, len(tiles), n)]), [1, 85]); print(len(a), "buildings ->", sys.argv[1])
