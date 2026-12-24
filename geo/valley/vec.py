"""OSM polygons in campus metres (ODbL). water() -> [(id, name, kind, shapely)], buildings() -> [shapely], ways(key) -> [(tags, LineString)]"""
import json, functools
from pyproj import Transformer
from shapely.geometry import Polygon, LineString, MultiPolygon, Point
from shapely.ops import linemerge, polygonize, unary_union
from grid import *
RAW = os.path.expanduser("~/far-above/data/raw")
T = Transformer.from_crs("EPSG:4326", PROJ, always_xy=True)
def ll(g): a = [p for p in g if p]; X, Y = T.transform([p["lon"] for p in a], [p["lat"] for p in a]); return list(zip(X, Y))
@functools.lru_cache(None)
def els():
    o = {}
    for n in ("osm_wide", "osm_core"):
        for e in json.load(open(f"{RAW}/{n}.json"))["elements"]: o[(e["type"], e["id"])] = e
    return list(o.values())
def poly(e):
    if e["type"] == "way":
        c = ll(e.get("geometry") or [])
        return Polygon(c).buffer(0) if len(c) > 3 and c[0] == c[-1] else None
    if e["type"] == "relation":
        r = {"outer": [], "inner": []}
        for m in e.get("members", []):
            if m["type"] == "way" and m.get("geometry"):
                c = ll(m["geometry"])
                if len(c) > 1: r["inner" if m.get("role") == "inner" else "outer"].append(LineString(c))
        def rings(ls):
            if not ls: return []
            return list(polygonize(unary_union(ls)))
        o = unary_union(rings(r["outer"])) if r["outer"] else None
        if o is None or o.is_empty: return None
        i = rings(r["inner"]); return o.difference(unary_union(i)) if i else o
def water():
    out = []
    for e in els():
        t = e.get("tags", {})
        if t.get("natural") == "water" and e["type"] != "node":
            p = poly(e)
            if p is not None and not p.is_empty: out.append((e["id"], t.get("name", ""), t.get("water", ""), p))
    return out
def buildings():
    out = []
    for e in els():
        t = e.get("tags", {})
        if "building" in t and e["type"] != "node":
            p = poly(e)
            if p is not None and not p.is_empty: out.append(p)
    return out
def ways(key, vals=None):
    out = []
    for e in els():
        t = e.get("tags", {})
        if e["type"] == "way" and key in t and (vals is None or t[key] in vals):
            c = ll(e.get("geometry") or [])
            if len(c) > 1: out.append((t, LineString(c)))
    return out
def raster(shapes, l, r=None, value=1, all_touched=False):
    from rasterio.features import rasterize
    p = profile(l, r); s = [(g, value) for g in shapes if not g.is_empty]
    return rasterize(s, out_shape=(p["height"], p["width"]), transform=p["transform"], fill=0, dtype="uint8", all_touched=all_touched) if s else __import__("numpy").zeros((p["height"], p["width"]), "uint8")
