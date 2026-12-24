"""Sculpts the likeness on a fitted head: brows, eyes, moustache, beard, hair with a parting; strands follow their growth. Forge: $GEO art/monuments/face.py white
Works in eye distances from the root of the nose: x to his right, y up, z forward. Writes <which>_headfine.npz (about 1.5 mm between points)."""
import os, sys, numpy as np, trimesh, scipy.sparse as sp
from scipy.spatial import cKDTree
W = os.path.expanduser('~/scratch/monuments'); w = sys.argv[1]; d = np.load(f'{W}/{w}_head.npz'); ns = int(d['skin']); e = float(d['e']); c, u, up, f = d['frame']; B = np.array([u, up, f]); S = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); r = np.random.default_rng(1915); g = lambda v, m, s: np.exp(-((v - m) / s) ** 2)
P = (d['V'][:ns] - c) @ B.T / e; F = d['F'][(d['F'] < ns).all(1)]; m = trimesh.Trimesh(P, F, process=False); m.update_faces((m.triangles_center[:, 1] > -3.0)); m.remove_unreferenced_vertices()
for k in range(3):                                                                                                                                        # smooth subdivision where detail will live
    V_, F_ = trimesh.remesh.subdivide(m.vertices, m.faces); m = trimesh.Trimesh(V_, F_, process=False); trimesh.smoothing.filter_taubin(m, lamb=.5, nu=-.52, iterations=6 if k < 2 else 3)
V, F = np.array(m.vertices), np.array(m.faces); N = np.array(m.vertex_normals); x, y, z = V.T; print('points', len(V), 'spacing mm', round(float(np.median(m.edges_unique_length)) * e * 1000, 2))
Q = dict(white=dict(beard=1., chinlow=-2.42, part=-.30))[w]; ax = abs(x)
# --- flow of hair and beard, tangent to the skin
flow = np.zeros_like(V); chin = y < -.62
bd = np.stack([.55 * np.sign(x) * S(.1, 1.0, ax), -np.ones_like(x), .25 * S(-1.2, -2.2, y)], 1); px = Q['part']; hr = np.stack([np.where(x > px, 1.0, -1.0) * (.9 - .3 * S(.6, 1.2, ax)), -.25 - 1.1 * S(.75, 1.15, ax), -.75 - .4 * S(.2, -1.2, z)], 1); flow = np.where(chin[:, None], bd, hr); flow -= N * (flow * N).sum(1, keepdims=True); flow /= np.maximum(np.linalg.norm(flow, axis=1, keepdims=True), 1e-9)
ed = m.edges_unique; E = np.r_[ed, ed[:, ::-1]]; dv = V[E[:, 1]] - V[E[:, 0]]; L = np.linalg.norm(dv, axis=1); al = abs((dv * flow[E[:, 0]]).sum(1)) / np.maximum(L, 1e-9); wt = np.exp(-((1 - al) / .06)); A = sp.coo_matrix((wt, (E[:, 0], E[:, 1])), (len(V), len(V))).tocsr() + sp.eye(len(V)) * .3; A = sp.diags(1 / np.ravel(A.sum(1))) @ A; iso = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (len(V), len(V))).tocsr() + sp.eye(len(V)); iso = sp.diags(1 / np.ravel(iso.sum(1))) @ iso
def strands(n_iso, n_flow, seed):
    """Noise drawn out along the growth, unit spread."""
    a = np.random.default_rng(seed).normal(size=len(V))
    for _ in range(n_iso): a = iso @ a
    for _ in range(n_flow): a = A @ a
    a -= a.mean(); return a / a.std()
def blur(a, n):
    for _ in range(n): a = iso @ a
    return a
clump, lock, hair_ = strands(26, 90, 1), strands(7, 60, 2), strands(1, 26, 3); st = lambda k1, k2, k3: k1 * np.tanh(clump * .9) + k2 * np.tanh(lock) + k3 * np.clip(hair_, -2, 2); H = np.zeros(len(V))
# --- brows, eye sockets, folds of an old face
brow = sum(np.exp(-((ax - .52) / .42) ** 4) * g(y, .335 - .10 * (ax - .45) ** 2 * 2, .085) for _ in (0,)) * (z > -.6); H += .075 * brow * (1 + .35 * np.clip(lock, -1.2, 1.2)); H += .02 * g(ax, .13, .06) * g(y, .24, .12) * (z > -.5)
H -= .030 * g(ax, .56, .33) * g(y, -.27, .055) * (z > -.75); H -= .018 * g(ax, .12, .035) * g(y, .22, .10) * (z > -.5)                                 # bags under the eyes, frown lines
nl = ax - (.27 + .42 * np.clip((-.55 - y) / .55, 0, 1)); H -= .040 * g(nl, 0, .05) * S(-.42, -.6, y) * S(-1.25, -1.05, y) * (z > -.8); H -= .012 * sum(g(y, h + .03 * np.sin(x * 3), .02) for h in (.62, .74, .87)) * (ax < .6) * (z > -.7)
# --- moustache: two sweeps from under the nose, drooping past the corners of the mouth
mu = np.clip(ax / .60, 0, 1.2); my = -.905 - .20 * mu ** 1.6; M = np.exp(-((y - my) / (.115 * (1 - .35 * mu))) ** 2) * S(.80, .52, ax) * (z > -.75) * (1 - .35 * g(ax, 0, .05)); H += M * (.155 + st(.018, .028, .012))
# --- beard: starts at the lower lip and along the jaw, fullest at the chin
jaw = -.62 - .55 * S(1.25, .55, ax); up_ = S(jaw + .02, jaw - .30, y) * S(-2.55, -1.6, z * 0 - 1.0); lip = 1 - .92 * np.exp(-(ax / .33) ** 4 - ((y + 1.17) / .10) ** 2); side = S(-1.75, -1.0, z); under = S(-2.9, -2.35, y); be = np.clip(up_ * side * lip, 0, 1) * (y > -2.75); thick = .20 + .42 * S(-1.15, -1.85, y) * S(1.25, .25, ax); H += be * (thick + st(.055, .050, .020)) * Q['beard']
# --- hair: parted on his left, brushed across the crown, longer and wavier behind and over the ears
line = .98 + .34 * S(.0, .9, x - px) * 0 + .10 * np.cos(x * 2.2) - .30 * S(.55, 1.02, ax); hz = z - (.10 - .9 * S(.55, 1.05, ax)); cap = S(line - .03, line + .22, y - np.minimum(hz * .55, 0)) ; ear = np.exp(-((ax - 1.32) / .30) ** 4 - ((y + .28) / .55) ** 4 - ((z + 1.55) / .48) ** 4); nape = S(-1.35, -.95, y) * S(-1.35, -1.8, z); hairm = np.clip(np.maximum(cap, nape) * (1 - np.clip(ear * 1.6, 0, 1)), 0, 1) * (y > -1.4)
top = .13 + .13 * S(.9, 1.35, y) * S(-1.2, .1, z) + .12 * S(.5, 1.1, ax) * S(-.6, .6, y); ridge = .10 * np.exp(-((x - px - .10) / .13) ** 2) * S(.8, 1.2, y) * S(-1.6, -.2, z) - .11 * g(x, px, .035) * S(.8, 1.1, y) * S(-1.7, -.4, z); H += hairm * (top + st(.050, .055, .020)) + hairm * ridge
H = np.where(hairm + be + M + brow > .02, blur(H, 1) * .5 + H * .5, blur(H, 2)); D = N.copy(); down = np.array([0, -1., .12]); D[be > .3] = (N * .62 + down * .55 * S(-1.3, -2.0, y)[:, None])[be > .3]; D /= np.linalg.norm(D, axis=1, keepdims=True); V2 = V + D * H[:, None]
ey = [((q - c) @ B.T) / e for q in d['eyes']]; out, ff = [V2], [F]; o = len(V2)
for q in ey:                                                                                                                                                 # eyeballs with a cut iris and pupil, as bronze eyes have
    s = trimesh.creation.icosphere(subdivisions=5, radius=1.); v = np.array(s.vertices); rr = np.hypot(v[:, 0], v[:, 1]); fr = v[:, 2] > 0; k = 1 - .10 * fr * (np.exp(-((rr - .47) / .035) ** 2) * .5) - fr * .20 * S(.27, .17, rr) + fr * .05 * np.exp(-((v[:, 0] + .10) ** 2 + (v[:, 1] - .12) ** 2) / .004); out.append(v * k[:, None] * R_EYE + q if False else v * k[:, None] * .205 + q); ff.append(np.array(s.faces) + o); o += len(v)
V3 = np.concatenate(out) * e @ B + c; np.savez_compressed(f'{W}/{w}_headfine.npz', V=V3.astype('f4'), F=np.concatenate(ff).astype('i4'), hair=np.concatenate([np.maximum(np.maximum(hairm, be), M), np.zeros(o - len(V2))]).astype('f4')); print('saved', len(V3))
