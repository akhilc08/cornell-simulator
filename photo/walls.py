"""Where the walls are: footprint edges from the map, moved onto the sparse points of the photographs, heights from the lidar.
walls.py lists them.  Used by facade_all.py."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from align_lidar import DTM, D as DATA, Q
from refs import B, footprints
OVER = {("olin-library", "n"): dict(d0=-11., top=25.), **{("mcgraw-tower", k): dict(d0=-1.6, d1=1.3) for k in "nesw"}}      # known better than measured: depth range, height
def edges(r):
    r = np.array(r)[:-1] if np.allclose(r[0], r[-1]) else np.array(r); a = .5 * np.sum(r[:, 0] * np.roll(r[:, 1], -1) - np.roll(r[:, 0], -1) * r[:, 1]); r = r if a > 0 else r[::-1]; e = np.roll(r, -1, 0) - r; L = np.hypot(*e.T); k = L > .3; return r[k], e[k] / L[k, None], L[k]      # anticlockwise, so outward is to the right of the direction of travel
def build(X, only=None):
    dtm, dsm = DTM(), DTM(f"{DATA}/world/dsm.tif"); out = []
    for slug, name in B.items():
        if only and slug not in only: continue
        P0, U, L = [np.concatenate(v) for v in zip(*[edges(b["ring"]) for b in footprints() if b["name"] == name])]; N = np.stack([U[:, 1], -U[:, 0]], 1); k = np.argmax([L[np.abs(np.abs(U @ u) - 1) < .01].sum() for u in U]); u0 = U[k]      # main direction of the building
        for s in range(4):
            c, si = [(1, 0), (0, 1), (-1, 0), (0, -1)][s]; u = np.array([c * u0[0] - si * u0[1], si * u0[0] + c * u0[1]]); n = np.array([u[1], -u[0]]); m = U @ u > .97
            if not m.any() or L[m].sum() < 4: continue
            A, E = P0[m], P0[m] + U[m] * L[m, None]; a0, a1 = min((A @ u).min(), (E @ u).min()), max((A @ u).max(), (E @ u).max()); off = A @ n; j = np.argmax(L[m]); ref = off[j]; side = "enws"[int(((np.degrees(np.arctan2(n[1], n[0])) + 45) % 360) // 90)]
            for _ in range(2):         # move onto the points: strongest offset near the map's line, then a small turn
                a, o = X[:, :2] @ u, X[:, :2] @ n; near = (np.abs(o - ref) < 1.6) & (a > a0) & (a < a1) & (X[:, 2] > dtm(X[:, 0], X[:, 1]) + 1.5)
                if near.sum() < 150: break
                h, b = np.histogram(o[near], np.arange(ref - 1.6, ref + 1.61, .05)); h = np.convolve(h, [1, 2, 3, 2, 1], "same"); r1 = b[h.argmax()] + .025; q = near & (np.abs(o - r1) < .25)
                if q.sum() > 200 and np.ptp(a[q]) > .5 * (a1 - a0): t = np.polyfit(a[q] - (a0 + a1) / 2, o[q], 1); u = u + n * np.clip(t[0], -.01, .01); u /= np.hypot(*u); n = np.array([u[1], -u[0]])
                ref = r1; a0, a1 = min((A @ u).min(), (E @ u).min()), max((A @ u).max(), (E @ u).max())
            g = np.linspace(a0, a1, 60); f = g[:, None] * u + (ref + 1.) * n; z0 = np.percentile(dtm(f[:, 0], f[:, 1]), 5) - .6; ins = np.concatenate([g[:, None] * u + (ref - d) * n for d in (.6, 1.5, 3, 5, 7)]); z1 = np.percentile(dsm(ins[:, 0], ins[:, 1]), 98) + .8
            lo2 = np.sort(off[L[m] > 3] - ref) if (L[m] > 3).any() else np.array([0.]); d0, d1 = max(min(lo2.min() - .8, -1.6), -9), min(max(lo2.max() + .8, 1.), 9)
            a, o = X[:, :2] @ u, X[:, :2] @ n - ref; q = (a > a0 + 1.6) & (a < a1 - 1.6) & (np.abs(o) < 11) & (X[:, 2] > dtm(X[:, 0], X[:, 1]) + 2) & (X[:, 2] < z1 - .25 * (z1 - z0))      # planes that the photographs show and the map does not
            if q.sum() > 300: h, e = np.histogram(o[q], np.arange(-11, 11.01, .25)); h = np.convolve(h, [1, 1, 1], "same"); k = np.where(h > .045 * h.sum() / 3)[0]; d0, d1 = max(min(d0, e[k[0]] - .7), -11), min(max(d1, min(e[k[-1]] + 1., 9)), 9)
            if d0 < -5: ins = np.concatenate([g[:, None] * u + (ref - d) * n for d in np.arange(5, -d0 + 1, 1.5)]); z1 = max(z1, np.percentile(dsm(ins[:, 0], ins[:, 1]), 98) + .8)
            v = OVER.get((slug, side), {}); d0, d1, z1 = v.get("d0", d0), v.get("d1", d1), z0 + v["top"] if "top" in v else z1
            out.append(dict(slug=slug, side=side, o=((a0 - .6) * u + ref * n).tolist(), u=u.tolist(), w=float(a1 - a0 + 1.2), z0=float(z0), z1=float(z1), d0=float(d0), d1=float(d1), ground=float(z0 + .6), ties=int(near.sum())))
    return out
# Single walls of buildings that are not simple boxes: name, left end, right end as seen from outside, how far in front parts may stand.
# Uris Library: outline measured from the lidar by the tower job (docs/notes/quad/uris-library.md).
PARTS = {"uris-library": [("north-end", (-15.1, 43.0), (-33.7, 43.8), 3.), ("north-wing-east", (-15.0, 36.6), (-15.1, 43.0), 1.2), ("porch", (-10.0, 30.6), (-10.0, 36.0), 2.), ("north-aisle", (.9, 30.0), (-9.9, 30.6), 1.2), ("apse-ne", (5.1, 20.2), (.9, 25.5), 1.), ("apse-e", (5.3, 13.7), (5.1, 20.2), 1.), ("apse-se", (1.6, 9.0), (5.3, 13.7), 1.),
    ("aisle-end-east", (1.7, 2.9), (1.6, 9.0), 1.2), ("south-gable", (-32.8, -5.0), (-18.8, -4.7), 1.6), ("stacks-south", (-45.2, -4.4), (-32.8, -5.0), 1.), ("stacks-west", (-45.4, 6.8), (-45.2, -4.4), 1.), ("west-gable", (-46.6, 22.6), (-46.4, 6.8), 2.), ("west-wing-north", (-33.3, 23.6), (-46.6, 23.3), 1.2), ("west-bay-n", (-33.7, 38.1), (-37.7, 33.8), 1.), ("west-bay-w", (-37.7, 33.8), (-37.7, 31.0), 1.), ("west-bay-s", (-37.7, 31.0), (-33.4, 27.3), 1.), ("north-wing-west", (-33.7, 43.8), (-33.7, 38.1), 1.2), ("aisle-south", (-13.5, 2.6), (1.7, 2.9), 1.2)]}
def parts(X, slug, only=None):
    dtm, dsm = DTM(), DTM(f"{DATA}/world/dsm.tif"); out = []
    for name, a, b, front in PARTS.get(slug, []):
        if only and name not in only: continue
        a, b = np.array(a), np.array(b); w = np.linalg.norm(b - a); u = (b - a) / w; n = np.array([u[1], -u[0]]); t, o = (X[:, :2] - a) @ u, (X[:, :2] - a) @ n; q = (t > .3) & (t < w - .3) & (np.abs(o) < .9) & (X[:, 2] > dtm(X[:, 0], X[:, 1]) + 1.5); ref = 0.
        if q.sum() > 80: h, e = np.histogram(o[q], np.arange(-.9, .91, .05)); h = np.convolve(h, [1, 2, 3, 2, 1], "same"); ref = e[h.argmax()] + .025
        g = np.linspace(0, w, 30)[:, None]; f = a + g * u + (ref + 1.) * n; z0 = np.percentile(dtm(f[:, 0], f[:, 1]), 10) - .6; i = np.concatenate([a + g * u + (ref - d) * n for d in (.6, 1.5, 3, 5, 7)]); z1 = np.percentile(dsm(i[:, 0], i[:, 1]), 97) + .8; o0 = a + ref * n - .5 * u; out.append(dict(slug=slug, side=name, o=o0.tolist(), u=u.tolist(), w=float(w + 1.), z0=float(z0), z1=float(z1), d0=-1.6, d1=float(front), ground=float(z0 + .6), ties=int(q.sum()), part=True))
    return out
if __name__ == "__main__":
    X = np.load(f"{Q}/sfm/cams.npz", allow_pickle=True)["X"]
    for w in build(X): print(f"{w['slug']:14s} {w['side']} width {w['w']:6.1f} height {w['z1']-w['z0']:5.1f} sweep {w['d0']:5.1f}..{w['d1']:4.1f} points {w['ties']}")
