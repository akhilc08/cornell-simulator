"""List the state orthoimage tiles that touch CORE, for every flight, with resolution and download link."""
import json, os, sys, urllib.request, urllib.parse
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from frame import PROJ, CORE
from pyproj import Transformer
B = "https://orthos.its.ny.gov/arcgis/rest/services/vector/ortho_indexes/MapServer"
T = Transformer.from_crs(PROJ, "EPSG:4326", always_xy=True)
xs, ys = zip(*[T.transform(x, y) for x in (CORE[0], CORE[2]) for y in (CORE[1], CORE[3])])
def get(u): return json.loads(urllib.request.urlopen(u, timeout=60).read())
out = {}
for l in get(B + "?f=json")["layers"]:
    q = dict(geometry=f"{min(xs)},{min(ys)},{max(xs)},{max(ys)}", geometryType="esriGeometryEnvelope", inSR=4326, spatialRel="esriSpatialRelIntersects", outFields="*", returnGeometry="false", f="json")
    try: f = get(f"{B}/{l['id']}/query?" + urllib.parse.urlencode(q)).get("features", [])
    except Exception as e: print(l["name"], "ERR", e); continue
    if f: print(l["name"], len(f), json.dumps(f[0]["attributes"])[:400], flush=True); out[l["name"]] = [a["attributes"] for a in f]
json.dump(out, open(os.path.expanduser("~/data/ortho/index.json"), "w"))
