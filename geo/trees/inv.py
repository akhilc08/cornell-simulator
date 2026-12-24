"""Both public tree inventories in campus metres: list of dicts x, y, bot (botanic), com (common), dbh inches, src, alive."""
import json, re
from pyproj import Transformer
from cfg import *
def load():
    T = Transformer.from_crs("EPSG:4326", PROJ, always_xy=True); out = []
    for a in json.load(open(f"{RAW}/inv_cornell.json")):
        x, y = T.transform(a["lon"], a["lat"]); d = 0.0
        for k in ("DBH_2025", "DBH_2024", "DBH_2023", "DBH_2022", "DBH_2021", "DBH_2020", "DBH_2019", "DBH_2018", "DBH_2016", "DBH_2014", "DBH_2012", "DBH_2009", "DBH_2008", "DBH"):
            v = a.get(k)
            if v in (None, "", 0, 0.0): continue
            n = [float(q) for q in re.findall(r"\d+\.?\d*", str(v))]
            if n and max(n) > 0: d = max(n); break
        cm = " ".join(str(a.get(k) or "") for k in ("Condition_", "Condition1", "Comments_1", "Comments_2", "Comments_3", "Comment", "Comment2"))
        sp = max([float(a.get(k) or 0) for k in ("Spread", "Spread_202", "SPRD_2020", "SPRD_2021", "Spread_2022", "SPRD_2023", "SPRD_2024", "SPRD_2025")])
        out.append(dict(x=x, y=y, bot=(a["Botanic"] or "").strip(), com=(a["Common"] or "").strip(), dbh=d, spread=sp*.3048, note=cm.strip(), yr=str(a.get("YearINV") or ""), planted=a.get("YearPlanted"), src="cornell"))
    for a in json.load(open(f"{RAW}/inv_ithaca.json")):
        x, y = T.transform(a["lon"], a["lat"]); n = (a["SPName"] or "").strip()
        if re.search(r"Planting Site|Stump|No Tree|No Planting", n) or not n: continue
        out.append(dict(x=x, y=y, bot="", com=n, dbh=float(a["DBH"] or 0), spread=0.0, note="", yr="", planted=a.get("PLDATE"), src="ithaca"))
    return out
def size(a, k, ever):
    """Height, crown radius and crown base to expect from species key and trunk inches, for trees the lidar did not see."""
    d = a["dbh"] if .4 < a["dbh"] < 60 else 2.2; small = k in ("crabapple", "magnolia", "cherry")
    if d <= 5: h = 1.5+.95*d**.85 if small else 1.6+1.35*d**.85
    else: h = min(1.5+.95*d**.85, 9.5) if small else min(2.5+3.2*d**.5, 27)
    r = max(.45+.27*d, .5) if d <= 7 else (min(.8+.115*d*2.54, 5.5) if small else min(.8+.10*d*2.54, 9.5)); return h, r*(.62 if ever else 1), h*(.1 if ever else .3)
if __name__ == "__main__":
    t = load(); print(len(t)); import collections, numpy as np
    print(collections.Counter(a["src"] for a in t)); print(np.percentile([a["dbh"] for a in t if a["src"] == "cornell"], [0, 10, 25, 50, 75, 90, 99, 100]))
    q = [a for a in t if 0 <= a["x"] <= 140 and 60 <= a["y"] <= 340]; print("quad area", len(q)); print(collections.Counter(a["bot"] for a in q).most_common())
