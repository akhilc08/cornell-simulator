"""Public tree inventories (read-only queries): Cornell Grounds, City of Ithaca Forestry. Saves JSON with lon/lat."""
import json, requests, sys
from cfg import *
SRC = {"cornell": "https://gis.fcs.cornell.edu/arcgis/rest/services/Production/Trees_2024/FeatureServer/0",
       "ithaca": "https://services.arcgis.com/EgePHk52tsFjmhbJ/ArcGIS/rest/services/DEMO_Trees2/FeatureServer/0"}
for n, u in SRC.items():
    out, k = [], 0
    while True:
        d = requests.get(u + "/query", params=dict(where="1=1", outFields="*", outSR=4326, f="json", resultOffset=k, resultRecordCount=1000, orderByFields="OBJECTID"), timeout=60).json()
        if "error" in d: print(n, d["error"]); break
        f = d.get("features", []); out += [dict(a["attributes"], lon=a["geometry"]["x"], lat=a["geometry"]["y"]) for a in f if a.get("geometry") and isinstance(a["geometry"].get("x"), (int, float))]; k += len(f)
        if not f: break
    json.dump(out, open(f"{RAW}/inv_{n}.json", "w")); print(n, k, "rows", len(out), "with position"); print(out[0] if out else None)
