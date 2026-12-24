"""The walks that are laid stone by stone (gen/sites/outlines.json) win over the drawn ground.   $GP geo/ground/burn.py x0 y0 x1 y1
Without this the ground draws its own, slightly wider walk: a second pale strip along the slabs, with a dark gap between. Called by surfaces.py for every block;
run alone it corrects blocks that are already there (surf/*.pkl, natural.npy, cls.npy, surface.tif). Afterwards: tiles.py surf, tiles.py albedo, mesh.py ... fine, grids.py."""
import json, os, pickle, sys, numpy as np, shapely
from shapely.geometry import MultiPolygon, Polygon, box
from shapely.ops import unary_union
O = os.path.expanduser("~/scratch/ground2"); GEN = os.path.expanduser("~/far-above/web/public/gen"); PAVED = (9, 13, 14, 27); R = .25
NOT = [(-.3, 92.4), (110.9, 135.0)]   # pads the network drew beside the slabs where the flight of 2023 shows lawn (Morrill, manhole) and a bed under the magnolia (Goldwin Smith)
polys = lambda g: [] if g is None or g.is_empty else [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon"]
_L = None
def laid():
    """[(polygon, class)] of all laid paving"""
    global _L
    if _L is None:
        f = GEN+"/sites/outlines.json"; J = json.load(open(f)) if os.path.exists(f) else {}
        _L = [(p, o["cls"]) for v in J.values() for o in v if o["cls"] in PAVED for p in polys(Polygon(o["rings"][0], o["rings"][1:]).buffer(0)) if p.area > .3]
    return _L
def burn(hard, me, slim=.62, reach=2.6):
    """hard: [(polygon, class)] of one block. Whatever the ground had left of a walk beside the slabs, up to 2 x slim wide, becomes lawn again."""
    A = [(p.intersection(me), c) for p, c in laid() if p.intersects(me)]; A = [(q, c) for g, c in A for q in polys(g) if q.area > .02]
    if not A: return hard
    U = unary_union([p for p, _ in A]).buffer(.004, join_style="mitre"); near = U.buffer(reach); out = []
    for p, c in hard:
        if c not in (9, 10, 13, 14) or not p.intersects(near): out.append((p, c)); continue
        rest = p.difference(U)
        thick = rest.buffer(-slim).buffer(slim*1.02+.45).intersection(rest); gone = rest.difference(thick).intersection(near); q = rest.difference(gone)
        # what is cut loose or left as a crumb goes too
        for k in polys(shapely.set_precision(q, 1/256)):
            if k.area < 40 and any(k.distance(shapely.Point(*v)) < .6 for v in NOT): continue
            if k.area > (2.5 if k.intersects(near) else .02): out.append((k, c))
    done = Polygon()
    for p, c in A:
        for k in polys(shapely.set_precision(p.difference(done), 1/256)):
            if k.area > .02: out.append((k, c))
        done = done.union(p)
    return out
def specks(n, x0, y1, hard, bld):
    """beds the network saw as a smudge of a few square metres in the corner of a walk are lawn. n: natural classes, row 0 north"""
    from scipy import ndimage as ndi; from rasterio.features import rasterize; from rasterio.transform import from_origin
    T = from_origin(x0, y1, R, R); pv = rasterize([(p, 1) for p, c in hard if c not in (22,)] or [(box(0, 0, 0, 0), 0)], out_shape=n.shape, transform=T); vis = (n == 5) & (pv == 0); l, k = ndi.label(vis)
    if not k: return n, 0
    b = rasterize([(p, 1) for p in polys(bld)] or [(box(0, 0, .1, .1), 0)], out_shape=n.shape, transform=T); db = ndi.distance_transform_edt(b == 0)*R; ix = np.arange(1, k+1); a = ndi.sum(vis, l, ix)*R*R; touch = ndi.maximum(ndi.binary_dilation(pv > 0, iterations=2), l, ix); d = ndi.minimum(db, l, ix)
    gone = np.r_[False, (a < 7) & (touch > 0) & (d > 2.5)]; e = np.zeros(n.shape, bool); e[0] = e[-1] = True; e[:, 0] = e[:, -1] = True; gone[np.unique(l[e])] = False; m = gone[l]; n = n.copy(); n[m] = 1; return n, int(gone.sum())
def green(q):
    """the survey's colour still has the old pale rim where lawn is now: take the colour of the lawn a few steps further out. Safe to repeat"""
    import cv2; from rasterio.features import rasterize; from rasterio.transform import from_origin; from scipy import ndimage as ndi
    j0, j1, i0, i1 = int((1500-q[3])*4), int((1500-q[1])*4), int((q[0]+1500)*4), int((q[2]+1500)*4); s = np.s_[j0:j1, i0:i1]; A = np.load(O+"/albedo.npy", mmap_mode="r+"); C = np.load(O+"/cls.npy", mmap_mode="r")[s]; a = np.asarray(A[s]).astype(np.float32); T = from_origin(q[0], q[3], R, R)
    g = [(p.buffer(1.6), 1) for p, _ in laid()]+[(shapely.Point(*v).buffer(5), 1) for v in NOT]; m = (rasterize(g, out_shape=C.shape, transform=T) > 0) & (C == 1); src = ((C == 1) & ~m).astype(np.float32); b = lambda v: cv2.GaussianBlur(v, (0, 0), 14); w = b(src)+1e-6; ref = np.stack([b(a[..., k]*src)/w for k in range(3)], -1); L = lambda v: v.mean(-1)
    k = np.clip((L(a)/np.maximum(L(ref), 1)-1.03)/.12, 0, 1)*m*(w > .02); k = np.maximum(k, ndi.gaussian_filter(k, 1)*m); a += (ref*np.random.default_rng(5).normal(1, .03, C.shape)[..., None].astype(np.float32)-a)*k[..., None]; A[s] = np.clip(a, 0, 255).astype(np.uint8); A.flush(); print("lawn colour mended on %.0f m2" % (k.sum()/16))
if __name__ == "__main__":
    from rasterio.features import rasterize; from rasterio.transform import from_origin
    q = [float(v) for v in sys.argv[1:5]]; N = np.load(O+"/natural.npy", mmap_mode="r+"); C = np.load(O+"/cls.npy", mmap_mode="r+")
    for iy in range(12):
        for ix in range(14):
            x0, y0 = -1500+250*ix, -1500+250*iy; me = box(x0, y0, x0+250, y0+250); f = f"{O}/surf/{ix}_{iy}.pkl"
            if not (x0+250 > q[0] and x0 < q[2] and y0+250 > q[1] and y0 < q[3]) or not os.path.exists(f): continue
            D = pickle.load(open(f, "rb")); a = sum(p.area for p, c in D["hard"] if c in (9, 10)); D["hard"] = burn(D["hard"], me); j, i = (1500-y0-250)*4, (x0+1500)*4; s = np.s_[j:j+1000, i:i+1000]
            n, k = specks(np.asarray(N[s]), x0, y0+250, D["hard"], D["bld"]); c = n.copy(); T = from_origin(x0, y0+250, R, R); rasterize([(p, v) for p, v in D["hard"]], out=c, transform=T) if D["hard"] else None
            b = rasterize([(p, 1) for p in polys(D["bld"])], out_shape=c.shape, transform=T) if polys(D["bld"]) else np.zeros(c.shape, np.uint8); c[b > 0] = 23; print(f, "paving %.0f -> %.0f m2," % (a, sum(p.area for p, v in D["hard"] if v in (9, 10))), k, "smudges,", int((c != C[s]).sum()), "cells changed"); N[s] = n; C[s] = c; pickle.dump(D, open(f+".tmp", "wb")); os.replace(f+".tmp", f)
    N.flush(); C.flush(); w = os.path.expanduser("~/data/world/ground/surface.tif")
    if os.path.exists(w):
        import rasterio
        with rasterio.open(w, "r+") as o: j0, j1, i0, i1 = max(0, int((1500-q[3])*4)), int((1500-q[1])*4), int((q[0]+1500)*4), int((q[2]+1500)*4); o.write(np.asarray(C[j0:j1, i0:i1]), 1, window=rasterio.windows.Window(i0, j0, i1-i0, j1-j0))
    green(q)
