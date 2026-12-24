"""Hand the classified survey to 3DGI roofer (github.com/3DBAG/roofer, GPL-3, used as a tool only) and read back LoD 2.2 solids.
  $GEO geo/buildings/run_roofer.py [version]  -> ~/scratch/buildings/roofer.json {id: {surf: [[type, [ring, ...]], ...], rmse, planes, type, ground, density, nodata}}"""
import os, sys, json, glob, subprocess, shutil, numpy as np, laspy
import geopandas as gpd
from shapely.geometry import Polygon
from points import Points, OUT, X0, Y0, W, H
S = os.path.expanduser("~/scratch/buildings"); V = sys.argv[1] if len(sys.argv) > 1 else "1.1.0-beta.2"
B = [b for b in json.load(open(f"{S}/footprints.json")) if b["core"]]
G = gpd.GeoDataFrame([dict(bid=b["id"], geometry=Polygon(b["poly"][0], b["poly"][1:])) for b in B], crs="EPSG:32618")   # any metric CRS: coordinates stay local
G.to_file(f"{S}/fp.gpkg", driver="GPKG")
import rasterio.features, rasterio.transform as rt
tf = rt.from_origin(X0, Y0 + H, 1, 1); near = rasterio.features.rasterize([(g.buffer(4), 1) for g in G.geometry], (H, W), transform=tf, dtype="u1")[::-1]; ins = rasterio.features.rasterize([(g.buffer(1.0), 1) for g in G.geometry], (H, W), transform=tf, dtype="u1", all_touched=True)[::-1]
P = Points(); cnt = np.diff(P.start); cell = np.repeat(np.arange(W * H), cnt); hag = np.load(f"{OUT}/hag.npy", mmap_mode="r"); ro = np.load(f"{OUT}/rough.npy", mmap_mode="r")
k = np.flatnonzero(near.ravel()[cell]); X = np.asarray(P.xyz[k]); A = np.asarray(P.att[k]); h = hag[k]; r = ro[k]; i = ins.ravel()[cell[k]] > 0
cls = np.where(A[:, 0] == 2, 2, 1); last = A[:, 1] == A[:, 2]; cls[i & (h > 1.8) & (A[:, 0] != 2) & last & (r < 22)] = 6
q = laspy.LasHeader(point_format=6, version="1.4"); q.scales = [.001] * 3; q.offsets = [0, 0, 0]; L = laspy.LasData(q); L.x, L.y, L.z = X[:, 0].astype("f8"), X[:, 1].astype("f8"), X[:, 2].astype("f8"); L.classification = cls.astype("u1"); L.return_number = np.minimum(A[:, 1], 15).astype("u1"); L.number_of_returns = np.minimum(A[:, 2], 15).astype("u1"); L.write(f"{S}/bld.laz")
print("points", len(k), "building", (cls == 6).sum(), "ground", (cls == 2).sum(), flush=True)
out = f"{S}/rf_{V}"; shutil.rmtree(out, ignore_errors=True)
cmd = [f"{S}/roofer/{V}/bin/roofer", "-j", "12", "--id-attribute", "bid", "--srs", "EPSG:32618", "--no-simplify", "--plane-detect-epsilon", "0.22", "--plane-detect-min-points", "10", "--plane-detect-k", "12", "--complexity-factor", "0.8", "--min-building-density", "0.3", "--no-clip-terrain", "--cj-translate", "0", "0", "0", f"{S}/bld.laz", f"{S}/fp.gpkg", out]
print(" ".join(cmd)); r = subprocess.run(cmd, capture_output=True, text=True); print(r.stdout[-1500:], r.stderr[-1500:])
R = {}; meta = None
for f in glob.glob(f"{out}/**/*.jsonl", recursive=True):
    for line in open(f):
        d = json.loads(line)
        if d["type"] == "CityJSON": meta = d["transform"]; continue
        tr = d.get("transform", meta); v = np.array(d["vertices"], float).reshape(-1, 3) * tr["scale"] + tr["translate"]
        for oid, o in d["CityObjects"].items():
            if o["type"] == "Building": a = o["attributes"]; root = oid; R.setdefault(oid, {"surf": []}).update({k[3:] if k.startswith("rf_") else k: a[k] for k in a})
        for oid, o in d["CityObjects"].items():
            for g in o.get("geometry", []):
                if g["lod"] != "2.2": continue
                sem = g["semantics"]
                for shell, vals in zip(g["boundaries"], sem["values"]):
                    for face, s in zip(shell, vals): R[root]["surf"].append([sem["surfaces"][s]["type"], [[[round(float(c), 3) for c in v[i]] for i in ring] for ring in face]])
json.dump(R, open(f"{S}/roofer.json", "w"))
e = np.array([b.get("rmse_lod22") or np.nan for b in R.values()], float); print(len(R), "buildings", sum(1 for b in R.values() if b["surf"]), "with solids; rmse median", np.nanmedian(e), "p90", np.nanpercentile(e, 90))
import collections; print(collections.Counter(b.get("roof_type") for b in R.values())); print(collections.Counter(b.get("extrusion_mode") for b in R.values()))
