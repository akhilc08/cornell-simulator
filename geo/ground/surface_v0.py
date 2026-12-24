"""First, rough surface map straight from OpenStreetMap with default widths, so other tracks can start. Replaced by surface.py."""
import os, sys, numpy as np, rasterio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from osm import *; from classes import ID
from rasterio.features import rasterize
from rasterio.transform import from_origin
from scipy import ndimage as ndi
R = 0.25; x0, y0, x1, y1 = CORE; H, W = int((y1-y0)/R), int((x1-x0)/R); TF = from_origin(x0, y1, R, R); O = os.path.expanduser("~/data/world/ground"); os.makedirs(O, exist_ok=True)
ways, _ = load(); S = np.zeros((H, W), np.uint8)
def put(gs, c):
    gs = [g for g in gs if g is not None and not g.is_empty]
    if gs: rasterize([(g, ID[c]) for g in gs], out=S, transform=TF)
def rd(n): return rasterio.open(os.path.expanduser(f"~/data/world/{n}.tif")).read(1)
dtm, dsm = rd("dtm"), rd("dsm"); nd = dsm-dtm; can = ndi.uniform_filter((nd > 4).astype(np.float32), 21); gy, gx = np.gradient(ndi.gaussian_filter(dtm, 1.5), 0.5); sl = np.hypot(gx, gy)
up = lambda a: np.repeat(np.repeat(a, 2, 0), 2, 1)
S[:] = ID["lawn"]; S[up(can > 0.72)] = ID["woodland"]; S[up((sl > 0.45) & (can <= 0.72))] = ID["rough"]; S[up(sl > 1.1)] = ID["rock"]
P = lambda f: [w.poly for w in ways if w.poly is not None and f(w)]
put(P(lambda w: w.get("landuse") in ("meadow",)), "meadow"); put(P(lambda w: w.get("landuse") in ("farmland", "orchard")), "crop")
put(P(lambda w: w.get("golf") in ("green", "tee")), "green"); put(P(lambda w: w.get("natural") == "sand"), "sand"); put(P(lambda w: w.get("natural") == "water"), "water")
SU = {"asphalt": "asphaltpath", "concrete": "concrete", "concrete:plates": "concrete", "concrete:lanes": "concrete", "paving_stones": "paver", "bricks": "brick", "gravel": "gravel", "fine_gravel": "gravel", "pebblestone": "gravel", "compacted": "gravel", "dirt": "dirt", "ground": "dirt", "earth": "dirt", "unpaved": "gravel", "wood": "deck", "sett": "bluestone", "paved": "concrete", "woodchips": "bed", "grass": "rough", "sand": "sand"}
put(P(lambda w: w.get("amenity") == "parking" and w.get("parking") not in ("multi-storey", "underground")), "parking")
RW = {"motorway": 11, "trunk": 11, "primary": 10, "secondary": 9, "tertiary": 8.5, "unclassified": 7.5, "residential": 7.5, "tertiary_link": 5, "motorway_link": 5, "track": 3}
ok = lambda w: w.get("tunnel") not in ("yes", "building_passage", "culvert") and w.get("bridge") != "yes"
for w in ways:
    h = w.get("highway")
    if w.poly is None and h in RW and ok(w): pass
put([w.line.buffer(RW[w.get("highway")]/2, cap_style="round") for w in ways if w.get("highway") in RW and ok(w)], "road")
put([w.line.buffer({"parking_aisle": 3, "driveway": 1.7, "alley": 2}.get(w.get("service"), 2.6)) for w in ways if w.get("highway") == "service" and w.poly is None and ok(w)], "road")
for w in ways:
    if w.get("highway") in ("footway", "path", "cycleway", "pedestrian") and ok(w) and w.get("footway") != "crossing":
        c = SU.get(w.get("surface"), "concrete" if w.get("footway") == "sidewalk" else "asphaltpath"); put([w.poly if w.poly is not None else w.line.buffer(float(w.get("width", 0) or 0)/2 or (2.4 if w.get("highway") == "pedestrian" else 0.9 if w.get("footway") == "sidewalk" else 1.2), cap_style="round")], c)
put(P(lambda w: w.get("leisure") == "pitch" and w.get("sport") in ("tennis", "basketball")), "court"); put(P(lambda w: w.get("leisure") == "pitch" and w.get("surface") == "artificial_turf"), "turf"); put(P(lambda w: w.get("leisure") == "track"), "track")
put([w.line.buffer(1.2, cap_style="flat") for w in ways if w.get("highway") == "steps"], "steps")
put(P(lambda w: w.get("building") and w.get("building") not in ("roof",)), "building")
with rasterio.open(O+"/surface.tif", "w", driver="GTiff", width=W, height=H, count=1, dtype="uint8", crs=PROJ, transform=TF, compress="deflate", tiled=True) as o: o.write(S, 1)
z = np.where(sl > 0.8, dtm, ndi.gaussian_filter(dtm, 1.0)).astype(np.float32)
with rasterio.open(O+"/terrain.tif", "w", driver="GTiff", width=dtm.shape[1], height=dtm.shape[0], count=1, dtype="float32", crs=PROJ, transform=from_origin(x0, y1, .5, .5), compress="deflate", predictor=3, tiled=True) as o: o.write(z, 1)
print({n: round(float((S == i).mean())*100, 1) for n, i in ID.items() if (S == i).any()})
