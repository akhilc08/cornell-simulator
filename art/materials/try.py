"""Look at a recipe: try.py name [variants] [size]    -> ~/scratch/textures/try/<name>.jpg (upright, sunlit)"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *; import recipes
MATS = {m['name']: m for m in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'materials.json')))['materials']}
out = os.path.expanduser('~/scratch/textures/try'); os.makedirs(out, exist_ok=True); name = sys.argv[1]; vs = int(sys.argv[2]) if len(sys.argv) > 2 else 1; size = int(sys.argv[3]) if len(sys.argv) > 3 else 1024
f, T = recipes.R[name]; m = MATS[name]; ims = []; t0 = time.time()
for t in range(min(vs, T)): M = f(m, t); lv, facts = mips(M, None, size); ims.append(relight(*lv[0], M.W, facts['relief'])); alb = lv[0][0][:3, ::-1].transpose(1, 2, 0)
im = np.concatenate(ims + ([alb] if vs == 1 else []), 1); cv2.imwrite(f'{out}/{name}.jpg', (im[..., ::-1] * 255).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90]); print(name, facts, im.shape, f'{time.time() - t0:.1f} s')
