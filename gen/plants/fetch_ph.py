"""Fetch CC0 plant scans from Poly Haven as glTF. Runs on the forge: $GEO gen/plants/fetch_ph.py [res]. Goes to ~/scratch/grass/ph/<name>/"""
import json, os, sys, urllib.request, concurrent.futures as cf
RES = sys.argv[1] if len(sys.argv) > 1 else "2k"; OUT = os.path.expanduser("~/scratch/grass/ph"); UA = {"User-Agent": "asset-fetch/1.0"}
A = "fern_02 dandelion_01 periwinkle_plant celandine_01 nettle_plant shrub_01 shrub_03 shrub_04 weed_plant_02 shrub_sorrel_01 dry_branches_medium_01 dead_tree_trunk dead_tree_trunk_02 moss_01 fir_sapling grass_medium_01 grass_medium_02 grass_bermuda_01".split()
def get(u, f):
    if os.path.exists(f) and os.path.getsize(f) > 0: return os.path.getsize(f)
    os.makedirs(os.path.dirname(f), exist_ok=True); b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read(); open(f, "wb").write(b); return len(b)
def one(a):
    d = json.loads(urllib.request.urlopen(urllib.request.Request(f"https://api.polyhaven.com/files/{a}", headers=UA), timeout=60).read())
    g = d["gltf"][RES]["gltf"]; n = get(g["url"], f"{OUT}/{a}/{a}.gltf")
    for p, q in g["include"].items():
        assert ".." not in p and not p.startswith("/"); n += get(q["url"], f"{OUT}/{a}/{p}")
    return a, n
with cf.ThreadPoolExecutor(6) as ex:
    for f in cf.as_completed([ex.submit(one, a) for a in A]):
        try: print(*f.result(), flush=True)
        except Exception as e: print("FAILED", e, flush=True)
