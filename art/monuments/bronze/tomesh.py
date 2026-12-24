"""Voxel distance -> mesh with what the weather sees: V, F, op (how open), rain (sky within 40 degrees of upright).   ./py tomesh.py in.npz out.npz [--plain]"""
import sys, os, numpy as np, scipy.sparse as sp
from skimage import measure
a = sys.argv; z = np.load(a[1]); org, vox = z['org'], float(z['vox']); S = np.pad(z['S'], 1, constant_values=.02)
if '--fill' in a:                                                                                    # slots narrower than 9 mm that nobody can look into become solid
    from scipy import ndimage as ndi; air = S > 0; core = ndi.distance_transform_edt(air) * vox > .0045; l, n = ndi.label(core); core = l == l[-2, -2, -2]; near = ndi.distance_transform_edt(~core) * vox < .0085; shut = air & ~near; print('slots closed, litres', round(float(shut.sum()) * vox ** 3 * 1000, 2)); S[shut] = -vox * .6; z = dict(z); z['S'] = S[1:-1, 1:-1, 1:-1]; del air, core, near, l, shut
v, f, _, _ = measure.marching_cubes(S, 0, gradient_direction='ascent'); v = (v[:, ::-1] - 1) * vox + org
E = np.r_[f[:, :2], f[:, 1:]]; n, l = sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (len(v), len(v)))); c = np.bincount(l); k = c[l] == c.max(); ix = np.cumsum(k) - 1; f = ix[f[k[f[:, 0]]]]; v = v[k]; print('pieces', n, 'kept', len(v), len(f)); R = {}
if '--plain' not in a:
    sys.argv = ['x', 'white', 'a', 'b']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from fit import *; G = Grid(T(z['S']), org, vox); P = T(v); N = torch.cat([F.normalize(G.grad(q), dim=1) for q in P.split(2000000)]); lo, hi = T(org), T(org + (np.array(z['S'].shape[::-1]) - 1) * vox); i = np.arange(72) + .5; h = 1 - i / 72; t = np.pi * (1 + 5 ** .5) * i; r = np.sqrt(1 - h * h); D = T(np.stack([r * np.cos(t), r * np.sin(t), h], 1)); st = [.006, .012, .02, .03, .042, .056, .072, .09, .11, .135, .165, .2, .24, .29, .35, .42, .5, .6, .72, .86, 1.02, 1.2]; op = torch.zeros(len(P), device=dev); w0 = torch.zeros_like(op); rain = torch.zeros_like(op)
    for down in (1, -1):
        for d in (D if down > 0 else D[::3] * T([1, 1, -1])):
            c_ = (N @ d).clamp(min=0); i = (c_ > .02).nonzero()[:, 0]; free = torch.ones(len(i), device=dev); O = P[i] + N[i] * .003
            for s in st: X = O + d * s; q = G(X); q = torch.where(((X < lo) | (X > hi)).any(1), torch.full_like(q, .05), q); free = torch.minimum(free, (q / (.10 * s + .001) + .5).clamp(0, 1))
            wt = c_[i] * (1 if down > 0 else 3); op[i] += free * wt; w0[i] += wt
            if down > 0 and d[2] > .80: rain[i] += free * c_[i] * (d[2] - .75)
    R = dict(op=(op / w0.clamp(min=1e-6)).cpu().numpy().astype('f4'), rain=rain.cpu().numpy().astype('f4'), N=N.cpu().numpy().astype('f4'))
np.savez_compressed(a[2], V=v.astype('f4'), F=f.astype('i4'), **R)
