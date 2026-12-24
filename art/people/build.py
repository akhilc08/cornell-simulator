"""Avatars -> what the browser loads: gen/life/people.{json,bin.z} (meshes, three levels each plus one merged far figure) and PNG layers for the texture arrays.
   python build.py mesh_dir clip_dir gen_dir layer_dir [name ...]     (venv ~/opt/people-venv on the forge)"""
import sys, os, json, zlib, re
import numpy as np, cv2, meshoptimizer as mo
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clips import NAMES, PAR, NB, NF, quat
from islands import islands, load_tga, tex, lin
from regions import *
from cast import CAST, PAL, sex
BS, HS = 1024, 512; MEAN = 0.35; HANDL, HANDR = NAMES.index('handL'), NAMES.index('handR')
def srgb(c): c = np.clip(c, 0, 1); return np.where(c < 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
def lum(c): return c @ np.array([.2126, .7152, .0722])
def fk(L, rp):
    """local rotations (bones,3,3) relative to rest -> skin matrices R, t"""
    D = np.empty_like(L); P = np.empty((len(L), 3))
    for k, p in enumerate(PAR):
        if p < 0: D[k] = L[k]; P[k] = rp[k]
        else: D[k] = D[p] @ L[k]; P[k] = P[p] + D[p] @ (rp[k] - rp[p])
    return D, P - np.einsum('bij,bj->bi', D, rp)
def skin(p, n, W, D, t): M = np.einsum('vb,bij->vij', W, D); return np.einsum('vij,vj->vi', M, p) + W @ t, np.einsum('vij,vj->vi', M, n)
def local(z, f):
    D = z['D'][f]; L = D.copy()
    for k, p in enumerate(PAR):
        if p >= 0: L[k] = D[p].T @ D[k]
    return L
def raster(uv, I, S):
    m = np.zeros((S, S), np.uint8)
    for t in np.round(uv[I] * [S, -S] * 16 + [0, S * 16]).astype(np.int32): cv2.fillConvexPoly(m, t, 255, cv2.LINE_AA, 4)
    return m
def fill(im, mask):
    """spread the colours of covered texels into the gaps, so small mip levels do not turn dark"""
    cov = (mask > 0).astype(np.float32); a = im * cov[..., None]; lev = [(a, cov)]
    while lev[-1][0].shape[0] > 1: x, c = lev[-1]; lev.append((cv2.resize(x, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA).reshape(x.shape[0] // 2, -1, im.shape[2]), cv2.resize(c, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)))
    cur = lev[-1][0] / np.maximum(lev[-1][1], 1e-6)[..., None]
    for x, c in lev[-2::-1]: up = cv2.resize(cur, (x.shape[1], x.shape[0]), interpolation=cv2.INTER_LINEAR).reshape(x.shape); w = np.clip(c, 0, 1)[..., None]; cur = np.where(w > 0.02, x / np.maximum(w, 1e-6), 0) * w + up * (1 - w)
    return cur
import ctypes
from meshoptimizer import simplifier as _ms
_fp, _ip, _sz = ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_uint), ctypes.c_size_t
_swa = _ms.lib.meshopt_simplifyWithAttributes; _swa.restype = _sz; _swa.argtypes = [_ip, _ip, _sz, _fp, _sz, _sz, _fp, _sz, _fp, _sz, ctypes.c_void_p, _sz, ctypes.c_float, ctypes.c_uint, _fp]   # the binding forgets the float
def simplify(p, a, w, I, target, err=0.05):
    P, A, w = np.ascontiguousarray(p, np.float32), np.ascontiguousarray(a, np.float32), np.asarray(w, np.float32); I = np.ascontiguousarray(I, np.uint32).ravel(); dst = np.zeros(I.size, np.uint32)
    n = _swa(dst.ctypes.data_as(_ip), I.ctypes.data_as(_ip), I.size, P.ctypes.data_as(_fp), len(P), 12, A.ctypes.data_as(_fp), 4 * A.shape[1], w.ctypes.data_as(_fp), len(w), None, int(target) * 3, err, 0, None); return dst[:n].reshape(-1, 3).astype(np.int64)
def compact(I, *arrs):
    I = np.asarray(I, np.uint32).ravel().copy(); o = np.zeros_like(I); mo.optimize_vertex_cache(o, I, vertex_count=int(I.max()) + 1); used, first = np.unique(o, return_index=True); order = used[np.argsort(first)]; r = np.zeros(int(o.max()) + 1, np.int64); r[order] = np.arange(len(order)); return r[o].reshape(-1, 3), [x[order] for x in arrs]
def four(W):
    o = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, o, 1); w = w / w.sum(1, keepdims=True); q = np.floor(w * 255 + 0.5).astype(int); q[:, 0] += 255 - q.sum(1); return o.astype(np.uint8), q.astype(np.uint8)
def occlusion(p, n, I, rays=48):
    """sky visibility of every vertex inside the figure itself"""
    import mitsuba as mi
    if mi.variant() is None: mi.set_variant('llvm_ad_rgb')
    m = mi.Mesh('m', len(p), len(I)); q = mi.traverse(m); q['vertex_positions'] = p.astype(np.float32).ravel(); q['faces'] = I.astype(np.uint32).ravel(); q.update(); sc = mi.load_dict({'type': 'scene', 'm': m})
    rng = np.random.default_rng(1); acc = np.zeros(len(p))
    for k in range(rays):
        d = rng.normal(size=(len(p), 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d = d + n; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6; o = p + n * 0.004 + d * 0.002
        hit = np.array(sc.ray_test(mi.Ray3f(mi.Point3f(*o.T.astype(np.float32)), mi.Vector3f(*d.T.astype(np.float32)), 0.6, 0., mi.Color0f() if hasattr(mi, 'Color0f') else []))); acc += ~hit
    return acc / rays

def person(a):
    n, md, cd, ld = a; c = CAST[n]; s = sex(n); z = dict(np.load(f'{md}/{n}.npz')); info = json.load(open(os.path.join(md, '../isl/islands.json')))[n]; t, _ = islands(z); tr, _ = classify(n, z['body_w'], z['body_i'], t, info)
    walk, idle = np.load(f'{cd}/{s}_walk_b.npz'), np.load(f'{cd}/{s}_idle_a.npz'); rp = walk['rp']; out = {}; rec = dict(name=n, sex=s, role=c.get('role', 'student'), seasons=c['s'])
    # --- textures: body
    col = lin(load_tga(tex(n, 'body', 'color'), BS)[..., :3] / 255.); masks = {g: raster(z['body_uv'], z['body_i'][tr == g], BS) for g in range(6)}; cov = np.maximum.reduce(list(masks.values())); means = {}
    for g in (TOP, BOTTOM, SHOE, UNDER, HAND, SKIN):
        m = masks[g] > 128
        if m.sum() < 50: continue
        means[g] = [round(float(v), 4) for v in col[m].mean(0)]; mode = {TOP: c['top'], BOTTOM: 'tint' if c['bottom'] == 'same' else c['bottom'], SHOE: 'tint'}.get(g, 'keep')
        if mode == 'tint':
            y = lum(col); k = cv2.dilate(masks[g], np.ones((13, 13), np.uint8)) > 0; k &= ~np.logical_or.reduce([masks[h] > 128 for h in range(6) if h != g]); mu = np.median(y[m]) * .5 + y[m].mean() * .5; v = (y / mu) ** 0.9 * MEAN; col[k] = np.clip(v, 0.02, 0.98)[k][:, None]
        elif mode == 'denim': means[g] = [round(float(v), 4) for v in col[m].mean(0)]
    col = fill(col.astype(np.float32), cov); cv2.imwrite(f'{ld}/body_{n}.png', np.round(srgb(col)[..., ::-1] * 255).astype(np.uint8))
    def normals(part, cv_, S, base):
        f = tex(n, part, 'normal'); N = load_tga(f, S)[..., :3].astype(np.float32) if f else np.full((S, S, 3), (128, 128, 255), np.float32); sp = tex(n, part, 'specular'); g = load_tga(sp, S)[..., :3].astype(np.float32).mean(-1) / 255 if sp else np.zeros((S, S)); R = np.clip(base - 1.1 * g, 0.28, 1) * 255
        x = np.dstack([N[..., :2], R]).astype(np.float32); return fill(x, cv_)
    base = np.full((HS, HS), .92, np.float32); small = {g: cv2.resize(masks[g], (HS, HS), interpolation=cv2.INTER_AREA) for g in masks}
    base[np.maximum(small[SKIN], small[HAND]) > 100] = .68; base[small[SHOE] > 100] = .7
    if n in ('Male_Adult_04', 'Female_Adult_04'): base[small[TOP] > 100] = .62
    nb = normals('body', cv2.resize(cov, (HS, HS), interpolation=cv2.INTER_AREA), HS, base); cv2.imwrite(f'{ld}/nbody_{n}.png', np.round(nb[..., ::-1]).clip(0, 255).astype(np.uint8))
    # --- textures: head
    hc = lin(load_tga(tex(n, 'head', 'color'), HS)[..., :3] / 255.).astype(np.float32); hm = raster(z['head_uv'], z['head_i'], HS); full = lin(load_tga(tex(n, 'head', 'color'), 1024)[..., :3] / 255.)
    cv2.imwrite(f'{ld}/head_{n}.png', np.round(srgb(fill(hc, hm))[..., ::-1] * 255).astype(np.uint8)); nh = normals('head', hm, HS, np.full((HS, HS), .66, np.float32)); cv2.imwrite(f'{ld}/nhead_{n}.png', np.round(nh[..., ::-1]).clip(0, 255).astype(np.uint8))
    face = full[int(.36 * 1024):int(.46 * 1024), int(.4 * 1024):int(.6 * 1024)]; skinc = np.median(face.reshape(-1, 3), 0); rec['skin'] = [round(float(v), 4) for v in skinc]
    uvh = z['head_uv']; px = np.clip((uvh * [1024, -1024] + [0, 1024]).astype(int), 2, 1021); vc = np.array([full[y - 2:y + 3, x - 2:x + 3].reshape(-1, 3).mean(0) for x, y in px]); chroma = lambda q: q / (q.sum(-1, keepdims=True) + 1e-4)
    # hair on the scalp: darker or greyer than skin, above the jaw. Eyes, teeth and tongue sit in the lower corner of the map.
    eye = (uvh[:, 1] < 0.27) & (uvh[:, 0] < 0.36) & (vc[:, 2] >= 0); d = np.abs(chroma(vc) - chroma(skinc)).max(-1) / .07 + np.clip(1 - lum(vc) / (lum(skinc) * .55), 0, 1) * 1.6; hy = z['head_p'][:, 1]; ytop = hy.max(); hairy = np.clip(d - .55, 0, 1) * np.clip((hy - (ytop - .30)) / .05, 0, 1); front = (z['head_p'][:, 2] > np.percentile(z['head_p'][:, 2], 78)) & (hy < ytop - .055); hairy[front] *= .25; hairy[eye] = 0
    rec['hair'] = [round(float(v), 4) for v in (vc[hairy > .8].mean(0) if (hairy > .8).any() else skinc)]
    if 'hair_p' in z:
        im = load_tga(tex(n, 'opacity', 'color'), HS).astype(np.float32) / 255; al = im[..., 3]; rgb = fill(lin(im[..., :3]).astype(np.float32), (al > .35).astype(np.float32)); cv2.imwrite(f'{ld}/hair_{n}.png', np.round(np.dstack([srgb(rgb)[..., ::-1], al]) * 255).astype(np.uint8)); m = al > .6; rec['strand'] = [round(float(v), 4) for v in lin(im[..., :3])[m].mean(0)]
    # Hair strips are fins on the scalp, stored once per side. Keep one side, and light them like the scalp they stand on.
    if 'hair_p' in z:
        from scipy.spatial import cKDTree
        I = z['hair_i']; key = np.sort(np.unique(np.round(z['hair_p'] * 5000).astype(int), axis=0, return_inverse=True)[1].ravel()[I], 1); _, first = np.unique(key, axis=0, return_index=True); I = I[np.sort(first)]
        dd, ii = cKDTree(z['head_p']).query(z['hair_p'], 10); w = 1 / (dd + .006); nn = np.einsum('ik,ikc->ic', w, z['head_n'][ii]); z['hair_n'] = (nn / (np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9)).astype(np.float32); z['hair_i'] = I
    # --- geometry
    reg = {}; r = np.zeros(len(z['body_p']), int); r[z['body_i'].ravel()] = np.repeat(tr, 3); reg['body'] = r; reg['head'] = np.where(eye, EYE, SKIN); mask = {'body': np.ones(len(r)), 'head': hairy}
    if 'hair_p' in z: reg['hair'] = np.full(len(z['hair_p']), HAIR); mask['hair'] = np.ones(len(z['hair_p']))
    parts = [k for k in ('body', 'head', 'hair') if k + '_p' in z]; off = np.cumsum([0] + [len(z[k + '_p']) for k in parts]); D, tt = fk(local(idle, 0), rp)
    P0 = np.concatenate([z[k + '_p'] for k in parts]); N0 = np.concatenate([z[k + '_n'] for k in parts]); W0 = np.concatenate([z[k + '_w'] for k in parts]).astype(float); solid = [i for i, k in enumerate(parts) if k != 'hair']; PI, NI = skin(P0, N0, W0, D, tt); NI /= np.linalg.norm(NI, axis=1, keepdims=True) + 1e-9
    ao = occlusion(PI, NI, np.concatenate([z[parts[i] + '_i'] + off[i] for i in solid])); L = np.repeat(np.eye(3)[None], len(NAMES), 0); L[NB:NB + NF] = local(walk, 4)[NB:NB + NF]; D, tt = fk(L, rp); PR, NR = skin(P0, N0, W0, D, tt); NR /= np.linalg.norm(NR, axis=1, keepdims=True) + 1e-9
    WR = W0.copy()
    for h in (HANDL, HANDR): f = [i for i in range(NB, NB + NF) if (NAMES[i][1] == 'L') == (h == HANDL)]; WR[:, h] += WR[:, f].sum(1); WR[:, f] = 0
    hd = NAMES.index('head'); fc = list(range(NB + NF, len(NAMES))); WR[:, hd] += WR[:, fc].sum(1); WR[:, fc] = 0
    far = []; tg = {'body': (None, 1750, 560, 190), 'head': (None, 900, 230, 62), 'hair': (None, .62, .3, .12)}
    for i, k in enumerate(parts):
        sl = slice(off[i], off[i + 1]); I = z[k + '_i'].astype(np.int64); uv = z[k + '_uv'].copy(); uv[:, 1] = 1 - uv[:, 1]; p0, n0 = P0[sl], N0[sl]; pr, nr = PR[sl], NR[sl]; g, m, o = reg[k], mask[k], ao[sl]; lods = []
        for L_ in range(4):
            if L_ == 0: J, p, nn, w = I, p0, n0, W0[sl]
            else:
                T = tg[k][L_]; T = int(T * len(I)) if T < 1 else T; p, nn, w = pr, nr, WR[sl]; src = I if k != 'head' else I[~(eye[I].all(1) & (p0[I][:, :, 2].max(1) < .055 + (0.02 if s == 'm' else .05)))]; J = simplify(pr, np.concatenate([nr * .35, uv * .5, m[:, None] * .3], 1), [1.] * 6, src, T, .03 if L_ < 3 else .2)
            J, (p, nn, uv_, w, g_, m_, o_) = compact(J, p, nn, uv, w, g, m, o); j4, w4 = four(w); e = dict(I=J, p=p, n=nn, uv=uv_, j=j4, w=w4, r=np.stack([g_ * 32, np.round(np.clip(m_, 0, 1) * 255), np.round(np.clip(o_, 0, 1) * 255)], 1).astype(np.uint8)); (lods if L_ < 3 else far).append(e)
        out[k] = lods
    # far figure: one mesh, colour per vertex
    fv = 0; F = {q: [] for q in ('I', 'p', 'n', 'j', 'w', 'r', 'c')}; maps = {'body': col, 'head': hc, 'hair': None}
    for k, e in zip(parts, far):
        if k == 'hair': cc = np.repeat(np.array(rec.get('strand', rec['hair']))[None], len(e['p']), 0)
        else: M = cv2.resize(maps[k], (128, 128), interpolation=cv2.INTER_AREA); q = np.clip((e['uv'] * 128).astype(int), 0, 127); cc = M[q[:, 1], q[:, 0]]
        F['I'].append(e['I'] + fv); fv += len(e['p']); F['c'].append(np.round(srgb(cc) * 255).astype(np.uint8)); [F[q].append(e[q]) for q in ('p', 'n', 'j', 'w', 'r')]
    out['far'] = [{q: np.concatenate(v) for q, v in F.items()}]; rec['means'] = {RNAMES[g]: v for g, v in means.items()}; rec['modes'] = dict(top=c['top'], bottom=c['bottom']); rec['colours'] = dict(top=c.get('tc', []), bottom=c.get('bc', []), shoe=c['shoe'], scarf=c.get('scarf', []))
    print(n, {k: [len(e['I']) for e in v] for k, v in out.items()}, 'skin', rec['skin'], 'hair', rec['hair'], flush=True); return rec, out

class Bin:
    """columns of small integers, delta coded, low and high bytes apart, deflated once at the end"""
    def __init__(s): s.b = []; s.n = 0
    def add(s, a, bits):
        a = np.asarray(a, np.int64); a = a.reshape(len(a), -1); m = 1 << bits; d = (np.diff(a, axis=0, prepend=0) + m // 2) % m - m // 2; z = np.where(d < 0, -2 * d - 1, 2 * d) & (65535 if bits == 16 else 255); f = z.T.ravel(); at = s.n
        if bits == 16: x = np.concatenate([(f & 255).astype(np.uint8), (f >> 8).astype(np.uint8)])
        else: x = f.astype(np.uint8)
        s.b.append(x.tobytes()); s.n += len(x); return at
    def geo(s, e):
        g = dict(v=len(e['p']), t=len(e['I']), p=s.add(np.round(e['p'] * 8000), 16), n=s.add(np.round(e['n'] * 127), 8), j=s.add(e['j'], 8), w=s.add(e['w'], 8), r=s.add(e['r'], 8), i=s.add(e['I'].reshape(-1, 1), 16))
        if 'uv' in e: g['uv'] = s.add(np.round(np.clip(e['uv'], 0, 1) * 65535), 16)
        if 'c' in e: g['c'] = s.add(e['c'], 8)
        return g
if __name__ == '__main__':
    md, cd, gen, ld, *names = sys.argv[1:]; os.makedirs(ld, exist_ok=True); os.makedirs(gen, exist_ok=True); names = names or list(CAST)
    with ProcessPoolExecutor(8) as ex: res = list(ex.map(person, [(n, md, cd, ld) for n in names]))
    B = Bin(); people = []
    for rec, out in res: rec['parts'] = {k: [B.geo(e) for e in v] for k, v in out.items()}; people.append(rec)
    body = [r['name'] for r, _ in res]; hair = [r['name'] for r, o in res if 'hair' in o]
    for i, (r, o) in enumerate(res): r['layer'] = i; r['hairLayer'] = hair.index(r['name']) if r['name'] in hair else -1
    raw = b''.join(B.b); open(f'{gen}/people.bin.z', 'wb').write(zlib.compress(raw, 9)); json.dump(dict(palette=PAL, mean=MEAN, scale=1 / 8000, people=people), open(f'{gen}/people.json', 'w'), separators=(',', ':')); json.dump(dict(body=body, hair=hair), open(f'{ld}/order.json', 'w'))
    print('people', len(people), 'raw %.1f MB' % (len(raw) / 1e6), 'packed %.1f MB' % (os.path.getsize(f'{gen}/people.bin.z') / 1e6), 'json %.0f kB' % (os.path.getsize(f'{gen}/people.json') / 1e3))
