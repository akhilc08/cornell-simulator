"""Cameras of real photographs for tools/samecam.
quadcams.py sheets            candidates per building, side and distance, as contact sheets with their ids (~/data/quad/quadcams/)
quadcams.py export <list>     levelled, undistorted pictures and quadcams.json for "id|what it shows" lines of a text file
quadcams.py check             lidar edges drawn over the exported pictures, and how far the roof line is off in pixels"""
import sys, os, json, numpy as np, cv2, datetime as dt
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from walls import build
from refs import footprints, B
from align_lidar import Q, D, DTM
from sun import sun
OUT = f"{Q}/quadcams"; SIDE = dict(n="north", e="east", s="south", w="west"); NAME = {k: v.replace("Olive ", "") for k, v in B.items()}
class C:
    def __init__(s, f=f"{Q}/sfm/cams.npz"): z = np.load(f, allow_pickle=True); s.name = [str(n) for n in z["name"]]; s.ix = {n[:4]: i for i, n in enumerate(s.name)}; s.K, s.R, s.t, s.wh, s.X = z["K"], z["R"], z["t"], z["wh"], z["X"]; s.C = -np.einsum("nji,nj->ni", s.R, s.t); s.nobs = z["nobs"] if "nobs" in z.files else np.full(len(s.name), 999); s.meta = json.load(open(f"{Q}/sfm/meta.json"))
def proj(c, i, X):
    P = X @ c.R[i].T + c.t[i]; z = P[..., 2]; p = P[..., :2] / np.maximum(z, 1e-3)[..., None]; r2 = (p ** 2).sum(-1); K = c.K[i]; return np.stack([K[0] * p[..., 0] * (1 + K[3] * r2 + K[4] * r2 * r2) + K[1], K[0] * p[..., 1] * (1 + K[3] * r2 + K[4] * r2 * r2) + K[2]], -1), z
def blocked(p, X, E0, E1):
    """Does the straight line in plan from p to each X cross a footprint edge (stopping 1 m short)?"""
    v = X - p; L = np.linalg.norm(v, axis=1, keepdims=True); v = v * (1 - 1. / np.maximum(L, 1.5)); e = E1 - E0; d = v[:, None, 0] * e[None, :, 1] - v[:, None, 1] * e[None, :, 0]; w = E0[None] - p; t = (w[..., 0] * e[None, :, 1] - w[..., 1] * e[None, :, 0]) / np.where(np.abs(d) < 1e-9, 1e-9, d); u = (w[..., 0] * v[:, None, 1] - w[..., 1] * v[:, None, 0]) / np.where(np.abs(d) < 1e-9, 1e-9, d); return ((t > .001) & (t < 1) & (u > 0) & (u < 1)).any(1)
def candidates(c):
    E0, E1, own = [], [], []
    for b in footprints():
        if b["name"] in ("Klarman Hall", "Milstein Hall"): continue
        r = np.array(b["ring"]); r = r if np.allclose(r[0], r[-1]) else np.vstack([r, r[:1]]); E0.append(r[:-1]); E1.append(r[1:]); own += [b["name"]] * (len(r) - 1)
    A0, A1, own = np.concatenate(E0), np.concatenate(E1), np.array(own); out = []; segs = {}
    for w in build(c.X):
        o, u = np.array(w["o"]), np.array(w["u"]); n = np.array([u[1], -u[0]]); na, nh = max(int(w["w"] / 1.2), 8), max(int((w["z1"] - w["z0"]) / 1.5), 6); a = np.linspace(.01, .99, na) * w["w"]; h = np.linspace(w["z0"] + 1., w["z1"] - 2., nh); E0, E1 = A0[own != B[w["slug"]]], A1[own != B[w["slug"]]]; A, Hh = np.meshgrid(a, h); P = np.concatenate([(o + A[..., None] * u + .15 * n), Hh[..., None]], -1).reshape(-1, 3); d = (c.C[:, :2] - o) @ n
        for i in np.where((d > 2.5) & (d < 130) & (c.nobs > 150))[0]:
            p, z = proj(c, i, P); wh = c.wh[i]; ins = (z > .5) & (p > 0).all(1) & (p < wh).all(1)
            if ins.sum() < 5: continue
            v = P - c.C[i]; D_ = np.linalg.norm(v, axis=1); cs = np.abs(v[:, :2] @ n) / D_; vis = ins.copy(); vis[ins] = ~blocked(c.C[i][:2], P[ins][:, :2], E0, E1)
            if vis.sum() < 5: continue
            if i not in segs: g = cv2.imread(f"{Q}/seg/{c.name[i][:-4]}.png", 0); segs[i] = g
            g = segs[i]
            if g is None: continue
            q = (p[vis] / wh * [g.shape[1], g.shape[0]]).astype(int); lab = g[q[:, 1], q[:, 0]]; clear = float(np.isin(lab, (5, 0, 8)).mean()); ppm = float(np.median(c.K[i][0] / D_[vis] * cs[vis])); over = wh[0] / ppm; full = float(vis.reshape(nh, na).any(0).mean()); fill = float((g == 5).mean()); junk = float(np.isin(g, (2, 3)).mean()); out.append(dict(i=int(i), slug=w["slug"], side=w["side"], over=float(over), full=full, high=float(vis.reshape(nh, na).any(1).mean()), clear=clear, cos=float(np.median(cs[vis])), fill=fill, junk=junk, dist=float(np.median(D_[vis])), width=w["w"]))
    return out
def small(c, i, h=250):
    im = cv2.imread(f"{Q}/img/{c.name[i]}", cv2.IMREAD_REDUCED_COLOR_4 | cv2.IMREAD_IGNORE_ORIENTATION); return cv2.resize(im, (int(im.shape[1] * h / im.shape[0]), h), interpolation=cv2.INTER_AREA)
def sharp(c, i):
    im = cv2.imread(f"{Q}/img/{c.name[i]}", cv2.IMREAD_REDUCED_GRAYSCALE_2 | cv2.IMREAD_IGNORE_ORIENTATION).astype(np.float32); g = cv2.Laplacian(cv2.GaussianBlur(im, (0, 0), .8), cv2.CV_32F); return float(np.percentile(np.abs(g), 97) / (im.std() + 5))
def sheets():
    c = C(); L = candidates(c); os.makedirs(OUT, exist_ok=True); json.dump(L, open(f"{OUT}/candidates.json", "w")); kinds = dict(whole=lambda r: (r["full"] > .9) * (.15 + r["clear"]) * r["cos"] ** 1.5 * min(r["width"] / r["over"], 1) ** .6, bay=lambda r: (7 < r["over"] < 22) * (.1 + r["clear"]) * r["cos"] ** 2 * min(r["fill"] / .6, 1), close=lambda r: (1.5 < r["over"] <= 7) * (.1 + r["clear"]) * r["cos"] ** 2 * min(r["fill"] / .6, 1))
    for slug in B:
        rows = []
        for side in "enws":
            for k, f in kinds.items():
                R = [(f(r) * (1 - 3 * min(r["junk"], .3)), r) for r in L if r["slug"] == slug and r["side"] == side]; R = sorted([r for r in R if r[0] > .06], key=lambda t: -t[0])[:24]
                if not R: continue
                S = [sharp(c, r["i"]) for _, r in R]; R = [r for _, r in sorted(zip(S, R), key=lambda t: -t[1][0] * min(t[0] / np.median(S), 1.3))]; pick = []
                for s, r in R:       # different places, not eight pictures from one spot
                    if all(np.linalg.norm(c.C[r["i"]] - c.C[q["i"]]) > (4 if k != "close" else 1.5) or (c.R[r["i"]][2] @ c.R[q["i"]][2]) < .97 for q in pick): pick.append(r)
                    if len(pick) == 6: break
                T = []
                for r in pick: im = small(c, r["i"]); cv2.rectangle(im, (0, 0), (im.shape[1], 20), (0, 0, 0), -1); cv2.putText(im, f"{c.name[r['i']][:4]} {side} {k} {r['dist']:.0f}m {c.meta[c.name[r['i']]]['date'][5:16]}", (4, 15), 0, .46, (255, 255, 255), 1, cv2.LINE_AA); T.append(im)
                row = np.concatenate(T, 1); rows.append(row)
        if not rows: continue
        W = max(r.shape[1] for r in rows); im = np.concatenate([cv2.copyMakeBorder(r, 0, 4, 0, W - r.shape[1], cv2.BORDER_CONSTANT, value=(30, 30, 30)) for r in rows]); cv2.imwrite(f"{OUT}/sheet_{slug}.jpg", im, [1, 82]); print(slug, im.shape)
def find(slug, side, at, lo, hi, out="find"):
    """Sheet of photographs that look at one place of a wall (at: 0 left end, 1 right end) and show lo to hi metres of it across the picture."""
    c = C(); w = next(w for w in build(c.X, [slug]) if w["side"] == side); at, lo, hi = float(at), float(lo), float(hi); o, u = np.array(w["o"]), np.array(w["u"]); n = np.array([u[1], -u[0]]); P = np.array([*(o + at * w["w"] * u), w["z0"] + .45 * (w["z1"] - w["z0"])]); R = []
    for i in range(len(c.name)):
        v = P - c.C[i]; d = np.linalg.norm(v); cs = -(v[:2] @ n) / d
        if cs < .45 or d > 150: continue
        p, z = proj(c, i, P[None]); wh = c.wh[i]; over = wh[0] / (c.K[i][0] / d * cs)
        if z[0] < 1 or not (.25 * wh[0] < p[0, 0] < .75 * wh[0] and .15 * wh[1] < p[0, 1] < .85 * wh[1]) or not lo < over < hi: continue
        R.append((cs * min(c.nobs[i] / 600, 1), i, over, d))
    R.sort(reverse=True); pick = []
    for r in R:
        if all(np.linalg.norm(c.C[r[1]] - c.C[q[1]]) > 3 for q in pick): pick.append(r)
        if len(pick) == 24: break
    T = []
    for _, i, over, d in pick: im = small(c, i, 230); cv2.rectangle(im, (0, 0), (im.shape[1], 20), (0, 0, 0), -1); cv2.putText(im, f"{c.name[i][:4]} {d:.0f}m over {over:.0f}m {c.meta[c.name[i]]['date'][5:16]}", (4, 15), 0, .44, (255, 255, 255), 1, cv2.LINE_AA); T.append(cv2.copyMakeBorder(im[:, :346], 0, 4, 0, max(350 - im.shape[1], 4), cv2.BORDER_CONSTANT))
    if not T: print("none"); return
    while len(T) % 6: T.append(np.zeros_like(T[0]))
    cv2.imwrite(f"{OUT}/{out}.jpg", np.concatenate([np.concatenate(T[k:k + 6], 1) for k in range(0, len(T), 6)]), [1, 82]); print(slug, side, at, len(R), "photographs")
def level(c, i, long=1600):
    """The photograph as a plain camera would have taken it: no roll, no lens distortion, centred."""
    K, R, wh = c.K[i], c.R[i], c.wh[i]; f = R[2]; r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); Rn = np.stack([r, np.cross(f, r), f]); s = long / max(wh); W, H = int(round(wh[0] * s / 2)) * 2, int(round(wh[1] * s / 2)) * 2; A = R @ Rn.T
    def back(x, y, F): d = np.stack([(x - W / 2) / F, (y - H / 2) / F, np.ones_like(x)], -1) @ A.T; p = d[..., :2] / d[..., 2:]; r2 = (p ** 2).sum(-1); g = 1 + K[3] * r2 + K[4] * r2 * r2; return K[0] * p[..., 0] * g + K[1], K[0] * p[..., 1] * g + K[2]
    t = np.linspace(0, 1, 60); ex, ey = np.concatenate([t * W, t * W, 0 * t, 0 * t + W]), np.concatenate([0 * t, 0 * t + H, t * H, t * H]); F = K[0] * s * .97
    while True:
        u, v = back(ex, ey, F)
        if (u > 1).all() and (v > 1).all() and (u < wh[0] - 1).all() and (v < wh[1] - 1).all(): break
        F *= 1.004
    x, y = np.meshgrid(np.arange(W) + .5, np.arange(H) + .5); u, v = back(x, y, F); im = cv2.imread(f"{Q}/img/{c.name[i]}", cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION); im = cv2.GaussianBlur(im, (0, 0), .3 / s) if s < .8 else im; return cv2.remap(im, (u - .5).astype(np.float32), (v - .5).astype(np.float32), cv2.INTER_LANCZOS4), Rn, F
def export(lst):
    c = C(); os.makedirs(f"{OUT}/cams", exist_ok=True); J = {}; [os.remove(f"{OUT}/cams/{f}") for f in os.listdir(f"{OUT}/cams")]
    for l in open(lst):
        if "|" not in l: continue
        k, shows = [v.strip() for v in l.split("|")]; i = c.ix.get(k[:4])
        if i is None: print("no pose for", k); continue
        im, Rn, F = level(c, i); H, W = im.shape[:2]; cv2.imwrite(f"{OUT}/cams/{k}.jpg", im, [1, 91]); d = c.meta[c.name[i]]["date"]; t = dt.datetime.strptime(d, "%Y:%m:%d %H:%M:%S"); day = t.strftime("%Y-%m-%d"); summer = day >= "2010-03-14"; t = t + dt.timedelta(hours=1 if summer and day < "2010-05-01" else 0); az, el = sun(t + dt.timedelta(hours=4 if summer else 5))      # the camera stayed on winter time until spring, and was right in August: the clock on McGraw Tower in the pictures says so
        J[k] = dict(file=f"data/refs/_quad/cams/{k}.jpg", pos=[round(float(v), 3) for v in c.C[i]], look=[round(float(v), 3) for v in c.C[i] + 30 * Rn[2]], fov=round(float(np.degrees(2 * np.arctan(H / 2 / F))), 3), season="winter" if day < "2010-03-10" else "spring" if day < "2010-06-01" else "summer", hour=round(t.hour + t.minute / 60 + t.second / 3600, 3), date=day, taken=t.strftime("%Y-%m-%d %H:%M"), sun=[round(az, 1), round(el, 1)], snow=day < "2010-03-10", trees="bare" if day < "2010-04-01" else "blossom" if day < "2010-06-01" else "full leaf", shows=shows, photo=c.name[i], size=[W, H], points=int(c.nobs[i]))
    json.dump(J, open(f"{OUT}/quadcams.json", "w"), indent=1); print("exported", len(J))
def check():
    """Lidar returns on roofs and walls drawn over each picture (colour: height above ground), and the building outline against the sky."""
    from align_lidar import lidar; import torch; L, K = lidar(); dtm = DTM(); h = L[:, 2] - dtm(L[:, 0], L[:, 1]); J = json.load(open(f"{OUT}/quadcams.json")); os.makedirs(f"{OUT}/check", exist_ok=True); from matplotlib.path import Path; c = C(); inn = np.zeros(len(L), bool); new = np.zeros(len(L), bool)
    for b in footprints(): m = Path(np.array(b["ring"])).contains_points(L[:, :2], radius=.4); (new if b["name"] in ("Klarman Hall", "Milstein Hall") else inn)[:] |= m
    P = L[inn & ~new & (h > 2)]; hp = h[inn & ~new & (h > 2)]; off = {}
    for k, v in J.items():
        im = cv2.imread(f"{OUT}/cams/{k}.jpg"); H, W = im.shape[:2]; F = H / 2 / np.tan(np.radians(v["fov"] / 2)); p0 = np.array(v["pos"]); f = np.array(v["look"]) - p0; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); Rn = np.stack([r, np.cross(f, r), f]); X = (P - p0) @ Rn.T; q = (X[:, 2] > 2) & (X[:, 2] < 160); u, w, z = F * X[q, 0] / X[q, 2] + W / 2, F * X[q, 1] / X[q, 2] + H / 2, X[q, 2]; ok = (u > 0) & (u < W) & (w > 0) & (w < H); u, w, z, hh = u[ok], w[ok], z[ok], hp[q][ok]; g = 24; dm = np.full((H // g + 2, W // g + 2), 1e9); np.minimum.at(dm, ((w // g).astype(int), (u // g).astype(int)), z); dm = cv2.erode(dm, np.ones((3, 3))); vis = z < dm[(w // g).astype(int), (u // g).astype(int)] * 1.12 + 1.5
        o = im.copy()
        for a, b, e in zip(u[vis], w[vis], hh[vis]): col = cv2.applyColorMap(np.array([[int(np.clip(e / 22, 0, 1) * 255)]], np.uint8), cv2.COLORMAP_TURBO)[0, 0]; cv2.circle(o, (int(a), int(b)), 2, [int(x) for x in col], -1)
        # roof line: highest lidar return per column of 12 px against the highest building pixel below sky in the labels
        i = c.ix[k[:4]]; s = cv2.imread(f"{Q}/seg/{c.name[i][:-4]}.png", 0); yy, xx = np.meshgrid(np.arange(0, H, 2) + .5, np.arange(0, W, 6) + .5, indexing="ij"); d = np.stack([(xx - W / 2) / F, (yy - H / 2) / F, np.ones_like(xx)], -1) @ Rn; pp, _ = proj(c, i, p0 + 30 * d); lab = s[(pp[..., 1] / c.wh[i][1] * s.shape[0]).astype(int).clip(0, s.shape[0] - 1), (pp[..., 0] / c.wh[i][0] * s.shape[1]).astype(int).clip(0, s.shape[1] - 1)]; dv = []
        for col in range(lab.shape[1]):
            l = lab[:, col]; j = np.where(l == 5)[0]
            if len(j) < 20 or j[0] < 4 or not (l[max(j[0] - 6, 0):j[0]] == 1).all(): continue
            m = np.abs(u - xx[0, col]) < 5
            if m.sum() < 3: continue
            dv.append(w[m].min() - yy[j[0], 0])
        v["roof_px"] = [round(float(np.median(dv)), 1), round(float(np.median(np.abs(np.array(dv) - np.median(dv)))), 1), len(dv)] if len(dv) > 15 else None; cv2.imwrite(f"{OUT}/check/{k}.jpg", cv2.resize(o, None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA), [1, 85])
    A = np.array([v["roof_px"][0] for v in J.values() if v["roof_px"]]); print("roof line of the lidar minus roof line in the photograph, pixels (positive: lidar lower):", {k: v["roof_px"] for k, v in J.items() if v["roof_px"]}); print("median", np.median(A), "median size", np.median(np.abs(A)))
if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
