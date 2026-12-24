"""Fused volume + Poisson surface -> one closed, clean surface. Darkroom or forge (numpy, scipy, skimage):
   python carve.py white_vol.npz white_s3.npz out.npz
Where depth maps speak, their average is the truth. Where a camera looked through, there is nothing. Where nobody looked, the Poisson surface fills in, smoothly joined."""
import sys, numpy as np, trimesh
from scipy import ndimage as ndi
from skimage import measure
v = np.load(sys.argv[1]); S, W, Fr, C, org, vox = v['S'].astype('f4'), v['W'].astype('f4'), v['free'].astype('f4'), v['n'], v['org'], float(v['vox']); p = np.load(sys.argv[2]); V, F = p['V'], p['F']; TR = .016
print('volume', S.shape, 'known', round(float((W > 0).mean()), 3))
# Poisson surface as a signed distance: rasterise its inside by scan lines along z, then distance transforms
m = trimesh.Trimesh((V - org) / vox, F, process=False); nz, ny, nx = S.shape
def inside(m):
    """Parity of crossings along z through every column of the grid."""
    T = m.triangles; D = np.zeros((nz + 1, ny, nx), np.int32); a, b, c = T[:, 0], T[:, 1], T[:, 2]; lo = np.ceil(np.minimum(np.minimum(a, b), c)[:, :2] - 1e-6).astype(int); hi = np.floor(np.maximum(np.maximum(a, b), c)[:, :2] + 1e-6).astype(int); area = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); w = np.maximum(hi - lo + 1, 0); n = w[:, 0] * w[:, 1]; k = np.nonzero((n > 0) & (abs(area) > 1e-12))[0]; id_ = np.repeat(k, n[k]); off = np.arange(len(id_)) - np.repeat(np.cumsum(n[k]) - n[k], n[k]); x = lo[id_, 0] + off % w[id_, 0]; y = lo[id_, 1] + off // w[id_, 0]
    ex, ey = 1.3e-5, 2.7e-5; px, py = x + ex, y + ey; A, B, Cc = a[id_], b[id_], c[id_]; ar = area[id_]; u = ((B[:, 0] - px) * (Cc[:, 1] - py) - (B[:, 1] - py) * (Cc[:, 0] - px)) / ar; t = ((Cc[:, 0] - px) * (A[:, 1] - py) - (Cc[:, 1] - py) * (A[:, 0] - px)) / ar; s = 1 - u - t; ok = (u >= 0) & (t >= 0) & (s >= 0) & (x >= 0) & (x < nx) & (y >= 0) & (y < ny); z = u * A[:, 2] + t * B[:, 2] + s * Cc[:, 2]; zi = np.clip(np.ceil(z[ok]).astype(int), 0, nz); np.add.at(D, (zi, y[ok], x[ok]), np.sign(ar[ok]).astype(int)); return np.cumsum(D[::-1], 0)[::-1][1:] != 0                                                         # counted from the sky down: the surface is open below
I = inside(m); print('Poisson inside', round(float(I.mean()), 3)); P = (ndi.distance_transform_edt(~I) - ndi.distance_transform_edt(I)).astype('f4') * vox; P += np.where(I, .5, -.5) * vox
P = ndi.gaussian_filter(P, 1.0)
conf = np.clip(W / np.percentile(W[W > 0], 35), 0, 1) * np.clip(C / 3., 0, 1); conf = ndi.gaussian_filter(conf, .8); K = np.where(W > 0, S, 0); num = ndi.gaussian_filter(K * (W > 0), .7); den = ndi.gaussian_filter((W > 0).astype('f4'), .7); K = np.where(W > 0, num / np.maximum(den, 1e-3), 0)
free = ndi.gaussian_filter(np.clip((Fr - 1.2) / 2.5, 0, 1), 1.0)                                                                                                  # seen through by several views: outside, whatever Poisson says
G = np.clip(P, -.05, .05); G = np.maximum(G, np.where(free > .5, (free - .5) * 2 * TR, -1)); G = G * (1 - conf) + np.clip(K, -TR, TR) * conf; G = ndi.gaussian_filter(G, .55)

if len(sys.argv) > 4: np.savez(sys.argv[4], G=G.astype('f4'), K=np.clip(K, -TR, TR).astype('f4'), conf=conf.astype('f4'), free=free.astype('f4'), org=org, vox=vox)                                          # for bronze/fit.py
G = np.pad(G, 1, constant_values=.02); vv, ff, nn, _ = measure.marching_cubes(G, 0, gradient_direction='ascent'); vv = (vv[:, ::-1] - 1) * vox + org; M = trimesh.Trimesh(vv, ff, process=False)
L = trimesh.graph.connected_component_labels(M.face_adjacency, node_count=len(ff)); n = np.bincount(L); keep = n[L] > 6000; M.update_faces(keep); M.remove_unreferenced_vertices(); print('surface', len(M.vertices), len(M.faces), 'closed', M.is_watertight, 'pieces kept', int((n > 6000).sum()), 'volume', round(M.volume, 4))
i = np.clip(np.round((M.vertices - org) / vox).astype(int), 0, [nx - 1, ny - 1, nz - 1]); sure = conf[i[:, 2], i[:, 1], i[:, 0]]; np.savez_compressed(sys.argv[3], V=M.vertices.astype('f4'), F=M.faces.astype('i4'), seen=(.03 * (1 - np.clip(sure, 0, 1))).astype('f4'), sure=sure.astype('f4')); print('measured share', round(float((sure > .5).mean()), 3))
