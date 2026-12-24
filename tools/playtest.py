"""Map and list of what tools/playtest found."""
import json, os, sys, collections, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import rasterio
d, j = sys.argv[1], json.loads(sys.argv[2]); o = json.load(open(d + "/playtest.json")); name = j["what"] + (("-" + j["tag"]) if j["tag"] else "")
n = collections.Counter(t[2] for t in o["trouble"]); print("trouble:", dict(n) or "none")
for kind in n:
    L = [t for t in o["trouble"] if t[2] == kind]; print(f"  {kind}: " + " | ".join(f"({t[0]:.0f},{t[1]:.0f}) {t[3]} {t[4]}" for t in L[:: max(1, len(L)//7)][:7])[:900])
xs = [np.array(t[3]).reshape(-1, 2) for t in o["trails"] if len(t[3]) > 3]
if not xs: sys.exit("nothing walked")
A = np.vstack(xs); x0, y0 = np.percentile(A, .5, axis=0) - 40; x1, y1 = np.percentile(A, 99.5, axis=0) + 40
if j.get("area"): x0, y0, x1, y1 = j["area"]
with rasterio.open(os.path.expanduser("~/data/world/hs.tif")) as r: w = r.window(x0, y0, x1, y1); hs = r.read(1, window=w, boundless=True, out_shape=(int((y1-y0)), int((x1-x0))))
s = 16/max(x1-x0, y1-y0); fig, ax = plt.subplots(figsize=((x1-x0)*s, (y1-y0)*s)); ax.imshow(hs, cmap="gray", extent=(x0, x1, y0, y1), alpha=.55)
ax.add_collection(LineCollection([np.vstack([np.array(p).reshape(-1, 2), np.array(p[:2])]) for p in o["solids"]], colors="#7a5c3a", linewidths=.5))
for bad, col in ((0, "#1f8f4e"), (1, "#d97706")): ax.add_collection(LineCollection([np.array(t[3]).reshape(-1, 2) for t in o["trails"] if len(t[3]) > 3 and t[1] == bad], colors=col, linewidths=.9))
C = {"stuck": "red", "stuck on stairs": "magenta", "fall": "blue", "jump": "black", "jolt": "orange", "nowhere to stand": "purple", "inside a solid": "cyan", "inside a building": "red", "under ground": "blue", "NaN": "black"}
for kind in n: P = np.array([t[:2] for t in o["trouble"] if t[2] == kind], float); ax.scatter(P[:, 0], P[:, 1], s=14, c=C.get(kind, "red"), label=f"{kind} ({n[kind]})", zorder=5)
if n: ax.legend(loc="upper left")
ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal"); fig.tight_layout(); fig.savefig(f"{d}/{name}-map.png", dpi=100)
os.rename(d + "/playtest.json", f"{d}/{name}.json")
