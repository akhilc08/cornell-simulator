"""What windows reflect: a height map of everything that stands on campus (2 m) and its colour seen from the side (4 m), summer, autumn and bare.
Heights from the lidar, trees in their real October colours from the 2022 aerial, walls by building (bake/albedo.py).
  $GEO gen/arch/surround.py        writes web/public/gen/arch/surround.{json,bin.z}, surround-{summer,autumn,bare}.jpg and ~/scratch/archshader/surround.jpg"""
import os, json, zlib, numpy as np, cv2, rasterio
from rasterio.enums import Resampling
H = os.path.expanduser; W = H('~/scratch/light/world/'); OUT = H('~/far-above/web/public/gen/arch/'); os.makedirs(OUT, exist_ok=True)
L = lambda n: np.load(W+n+'.npy', mmap_mode='r'); lin = lambda c: np.where(c < .04045, c/12.92, ((c+.055)/1.055)**2.4)
T, B, bid = np.asarray(L('T')), np.asarray(L('B')), np.asarray(L('bid')); wall = L('wall'); ever = np.asarray(L('ever')); alb = (np.asarray(L('alb')).astype(np.float32)/255)**2
dsm = rasterio.open(H('~/data/world/dsm.tif')).read(1).astype(np.float32); dsm = np.where(np.isfinite(dsm), dsm, T)
R, C = T.shape; f = 4; h, w = R//f, C//f                                             # 0.5 m -> 2 m
blk = lambda a: a[:h*f, :w*f].reshape(h, f, w, f).transpose(0, 2, 1, 3).reshape(h, w, f*f)
g = blk(T).mean(-1); solid = blk((bid != 0)&(B > -1e3)); share = solid.mean(-1); bh = np.where(solid, blk(B), -1e4).max(-1); top = np.percentile(blk(np.where((bid != 0), T, dsm)), 80, -1)
build = (share > .4)&(bh > g+1.5); tree = ~build&(top > g+2.2); height = np.where(build, bh, np.where(tree, top, g)).astype(np.float32)
height = np.where(tree, cv2.medianBlur(height, 3), height)
ev = cv2.resize(ever, (w, h), interpolation=cv2.INTER_AREA); dec = np.where(tree, 1-np.clip(ev*1.3, 0, 1), 0).astype(np.float32)
# colours
def aerial(n):
    with rasterio.open(H(f'~/data/ortho/{n}.tif')) as o: a = o.read([1, 2, 3], out_shape=(3, h, w), resampling=Resampling.average).astype(np.float32)/255
    return lin(np.nan_to_num(a)).transpose(1, 2, 0)
au, su = aerial('naip_2022'), aerial('naip_2019'); lum = lambda c: c.mean(-1, keepdims=True); m = tree
def crown(c, target, sat):          # keep the hue the camera saw, set the brightness to that of leaves lit from the side
    c = np.maximum(c-np.percentile(c[m], 2, axis=0)*.7, .002); k = lum(c); o = np.maximum(k+(c-k)*sat, .004); return o*target/np.median(lum(o)[m])*np.clip((k/np.median(k[m]))**-.45, .5, 1.8)
leafA, leafS = crown(au, .095, 1.5), crown(su, .06, 1.25); pine = np.array([.028, .042, .02], np.float32); bark = np.array([.115, .1, .085], np.float32)
e3 = np.clip(ev*1.3, 0, 1)[..., None]; ids = np.maximum(bid[1::4, 1::4][:h, :w], 0); near = cv2.dilate(ids.astype(np.float32), np.ones((3, 3))).astype(int); wl = np.asarray(wall)[np.where(ids > 0, ids, near)]
out = []
for k, (name, leaf) in enumerate((('summer', leafS), ('autumn', leafA), ('bare', np.broadcast_to(bark, leafA.shape)))):
    c = np.where(tree[..., None], leaf*(1-e3)+pine*e3, alb[k][:h, :w]); c = np.where(build[..., None], wl, c); s = cv2.resize(np.clip(c, 0, 1).astype(np.float32), (w//2, h//2), interpolation=cv2.INTER_AREA)
    im = np.where(s < .0031308, s*12.92, 1.055*np.maximum(s, 1e-6)**(1/2.4)-.055); im = (np.clip(im, 0, 1)*255+.5).astype(np.uint8); cv2.imwrite(OUT+f'surround-{name}.jpg', im[..., ::-1], [1, 86]); out.append(im)
q = np.clip((height-100)/250*65535, 0, 65535).astype(np.uint16); d = np.diff(np.c_[np.zeros((h, 1), np.int32), q.astype(np.int32)], axis=1).astype(np.int16)
raw = (d.view(np.uint16)&255).astype(np.uint8).tobytes()+(d.view(np.uint16) >> 8).astype(np.uint8).tobytes()+(dec*255).astype(np.uint8).tobytes(); z = zlib.compress(raw, 9); open(OUT+'surround.bin.z', 'wb').write(z)
json.dump(dict(w=w, h=h, res=2, x0=-1500, zN=-1500, base=100, range=250, note='row 0 = north. height = base + range * (row-wise running sum of int16, low bytes then high bytes) / 65535, then deciduous cover as bytes'), open(OUT+'surround.json', 'w'))
v = cv2.applyColorMap(np.clip((height-g)*7, 0, 255).astype(np.uint8), cv2.COLORMAP_INFERNO); cv2.imwrite(H('~/scratch/archshader/surround.jpg'), np.concatenate([cv2.resize(o, (w, h))[300:1100, 550:1350, ::-1] for o in out]+[v[300:1100, 550:1350]], 1), [1, 88])
print('build %.3f tree %.3f' % (build.mean(), tree.mean()), 'bin', len(z)//1024, 'KB', [os.path.getsize(OUT+f'surround-{n}.jpg')//1024 for n in ('summer', 'autumn', 'bare')], 'KB; mean leaf', leafA[m].mean(0).round(3), leafS[m].mean(0).round(3))
