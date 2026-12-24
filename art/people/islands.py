"""Splits every body into UV islands and draws a labelled sheet so that each can be given a region (skin, top, bottom, shoes, fixed).
   $GEO islands.py mesh_dir out_dir name ...   writes out_dir/<name>.jpg and islands.json"""
import sys, os, json, glob
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clips import NAMES, RB
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def load_tga(p, size=None, flag=cv2.IMREAD_UNCHANGED):
    from PIL import Image
    im = Image.open(p); im.load()
    if size: im = im.resize((size, size), Image.LANCZOS)
    return np.asarray(im)
def folder(n): return glob.glob(f'{RB}/Avatars/*/{n}')[0]
def tex(n, part, kind):
    r = sorted(glob.glob(f'{folder(n)}/Textures/*_{part}_{kind}.tga')); return r[0] if r else None
def islands(z, part='body'):
    """island number per triangle, largest first"""
    uv = z[part + '_uv']; I = z[part + '_i']; v = z[part + '_v']
    key = np.concatenate([v[:, None], np.round(uv * 8192).astype(int)], 1); _, w = np.unique(key, axis=0, return_inverse=True); J = w.ravel()[I]; k = J.max() + 1
    g = coo_matrix((np.ones(len(J) * 2), (np.r_[J[:, 0], J[:, 1]], np.r_[J[:, 1], J[:, 2]])), shape=(k, k)); _, lab = connected_components(g, False); t = lab[J[:, 0]]
    a = uv[I]; ar = np.abs(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])) / 2 if False else np.abs((a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0])) / 2
    s = np.bincount(t, ar, minlength=lab.max() + 1); order = np.argsort(-s); rank = np.empty_like(order); rank[order] = np.arange(len(order)); return rank[t], s[order]
def lin(c): c = np.asarray(c, float); return np.where(c < 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
if __name__ == '__main__':
    md, od, *names = sys.argv[1:]; os.makedirs(od, exist_ok=True); info = {}
    for n in names:
        z = np.load(f'{md}/{n}.npz'); t, area = islands(z); S = 768; im = load_tga(tex(n, 'body', 'color'), S)[..., :3].astype(np.float32) / 255; vis = (im[..., ::-1] * 255).astype(np.uint8).copy()
        W = z['body_w']; P = z['body_p']; uv = z['body_uv']; I = z['body_i']; rows = []
        for k in range(len(area)):
            q = I[t == k]
            if area[k] < 2e-4 and k > 25: continue
            mask = np.zeros((S, S), np.uint8); pts = uv[q] * [S, -S] + [0, S]; cv2.fillPoly(mask, [p for p in np.round(pts).astype(np.int32)], 1); px = lin(im[mask > 0]) if mask.any() else np.zeros((1, 3)); vs = np.unique(q); w = W[vs].sum(0); b = np.argsort(-w)[:3]
            rows.append(dict(k=k, tris=int(len(q)), area=round(float(area[k]), 4), bones=[f'{NAMES[i]}:{w[i] / w.sum():.2f}' for i in b], rgb=[round(float(v), 3) for v in px.mean(0)], sd=[round(float(v), 3) for v in px.std(0)], z=[round(float(P[vs, 1].min()), 2), round(float(P[vs, 1].max()), 2)]))
            c, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(vis, c, -1, (0, 255, 255), 1); m = np.argwhere(mask > 0).mean(0); cv2.putText(vis, str(k), (int(m[1]) - 8, int(m[0]) + 6), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 4); cv2.putText(vis, str(k), (int(m[1]) - 8, int(m[0]) + 6), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(vis, n, (6, S - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2); cv2.imwrite(f'{od}/{n}.jpg', vis); info[n] = rows
    json.dump(info, open(f'{od}/islands.json', 'w'))
    for n in names:
        print(n)
        for r in info[n]: print('  %2d t%-4d a%.3f z%.2f-%.2f rgb %s sd %s  %s' % (r['k'], r['tris'], r['area'], *r['z'], r['rgb'], r['sd'], ' '.join(r['bones'])))
