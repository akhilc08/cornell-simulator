"""Massing of the reconstructed models.  look_model.py name x0 y0 x1 y1 [src]   red gable, orange hip, blue flat, green shed, violet others, grey from roofer"""
import sys, json, os, numpy as np, mapbox_earcut as ec
import model as M
from shapely.geometry import Polygon
S = os.path.expanduser("~/scratch/buildings")
COL = dict(flat=(.2, .27, .42), shed=(.2, .36, .16), gable=(.42, .13, .1), hip=(.5, .27, .08), halfhip=(.5, .3, .12), deck=(.36, .14, .4), gambrel=(.4, .1, .3), roofer=(.3, .3, .3))
def tris2d(rings):
    P = [np.array(r, float) for r in rings if len(r) > 2]; A = np.concatenate(P); return A, ec.triangulate_float64(A, np.cumsum([len(p) for p in P]).astype("u4")).reshape(-1, 3)
def massing(r, drop=.5):
    """world-space triangles and colours"""
    f = r["f"]; T = []; C = []; F = Polygon(r["F"][0], r["F"][1:]); faces = [(Polygon(g[0], g[1:]), np.array(P), pi) for g, P, pi in r["faces"]]; base = min(r["g"])-drop
    G = M.Graph(F, faces)
    for g, P, pi in G.merged():
        A, t = tris2d([list(g.exterior.coords)[:-1]]+[list(h.coords)[:-1] for h in g.interiors]); z = A@P[:2]+P[2]; W = np.column_stack([M.to_world(A, f), z]); q = W[t]; n = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]); q[n[:, 2] < 0] = q[n[:, 2] < 0][:, ::-1]; T.append(q)
        ty = r["parts"][pi]["t"] if r["src"] == "fit" else "roofer"; C += [COL[ty]]*len(q)
    Z = lambda i, p: G.faces[i][0]*p[0]+G.faces[i][1]*p[1]+G.faces[i][2]
    for (a, b), (l, rr) in G.E.items():
        cl = G.cid[l] if l is not None else None; cr = G.cid[rr] if rr is not None else None
        if cl == cr: continue
        za = [Z(c, a) if c is not None else base for c in (cl, cr)]; zb = [Z(c, b) if c is not None else base for c in (cl, cr)]
        if abs(za[0]-za[1])+abs(zb[0]-zb[1]) < .04: continue
        w = M.to_world([a, b], f); p = [(*w[0], za[0]), (*w[1], zb[0]), (*w[1], zb[1]), (*w[0], za[1])]; T.append(np.array([[p[0], p[1], p[2]], [p[0], p[2], p[3]]])); C += [(.55, .52, .46)]*2
    return (np.concatenate(T), np.array(C)) if T else (np.zeros((0, 3, 3)), np.zeros((0, 3)))
if __name__ == "__main__":
    from look3d import shoot, ground
    name = sys.argv[1]; x0, y0, x1, y1 = map(float, sys.argv[2:6]); T = []; C = []; dots = []
    for l in open(f"{S}/models.jsonl"):
        r = json.loads(l)
        if "faces" not in r or not (x0 < r["f"][0] < x1 and y0 < r["f"][1] < y1): continue
        t, c = massing(r); T.append(t); C.append(c)
        def cube(u, v, z, s, col, h=None):
            w = M.to_world([[u, v]], r["f"])[0]; h = h or s; b = np.array([[x, y, zz] for zz in (z-h, z) for y in (-s, s) for x in (-s, s)])+[w[0], w[1], 0]; q = b[[[0, 1, 5], [0, 5, 4], [1, 3, 7], [1, 7, 5], [3, 2, 6], [3, 6, 7], [2, 0, 4], [2, 4, 6], [4, 5, 7], [4, 7, 6]]]; T.append(q); C.append(np.array([col]*len(q)))
        for u, v, z, n in r["chim"]: cube(u, v, z, .3, (.5, .05, .05), 1.5)
        for d in r["dorm"]:
            p = r["parts"][d["part"]]; P = np.array(p["P"][d["plane"]]); ax = 1 if abs(P[1]) > abs(P[0]) else 0; sg = np.sign(P[ax]); e0 = p["r"][2*ax] if sg > 0 else p["r"][2*ax+1]
            a = sum(d["a"])/2; b = e0+sg*(d["d"][0]+.6); u, v = (a, b) if ax == 1 else (b, a); cube(u, v, d["top"], min(1.2, (d["a"][1]-d["a"][0])/2), (.8, .7, .1), 1.2)
        for a0, a1, b0, b1, h, n in r["unit"]: cube((a0+a1)/2, (b0+b1)/2, max(p["P"][0][2] for p in r["parts"] if p["t"] == "flat")+h if any(p["t"] == "flat" for p in r["parts"]) else r["zg"]+20, min(a1-a0, b1-b0)/2, (.1, .5, .6), h)
        F = Polygon(r["F"][0]).bounds
        for p in r["porch"]:
            e = F[p["ax"] if p["side"] == 0 else p["ax"]+2]; b = e+(-1 if p["side"] == 0 else 1)*p["depth"]/2; a = sum(p["a"])/2; u, v = (a, b) if p["ax"] == 1 else (b, a); cube(u, v, p["z"]+p["slope"]*p["depth"]/2, p["depth"]/2, (.7, .3, .6), .3)
    cx, cy = (x0+x1)/2, (y0+y1)/2; d = max(x1-x0, y1-y0); g = float(ground(cx, cy))
    shoot(np.concatenate(T), np.concatenate(C), [(name, (cx-d*.55, cy-d*.75, g+d*.55), (cx, cy, g), 45), (name+"_n", (cx+d*.35, cy+d*.5, g+d*.3), (cx, cy-d*.05, g), 45)], f"{S}/pic", (x0-60, y0-60, x1+60, y1+60))
