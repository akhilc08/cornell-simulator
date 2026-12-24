"""gen/props/placements.json: street furniture by evidence. src = lidar (isolated tall thin thing beside a path), osm (mapped node), spacing (regular fill, a guess)."""
import json, os, sys, pathlib, math, numpy as np, rasterio
from scipy import ndimage as ndi
from shapely.geometry import LineString, Polygon, Point
from shapely.strtree import STRtree
from shapely.prepared import prep
from shapely.ops import unary_union
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from frame import PROJ, CORE
import pyproj
T = pyproj.Transformer.from_crs("EPSG:4326", PROJ, always_xy=True)
H = os.path.expanduser("~"); OUT = f"{H}/far-above/web/public/gen/props"; os.makedirs(OUT, exist_ok=True)
E = json.load(open(f"{H}/far-above/data/raw/osm_core.json"))["elements"]
dtm = rasterio.open(f"{H}/data/world/dtm.tif").read(1); dsm = rasterio.open(f"{H}/data/world/dsm.tif").read(1); R = .5; X0, Y0, X1, Y1 = CORE
def z(x, y): return float(dtm[min(max(int((Y1-y)/R), 0), dtm.shape[0]-1), min(max(int((x-X0)/R), 0), dtm.shape[1]-1)])
inside = lambda x, y: X0+5 < x < X1-5 and Y0+5 < y < Y1-5
FOOT = {"footway", "path", "pedestrian", "steps", "cycleway"}; ROAD = {"primary", "secondary", "tertiary", "residential", "unclassified", "service"}
foot, road, bld, nodes = [], [], [], []
for e in E:
    t = e.get("tags", {})
    if e["type"] == "node":
        if t: nodes.append((*T.transform(e["lon"], e["lat"]), t))
    elif e["type"] == "way" and len(e.get("geometry", [])) > 1:
        p = [T.transform(g["lon"], g["lat"]) for g in e["geometry"]]; h = t.get("highway")
        if "building" in t and len(p) > 3: bld.append(Polygon(p).buffer(0))
        elif h in FOOT and t.get("footway") != "crossing" and "bridge" not in t: foot.append(LineString(p))
        elif h in ROAD: road.append((LineString(p), h))
B = prep(unary_union(bld).buffer(.8)); ft, rt = STRtree(foot), STRtree([r for r, _ in road])
def near(tree, geoms, x, y):
    i = tree.nearest(Point(x, y)); g = geoms[i]; s = g.project(Point(x, y)); a, b = g.interpolate(max(s-.5, 0)), g.interpolate(min(s+.5, g.length)); return g.distance(Point(x, y)), math.degrees(math.atan2(b.y-a.y, b.x-a.x))
rg = [r for r, _ in road]
# isolated poles in the height model
n = dsm-dtm; tall = n > 2.2; lab, k = ndi.label(tall, np.ones((3, 3))); sl = ndi.find_objects(lab); size = np.bincount(lab.ravel(), minlength=k+1); L = []
for i, s in enumerate(sl, 1):
    if size[i] > 4: continue
    hh = np.where(lab[s] == i, n[s], 0); h = float(hh.max())
    if not (3.2 <= h <= 11.5): continue
    a, b = np.unravel_index(hh.argmax(), hh.shape); r, c = s[0].start+a, s[1].start+b; w = n[max(r-5, 0):r+6, max(c-5, 0):c+6]
    if (w > 1.6).sum() > 6: continue
    x, y = X0+(c+.5)*R, Y1-(r+.5)*R
    if not inside(x, y) or B.contains(Point(x, y)): continue
    df, yf = near(ft, foot, x, y); dr, yr = near(rt, rg, x, y)
    if h < 5.6 and df < 4.5: L.append(dict(kind="path", x=x, y=y, h=4.3, yaw=yf, src="lidar"))
    elif h >= 5.6 and dr < 9: L.append(dict(kind="street", x=x, y=y, h=round(h, 1), yaw=yr, src="lidar"))
keep = []
for l in L:
    if all((l["x"]-q["x"])**2+(l["y"]-q["y"])**2 > 36 for q in keep): keep.append(l)
L = keep; nl = len(L)
# regular fill on campus footways where nothing was seen: about every 30 m, alternating sides
campus = Polygon([(-420, -560), (900, -560), (1100, 420), (700, 1050), (150, 1050), (-420, 420)]); q = np.array([(l["x"], l["y"]) for l in L])
for g in foot:
    if g.length < 14: continue
    for j, s in enumerate(np.arange(8, g.length, 30)):
        a, b = g.interpolate(s), g.interpolate(min(s+1, g.length)); d = math.atan2(b.y-a.y, b.x-a.x); e = (1 if j % 2 else -1)*2.1; x, y = a.x-math.sin(d)*e, a.y+math.cos(d)*e
        if not campus.contains(Point(x, y)) or B.contains(Point(x, y)) or n[int((Y1-y)/R), int((x-X0)/R)] > 6 or near(rt, rg, x, y)[0] < 3.5: continue
        if len(q) and ((q-(x, y))**2).sum(1).min() < 22**2: continue
        if -50 < x < 176 and -10 < y < 390: continue   # the Arts Quad has no lamps out on its lawns (seen in photographs of 2010, 2019 and 2021): evidence only
        q = np.vstack([q, (x, y)]) if len(q) else np.array([(x, y)]); L.append(dict(kind="path", x=x, y=y, h=4.3, yaw=math.degrees(d), src="spacing"))
# The Arts Quad (22 December 2026): only what a photograph or a shadow shows. Place, how it is known, how well (metres).
#  "2025": photograph of that year, camera solved against measured building corners. "shadow": foot of its shadow in the flights of 2018 and 2023, both agree. The lidar's lone points there were twigs.
QUAD = (-78, -12, 176, 395)
SEEN = [(109.85, 125.1, "2025", 1.0), (108.7, 156.3, "2025", .8), (108.0, 182.9, "2025", 1.0), (106.8, 211.3, "2025", 1.5),              # Goldwin Smith's front walk (IMG_7820-A, 2 May 2025)
        (110.8, 234.6, "shadow", .4), (110.4, 243.4, "shadow", .6), (127.6, 238.8, "shadow", .4), (134.4, 252.4, "shadow", .4), (157.7, 261.2, "shadow", .5), (162.8, 234.3, "shadow", .5),  # between Goldwin Smith and Lincoln
        (104.9, 270.1, "2025", .8),                                                                                                      # Lincoln's south-west porch
        (-10.9, 81.6, "2025", 1.5), (-7.9, 105.0, "2025", .8), (-8.3, 131.7, "2025", 1.0),                                                 # in front of Morrill
        (-41.9, 159.8, "shadow", .4), (-48.5, 189.8, "shadow", .8), (-54.3, 118.0, "shadow", .6), (-47.7, 72.8, "shadow", .6), (-69.6, 200.2, "shadow", .8), (-71.8, 226.2, "shadow", .8), (-67.2, 256.0, "shadow", .8),  # the drive behind the Row
        (166.3, 28.2, "2025", 1.0)]                                                                                                      # Stimson, north-east corner
inq = lambda o: QUAD[0] < o["x"] < QUAD[2] and QUAD[1] < o["y"] < QUAD[3]
L = [l for l in L if not (inq(l) and l["kind"] == "path")]+[dict(kind="path", x=x, y=y, h=4.8, yaw=near(ft, foot, x, y)[1], src=s, acc=a) for x, y, s, a in SEEN]
P = {"lamps": L}
M = {"benches": ("amenity", "bench"), "bikeracks": ("amenity", "bicycle_parking"), "bins": ("amenity", "waste_basket"), "hydrants": ("emergency", "fire_hydrant"), "bluelights": ("emergency", "phone"), "stops": ("highway", "stop"), "signals": ("highway", "traffic_signals"), "busstops": ("highway", "bus_stop"), "boards": ("information", "board"), "flagpoles": ("man_made", "flagpole"), "picnic": ("leisure", "picnic_table"), "postboxes": ("amenity", "post_box")}
for name, (a, b) in M.items():
    P[name] = []
    for x, y, t in nodes:
        if t.get(a) != b or not inside(x, y): continue
        side = name in ("stops", "signals"); d, yaw = near(rt, rg, x, y) if name in ("stops", "signals", "busstops") else near(ft, foot, x, y)
        o = dict(x=x, y=y, yaw=yaw, src="osm")
        if side: o["onroad"] = True   # the node lies on the carriageway: shift it to the kerb
        for f in ("capacity", "name", "shelter", "direction"):
            if f in t: o[f] = t[f]
        P[name].append(o)
for k in ("bikeracks", "busstops"): P[k] = [o for o in P[k] if not inq(o)]   # racks (with bicycles) and the bus shelter of the quad stand in art/sites
for v in P.values():
    for i, o in enumerate(v): o.update(id=i, x=round(o["x"], 2), y=round(o["y"], 2), z=round(z(o["x"], o["y"]), 2), yaw=round(o["yaw"], 1))
json.dump(dict(version=1, frame="campus metres: x east, y north, z ground elevation; yaw degrees anticlockwise from east, along the path or road", **P), open(f"{OUT}/placements.json", "w"), separators=(",", ":"))
print("lidar lamps", nl, {k: len(v) for k, v in P.items()}, "path/street", sum(l["kind"] == "path" for l in L), sum(l["kind"] == "street" for l in L)); near0 = sorted(L, key=lambda l: l["x"]**2+l["y"]**2)[:6]; print([(l["x"], l["y"], l["src"]) for l in near0])
