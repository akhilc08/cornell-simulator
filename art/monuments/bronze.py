"""The bronzes, from closed surface to app files. Forge or second machine:
   $GEO art/monuments/bronze.py white ~/scratch/bronze/white_hi.npz [--size 2048] [--out DIR]
In: V, F of the finished surface in the statue's own frame (origin on the plinth's top, x east, y north before the plinth's turn, metres), from art/monuments/bronze/.
Out: gen/monuments/bronze-<which>.lod{0,1,2}.glb, .color/.normal/.orm.ktx2, and the entry in bronze.json that web/src/world/monuments/bronze.ts reads
(on, pos, lods, color = albedo, normal = tangent space, orm = sky, roughness, bare metal).
Steps: measure rain, run-off and shelter on the fine surface -> patina -> thin it to three levels -> unwrap level 0 -> bake; levels 1 and 2 use level 0's unwrap."""
import os, sys, json, subprocess, time, multiprocessing as mp, numpy as np, cv2, trimesh, numba as nb, scipy.sparse as sp
from scipy.spatial import cKDTree
A = sys.argv[1:]; w, src = A[0], os.path.expanduser(A[1]); SZ = int(A[A.index('--size') + 1]) if '--size' in A else 2048; HERE = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.abspath(os.path.expanduser(A[A.index('--out') + 1])) if '--out' in A else os.path.join(HERE, '../../web/public/gen/monuments'); TMP = os.path.expanduser(f'~/scratch/bronze/tmp_{w}'); os.makedirs(TMP, exist_ok=True); os.makedirs(GEN, exist_ok=True); CPU = 10; SS = 2
WHO = dict(white=dict(on='statue-white', pos=(95.65, 165.56, 248.43), turn=2.76, tris=(80000, 15000, 2500), focus=((.22, .11, 1.88), .27), hands=[((-.33, .12, 1.17), .16), ((-.33, -.44, 1.12), .15)], chair=lambda V, N: .42 * np.clip((V[:, 0] - .52) / .03, 0, 1) * (V[:, 2] < 1.74) * (N[:, 2] < .6) + .30 * (abs(V[:, 1] - .005) > .43 - .02 * (V[:, 0] - .2)) * (V[:, 0] > -.2) * (V[:, 0] < .53) * (V[:, 2] < 1.1) * (V[:, 2] > .205) * (abs(N[:, 1]) > .5) * (abs(V[:, 1] - .005) < .525), green=.70, brown=.22, wear=[((-.62, -.36, 1.12), .16, .5), ((-1.0, -.42, .5), .16, .35), ((-.72, .1, .28), .16, .35)]),
           ezra=dict(keep=.72, on='statue-ezra', pos=(-19.80, 160.20, 244.135), turn=2.76, tris=(80000, 15000, 2500), focus=((.30, -.12, 2.67), .21), hands=[((.34, -.60, 1.5), .12), ((.24, .28, 1.52), .12)], green=.78, brown=.42, chair=lambda V, N: .34 * (V[:, 0] < -.09) * (V[:, 2] < 1.5) * (V[:, 2] > .18) + .42 * (V[:, 1] < -.22) * (V[:, 0] < .10) * (V[:, 2] < 1.2) * (V[:, 2] > .18) + .40 * (V[:, 2] < 1.45) * (V[:, 2] > .30) * (V[:, 0] > .05) * (abs(V[:, 1] + .03) < .16) * (N[:, 2] < .5), sky=.22, dry=.24, silver=.42, pal=((.022, .038, .038), (.058, .134, .130), (.132, .284, .272)), wear=[((.43, -.225, .23), .10, .5), ((.30, .105, .23), .10, .5)]))[w]
# ------------------------------------------------------------------ rays
_M = None
@nb.njit
def run_off(order, ptr, nbr, z, take, up):
    """Rain taken at each point handed down along the steepest edge; what hangs over drips off."""
    q = take.copy()
    for i in order:
        b, bz = -1, z[i]
        for k in range(ptr[i], ptr[i + 1]):
            j = nbr[k]
            if z[j] < bz: bz, b = z[j], j
        if b >= 0: q[b] += q[i] * (.985 if up[i] > -.55 else .6)
    return q
def smooth(L, a, n):
    for _ in range(n): a = L @ a
    return a
def patina(V, F, d):
    """Per point of the fine surface: albedo (linear), roughness, bare metal, sky. Openness and rain come measured from bronze/tomesh.py."""
    M = trimesh.Trimesh(V, F, process=False); N = d['N'].astype(float); n = len(V); op, rain = d['op'].astype(float), d['rain'].astype(float); rain /= max(np.percentile(rain, 98), 1e-6); r = np.random.default_rng(5)
    e = M.edges_unique; E = np.r_[e, e[:, ::-1]]; Gm = sp.csr_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)); L = Gm + sp.eye(n); L = sp.diags(1 / np.ravel(L.sum(1))) @ L; L = L.tocsr()
    q = run_off(np.argsort(-V[:, 2]), Gm.indptr, Gm.indices, V[:, 2], np.clip(rain, 0, 1) * r.uniform(.3, 1.7, n), N[:, 2]); q = np.log1p(q); q = smooth(L, q, 5); q /= np.percentile(q, 97); wide = smooth(L, q, 60)
    Hn = smooth(L, N, 3); edge = np.ravel((L @ V - V).__mul__(Hn).sum(1)); edge = -smooth(L, edge, 2); edge /= np.percentile(abs(edge), 92); broad = smooth(L, V, 40); bulge = ((V - broad) * N).sum(1); bulge = bulge / np.percentile(abs(bulge), 92)
    def noise(f, s): 
        p = V * f; i = np.floor(p).astype(np.int64); u = p - i; u = u * u * (3 - 2 * u); rnd = lambda a, b, c: ((np.sin((a * 127.1 + b * 311.7 + c * 74.7 + s * 19.19)) * 43758.5453) % 1); o_ = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1): o_ = o_ + rnd(i[:, 0] + a, i[:, 1] + b, i[:, 2] + c) * abs(1 - a - u[:, 0]) * abs(1 - b - u[:, 1]) * abs(1 - c - u[:, 2])
        return o_
    n1, n2, n3 = noise(9., 1) - .5, noise(34., 2) - .5, noise(120., 3) - .5; sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
    streak = np.clip(q - wide, -1, 1)                                                                                                                 # channels against their surroundings
    g = WHO['green'] + .42 * (np.clip(rain, 0, 1.2) - .30) + .55 * (wide - .35) + .75 * streak + .26 * np.clip(edge, -1, 1) + .20 * np.clip(bulge, -1.2, 1.2) + .30 * n1 + .22 * n2 + .12 * n3 - .60 * (1 - op); g = g - WHO.get('chair', lambda V, N: 0)(V, N) - WHO.get('dry', 0) * np.clip(1 - rain / .45, 0, 1); g = sm(.02, .98, g)
    dark, mid, pale = np.array([.024, .036, .033]), np.array([.066, .110, .092]), np.array([.142, .212, .176]); c = np.where(g[:, None] < .5, dark + (mid - dark) * (g[:, None] * 2), mid + (pale - mid) * (g[:, None] * 2 - 1))
    if 'pal' in WHO: dark, mid, pale = map(np.array, WHO['pal']); c = np.where(g[:, None] < .5, dark + (mid - dark) * (g[:, None] * 2), mid + (pale - mid) * (g[:, None] * 2 - 1))
    if 'sky' in WHO: c = c * (1 + WHO['sky'] * np.clip(N[:, 2:] * 1.4 + .15, 0, 1) * np.array([.7, 1., 1.05]))
    brown = sm(.1, .6, .5 - n1 - g * .7)[:, None]; brown = brown * WHO['brown']; c = c * (1 - brown) + np.array([.046, .039, .027]) * brown
    wear = np.clip(sum(k * np.exp(-(np.linalg.norm(V - np.array(p), axis=1) / s) ** 2) for p, s, k in WHO['wear']) if WHO['wear'] else np.zeros(n), 0, 1) * sm(-.2, .8, bulge); bare = np.clip(.24 + .22 * (1 - g) + .30 * wear + .10 * np.clip(edge, 0, 1), 0, .7); c = c * (1 - wear[:, None] * .4) + np.array([.23, .19, .11]) * wear[:, None] * .4; c *= (1 + .16 * n3)[:, None]
    c = c * (1 - bare[:, None]) + np.maximum(c * 1.5, np.array([.16, .145, .10]) * (.5 + .5 * (1 - g))[:, None]) * bare[:, None]; rub = WHO.get('silver', 0) * sm(.35, 1.2, edge + .5 * n2) * sm(-.3, .6, bulge); c = c * (1 - rub[:, None]) + np.array([.27, .275, .245]) * rub[:, None]; bare = np.clip(bare + .5 * rub, 0, .8); rough = np.clip(.40 + .10 * g + .10 * n2 + .08 * n3 - .14 * wear - .05 * np.clip(edge, 0, 1), .3, .85); print('green', np.percentile(g, (10, 50, 90)).round(2), 'open', np.percentile(op, (10, 50, 90)).round(2)); return np.clip(c, .012, .6), rough, bare, np.clip(op, .03, 1), N
# ------------------------------------------------------------------ levels
BL = r'''
import bpy, sys, numpy as np
src, out, tris, wt = sys.argv[sys.argv.index('--') + 1:]; tris = int(tris); d = np.load(src); V, F = d['V'], d['F']; me = bpy.data.meshes.new('m'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype('f4').ravel()); me.loops.add(len(F) * 3); me.loops.foreach_set('vertex_index', F.astype('i4').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, len(F) * 3, 3, dtype='i4')); me.update(calc_edges=True); ob = bpy.data.objects.new('m', me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob
W = d['W']; g = ob.vertex_groups.new(name='w')
for q in range(17):
    i = np.nonzero(np.round(W * 16).astype(int) == q)[0]
    if len(i): g.add(i.tolist(), q / 16, 'REPLACE')
m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris / len(F)); m.use_collapse_triangulate = True
if float(wt) > 0: m.vertex_group = 'w'; m.vertex_group_factor = float(wt); m.invert_vertex_group = False
dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg).to_mesh(); e.calc_loop_triangles(); v = np.empty(len(e.vertices) * 3, 'f4'); e.vertices.foreach_get('co', v); f = np.empty(len(e.loop_triangles) * 3, 'i4'); e.loop_triangles.foreach_get('vertices', f); np.savez(out, V=v.reshape(-1, 3), F=f.reshape(-1, 3)); print('level', len(f) // 3)
'''
def thin(V, F, W, tris, k, wt):
    np.savez(f'{TMP}/in{k}.npz', V=V, F=F, W=W); open(f'{TMP}/thin.py', 'w').write(BL); r = subprocess.run(['blender', '-b', '--factory-startup', '-t', str(CPU), '-P', f'{TMP}/thin.py', '--', f'{TMP}/in{k}.npz', f'{TMP}/out{k}.npz', str(tris), str(wt)], capture_output=True, text=True)
    if not os.path.exists(f'{TMP}/out{k}.npz'): sys.exit(r.stdout[-2000:] + r.stderr[-2000:])
    q = np.load(f'{TMP}/out{k}.npz'); return clean(q['V'].astype(float), q['F'])
def clean(V, F): m = trimesh.Trimesh(V, F, process=True); m.update_faces(m.nondegenerate_faces()); m.update_faces(m.unique_faces()); m.remove_unreferenced_vertices(); return np.array(m.vertices), np.array(m.faces)
def tangents(P, N, UV, F):
    e1, e2 = P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]; a, b = UV[F[:, 1]] - UV[F[:, 0]], UV[F[:, 2]] - UV[F[:, 0]]; r = a[:, 0] * b[:, 1] - b[:, 0] * a[:, 1]; r = np.where(abs(r) < 1e-14, 1e-14, r); t = (e1 * b[:, 1:] - e2 * a[:, 1:]) / r[:, None]; s = (e2 * a[:, :1] - e1 * b[:, :1]) / r[:, None]; T, S = np.zeros_like(P), np.zeros_like(P); ar = np.linalg.norm(np.cross(e1, e2), axis=1)[:, None]; nn = lambda q: q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-12)
    for k in range(3): np.add.at(T, F[:, k], nn(t) * ar); np.add.at(S, F[:, k], nn(s) * ar)
    T = nn(T - N * (T * N).sum(1, keepdims=True)); return T, np.where((np.cross(N, T) * S).sum(1) < 0, -1., 1.)
@nb.njit
def raster(UV, F, n, tri, bc):
    for f in range(len(F)):
        a, b, c = UV[F[f, 0]] * n - .5, UV[F[f, 1]] * n - .5, UV[F[f, 2]] * n - .5; ar = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(ar) < 1e-12: continue
        for y in range(max(0, int(np.floor(min(a[1], b[1], c[1])))), min(n - 1, int(np.ceil(max(a[1], b[1], c[1])))) + 1):
            for x in range(max(0, int(np.floor(min(a[0], b[0], c[0])))), min(n - 1, int(np.ceil(max(a[0], b[0], c[0])))) + 1):
                u = ((b[0] - x) * (c[1] - y) - (c[0] - x) * (b[1] - y)) / ar; v = ((c[0] - x) * (a[1] - y) - (a[0] - x) * (c[1] - y)) / ar; q = 1 - u - v; e = -.02
                if u >= e and v >= e and q >= e: tri[y, x] = f; bc[y, x, 0] = u; bc[y, x, 1] = v; bc[y, x, 2] = q
def _first(j): p, r, t = _M.ray.intersects_location(j[0], j[1], multiple_hits=False); return p, r, t
def bake(V, F, N, UV, hi, HV, HF, att):
    """Every texel looks from outside at the fine surface."""
    global _M; n = SZ * SS; tri = np.full((n, n), -1, 'i4'); bc = np.zeros((n, n, 3), 'f4'); raster(UV, F, n, tri, bc); T, sg = tangents(V, N, UV, F); yy, xx = np.nonzero(tri >= 0); f = F[tri[yy, xx]]; b = bc[yy, xx].astype(float); mixv = lambda a: (a[f] * b[..., None]).sum(1); P = mixv(V); Nn = mixv(N); Nn /= np.linalg.norm(Nn, axis=1, keepdims=True); Tt = mixv(T); Tt -= Nn * (Tt * Nn).sum(1, keepdims=True); Tt /= np.maximum(np.linalg.norm(Tt, axis=1, keepdims=True), 1e-9); B = np.cross(Nn, Tt) * sg[f[:, 0]][:, None]; print('texels', len(P), 'mm a texel', round(float(np.median(np.linalg.norm(np.diff(P[:200000], axis=0), axis=1))) * 1000 * SS, 2), flush=True)
    d, i = cKDTree(HV).query(P, workers=CPU); H = i.copy(); _M = trimesh.Trimesh(HV, HF, process=False); _M.ray.intersects_first(P[:1], -Nn[:1]); m = 400000; J = [(P[k:k + m] + Nn[k:k + m] * .012, -Nn[k:k + m]) for k in range(0, len(P), m)]; tid = np.full(len(P), -1); loc = np.zeros_like(P)
    with mp.get_context('fork').Pool(CPU) as p:
        for k, (q, r, t) in enumerate(p.imap(_first, J)): tid[k * m + r] = t; loc[k * m + r] = q
    ok = (tid >= 0) & (np.linalg.norm(loc - P, axis=1) < .02); hf = HF[np.maximum(tid, 0)]; tb = trimesh.triangles.points_to_barycentric(HV[hf[ok]], loc[ok]); out = {k: a[i].astype('f4') for k, a in att.items()}
    for k, a in att.items(): out[k][ok] = (a[hf[ok]] * tb.reshape(-1, 3, *([1] * (a.ndim - 1)))).sum(1)
    nn = out['N']; nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9); bad = (nn * Nn).sum(1) < .05; nn[bad] = Nn[bad]; ts = np.stack([(nn * Tt).sum(1), (nn * B).sum(1), (nn * Nn).sum(1)], 1); print('texels that met the fine surface', round(float(ok.mean()), 3), flush=True); ok.mean() < .9 and sys.exit('level 0 is too coarse for its surface: nothing written'); R = {}
    out['N'] = ts
    for k, a in out.items():
        q = np.zeros((n, n, a.shape[1] if a.ndim > 1 else 1), 'f4'); q[yy, xx] = a.reshape(len(a), -1); c = np.zeros((n, n, 1), 'f4'); c[yy, xx] = 1; q = cv2.resize(q * c, (SZ, SZ), interpolation=cv2.INTER_AREA).reshape(SZ, SZ, -1); c = cv2.resize(c, (SZ, SZ), interpolation=cv2.INTER_AREA)[..., None]; h = c[..., 0] > .02; q = np.where(h[..., None], q / np.maximum(c, .02), 0)
        from scipy import ndimage as ndi; j = ndi.distance_transform_edt(~h, return_distances=False, return_indices=True); R[k] = q[j[0], j[1]]
    return R
def detail(V, F, N, UV, W, turn):
    """Points for the app: y up, north is -z."""
    c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn)); Q = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); r = lambda a: (lambda b: np.stack([b[:, 0], b[:, 2], -b[:, 1]], 1))(a @ Q.T); return r(V), r(N)
def glb(path, V, N, UV, T, F):
    raw = path[:-4] + '.raw.glb'; vis = trimesh.visual.TextureVisuals(uv=np.c_[UV[:, 0], 1 - UV[:, 1]]); m = trimesh.Trimesh(V, F, vertex_normals=N, visual=vis, process=False); open(raw, 'wb').write(trimesh.exchange.gltf.export_glb(trimesh.Scene(m), include_normals=True)); r = subprocess.run(['gltfpack', '-i', raw, '-o', path, '-cc', '-vp', '15', '-vn', '12', '-vtf', '-kn', '-kv'], capture_output=True, text=True); os.remove(raw)
    if not os.path.exists(path): sys.exit(r.stdout + r.stderr)
def ktx(path, im, srgb, normal=False):
    png = path[:-5] + '.png'; cv2.imwrite(png, np.clip(im[..., ::-1] * 255 + .5, 0, 255).astype('u1')); os.path.exists(path) and os.remove(path); K = next((q for q in (os.path.expanduser('~/opt/ktx/bin/ktx'), 'ktx') if os.path.exists(q)), 'ktx'); env = dict(os.environ, LD_LIBRARY_PATH=os.path.expanduser('~/opt/ktx/lib') + ':' + os.environ.get('LD_LIBRARY_PATH', '')); r = subprocess.run([K, 'create', '--format', 'R8G8B8_SRGB' if srgb else 'R8G8B8_UNORM', '--assign-tf', 'srgb' if srgb else 'linear', '--assign-primaries', 'bt709', '--encode', 'uastc', '--uastc-quality', '2', '--uastc-rdo', '--uastc-rdo-l', '.4' if normal else '1.0', '--zstd', '18', '--generate-mipmap', '--threads', str(CPU), png, path], capture_output=True, text=True, env=env); os.replace(png, f'{TMP}/' + os.path.basename(png))
    if r.returncode: sys.exit('ktx: ' + r.stderr + r.stdout)
def small(st):
    """512 and 256 versions for the middle and far levels, from the full pictures left in TMP. No white seams: the pictures are filled outside the unwrap."""
    O = {}
    for n in (512, 256):
        for k in ('color', 'normal', 'orm'):
            im = cv2.imread(f'{TMP}/{st}.{k}.png')[..., ::-1].astype('f4') / 255
            if k == 'color': im = np.where(im <= .04045, im / 12.92, ((im + .055) / 1.055) ** 2.4)
            im = cv2.resize(im, (n, n), interpolation=cv2.INTER_AREA)
            if k == 'color': im = np.where(im <= .0031308, im * 12.92, 1.055 * np.maximum(im, 1e-6) ** (1 / 2.4) - .055)
            if k == 'normal': q = im * 2 - 1; im = q / np.maximum(np.linalg.norm(q, axis=2, keepdims=True), 1e-6) * .5 + .5
            f = f'{st}.{k}-{n}.ktx2'; ktx(f'{GEN}/{f}', im, k == 'color', k == 'normal'); O.setdefault(k, []).append(f'monuments/{f}')
    return O
def main():
    if '--small' in A:                                                                                           # only the small pictures, everything else stays
        J = f'{GEN}/bronze.json'; B = json.load(open(J)); B[w]['small'] = small(f'bronze-{w}'); B[w]['v'] = int(time.time()); json.dump(B, open(J, 'w'), indent=1); print(B[w]['small']); return
    t0 = time.time(); d = np.load(src); V, F = d['V'].astype(float), d['F']; print('fine surface', len(V), len(F), 'box', V.min(0).round(3), V.max(0).round(3)); col, ro, bare, sky, N = patina(V, F, d); foc = np.exp(-(np.linalg.norm(V - np.array(WHO['focus'][0]), axis=1) / WHO['focus'][1]) ** 6)
    for p, s in WHO['hands']: foc = np.maximum(foc, .8 * np.exp(-(np.linalg.norm(V - np.array(p), axis=1) / s) ** 4))
    C = f'{TMP}/levels.npz'; again = '--patina' in A and os.path.exists(C); n = WHO['tris']                                                       # --patina: same surface and unwrap, new colours
    if again: q = np.load(C); L0, L1, L2 = [(q[f'V{k}'], q[f'F{k}']) for k in range(3)]
    else: L0 = thin(V, F, 1 - WHO.get('keep', 1.) * foc, n[0], 0, 1.5); L1 = thin(*L0, np.zeros(len(L0[0])), n[1], 1, 0); L2 = thin(*L1, np.zeros(len(L1[0])), n[2], 2, 0); print('levels', [len(q[1]) for q in (L0, L1, L2)], round(time.time() - t0), 's', flush=True)
    import xatlas; at = xatlas.Atlas()
    if again: vm, f0, uv = q['vm'], q['f0'], q['uv']
    else: at = xatlas.Atlas(); v0 = L0[0]; fd = np.linalg.norm(v0[L0[1]].mean(1) - np.array(WHO['focus'][0]), axis=1); sc = np.ones(len(v0)); at.add_mesh(v0.astype('f4'), L0[1].astype('u4')); co = xatlas.ChartOptions(); co.max_iterations = 2; co.normal_deviation_weight = 1.2; co.max_cost = 4.; po = xatlas.PackOptions(); po.resolution = SZ; po.padding = 5; po.bilinear = True; at.generate(co, po); vm, f0, uv = at[0]; print('unwrap', at.width, at.height, 'charts', at.chart_count, 'fill', round(at.utilization, 3) if np.isscalar(at.utilization) else at.utilization, round(time.time() - t0), 's', flush=True); f0 = f0.astype(int); uv = uv.astype(float); np.savez(C, vm=vm, f0=f0, uv=uv, **{f'V{k}': q[0] for k, q in enumerate((L0, L1, L2))}, **{f'F{k}': q[1] for k, q in enumerate((L0, L1, L2))})
    P0 = L0[0][vm]; n0 = np.array(trimesh.Trimesh(*L0, process=False).vertex_normals)[vm]; R = bake(P0, f0, n0, uv, None, V, F, dict(N=N, col=col, r=ro, m=bare, a=sky)); T0, s0 = tangents(P0, n0, uv, f0); st = f'bronze-{w}'
    lin = np.clip(R['col'], 0, 1); srgb = np.where(lin <= .0031308, lin * 12.92, 1.055 * np.maximum(lin, 1e-6) ** (1 / 2.4) - .055); nm = R['N'] / np.maximum(np.linalg.norm(R['N'], axis=2, keepdims=True), 1e-6); ktx(f'{GEN}/{st}.color.ktx2', srgb, True); ktx(f'{GEN}/{st}.normal.ktx2', nm * .5 + .5, False, True); ktx(f'{GEN}/{st}.orm.ktx2', np.concatenate([R['a'], R['r'], R['m']], 2), False); a, b = detail(P0, f0, n0, uv, None, WHO['turn']); glb(f'{GEN}/{st}.lod0.glb', a, b, uv, T0, f0)
    # lower levels: cut along level 0's seams, textures shared
    m0 = trimesh.Trimesh(P0, f0, process=False)
    for k, q in ((1, L1), (2, L2)):
        v, f = q; nn = np.array(trimesh.Trimesh(v, f, process=False).vertex_normals); at = xatlas.Atlas(); at.add_mesh(v.astype('f4'), f.astype('u4')); fc = v[f].mean(1); _, _, t = trimesh.proximity.closest_point(m0, fc); ch = chart(f0, len(P0)); vv, uu, NN, ff, seen = [], [], [], [], {}
        for i, tr in enumerate(f):
            c = ch[f0[t[i], 0]]; row = []
            for j in tr:
                key = (j, c)
                if key not in seen: seen[key] = len(vv); vv.append(v[j]); NN.append(nn[j]); uu.append(c)
                row.append(seen[key])
            ff.append(row)
        vv, NN, uu, ff = np.array(vv), np.array(NN), np.array(uu), np.array(ff); UV2 = np.zeros((len(vv), 2)); fch = ch[f0[:, 0]]
        for c in np.unique(uu): i = np.nonzero(uu == c)[0]; sub = trimesh.Trimesh(P0, f0[fch == c], process=False); p, _, tt = trimesh.proximity.closest_point(sub, vv[i]); g = sub.faces[tt]; bb = trimesh.triangles.points_to_barycentric(P0[g], p); UV2[i] = (uv[g] * np.nan_to_num(bb, nan=1 / 3)[..., None]).sum(1)
        a, b = detail(vv, ff, NN, UV2, None, WHO['turn']); glb(f'{GEN}/{st}.lod{k}.glb', a, b, UV2, None, ff); print('level', k, len(ff), 'points', len(vv))
    J = f'{GEN}/bronze.json'; B = json.load(open(J)) if os.path.exists(J) else {}; B[w] = dict(on=WHO['on'], pos=list(WHO['pos']), lods=[f'monuments/{st}.lod{k}.glb' for k in range(3)], color=f'monuments/{st}.color.ktx2', normal=f'monuments/{st}.normal.ktx2', orm=f'monuments/{st}.orm.ktx2', small=small(st), v=int(time.time())); json.dump(B, open(J, 'w'), indent=1); print({f: round(os.path.getsize(f'{GEN}/{f}') / 1e6, 2) for f in sorted(os.listdir(GEN)) if f.startswith(st)}, round(time.time() - t0), 's')
def chart(F, n): e = np.r_[F[:, :2], F[:, 1:]]; return sp.csgraph.connected_components(sp.csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)))[1]
if __name__ == '__main__': main()
