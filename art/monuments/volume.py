"""All depth maps of a statue averaged in one signed-distance grid; free space that any camera saw through is carved away. Darkroom, torch:
   python volume.py white out.npz [voxel mm] [photometric|geometric]
Averages plane distances (depth and normal of each pixel), throws out views that disagree, marks what is measured, free and unknown."""
import sys, os, math, numpy as np, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
H = os.path.expanduser('~/scratch/monuments'); which, out = sys.argv[1], sys.argv[2]; vox = (float(sys.argv[3]) if len(sys.argv) > 3 else 4) / 1000; kind = sys.argv[4] if len(sys.argv) > 4 else 'geometric'; D = f'{H}/{which}/dense'; dev = 'cuda'
A = np.load(f'{H}/{which}_align.npz'); R, o, c = A['R'], A['o'], A['c']                                          # local = (world - o) R^T - c
BOX = dict(white=((-1.18, 1.10), (-.92, .92), (-.09, 2.36)), ezra=((-1.05, 1.0), (-.95, .95), (-.06, 3.05)))[which]; TR = .016


def arr2(f):
    b = open(f, 'rb').read(); k = 0; n = []
    while len(n) < 3: j = b.index(b'&', k); n.append(int(b[k:j])); k = j + 1
    return np.frombuffer(b[k:], np.float32).reshape(n[2], n[1], n[0])                                                # channels, height, width


def qmat(q): w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


cam = {int(l.split()[0]): [float(v) for v in l.split()[2:]] for l in open(f'{D}/sparse/cameras.txt') if l[0] != '#'}; L = [l.rstrip('\n') for l in open(f'{D}/sparse/images.txt') if l[0] != '#']; V = []
for a in L[::2]:
    q = a.split(); n = ' '.join(q[9:]); f = f'{D}/stereo/depth_maps/{n}.{kind}.bin'
    if not os.path.exists(f): continue
    Rw, t = qmat([float(v) for v in q[1:5]]), np.array([float(v) for v in q[5:8]]); Rl = Rw @ R.T; tl = Rw @ (o + R.T @ c) + t; w, h, fx, fy, cx, cy = cam[int(q[8])]                          # x_cam = Rl local + tl
    V.append((n, torch.tensor(Rl, dtype=torch.float32, device=dev), torch.tensor(tl, dtype=torch.float32, device=dev), (fx, fy, cx, cy), torch.tensor(arr2(f)[0].copy(), device=dev), torch.tensor(arr2(f.replace('depth_maps', 'normal_maps')).copy(), device=dev)))
print('views', len(V)); G = [torch.arange(a, b, vox, device=dev) for a, b in BOX]; nx, ny, nz = map(len, G); print('grid', nx, ny, nz, round(nx * ny * nz / 1e6, 1), 'million'); S = np.zeros((nz, ny, nx), np.float32); W = np.zeros_like(S); Fr = np.zeros((nz, ny, nx), np.float32); Cn = np.zeros((nz, ny, nx), np.uint8); step = 24
for k in range(0, nz, step):
    z, y, x = torch.meshgrid(G[2][k:k + step], G[1], G[0], indexing='ij'); X = torch.stack([x, y, z], -1).reshape(-1, 3); sd, sw, fr = [], [], torch.zeros(len(X), device=dev)
    for n, Rl, tl, (fx, fy, cx, cy), dep, nor in V:
        Y = X @ Rl.T + tl; u = Y[:, 0] / Y[:, 2] * fx + cx - .5; v = Y[:, 1] / Y[:, 2] * fy + cy - .5; h, w = dep.shape; iu, iv = u.round().long(), v.round().long(); ok = (iu >= 0) & (iu < w) & (iv >= 0) & (iv < h) & (Y[:, 2] > .2); iu, iv = iu.clamp(0, w - 1), iv.clamp(0, h - 1); d = dep[iv, iu]; ok &= d > 0; N = nor[:, iv, iu].T
        P = torch.stack([(iu + .5 - cx) / fx * d, (iv + .5 - cy) / fy * d, d], 1); r = Y / Y.norm(dim=1, keepdim=True); cs = -(N * r).sum(1); ok &= cs > .12; s = ((Y - P) * N).sum(1); along = d - Y[:, 2]
        near = ok & (s.abs() < TR) & (along.abs() < TR * 3.2); q = torch.where(near, cs.clamp(0, 1) ** 1.5 * (fx / d) ** 1.5 / 1000, torch.zeros_like(s)); sd.append(s.half()); sw.append(q.half()); fr += (ok & (along > TR * 2.2)).float() * cs.clamp(.2, 1)
    s, q = torch.stack(sd).float(), torch.stack(sw).float(); m = (s * q).sum(0) / q.sum(0).clamp(min=1e-6)
    for tol in (.008, .005): g = q * torch.exp(-((s - m) / tol) ** 2); g = torch.where(g.sum(0) > q.sum(0) * .12, g, q); m = (s * g).sum(0) / g.sum(0).clamp(min=1e-6)
    sh = (len(G[2][k:k + step]), ny, nx); S[k:k + step] = m.reshape(sh).cpu(); W[k:k + step] = g.sum(0).reshape(sh).cpu(); Fr[k:k + step] = fr.reshape(sh).cpu(); Cn[k:k + step] = (q > 0).sum(0).reshape(sh).cpu()
np.savez_compressed(out, S=S.astype('f2'), W=W.astype('f2'), free=np.minimum(Fr, 60).astype('f2'), n=Cn, org=np.array([b[0] for b in BOX]), vox=vox); print('measured voxels', round(float((Cn > 0).mean()), 4), 'median views where measured', np.median(Cn[Cn > 0]))
