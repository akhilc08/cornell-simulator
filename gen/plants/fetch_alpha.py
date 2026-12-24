"""Alpha and translucency maps of the Poly Haven plants, which their glTF files leave out. $GEO gen/plants/fetch_alpha.py"""
import json, os, urllib.request, glob
O = os.path.expanduser("~/scratch/grass/ph"); UA = {"User-Agent": "asset-fetch/1.0"}
for d in sorted(glob.glob(O+"/*/")):
    a = os.path.basename(d[:-1])
    if a == "prev": continue
    j = json.loads(urllib.request.urlopen(urllib.request.Request(f"https://api.polyhaven.com/files/{a}", headers=UA), timeout=60).read()); maps = [k for k in j if k.lower() not in ("blend", "gltf", "fbx", "usd", "max", "mtlx")]
    got = []
    for k in maps:
        if any(w in k.lower() for w in ("alpha", "transl", "opac", "mask", "sss")):
            f = j[k].get("2k") or j[k][sorted(j[k])[0]]; e = f.get("jpg") or f.get("png"); p = f"{d}{a}_{k.lower()}.{'jpg' if 'jpg' in f else 'png'}"
            if not os.path.exists(p): open(p, "wb").write(urllib.request.urlopen(urllib.request.Request(e["url"], headers=UA), timeout=120).read())
            got.append(os.path.basename(p))
    print(a, maps, "->", got, flush=True)
