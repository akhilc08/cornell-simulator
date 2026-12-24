"""Training labels for the surface network, 0.25 m, from OpenStreetMap, vegetation index, lidar and hand-placed spots (hand_labels.txt).
$GP geo/ground/seg_labels.py -> ~/scratch/ground2/lab.npy (255 = unknown)   classes: see N below"""
import os, sys, numpy as np, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rasterio.features import rasterize
from rasterio.transform import from_origin
from scipy import ndimage as ndi
from heights import footprints, sep, gauss1, O, D, R, W, H, X0, Y1, log
from osm import *; import rasterio
N = ["grass", "litter", "bed", "asphalt", "concrete", "gravel", "building", "water", "rock", "brick"]; NI = {n: i for i, n in enumerate(N)}
HERE = os.path.dirname(os.path.abspath(__file__))
def ndvi(y):
    a = np.load(f"{O}/{y}.npy", mmap_mode="r"); t = lambda b: (torch.tensor(np.asarray(a[b]), device="cuda").float()/255)**2.2+.006
    if a.shape[0] == 4: n, r = t(3), t(0); return (n-r)/(n+r)
    r, g, b = t(0), t(1), t(2); return ((2*g-r-b)/(r+g+b)*2.2+.05).clamp(-1, 1)
def ras(gs, v, out): gs = [g for g in gs if g is not None and not g.is_empty]; return rasterize([(g, v) for g in gs], out=out, transform=from_origin(X0, Y1, R, R)) if gs else out
if __name__ == "__main__":
    f = O+"/ndvi_med.npy"
    if not os.path.exists(f): V = torch.stack([ndvi(y).half() for y in ("2023", "2018", "2015", "2012", "2007")]); s = V.float().sort(0)[0]; np.save(f, s[2].cpu().numpy()); np.save(O+"/ndvi_hi.npy", s[3].cpu().numpy()); np.save(O+"/ndvi_lo.npy", s[1].cpu().numpy()); del V, s
    nm, nh, nl = (np.load(O+f"/ndvi_{k}.npy") for k in ("med", "hi", "lo")); log("ndvi", np.percentile(nm[::9, ::9], [5, 25, 50, 75, 95]))
    z = np.load(O+"/z0.npy"); dsm = np.repeat(np.repeat(rasterio.open(D+"/world/dsm.tif").read(1), 2, 0), 2, 1); nd = np.maximum(dsm-z, 0); np.save(O+"/ndsm.npy", nd.astype(np.float32)); gx, gy = np.load(O+"/gx.npy"), np.load(O+"/gy.npy"); sl = np.hypot(gx, gy)
    ways, _ = load(); L = np.full((H, W), 255, np.uint8); ok = lambda w: w.get("tunnel") not in ("yes", "building_passage", "culvert") and w.get("bridge") != "yes" and w.get("covered") != "yes"; hw = [w for w in ways if w.get("highway") and ok(w)]
    near = np.zeros((H, W), np.uint8); ras([w.line.buffer(5 if w.get("highway") not in ("footway", "path", "cycleway", "steps", "track") else 3) for w in hw], 1, near); ras([w.poly.buffer(2) for w in ways if w.poly is not None and (w.get("amenity") == "parking" or w.get("highway"))], 1, near)
    low = nd < .6; can = ndi.uniform_filter((nd > 4).astype(np.float32), 25) > .6
    L[low & (nm > .34) & (nl > .22)] = NI["grass"]; L[can & (nm < .16) & (near == 0) & (sl < 1.0)] = NI["litter"]; L[(sl > 1.35) & (nd < 6)] = NI["rock"]
    ras([w.poly.buffer(-2) for w in ways if w.poly is not None and w.get("natural") == "water"], NI["water"], L)
    A = np.full((H, W), 255, np.uint8); RD = {"motorway": 2, "trunk": 2, "primary": 2, "secondary": 2, "tertiary": 1.8, "unclassified": 1.6, "residential": 1.6, "service": 1.0}; su = lambda w: w.get("surface")
    ras([w.poly.buffer(-1.2) for w in ways if w.poly is not None and w.get("amenity") == "parking" and w.get("parking") not in ("multi-storey", "underground") and su(w) in (None, "asphalt", "paved")], NI["asphalt"], A)
    ras([w.line.buffer(RD[w.get("highway")]) for w in hw if w.get("highway") in RD and su(w) in (None, "asphalt", "paved")], NI["asphalt"], A)
    foot = [w for w in hw if w.get("highway") in ("footway", "path", "cycleway", "pedestrian") and w.poly is None and w.get("footway") != "crossing"]
    for s, c in (("asphalt", "asphalt"), ("concrete", "concrete"), ("concrete:plates", "concrete"), ("paving_stones", "concrete"), ("gravel", "gravel"), ("fine_gravel", "gravel"), ("dirt", "gravel"), ("ground", "gravel"), ("compacted", "gravel"), ("unpaved", "gravel"), ("bricks", "brick")): ras([w.line.buffer(.4) for w in foot if su(w) == s], NI[c], A)
    ras([w.poly.buffer(-1) for w in hw if w.poly is not None and su(w) in ("concrete", "concrete:plates", "paving_stones")], NI["concrete"], A)
    ras([w.poly.buffer(-1) for w in ways if w.poly is not None and w.get("natural") == "sand"], NI["gravel"], A)
    good = (A != 255) & (nm < .14) & (nl < .06); L[good] = A[good]; L[(A != 255) & ~good & (L != 0)] = 255
    B = np.zeros((H, W), np.uint8); ras([p.buffer(-.8) for f, p in footprints()], 1, B); L[(B == 1) & (nd > 2.6)] = NI["building"]
    ras([w.poly.buffer(.5) for w in ways if w.poly is not None and (w.get("leisure") == "track" or (w.get("leisure") == "pitch" and su(w) in ("artificial_turf", "tartan", "acrylic", "clay") or w.get("sport") in ("tennis", "basketball")))], 255, L)
    hf = HERE+"/hand_labels.txt"; wt = np.ones((H, W), np.uint8); n = 0
    if os.path.exists(hf):
        for q in open(hf):
            q = q.split("#")[0].split()
            if len(q) < 4: continue
            c, x, y, r = q[0], float(q[1]), float(q[2]), float(q[3]); i, j, k = (x-X0)/R, (Y1-y)/R, r/R; a, b = np.ogrid[int(j-k)-1:int(j+k)+2, int(i-k)-1:int(i+k)+2]; m = (a-j)**2+(b-i)**2 <= k*k; s = np.s_[int(j-k)-1:int(j+k)+2, int(i-k)-1:int(i+k)+2]; L[s][m] = NI[c]; wt[s][m] = 12; n += 1
    np.save(O+"/lab.npy", L); np.save(O+"/labw.npy", wt); log("hand spots", n, {k: int((L == i).sum()) for k, i in NI.items()})
