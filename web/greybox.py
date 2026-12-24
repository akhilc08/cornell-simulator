"""OSM footprints with lidar ground and roof heights: gen/greybox.json, a stand-in until the building tracks land."""
import json, os, sys, numpy as np, rasterio, pyproj
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds
sys.path.insert(0, os.path.expanduser("~/far-above/geo")); from frame import PROJ, CORE
T = pyproj.Transformer.from_crs("EPSG:4326", PROJ, always_xy=True)
dtm, dsm = [rasterio.open(os.path.expanduser(f"~/data/world/{n}.tif")) for n in ("dtm", "dsm")]
els = json.load(open(os.path.expanduser("~/far-above/data/raw/osm_core.json")))["elements"]; out = []
for e in els:
    t = e.get("tags", {})
    if "building" not in t: continue
    rings = [e["geometry"]] if e["type"] == "way" and "geometry" in e else [m["geometry"] for m in e.get("members", []) if m.get("role") == "outer" and "geometry" in m and m["geometry"][0] == m["geometry"][-1]]
    for g in rings:
        x, y = T.transform([p["lon"] for p in g], [p["lat"] for p in g]); p = np.round(np.c_[x, y][:-1], 2)
        if len(p) < 3 or p[:, 0].min() < CORE[0] or p[:, 0].max() > CORE[2] or p[:, 1].min() < CORE[1] or p[:, 1].max() > CORE[3]: continue
        w = from_bounds(p[:, 0].min() - 1, p[:, 1].min() - 1, p[:, 0].max() + 1, p[:, 1].max() + 1, dsm.transform).round_offsets().round_lengths()
        s, d = dsm.read(1, window=w), dtm.read(1, window=w)
        if s.size == 0: continue
        m = ~geometry_mask([{"type": "Polygon", "coordinates": [np.r_[p, p[:1]].tolist()]}], s.shape, dsm.window_transform(w))
        if m.sum() < 8: continue
        out.append(dict(p=p.tolist(), g=round(float(np.percentile(d[m], 5)), 2), t=round(float(max(np.percentile(s[m], 70), np.percentile(d[m], 50) + 2.5)), 2), **({"n": t["name"]} if "name" in t else {})))
json.dump(out, open(os.path.expanduser("~/far-above/web/public/gen/greybox.json"), "w"), separators=(",", ":")); print(len(out), "footprints")
