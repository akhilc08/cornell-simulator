"""A recipe close up at full working resolution, before anything is thrown away.   close.py out.jpg name [metres=1] [variant=0] [--sun x,y,z] [--at u,v] [--size 1024]      left: 1:1, right: what a map of --size pixels keeps"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *; import recipes
a = sys.argv[1:]; o = {}; b = []; it = iter(a)
for q in it:
    if q[:2] == '--': o[q[2:]] = next(it)
    else: b.append(q)
M = {m['name']: m for m in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'materials.json')))['materials']}; out, name = b[:2]; L = float(b[2]) if len(b) > 2 else 1.; t = int(b[3]) if len(b) > 3 else 0; sun = tuple(float(v) for v in o.get('sun', '-.55,.5,.67').split(',')); at = [float(v) for v in o.get('at', '0,0').split(',')]; ims = []; m = M[name]; mat = recipes.R[name][0](m, t)
for s in (N, int(o.get('size', 1024))):
    lv, f = mips(mat, m['albedo'] if recipes.R[name][1] == 1 else None, s); W = mat.W; k = round(L / W * s); c, n, h = lv[0]; x, y = (round(v / W * s) for v in at); cut = lambda q: np.roll(q, (-y, -x), (1, 2))[:, :k, :k]; im = relight(cut(c), cut(n), cut(h), L, f['relief'], sun); ims.append(cv2.resize(im, (900, 900), interpolation=cv2.INTER_AREA if k > 900 else cv2.INTER_LINEAR))
cv2.imwrite(out, (np.concatenate(ims, 1)[..., ::-1] * 255).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92]); print(f)
