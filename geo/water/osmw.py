"""OSM water features in the campus frame."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from frame import PROJ
from pyproj import Transformer
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import polygonize, unary_union, linemerge
RAW = os.path.expanduser("~/far-above/data/raw") if os.path.exists(os.path.expanduser("~/far-above/data/raw")) else os.path.expanduser("~/data/raw")
T = Transformer.from_crs("EPSG:4326", PROJ, always_xy=True)
def xy(g): 
    a = np.array([(p["lon"], p["lat"]) for p in g if p]); return np.c_[T.transform(a[:,0], a[:,1])]
def load(which="core"):
    return json.load(open(f"{RAW}/osm_{which}.json"))["elements"]
def lines(els, names=None, kinds=("river","stream","canal")):
    out=[]
    for e in els:
        t=e.get("tags",{})
        if e["type"]=="way" and t.get("waterway") in kinds and (names is None or t.get("name") in names): out.append((e["id"],t,xy(e["geometry"])))
    return out
def polys(els):
    out=[]
    for e in els:
        t=e.get("tags",{})
        if t.get("natural")!="water": continue
        if e["type"]=="way":
            p=Polygon(xy(e["geometry"])).buffer(0)
        elif e["type"]=="relation":
            o=[LineString(xy(m["geometry"])) for m in e["members"] if m.get("role")!="inner" and m.get("geometry")]
            i=[LineString(xy(m["geometry"])) for m in e["members"] if m.get("role")=="inner" and m.get("geometry")]
            P=unary_union(list(polygonize(unary_union(o)))) if o else Polygon()
            if i:
                I=unary_union(list(polygonize(unary_union(i)))); P=P.difference(I)
            p=P.buffer(0)
        else: continue
        out.append((e["id"],t,p))
    return out
def nodes(els, kind="waterfall"):
    return [(e["id"],e.get("tags",{}),np.array(T.transform(e["lon"],e["lat"]))) for e in els if e["type"]=="node" and e.get("tags",{}).get("waterway")==kind]
