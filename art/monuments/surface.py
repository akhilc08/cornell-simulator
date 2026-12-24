"""Measured cloud of a statue -> clean surface in the statue's own frame. Runs on the darkroom, only geometry leaves it.
   ~/opt/bin/sf surface.py white cloud.ply[,cloud2.ply] out_prefix [depth]
Frame: origin on the middle of the plinth's top, axes along the plinth (x east, y north for both statues), metres.
Steps: find the plinth's four faces and its top, turn and shift, drop strays, thin, screened Poisson, cut what no photograph saw."""
import sys, os, numpy as np, pycolmap
from scipy.spatial import cKDTree
DIE = dict(white=dict(z=(247.4, 248.2), size=(1.853, 1.430), top=.10, keep=((-1.3, 1.15), (-.95, .95), (-.06, 2.5))), ezra=dict(given=True, z=(243.2, 243.9), size=(2.4, 3.0), top=.35, keep=((-1.4, 1.4), (-1.3, 1.3), (-.05, 3.0))))


def read(f):
    b = open(f, 'rb').read(); h, d = b.split(b'end_header\n', 1); L = h.decode().split('\n'); n = int([l for l in L if l.startswith('element vertex')][0].split()[-1]); t = dict(float='f4', uchar='u1', double='f8', int='i4', float32='f4', uint8='u1', int32='i4'); P, on = [], False
    for l in L:
        if l.startswith('element'): on = 'vertex' in l
        if on and l.startswith('property') and 'list' not in l: P.append((l.split()[2], '<' + t[l.split()[1]]))
    a = np.frombuffer(d, np.dtype(P), n); return np.stack([a['x'], a['y'], a['z']], 1).astype(float), np.stack([a['nx'], a['ny'], a['nz']], 1).astype(float)


def write(f, X, N):
    a = np.zeros(len(X), dtype=[(k, '<f4') for k in ('x', 'y', 'z', 'nx', 'ny', 'nz')] + [(k, 'u1') for k in ('red', 'green', 'blue')])
    for i, k in enumerate(('x', 'y', 'z')): a[k] = X[:, i]; a['n' + k] = N[:, i]
    a['red'] = a['green'] = a['blue'] = 128
    open(f, 'wb').write(('ply\nformat binary_little_endian 1.0\nelement vertex %d\n' % len(X) + ''.join(f'property float {k}\n' for k in ('x', 'y', 'z', 'nx', 'ny', 'nz')) + ''.join(f'property uchar {k}\n' for k in ('red', 'green', 'blue')) + 'end_header\n').encode() + a.tobytes())


def mesh_in(f):
    b = open(f, 'rb').read(); h, d = b.split(b'end_header\n', 1); L = h.decode().split('\n'); nv = int([l for l in L if l.startswith('element vertex')][0].split()[-1]); nf = int([l for l in L if l.startswith('element face')][0].split()[-1]); P, on = [], False; t = dict(float='f4', uchar='u1', double='f8', int='i4', uint='u4', int32='i4', uint8='u1', uint32='u4', float32='f4')
    for l in L:
        if l.startswith('element'): on = 'vertex' in l
        if on and l.startswith('property') and 'list' not in l: P.append((l.split()[2], '<' + t[l.split()[1]]))
    dt = np.dtype(P); V = np.frombuffer(d, dt, nv); l = [x for x in L if x.startswith('property list')][0].split(); fd = np.dtype([('n', '<' + t.get(l[2], 'u1')), ('v', '<' + t.get(l[3], 'i4'), 3)]); F = np.frombuffer(d[dt.itemsize * nv:], fd, nf); assert (F['n'] == 3).all(); return np.stack([V['x'], V['y'], V['z']], 1).astype(float), F['v'].astype('i4')


def align(X, N, D):
    z0, z1 = D['z']; m = (X[:, 2] > z0) & (X[:, 2] < z1) & (abs(N[:, 2]) < .2); t = np.degrees(np.arctan2(N[m, 1], N[m, 0])) % 90; t = np.where(t > 45, t - 90, t); h, e = np.histogram(t, 360, (-45, 45)); k = h.argmax(); r = np.radians(np.median(t[abs(t - e[k]) < 3])); c, s = np.cos(r), np.sin(r); R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]); o = np.median(X[m], 0); Y = (X - o) @ R.T; M = N @ R.T; F = {}
    for ax in (0, 1):
        for sg in (-1, 1):
            q = Y[m & (M[:, ax] * sg > .95), ax]; h, e = np.histogram(q, 1200, (-3, 3)); b = e[h.argmax()]; q = q[abs(q - b) < .02]; F[ax, sg] = (q.mean(), len(q), q.std())
    print('turn', round(np.degrees(r), 3), 'faces', {k: (round(v[0], 4), v[1], round(v[2] * 1000, 1)) for k, v in F.items()}); w = [F[a, 1][0] - F[a, -1][0] for a in (0, 1)]; print('die', np.round(w, 4), 'expected', D['size'])
    c0 = np.array([(F[a, 1][0] + F[a, -1][0]) / 2 for a in (0, 1)]); side = np.zeros(len(Y), bool)
    for (a, sg), v in F.items(): side |= (M[:, a] * sg > .9) & (abs(Y[:, a] - v[0]) < .012)
    q = Y[side & (Y[:, 2] > 0), 2]; h, e = np.histogram(q, np.arange(0, 1.4, .01)); top = e[np.nonzero(h > .25 * np.median(h[h > 0]))[0].max()] + .01; print('faces end at', round(top + o[2], 3), 'above sea'); return (Y - [*c0, top]), M, dict(R=R, o=o, c=np.array([*c0, top]), w=w)


def main():
    which, files, out = sys.argv[1], sys.argv[2].split(','), sys.argv[3]; depth = int(sys.argv[4]) if len(sys.argv) > 4 else 10; D = DIE[which]; X, N = read(files[0]); fx = os.path.expanduser(f'~/scratch/monuments/{which}_align.npz')
    if D.get('given'): T = dict(np.load(fx)); X, N = (X - T['o']) @ T['R'].T - T['c'], N @ T['R'].T                      # bronze/block.py has placed the cameras
    else: X, N, T = align(X, N, D)
    np.savez(os.path.expanduser(f'~/scratch/monuments/{which}_align.npz'), **{k: np.asarray(v) for k, v in T.items()}); S = [(X, N, 1.)]
    for f in files[1:]: a, n = read(f); S.append(((a - T['o']) @ T['R'].T - T['c'], n @ T['R'].T, .6))
    K = D['keep']; P, Q = [], []
    for a, n, w in S:
        m = np.all([(a[:, i] > K[i][0]) & (a[:, i] < K[i][1]) for i in range(3)], 0); a, n = a[m], n[m]; t = cKDTree(a); d, i = t.query(a, 17, workers=-1); s = d[:, 1:].mean(1); ok = (s < np.median(s) * 3.2) & ((n[i[:, 1:]] * n[:, None]).sum(2).mean(1) > .45); print('points', len(a), 'kept', ok.sum(), 'spacing mm', round(np.median(d[:, 1]) * 1000, 2)); P.append(a[ok]); Q.append(n[ok])
    A, B = P[0], Q[0]
    for a, n in zip(P[1:], Q[1:]): d, _ = cKDTree(A).query(a, workers=-1); m = d > .006; A, B = np.concatenate([A, a[m]]), np.concatenate([B, n[m]]); print('added', m.sum())
    # islands: keep what hangs together
    import scipy.sparse as sp; t = cKDTree(A); pr = t.query_pairs(.02, output_type='ndarray'); n, lab = sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), (len(A), len(A)))); c = np.bincount(lab); m = c[lab] > 400; A, B = A[m], B[m]; print('in one piece', len(A)); write(out + '_pts.ply', A, B)
    o = pycolmap.PoissonMeshingOptions(); o.depth = depth; o.trim = 0; o.point_weight = 4; o.num_threads = 6; pycolmap.poisson_meshing(out + '_pts.ply', out + '_poisson.ply', o); V, F = mesh_in(out + '_poisson.ply'); print('surface', len(V), 'vertices', len(F), 'triangles')
    d, _ = cKDTree(A).query(V, workers=-1); np.savez_compressed(out + '.npz', V=V.astype('f4'), F=F.astype('i4'), seen=d.astype('f4'), P=A.astype('f4'), N=B.astype('f4'), w=T['w']); print('share of the surface within 1 cm of a measurement', round(float((d < .01).mean()), 3))


main()
