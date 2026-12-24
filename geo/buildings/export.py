"""Raw roof fits -> clean building models (docs/notes/buildings.md has the format).
  $GEO geo/buildings/export.py            all of CORE -> ~/data/buildings/{index.json, core.jsonl, core/<id>.json}
  $GEO geo/buildings/export.py valley     everything outside CORE -> ~/data/buildings/valley.jsonl (town_pack.py turns that into the runtime file)
Reads ~/scratch/buildings/{models.jsonl, footprints.json}, art/campus_buildings.json, data/refs/index.json, ~/data/buildings/colours.json (when there)."""
import os, sys, json, math, re, numpy as np, concurrent.futures as cf, collections, traceback
from shapely.geometry import Polygon, LineString, Point
from shapely.strtree import STRtree
import model as M, bmodel as bm, prim
HERE = os.path.dirname(os.path.abspath(__file__)); PRJ = os.path.join(HERE, "../.."); sys.path.insert(0, os.path.join(HERE, ".."))
from frame import CORE, PROJ
S = os.path.expanduser("~/scratch/buildings"); OUT = bm.ROOT; TILE = 250
_G = {}
def ground(x, y):
    """the ground as drawn"""
    if not _G:
        import rasterio
        p = os.path.expanduser("~/data/world/ground/terrain.tif"); p = p if os.path.exists(p) else os.path.expanduser("~/data/world/dtm.tif")
        with rasterio.open(p) as s: _G["D"] = s.read(1); _G["t"] = s.transform
    D, t = _G["D"], _G["t"]; u = np.clip((np.asarray(x, float)-t.c)/t.a-.5, 0, D.shape[1]-1.001); v = np.clip((np.asarray(y, float)-t.f)/t.e-.5, 0, D.shape[0]-1.001); i = u.astype(int); j = v.astype(int); a = u-i; b = v-j
    return (D[j, i]*(1-a)+D[j, i+1]*a)*(1-b)+(D[j+1, i]*(1-a)+D[j+1, i+1]*a)*b

RES = {"210", "215", "220", "230", "240", "241", "242", "250", "260", "270", "280", "281", "283"}
def use(b):
    """what the building is for: decides which facade it gets"""
    t = b["tags"]; k = t.get("building", "yes"); p = b["parcel"] or {}; c = str(p.get("cls") or ""); s = p.get("used") or ""; n = (b["name"] or "").lower(); a = b["area"]; am = t.get("amenity", "")
    if k in ("roof", "carport", "pavilion") or t.get("man_made") == "canopy": return "canopy"
    if k == "greenhouse" or "greenhouse" in n: return "greenhouse"
    if k == "silo" or t.get("man_made") in ("storage_tank", "water_tower", "silo", "gasometer"): return "tank"
    if k == "ruins": return "ruin"
    if k in ("garage", "garages"): return "garage"
    if k in ("shed", "outbuilding", "hut", "toilets") or k == "cabin" and a < 60: return "shed"
    if k in ("church", "temple", "synagogue", "chapel") or am == "place_of_worship" or (c == "620" and not b["second"] and s == "Church"): return "church"
    if k == "parking" or am == "parking" or "parking garage" in n or re.search(r"\bgarage\b", n) and a > 900 or c == "437" and not b["second"]: return "parking"
    if k in ("barn", "stable", "farm", "farm_auxiliary") or re.search(r"\bbarn\b|livestock|goat house", n): return "barn"
    if am == "fire_station" or k == "fire_station": return "civic"
    if re.search(r"fraternity|sorority|\b(alpha|beta|gamma|delta|epsilon|zeta|eta|theta|kappa|lambda|sigma|omega|phi|chi|psi|pi|upsilon|tau)\b.*\b(alpha|beta|gamma|delta|epsilon|zeta|eta|theta|iota|kappa|lambda|mu|nu|xi|omicron|sigma|omega|phi|chi|psi|pi|rho|upsilon|tau)\b|seal & serpent|telluride|chesterton|von cramm|llenroc|\bco-?op\b", n) and "7-" not in n: return "fraternity"
    if k == "dormitory" or re.search(r"hasbrouck apts|townhouse [a-z]\b|low rise|high rise|maplewood", n): return "dorm"
    if k in ("university", "university;yes", "school") or am in ("school", "library", "college", "university") or c in ("612", "613") and a > 120: return "hall" if k.startswith("univ") or c == "613" else "school"
    if k == "hotel" or t.get("tourism") in ("hotel", "motel"): return "hotel"
    if k in ("government", "civic", "public", "hospital", "transportation") or am in ("townhall", "courthouse", "post_office", "community_centre", "theatre"): return "civic"
    if k in ("industrial", "warehouse", "hangar", "service") or c[:1] == "7" or c in ("433", "432", "431", "440", "441", "442", "443", "444", "449"): return "industrial"
    if b["second"] and a < 75 and k in ("yes", "residential"): return "garage" if a > 14 else "shed"
    if k == "apartments" or c == "411" and s in ("Walk-up apt", "Highrise apt", "Garden apt", "Twnhouse apt", "External apt", "") and a > 220: return "apartments"
    if c == "481" or k in ("retail",) or s in ("Row retail", "Small retail", "Restaurant", "Row office", "Nbhd tavern", "Supermarket"): return "mixed" if c == "481" or a > 300 else "shop"
    if k in ("commercial", "office") or c in ("464", "465", "462", "472") and a > 160: return "office"
    if c in RES or c in ("411", "418", "483", "464", "465") or k in ("house", "detached", "semidetached_house", "residential", "terrace"): return "house"
    if a < 75: return "garage" if a > 14 and not b["parcel"] is None else "shed"
    return "house" if a < 330 else "hall" if t.get("operator") == "Cornell University" else "industrial" if a > 900 else "house"

NEW = json.load(open(f"{HERE}/new.json"))
STOREY = dict(house=2.75, garage=2.6, shed=2.4, apartments=2.95, mixed=3.4, shop=3.6, office=3.6, hotel=3.1, fraternity=3.0, dorm=2.95, hall=3.9, school=3.9, church=6., civic=4., industrial=4.5, parking=3.1, barn=4., greenhouse=4., canopy=4., tank=8., ruin=3.)
def h01(s, k=0):
    import hashlib
    return int(hashlib.md5(f"{s}:{k}".encode()).hexdigest()[:8], 16)/2**32

def streets():
    """named and unnamed streets with their names in short form, for finding the front of each building"""
    from footprints import ring, street
    L = []
    for n in ("osm_core", "osm_wide"):
        for e in json.load(open(f"{PRJ}/data/raw/{n}.json"))["elements"]:
            t = e.get("tags", {}); h = t.get("highway")
            if e["type"] != "way" or not e.get("geometry") or h not in ("residential", "tertiary", "secondary", "primary", "trunk", "unclassified", "living_street", "service", "pedestrian", "footway", "path", "steps", "cycleway"): continue
            L.append((LineString(ring(e["geometry"])), street(t.get("name", "")), 0 if h in ("residential", "tertiary", "secondary", "primary", "trunk", "unclassified", "living_street") else 1 if h in ("service", "pedestrian") else 2, e["id"]))
    seen = set(); return [l for l in L if not (l[3] in seen or seen.add(l[3]))]

_C = {}
def init():
    _C["st"] = streets(); _C["tr"] = STRtree([s[0] for s in _C["st"]])
    _C["camp"] = {}; _C["col"] = {}
    for k, p in (("camp", f"{PRJ}/art/campus_buildings.json"), ("col", f"{OUT}/colours.json"), ("col", f"{OUT}/colours_valley.json")):
        try: d = json.load(open(p)); _C[k].update(d.get("buildings", d))
        except Exception: pass
    refs = json.load(open(f"{PRJ}/data/refs/index.json")); _C["ref"] = {}; _C["refs"] = {r["slug"] for r in refs}
    for r in refs:
        for i in r["osm"]: _C["ref"].setdefault(i, r["slug"])

def ground_at(core):
    if core: return ground
    import valley_points as VP
    return VP.ground
def raw(r, b):
    """partition of the outline into roof faces; buildings without a measured roof get a plain block"""
    F = Polygon(r["F"][0], r["F"][1:]).buffer(0)
    if F.geom_type != "Polygon": F = max(bm.polys(F), key=lambda p: p.area)
    if r.get("src") == "fit" and r.get("parts") and b["id"] not in NEW["set"] and all("own" not in p or "poly" in p for p in r["parts"]):       # partition again from the blocks
        ps = []
        for p in r["parts"]: q = M.Part(p["r"], prim.NAMES.index(p["t"]), p["P"], len(p["P"]), 0, 0); q.poly = Polygon(p["poly"]) if "poly" in p else None; ps.append(q)
        fc = M.envelope(F, ps)
        if fc: return F, fc, r["parts"]
    if r.get("faces") and b["id"] not in NEW["set"] and not b.get("new"): return F, [(Polygon(g[0], g[1:]), np.array(P), pi) for g, P, pi in r["faces"]], r["parts"]
    new = NEW["set"].get(b["id"]) or b.get("new") or {}; n = float(re.sub(r"[^0-9.]", "", b["tags"].get("building:levels", "")) or 0) or new.get("storeys") or (1 if F.area < 60 else 2 if F.area < 260 else 3); z = r["zg"]+(new.get("h") or n*STOREY.get(b["use"], 3)+.4); u0, v0, u1, v1 = F.bounds
    if new.get("tower"):                                                                # a taller part on one compass side
        t = new["tower"]; d = dict(n=(0, 1), s=(0, -1), e=(1, 0), w=(-1, 0))[t["side"]]; C, S_ = math.cos(r["f"][2]), math.sin(r["f"][2]); du, dv = C*d[0]+S_*d[1], -S_*d[0]+C*d[1]; q = [u0, u1, v0, v1]
        if abs(du) > abs(dv): q[0 if du > 0 else 1] = u1-(u1-u0)*t["share"] if du > 0 else u0+(u1-u0)*t["share"]
        else: q[2 if dv > 0 else 3] = v1-(v1-v0)*t["share"] if dv > 0 else v0+(v1-v0)*t["share"]
        zt = r["zg"]+t["h"]; ps = [M.Part([u0, u1, v0, v1], 0, np.array([[0, 0, z]]), 1, 0, 0), M.Part(q, 0, np.array([[0, 0, zt]]), 1, 0, 0)]; return F, M.envelope(F, ps), [dict(r=list(p.r), dom=list(p.r), t="flat", P=p.P.tolist(), L=0, n=0) for p in ps]
    if F.area < 330 and b["use"] in ("house", "garage", "shed", "fraternity"):          # a plain gable
        w = v1-v0; s = .55; rz = z+s*w/2; vm = (v0+v1)/2; P = [np.array([0, s, rz-s*vm]), np.array([0, -s, rz+s*vm])]; pt = dict(r=[u0, u1, v0, v1], dom=[u0, u1, v0, v1], t="gable", P=[p.tolist() for p in P], L=0, n=0)
        return F, M.envelope(F, [M.Part([u0, u1, v0, v1], 2, P, 2, 0, 0)]), [pt]
    pt = dict(r=[u0, u1, v0, v1], dom=[u0, u1, v0, v1], t="flat", P=[[0, 0, z]], L=0, n=0); return F, [(F, np.array([0, 0, z]), 0)], [pt]

def one(a):
    r, b = a
    try: return clean(r, b)
    except Exception: return dict(id=b["id"], error=traceback.format_exc()[-900:])
def added():
    """buildings the map does not have"""
    out = []
    for q in NEW["add"]:
        P = Polygon(q["poly"]); f, F, reg = M.frame(P); ring = np.array(F.exterior.coords[:-1]); W = M.to_world(ring, f); g = ground(W[:, 0], W[:, 1]); b = dict(id=q["id"], name=q.get("name", ""), tags={}, addr=q["addr"], parcel=dict(cls="", year=q["year"], style="", used=""), second=False, area=P.area, c=[P.centroid.x, P.centroid.y], core=True, poly=[q["poly"]], new=dict(h=q["h"], storeys=q["storeys"]), use=q["use"])
        out.append((dict(id=q["id"], f=[*f], F=[ring.tolist()], g=[float(x) for x in g], zg=float(np.median(g)), src="new", cover=1), b))
    return out
def clean(r, b):
    b["use"] = b.get("use") or use(b); u = b["use"]; F, faces, parts = raw(r, b); f = r["f"]; zg = r["zg"]; hero = b["id"] in _C["ref"]; slug = _C["ref"].get(b["id"]) or b.get("slug"); slug = slug+"-2" if slug and not hero and slug in _C["refs"] else slug; camp = _C["camp"].get(slug or "", {}) if slug else {}
    faces = [(g, np.array([P[0], P[1], P[2]-zg]), i) for g, P, i in faces]; G = M.Graph(F, faces); faces = G.merged()
    m = dict(v=1, id=b["id"], slug=slug, hero=hero, name=b["name"], addr=b["addr"], use=u, year=camp.get("year") or (b["parcel"] or {}).get("year") or None, style=(b["parcel"] or {}).get("style") or "", tile=f"{math.floor(f[0]/TILE)}_{math.floor(f[1]/TILE)}", origin=[round(f[0], 3), round(f[1], 3), round(zg, 3)], rot=round(f[2], 6), area=round(F.area, 1))
    pitched = sum(g.area for g, P, _ in faces if math.hypot(P[0], P[1]) > .16)/max(1, sum(g.area for g, _, _ in faces)); modern = (m["year"] or 0) > 1950
    over = 0. if pitched < .5 or u in ("tank", "greenhouse", "parking", "mixed") else .18 if u in ("garage", "shed") else .22 if u in ("church", "hall", "school") else .4 if not modern else .45
    m["overhang"] = over; gnd = ground_at(b["core"]); gr = lambda q: gnd(*bm.world(m, q).T)-zg; r3 = lambda x: round(float(x), 3); rg = lambda p: [[r3(x), r3(y)] for x, y in list(p.coords)[:-1]]
    m["outline"] = rg(F.exterior); m["holes"] = [rg(h) for h in F.interiors]; W = F.buffer(-over, join_style=2, mitre_limit=3) if over else F; W = max(bm.polys(W) or [F], key=lambda p: p.area); m["wall"] = rg(W.exterior)
    m["blocks"] = []
    for p in parts:
        P = np.array(p["P"]); u0, u1, v0, v1 = p["r"]; q = np.array([[u0, v0], [u1, v0], [u1, v1], [u0, v1], [(u0+u1)/2, (v0+v1)/2]]); us, vs = np.meshgrid(np.linspace(u0, u1, 9), np.linspace(v0, v1, 9)); h = np.min([a_*us+b_*vs+c_ for a_, b_, c_ in P], 0)-zg; sl = np.hypot(P[:, 0], P[:, 1]).max(); t = p["t"]
        ax = None
        if t in ("gable", "gambrel"): ax = "u" if abs(P[0][1]) > abs(P[0][0]) else "v"
        elif t in ("hip", "deck"): ax = "u" if u1-u0 >= v1-v0 else "v"
        elif t == "halfhip": ax = "u" if np.ptp(np.sign(P[:, 0])) < 2 else "v"
        i_ = len(m["blocks"]); hv = [Q_[0]*x+Q_[1]*y+Q_[2] for g, Q_, i in faces if int(i) == i_ for x, y in g.exterior.coords] if r.get("src") == "fit" else []; m["blocks"].append(dict(rect=[r3(x) for x in p["r"]], roof=t, ridge=ax, eave=r3(max(h.min(), min(hv) if hv else -1e9)), top=r3(max(hv) if hv else h.max()), slope=r3(sl)))
    C = _C["col"].get(b["id"], {}); col = C.get("roof"); mat = C.get("mat")
    m["roof"] = [dict(poly=rg(g.exterior), holes=[rg(h) for h in g.interiors], plane=[round(float(x), 5) for x in P], block=int(i) if i < len(parts) else 0, flat=bool(math.hypot(P[0], P[1]) < .06)) for g, P, i in faces]
    m["edges"] = bm.edges(G); m["walls"] = bm.walls(F, faces, G, over, gr)
    # which wall looks at the street
    c = Point(f[0], f[1]); from footprints import street
    sn = street(re.sub(r"^\S*\d\S*\s+", "", b["addr"])); best = None
    for i in _C["tr"].query(c.buffer(110)):
        L, n, k, _ = _C["st"][i]; d = L.distance(c)+(0 if n and n == sn else 22 if k == 0 else 34 if k == 1 else 40 if u not in ("hall", "dorm", "church", "school", "civic") else 14)
        if best is None or d < best[0]: best = (d, L)
    if best:
        q = best[1].interpolate(best[1].project(c)); m["street"] = [round(q.x, 1), round(q.y, 1)]
        for w in m["walls"]:
            mid = bm.world(m, (np.array(w["a"])+np.array(w["b"]))/2); n = bm.world(m, w["n"])-bm.world(m, [0, 0]); q = best[1].interpolate(best[1].project(Point(*mid))); d = np.array([q.x, q.y])-mid; w["front"] = round(float(max(0, n@d/max(1e-6, np.hypot(*d)))), 2)
    eo = [w for w in m["walls"] if w["kind"] == "outer"]; L = np.array([w["len"] for w in eo]) if eo else np.ones(1); e = np.array([w["eave"] for w in eo]) if eo else np.array([3.]); o = np.argsort(e); m["eave"] = r3(e[o][np.searchsorted(np.cumsum(L[o]), L.sum()*.5)]) if len(e) else 3.; m["top"] = r3(max((w["top"] for w in m["walls"]), default=3.))
    hr = max((k["top"] for k in m["blocks"]), default=m["top"]); m["top"] = r3(max(m["top"], hr)); lv = b["tags"].get("building:levels", ""); st = STOREY.get(u, 3.)
    big = max(m["blocks"], key=lambda k: (k["rect"][1]-k["rect"][0])*(k["rect"][3]-k["rect"][2])*(k["eave"]+1), default=None); be = big["eave"] if big else m["eave"]
    n = float(camp.get("storeys") or (NEW["set"].get(b["id"]) or b.get("new") or {}).get("storeys") or 0) or (float(re.findall(r"[0-9.]+", lv)[0]) if re.findall(r"[0-9.]+", lv) else 0) or max(1, round((be-.35)/st)); m["storeys"] = n; m["attic"] = bool(big and big["roof"] != "flat" and big["top"]-big["eave"] > 2.3)
    m["dormers"] = []; m["chimneys"] = []; m["plant"] = []; m["porches"] = []
    for d in r.get("dorm", []): m["dormers"].append(dict(at=[r3(x) for x in d["at"]], out=d["out"], w=r3(d["w"]), depth=r3(d["depth"]), base=r3(d["base"]-zg), eave=r3(d["eave"]-zg), top=r3(d["top"]-zg), kind=d["kind"]))
    FB = [(g.buffer(.05), P) for g, P, _ in faces]
    def hz(a_, b_): z = [P[0]*a_+P[1]*b_+P[2] for g, P in FB if g.contains(Point(a_, b_))]; return max(z) if z else math.nan
    for cu, cv, z, n in r.get("chim", []):
        h = hz(cu, cv)
        if np.isfinite(h) and z-zg > h+.3: m["chimneys"].append(dict(at=[cu, cv], base=r3(h), top=r3(z-zg), w=.62, d=.62 if n < 5 else .95, n=n))
    for a0, a1, b0, b1, h in r.get("unit", []):
        q = hz((a0+a1)/2, (b0+b1)/2)
        if np.isfinite(q): m["plant"].append(dict(rect=[a0, a1, b0, b1], base=r3(q), top=r3(q+h)))
    for p in r.get("porch", []): m["porches"].append(dict(rect=[r3(x) for x in p["rect"]], out=p["out"], high=r3(p["high"]-zg), low=r3(p["low"]-zg), roof=p["t"]))
    pm = "asphalt_shingle" if u not in ("church", "hall", "greenhouse", "barn") else "slate_grey" if u != "barn" else "standing_seam"; m["roofing"] = dict(pitched=(camp.get("roof") if camp.get("roof") not in (None, "roof_membrane", "roof_gravel", "green_roof") else None) or (mat if pm != "slate_grey" or mat == "standing_seam" else None) or pm, flat=(camp.get("roof") if camp.get("roof") in ("roof_membrane", "roof_gravel", "green_roof") else None) or C.get("flat_mat") or "roof_membrane", tint=col or [.5, .5, .5], flat_tint=C.get("flat") or [.45, .45, .45], src="aerial" if col else "guess")
    m["walling"] = dict(mat=camp.get("wall"), src="art/campus_buildings.json" if camp.get("wall") else "guess"); m["known"] = {k: camp[k] for k in ("base", "trim", "frame", "windows", "style", "conf") if k in camp} or None; m["fit"] = dict(score=(r.get("fit") or [0]*5)[4] if r.get("src") != "roofer" else r["roofer"][4], src="storeys" if r.get("src") in ("none", "new") or b["id"] in NEW["set"] else r.get("src"), cover=r.get("cover"), n=r.get("n"))
    return m
if __name__ == "__main__":
    core = not (len(sys.argv) > 1 and sys.argv[1] == "valley"); B = {b["id"]: b for b in json.load(open(f"{S}/footprints.json")) if b["core"] == core}; f = f"{S}/models{'' if core else '_valley'}.jsonl"; R = list({r["id"]: r for q in (f+".part", f+".2", f) if os.path.exists(q) for r in map(json.loads, [l for l in open(q) if l.endswith("}\n")])}.values()); os.makedirs(f"{OUT}/core", exist_ok=True)
    with cf.ProcessPoolExecutor(int(os.environ.get("JOBS", 12)), initializer=init) as ex: X = list(ex.map(one, [(r, B[r["id"]]) for r in R if "f" in r and r["id"] in B and r["id"] not in NEW["drop"]]+(added() if core else []), chunksize=16))
    bad = [x for x in X if "error" in x]; X = [x for x in X if "error" not in x]; print(len(X), "models", len(bad), "errors", bad[0]["error"] if bad else ""); name = f"{OUT}/{'core' if core else 'valley'}.jsonl"
    with open(name+".tmp", "w") as o:
        for m in X:
            s = json.dumps(m, separators=(",", ":"), ensure_ascii=False); o.write(s+"\n")
            if core: open(f"{OUT}/core/{m['id']}.json", "w").write(s)
    os.replace(name+".tmp", name)
    if core: json.dump([{k: m[k] for k in ("id", "slug", "hero", "name", "addr", "use", "year", "tile", "origin", "area", "eave", "top", "storeys")} for m in X], open(f"{OUT}/index.json", "w"), ensure_ascii=False)
    print(collections.Counter(m["use"] for m in X)); print("named", sum(1 for m in X if m["slug"]), "hero", sum(m["hero"] for m in X)); print("walls", sum(len(m["walls"]) for m in X), "faces", sum(len(m["roof"]) for m in X), "edges", collections.Counter(e[6] for m in X for e in m["edges"])); print({k: sum(len(m[k]) for m in X) for k in ("dormers", "chimneys", "plant", "porches")}, "MB", os.path.getsize(name)/1e6)
