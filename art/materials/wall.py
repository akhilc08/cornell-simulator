"""A piece of wall at real size, tiles laid the way the shader lays them, relit.   wall.py out.jpg name[,name] width height px_per_metre [--sun x,y,z] [--e sun,sky] [--ev v] [--up n] [--v0 metres]
Good for putting beside a photograph of known scale, and for hunting repeats on big walls."""
import sys, os, json, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.environ.setdefault('TEXN', '1024')
from core import *; import layout
D = os.path.expanduser('~/scratch/textures/maps'); MATS = {m['name']: m for m in json.load(open(f'{HERE}/../materials.json'))['materials']}
def assemble(name, w, h, ppm, u0=0., v0=0.):
    """-> color, normal, orh (row 0 = bottom) at the mip that fits, resampled to ppm"""
    m = MATS[name]; W, V = m['tile']; Z = []; F_ = []
    while os.path.exists(f'{D}/{name}.{len(Z)}.npz'): F_.append(json.load(open(f'{D}/{name}.{len(Z)}.json'))); Z.append(np.load(f'{D}/{name}.{len(Z)}.npz'))
    top = Z[0]['c0'].shape[-1]; k = max(0, math.floor(math.log2(top / W / ppm))); n = top >> k; T = [[torch.from_numpy(z[f'{q}{k}'].astype(np.float32) / 255).to(dev) for q in 'cno'] for z in Z]; X = (torch.arange(round(w * ppm), device=dev) + .5) / ppm + u0; Y = (torch.arange(round(h * ppm), device=dev) + .5) / ppm + v0; out = [torch.zeros(q, len(Y), len(X), device=dev) for q in (4, 2, 3)]
    L = dict(variants=[0] * len(Z))
    for row in range(math.floor(v0 / V), math.floor((v0 + h) / V) + 1):
        ys = torch.where((Y / V).floor() == row)[0]
        if not len(ys): continue
        s = layout.shift(m, row) if m['joints'] else 0; q = X / W + s; col = q.floor().long(); fy = (Y[ys] / V - row) * n - .5
        for c in col.unique().tolist():
            xs = torch.where(col == c)[0]; t = layout.variant(m, L, c, row) if len(Z) == 4 else 0; fx = (q[xs] - c) * n - .5; x0, y0 = fx.floor(), fy.floor(); ax, ay = (fx - x0)[None, None], (fy - y0)[None, :, None]; x0, y0 = x0.long() % n, y0.long() % n; x1, y1 = (x0 + 1) % n, (y0 + 1) % n
            for o, p in zip(out, T[t]): o[:, ys[:, None], xs[None]] = (p[:, y0[:, None], x0[None]] * (1 - ax) + p[:, y0[:, None], x1[None]] * ax) * (1 - ay) + (p[:, y1[:, None], x0[None]] * (1 - ax) + p[:, y1[:, None], x1[None]] * ax) * ay
    return out, F_[0]['relief']
if __name__ == '__main__':
    a = sys.argv[1:]; o = {}; b = []; it = iter(a)
    for q in it:
        if q[:2] == '--': o[q[2:]] = next(it)
        else: b.append(q)
    out, names, w, h, ppm = b[0], b[1].split(','), float(b[2]), float(b[3]), float(b[4]); sun = tuple(float(v) for v in o['sun'].split(',')) if 'sun' in o else (-.55, .5, .67); se, sk = (float(v) for v in o.get('e', '3.1,1').split(',')); ims = []
    for n in names:
        (c, nn, orh), rel = assemble(n, w, h, ppm, float(o.get('u0', 3.3)), float(o.get('v0', 0))); im = relight(c, nn, orh, w, rel, sun, se, tuple(sk * v for v in (.62, .78, 1.)), float(o.get('ev', .42))); u = float(o.get('up', 1)); ims.append(cv2.resize(im, None, fx=u, fy=u, interpolation=cv2.INTER_CUBIC) if u != 1 else im)
    cv2.imwrite(out, (np.concatenate(ims, 1)[..., ::-1] * 255).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90]); print(out, ims[0].shape)
