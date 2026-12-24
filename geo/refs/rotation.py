"""True direction of a building's walls from the lidar.   $GEO geo/refs/rotation.py [slug ...]   (forge; prints a table, writes data/refs/rotation.json)
walls: the angle at which points on the walls (above the ground, below the roof) line up best on two square axes.   roof: directions of the pitched roof planes, weighted by area.
`rotation` in measure.json comes from the outline's bounding box and is often 0.5 to 1 degree off; it stays as it is because finished models use it. `rotation_fit` is the better value."""
import json, math, os, sys, concurrent.futures as cf
import numpy as np, shapely, shapely.geometry as sg
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import dossier as D
def wrap(a): return (a + 45) % 90 - 45
def walls(P, a0, span=3.5):
    """P: x, y of wall points round the centre. Sum of squares of a fine histogram, relative to a smooth background."""
    def score(a):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); t = 0.0
        for q in (P[:, 0] * c + P[:, 1] * s, -P[:, 0] * s + P[:, 1] * c):
            h = np.histogram(q, np.arange(q.min() - 1, q.max() + 1, 0.06))[0].astype(float); f = np.convolve(h, [.25, .5, .25], "same"); b = np.convolve(h, np.ones(41) / 41, "same"); t += float((np.clip(f - b, 0, None) ** 2).sum())
        return t / len(P) ** 2
    A = np.arange(a0 - span, a0 + span + .001, .05); S = np.array([score(a) for a in A]); k = int(S.argmax()); B = np.arange(A[k] - .12, A[k] + .121, .01); T = np.array([score(b) for b in B]); j = int(T.argmax()); lo, hi = max(j - 5, 0), j + 6
    p = np.polyfit(B[lo:hi] - B[j], T[lo:hi], 2); best = B[j] + (float(np.clip(-p[1] / (2 * p[0]), -.05, .05)) if p[0] < 0 else 0); far = S[np.abs(A - A[k]) > .6]; return best, float(T.max() / np.percentile(S, 50)), float(T.max() / far.max())
def one(slug):
    m = json.load(open(f"{D.REFS}/{slug}/measure.json")); th = m["rotation"]; F = shapely.unary_union([sg.Polygon(r) for r in m["footprint"]]).buffer(0); o = m["origin"]; bb = tuple(np.array(F.bounds) + [-6, -6, 6, 6]); pts = D.load(bb); g = D.Grid(f"{D.D}/world/dtm.tif", bb)
    z = pts[:, 2] - g(pts[:, 0], pts[:, 1]); near = shapely.contains_xy(F.buffer(1.6), pts[:, 0], pts[:, 1]) & ~shapely.contains_xy(F.buffer(-2.2), pts[:, 0], pts[:, 1]); w = near & (pts[:, 3] != 2) & (z > 1.2)
    ev = [e["eave"] for e in m["edges"] if e.get("eave")]; top = (np.median(ev) if ev else o[2] + 8); w &= pts[:, 2] < top - .7; P = pts[w, :2] - np.array(o[:2]); r = dict(slug=slug, rotation=th, n_wall=int(len(P)))
    if len(P) > 150: a, s1, s2 = walls(P, th); r.update(walls=round(float(a), 2), sharp=round(s1, 2), clear=round(s2, 2))
    R = [(wrap(math.degrees(math.atan2(q["plane"][1], q["plane"][0])) - th), q["area"] * math.sin(math.radians(q["slope"]))) for q in m["roof"] if q["kind"].startswith("pitch") and q["slope"] > 12 and q["area"] > 14]; R = [(d, k) for d, k in R if abs(d) < 5]
    if R:
        d = np.array([x for x, _ in R]); k = np.array([x for _, x in R]); i = np.argsort(d); c = np.cumsum(k[i]) / k.sum(); med = float(np.interp(.5, c, d[i])); r.update(roof=round(th + med, 2), n_roof=len(R), roof_spread=round(float(np.sqrt((k * (d - med) ** 2).sum() / k.sum())), 2))
    wa, ro = r.get("walls"), r.get("roof"); good = wa is not None and r["clear"] > 1.12 and r["sharp"] > 1.5
    strong = ro is not None and r["n_roof"] >= 5 and r["roof_spread"] < .5
    if good and ro is not None and abs(wa - ro) < .5: fit, q = (ro if strong and abs(wa - ro) > .25 and r["clear"] < 1.25 else wa), "good: walls and roof agree"
    elif good and r["clear"] > 1.3: fit, q = wa, "good: walls"
    elif ro is not None and r["n_roof"] >= 3 and r["roof_spread"] < .7: fit, q = ro, "fair: roof planes"
    elif good: fit, q = wa, "fair: walls"
    else: fit, q = None, "no clear answer"
    r.update(fit=None if fit is None else round(float(fit), 2), quality=q); return r
if __name__ == "__main__":
    S = sys.argv[1:] or [b["slug"] for b in D.BUILDINGS]
    with cf.ProcessPoolExecutor(6) as X: O = list(X.map(one, S))
    for r in O: print(f"{r['slug']:28s} box {r['rotation']:7.2f}  walls {r.get('walls', '-'):>7}  sharp {r.get('sharp', '-'):>5} clear {r.get('clear', '-'):>5}  roof {r.get('roof', '-'):>7} ({r.get('n_roof', 0)}, {r.get('roof_spread', '-')})  -> {r['fit']}  {r['quality']}")
    if not sys.argv[1:]: json.dump({r["slug"]: r for r in O}, open(f"{D.REFS}/rotation.json", "w"), indent=1)
