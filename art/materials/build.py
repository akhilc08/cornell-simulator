"""Recipes to maps.   build.py [name ...] [--jobs k/n] [--size 1024] [--new]      no names: everything.  --new: only what is missing or older than the code of its recipe
Writes ~/scratch/textures/maps/<name>.<variant>.npz (every mip level, 8 bit) and facts.json, and pictures for the kit's previews in gen/tex/maps/<name>/{color,normal,orh,height}.png (upright, v = 0 at the bottom)."""
import sys, os, json, time, inspect, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from core import *; import recipes
OUT = os.path.expanduser('~/scratch/textures/maps'); PNG = os.path.join(HERE, '..', '..', 'gen', 'tex', 'maps'); os.makedirs(OUT, exist_ok=True)
def main():
    a = sys.argv[1:]; size = 1024; job = (0, 1); new = '--new' in a; names = []; it = iter(a)
    for q in it:
        if q == '--size': size = int(next(it))
        elif q == '--jobs': k, n = next(it).split('/'); job = (int(k), int(n))
        elif q != '--new': names.append(q)
    M = {m['name']: m for m in json.load(open(f'{HERE}/../materials.json'))['materials']}; todo = [(n, t) for n in (names or [n for n in M if n in recipes.R]) for t in range(recipes.R[n][1])]; todo = todo[job[0]::job[1]]; bad = []
    for n, t in todo:
        f = f'{OUT}/{n}.{t}.npz'
        if new and os.path.exists(f): continue
        t0 = time.time(); m = M[n]
        try: mat = recipes.R[n][0](m, t); lv, facts = mips(mat, m['albedo'] if recipes.R[n][1] == 1 else None, size)
        except Exception: bad.append(n); print('FAILED', n, t); traceback.print_exc(limit=-3); continue
        d = {}
        for k, (c, nn, o) in enumerate(lv):
            for key, v in (('c', c), ('n', nn), ('o', o)): d[f'{key}{k}'] = np.round(v * 255).astype(np.uint8)
        np.savez(f, **d); json.dump(facts, open(f'{OUT}/{n}.{t}.json', 'w'))
        if t == 0:
            p = f'{PNG}/{n}'; os.makedirs(p, exist_ok=True); up = lambda v: (v[:, ::-1].transpose(1, 2, 0) * 255).round().clip(0, 255).astype(np.uint8); c, nn, o = lv[0]; xy = nn * 2 - 1; z = np.sqrt(np.clip(1 - (xy ** 2).sum(0), .0025, 1)); nz = np.concatenate([nn, z[None] * .5 + .5])
            cv2.imwrite(f'{p}/color.png', up(c[:3])[..., ::-1]); cv2.imwrite(f'{p}/normal.png', up(nz)[..., ::-1]); cv2.imwrite(f'{p}/orh.png', up(o)[..., ::-1]); cv2.imwrite(f'{p}/height.png', up(o[2:3])[..., 0])
        print(f'{n}.{t}  {time.time() - t0:.1f} s  {facts}', flush=True); torch.cuda.empty_cache()
    print('done', len(todo) - len(bad), 'failed', bad)
main()
