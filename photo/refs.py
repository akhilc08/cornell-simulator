"""Choose and publish the most informative photographs of each building. Visibility comes from the sparse points: a photo 'sees' a
building where it observed points on it. Writes ~/data/quad/refs/<slug>/*.jpg (1600 px) and an index.  refs.py [--n 150] [--mb 34]"""
import numpy as np, os, sys, json, cv2, argparse, collections, shutil
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle import load, names, Q
from align_lidar import swap, DTM
from sheets import exif
from matplotlib.path import Path
B = {"morrill": "Morrill Hall", "mcgraw-hall": "McGraw Hall", "white": "White Hall", "tjaden": "Olive Tjaden Hall", "sibley": "Sibley Hall", "lincoln": "Lincoln Hall", "goldwin-smith": "Goldwin Smith Hall", "stimson": "Stimson Hall", "olin-library": "Olin Library", "uris-library": "Uris Library", "mcgraw-tower": "McGraw Tower"}
def footprints(): return [b for b in json.load(open(f"{Q}/footprints.json")) if b["name"]]
def grow(r, d): r = np.array(r); c = r.mean(0); v = r - c; return c + v * (1 + d / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-6))
def world(kind="iba"): w = np.load(f"{Q}/world_{kind}.npz"); return float(w["s"]), w["R"], w["t"]
def main():
    a = argparse.ArgumentParser(); a.add_argument("--n", type=int, default=150); a.add_argument("--mb", type=float, default=34); a = a.parse_args()
    d = load("iba", True); s, R, t = world(); X = s * swap(d["X"]) @ R.T + t; C = s * swap(d["C"]) @ R.T + t; N = names(); have = set(os.listdir(f"{Q}/img")); dtm = DTM(); h = X[:, 2] - dtm(X[:, 0], X[:, 1])
    ci = d["ci"]; pi = np.repeat(np.arange(len(d["nv"])), d["nv"]); f, k1, k2 = d["f"], d["k1"], d["k2"]; out = f"{Q}/refs"; shutil.rmtree(out, ignore_errors=True); index = {}
    dt = {}; 
    for slug, name in B.items():
        on = np.zeros(len(X), bool)
        for b in footprints():
            if b["name"] == name: on |= Path(grow(b["ring"], 1.2)).contains_points(X[:, :2])
        if name == "Uris Library": on &= ~Path(grow(next(b for b in footprints() if b["name"] == "McGraw Tower")["ring"], 1.2)).contains_points(X[:, :2])
        on &= (h > .8) & (h < 60) & (d["nv"] >= 3); o = on[pi]; c, p = ci[o], pi[o]
        P = np.einsum("nij,nj->ni", d["R"][c], d["X"][p]) + d["t"][c]; q = -P[:, :2] / P[:, 2:]; q = q * f[c][:, None]; order = np.argsort(c, kind="stable"); c, q, p = c[order], q[order], p[order]; u, st = np.unique(c, return_index=True); score = {}
        ctr = X[on].mean(0)
        for i, (cam, qq, pp) in enumerate(zip(u, np.split(q, st[1:]), np.split(p, st[1:]))):
            if N[cam] not in have or len(qq) < 25: continue
            g = np.unique((qq // 60).astype(int), axis=0); area = len(g) * 3600 / 1.7e6; dist = np.median(np.linalg.norm(X[pp] - C[cam], axis=1)); ppm = f[cam] / dist
            score[cam] = (area, ppm, dist)
        # greedy: cover every 2 m cell of the building from different sides and at different scales
        cells = {}
        for cam, qq, pp in zip(u, np.split(q, st[1:]), np.split(p, st[1:])):
            if cam in score:
                v = C[cam] - ctr; side = int(np.degrees(np.arctan2(v[1], v[0])) // 30); far = int(np.log2(max(score[cam][1], 4)) // 1); cells[cam] = {(tuple((X[k] // 2).astype(int)), side, far) for k in pp[:: max(1, len(pp) // 900)]} | {(tuple((X[k] // 2).astype(int)), int(far)) for k in pp[:: max(1, len(pp) // 900)]}
        got = collections.Counter(); pick = []; pool = set(cells)
        while pool and len(pick) < a.n:
            best = max(pool, key=lambda k: sum(1 / (1 + got[z]) ** 2 for z in cells[k]) * (.35 + min(score[k][0], .6)) * (1.35 if k >= 963 else .55)); pick.append(best); pool.discard(best); got.update(cells[best])
        os.makedirs(f"{out}/{slug}", exist_ok=True); per = a.mb * 1e6 / max(len(pick), 1); jobs = []
        for r, cam in enumerate(pick):
            v = C[cam] - ctr; az = (90 - np.degrees(np.arctan2(v[1], v[0]))) % 360; side = ["n", "ne", "e", "se", "s", "sw", "w", "nw"][int(((az + 22.5) % 360) // 45)]; e = exif(f"{Q}/img/{N[cam]}"); fn = f"{r:03d}_from-{side}_{cam:04d}.jpg"
            jobs.append((f"{Q}/img/{N[cam]}", f"{out}/{slug}/{fn}", per)); index[f"{slug}/{fn}"] = dict(photo=N[cam], taken=e["date"], camera_xyz=[round(float(x), 2) for x in C[cam]], from_side=side, px_per_m=round(float(score[cam][1]), 1), distance_m=round(float(score[cam][2]), 1))
        with ProcessPoolExecutor(16) as ex: S = list(ex.map(save, jobs))
        print(f"{slug:14s} points {int(on.sum()):7d} photos seeing it {len(score):5d} chosen {len(pick):4d} {sum(S)/1e6:.1f} MB")
    json.dump(index, open(f"{out}/index.json", "w"), indent=0)
def save(j):
    src, dst, per = j; im = cv2.imread(src)
    if im is None: return 0
    s = 1600 / max(im.shape[:2]); im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s < 1 else im
    for q in (86, 82, 78, 74, 70, 66, 62, 58):
        ok, b = cv2.imencode(".jpg", im, [1, q, 3, 1, 2, 1])
        if len(b) < per * 1.15: break
    open(dst, "wb").write(b); return len(b)
if __name__ == "__main__": main()
