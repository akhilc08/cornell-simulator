"""Path-traced reference for the baked light. For each view: camera rays through the traced world, then honest path tracing at every pixel
(sky, sun, up to 5 bounces). The app gets the same positions and normals (bake/proof.js) and runs the shipped shader and data on them.
    python proof.py [view ...] [--paths N] [--size WxH]     then on the Mac: tools/proof.sh or see docs/notes/light.md"""
import os, sys, json, time, numpy as np, cupy as cp
from fa import *
OUT = os.path.expanduser("~/far-above/web/public/gen/light/proof/"); os.makedirs(OUT, exist_ok=True)
# eye and look in campus metres [east, north, height]; a height given as text is above ground
V = {
 "row-shade":   dict(eye=(70, 200, "+1.7"), look=(-30, 205, 252), fov=52, set="autumn", ha=45),      # east side of the Stone Row, mid afternoon
 "row-close":   dict(eye=(6, 168, "+1.7"), look=(-24, 196, 247), fov=60, set="autumn", ha=45),
 "quad-trees":  dict(eye=(62, 262, "+1.7"), look=(100, 300, 246), fov=60, set="autumn", ha=30),
 "gs-front":    dict(eye=(84, 150, "+1.7"), look=(112, 178, 250), fov=60, set="autumn", ha=-30),
 "gap":         dict(eye=(182, 288, "+1.7"), look=(150, 262, 249), fov=65, set="summer", ha=20),
 "gorge":       dict(eye=(-150, 505, "+9"), look=(-40, 528, 205), fov=65, set="autumn", ha=20),
 "wall-lawn":   dict(eye=(-18, 118, "+1.7"), look=(-32, 140, 244), fov=55, set="summer", ha=50),
 "quad-air":    dict(eye=(-40, 20, 300), look=(90, 230, 240), fov=50, set="autumn", ha=45),
 "row-snow":    dict(eye=(70, 200, "+1.7"), look=(-30, 205, 252), fov=52, set="snow", ha=35),
 "court-snow":  dict(eye=(180, 60, 285), look=(165, 175, 245), fov=50, set="snow", ha=-20),
}
SUN, SKY_E = np.array([3.1, 2.75, 2.2]), np.array([.52, .66, .95])

if __name__ == "__main__":
    a = sys.argv[1:]; W, H = map(int, a[a.index("--size")+1].split("x")) if "--size" in a else (640, 360); P = int(a[a.index("--paths")+1]) if "--paths" in a else 1024
    names = [n for n in a if n in V] or list(V); f = Fa(); T = np.asarray(L("T")); gnd = lambda x, y: float(T[int((1500-y)*2), int((x+1500)*2)]); hgt = lambda p: gnd(p[0], p[1])+float(p[2]) if isinstance(p[2], str) else p[2]
    for n in names:
        v = V[n]; t = time.time(); state, dec, _ = SETS[v["set"]]; sun = sun_dir(dec, v["ha"]); st = 0 if state < 2 else 1; e, l = v["eye"], v["look"]
        g = f.camera([e[0], hgt(e), -e[1]], [l[0], hgt(l), -l[1]], v["fov"], W, H, st == 0); r = cp.asnumpy(f.irr(g, [sun], state, 256, 5, rounds=max(1, P//256))); g = cp.asnumpy(g)
        E = SUN*r[:, 0]+SKY_E*r[:, 1]+SKY_E*r[:, 2, :1]; o = np.concatenate([g[:, :7], E, r[:, 3, :1], r[:, 4]], 1).astype(np.float32)      # pos 3, normal 3, type, irradiance 3, sun share, albedo 3
        o.tofile(OUT+n+".bin"); json.dump(dict(size=[W, H], sun=sun.tolist(), sunE=SUN.tolist(), skyE=SKY_E.tolist(), set=v["set"], fields=14), open(OUT+n+".json", "w")); print(n, "sun", sun.round(2).tolist(), "types", np.bincount(g[:, 6].astype(int), minlength=7).tolist(), f"{time.time()-t:.1f} s", flush=True)
