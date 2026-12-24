"""All cameras in one adjustment on the GPU, with the lidar in it (environment: ~/opt/bin/sp).
Reads the photographs, points and verified matches from the COLMAP database that sfm.py importdb wrote, joins matches into tracks,
triangulates, and solves cameras, lenses and points together (Levenberg-Marquardt, points eliminated, conjugate gradients).
Held by: planes of the lidar near the points, survey-frame position of the first solution (softly), photographers standing on the ground.
gba.py [--init cams.npz] [--out cams.npz]"""
import sys, os, json, sqlite3, time, argparse, numpy as np, torch, cv2
from numba import njit
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
Q = os.path.expanduser("~/data/quad"); W = f"{Q}/sfm"; dev = "cuda"; F8 = torch.float64; T0 = time.time()
def say(*a): print(f"[{time.time()-T0:5.0f} s]", *a, flush=True)
def cu(a, d=F8): return torch.as_tensor(np.asarray(a)).to(dev, d)
def expm(w):
    a = w.norm(dim=-1, keepdim=True).clamp(min=1e-12); k = w / a; z = torch.zeros_like(a[..., 0]); K = torch.stack([z, -k[..., 2], k[..., 1], k[..., 2], z, -k[..., 0], -k[..., 1], k[..., 0], z], -1).view(*w.shape[:-1], 3, 3); a = a[..., None]; return torch.eye(3, device=dev, dtype=w.dtype) + torch.sin(a) * K + (1 - torch.cos(a)) * K @ K
@njit(cache=True)
def unite(a, b, img, ni, cap):
    """Joins matches in the order given; a join that would put two points of one photograph into a track is refused."""
    n = len(img); par = np.arange(n); nxt = np.arange(n); size = np.ones(n, np.int32); st = np.full(ni, -1, np.int64); bad = 0
    for k in range(len(a)):
        x = a[k]
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        y = b[k]
        while par[y] != y: par[y] = par[par[y]]; y = par[y]
        if x == y: continue
        if size[x] < size[y]: x, y = y, x
        if size[x] + size[y] > cap: bad += 1; continue
        q = y
        while True:
            st[img[q]] = k; q = nxt[q]
            if q == y: break
        q = x; hit = False
        while True:
            if st[img[q]] == k: hit = True; break
            q = nxt[q]
            if q == x: break
        if hit: bad += 1; continue
        par[y] = x; size[x] += size[y]; t = nxt[x]; nxt[x] = nxt[y]; nxt[y] = t
    for i in range(n):
        x = i
        while par[x] != x: x = par[x]
        par[i] = x
    return par, bad
class Csr:
    """Sparse matrix with a fixed pattern (k entries in every row, columns in cols: rows x k) and its transpose, for fast products."""
    def __init__(s, cols, nc):
        n, k = cols.shape; s.nr, s.nc = n, nc; c = cols.reshape(-1); s.cr = torch.arange(0, n * k + 1, k, device=dev, dtype=torch.int32); s.co = c.to(torch.int32); s.pm = torch.argsort(c, stable=True); s.ct = torch.cat([torch.zeros(1, device=dev, dtype=torch.int64), torch.cumsum(torch.bincount(c, minlength=nc), 0)]).to(torch.int32); s.rt = torch.div(s.pm, k, rounding_mode="floor").to(torch.int32)
    def set(s, v): v = v.reshape(-1).float(); s.A = torch.sparse_csr_tensor(s.cr, s.co, v, (s.nr, s.nc), check_invariants=False); s.B = torch.sparse_csr_tensor(s.ct, s.rt, v[s.pm], (s.nc, s.nr), check_invariants=False)
@njit(cache=True)
def pickt(order, start, oi, ni, per):
    """Longest tracks first, until every photograph has enough."""
    n = np.zeros(ni, np.int32); keep = np.zeros(len(order), np.bool_)
    for p in order:
        lo = 1 << 30
        for k in range(start[p], start[p + 1]): lo = min(lo, n[oi[k]])
        if lo < per:
            keep[p] = True
            for k in range(start[p], start[p + 1]): n[oi[k]] += 1
    return keep
class Scene:
    def __init__(s, init=None):
        c = sqlite3.connect(f"{W}/db.db"); im = c.execute("select image_id, name, camera_id from images order by image_id").fetchall(); s.names = [r[1] for r in im]; ix = {r[0]: k for k, r in enumerate(im)}; cam = c.execute("select camera_id, width, height, params from cameras order by camera_id").fetchall(); cx = {r[0]: k for k, r in enumerate(cam)}; s.K = cu([np.frombuffer(r[3], np.float64) for r in cam]); s.grp = cu([cx[r[2]] for r in im], torch.int64); s.wh = np.array([[cam[cx[r[2]]][1], cam[cx[r[2]]][2]] for r in im]); s.N, s.G = len(im), len(cam)
        kp = {i: np.frombuffer(d, np.float32).reshape(r, w)[:, :2] for i, r, w, d in c.execute("select image_id, rows, cols, data from keypoints where rows > 0")}; n = np.array([len(kp.get(r[0], ())) for r in im]); s.off = np.concatenate([[0], np.cumsum(n)]); s.kp = np.concatenate([kp[r[0]] for r in im if r[0] in kp]).astype(np.float64); s.kimg = np.repeat(np.arange(s.N), n).astype(np.int32); A, B, P, C = [], [], [], []; M = 2147483647
        for pid, r, d in c.execute("select pair_id, rows, data from two_view_geometries where rows >= 15"): b = pid % M; a = (pid - b) // M; x = np.frombuffer(d, np.uint32).reshape(r, 2); A.append(x[:, 0].astype(np.int64) + s.off[ix[a]]); B.append(x[:, 1].astype(np.int64) + s.off[ix[b]]); C.append(r); P.append((ix[a], ix[b]))
        s.a, s.b, s.pair, s.pi = np.concatenate(A), np.concatenate(B), np.array(P), np.repeat(np.arange(len(P)), C); s.R = torch.eye(3, device=dev, dtype=F8).repeat(s.N, 1, 1); s.t = torch.zeros(s.N, 3, device=dev, dtype=F8); s.has = np.zeros(s.N, bool); s.C0 = np.full((s.N, 3), np.nan)
        from bundle import load, names; from sfm import campus_pose
        d = load("iba"); w = np.load(f"{Q}/world_iba.npz"); nn = {n: i for i, n in enumerate(names())}
        for k, n in enumerate(s.names):
            i = nn[n]
            if d["ok"][i]: R, C = campus_pose(d, i, float(w["s"]), w["R"], w["t"]); s.R[k] = cu(R); s.t[k] = cu(-R @ C); s.has[k] = True; s.C0[k] = C
        if init:
            z = np.load(init, allow_pickle=True); j = {str(n): i for i, n in enumerate(z["name"])}
            for k, n in enumerate(s.names):
                if n in j: i = j[n]; s.R[k] = cu(z["R"][i]); s.t[k] = cu(z["t"][i]); s.has[k] = True; s.K[s.grp[k]] = cu(z["K"][i]); s.C0[k] = -z["R"][i].T @ z["t"][i] if np.isnan(s.C0[k]).any() else s.C0[k]
        s.kpg, s.kig = cu(s.kp), cu(s.kimg, torch.int64); say("photographs", s.N, "lenses", s.G, "points", len(s.kp), "pairs", len(s.pair), "matches", len(s.a), "with a first pose", int(s.has.sum()))
    def rays(s):
        """Undistorted image coordinates of every feature."""
        K = s.K[s.grp[s.kig]]; d = (s.kpg - K[:, 1:3]) / K[:, :1]; x = d.clone()
        for _ in range(12): r2 = (x ** 2).sum(1, keepdim=True); x = d / (1 + K[:, 3:4] * r2 + K[:, 4:5] * r2 * r2).clamp(min=.5)
        return x
    def epi(s, ray):
        """Distance in pixels of every match from its epipolar lines, with the present cameras."""
        a, b = cu(s.pair[:, 0], torch.int64), cu(s.pair[:, 1], torch.int64); Rab = s.R[b] @ s.R[a].transpose(1, 2); t = s.t[b] - (Rab @ s.t[a][..., None])[..., 0]; t = t / t.norm(dim=1, keepdim=True).clamp(min=1e-9); z = torch.zeros_like(t[:, 0]); X = torch.stack([z, -t[:, 2], t[:, 1], t[:, 2], z, -t[:, 0], -t[:, 1], t[:, 0], z], 1).view(-1, 3, 3); E = (X @ Rab).float(); out = []; f = s.K[s.grp, 0].float(); ray = ray.float(); one = lambda x: torch.cat([x, torch.ones_like(x[:, :1])], 1)
        for i in range(0, len(s.a), 4000000):
            p = cu(s.pi[i:i + 4000000], torch.int64); xa, xb = one(ray[cu(s.a[i:i + 4000000], torch.int64)]), one(ray[cu(s.b[i:i + 4000000], torch.int64)]); Ep = E[p]; l2 = (Ep @ xa[..., None])[..., 0]; l1 = (Ep.transpose(1, 2) @ xb[..., None])[..., 0]; v = (l2 * xb).sum(1).abs(); out.append(torch.maximum(v / l2[:, :2].norm(dim=1).clamp(min=1e-9) * f[b[p]], v / l1[:, :2].norm(dim=1).clamp(min=1e-9) * f[a[p]]).cpu().numpy())
        return np.concatenate(out)
    def tracks(s, px, minlen=3):
        ray = s.rays(); e = s.epi(ray); ok = s.has[s.pair[s.pi, 0]] & s.has[s.pair[s.pi, 1]] & (e < px); o = np.where(ok)[0]; o = o[np.argsort(e[o], kind="stable")]; par, bad = unite(s.a[o], s.b[o], s.kimg, s.N, 250); u, inv, cnt = np.unique(par, return_inverse=True, return_counts=True); k = cnt[inv] >= minlen; obs = np.where(k)[0]; _, p = np.unique(inv[obs], return_inverse=True); s.ok, s.op = cu(obs, torch.int64), cu(p, torch.int64); s.oi = s.kig[s.ok]; s.M = int(p.max()) + 1; s.X = torch.zeros(s.M, 3, device=dev, dtype=F8); s.ray = ray; say(f"matches kept {100*len(o)/max((s.has[s.pair[s.pi, 0]] & s.has[s.pair[s.pi, 1]]).sum(),1):.1f} %, joins refused {bad}, tracks {s.M}, observations {len(obs)}"); return s
    def thin(s, per=600):
        """A part of the tracks that still gives every photograph enough points: the joint solution needs no more."""
        o = torch.argsort(s.op, stable=True); s.ok, s.oi, s.op = s.ok[o], s.oi[o], s.op[o]; n = torch.bincount(s.op, minlength=s.M).cpu().numpy(); st = np.concatenate([[0], np.cumsum(n)]); rng = np.random.default_rng(0); keep = pickt(np.argsort(-np.minimum(n, 14) - rng.uniform(0, 2, len(n))), st, s.oi.cpu().numpy(), s.N, per); m = np.cumsum(keep) - 1; q = cu(keep[s.op.cpu().numpy()], torch.bool); s.op = cu(m, torch.int64)[s.op[q]]; s.ok, s.oi = s.ok[q], s.oi[q]; s.X = s.X[cu(keep, torch.bool)]; s.M = int(keep.sum()); say(f"thinned to {s.M} tracks, {len(s.oi)} observations"); return s
    def err(s): P = (s.R[s.oi] @ s.X[s.op][..., None])[..., 0] + s.t[s.oi]; z = P[:, 2]; p = P[:, :2] / z.clamp(min=1e-3)[:, None]; r2 = (p ** 2).sum(1, keepdim=True); K = s.K[s.grp[s.oi]]; e = (K[:, :1] * p * (1 + K[:, 3:4] * r2 + K[:, 4:5] * r2 * r2) + K[:, 1:3] - s.kpg[s.ok]).norm(dim=1); return torch.where(z > .3, e, torch.full_like(e, 1e4))
    def triangulate(s, it=12):
        d = torch.cat([s.ray[s.ok], torch.ones(len(s.ok), 1, device=dev, dtype=F8)], 1); d = d / d.norm(dim=1, keepdim=True); d = (s.R[s.oi].transpose(1, 2) @ d[..., None])[..., 0]; C = -(s.R.transpose(1, 2) @ s.t[..., None])[..., 0]; c = C[s.oi]; P = torch.eye(3, device=dev, dtype=F8) - d[:, :, None] * d[:, None]; Pc = (P @ c[..., None])[..., 0]; w = torch.ones(len(d), device=dev, dtype=F8)
        for i in range(it):
            A = torch.zeros(s.M, 3, 3, device=dev, dtype=F8).index_add_(0, s.op, P * w[:, None, None]); b = torch.zeros(s.M, 3, device=dev, dtype=F8).index_add_(0, s.op, Pc * w[:, None]); A = A + 1e-9 * torch.eye(3, device=dev, dtype=F8) * A.diagonal(dim1=1, dim2=2).sum(1).clamp(min=1e-9)[:, None, None]; s.X = torch.linalg.solve(A, b); v = s.X[s.op] - c; D = v.norm(dim=1).clamp(min=.1); a = (P @ v[..., None])[..., 0].norm(dim=1) / D * 1300; back = (v * d).sum(1) <= 0; w = 1 / D ** 2 / (1 + (a / max(6. * .7 ** i, 1.5)) ** 2) ** 2 * torch.where(back, 1e-4, 1.)
        return s
    def prune(s, px, ang=1.5, minlen=3):
        """Drops observations that do not fit and points seen from too narrow an angle."""
        k = s.err() < px
        for _ in range(2):
            n = torch.bincount(s.op[k], minlength=s.M); C = -(s.R.transpose(1, 2) @ s.t[..., None])[..., 0]; v = torch.nn.functional.normalize(C[s.oi] - s.X[s.op], dim=1); m = torch.zeros(s.M, 3, device=dev, dtype=F8).index_add_(0, s.op, v * k[:, None]); m = torch.nn.functional.normalize(m, dim=1); c = torch.ones(s.M, device=dev, dtype=F8).scatter_reduce_(0, s.op, torch.where(k, (v * m[s.op]).sum(1), torch.ones_like(v[:, 0])), "amin"); good = (n >= minlen) & (c < np.cos(np.radians(ang / 2))); k = k & good[s.op]
        q = torch.unique(s.op[k]); m = torch.full((s.M,), -1, device=dev, dtype=torch.int64); m[q] = torch.arange(len(q), device=dev); d = 1 - float(k.double().mean()); s.X = s.X[q]; s.M = len(q); s.ok, s.oi, s.op = s.ok[k], s.oi[k], m[s.op[k]]; return d
    def stats(s, tag): e = s.err(); n = np.bincount(s.oi.cpu().numpy(), minlength=s.N); say(f"{tag}: photos {int((n > 0).sum())} points {s.M} observations {len(e)} per point {len(e)/s.M:.1f}, reprojection median {float(e.median()):.3f} mean {float(e.mean()):.3f} p90 {float(torch.quantile(e[::max(len(e)//4000000,1)], .9)):.3f} px, weakest photos {np.sort(n[n > 0])[:5]}")
    def adjust(s, its=25, soft=1.5, ties=None, prior=None, lens=True, verbose=True, tol=3e-4):
        """ties: (point index, plane point, normal, sigma, reach); prior: (photo index, centre, sigma xyz)."""
        oi, op, g = s.oi, s.op, s.grp[s.oi]; xy = s.kpg[s.ok]; N, G, M = s.N, s.G, s.M; eye3 = torch.eye(3, device=dev, dtype=F8); lam = 1e-4
        if ties is not None: ti, tl, tn, ts, tr = ties
        if prior is not None: pi_, pc, ps = prior
        def parts(R, t, K, X, jac=True):
            P = (R[oi] @ X[op][..., None])[..., 0] + t[oi]; z = P[:, 2].clamp(min=.05); x, y = P[:, 0] / z, P[:, 1] / z; r2 = x * x + y * y; k = K[g]; f = k[:, 0]; D = 1 + k[:, 3] * r2 + k[:, 4] * r2 * r2; r = torch.stack([f * x * D + k[:, 1] - xy[:, 0], f * y * D + k[:, 2] - xy[:, 1]], 1); e2 = (r ** 2).sum(1); c = .5 * soft ** 2 * torch.log1p(e2 / soft ** 2).sum()
            if ties is not None: et = ((X[ti] - tl) * tn).sum(1); c = c + (.5 * tr ** 2 * torch.log1p((et / ts / tr) ** 2)).sum()
            if prior is not None: Cc = -(R[pi_].transpose(1, 2) @ t[pi_][..., None])[..., 0]; ep = (Cc - pc) / ps; c = c + (.5 * 9 * torch.log1p((ep ** 2) / 9)).sum()
            if not jac: return c
            w = 1 / (1 + e2 / soft ** 2); sw = w.sqrt()[:, None, None]; dD = k[:, 3] + 2 * k[:, 4] * r2; A = torch.stack([f * (D + 2 * x * x * dD), f * 2 * x * y * dD, f * 2 * x * y * dD, f * (D + 2 * y * y * dD)], 1).view(-1, 2, 2); o = torch.zeros_like(x); B = torch.stack([1 / z, o, -x / z, o, 1 / z, -y / z], 1).view(-1, 2, 3); Jt = A @ B * sw; px, py, pz = P.unbind(1); S = torch.stack([o, pz, -py, -pz, o, px, py, -px, o], 1).view(-1, 3, 3); Jc = torch.cat([Jt @ S, Jt], 2); Jp = Jt @ R[oi]; Ji = torch.stack([f * x * D, f * x * r2, f * x * r2 * r2, f * y * D, f * y * r2, f * y * r2 * r2], 1).view(-1, 2, 3) * sw; return c, Jc, Jp, Ji, r * sw[..., 0], (et if ties is not None else None), ((ep, R[pi_]) if prior is not None else None)
        R, t, K, X = s.R, s.t, s.K, s.X; k6, k3 = torch.arange(6, device=dev), torch.arange(3, device=dev); two = lambda v: v[:, None].expand(-1, 2, -1).reshape(-1, v.shape[1]); CA = Csr(two(torch.cat([6 * oi[:, None] + k6, 6 * N + 3 * g[:, None] + k3], 1)), 6 * N + 3 * G); CP = Csr(two(3 * op[:, None] + k3), 3 * M)
        for it in range(its):
            c, Jc, Jp, Ji, r, et, pr = parts(R, t, K, X); c = float(c); H = torch.zeros(M, 3, 3, device=dev, dtype=F8).index_add_(0, op, Jp.transpose(1, 2) @ Jp); gp = torch.zeros(M, 3, device=dev, dtype=F8).index_add_(0, op, (Jp * r[..., None]).sum(1)); U = torch.zeros(N, 6, 6, device=dev, dtype=F8).index_add_(0, oi, Jc.transpose(1, 2) @ Jc); gc = torch.zeros(N, 6, device=dev, dtype=F8).index_add_(0, oi, (Jc * r[..., None]).sum(1)); L = torch.zeros(G, 3, 3, device=dev, dtype=F8).index_add_(0, g, Ji.transpose(1, 2) @ Ji); gi = torch.zeros(G, 3, device=dev, dtype=F8).index_add_(0, g, (Ji * r[..., None]).sum(1))
            if ties is not None: wt = 1 / ts ** 2 / (1 + (et / ts / tr) ** 2); H.index_add_(0, ti, wt[:, None, None] * tn[:, :, None] * tn[:, None]); gp.index_add_(0, ti, (wt * et)[:, None] * tn)
            Pu = torch.zeros(N, 6, 6, device=dev, dtype=F8)
            if prior is not None:
                ep, Rp = pr; wp = 1 / (1 + ep ** 2 / 9); A = -(Rp.transpose(1, 2) / ps[..., None]) * wp.sqrt()[..., None]; Pu[pi_, 3:, 3:] += A.transpose(1, 2) @ A; gc[pi_, 3:] += (A * (ep * wp.sqrt())[..., None]).sum(1)
            CA.set(torch.cat([Jc, Ji], 2)); CP.set(Jp); U = U + Pu; reg = torch.tensor([1e3, 1e2, 1e2], device=dev, dtype=F8); ok = False
            for attempt in range(6):
                Hd = H + torch.diag_embed(H.diagonal(dim1=1, dim2=2) * lam + 1e-6); Vi = torch.linalg.inv(Hd); du = U.diagonal(dim1=1, dim2=2) * lam + 1e-3; dl = L.diagonal(dim1=1, dim2=2) * lam + reg * (1 if lens else 1e12); q = (Vi @ gp[..., None])[..., 0]; y = -r + (Jp * q[op][:, None]).sum(-1); bc = torch.zeros(N, 6, device=dev, dtype=F8).index_add_(0, oi, (Jc * y[..., None]).sum(1)); bi = torch.zeros(G, 3, device=dev, dtype=F8).index_add_(0, g, (Ji * y[..., None]).sum(1))
                if prior is not None: bc[pi_, 3:] -= (A * (ep * wp.sqrt())[..., None]).sum(1)
                f4 = torch.float32; vi, pu, du4, dl4 = Vi.to(f4), Pu.to(f4), du.to(f4), dl.to(f4)
                WV = (Jc.transpose(1, 2) @ Jp); Sc = U + torch.diag_embed(du); Sc = Sc.index_add(0, oi, -WV @ Vi[op] @ WV.transpose(1, 2)); Mi = torch.linalg.inv(Sc + 1e-9 * torch.eye(6, device=dev, dtype=F8)).to(f4); Li = torch.linalg.inv(L + torch.diag_embed(dl)).to(f4); del WV
                def mv(a, b):
                    y = CA.A @ torch.cat([a.reshape(-1), b.reshape(-1)]); q = (vi * (CP.B @ y).view(-1, 1, 3)).sum(-1); y = y - CP.A @ q.reshape(-1); z = CA.B @ y; return z[:6 * N].view(-1, 6) + du4 * a + (pu * a[:, None]).sum(-1), z[6 * N:].view(-1, 3) + dl4 * b
                xa, xb = torch.zeros(N, 6, device=dev, dtype=f4), torch.zeros(G, 3, device=dev, dtype=f4); ra, rb = bc.to(f4), bi.to(f4); za, zb = (Mi @ ra[..., None])[..., 0], (Li @ rb[..., None])[..., 0]; pa, pb = za, zb; rz = (ra * za).sum() + (rb * zb).sum(); r0 = float(rz)
                for j in range(120):
                    qa, qb = mv(pa, pb); al = rz / ((pa * qa).sum() + (pb * qb).sum()); xa = xa + al * pa; xb = xb + al * pb; ra = ra - al * qa; rb = rb - al * qb; za, zb = (Mi @ ra[..., None])[..., 0], (Li @ rb[..., None])[..., 0]; n = (ra * za).sum() + (rb * zb).sum(); be = n / rz; rz = n; pa, pb = za + be * pa, zb + be * pb
                    if j % 10 == 9 and float(rz) < 1e-5 * r0: break
                xa, xb = xa.to(F8), xb.to(F8); y = (Jc * xa[oi][:, None]).sum(-1) + (Ji * xb[g][:, None]).sum(-1); dp = -(Vi @ (gp + torch.zeros(M, 3, device=dev, dtype=F8).index_add_(0, op, (Jp * y[..., None]).sum(1)))[..., None])[..., 0]; E = expm(xa[:, :3]); R2 = E @ R; t2 = (E @ t[..., None])[..., 0] + xa[:, 3:]; K2 = K.clone(); K2[:, 0] = K[:, 0] * xb[:, 0].clamp(-.2, .2).exp(); K2[:, 3:] = K[:, 3:] + xb[:, 1:]; X2 = X + dp; c2 = float(parts(R2, t2, K2, X2, False))
                if np.isfinite(c2) and c2 < c: ok = True; break
                lam = max(lam * 8, 1e-6)
            if not ok: break
            R, t, K, X = R2, t2, K2, X2; lam = max(lam / 4, 1e-8); done = (c - c2) / c < tol
            if verbose and (it % 5 == 0 or done): say(f"    step {it}: cost {c:.4g} -> {c2:.4g}, {j+1} inner")
            if done: break
        u, _, v = torch.linalg.svd(R); s.R, s.t, s.K, s.X = u @ v, t, K, X; return s
    def centres(s): return -(s.R.transpose(1, 2) @ s.t[..., None])[..., 0]
    def isolate(s, th=80):
        """Groups of photographs that hang on to the rest by a few matches only are taken out: they may sit in the wrong place (a chapel gable
        looks like a library gable). register() lets them back in when many matches agree."""
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        good = np.bincount(s.pi[s.epi(s.rays()) < 4], minlength=len(s.pair)); k = (good >= th) & s.has[s.pair[:, 0]] & s.has[s.pair[:, 1]]; g = coo_matrix((np.ones(k.sum()), (s.pair[k, 0], s.pair[k, 1])), (s.N, s.N)); _, l = connected_components(g, False); u, m = np.unique(l[s.has], return_counts=True); keep = u[m.argmax()]; out = s.has & (l != keep); s.sus = getattr(s, "sus", np.zeros(s.N, bool)) | out; s.has &= ~out; say(f"taken out: {int(out.sum())} loosely tied photographs in {len(u)-1} groups, largest {np.sort(m)[::-1][1:6].tolist()}")
    def register(s, minn=30):
        """Pose of photographs the 2011 solution lost, from matches to photographs that already have points."""
        ptr = np.full(len(s.kp), -1, np.int64); ptr[s.ok.cpu().numpy()] = s.op.cpu().numpy(); X = s.X.cpu().numpy(); ray = s.rays().cpu().numpy(); new = 0
        ha, hb = s.has[s.pair[s.pi, 0]], s.has[s.pair[s.pi, 1]]; e1 = np.where(~ha & hb)[0]; e2 = np.where(ha & ~hb)[0]; me = np.concatenate([s.a[e1], s.b[e2]]); ot = np.concatenate([s.b[e1], s.a[e2]]); q = ptr[ot] >= 0; me, pt = me[q], ptr[ot[q]]; key = me * (s.M + 1) + pt; key, cnt = np.unique(key, return_counts=True); me, pt = key // (s.M + 1), key % (s.M + 1); o = np.lexsort((-cnt, me)); me, pt = me[o], pt[o]; me, first = np.unique(me, return_index=True); pt = pt[first]; img = s.kimg[me]
        for i in np.unique(img):
            k = img == i
            if k.sum() < minn: continue
            f = float(s.K[s.grp[i], 0]); r, rv, tv, inl = cv2.solvePnPRansac(X[pt[k]], ray[me[k]], np.eye(3), None, iterationsCount=3000, reprojectionError=8. / f, confidence=.9999, flags=cv2.SOLVEPNP_AP3P)
            hard = getattr(s, "sus", None) is not None and s.sus[i]
            if not r or inl is None or len(inl) < (100 if hard else minn) or len(inl) < (.5 if hard else .25) * k.sum(): continue
            inl = inl[:, 0]; rv, tv = cv2.solvePnPRefineLM(X[pt[k]][inl], ray[me[k]][inl], np.eye(3), None, rv, tv); s.R[i] = cu(cv2.Rodrigues(rv)[0]); s.t[i] = cu(tv[:, 0]); s.has[i] = True; new += 1
        say("registered", new, "more photographs, still without a pose", int((~s.has).sum())); return new
class Land:
    """Lidar planes and ground."""
    def __init__(s):
        from align_lidar import lidar, planes, DTM; from scipy.spatial import cKDTree; L, K = lidar(); T, N, th, wd = planes(L); q = (th < .05) & (wd > .15); s.L, s.N = L[q], N[q]; s.T = cKDTree(s.L); s.dtm = DTM(); say("lidar planes", len(s.L))
    def ties(s, X, reach, sn=.04):
        X = X.cpu().numpy(); h = X[:, 2] - s.dtm(X[:, 0], X[:, 1]); d, j = s.T.query(X, distance_upper_bound=reach, workers=-1); ok = np.isfinite(d); e = np.zeros(len(X)); e[ok] = ((X[ok] - s.L[j[ok]]) * s.N[j[ok]]).sum(1); up = np.zeros(len(X), bool); up[ok] = np.abs(s.N[j[ok]][:, 2]) > .97; gr = ok & up & (np.abs(h) < reach); hi = ok & (h > 2.); k = np.where(gr | hi)[0]; g = gr[k]; s.mis = (np.median(np.abs(e[hi & ~up])), np.median(np.abs(e[gr])), int(hi.sum()), int(gr.sum())); return cu(k, torch.int64), cu(s.L[j[k]]), cu(s.N[j[k]]), cu(np.where(g, .1, sn) * np.sqrt(np.where(g, max(g.sum() / 20000, 1), max((~g).sum() / 60000, 1)))), cu(np.full(len(k), max(reach / sn / 6, 1.)))
    def anchors(s, X, T=None, verbose=True):
        """Every building moves as a whole towards the lidar returns on its walls (check_walls.py); joined to the ties T."""
        from check_walls import Walls
        if not hasattr(s, "w"): s.w = Walls()
        x = X.cpu().numpy(); A = []; s.want = {}
        for n, b in s.w.shifts(x, verbose).items(): k, nn = b["idx"], np.concatenate([b["nor"], np.zeros((len(b["nor"]), 1))], 1); cnt = {}; _, inv, c = np.unique(nn.round(3), axis=0, return_inverse=True, return_counts=True); A.append((k, x[k] + [*b["shift"], 0], nn, .05 * np.sqrt(np.maximum(c[inv.reshape(-1)] / 300, 1)))); s.want[n] = b["shift"]
        if not A: return T
        U = (cu(np.concatenate([a[0] for a in A]), torch.int64), cu(np.concatenate([a[1] for a in A])), cu(np.concatenate([a[2] for a in A])), cu(np.concatenate([a[3] for a in A])), cu(np.full(sum(len(a[0]) for a in A), 8.))); return U if T is None else tuple(torch.cat([p, q]) for p, q in zip(T, U))
def holds(s, land, sig=(.5, .5)):
    C = s.centres().cpu().numpy(); C0 = np.where(np.isnan(s.C0), C, s.C0); g = land.dtm(C[:, 0], C[:, 1]); h = C[:, 2] - g; eye = (h > .5) & (h < 3.2); k = np.where(s.has)[0]; z = np.where(eye, g + 1.68, C0[:, 2]); return cu(k, torch.int64), cu(np.stack([C0[k, 0], C0[k, 1], z[k]], 1)), cu(np.stack([np.full(len(k), sig[0]), np.full(len(k), sig[1]), np.where(eye[k], .22, .8)], 1))
def main():
    a = argparse.ArgumentParser(); a.add_argument("--init"); a.add_argument("--out", default="cams.npz"); a.add_argument("--rgb", type=int, default=1); a.add_argument("--per", type=int, default=600); a.add_argument("--quick", action="store_true", help="the first solution is already good: only the lidar rounds"); a = a.parse_args(); s = Scene(a.init); land = Land(); tr = lambda px, first, ang=1.: (s.tracks(px).triangulate(), s.prune(first, ang), s.thin(a.per))
    if not a.quick:
        tr(14 if not a.init else 6, 40 if not a.init else 12, .8); s.stats("first tracks"); s.adjust(15, 6. if not a.init else 3., None, holds(s, land), lens=False); s.adjust(15, 3., None, holds(s, land)); s.prune(12); s.stats("rough"); s.isolate(); tr(6, 16)
        for r in range(4):
            if s.register() < 3: break
            tr(6, 16); s.adjust(12, 3., None, holds(s, land)); s.stats("after registering")
        tr(4, 10); s.adjust(15, 2., None, holds(s, land)); s.prune(4); s.stats("second tracks"); tr(2.5, 6, 1.2); s.adjust(15, 1.2, None, holds(s, land)); s.prune(3, 1.2); s.stats("third tracks")
    else: tr(3., 6, 1.2); s.stats("tracks")
    for i, reach in enumerate((1.2, 1., .8, .6, .45, .35, .3, .3, .25, .25)[3 if a.quick else 0:]):
        T = land.anchors(s.X, land.ties(s.X, reach), i % 3 == 0); m = land.mis; s.adjust(8, 1.2, T, holds(s, land), verbose=False); s.prune(3, 1.2) if i in (4, 8) else None; say(f"lidar reach {reach}: ties {m[2]} on buildings {m[3]} on the ground, misfit before {m[0]:.3f} and {m[1]:.3f} m; buildings wanted {({k: (100 * v).round().tolist() for k, v in land.want.items()})}")
        if i == (2 if a.quick else 5): tr(2., 5, 1.2)
    s.adjust(25, 1., land.anchors(s.X, land.ties(s.X, .25)), holds(s, land)); s.prune(2.5, 1.2); s.stats("final, thinned"); s.tracks(2.).triangulate(20); s.prune(2., 1.2); s.stats("final, all tracks"); check(s, land); save(s, a.out, a.rgb)
def check(s, land):
    C = s.centres().cpu().numpy(); k = np.where(s.has)[0]; h = C[k, 2] - land.dtm(C[k, 0], C[k, 1]); say("camera height over ground p5/10/50/90/95", np.percentile(h, [5, 10, 50, 90, 95]).round(2), "moved from the first solution, median", np.nanmedian(np.linalg.norm(C[k] - s.C0[k], axis=1)).round(3)); from bundle import names; NN = names(); g = np.load(f"{Q}/gpsfit_iba.npz"); gps = {NN[i]: v for i, v in zip(g["idx"], g["H"])}; v = np.array([C[i, :2] - gps[s.names[i]] for i in k if s.names[i] in gps])
    land.w.shifts(s.X.cpu().numpy())
    if len(v): m = np.median(v, 0); e = np.hypot(*(v - m).T); say(f"survey GPS: {len(v)} photographs, common offset {m.round(3)} m, spread about it median {np.median(e):.3f} p90 {np.percentile(e, 90):.3f} m")
    X = s.X.cpu().numpy(); hh = X[:, 2] - land.dtm(X[:, 0], X[:, 1]); d, j = land.T.query(X, distance_upper_bound=.8, workers=-1); q = np.isfinite(d) & (hh > 2.5); X, j = X[q], j[q]; n = land.N[j]; e = ((X - land.L[j]) * n).sum(1); print("building: points near the lidar, shift still wanted in cm (east, north, up), median misfit cm")
    for b in json.load(open(f"{Q}/footprints.json")):
        r = np.array(b["ring"]); m = (X[:, 0] > r[:, 0].min() - 1) & (X[:, 0] < r[:, 0].max() + 1) & (X[:, 1] > r[:, 1].min() - 1) & (X[:, 1] < r[:, 1].max() + 1)
        if m.sum() < 120 or not b["name"]: continue
        w = np.ones(m.sum())
        for _ in range(30): x = np.linalg.lstsq(np.vstack([n[m] * w[:, None], np.eye(3) * .5]), np.concatenate([-e[m] * w, np.zeros(3)]), rcond=None)[0]; w = 1 / (1 + ((e[m] + n[m] @ x) / .08) ** 2)
        print(f"  {b['name'][:26]:26s} {m.sum():6d} {np.round(100*x,1)} {100*np.median(np.abs(e[m])):.1f}")
def save(s, out, rgb=True):
    n = np.bincount(s.oi.cpu().numpy(), minlength=s.N); k = np.where(s.has & (n >= 40))[0]; e = s.err(); m = torch.zeros(s.M, device=dev, dtype=F8).index_add_(0, s.op, e) / torch.bincount(s.op, minlength=s.M); col = np.full((s.M, 3), 128, np.uint8)
    if rgb:
        from concurrent.futures import ThreadPoolExecutor; ok, oi, op = (v.cpu().numpy() for v in (s.ok, s.oi, s.op)); o = np.argsort(oi, kind="stable"); b = np.searchsorted(oi[o], np.arange(s.N + 1)); C = np.zeros((s.M, 3)); c = np.zeros(s.M)
        def one(i):
            q = o[b[i]:b[i + 1]]
            if not len(q): return None
            im = cv2.imread(f"{Q}/img/{s.names[i]}", cv2.IMREAD_REDUCED_COLOR_2 | cv2.IMREAD_IGNORE_ORIENTATION); p = (s.kp[ok[q]] / 2).astype(int); return op[q], im[p[:, 1].clip(0, im.shape[0] - 1), p[:, 0].clip(0, im.shape[1] - 1), ::-1]
        with ThreadPoolExecutor(16) as ex:
            for r in ex.map(one, range(s.N)):
                if r: C[r[0]] += r[1]; c[r[0]] += 1
        col = (C / np.maximum(c, 1)[:, None]).round().astype(np.uint8)
    np.savez(f"{W}/{out}", name=np.array([s.names[i] for i in k]), K=s.K[s.grp].cpu().numpy()[k], R=s.R.cpu().numpy()[k], t=s.t.cpu().numpy()[k], wh=s.wh[k], X=s.X.cpu().numpy(), rgb=col, err=m.cpu().numpy(), track=torch.bincount(s.op, minlength=s.M).cpu().numpy(), nobs=n[k]); say("wrote", out, len(k), "cameras", s.M, "points")
if __name__ == "__main__": main()
