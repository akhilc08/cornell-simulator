"""Render roofer output.  look_roofer.py name x0 y0 x1 y1"""
import sys, json, os, numpy as np, mapbox_earcut as ec
from look3d import shoot
S = os.path.expanduser("~/scratch/buildings"); R = json.load(open(f"{S}/roofer.json")); B = {b["id"]: b for b in json.load(open(f"{S}/footprints.json"))}
def tri(rings):
    P = [np.array(r, float) for r in rings if len(r) > 2]
    if not P: return np.zeros((0, 3, 3))
    a = P[0]; n = np.cross(a-a[0], np.roll(a, -1, 0)-a[0]).sum(0); n /= np.linalg.norm(n)+1e-12; u = np.cross(n, [0, 0, 1] if abs(n[2]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(n, u)
    A = np.concatenate(P); q = np.stack([A@u, A@v], 1); t = ec.triangulate_float64(q, np.cumsum([len(p) for p in P]).astype("u4")).reshape(-1, 3); return A[t]
name = sys.argv[1]; x0, y0, x1, y1 = map(float, sys.argv[2:6]); T = []; C = []; rng = np.random.default_rng(1)
for i, r in R.items():
    c = B[i]["c"]
    if not (x0 < c[0] < x1 and y0 < c[1] < y1): continue
    for ty, rings in r["surf"]:
        if ty == "GroundSurface": continue
        t = tri(rings); T.append(t); C += [(.32, .17, .13) if ty == "RoofSurface" else (.6, .57, .5)]*len(t)
cx, cy = (x0+x1)/2, (y0+y1)/2; d = max(x1-x0, y1-y0)
from look3d import ground
g = float(ground(cx, cy)); shoot(np.concatenate(T), np.array(C), [(name, (cx-d*.55, cy-d*.75, g+d*.55), (cx, cy, g), 45), (name+"_n", (cx+d*.35, cy+d*.5, g+d*.3), (cx, cy-d*.05, g), 45)], f"{S}/pic", (x0-60, y0-60, x1+60, y1+60))
