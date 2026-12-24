"""Turns the cars found in the aerials (detect.py) into parked cars: which are parked, which way they face, what they are, what paint.
  $VPY -I geo/vehicles/place.py        reads ~/scratch/vehicles/det/*.json, OSM, the ground class map and the lidar height maps
writes  web/public/gen/vehicles/parked.json   (what the app loads)
        ~/data/world/vehicles/{2012,2015,2018,2023}.json   every find per flight, for anyone who wants cars out of an aerial or needs the bay lines."""
import sys, os, json, math, numpy as np, rasterio
from collections import defaultdict, Counter
H = os.path.expanduser("~"); ROOT = H + "/far-above"; sys.path.insert(0, ROOT + "/geo")
from pyproj import Transformer
from scipy.spatial import cKDTree
LAT0, LON0 = 42.44757626, -76.48505048
PROJ = f"+proj=tmerc +lat_0={LAT0} +lon_0={LON0} +k=1 +x_0=0 +y_0=0 +ellps=GRS80 +units=m +no_defs"
T = Transformer.from_crs("EPSG:4326", PROJ, always_xy=True); rng = np.random.default_rng(1865)
DET = H + "/scratch/vehicles/det/"; OUT = ROOT + "/web/public/gen/vehicles/"; PUB = H + "/data/world/vehicles/"; os.makedirs(OUT, exist_ok=True); os.makedirs(PUB, exist_ok=True)
class R:
    def __init__(s, p, band=1): s.d = rasterio.open(p); s.a = s.d.read(band); s.t = s.d.transform; s.h, s.w = s.a.shape
    def __call__(s, x, y, fill=0):
        c = ((np.asarray(x) - s.t.c) / s.t.a).astype(int); r = ((s.t.f - np.asarray(y)) / -s.t.e).astype(int); ok = (c >= 0) & (r >= 0) & (c < s.w) & (r < s.h)
        o = np.full(np.shape(c), fill, float); o[ok] = s.a[r[ok], c[ok]]; return o
surf = R(H + "/data/world/ground/surface.tif"); dtm = R(H + "/data/world/dtm.tif"); dsm = R(H + "/data/world/dsm.tif"); ter = R(H + "/data/world/ground/terrain.tif")
E = json.load(open(ROOT + "/data/raw/osm_core.json"))["elements"]
DRIVE = {"motorway", "motorway_link", "trunk", "primary", "secondary", "tertiary", "tertiary_link", "residential", "unclassified", "service", "living_street"}
ways, lots, garages, spaces = [], [], [], []
from shapely.geometry import Polygon, Point, LineString
from shapely.prepared import prep
for e in E:
    t = e.get("tags", {})
    if e["type"] != "way" or "geometry" not in e: continue
    g = np.array([T.transform(p["lon"], p["lat"]) for p in e["geometry"]])
    if t.get("highway") in DRIVE and t.get("area") != "yes": ways.append((g, t, e["id"], e.get("nodes")))
    if t.get("amenity") == "parking" and len(g) > 3:
        (garages if t.get("parking") == "multi-storey" else lots).append(Polygon(g).buffer(0))
    if t.get("building") in ("garage", "parking", "garages") and len(g) > 3 and Polygon(g).area > 900: garages.append(Polygon(g).buffer(0))
# centre lines as points every metre: position, direction, what kind of way
P, D, K = [], [], []
for i, (g, t, _, _) in enumerate(ways):
    for a, b in zip(g[:-1], g[1:]):
        L = np.linalg.norm(b - a); n = max(1, int(L)); u = (b - a) / max(L, 1e-6)
        for s in (np.arange(n) + 0.5) / n: P.append(a + (b - a) * s); D.append(u); K.append(i)
P = np.array(P); D = np.array(D); K = np.array(K); tree = cKDTree(P)
street = np.array([ways[k][1]["highway"] != "service" for k in K]); ts = cKDTree(P[street]); Ps, Ds, Ks = P[street], D[street], K[street]
ta = cKDTree(P[~street]); Pa, Da, Ka = P[~street], D[~street], K[~street]
lot_u = [prep(p) for p in lots]; gar_u = [prep(p) for p in garages]
def boxpts(d, nx=7, ny=3, g=1.0):
    a = math.radians(d["yaw"]); u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]])
    return np.array([[d["x"], d["y"]] + u * s * d["l"] / 2 * g + v * q * d["w"] / 2 * g for s in np.linspace(-1, 1, nx) for q in np.linspace(-1, 1, ny)])
def clean(year):
    if year != "2023" and os.path.exists(PUB + year + ".json") and os.path.getmtime(PUB + year + ".json") > os.path.getmtime(DET + year + ".json"): return json.load(open(PUB + year + ".json"))
    D0 = json.load(open(DET + year + ".json")); keep = []
    for d in D0:
        if d["s"] < 0.25 or not (3.0 < d["l"] < 20 and 1.3 < d["w"] < 3.6): continue
        q = boxpts(d); c = surf(q[:, 0], q[:, 1]); h = dsm(q[:, 0], q[:, 1]) - dtm(q[:, 0], q[:, 1]); pt = Point(d["x"], d["y"]); ing = any(g.contains(pt) for g in gar_u)
        paved = np.isin(c, (8, 9, 10, 11, 12, 13, 14, 15, 27)).mean(); onb = (c == 23).mean()
        inlot = any(g.contains(pt) for g in lot_u); near = tree.query([d["x"], d["y"]])[0]
        d["paved"], d["bld"], d["lot"], d["gar"], d["near"], d["h"] = round(float(paved), 2), round(float(onb), 2), inlot, ing, round(float(near), 1), round(float(np.median(h)), 1)
        ok = (paved > 0.6 and onb < 0.25) or (inlot and onb < 0.3) or (near < 9 and onb < 0.2 and d["s"] > 0.4) or (d["s"] > 0.6 and onb < 0.1)
        if ing: ok = d["s"] > 0.35
        if onb > 0.5 and not ing: ok = False
        if ok: keep.append(d)
    json.dump(keep, open(PUB + year + ".json", "w")); print(year, len(D0), "->", len(keep)); return keep
Y = {y: clean(y) for y in ("2023", "2018", "2015", "2012") if os.path.exists(DET + y + ".json")}
def side(d):
    """parked or driving, and which way it points"""
    c = np.array([d["x"], d["y"]]); a = math.radians(d["yaw"]); u = np.array([math.cos(a), math.sin(a)])
    r, i = ts.query(c); par = abs(u @ Ds[i]); t = ways[Ks[i]][1]; off = float((c - Ps[i]) @ np.array([-Ds[i][1], Ds[i][0]]))
    if r < 11 and par > 0.94 and not d["lot"]:
        fwd = Ds[i] if (off < 0 or t.get("oneway") == "yes") else -Ds[i]                      # right-hand traffic: a car right of the centre line points along it
        lim = 2.3 if t["highway"] in ("residential", "unclassified", "living_street") else 2.75
        return ("drive" if abs(off) < lim else "kerb"), (u if u @ fwd > 0 else -u), abs(off)
    if r < 7 and not d["lot"]: return "drive", u, abs(off)                                        # turning, crossing
    r2, j = ta.query(c)
    if r2 < 1.5 and abs(u @ Da[j]) > 0.9 and ways[Ka[j]][1].get("service") != "parking_aisle" and not d["lot"]: return "drive", u, r2
    if r2 < 14:                                                                                    # nose away from the aisle, mostly
        s = np.sign((c - Pa[j]) @ u); s = s if s else 1.0; back = rng.random() < (0.13 if abs(u @ Da[j]) < 0.8 else 0.4)
        return "bay", u * s * (-1 if back else 1), r2
    return "bay", u * (1 if rng.random() < .5 else -1), r2
cars = []
for d in Y["2023"]:
    k, u, off = side(d)
    if k == "drive" or d["gar"]: d["k"] = "gar" if d["gar"] else k; (cars.append((d, u)) if d["gar"] else None); continue
    d["k"] = k; cars.append((d, u))
print(Counter(d["k"] for d, _ in cars), "driving", sum(1 for d in Y["2023"] if side(d)[0] == "drive"))
# straighten: a row of cars shares its direction. Weighted mean of the neighbours' angle (modulo 180), then a degree or so of human error
XY = np.array([[d["x"], d["y"]] for d, _ in cars]); t = cKDTree(XY); ang = np.array([math.atan2(u[1], u[0]) for _, u in cars]); new = ang.copy()
for i, nb in enumerate(t.query_ball_point(XY, 9.0)):
    w = np.array([cars[j][0]["s"] * math.exp(-np.sum((XY[j] - XY[i]) ** 2) / 32) for j in nb]); q = np.exp(2j * (ang[nb] - ang[i])); m = np.abs(np.angle(q)) / 2 < math.radians(11)
    if m.sum() > 1: new[i] = ang[i] + np.angle((w[m] * q[m]).sum()) / 2
ang = new + np.radians(np.clip(rng.normal(0, 0.9, len(new)), -2.6, 2.6))
# paint: colours along the car's middle strip, haze taken out, judged by where the car stands among all others of the same flight
import cv2
from rasterio.windows import from_bounds
im = rasterio.open(H + "/data/ortho/2023.tif"); BLACK = np.array([42., 54., 70.])                  # what a black car measures: air light
def strip(d):
    a = math.radians(d["yaw"]); u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]]); c = np.array([d["x"], d["y"]]); q = 5.0
    w = im.read([1, 2, 3], window=from_bounds(c[0] - q, c[1] - q, c[0] + q, c[1] + q, im.transform), boundless=True, fill_value=0).transpose(1, 2, 0).astype(np.float32); k = w.shape[0] / (2 * q)
    def at(s, t): p = c[None] + np.outer(s, u) + np.outer(t, v); return cv2.remap(np.ascontiguousarray(w), ((p[:, 0] - c[0] + q) * k - .5).astype(np.float32)[:, None], ((q - (p[:, 1] - c[1])) * k - .5).astype(np.float32)[:, None], cv2.INTER_LINEAR).reshape(-1, 3)
    S, Q = [z.ravel() for z in np.meshgrid(np.linspace(-.44, .44, 26) * d["l"], np.linspace(-.27, .27, 7) * d["w"])]; body = at(S, Q); g = body.mean(1)
    S, Q = [z.ravel() for z in np.meshgrid(np.linspace(-.5, .5, 14) * d["l"], [-.8 * d["w"], .8 * d["w"]])]; S2, Q2 = [z.ravel() for z in np.meshgrid([-.5 * d["l"] - .8, .5 * d["l"] + .8], np.linspace(-.4, .4, 5) * d["w"])]
    ring = at(np.r_[S, S2], np.r_[Q, Q2]).mean(1); top = body[g >= np.percentile(g, 50)]
    return (np.median(top, 0) - BLACK) * 200 / (250 - BLACK), np.percentile(g, 70), np.percentile(ring, 60)
cf = H + "/scratch/vehicles/strips.npz"
if os.path.exists(cf) and len(np.load(cf)["lum"]) == len(cars) and "--fresh" not in sys.argv: z = np.load(cf); col, lum, ring = z["col"], z["lum"], z["ring"]
else: A = [strip(d) for d, _ in cars]; col = np.array([q[0] for q in A]); lum = np.array([q[1] for q in A]); ring = np.array([q[2] for q in A]); np.savez(cf, col=col, lum=lum, ring=ring)
col = np.maximum(col, 4); shade = ring < 88
mx, mn = col.max(1), col.min(1); sat = (mx - mn) / np.maximum(mx, 26); rank = np.zeros(len(lum)); ok = ~shade; rank[ok] = np.argsort(np.argsort(lum[ok])) / max(1, ok.sum())
def paint(i):
    r, g, b = col[i]
    if not shade[i]:
        if r > 1.28 * g and r > 1.16 * b and r > 13: return "red" if g < 1.5 * b else "orange"
        if b > 1.35 * r and b > 1.12 * g and b > 34 and sat[i] > .3: return "blue"
        if g > 1.18 * r and g > 1.12 * b and g > 30: return "green"
        if r > 1.27 * b and g > 1.12 * b and 118 < lum[i] < 215: return "beige"
    q = rank[i] if not shade[i] else rng.random()
    if q > .72: return "white"
    if q > .585: return "silver"
    if q > .37: return "grey"
    return rng.choice(["black", "grey", "blue", "red", "green"], p=[.66, .19, .09, .04, .02])
names = ["white", "silver", "grey", "black", "red", "blue", "green", "beige", "orange"]; out = []; cnt = Counter()
for i, (d, u) in enumerate(cars):
    p = str(paint(i)); cnt[p] += 1; L, W = d["l"], d["w"]
    size = "bus" if L > 8.6 else "truck" if (L > 6.6 or W > 2.75) else "long" if L > 5.25 else "small" if L < 4.15 else "car"
    z = ter(d["x"], d["y"]); z = z if z else dtm(d["x"], d["y"])
    if d["k"] == "gar": q = boxpts(d, g=.6); z = float(np.median(dsm(q[:, 0], q[:, 1]))) - 1.5
    out.append([round(d["x"], 2), round(d["y"], 2), round(float(z), 2), round(math.degrees(ang[i]) % 360, 1), names.index(p), ["car", "small", "long", "truck", "bus"].index(size), {"bay": 0, "kerb": 1, "gar": 2}[d["k"]], round(L, 1)])
# nobody parks inside another car
keep = []; g = defaultdict(list); order = sorted(range(len(out)), key=lambda i: -cars[i][0]["s"])
for i in order:
    x, y, a = out[i][0], out[i][1], math.radians(out[i][3]); u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]]); k = (int(x // 8), int(y // 8)); bad = False
    for q in (j for a0 in (-1, 0, 1) for b0 in (-1, 0, 1) for j in g[(k[0] + a0, k[1] + b0)]):
        e = np.array([out[q][0] - x, out[q][1] - y])
        if abs(e @ u) < 3.6 and abs(e @ v) < 1.75: bad = True; break
    if not bad: g[k].append(i); keep.append(i)
out = [out[i] for i in sorted(keep)]
json.dump({"version": 1, "source": "NYS orthoimagery, spring 2023", "paints": names, "sizes": ["car", "small", "long", "truck", "bus"], "where": ["bay", "kerb", "garage"], "fields": ["x", "y", "z", "yaw", "paint", "size", "where", "length"], "cars": out}, open(OUT + "parked.json", "w"), separators=(",", ":"))
print(len(out), "parked", cnt, Counter(o[5] for o in out), os.path.getsize(OUT + "parked.json") // 1024, "KB")
