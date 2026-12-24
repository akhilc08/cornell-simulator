"""Weather one landmark: python bake.py <slug> [--lods 0,m,1] [--keep] [--size 4.2]. Reads and rewrites gen/heroes/<slug>.lod*.glb, writes the maps beside them. Use tools/weather from the Mac."""
import argparse, ast, json, math, os, subprocess, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..')); sys.path.insert(0, HERE)
GEN = os.path.join(ROOT, 'web/public/gen/heroes'); TMP = os.environ.get('FA_WEATHER_TMP') or os.path.expanduser('~/scratch/weather'); WORLD = os.path.expanduser('~/data/world')
import atlas, meshio, stone, sim
from sim import wp, DEV


def raster_patch(name, x0, y0, x1, y1, step):
    """Heights on a grid over a campus rectangle. Returns z[row from south][col], xs, ys."""
    import rasterio
    from scipy.ndimage import map_coordinates
    f = next((q for q in ([f'{WORLD}/ground/terrain.tif', f'{WORLD}/dtm.tif'] if name == 'ground' else [f'{WORLD}/{name}.tif']) if os.path.exists(q)), None); xs, ys = np.arange(x0, x1 + step, step), np.arange(y0, y1 + step, step)
    if f is None: return None, xs, ys
    with rasterio.open(f) as r:
        t = r.transform; X, Y = np.meshgrid(xs, ys); c, w = (X - t.c) / t.a - .5, (t.f - Y) / t.a - .5; a, b = max(0, int(w.min()) - 1), max(0, int(c.min()) - 1); Z = r.read(1, window=((a, min(r.height, int(w.max()) + 3)), (b, min(r.width, int(c.max()) + 3)))); return map_coordinates(Z.astype('f4'), [w - a, c - b], order=1, mode='nearest'), xs, ys


def grid_mesh(z, xs, ys, keep=None):
    X, Y = np.meshgrid(xs, ys); n, m = X.shape; k = np.arange(n * m).reshape(n, m); a, b, c, d = k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1]; q = np.ones(a.shape, bool) if keep is None else keep; F = np.concatenate([np.stack([a[q], b[q], c[q]], 1), np.stack([a[q], c[q], d[q]], 1)]); return np.c_[X.ravel(), Y.ravel(), z.ravel()].astype('f4'), F


def v3(a): return wp.array(np.ascontiguousarray(a, 'f4'), dtype=wp.vec3, device=DEV)
def fl(a): return wp.array(np.ascontiguousarray(a, 'f4'), dtype=float, device=DEV)
def mesh(P, I): return wp.Mesh(points=v3(P), indices=wp.array(np.ascontiguousarray(I, 'i4').ravel(), dtype=int, device=DEV))


class Bake:
    def __init__(s, slug, log=print):
        s.slug, s.log, s.t0, s.quick, s.stamp, s.fresh, s.K = slug, log, time.time(), False, {}, {}, 4; M = json.load(open(f'{GEN}/manifest.json')) if os.path.exists(f'{GEN}/manifest.json') else {}; s.rec = M.get('heroes', {}).get(slug, {}); s.info = s.info_of(slug); s.pos = np.array(s.rec.get('pos') or s.info.get('origin') or s.measured(slug), float); s.A, s.L, s.glass = stone.tables()
        o = json.load(open(f'{HERE}/buildings.json')).get(slug, {}); y = s.info.get('year') or 1920; s.age = o.get('age', float(np.interp(y, [1870, 1915, 1950, 1975, 2000, 2020], [.8, .7, .65, .5, .22, .1]))); s.opt = o

    @staticmethod
    def measured(slug):
        try: return json.load(open(f'{ROOT}/data/refs/{slug}/measure.json'))['origin']
        except Exception: print(f'  ! no position known for {slug}: level ground, no neighbours'); return (0, 0, 0)

    @staticmethod
    def info_of(slug):
        """INFO of the building's own file, without running it."""
        try:
            for n in ast.parse(open(f'{HERE}/../heroes/{slug}.py').read()).body:
                if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'INFO': return {k.arg: ast.literal_eval(k.value) for k in n.value.keywords if isinstance(k.value, (ast.Constant, ast.List, ast.Tuple, ast.UnaryOp))}
        except Exception: pass
        return {}

    def tick(s, what): t = time.time(); s.log(f'  {t - s.t0:6.1f} s  {what}'); return t

    def unpack(s, lod):
        d = f'{TMP}/{s.slug}/{lod}'; os.makedirs(d, exist_ok=True); s.stamp[lod] = md5(f'{GEN}/{s.slug}.lod{lod}.glb'); r = subprocess.run(['node', f'{HERE}/glb.mjs', 'unpack', f'{GEN}/{s.slug}.lod{lod}.glb', d], capture_output=True, text=True)
        if r.returncode: raise RuntimeError(r.stderr[-600:])
        M = meshio.load(d); meshio.strip(M); return d, M

    # ---- the place
    def place(s, M):
        o = M['opaque']; g = M.get('glass'); P, I = o['P'], o['I']; s.nop = len(I); s.P, s.I, s.mid = P, I, o['raw']['_MATID'][:, 0].astype(int); gP, gI = (g['P'], g['I']) if g else (np.zeros((0, 3)), np.zeros((0, 3), int)); s.gP, s.gI = gP, gI; V = np.concatenate([P, gP]); lo, hi = V.min(0), V.max(0); s.lo, s.hi = lo, hi; x, y, z = s.pos
        G, xs, ys = raster_patch('ground', x + lo[0] - 14, y + lo[1] - 14, x + hi[0] + 14, y + hi[1] + 14, .5); G = np.zeros((len(ys), len(xs)), 'f4') if G is None else G - z; s.gz, s.gx, s.gy = G, xs - x, ys - y; gv, gf = grid_mesh(G, s.gx, s.gy); s.nbl = len(I) + len(gI)
        nv = np.concatenate([P, gP, gv]); nf = np.concatenate([I, gI + len(P), gf + len(P) + len(gP)]); s.nearm = (nv.astype('f4'), nf.astype('i4')); s.near = mesh(nv, nf); s.facemat = np.concatenate([s.mid[I[:, 0]], np.full(len(gI), s.glass), np.full(len(gf), 53)])
        # surroundings: the lidar surface without this building
        D, xs, ys = raster_patch('dsm', x + lo[0] - 110, y + lo[1] - 110, x + hi[0] + 110, y + hi[1] + 110, 1.); 
        if D is None: D, own = np.full((len(ys), len(xs)), -50., 'f4'), None
        else:
            D = D - z; T, _, _ = raster_patch('ground', xs[0], ys[0], xs[-1], ys[-1], 1.); T = T[:D.shape[0], :D.shape[1]] - z; X, Y = np.meshgrid(xs - x, ys - y); n = X.size; f = wp.zeros(n, dtype=int, device=DEV); S = s.world(None); wp.launch(sim.bary_test, n, [S, v3(np.c_[X.ravel(), Y.ravel(), np.full(n, hi[2] + 5)]), v3(np.tile([0, 0, -1.], (n, 1))), f, wp.zeros(n, dtype=wp.vec2, device=DEV), wp.zeros(n, dtype=float, device=DEV)], device=DEV); f = f.numpy().reshape(X.shape); from scipy.ndimage import binary_closing, binary_dilation, binary_fill_holes; own = binary_dilation(binary_fill_holes(binary_closing((f >= 0) & (f < s.nbl), iterations=2)), iterations=3); D = np.where(own, T - .5, np.where(D - T < 1.2, T - .3, D))
        dv, df = grid_mesh(D, xs - x, ys - y); s.farm = (dv, df.astype('i4')); s.far = mesh(dv, df); s.dsm = (D, xs - x, ys - y)

    def ground(s, X, Y):
        from scipy.ndimage import map_coordinates
        return map_coordinates(s.gz, [(np.asarray(Y) - s.gy[0]) / .5, (np.asarray(X) - s.gx[0]) / .5], order=1, mode='nearest')

    def world(s, a):
        S = sim.World(); S.near = s.near.id; S.far = s.far.id if hasattr(s, 'far') else s.near.id; S.nop = s.nop; S.nbl = s.nbl; S.W, S.H = (a.W, a.H) if a else (1, 1); S.uv = wp.array((a.uv if a else np.zeros((s.nop, 3, 2))).reshape(-1, 2).astype('f4'), dtype=wp.vec2, device=DEV); S.mat = wp.array(s.facemat.astype('i4'), dtype=int, device=DEV); return S

    # ---- the sheet
    def texel_size(s, z, n):
        """Metres per texel: fine where people stand."""
        C = s.P[s.I].mean(1); h = C[:, 2] - s.ground(C[:, 0], C[:, 1]); d = np.interp(h, [3.2, 3.21, 7.5, 7.51, 15, 15.01, 30], [.045, .065, .065, .09, .09, .12, .12]); return np.where(n[:, 2] > .35, np.where(h > 5, np.maximum(d, .16), d), np.where(n[:, 2] < -.5, np.maximum(d, .08), d))

    def hidden(s):
        """Which faces can be seen from anywhere outside at all, however little: False for backs of walls behind stones, decks under roofs. A wall triangle that is buried behind a sill but for
        one corner must not be missed: it would get texels nine times too coarse, and its corner the darkness of the buried part, with a ruler-straight edge to its neighbours."""
        fn, A = atlas.faces(s.P, s.I); W = s.world(None); some = np.zeros(len(A), bool); s.part = np.zeros(len(A)); r = np.random.default_rng(2)      # part: share of the face that is seen
        for least, per, most, rays in ((6, .06, 200, 16), (60, .004, 1500, 24), (300, .001, 6000, 32)):      # the ones not seen yet get a closer look each time
            ids = np.nonzero(~some)[0]; k = np.clip(np.ceil(A[ids] / per), least, most).astype(int); cut = np.searchsorted(np.cumsum(k), np.arange(6000000, k.sum() + 6000000, 6000000), 'right')
            for a, b in zip(np.r_[0, cut[:-1]], cut):
                f = np.repeat(ids[a:b], k[a:b])
                if not len(f): continue
                u = r.random((len(f), 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); T = s.P[s.I[f]]; P = T[:, 0] + (T[:, 1] - T[:, 0]) * u[:, :1] + (T[:, 2] - T[:, 0]) * u[:, 1:]; o = wp.zeros(len(P), dtype=float, device=DEV); wp.launch(sim.seen, len(P), [W, v3(P), v3(fn[f]), rays, o], device=DEV); h = o.numpy() > 0; some[f[h]] = True; s.part[ids[a:b]] = np.bincount(f, h, len(A))[ids[a:b]] / k[a:b]
        return some

    def sheet(s, budget):
        some = s.hidden(); s.coarse = np.where(some, 1., 9.); o = s.M['opaque']
        if not budget: d = s.texel_size(None, atlas.faces(s.P, s.I)[0]) * s.coarse; budget = int(np.clip((atlas.faces(s.P, s.I)[1] / d ** 2).sum() * 1.55, 1.05e6, 8.39e6))
        a = s.a = atlas.Atlas(o['raw']['POSITION'].astype(np.int64), s.P, s.I, o['raw']['TEXCOORD_0'], lambda z, n: s.texel_size(z, n) * s.coarse, budget, group=np.digitize(s.coarse, [1.5, 5.])); tri, bar, dist, _ = a.raster(2.6); has = tri >= 0; t = tri[has]; b = bar[has]; w = np.c_[1 - b.sum(1), b].astype('f4'); q = np.einsum('ij,ijk->ik', w, a.uv[t]); q = np.clip(q, 0, [a.W - 1, a.H - 1]).astype(np.int64); src = np.full(tri.size, -1, np.int64); src[has.ravel()] = q[:, 1] * a.W + q[:, 0]
        # K points in every texel that lies on the surface; gutters copy the texel of their nearest point
        n, f, b = a.samples(s.K); s.on = np.nonzero(n)[0]; ok = n > 0; src = np.where(ok, np.arange(len(n)), src); src = np.where((src >= 0) & ok[np.maximum(src, 0)], src, -1); s.src = src; f, b = f[s.on], b[s.on]; w = np.concatenate([1 - b.sum(2, keepdims=True), b], 2); s.fT = f.ravel(); s.fP = np.einsum('ij,ijk->ik', w.reshape(-1, 3), s.P[s.I[s.fT]]).astype('f4'); s.tT = f[:, 0]; s.tP = s.fP[::s.K]; s.tN = a.fn[f].mean(1); s.tN /= np.maximum(np.linalg.norm(s.tN, axis=1, keepdims=True), 1e-6); s.tM = s.mid[s.I[s.tT, 0]]; cnt = np.bincount(a.c[s.tT], minlength=a.n); s.tA = (a.area / np.maximum(cnt, 1))[a.c[s.tT]]; s.slot = np.full(tri.size, -1, np.int64); s.slot[s.on] = np.arange(len(s.on)); s.th = s.tP[:, 2] - s.ground(s.tP[:, 0], s.tP[:, 1]); s.feet = s.trodden()

    def trodden(s):
        """1 where people walk: the places the kit has marked, and the risers between their treads."""
        import shapely
        o = np.zeros(len(s.tP), 'f4'); X = s.tP + s.pos
        for w in s.rec.get('walks', []):
            p = shapely.Polygon(w['poly']).buffer(.12); x0, y0, x1, y1 = p.bounds; k = np.nonzero((X[:, 0] > x0) & (X[:, 0] < x1) & (X[:, 1] > y0) & (X[:, 1] < y1))[0]
            if not len(k): continue
            z = w['z'] if 'z' in w else w['plane'][0] * X[k, 0] + w['plane'][1] * X[k, 1] + w['plane'][2]; k = k[abs(X[k, 2] - z) < (.32 if 'z' not in w else .05)]
            if len(k): shapely.prepare(p); o[k[shapely.contains_xy(p, X[k, 0], X[k, 1])]] = 1
        return o

    # ---- the weather
    def simulate(s, parcels=2.4e6):
        S = s.S = s.world(s.a); n = len(s.on); K = s.K; P, N = v3(s.fP), v3(s.a.fn[s.fT]); m = len(s.fP); D = {}
        o, bu = wp.zeros(m, dtype=wp.vec4, device=DEV), wp.zeros(m, dtype=float, device=DEV); wp.launch(sim.shelter, m, [S, P, N, 28, o, bu], device=DEV); w = np.where(bu.numpy() > .93, 1e-4, 1.).reshape(n, K).astype('f4'); s.shown = w.max(1) > .5; w /= w.sum(1, keepdims=True); mean = lambda v: (v.reshape(n, K, -1) * w[..., None]).sum(1).squeeze(); q = mean(o.numpy()); D['ao'], D['open'], D['sky'], D['edge'] = q.T; s.tick('shelter')
        def light(dirs, P, N, step=1): o = wp.zeros(P.shape[0], dtype=wp.vec2, device=DEV); wp.launch(sim.beams, P.shape[0], [S, P, N, wp.array(dirs, dtype=wp.vec4, device=DEV), step, o], device=DEV); return o.numpy()
        rd = sim.rain_dirs(); D['rain0'], D['free'] = mean(light(rd, P, N, 2)).T; D['sun'] = mean(light(sim.sun_dirs(), P, N, 4))[:, 0]; s.tick('rain and sun'); P, N = v3(s.tP), v3(s.a.fn[s.tT])
        o = wp.zeros(n, dtype=float, device=DEV); wp.launch(sim.edges, n, [S, P, N, o], device=DEV); D['wind'] = o.numpy(); up = s.tN[:, 2]; catch = np.where(up > .5, 1., np.clip(.26 + 1.5 * D['wind'] ** .8 + .012 * np.clip(s.th, 0, 25), 0, 1.15)); D['rain'] = D['rain0'] * catch
        # loose dirt: most on level ledges and in corners
        A = s.A; dust = A[s.tM, 2] * (.12 + .88 * np.clip(up, 0, 1)) * (1.25 - .5 * D['ao']); s.dust = (dust * (1 - .85 * s.feet)).astype('f4')
        # parcels: from every surface in proportion to the rain that runs off it; roofs give fewer, heavier ones
        w = D['rain'] * A[s.tM, 1] * s.tA; w[(A[s.tM, 6] == 2) & (up > .5)] = 0; gl = s.panes(rd, light); W = np.concatenate([w, gl['w']]); roof = np.concatenate([(A[s.tM, 6] == 1) & (up > .15), np.zeros(len(gl['w']), bool)]); imp = np.sqrt(np.maximum(W, 0) * np.concatenate([s.tA, gl['a']])) * np.where(roof, .25, 1); K = int(parcels); r = np.random.default_rng(4); c = np.cumsum(imp); k = np.searchsorted(c, (np.arange(K) + r.random(K)) / K * c[-1]).clip(0, len(W) - 1); mass = W[k] / np.maximum(imp[k], 1e-12) * c[-1] / K
        X = np.concatenate([s.tP, gl['P']])[k]; Nn = np.concatenate([s.tN, gl['N']])[k]; Fc = np.concatenate([s.tT, gl['f']])[k]; d = s.a.d[s.a.c[np.minimum(Fc, s.nop - 1)]] * s.a.k; J = r.uniform(-.5, .5, (K, 3)) * d[:, None]; J -= Nn * (J * Nn).sum(1, keepdims=True); big = Fc < s.nop; X = X + J * big[:, None] * .8
        full = s.a.W * s.a.H; buf = {q: wp.zeros(full, dtype=float, device=DEV) for q in ('flow', 'stain', 'rust', 'green', 'splash')}; dt = np.zeros(full, 'f4'); dt[s.on] = s.dust; dbg = wp.zeros(K, dtype=int, device=DEV); wp.launch(sim.run, K, [S, wp.array(A, dtype=float, device=DEV), v3(X), v3(Nn), wp.array(Fc.astype('i4'), dtype=int, device=DEV), fl(mass), fl(dt), 9, .04, *buf.values(), dbg], device=DEV); wp.synchronize(); s.log(f'          {K:,} parcels, mean {dbg.numpy().mean():.0f} steps'); s.tick('run-off')
        # rain that jumps up from the ground beside the walls
        gx = r.uniform(s.lo[0] - 1.6, s.hi[0] + 1.6, 1500000); gy = r.uniform(s.lo[1] - 1.6, s.hi[1] + 1.6, len(gx)); area = (s.hi[0] - s.lo[0] + 3.2) * (s.hi[1] - s.lo[1] + 3.2); wp.launch(sim.spatter, len(gx), [S, v3(np.c_[gx, gy, s.ground(gx, gy)]), fl(np.full(len(gx), area / len(gx))), 21, buf['splash']], device=DEV)
        for q, b in buf.items(): D[q] = b.numpy()[s.on] / np.maximum(s.tA, 1e-7)
        s.D = D; s.tick('splash')

    def panes(s, rd, light):
        if not len(s.gI): return dict(w=np.zeros(0), a=np.zeros(0), P=np.zeros((0, 3)), N=np.zeros((0, 3)), f=np.zeros(0, int))
        fn, A = atlas.faces(s.gP, s.gI); k = np.maximum(1, np.round(A / .02)).astype(int); f = np.repeat(np.arange(len(A)), k); r = np.random.default_rng(6); u = r.random((len(f), 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); T = s.gP[s.gI[f]]; P = T[:, 0] + (T[:, 1] - T[:, 0]) * u[:, :1] + (T[:, 2] - T[:, 0]) * u[:, 1:]; a = (A / k)[f]; return dict(w=light(rd, v3(P), v3(fn[f]))[:, 0] * .5 * a, a=a, P=P, N=fn[f], f=f + s.nop)

    def sheet_of(s, v):
        """Values of the surface texels -> the whole sheet, gutters filled, empty parts filled softly so that the small levels stay clean."""
        full = np.zeros(s.a.W * s.a.H, 'f4'); k = s.slot[np.maximum(s.src, 0)]; q = (s.src >= 0) & (k >= 0); full[q] = v[k[q]]; return full.reshape(s.a.H, s.a.W), q.reshape(s.a.H, s.a.W)


    # ---- what it looks like
    def look(s):
        """The four channels, 0..1, per surface texel. See docs/notes/weathering.md for their meaning."""
        D, L, age = s.D, s.L[s.tM], s.age; soot_, streak_, bio_, moss_, _, wash_, dry_ = L.T; up = s.tN[:, 2]; h = s.th; feet = s.feet; sat = lambda x: 1 - np.exp(-np.maximum(x, 0)); R, F, St, Sp, sun = D['rain'], D['flow'], D['stain'], D['splash'], np.clip(D['sun'], 0, 1)
        washed = R / (R + .25); wet = F / (F + .45); shade = 1 - .8 * np.clip(sun / .7, 0, 1); a = .3 + 1. * age; closed = np.clip(1 - D['open'], 0, 1); tight = np.clip(1 - D['ao'], 0, 1)
        # soot: tight, dry places only. dirt: what run-off carried down and left. film: algae and soot that live on water, worst where much runs and little rain scours
        soot = soot_ * (1 - washed) ** 1.5 * (1 - wet) ** 2 * (1.5 * tight + .22 * closed ** 2 + .12 * np.clip(-up, 0, 1)) * (1 - .5 * np.clip(up, 0, 1))
        dirt = streak_ * sat(St / .2) * (1 - .5 * washed) * (1 - .7 * feet)
        film = bio_ * (sat(F / .55) * (.45 + .4 * shade) * (1 - .35 * washed) * (.55 + .45 * (up < .5)) + .22 * R / (R + .3) * shade) * (1 - .75 * feet)
        dark = 1 - (1 - np.clip(soot * a, 0, .9)) * (1 - np.clip(dirt * a, 0, .95)) * (1 - np.clip(film * a, 0, .95))
        foot = np.clip(1.25 - h / .9, 0, 1) * (h > -1); ledge = np.clip(up, 0, 1) ** 2 * (1 - feet); damp = sat(Sp / .6) * (.3 + .7 * foot) + .4 * foot * closed + .4 * wet * (.2 + .8 * ledge) + .3 * ledge * tight
        green = np.clip(moss_ * a * 1.3 * sat(1.2 * damp) * (.2 + .8 * shade), 0, 1)
        s.tone = 0 if D['rust'].sum() >= .3 * D['green'].sum() else 1; metal = sat(D['rust'] / .12) * .8 if s.tone == 0 else sat(D['green'] / .1) * .8
        wear = np.clip(D['edge'] ** .8 * (.4 + .6 * np.clip(D['open'] * 1.3 - .3, 0, 1)) * (.35 + .65 * washed) + .5 * feet * D['edge'], 0, 1); wash = np.clip(wash_ * (washed * (.5 + .5 * sun) + 1.1 * wear) * (.4 + .7 * age), 0, 1); dry = dry_ * np.exp(-3.5 * D['rain0'] / np.maximum(D['free'], .03)) * np.exp(-3 * F) * (up < .5)
        out = np.stack([D['ao'], dark, np.where(metal > .05, .35 * (1 - metal), .35 + .65 * green), .5 + .5 * np.where(wash > dry, wash, -dry)], 1); return np.clip(out, 0, 1)

    def smooth(s, V):
        """Average with the four neighbours that belong to the same chart: takes the grain of the ray tracing out, keeps edges."""
        a = s.a; H, W = a.H, a.W; full = np.zeros((H * W, V.shape[1]), 'f4'); full[s.on] = V; ch = np.full(H * W, -1); ch[s.on] = np.where(s.shown, a.c[s.tT], -2); acc = V * 2. * s.shown[:, None]; n = 2. * s.shown; j, i = s.on // W, s.on % W
        for dj, di in ((0, 1), (0, -1), (1, 0), (-1, 0)): y, x = j + dj, i + di; ok = (y >= 0) & (y < H) & (x >= 0) & (x < W); k = np.where(ok, y * W + x, 0); ok &= ch[k] == ch[s.on]; acc[ok] += full[k[ok]]; n[ok] += 1
        s.shown = n > 0; return acc / np.maximum(n, 1)[:, None]

    def seams(s):
        """Points on both sides of every edge between two faces that lie (nearly) flat side by side but in different charts: four texels and weights on each side, and how far each side should give way."""
        a = s.a; I = s.I; _, w = np.unique(s.M['opaque']['raw']['POSITION'][:, :3], axis=0, return_inverse=True); J = w.ravel()[I]; n = len(I); e = np.concatenate([J[:, [0, 1]], J[:, [1, 2]], J[:, [2, 0]]]); c = np.concatenate([np.tile([0, 1], (n, 1)), np.tile([1, 2], (n, 1)), np.tile([2, 0], (n, 1))]); f = np.tile(np.arange(n), 3); r = e[:, 0] > e[:, 1]; e[r] = e[r][:, ::-1]; c[r] = c[r][:, ::-1]
        o = np.lexsort((e[:, 1], e[:, 0])); k = np.nonzero((e[o][1:] == e[o][:-1]).all(1))[0]; x, y = o[k], o[k + 1]; fx, fy = f[x], f[y]; N = s.M['opaque']['N']; dot = (a.fn[fx] * a.fn[fy]).sum(1); round_ = ((N[I[fx[:, None], c[x]]] * N[I[fy[:, None], c[y]]]).sum(2) > .995).all(1)      # lit as one surface: the shade has to join up there as well, or a hewn facet stands out as a dark wedge
        ok = (a.c[fx] != a.c[fy]) & ((dot > .94) | (round_ & (dot > .5))) & (s.coarse[fx] == 1) & (s.coarse[fy] == 1) & (s.mid[I[fx, 0]] == s.mid[I[fy, 0]]); x, y, fx, fy = x[ok], y[ok], fx[ok], fy[ok]
        if not len(x): return None
        P = s.P[I]; L = np.linalg.norm(P[fx, c[x, 0]] - P[fx, c[x, 1]], axis=1); m = np.clip(np.ceil(L / .03), 2, 40).astype(int); g = np.repeat(np.arange(len(x)), m); t = ((np.arange(len(g)) - np.repeat(np.cumsum(m) - m, m)) + .5) / m[g]; size = np.bincount(a.c, a.A * np.maximum(s.part, 1e-3), a.n);      # what is seen counts: a buried piece gives way and does not pull its darkness over its neighbours
        out = []
        for z, fz in ((x, fx), (y, fy)):
            u = a.uv[fz[g], c[z[g], 0]] * (1 - t)[:, None] + a.uv[fz[g], c[z[g], 1]] * t[:, None] - .5; i = np.clip(np.floor(u + 1e-4).astype(np.int64), 0, [a.W - 2, a.H - 2]); d = np.clip(u - i, 0, 1); T = np.stack([i[:, 1] * a.W + i[:, 0], i[:, 1] * a.W + i[:, 0] + 1, (i[:, 1] + 1) * a.W + i[:, 0], (i[:, 1] + 1) * a.W + i[:, 0] + 1], 1); G = np.stack([(1 - d[:, 0]) * (1 - d[:, 1]), d[:, 0] * (1 - d[:, 1]), (1 - d[:, 0]) * d[:, 1], d[:, 0] * d[:, 1]], 1); out.append((T, G))
        sx, sy = size[a.c[fx]][g], size[a.c[fy]][g]; return out, sy / (sx + sy), len(x)

    def knit(s, im, q, turns=60):
        """A triangle in a chart of its own holds the mean of its surroundings, and next to its flat neighbours that is a ruler-straight step. Draw both sides of every such seam together, the one with less to see more."""
        S = s.seams()
        if S is None: return im
        ((TA, GA), (TB, GB)), share, n = S; GA, GB = GA * q[TA], GB * q[TB]; wa, wb = GA.sum(1), GB.sum(1); k = (wa > .5) & (wb > .5); TA, TB, share = TA[k], TB[k], share[k]; GA, GB = GA[k] / wa[k][:, None], GB[k] / wb[k][:, None]; idx = np.concatenate([TA.ravel(), TB.ravel()]); use, slot = np.unique(idx, return_inverse=True); slot = slot.ravel(); h = TA.size; v = im[use].astype(float); first = v.copy(); den = np.bincount(slot, np.concatenate([GA.ravel(), GB.ravel()]), len(use)); sa, sb = slot[:h].reshape(TA.shape), slot[h:].reshape(TB.shape)
        gap = lambda: (v[sb] * GB[:, :, None]).sum(1) - (v[sa] * GA[:, :, None]).sum(1); g0 = np.abs(gap()[:, 0]).mean()
        for _ in range(turns):
            d = gap(); w = np.concatenate([(GA[:, :, None] * (d * share[:, None])[:, None]).reshape(-1, 4), (GB[:, :, None] * (-d * (1 - share)[:, None])[:, None]).reshape(-1, 4)]); v += .9 * np.stack([np.bincount(slot, w[:, c], len(use)) for c in range(4)], 1) / np.maximum(den, 1e-6)[:, None]
            v[:, 0] = np.maximum(v[:, 0], first[:, 0] - .05); v[:, 1] = np.minimum(v[:, 1], first[:, 1] + .05)      # the dark side is lifted; the bright one hardly darkens, or a smudge grows beside every joint
        im[use] = np.clip(v, 0, 1); s.log(f'          {n:,} seams between flat neighbours knitted, mean step {g0:.3f} -> {np.abs(gap()[:, 0]).mean():.3f}'); return im

    def fill(s, V):
        """Texel values -> full sheet as bytes; gutters copy their chart, holes get a blur of what is around them."""
        a = s.a; k = s.slot[np.maximum(s.src, 0)]; q = (s.src >= 0) & (k >= 0); q &= s.shown[np.maximum(k, 0)]; im = np.zeros((a.H * a.W, 4), 'f4'); im[q] = V[k[q]]; im = s.knit(im, q); return pullpush(im.reshape(a.H, a.W, 4), q.reshape(a.H, a.W))

    def keep(s):
        import pickle
        pickle.dump({k: v for k, v in s.__dict__.items() if k not in ('near', 'far', 'S', 'log', 't0', 'A', 'L', 'age', 'opt', 'quick', 'rec', 'fresh')}, open(f'{TMP}/{s.slug}/state.pkl', 'wb'), protocol=5)
    def recall(s):
        import pickle
        s.__dict__.update(pickle.load(open(f'{TMP}/{s.slug}/state.pkl', 'rb'))); s.near = mesh(*s.nearm); s.far = mesh(*s.farm); s.S = s.world(s.a); s.tick('recalled')

    # ---- files
    def finish(s, d):
        import hashlib
        V = s.smooth(s.look()); im = s.fill(V); s.tick('look'); a = s.a; s.flatchart = a.flatc(); tag = hashlib.md5(im.astype('f2').tobytes() + a.uv.tobytes()).hexdigest()[:8]; name = f'{s.slug}.weather'; o = {}
        for f in os.listdir(GEN):
            if f.startswith(name + '.'): os.remove(f'{GEN}/{f}')
        from concurrent.futures import ThreadPoolExecutor as TP
        with TP(3) as ex: j = {'0': ex.submit(write_ktx, im, f'{GEN}/{name}.0.ktx2', 0, 8, s.quick), 'm': ex.submit(write_ktx, im, f'{GEN}/{name}.m.ktx2', 1, 8, s.quick)}
        for k, q in j.items(): o[k] = q.result()
        s.tick('maps ' + ', '.join(f'{k}: {v[1]} x {v[2]} {v[0]} KB' for k, v in o.items())); extra = lambda k: dict(map=f'heroes/{name}.{k}.ktx2?v={tag}', age=round(s.age, 2), tone=s.tone)
        S = s.world(a); s.quiet = np.array([.5, .5])
        if os.path.exists(f'{GEN}/{s.slug}.lodm.glb'): dm, Mm = s.unpack('m'); uv, ch = s.carry(Mm, S); add_uv(Mm, Mm['opaque']['I'], uv, ch, a.n + 1, a.W, a.H, extra('m')); s.put(dm, Mm, 'm'); s.tick('mid')
        add_uv(s.M, s.I, a.uv, a.c, a.n, a.W, a.H, extra('0')); s.put(d, s.M, '0'); s.publish(o); s.tick('models'); return o

    def put(s, d, M, lod):
        """Pack a model again and put it back, unless somebody has rebuilt it in the meantime."""
        f = f'{GEN}/{s.slug}.lod{lod}.glb'; tmp = f'{TMP}/{s.slug}/{lod}.glb'; meshio.save(d, M); r = subprocess.run(['node', f'{HERE}/glb.mjs', 'pack', d, tmp], capture_output=True, text=True)
        if r.returncode: raise RuntimeError(r.stderr[-600:])
        if md5(f) not in (s.stamp.get(lod), s.fresh.get(lod)): raise Rebuilt(f'{s.slug}.lod{lod}.glb was rebuilt while I worked on it')
        import shutil
        shutil.copy(tmp, f + '.w'); os.replace(f + '.w', f); s.fresh[lod] = s.stamp[lod] = md5(f)

    def publish(s, maps):
        """New sizes and a new hash in the manifest, so that browsers fetch the new files."""
        import fcntl, hashlib
        with open(f'{GEN}/.lock', 'w') as lk:
            fcntl.flock(lk, fcntl.LOCK_EX); f = f'{GEN}/manifest.json'; M = json.load(open(f)) if os.path.exists(f) else {}; r = M.get('heroes', {}).get(s.slug)
            if not r: return
            for L in [*r.get('lods', []), *([r['mid']] if 'mid' in r else [])]:
                g = f"{GEN}/{os.path.basename(L['file'])}"
                if os.path.exists(g): L['kb'] = os.path.getsize(g) // 1024
                k = os.path.basename(g).split('.lod')[-1].split('.')[0]
                if 'n' in L and k in s.fresh: q = {m['name']: m for m in json.load(open(f'{TMP}/{s.slug}/{k}/spec.json'))['meshes']}; L['n'] = [v for n in ('opaque', 'glass') for v in ((q[n]['count'], q[n]['indices']) if n in q else (0, 0))]
            r['hash'] = hashlib.md5(b''.join(open(f"{GEN}/{os.path.basename(L['file'])}", 'rb').read() for L in [*r.get('lods', []), *([r['mid']] if 'mid' in r else [])] if os.path.exists(f"{GEN}/{os.path.basename(L['file'])}"))).hexdigest()[:8]; r['weather'] = {k: dict(file=f'heroes/{s.slug}.weather.{k}.ktx2', kb=v[0], size=[v[1], v[2]]) for k, v in maps.items()}; json.dump(M, open(f + '.tmp', 'w'), separators=(',', ':')); os.replace(f + '.tmp', f)

    # ---- other levels
    def cast_down(s, P, N, S, reach=.05, off=.03):
        """Nearest face of the fine model under points of a coarser one, along their normal."""
        n = len(P); F, U, T = wp.zeros(n, dtype=int, device=DEV), wp.zeros(n, dtype=wp.vec2, device=DEV), wp.zeros(n, dtype=float, device=DEV); wp.launch(sim.under, n, [S, v3(P), v3(N), off, off + reach, F, U, T], device=DEV); f = F.numpy(); u = U.numpy(); return f, np.c_[u, 1 - u.sum(1)], T.numpy()

    def carry(s, M, S):
        """UV 1 for the same construction without bevels: every face takes over the chart it lies on. Returns per-corner uv in texels and a chart number per face."""
        o = M['opaque']; P, I, T = o['P'], o['I'], o['raw']['TEXCOORD_0']; a = s.a; fn, A = atlas.faces(P, I); C = P[I].mean(1); X = P[I]; pts = np.concatenate([C] + [C * .25 + X[:, k] * .75 for k in range(3)]); f, b, _ = s.cast_down(pts, np.tile(fn, (4, 1)), S); n = len(I); f = f.reshape(4, n).T; b = b.reshape(4, n, 3).transpose(1, 0, 2); ok = (f >= 0) & (f < s.nop); g = np.maximum(f, 0); ok &= (a.fn[np.minimum(g, s.nop - 1)] * fn[:, None]).sum(2) > .6; c = np.where(ok, a.c[np.minimum(g, s.nop - 1)], -1); hit = np.einsum('ijk,ijkl->ijl', b, a.uv[np.minimum(g, s.nop - 1)])
        # first choice: UV 0 is the same in both, so the chart's own mapping applies; prove it at the points that were hit
        own = np.zeros((n, 3, 2)); done = np.zeros(n, bool); chart = np.full(n, -1); t = T[I].astype(float); w = np.array([[1, 1, 1], [.25 * 1 / 3 * 1 + 0, 0, 0], [0, 0, 0], [0, 0, 0]], float); w = np.array([[1 / 3] * 3] + [[.25 / 3 + (.75 if j == k else 0) for j in range(3)] for k in range(3)])
        for k in range(4):
            q = ~done & (c[:, k] >= 0); i = np.nonzero(q)[0]
            if not len(i): continue
            ci = c[i, k]; org = np.stack([a.x, a.y], 1)[ci] + .5; uv = (t[i] - a.lo[ci][:, None]) * a.sc[ci][:, None] + org[:, None]; e = np.linalg.norm(np.einsum('kj,ijl->ikl', w, uv) - hit[i], axis=2); same = c[i] == ci[:, None]; good = (np.where(same, e, 0).max(1) < .8) & ~s.flatchart[ci]; j = i[good]; own[j] = uv[good]; chart[j] = ci[good]; done[j] = True
        # else: solve it from where the points landed
        for i in np.nonzero(~done)[0]:
            k = np.nonzero(c[i] >= 0)[0]
            if not len(k): continue
            v, m = np.unique(c[i, k], return_counts=True); ci = v[np.argmax(m)]; k = k[c[i, k] == ci]; chart[i] = ci
            if len(k) >= 3: M3 = np.linalg.lstsq(w[k], hit[i, k], rcond=None)[0]; own[i] = M3
            else: own[i] = hit[i, k].mean(0)
            done[i] = True
        lo = np.stack([a.x, a.y], 1) + .5; hi = lo + a.w - 1; q = chart >= 0; own[q] = np.clip(own[q], lo[chart[q]][:, None] - .5, hi[chart[q]][:, None] + .5); miss = ~done
        if miss.any(): own[miss] = s.quiet
        s.log(f'          mid: {(~miss).mean():.1%} of the faces found their chart, {A[miss].sum():.1f} m2 left over'); return own, np.where(miss, a.n, chart)


class Rebuilt(Exception): pass


def md5(f):
    import hashlib
    return hashlib.md5(open(f, 'rb').read()).hexdigest() if os.path.exists(f) else None


def has_map(f):
    """Does this model name a weather map?"""
    with open(f, 'rb') as h: b = h.read(20); return b'"weather"' in h.read(int.from_bytes(b[12:16], 'little'))


def pullpush(im, ok):
    """Fill what is not ok from coarser and coarser averages."""
    L = [(im * ok[..., None], ok.astype('f4'))]
    while min(L[-1][1].shape) > 1:
        c, w = L[-1]; H, W = w.shape; h, v = (H + 1) // 2, (W + 1) // 2; c = np.pad(c, ((0, 2 * h - H), (0, 2 * v - W), (0, 0))); w = np.pad(w, ((0, 2 * h - H), (0, 2 * v - W))); cs = c.reshape(h, 2, v, 2, -1).sum((1, 3)); ws = w.reshape(h, 2, v, 2).sum((1, 3)); L.append((cs / np.maximum(ws, 1e-6)[..., None] * np.minimum(ws, 1)[..., None], np.minimum(ws, 1)))
    c, w = L[-1]; x = c / np.maximum(w, 1e-6)[..., None]
    for c, w in L[-2::-1]: u = x.repeat(2, 0).repeat(2, 1)[:w.shape[0], :w.shape[1]]; x = c + u * (1 - w)[..., None]
    return x


def halve(im):
    H, W = im.shape[:2]; h, w = max(1, H // 2), max(1, W // 2); im = im[:h * 2 if H > 1 else 1, :w * 2 if W > 1 else 1]; return im.reshape(h, im.shape[0] // h, w, im.shape[1] // w, -1).mean((1, 3))


def write_ktx(im, path, first=0, threads=8, quick=False):
    """RGBA 0..1, row 0 = v 0 -> UASTC KTX2 with all its levels. first=1 leaves the finest level out."""
    from PIL import Image
    d = path + '.d'; os.makedirs(d, exist_ok=True); L = [im]
    while max(L[-1].shape[:2]) > 1: L.append(halve(L[-1]))
    L = L[first:]; f = []
    for k, x in enumerate(L): f.append(f'{d}/{k}.png'); Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype('u1'), 'RGBA').save(f[-1], compress_level=1)
    ktx = next((q for q in (os.path.expanduser('~/opt/ktx/bin/ktx'), '/usr/bin/ktx') if os.path.exists(q)), 'ktx'); r = subprocess.run([ktx, 'create', '--format', 'R8G8B8A8_UNORM', '--assign-tf', 'linear', '--assign-primaries', 'none', '--levels', str(len(L)), '--encode', 'uastc', *(['--uastc-quality', '0', '--zstd', '1'] if quick else ['--uastc-quality', '1', '--uastc-rdo', '--uastc-rdo-l', '1.2', '--zstd', '18']), '--threads', str(threads), *f, path + '.tmp'], capture_output=True, text=True); subprocess.run(['rm', '-r', d])
    if r.returncode: raise RuntimeError('ktx: ' + r.stderr[-500:])
    os.replace(path + '.tmp', path); return os.path.getsize(path) // 1024, L[0].shape[1], L[0].shape[0]


def add_uv(M, I, uv, chart, n, W, H, extra):
    """Second UV set on the opaque mesh, vertices split where charts part."""
    o = M['opaque']; k = I.ravel() * (n + 1) + np.repeat(chart, 3); u, first, inv = np.unique(k, return_index=True, return_inverse=True); v = I.ravel()[first]; o['raw'] = {q: a[v] for q, a in o['raw'].items()}; o['I'] = inv.reshape(-1, 3); o['raw']['TEXCOORD_1'] = np.clip(np.round(uv.reshape(-1, 2)[first] / (W, H) * 65535), 0, 65535).astype('u2'); m = next(m for m in M['spec']['meshes'] if m['name'] == 'opaque'); m['attributes']['TEXCOORD_1'] = dict(n=2, t='u2', normalized=True); m['extras'] = dict(weather=extra)


def one(slug, a):
    b = Bake(slug); b.quick = a.quick; print(f'{slug}: age {b.age:.2f}')
    if a.again: b.recall(); b.finish(f'{TMP}/{slug}/0')
    else:
        d, b.M = b.unpack('0'); b.tick('unpacked'); b.place(b.M); b.tick('placed'); b.sheet(int((a.size or b.opt.get('size', 0)) * 1e6)); b.tick(f'sheet {b.a.W} x {b.a.H}, {b.a.n} charts, scale {b.a.k:.2f}, {len(b.on):,} texels'); b.simulate(a.parcels * 1e6); b.keep()
        if not a.dry: b.finish(d)
    if a.look: import view; f = f'{TMP}/channels-{slug}.jpg'; view.sheet(b, a.look, a.show.split(','), f)


def main():
    p = argparse.ArgumentParser(); p.add_argument('slug', nargs='*'); p.add_argument('--stale', action='store_true'); p.add_argument('--size', type=float, default=0, help='million texels'); p.add_argument('--parcels', type=float, default=2.4); p.add_argument('--dry', action='store_true', help='simulate only'); p.add_argument('--again', action='store_true', help='new look from the last simulation'); p.add_argument('--quick', action='store_true', help='maps with little compression, for looking'); p.add_argument('--look', action='append'); p.add_argument('--show', default='ao,dark,b,a'); v = sys.argv[1:]; a = p.parse_args([f'{x}={v[i + 1]}' if x == '--look' else x for i, x in enumerate(v) if i == 0 or v[i - 1] != '--look']); S = list(a.slug)
    if a.stale: S += [f[:-9] for f in sorted(os.listdir(GEN)) if f.endswith('.lod0.glb') and time.time() - os.path.getmtime(f'{GEN}/{f}') > 90 and (not has_map(f'{GEN}/{f}') or not os.path.exists(f'{GEN}/{f[:-9]}.weather.0.ktx2'))]
    bad = 0
    for s in S:
        for k in range(3):
            try: one(s, a); break
            except Rebuilt as e: print('  !', e, '- once more')
            except Exception as e: bad += 1; print(f'  ! {s} FAILED: {type(e).__name__}: {e}'); (len(S) == 1) and __import__('traceback').print_exc(); break
    sys.exit(bad > 0)


if __name__ == '__main__': main()
