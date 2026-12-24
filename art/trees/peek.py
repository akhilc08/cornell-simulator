"""Contact sheet of spray textures. usage: peek.py <out.jpg> <tile px> <kind_lod>..."""
import sys, os, cv2, numpy as np
T = os.path.expanduser('~/scratch/trees/tex/'); out, s = sys.argv[1], int(sys.argv[2]); R = []
for k in sys.argv[3:]:
    a = cv2.imread(f'{T}{k}a.0.png', -1).astype(np.float32); b = cv2.imread(f'{T}{k}b.0.png', -1).astype(np.float32); m = (a[..., 3:] / 255); c = (a[..., :3] * 1.6).clip(0, 255) * m + 205 * (1 - m); n = b[..., :3] * m + 205 * (1 - m); q = np.repeat(b[..., 3:], 3, 2) * m + 205 * (1 - m)
    r = [cv2.resize(x[::-1], (s, s), interpolation=cv2.INTER_AREA) for x in ((c,) if '-c' in os.environ.get('O', '') else (c, n, q))]; h = np.hstack(r).astype(np.uint8).copy(); cv2.putText(h, k, (6, 18), 0, .55, (0, 0, 0), 1); R.append(h)
n = int(os.environ.get('N', 2)); 
while len(R) % n: R.append(np.full_like(R[0], 205))
cv2.imwrite(out, np.vstack([np.hstack(R[i:i + n]) for i in range(0, len(R), n)]).astype(np.uint8), [1, 88])
