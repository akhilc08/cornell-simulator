"""Ground pages (gen/ground/surf/*/*.png) as lossless WebP beside the PNGs. pages.ts reads the WebP. Run again when the pages change: an old .webp would win over a new .png."""
import os, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../web/public/gen/ground/surf')
def one(p):
    o = p[:-4] + '.webp'
    if os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(p): return os.path.getsize(p), os.path.getsize(o), True
    im = Image.open(p); im.save(o, 'WEBP', lossless=True, quality=60, method=4, exact=True); return os.path.getsize(p), os.path.getsize(o), np.array_equal(np.asarray(im), np.asarray(Image.open(o).convert(im.mode)))
if __name__ == '__main__':
    P = [os.path.join(r, f) for r, _, F in os.walk(D) for f in F if f.endswith('.png')]
    with ProcessPoolExecutor(3) as x: R = list(x.map(one, P, chunksize=8))
    print(len(R), 'pages', round(sum(a for a, _, _ in R) / 1e6), '->', round(sum(b for _, b, _ in R) / 1e6), 'MB, all identical:', all(s for *_, s in R))
