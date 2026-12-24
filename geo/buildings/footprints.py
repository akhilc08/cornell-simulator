"""OpenStreetMap buildings -> clean polygons in the campus frame, with address, parcel facts and OSM tags.
  $GEO geo/buildings/footprints.py  -> ~/scratch/buildings/footprints.json (list of dicts, see `row` below)"""
import os, sys, json, re, math, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from frame import PROJ, CORE
from pyproj import Transformer
from shapely.geometry import Polygon, MultiPolygon, Point, mapping
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely.validation import make_valid
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."); S = os.path.expanduser("~/scratch/buildings")
T = Transformer.from_crs("EPSG:4326", PROJ, always_xy=True)
def ring(g): x, y = T.transform([p["lon"] for p in g], [p["lat"] for p in g]); return list(zip(x, y))
def poly(p):
    p = make_valid(p) if not p.is_valid else p
    if p.geom_type == "Polygon": return [p]
    return [q for q in getattr(p, "geoms", []) if q.geom_type == "Polygon"] + [r for q in getattr(p, "geoms", []) if q.geom_type == "MultiPolygon" for r in q.geoms]
def chain(ms):
    """join open member ways into rings"""
    L = [ring(m["geometry"]) for m in ms if m.get("geometry")]; R = []
    while L:
        r = L.pop(0)
        while math.dist(r[0], r[-1]) > .05:
            for k, s in enumerate(L):
                if math.dist(r[-1], s[0]) < .05: r += s[1:]; L.pop(k); break
                if math.dist(r[-1], s[-1]) < .05: r += s[::-1][1:]; L.pop(k); break
            else: break
        if len(r) > 3: R.append(r)
    return R
AB = {"STREET": "ST", "AVENUE": "AVE", "ROAD": "RD", "DRIVE": "DR", "PLACE": "PL", "LANE": "LN", "COURT": "CT", "CIRCLE": "CIR", "TERRACE": "TER", "BOULEVARD": "BLVD", "NORTH": "N", "SOUTH": "S", "EAST": "E", "WEST": "W", "PARKWAY": "PKWY", "HIGHWAY": "HWY", "EXTENSION": "EXT", "TRAIL": "TRL"}
def street(s): return " ".join(AB.get(w, w) for w in re.sub(r"[^A-Z0-9 ]", " ", s.upper()).split())
def slug(s):
    s = s.lower().replace("ę", "e").replace("ǫ", "o").replace("&", " and ").replace("ωτς", "omega tau sigma"); s = re.sub(r"['’.:]", "", s); return re.sub(r"[^a-z0-9]+", "-", s).strip("-")
def load(name):
    d = json.load(open(f"{ROOT}/data/raw/{name}.json")); out = []
    for e in d["elements"]:
        t = e.get("tags", {})
        if e["type"] == "node" or not t.get("building") or t["building"] in ("bridge", "no"): continue
        if e["type"] == "way":
            if len(e.get("geometry", [])) < 4: continue
            P = poly(Polygon(ring(e["geometry"])))
        else:
            I = [Polygon(r) for r in chain([m for m in e["members"] if m["role"] == "inner"])]; P = []
            for o in chain([m for m in e["members"] if m["role"] == "outer"]):
                q = Polygon(o).buffer(0)
                for h in I: q = q.difference(h.buffer(0))
                P += poly(q)
        for k, p in enumerate(sorted(P, key=lambda p: -p.area)):
            if p.area < 9: continue
            out.append(dict(id=f"{e['type'][0]}{e['id']}" + (f".{k}" if k else ""), poly=p, tags=t))
    return out
if __name__ == "__main__":
    os.makedirs(S, exist_ok=True); B = {b["id"]: b for b in load("osm_wide")}; B.update({b["id"]: b for b in load("osm_core")}); B = list(B.values())
    # the same roof is sometimes drawn twice: keep the one with a name or more tags
    tr = STRtree([b["poly"] for b in B]); drop = set()
    for i, b in enumerate(B):
        for j in tr.query(b["poly"]):
            if j <= i or i in drop or j in drop: continue
            a = b["poly"].intersection(B[j]["poly"]).area; m = min(b["poly"].area, B[j]["poly"].area)
            if a > .6 * m:
                si, sj = [(("name" in q["tags"]), len(q["tags"]), q["poly"].area) for q in (b, B[j])]; drop.add(j if si >= sj else i)
    print(len(B), "buildings,", len(drop), "duplicates dropped"); B = [b for i, b in enumerate(B) if i not in drop]
    PA = json.load(open(f"{S}/parcels.json")); byaddr = {}
    for p in PA: byaddr.setdefault((p["nbr"], street(p["street"])), []).append(p)
    pt = STRtree([Point(p["x"], p["y"]) for p in PA]); used = {}; hit = near = 0
    for b in B:
        t = b["tags"]; c = b["poly"].representative_point(); q = None
        for n in re.split(r"[-;,/ ]", t.get("addr:housenumber", "")):
            for p in byaddr.get((n, street(t.get("addr:street", ""))), []):
                if math.hypot(p["x"]-c.x, p["y"]-c.y) < 150: q = p; break
            if q: hit += 1; break
        if not q:
            k = pt.query_nearest(b["poly"], max_distance=14, all_matches=False)
            if len(k): q = PA[int(k[0])]; near += 1
        b["parcel"] = q
        if q: used.setdefault(id(q), []).append(b)
    for L in used.values():       # only the biggest building on a lot carries the parcel's style; the rest are its garages and sheds
        L.sort(key=lambda b: -b["poly"].area)
        for b in L[1:]: b["second"] = True
    names = {}; rows = []
    for b in B:
        t = b["tags"]; p = b["poly"]; c = p.representative_point(); n = t.get("name", "")
        if n: s = slug(n); names[s] = names.get(s, 0) + 1
        rows.append(dict(id=b["id"], name=n, tags={k: v for k, v in t.items() if not k.startswith(("addr:", "nysgissam", "gnis", "source"))}, addr=" ".join([t.get("addr:housenumber", ""), t.get("addr:street", "")]).strip(),
            parcel={k: b["parcel"][k] for k in ("cls", "year", "style", "sqft", "gfa", "used", "kit", "bed")} if b["parcel"] else None, second=b.get("second", False), area=round(p.area, 1), c=[round(c.x, 2), round(c.y, 2)],
            core=CORE[0] <= c.x < CORE[2] and CORE[1] <= c.y < CORE[3], poly=[[[round(x, 3), round(y, 3)] for x, y in r.coords[:-1]] for r in [p.exterior, *p.interiors]]))
    seen = {}
    for r in sorted(rows, key=lambda r: -r["area"]):
        if r["name"]: s = slug(r["name"]); seen[s] = seen.get(s, 0) + 1; r["slug"] = s if seen[s] == 1 else f"{s}-{seen[s]}"
    json.dump(rows, open(f"{S}/footprints.json", "w")); k = [r for r in rows if r["core"]]
    print(len(rows), "kept;", len(k), "in core,", sum(1 for r in k if r["name"]), "named; parcel by address", hit, "by place", near, "core without parcel", sum(1 for r in k if not r["parcel"]))
