"""Aerial beside fit: for each building the 2012 and 2023 aerials turned into its own frame with the fitted roof lines on top.  look_pair.py out.jpg file.jsonl <ids | all n lo hi | worst n lo hi | random n lo hi seed>"""
import sys, json, numpy as np, cv2, model as M, roofs as R
from shapely.geometry import Polygon
from aerial import Aerial
S = R.S; rows = {}
for l in open(f"{S}/{sys.argv[2]}"): r = json.loads(l); rows[r["id"]] = r
names = {b["id"]: b["name"] or b["addr"] for b in json.load(open(f"{S}/footprints.json"))}; a = sys.argv[3:]
sc = lambda r: r["roofer"][4] if r.get("src") == "roofer" else r["fit"][4]
if a[0] in ("all", "worst", "random", "big"):
    n = int(a[1]); lo = float(a[2]) if len(a) > 2 else 60; hi = float(a[3]) if len(a) > 3 else 1e9; c = [r for r in rows.values() if "fit" in r and lo <= r["area"] < hi]
    if a[0] == "worst": c.sort(key=sc)
    elif a[0] == "big": c.sort(key=lambda r: -r["area"])
    elif a[0] == "random": c = [c[i] for i in np.random.default_rng(int(a[4]) if len(a) > 4 else 5).permutation(len(c))]
    a = [r["id"] for r in c[:n]]
A = [Aerial("2012"), Aerial("2023")]; W = 400; H = 330; tiles = []
for i in a:
    r = rows[i]; F = Polygon(r["F"][0], r["F"][1:]); b = F.bounds; c = ((b[0]+b[2])/2, (b[1]+b[3])/2); px = min((W-6)/(b[2]-b[0]+7), (H-26)/(b[3]-b[1]+7)); hw, hh = W/2/px, (H-20)/2/px; row = []
    for k, q in enumerate(A):
        im = cv2.cvtColor(q.chip(r["f"], c[0]-hw, c[0]+hw, c[1]-hh, c[1]+hh, px), cv2.COLOR_RGB2BGR); im = cv2.resize(im, (W, H-20)); T = lambda p: tuple(np.round([(p[0]-c[0]+hw)*px, (c[1]+hh-p[1])*px]).astype(int).tolist())
        if k == 1:
            for g, P, p in r.get("faces", []): cv2.polylines(im, [np.array([T(q) for q in g[0]])], True, (0, 255, 255), 1, cv2.LINE_AA)
            for m in r.get("dorm", []): o = np.array(m["out"], float); t = np.array([-o[1], o[0]])*m["w"]/2; q_ = np.array(m["at"]); cv2.polylines(im, [np.array([T(x) for x in (q_+t, q_-t, q_-t-o*m["depth"], q_+t-o*m["depth"])])], True, (0, 140, 255), 2, cv2.LINE_AA)
            for m in r.get("chim", []): cv2.circle(im, T(m[:2]), 4, (255, 0, 255), 1, cv2.LINE_AA)
            for m in r.get("porch", []): q_ = m["rect"]; cv2.rectangle(im, T((q_[0], q_[3])), T((q_[1], q_[2])), (255, 255, 0), 1)
            for m in r.get("unit", []): cv2.rectangle(im, T((m[0], m[3])), T((m[1], m[2])), (255, 120, 60), 1)
        row.append(im)
    t = np.hstack(row); h = np.full((20, t.shape[1], 3), 255, np.uint8); cv2.putText(h, f"{i} {names.get(i, '')[:26]} {r['area']:.0f}m2 {r.get('src')} {sc(r) if 'fit' in r else 0:.2f} cover {r['cover']} "+",".join(p["t"] for p in r.get("parts", []))[:60], (4, 14), 0, .38, (0, 0, 0), 1, cv2.LINE_AA); t = np.vstack([h, t]); t[:, -2:] = 255; tiles.append(t)
n = 2; tiles += [np.full_like(tiles[0], 255)]*(-len(tiles) % n); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(tiles[i:i+n]) for i in range(0, len(tiles), n)]), [1, 85])
