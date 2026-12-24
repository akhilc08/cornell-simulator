"""Free-standing steps in the ground: retaining walls, terrace edges, ramp walls. From the lidar alone.  $GP geo/ground/walls.py -> ~/scratch/ground2/walls.pkl
A wall is where the ground jumps by 35 cm or more within about a metre and is much flatter on both sides. Ridge of that response -> thinned -> traced -> straightened."""
import os, sys, pickle, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy import ndimage as ndi
from skimage.morphology import skeletonize, remove_small_objects
from osm import *
O = os.path.expanduser("~/scratch/ground2"); R = .25; H, W = 12000, 14000
def step(z, gx, gy):
    """jump along the slope at +-0.65 m less what the slopes beside it (0.65 to 1.75 m) explain; also how much of the whole rise it is"""
    n = np.hypot(gx, gy)+1e-6; ux, uy = gx/n, -gy/n; jj, ii = np.mgrid[0:z.shape[0], 0:z.shape[1]].astype(np.float32); s = lambda d: cv2.remap(z, (ii+ux*d/R).astype(np.float32), (jj+uy*d/R).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a, b, c, d = s(-1.75), s(-.65), s(.65), s(1.75); j = c-b; side = np.maximum(b-a, 0)+np.maximum(d-c, 0); return j-.6*side, j/(j+side+1e-3), b, c
def trace(sk):
    """skeleton pixels -> lists of (row, col) between ends and junctions"""
    P = set(map(tuple, np.argwhere(sk))); nb8 = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]; N = {p: [(p[0]+a, p[1]+b) for a, b in nb8 if (p[0]+a, p[1]+b) in P] for p in P}; done = set(); out = []
    def walk(p, q):
        l = [p, q]; done.add((p, q)); done.add((q, p))
        while len(N[q]) == 2:
            r = N[q][0] if N[q][0] != l[-2] else N[q][1]
            if (q, r) in done: break
            done.add((q, r)); done.add((r, q)); l.append(r); q = r
        return l
    for p in P:
        if len(N[p]) != 2:
            for q in N[p]:
                if (p, q) not in done: out.append(walk(p, q))
    for p in P:
        for q in N[p]:
            if (p, q) not in done: out.append(walk(p, q))
    return out
def main():
    z = np.load(O+"/z0.npy"); bm = np.load(O+"/bmask.npy"); g = ndi.gaussian_filter(z, 1.2); gy, gx = np.gradient(g, R); gy = -gy; out = []
    st, share, lo, hi = step(z, gx.astype(np.float32), gy.astype(np.float32)); near_b = ndi.distance_transform_edt(~bm)*R; ways, _ = load()
    from rasterio.features import rasterize; from rasterio.transform import from_origin
    wood = [w.poly for w in ways if w.poly is not None and (w.get("natural") in ("wood", "water") or w.get("landuse") == "forest")]; T = from_origin(-1500, 1500, R, R); wd = rasterize([(p.buffer(-3), 1) for p in wood if not p.buffer(-3).is_empty], out_shape=(H, W), transform=T, dtype="uint8") > 0
    gorge = ndi.zoom(np.zeros((1, 1)), 1) if False else None; rk = os.path.expanduser("~/data/world/gorge/rock_mask.tif")
    if os.path.exists(rk): import rasterio; r = rasterio.open(rk).read(1); wd |= np.repeat(np.repeat(ndi.binary_dilation(r > 0, iterations=8), 2, 0), 2, 1)
    m = (st > .30) & (share > .55) & (near_b > .5) & ~wd; m = ndi.binary_closing(m, iterations=2); m = remove_small_objects(m, max_size=24); sk = skeletonize(m); print("cells", m.sum(), "skeleton", sk.sum(), flush=True)
    for l in trace(sk):
        l = np.array(l, float); p = np.stack([-1500+(l[:, 1]+.5)*R, 1500-(l[:, 0]+.5)*R], 1); L = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
        if L < 2.5: continue
        j, i = l[:, 0].astype(int), l[:, 1].astype(int); h = st[j, i]; out.append(dict(p=p, L=L, h=h, lo=lo[j, i], hi=hi[j, i], share=share[j, i], b=near_b[j, i]))
    # join pieces whose ends nearly meet and run on in the same direction
    out.sort(key=lambda d: -d["L"]); pickle.dump(out, open(O+"/walls_raw.pkl", "wb")); print(len(out), "pieces, %.0f m" % sum(o["L"] for o in out), "median step %.2f" % np.median(np.concatenate([o["h"] for o in out])))
if __name__ == "__main__": main()
