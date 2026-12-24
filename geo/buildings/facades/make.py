"""All automatic buildings of CORE -> web/public/gen/buildings/{index.json, t_<i>_<j>.bin}.   $GEO geo/buildings/facades/make.py [--only id,id] [--procs 12]
Reads the town job's clean models (~/data/buildings/core.jsonl) and the drawn ground."""
import os, sys, json, math, time, traceback, collections, zlib, numpy as np, concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "../..")]
from frame import CORE
import shell, write, dress
S = os.path.expanduser("~/scratch/buildings"); OUT = os.path.join(ROOT, "web/public/gen/buildings"); TILE = 250
_G = {}
def ground(x, y):
    """the ground as drawn, bilinear"""
    if not _G:
        import rasterio
        p = os.path.expanduser("~/data/world/ground/terrain.tif"); p = p if os.path.exists(p) else os.path.expanduser("~/data/world/dtm.tif")
        with rasterio.open(p) as s: _G["D"] = s.read(1); t = s.transform; _G["t"] = (t.c, t.f, t.a)
    D = _G["D"]; x0, y1, r = _G["t"]; u = np.clip((np.asarray(x, float)-x0)/r-.5, 0, D.shape[1]-1.001); v = np.clip((y1-np.asarray(y, float))/r-.5, 0, D.shape[0]-1.001); i = u.astype(int); j = v.astype(int); a = u-i; b = v-j
    return (D[j, i]*(1-a)+D[j, i+1]*a)*(1-b)+(D[j+1, i]*(1-a)+D[j+1, i+1]*a)*b

def one(b):
    try:
        d = dress.building(b, ground)
        if d is None: return None
        i, j = int((d["wx"]-CORE[0])//TILE), int((d["wy"]-CORE[1])//TILE); d["x"] = d["wx"]-CORE[0]-i*TILE; d["y"] = d["wy"]-CORE[1]-j*TILE
        return (i, j), write.building(d), dict(id=b["id"], name=b["name"], slug=b.get("slug") or "", kind=d["kind"], c=[round(d["wx"], 1), round(d["wy"], 1)], z=round(d["z"], 1), h=round(d["h"], 1), n=len(d["elements"]))
    except Exception: return ("err", b["id"], traceback.format_exc()[-700:])

if __name__ == "__main__":
    t0 = time.time(); A = sys.argv[1:]; only = set(A[A.index("--only")+1].split(",")) if "--only" in A else None; n = int(A[A.index("--procs")+1]) if "--procs" in A else 12
    J = [m for m in dress.load() if not only or m["id"] in only]; J.sort(key=lambda a: -a["area"]); dress.setup(J)
    if n > 1:
        with cf.ProcessPoolExecutor(n) as ex: Q = list(ex.map(one, J, chunksize=6))
    else: Q = [one(j) for j in J]
    T = {}; meta = []; err = [q for q in Q if q and q[0] == "err"]
    for q in Q:
        if not q or q[0] == "err": continue
        T.setdefault(q[0], []).append(q[1]); meta.append(q[2])
    print(len(meta), "buildings,", len(err), "errors", err[0][1:] if err else "", collections.Counter(m["kind"] for m in meta))
    if only: sys.exit()
    os.makedirs(OUT, exist_ok=True); size = 0; idx = []
    for (i, j), rec in sorted(T.items()): z = write.tile(rec); size += len(z); open(f"{OUT}/t_{i}_{j}.bin", "wb").write(z); idx.append([i, j, len(rec), len(z)])
    named = [m for m in meta if m["name"]]
    json.dump(dict(version=1, tile=TILE, origin=CORE[:2], built=int(time.time()), tiles=idx, signs=dress.masonry.signtable()["rects"], named=[[m["id"], m["slug"], m["name"], *m["c"], m["z"], m["h"]] for m in named]), open(f"{OUT}/index.json", "w"), separators=(",", ":"))
    json.dump(meta, open(f"{S}/facades_meta.json", "w")); print(f"{len(T)} tiles, {size/1e6:.2f} MB, {sum(m['n'] for m in meta)} elements, {time.time()-t0:.0f} s")
