"""Which shops, cafes, banks and restaurants OpenStreetMap knows, and in which building they sit.  $GEO geo/buildings/facades/shopnames.py -> ~/data/facades/shops.json {building id: [{name, kind, x, y}]}"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "../..")]
import dress, shell
from frame import PROJ
from pyproj import Transformer
from shapely.geometry import Point, Polygon
from shapely.strtree import STRtree
T = Transformer.from_crs("EPSG:4326", PROJ, always_xy=True); d = json.load(open(os.path.join(HERE, "../../../data/raw/osm_core.json"))); M = dress.load(); P = [Polygon(shell.to_world(m["outline"], [*m["origin"][:2], m["rot"]])).buffer(0) for m in M]; tr = STRtree(P); out = {}; n = 0
AM = ("restaurant", "cafe", "fast_food", "bar", "pub", "bank", "pharmacy", "cinema", "ice_cream", "bicycle_rental", "nightclub", "post_office", "theatre", "music_venue")
for e in d["elements"]:
    t = e.get("tags") or {}
    if not t.get("name") or not (t.get("shop") or t.get("amenity") in AM or t.get("office") in ("estate_agent", "travel_agent")): continue
    if e["type"] == "node": q = (e["lon"], e["lat"])
    elif e.get("geometry") and not t.get("building"): g = e["geometry"]; q = (sum(p["lon"] for p in g)/len(g), sum(p["lat"] for p in g)/len(g))
    elif t.get("building") and e.get("geometry"): g = e["geometry"]; q = (sum(p["lon"] for p in g)/len(g), sum(p["lat"] for p in g)/len(g))
    else: continue
    x, y = T.transform(*q)
    if not (-1500 < x < 2000 and -1500 < y < 1500): continue
    k = tr.query_nearest(Point(x, y), max_distance=9, all_matches=False)
    if len(k): out.setdefault(M[int(k[0])]["id"], []).append(dict(name=t["name"], kind=t.get("shop") or t.get("amenity") or t.get("office"), x=round(x, 1), y=round(y, 1))); n += 1
os.makedirs(os.path.expanduser("~/data/facades"), exist_ok=True); json.dump(out, open(os.path.expanduser("~/data/facades/shops.json"), "w")); print(n, "names in", len(out), "buildings"); B = {m["id"]: m for m in M}
for i, q in sorted(out.items(), key=lambda a: B[a[0]]["origin"][1]): m = B[i]; print(i, m["use"], m["name"] or m["addr"], [round(v) for v in m["origin"][:2]], "|".join(s["name"] for s in q)) if -330 < m["origin"][0] < 250 and -1000 < m["origin"][1] < -540 else None
