"""OpenStreetMap core extract -> shapely geometry in the campus frame."""
import json, os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from frame import PROJ, CORE
import pyproj
if os.path.isdir(os.path.expanduser("~/opt/mamba/envs/geo/share/proj")): pyproj.datadir.set_data_dir(os.path.expanduser("~/opt/mamba/envs/geo/share/proj"))  # the torch environment does not find it by itself
from pyproj import Transformer
from shapely.geometry import LineString, Polygon, MultiPolygon, Point, box
from shapely.ops import polygonize, unary_union, linemerge
from shapely import make_valid
T = Transformer.from_crs("EPSG:4326", PROJ, always_xy=True)
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../data/raw/osm_core.json")
def xy(g): a = np.array([(p["lon"], p["lat"]) for p in g]); return np.stack(T.transform(a[:, 0], a[:, 1]), 1)
def polys(g):
    if g.is_empty: return []
    if g.geom_type == "Polygon": return [g]
    return [p for q in getattr(g, "geoms", []) for p in polys(q)]
AREA_KEYS = {"building", "landuse", "natural", "leisure", "amenity", "parking", "building:part", "area:highway", "golf", "man_made", "tourism"}
class Way:
    __slots__ = ("id", "tags", "line", "poly", "nodes")
    def __init__(s, id, tags, line, poly, nodes): s.id, s.tags, s.line, s.poly, s.nodes = id, tags, line, poly, nodes
    def get(s, k, d=None): return s.tags.get(k, d)
def load(path=RAW):
    """-> ways (list of Way; .line always, .poly when it is an area), nodes {id: (x, y, tags)}"""
    E = json.load(open(path))["elements"]; W, N = [], {}
    for e in E:
        t = e.get("tags") or {}
        if e["type"] == "node": x, y = T.transform(e["lon"], e["lat"]); N[e["id"]] = (x, y, t)
        elif e["type"] == "way" and e.get("geometry") and len(e["geometry"]) > 1 and all(e["geometry"]):
            p = xy(e["geometry"]); closed = len(p) > 3 and e["nodes"][0] == e["nodes"][-1]
            area = closed and (t.get("area") == "yes" or (not t.get("highway") and not t.get("barrier") and any(k in t for k in AREA_KEYS)) or (t.get("area:highway") is not None)) and not (t.get("area") == "no")
            pg = None
            if area:
                pg = make_valid(Polygon(p)); q = polys(pg); pg = None if not q else (q[0] if len(q) == 1 else MultiPolygon(q))
            W.append(Way(e["id"], t, LineString(p), pg, e["nodes"]))
        elif e["type"] == "relation" and t.get("type") == "multipolygon":
            o, i = [], []
            for m in e.get("members", []):
                if m["type"] == "way" and m.get("geometry") and all(m["geometry"]) and len(m["geometry"]) > 1: (i if m.get("role") == "inner" else o).append(LineString(xy(m["geometry"])))
            po = unary_union(list(polygonize(unary_union(o)))) if o else None
            if po is None or po.is_empty: continue
            if i: po = po.difference(unary_union(list(polygonize(unary_union(i)))))
            q = polys(make_valid(po))
            if q: W.append(Way(-e["id"], t, LineString(q[0].exterior.coords), q[0] if len(q) == 1 else MultiPolygon(q), []))
    return W, N
if __name__ == "__main__":
    W, N = load(); print(len(W), "ways", sum(w.poly is not None for w in W), "areas", len(N), "nodes")
