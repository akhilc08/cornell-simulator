"""Writes data/refs/index.json from the master list, measure.json, the photographs and facts.md. Light, runs on the Mac:  python3 geo/refs/index.py
(sources.json is written by photos_fetch.py, this script never touches it.)"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True; R = os.path.join(H, "../../data/refs")
from buildings import BUILDINGS
idx = []; ROT = json.load(open(R + "/rotation.json")) if os.path.exists(R + "/rotation.json") else {}
for b in BUILDINGS:
    d = f"{R}/{b['slug']}"; m = json.load(open(d + "/measure.json")) if os.path.exists(d + "/measure.json") else {}
    n = len([x for x in os.listdir(d + "/photos") if x.endswith(".jpg")]) if os.path.isdir(d + "/photos") else 0
    idx.append(dict(slug=b["slug"], name=b["name"], group=b["group"], importance=b["importance"], osm=b["osm"], centre=m.get("origin", [None] * 3)[:2], area=m.get("area"), origin=m.get("origin"), rotation=m.get("rotation"), rotation_fit=(ROT.get(b["slug"]) or {}).get("fit"), size=m.get("size"), top_above_ground=m.get("top_above_ground"), footprint_source=m.get("footprint_source"), lidar_cover=m.get("lidar_cover"), photos=n, facts=os.path.exists(d + "/facts.md")))
json.dump(idx, open(R + "/index.json", "w"), ensure_ascii=False, indent=1)
print(len(idx), "buildings;", sum(1 for i in idx if i["area"]), "measured;", sum(i["photos"] for i in idx), "photographs of", sum(1 for i in idx if i["photos"]), "buildings;", sum(1 for i in idx if i["facts"]), "facts"); print("no photographs:", " ".join(i["slug"] for i in idx if not i["photos"])); print("no facts:", " ".join(i["slug"] for i in idx if not i["facts"]))
