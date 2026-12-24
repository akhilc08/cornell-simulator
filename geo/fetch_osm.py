"""Fetch OpenStreetMap data for the campus core and the surrounding valley (ODbL)."""
import json, sys, time, urllib.parse, urllib.request, pathlib
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
HOSTS = ["https://overpass.private.coffee/api/interpreter", "https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]
CORE = "42.4340,-76.5010,42.4640,-76.4560"
WIDE = "42.3700,-76.5900,42.5300,-76.4000"
Q = {
 "osm_core": f"[out:json][timeout:90];(nwr({CORE}););out body geom qt;",
 "osm_wide": f"""[out:json][timeout:90];(way["building"]({WIDE});way["highway"~"motorway|trunk|primary|secondary|tertiary|residential|unclassified"]({WIDE});
   way["natural"="water"]({WIDE});relation["natural"="water"]({WIDE});way["waterway"]({WIDE});way["landuse"]({WIDE});way["natural"~"wood|scrub|grassland"]({WIDE}););out body geom qt;""",
}
for name, q in Q.items():
    if len(sys.argv) > 2 and name not in sys.argv[2:]: continue
    for i in range(6):
        try:
            r = urllib.request.Request(HOSTS[i % 3], data=urllib.parse.urlencode({"data": q}).encode(), headers={"User-Agent": "campus-world-builder/1.0"})
            b = urllib.request.urlopen(r, timeout=120).read(); d = json.loads(b)
            if d.get("remark"): raise RuntimeError(d["remark"])
            (OUT / f"{name}.json").write_bytes(b); print(name, len(d["elements"]), "elements", len(b) // 1024, "KB from", HOSTS[i % 3]); break
        except Exception as e: print(name, "retry", i, str(e)[:120]); time.sleep(3 + 3 * i)
