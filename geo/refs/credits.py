"""Writes docs/credits/refs.md from data/refs/*/sources.json. Light, runs on the Mac:  python3 geo/refs/credits.py"""
import glob, json, os, re
from collections import defaultdict
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "../../data/refs"); O = os.path.join(H, "../../docs/credits/refs.md")
A = defaultdict(lambda: defaultdict(set)); n = 0; files = set()
for f in sorted(glob.glob(R + "/*/sources.json")):
    for p in json.load(open(f)):
        if "n" not in p: continue
        n += 1; files.add(p["page"]); a = re.sub(r"<[^>]+>", "", p.get("author") or "unknown"); a = re.sub(r"\s+", " ", a).strip()[:80] or "unknown"; A[a][p.get("licence") or "unknown"].add(p["page"])
T = """# Credits: references

**Nothing listed here ships in the product.** These photographs were only looked at while modelling. Title, author, licence and page of every single one are in `data/refs/<slug>/sources.json`.

| What | From | Licence |
|---|---|---|
| Photographs of the buildings (%d files, %d different) | Wikimedia Commons, by the people below | as listed, per file |
| Llenroc and Sage Chapel, 1983 | Library of Congress, Historic American Buildings Survey, NY-5727 and NY-5726 | public domain |
| Architects and years | Wikipedia, "List of Cornell University buildings" | CC BY-SA 4.0 (facts only) |
| Years, architects, materials | Cornell Facilities building pages, 2010 to 2023, read in the Internet Archive | all rights reserved: facts only, pictures only linked in `facts.md`, none stored |
| 2010 ground photographs in `data/refs/_quad/` | the "ArtsQuad" photo set | no open licence: looked at only, never ship |
| Heights, outlines | see the credits of the ground track (lidar, aerials, OpenStreetMap) | |

## Photographers on Wikimedia Commons
""" % (n, len(files))
L = []
for a in sorted(A, key=lambda a: -sum(len(v) for v in A[a].values())): L.append(f"- {a}: " + ", ".join(f"{len(v)} x {k}" for k, v in sorted(A[a].items(), key=lambda x: -len(x[1]))))
open(O, "w").write(T + "\n".join(L) + "\n"); print(n, "photographs,", len(files), "different,", len(A), "authors")
