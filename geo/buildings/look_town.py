"""Path-traced massing of the clean models with their measured roof colours.  look_town.py name x0 y0 x1 y1 [ids...]
Views: high from the south-west, low from the north, and straight down. -> ~/scratch/town/pic/<name>_*.jpg"""
import sys, os, numpy as np, bmodel as bm, math
from look3d import shoot, ground
MAT = dict(slate_grey=(.1, .104, .112))
def colours(m, K):
    t = np.array(m["roofing"]["tint"]); f = np.array(m["roofing"]["flat_tint"]); out = np.tile([.5, .47, .41], (len(K), 1)).astype(float); i = 0
    for r in m["roof"]:
        A, q = bm.tri2d([r["poly"], *(r.get("holes") or [])]); out[i:i+len(q)] = f if r["flat"] else t; i += len(q)
    return out
def box3(m, u0, u1, v0, v1, z0, z1):
    b = bm.world(m, np.array([[x, y] for z in (0, 1) for y in (v0, v1) for x in (u0, u1)]), np.array([z0]*4+[z1]*4)); return b[[[0, 1, 5], [0, 5, 4], [1, 3, 7], [1, 7, 5], [3, 2, 6], [3, 6, 7], [2, 0, 4], [2, 4, 6], [4, 5, 7], [4, 7, 6]]]
def extras(m):
    T, C = [], []
    for c in m["chimneys"]: u, v = c["at"]; T.append(box3(m, u-c["w"]/2, u+c["w"]/2, v-c["d"]/2, v+c["d"]/2, c["base"]-.6, c["top"])); C += [(.25, .1, .07)]*10
    for p in m["plant"]: T.append(box3(m, *p["rect"], p["base"], p["top"])); C += [(.4, .42, .43)]*10
    for p in m["porches"]: u0, u1, v0, v1 = p["rect"]; T.append(box3(m, u0, u1, v0, v1, (p["low"]+p["high"])/2-.2, (p["low"]+p["high"])/2)); C += [(.3, .25, .22)]*10
    for d in m["dormers"]:
        n = np.array(d["out"]); t = np.array([-n[1], n[0]]); a = np.array(d["at"]); q = [a+t*d["w"]/2, a-t*d["w"]/2-n*d["depth"]]; T.append(box3(m, min(q[0][0], q[1][0]), max(q[0][0], q[1][0]), min(q[0][1], q[1][1]), max(q[0][1], q[1][1]), d["base"]-.3, (d["eave"]+d["top"])/2)); C += [(.5, .47, .41)]*10
    return T, C
if __name__ == "__main__":
    name = sys.argv[1]; x0, y0, x1, y1 = map(float, sys.argv[2:6]); T, C = [], []
    for m in bm.load():
        o = m["origin"]
        if not (x0 < o[0] < x1 and y0 < o[1] < y1): continue
        t, k = bm.tris(m); T.append(t); C.append(colours(m, k)); a, c = extras(m); T += a
        if c: C.append(np.array(c))
    cx, cy = (x0+x1)/2, (y0+y1)/2; d = max(x1-x0, y1-y0); g = float(ground(cx, cy))
    V = [(name+"_sw", (cx-d*.5, cy-d*.7, g+d*.5), (cx, cy, g), 45), (name+"_n", (cx+d*.3, cy+d*.5, g+d*.28), (cx, cy-d*.05, g), 45), (name+"_top", (cx, cy-.01, g+d*1.25), (cx, cy, g), 45)]
    shoot(np.concatenate(T), np.concatenate(C), V, os.path.expanduser("~/scratch/town/pic"), (x0-60, y0-60, x1+60, y1+60), size=(1400, 900), spp=32)
