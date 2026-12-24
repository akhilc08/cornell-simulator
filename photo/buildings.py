"""Footprints of the buildings round the Arts Quad, in campus metres, from OpenStreetMap. Writes ~/data/quad/footprints.json."""
import json, os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../geo"))
from frame import PROJ
from pyproj import Transformer
T = Transformer.from_crs("EPSG:4326", PROJ, always_xy=True); H = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(f"{H}/../data/raw/osm_core.json")); out = []
def ring(g): return [tuple(np.round(T.transform(p["lon"], p["lat"]), 3)) for p in g]
for e in d["elements"]:
    t = e.get("tags", {})
    if not (t.get("building") or t.get("building:part")): continue
    R = [ring(e["geometry"])] if e["type"] == "way" and "geometry" in e else [ring(m["geometry"]) for m in e.get("members", []) if m.get("role") == "outer" and "geometry" in m]
    for r in R:
        a = np.array(r); c = a.mean(0)
        if -260 < c[0] < 330 and -260 < c[1] < 480: out.append(dict(id=e["id"], name=t.get("name", ""), part=bool(t.get("building:part")), levels=t.get("building:levels"), height=t.get("height"), ring=r))
json.dump(out, open(os.path.expanduser("~/data/quad/footprints.json"), "w"))
for b in sorted(out, key=lambda b: b["name"]):
    a = np.array(b["ring"]); print(f"{b['name'][:38]:38s} {b['id']} part={int(b['part'])} n={len(a):3d} x {a[:,0].min():7.1f}..{a[:,0].max():7.1f} y {a[:,1].min():7.1f}..{a[:,1].max():7.1f} levels={b['levels']} h={b['height']}")
