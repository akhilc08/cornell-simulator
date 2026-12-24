"""Street lamps for the night view: every street of the town that has houses on it, and the big car parks.   $GEO geo/buildings/town_lamps.py
Positions follow the OSM streets at the usual spacing (a guess, not a survey), left out where gen/props/placements.json already has a lamp.
-> web/public/gen/town/lamps.bin  float32 x 6 per lamp: x, ground elevation, z (scene axes), height, kind (0 LED, 1 sodium, 2 car park, 3 no pool: a lamp of the core seen from afar), direction of the street"""
import os, sys, json, math, numpy as np, rasterio
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from frame import CORE
from footprints import ring
from shapely.geometry import LineString, Polygon, Point
from scipy.spatial import cKDTree
PRJ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."); GEN = f"{PRJ}/web/public/gen"; rng = np.random.default_rng(7)
F = json.load(open(os.path.expanduser("~/scratch/buildings/footprints.json"))); C = np.array([b["c"] for b in F]); T = cKDTree(C); near = lambda x, y, r=130: len(T.query_ball_point([x, y], r))
class Dem:
    def __init__(s, p): s.r = rasterio.open(p); s.a = s.r.read(1); s.t = s.r.transform
    def __call__(s, x, y): i = int((x-s.t.c)/s.t.a); j = int((y-s.t.f)/s.t.e); return float(s.a[j, i]) if 0 <= j < s.a.shape[0] and 0 <= i < s.a.shape[1] else math.nan
D = [Dem(os.path.expanduser(p)) for p in ("~/data/world/ground/terrain.tif", "~/data/valley/ground_L0.tif", "~/data/valley/ground_L1.tif")]
def z(x, y):
    for k, d in enumerate(D):
        if k == 0 and not (CORE[0] < x < CORE[2] and CORE[1] < y < CORE[3]): continue
        v = d(x, y)
        if math.isfinite(v) and v > 50: return v
    return math.nan
have = [(l["x"], l["y"]) for l in json.load(open(f"{GEN}/props/placements.json"))["lamps"]]; grid = {}
def free(x, y, r):
    i, j = int(x//40), int(y//40)
    return all(math.hypot(x-a, y-b) > r for di in (-1, 0, 1) for dj in (-1, 0, 1) for a, b in grid.get((i+di, j+dj), []))
def add(x, y): grid.setdefault((int(x//40), int(y//40)), []).append((x, y))
for p in have: add(*p)
out = []; seen = set()
for n in ("osm_core", "osm_wide"):
    for e in json.load(open(f"{PRJ}/data/raw/{n}.json"))["elements"]:
        t = e.get("tags", {})
        if e["type"] != "way" or not e.get("geometry") or e["id"] in seen: continue
        h = t.get("highway")
        if h in ("primary", "secondary", "tertiary", "residential", "unclassified", "trunk", "living_street", "primary_link", "secondary_link", "tertiary_link", "trunk_link"):
            seen.add(e["id"]); L = LineString(ring(e["geometry"])); s = rng.uniform(4, 20); k = 0
            while s < L.length:
                p = L.interpolate(s); q = L.interpolate(min(L.length, s+1)); d = near(p.x, p.y); a = math.atan2(q.y-p.y, q.x-p.x); city = -3300 < p.x < 900 and -3300 < p.y < 1900; step = (38 if d >= 12 else 62 if d >= 6 else 0) if city else (150 if d >= 9 else 260 if d >= 5 else 0)
                if h.startswith("trunk") and d >= 3: step = step or 70
                if not step: s += 45; continue
                sd = 1 if k % 2 or d < 12 else -1; w = 5.2 if h in ("residential", "unclassified", "living_street") else 7.; x, y = p.x-math.sin(a)*w*sd, p.y+math.cos(a)*w*sd
                if free(x, y, 24):
                    v = z(x, y)
                    if math.isfinite(v): add(x, y); out.append((x, v, -y, rng.normal(8.6, .5), 1 if rng.random() < .16 else 0, a+(math.pi if sd > 0 else 0)))
                k += 1; s += step*rng.uniform(.85, 1.15)
        elif t.get("amenity") == "parking" and len(e["geometry"]) > 3 and t.get("parking") not in ("underground", "multi-storey"):
            seen.add(e["id"]); P = Polygon(ring(e["geometry"])).buffer(0)
            if P.area < 900: continue
            x0, y0, x1, y1 = P.bounds; r = P.minimum_rotated_rectangle.exterior.coords; a = math.atan2(r[1][1]-r[0][1], r[1][0]-r[0][0]); g = 29.; c = P.centroid; R = max(x1-x0, y1-y0)
            for i in np.arange(-R, R, g):
                for j in np.arange(-R, R, g):
                    x, y = c.x+i*math.cos(a)-j*math.sin(a), c.y+i*math.sin(a)+j*math.cos(a)
                    if P.contains(Point(x, y)) and free(x, y, 22):
                        v = z(x, y)
                        if math.isfinite(v): add(x, y); out.append((x, v, -y, 11., 2, a))
A = np.array(out, "<f4"); r = np.hypot(A[:, 0], A[:, 2]); A[:, 1] -= np.where((A[:, 0] > CORE[0]) & (A[:, 0] < CORE[2]) & (-A[:, 2] > CORE[1]) & (-A[:, 2] < CORE[3]), 0, r*r/14.9e6); os.makedirs(f"{GEN}/town", exist_ok=True); A.tofile(f"{GEN}/town/lamps.bin"); print(len(A), "lamps", np.bincount(A[:, 4].astype(int)), "in core", int(((A[:, 0] > CORE[0]) & (A[:, 0] < CORE[2]) & (-A[:, 2] > CORE[1]) & (-A[:, 2] < CORE[3])).sum()))
