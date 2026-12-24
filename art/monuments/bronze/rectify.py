"""Straightened view of a flat part, to measure it.  ./py rectify.py white out.jpg px_per_m "x,y,z x,y,z x,y,z" photo...   (origin, end of the horizontal edge, end of the upright edge); grid every 10 cm"""
import sys, os, glob, numpy as np, cv2
a = sys.argv; w, out, s = a[1], a[2], float(a[3]); P = [np.array([float(v) for v in q.split(',')]) for q in a[4].split()]; sys.argv = ['x', w, 'a', 'b']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import fit; V = fit.cams(w); O, U, W = P[0], P[1] - P[0], P[2] - P[0]; lu, lw = np.linalg.norm(U), np.linalg.norm(W); nx, ny = int(lu * s), int(lw * s); R = []
for n in a[5:]:
    v = V[n]; im = cv2.imread(glob.glob(os.path.expanduser(f'~/scratch/monuments/{w}/dense/images/{n}*'))[0]); g, h = np.meshgrid((np.arange(nx) + .5) / nx, 1 - (np.arange(ny) + .5) / ny); X = O + g[..., None] * U + h[..., None] * W; Y = X @ v[0].T + v[1]; r = cv2.remap(im, (Y[..., 0] / Y[..., 2] * v[4] + v[6] - .5).astype('f4'), (Y[..., 1] / Y[..., 2] * v[5] + v[7] - .5).astype('f4'), cv2.INTER_CUBIC); r = cv2.createCLAHE(3, (6, 6)).apply(cv2.cvtColor(r, cv2.COLOR_BGR2GRAY)); r = cv2.cvtColor(r, cv2.COLOR_GRAY2BGR)
    for k in range(1, int(lu * 10) + 1): r[:, min(int(k * .1 * s), nx - 1)] = (0, 200, 255) if k % 5 else (0, 0, 255)
    for k in range(1, int(lw * 10) + 1): r[max(ny - 1 - int(k * .1 * s), 0)] = (0, 200, 255) if k % 5 else (0, 0, 255)
    cv2.putText(r, n, (5, 20), 0, .6, (0, 255, 0), 2); R.append(cv2.copyMakeBorder(r, 0, 0, 0, 10, cv2.BORDER_CONSTANT))
cv2.imwrite(out, cv2.hconcat(R))
