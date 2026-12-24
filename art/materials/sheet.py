"""Contact sheet of the built maps, sunlit.   sheet.py out.jpg [name ...] [--px 256] [--cols 10] [--flat] [--crop metres]     --flat: base colour only"""
import sys, os, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from core import *
a = sys.argv[1:]; opt = dict(px=256, cols=10, crop=0.); names = []; flat = False; it = iter(a)
for q in it:
    if q == '--flat': flat = True
    elif q[:2] == '--': opt[q[2:]] = float(next(it))
    else: names.append(q)
out, names = names[0], names[1:]; D = os.path.expanduser('~/scratch/textures/maps'); M = {m['name']: m for m in json.load(open(f'{HERE}/../materials.json'))['materials']}; px, cols = int(opt['px']), int(opt['cols']); T = []
for n in names or [n for n in M if os.path.exists(f'{D}/{n}.0.npz')]:
    n, t = (n.split('.') + ['0'])[:2]; z = np.load(f'{D}/{n}.{t}.npz'); f = json.load(open(f'{D}/{n}.{t}.json')); c, nn, o = (z[k + '0'].astype(np.float32) / 255 for k in 'cno'); W = M[n]['tile'][0]
    im = c[:3, ::-1].transpose(1, 2, 0) if flat else relight(c, nn, o, W, f['relief'])
    if opt['crop']: k = round(opt['crop'] / W * im.shape[0]); im = im[-k:, :k] if k <= im.shape[0] else np.tile(im, (2, 2, 1))[-k:, :k]
    im = cv2.resize(im, (px, px), interpolation=cv2.INTER_AREA if im.shape[0] >= px else cv2.INTER_CUBIC); im = (im * 255).clip(0, 255).astype(np.uint8).copy(); cv2.rectangle(im, (0, px - 16), (min(px, 8 + 7 * len(n)), px), (20, 20, 20), -1); cv2.putText(im, n, (3, px - 4), cv2.FONT_HERSHEY_SIMPLEX, .38, (255, 255, 255), 1, cv2.LINE_AA); T.append(im)
while len(T) % cols: T.append(np.zeros_like(T[0]))
S = np.concatenate([np.concatenate(T[i:i + cols], 1) for i in range(0, len(T), cols)]); cv2.imwrite(out, S[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88]); print(S.shape)
