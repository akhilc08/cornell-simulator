"""What OSM knows about: bridges, street furniture, monuments, parking. Prints counts and the bridge list."""
import json, sys, collections, pathlib, os
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from frame import PROJ, CORE
import pyproj
T = pyproj.Transformer.from_crs("EPSG:4326", PROJ, always_xy=True)
d = json.load(open(os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else "~/far-above/data/raw/osm_core.json")))
E = d["elements"]
C = collections.Counter()
KEYS = ["amenity","highway","man_made","barrier","tourism","historic","emergency","advertising","information","natural","artwork_type","memorial","leisure","power","traffic_sign","bench","support"]
for e in E:
    t = e.get("tags", {})
    if e["type"] == "node" and t:
        for k in KEYS:
            if k in t: C[(k, t[k])] += 1
for k, n in sorted(C.items(), key=lambda a: (a[0][0], -a[1])): print("node", k, n)
print("---- ways with bridge")
for e in E:
    t = e.get("tags", {})
    if e["type"] == "way" and ("bridge" in t or t.get("man_made") == "bridge"):
        g = e["geometry"]; xy = [T.transform(p["lon"], p["lat"]) for p in g]
        L = sum(((a[0]-b[0])**2+(a[1]-b[1])**2)**.5 for a, b in zip(xy, xy[1:]))
        cx = sum(p[0] for p in xy)/len(xy); cy = sum(p[1] for p in xy)/len(xy)
        print(e["id"], f"L={L:.1f} c=({cx:.0f},{cy:.0f})", {k: v for k, v in t.items() if k in ("name","highway","bridge","bridge:structure","bridge:name","layer","width","lanes","surface","man_made","ref","sidewalk","footway","start_date","handrail","description")}, [(round(a, 1), round(b, 1)) for a, b in xy])
