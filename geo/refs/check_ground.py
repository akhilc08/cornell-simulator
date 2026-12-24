"""Find buildings whose flat roofs were classed as ground in the lidar (so the DTM has a roof-high plateau there)."""
import json, glob, os, numpy as np, shapely, shapely.geometry as sg, rasterio
from rasterio.features import rasterize
from rasterio.windows import from_bounds
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../data/refs"); r = rasterio.open(os.path.expanduser("~/data/world/dtm.tif")); out = []
for f in sorted(glob.glob(R + "/*/measure.json")):
    m = json.load(open(f)); P = sg.Polygon(m["footprint_osm"][0]); bb = P.buffer(12).bounds; w = from_bounds(*bb, transform=r.transform).round_offsets().round_lengths(); a = r.read(1, window=w); t = r.window_transform(w)
    i = rasterize([P.buffer(-2)], a.shape, transform=t).astype(bool); o = rasterize([P.buffer(8).difference(P.buffer(2))], a.shape, transform=t).astype(bool)
    d = a[i] - np.median(a[o]); hi = (d > 4).mean()
    if hi > 0.03: out.append((m["slug"], round(float(hi), 2), round(float(np.percentile(d, 95)), 1)))
print(len(out), " ".join(f"{s}:{h}(+{z})" for s, h, z in sorted(out, key=lambda t: -t[1])))
