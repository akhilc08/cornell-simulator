"""Which mapped buildings really stand above ground in the 2020 lidar?  Prints the doubtful ones (new, gone, underground, open roofs)."""
import os, sys, json, numpy as np, rasterio
from rasterio.features import rasterize
from rasterio.transform import from_origin
from shapely.geometry import Polygon
D = os.path.expanduser("~/data"); F = [f for f in json.load(open(os.path.expanduser("~/scratch/buildings/footprints.json"))) if -1500 < f["c"][0] < 2000 and -1500 < f["c"][1] < 1500]
dtm, dsm = (rasterio.open(f"{D}/world/{n}.tif").read(1) for n in ("dtm", "dsm")); T = from_origin(-1500, 1500, .5, .5); print(len(F), "in core")
lab = np.zeros(dtm.shape, np.int32); P = [Polygon(f["poly"][0], f["poly"][1:]) for f in F]
rasterize([(p, i+1) for i, p in enumerate(P)], out=lab, transform=T)
out = []
for i, (f, p) in enumerate(zip(F, P)):
    x0, y0, x1, y1 = p.bounds; a, b, c, d = max(int((x0+1500)*2)-10, 0), max(int((1500-y1)*2)-10, 0), int((x1+1500)*2)+10, int((1500-y0)*2)+10
    L = lab[b:d, a:c]; m = L == i+1; r = (L == 0)
    if m.sum() < 20 or r.sum() < 20: continue
    g = np.percentile(dtm[b:d, a:c][r], 50); h = dsm[b:d, a:c][m]-g; rf = dtm[b:d, a:c][m]-g
    out.append((float((h > 2).mean()), float((rf > 2.5).mean()), i))
for t, k in (("low cover", 0), ):
    print("--", t)
    for a, r, i in sorted(out)[:400]:
        f = F[i]
        if a < .5 and (f["area"] > 250 or f["name"]): print("%.2f  ground-high %.2f  %6.0f m2  %-14s %-34s c %s %s" % (a, r, f["area"], f["id"], f["name"][:34], [round(v) for v in f["c"]], {k: v for k, v in f["tags"].items() if k in ("building", "layer", "location", "start_date", "construction", "building:levels", "opening_date", "building:levels:underground", "roof:shape")}))
print("-- roofs classed as ground")
for a, r, i in sorted(out, key=lambda v: -v[1]*F[v[2]]["area"])[:60]:
    f = F[i]; print("%.2f  ground-high %.2f  %6.0f m2  %-14s %-34s c %s" % (a, r, f["area"], f["id"], f["name"][:34], [round(v) for v in f["c"]]))
