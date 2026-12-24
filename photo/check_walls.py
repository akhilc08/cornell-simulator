"""Do the walls seen by the photographs stand where the lidar puts them?   check_walls.py [cams.npz]
For every building the profile of photo points across each wall is slid over the profile of lidar returns on the same wall; the best common
shift (east, north) of all its sides together is what the photographs still want.  Used by gba.py to anchor the buildings."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from align_lidar import lidar, planes, DTM, Q
from walls import build
STEP, HALF, S = .02, 2.2, np.arange(-.7, .701, .02)
def profile(o, sig=.05):
    h, _ = np.histogram(o, np.arange(-HALF, HALF + 1e-6, STEP)); r = int(4 * sig / STEP); k = np.exp(-.5 * (np.arange(-r, r + 1) * STEP / sig) ** 2); return np.convolve(np.sqrt(h), k, "same")
class Walls:
    def __init__(s): L, K = lidar(); T, N, th, wd = planes(L); s.dtm = DTM(); s.L = L; s.up = np.abs(N[:, 2]); s.N = N; s.hl = L[:, 2] - s.dtm(L[:, 0], L[:, 1])
    def shifts(s, X, say=True):
        """name -> (shift east north, score, sides, point index, normals) for every building that can be judged."""
        hx = X[:, 2] - s.dtm(X[:, 0], X[:, 1]); out = {}; G = {}
        for w in build(X): G.setdefault(w["slug"], []).append(w)
        for slug, W in G.items():
            C = []; idx = []; nor = []
            for w in W:
                u, o = np.array(w["u"]), np.array(w["o"]); n = np.array([u[1], -u[0]]); H = w["z1"] - w["z0"]; hi = max(.7 * H, 6); f = lambda P: ((P[:, :2] - o) @ u, (P[:, :2] - o) @ n); a, d = f(X); q = (a > 0) & (a < w["w"]) & (hx > 1.5) & (hx < hi) & (np.abs(d) < HALF); al, dl = f(s.L); ql = (al > 0) & (al < w["w"]) & (s.hl > 1.5) & (s.hl < hi) & (np.abs(dl) < HALF) & (s.up < .4) & (np.abs(s.N[:, :2] @ n) > .75)
                if q.sum() < 80 or ql.sum() < 25: continue
                p, l = profile(d[q]), profile(dl[ql]); p, l = p - p.mean(), l - l.mean(); m = [int(round(v / STEP)) for v in S]; c = np.array([(np.roll(p, k) * l).sum() for k in m]) / np.sqrt((p ** 2).sum() * (l ** 2).sum()); C.append((n, c, int(q.sum()), int(ql.sum()), w["side"])); k = np.where(q)[0]; idx.append(k); nor.append(np.tile(n, (len(k), 1)))
            k = [i for i, c in enumerate(C) if c[1].max() >= .72]      # sides whose two profiles really look alike
            if not k: continue
            C, idx, nor = ([v[i] for i in k] for v in (C, idx, nor)); g = np.stack(np.meshgrid(S, S, indexing="ij"), -1); t = sum(np.interp(g @ n, S, c) * np.sqrt(min(nl, 100) / 100) for n, c, _, nl, _ in C); t = t - .15 * (g ** 2).sum(-1); i = np.unravel_index(t.argmax(), t.shape); e = g[i]; A = np.stack([c[0] for c in C]); cond = np.linalg.svd(A, compute_uv=False)[-1] if len(A) > 1 else 0; out[slug] = dict(shift=e if cond > .5 else (e @ A[0]) * A[0], score=float(t[i] / len(C)), sides=[(c[4], round(float(S[c[1].argmax()]), 2), round(float(c[1].max()), 2), c[2], c[3]) for c in C], idx=np.concatenate(idx), nor=np.concatenate(nor), two=cond > .5)
            if say: print(f"  {slug:14s} wants {np.round(100*out[slug]['shift'],0)} cm (east, north), agreement {out[slug]['score']:.2f}   " + "  ".join(f"{a} {b:+.2f} ({c})" for a, b, c, *_ in out[slug]["sides"]))
        return out
if __name__ == "__main__":
    z = np.load(sys.argv[1] if len(sys.argv) > 1 else f"{Q}/sfm/cams.npz", allow_pickle=True); Walls().shifts(z["X"][(z["track"] >= 3) & (z["err"] < 1.5)])
