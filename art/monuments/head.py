"""Clean anatomical head fitted to a statue's measured surface. Forge: $GEO art/monuments/head.py white -> ~/scratch/monuments/white_head.npz
Base mesh and shape targets: MakeHuman (CC0). 1 place it by the features triangulated from photographs, 2 solve for the shape targets so that skin lies on the
measured face (forehead, brows, eyes, nose, cheeks, ears; hair and beard only push from outside), 3 let the rest bend smoothly onto the measurement."""
import glob, json, os, sys
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
from scipy.spatial import cKDTree
import trimesh
H = os.path.expanduser('~'); W = f'{H}/scratch/monuments'; MH = f'{H}/data/makehuman'; w = sys.argv[1]
CFG = dict(white=dict(fwd=(-1, 0, 0), left=(0, -1, 0), src=f'{W}/white_c3.npz', old=1., skin=dict(brow=.02), beard=.0))[w]


def base():
    V, F, g, cur = [], [], {}, None
    for l in open(f'{MH}/base.obj'):
        if l[:2] == 'v ': V.append([float(x) for x in l.split()[1:4]])
        elif l[:2] == 'g ': cur = l.split()[1]
        elif l[:2] == 'f ':
            q = [int(x.split('/')[0]) - 1 for x in l.split()[1:]]; g.setdefault(cur, []).append(q)
    return np.array(V), g


def target(f, n):
    D = np.zeros((n, 3))
    for l in open(f):
        if l[0] in '#\n' or not l.strip(): continue
        a = l.split(); D[int(a[0])] = [float(x) for x in a[1:4]]
    return D


V0, G = base(); n = len(V0); V0 = V0 + CFG['old'] * (target(f'{MH}/t/macrodetails__caucasian-male-old.target', n) + target(f'{MH}/t/macrodetails__universal-male-old-averagemuscle-averageweight.target', n)); body = G['body']; T = np.array([t for q in body for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]); er, el = [np.unique(np.concatenate([np.array(q) for q in G[k]])) for k in ('helper-r-eye', 'helper-l-eye')]
eye = {k: V0[i][V0[i][:, 2] > np.percentile(V0[i][:, 2], 92)].mean(0) for k, i in (('eye_r', er), ('eye_l', el))}; ey = (eye['eye_r'] + eye['eye_l']) / 2; ip = np.linalg.norm(eye['eye_r'] - eye['eye_l']); used = np.unique(T); hd = used[V0[used, 1] > ey[1] - 3.4 * ip]; print('eyes', np.round(ey, 2), 'apart', round(ip, 3), 'head vertices', len(hd))
mid = hd[(abs(V0[hd, 0]) < .12 * ip)]; front = mid[V0[mid, 2] > ey[2]]; q = front[(V0[front, 1] < ey[1] - .3 * ip) & (V0[front, 1] > ey[1] - 1.2 * ip)]; nose = q[V0[q, 2].argmax()]; q = front[abs(V0[front, 1] - ey[1] + .02 * ip) < .12 * ip]; nas = q[V0[q, 2].argmin()]
def ear(s): k = hd[(V0[hd, 0] * s > .98 * ip) & (abs(V0[hd, 1] - ey[1]) < 1.0 * ip) & (V0[hd, 2] < ey[2] - .55 * ip)]; k = k[V0[k, 0] * s > np.percentile(V0[k, 0] * s, 45)]; return k[V0[k, 1].argmax()], k[V0[k, 1].argmin()]
(rt, rl), (lt, ll) = ear(-1), ear(1); LM = json.load(open(f'{W}/{w}_landmarks.json')); pairs = [('eye_r', eye['eye_r'], 2), ('eye_l', eye['eye_l'], 2), ('nose', V0[nose], 2), ('nasion', V0[nas], 2), ('ear_r_top', V0[rt], .6), ('ear_r_lobe', V0[rl], .6), ('ear_l_top', V0[lt], .6), ('ear_l_lobe', V0[ll], .6)]
A, B, wt = np.array([p[1] for p in pairs]), np.array([LM[p[0]] for p in pairs]), np.array([p[2] for p in pairs])
def simil(A, B, w): w = w / w.sum(); a, b = w @ A, w @ B; U, S, Vt = np.linalg.svd(((B - b) * w[:, None]).T @ (A - a)); D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))]); R = U @ D @ Vt; s = (S * np.diag(D)).sum() / (w @ ((A - a) ** 2).sum(1)); return s, R, b - s * R @ a
s, R, t = simil(A, B, wt); print('scale', round(s * 10, 3), 'times life | misses mm', dict(zip([p[0] for p in pairs], np.round(np.linalg.norm(s * A @ R.T + t - B, axis=1) * 1000, 1))))
# measured skin
d = np.load(CFG['src']); M = trimesh.Trimesh(d['V'], d['F'], process=False); X, Nx, sure = M.vertices.view(np.ndarray), M.vertex_normals.view(np.ndarray), d['sure']; c = np.array(LM['nasion']); u = (np.array(LM['eye_r']) - LM['eye_l']); u /= np.linalg.norm(u); f = R @ [0, 0, 1.]; up = R @ [0, 1., 0]; e = ip * s; rel = X - c; y, z, x = rel @ up / e, rel @ f / e, rel @ u / e                                                      # in eye distances: up, forward, his right
lid = np.minimum(((x - .5) / .42) ** 2, ((x + .5) / .42) ** 2) + ((y - .02) / .24) ** 2 < 1; nosek = (abs(x) < .34) & (y > -.80) & (y < .1) & (z > -.25); face = (sure > .4) & (((y > -.52) & (y < .95) & (z > -1.35) & (abs(x) < 1.05)) | nosek) & ~lid; ears = (sure > .35) & (abs(x) > 1.0) & (abs(x) < 1.62) & (y > -1.1) & (y < .55) & (z > -2.2) & (z < -.8); S = np.nonzero(face | ears)[0]; print('measured face', face.sum(), 'ears', ears.sum())
names = [f for f in sorted(glob.glob(f'{MH}/t/*.target')) if 'macrodetails' not in f and not any(k in f for k in ('neck-double', 'mouth-angles', 'ears-shape'))]; K = np.stack([target(f, n)[hd] for f in names]); k = np.abs(K).max((1, 2)) > 1e-4; K = K[k]; names = [f.split('/')[-1][:-7] for f, q in zip(names, k) if q]; print('shape targets', len(K)); H0 = V0[hd]; ix = -np.ones(n, int); ix[hd] = np.arange(len(hd)); TT = ix[T]; TT = TT[(TT >= 0).all(1)]; co = np.zeros(len(K)); rg = np.random.default_rng(1)
for it in range(26):
    P = H0 + np.tensordot(co, K, 1); Q = s * P @ R.T + t; m = trimesh.Trimesh(Q, TT, process=False); nn = m.vertex_normals; k = rg.choice(S, min(9000, len(S)), replace=False); D, j = cKDTree(Q).query(X[k]); ok = (D < (.045 if it < 6 else .022)) & ((nn[j] * Nx[k]).sum(1) > .35); k, j = k[ok], j[ok]; r = ((X[k] - Q[j]) * nn[j]).sum(1); wr = 1 / (1 + (r / .006) ** 2)
    J = np.einsum('pic,ic->pi', s * K[:, j] @ R.T, nn[j]).T; Jr = np.c_[np.cross(Q[j] - c, nn[j]), nn[j], ((Q[j] - c) * nn[j]).sum(1)]; full = np.c_[J, Jr]; ln = [('nose', nose), ('nasion', nas)]; reg = np.r_[np.full(len(K), .10 if it < 12 else .045), [1e-3] * 7]; A_ = full.T * wr @ full + np.diag((reg * .05) ** 2 * len(k)); b_ = full.T * wr @ r - np.r_[co * (reg[:len(K)] * .05) ** 2 * len(k), np.zeros(7)]; x_ = np.linalg.solve(A_, b_); co = np.clip(co + .7 * x_[:len(K)], -.15, 1.0); w3, dt, ds = x_[-7:-4] * .7, x_[-4:-1] * .7, x_[-1] * .7; Om = np.array([[0, -w3[2], w3[1]], [w3[2], 0, -w3[0]], [-w3[1], w3[0], 0]]); dR = np.linalg.qr(np.eye(3) + Om)[0]; dR *= np.sign(np.diag(dR)); t = (1 + ds) * dR @ (t - c) + c + dt; R = dR @ R; s *= 1 + ds
    if it % 5 == 0 or it == 25: print('round', it, 'pairs', len(k), 'median mm', round(float(np.median(abs(r))) * 1000, 2), 'scale', round(s * 10, 3))
print('strongest', sorted([(round(float(v), 2), a) for v, a in zip(co, names) if abs(v) > .35], key=lambda q: -abs(q[0]))[:14]); P = H0 + np.tensordot(co, K, 1); Q = s * P @ R.T + t
# smooth bending onto the measurement
E = np.unique(np.sort(np.concatenate([TT[:, [0, 1]], TT[:, [1, 2]], TT[:, [2, 0]]]), 1), axis=0); L = sp.coo_matrix((np.ones(len(E) * 2), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (len(Q), len(Q))).tocsr(); L = sp.diags(np.ravel(L.sum(1))) - L; L = sp.diags(1 / np.maximum(L.diagonal(), 1)) @ L; tr = cKDTree(X[S]); q0 = (Q - c) @ np.array([u, up, f]).T / e; free = 1. - np.clip(1.6 - np.sqrt(np.minimum(((q0[:, 0] - .5) / .40) ** 2, ((q0[:, 0] + .5) / .40) ** 2) + ((q0[:, 1] - .02) / .24) ** 2), 0, 1)          # lids stay as the anatomy has them
for it in range(5):
    m = trimesh.Trimesh(Q, TT, process=False); nn = m.vertex_normals; D, j = tr.query(Q, 12); w_ = np.exp(-(D / .006) ** 2) * ((nn[:, None] * Nx[S][j]).sum(2) > .5); den = w_.sum(1) * free; r = (((X[S][j] - Q[:, None]) * nn[:, None]).sum(2) * w_).sum(1) / np.maximum(den, 1e-9); conf = np.clip(den / 1.5, 0, 1) * (abs(r) < .012); C = sp.diags(conf * 1.0); dsp = sl.spsolve((C + 26 * L.T @ L + 1e-4 * sp.eye(len(Q))).tocsc(), C @ (nn * r[:, None])); Q = Q + dsp
D, _ = tr.query(Q); print('after bending: median distance of skin near the measurement mm', round(float(np.median(D[D < .015])) * 1000, 2)); eb = {k: s * ((V0[i] - V0[i].mean(0)) @ R.T) + (Q[cKDTree(s * P @ R.T + t).query(s * V0[i].mean(0) @ R.T + t)[1]] - (s * P @ R.T + t)[cKDTree(s * P @ R.T + t).query(s * V0[i].mean(0) @ R.T + t)[1]]) + s * V0[i].mean(0) @ R.T + t for k, i in (('r', er), ('l', el))}
ef = {k: np.array([t_ for q in G[g] for t_ in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]) for k, g in (('r', 'helper-r-eye'), ('l', 'helper-l-eye'))}; VV, FF = [Q], [TT]
for k, i in (('r', er), ('l', el)): o = sum(map(len, VV)); jx = -np.ones(n, int); jx[i] = np.arange(len(i)); VV.append(eb[k]); FF.append(jx[ef[k]] + o)
np.savez_compressed(f'{W}/{w}_head.npz', V=np.concatenate(VV).astype('f4'), F=np.concatenate(FF).astype('i4'), skin=len(Q), eyes=np.array([eb['r'].mean(0), eb['l'].mean(0)]), R=R, s=s, t=t, frame=np.array([c, u, up, f]), e=e); print('saved', len(Q), 'skin vertices')
