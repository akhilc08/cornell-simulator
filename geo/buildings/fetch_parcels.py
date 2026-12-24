"""Year built, building style and size per tax parcel, from New York State's public parcel centroids (nysgeohub.ny.gov).
Only facts about the buildings are requested. Owner names and mailing addresses are never asked for.
  $GEO geo/buildings/fetch_parcels.py   -> ~/scratch/buildings/parcels.json  [{x, y, nbr, street, cls, year, style, sqft, bed, kit, used}]"""
import os, sys, json, time, requests
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from frame import PROJ
from pyproj import Transformer
U = "https://nysgeohub.ny.gov/arcgis/rest/services/Parcels/NYS_Tax_Parcel_Centroid_Points/FeatureServer/0/query"
F = "OBJECTID,LOC_ST_NBR,LOC_STREET,PROP_CLASS,YR_BLT,SQFT_LIVING,GFA,BLDG_STYLE_DESC,NBR_KITCHENS,NBR_BEDROOMS,USED_AS_DESC"
T = Transformer.from_crs("EPSG:4326", PROJ, always_xy=True); out = []; seen = set()
X = [-76.5900, -76.5425, -76.4950, -76.4475, -76.4000]; Y = [42.3700, 42.4100, 42.4500, 42.4900, 42.5300]
for a, b in zip(X, X[1:]):
    for c, d in zip(Y, Y[1:]):
        off = 0
        while True:
            q = dict(where="YR_BLT>0 OR SQFT_LIVING>0 OR GFA>0", geometry=f"{a},{c},{b},{d}", geometryType="esriGeometryEnvelope", inSR=4326, outSR=4326, spatialRel="esriSpatialRelIntersects", outFields=F, returnGeometry="true", resultOffset=off, resultRecordCount=2000, orderByFields="OBJECTID", f="json")
            for k in range(5):
                try: r = requests.get(U, params=q, timeout=90).json(); r["features"]; break
                except Exception as e: print("retry", str(e)[:100]); time.sleep(3 + 3 * k)
            for f in r["features"]:
                p = f["attributes"]
                if p["OBJECTID"] in seen: continue
                seen.add(p["OBJECTID"]); x, y = T.transform(f["geometry"]["x"], f["geometry"]["y"])
                out.append(dict(x=round(x, 1), y=round(y, 1), nbr=(p["LOC_ST_NBR"] or "").strip(), street=(p["LOC_STREET"] or "").strip(), cls=p["PROP_CLASS"], year=p["YR_BLT"] or 0, style=p["BLDG_STYLE_DESC"] or "", sqft=p["SQFT_LIVING"] or 0, gfa=p["GFA"] or 0, bed=p["NBR_BEDROOMS"] or 0, kit=p["NBR_KITCHENS"] or 0, used=p["USED_AS_DESC"] or ""))
            off += len(r["features"])
            if len(r["features"]) < 2000 and not r.get("exceededTransferLimit"): break
os.makedirs(os.path.expanduser("~/scratch/buildings"), exist_ok=True)
json.dump(out, open(os.path.expanduser("~/scratch/buildings/parcels.json"), "w"))
import collections
print(len(out), "parcels"); print(collections.Counter(p["style"] for p in out).most_common(40)); print(collections.Counter(p["used"] for p in out).most_common(60)); print(collections.Counter(p["year"] // 10 * 10 for p in out).most_common(40))
