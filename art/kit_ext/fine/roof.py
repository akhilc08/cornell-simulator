"""Rainwater and roofscape: gutters, downpipes, snow guards, flashings, pots, rods, hatches, fans, ladders, rails.
Frames: a plan frame has x right, y into the building, z up. Roof things are drawn after the kit has cut its roofs, so call them whenever you like."""
from .core import *

GUTTER = {'ogee': arr([(0, 0), (.080, 0), *pf.curve((.084, .002), (.103, .048), .38, 3), *pf.curve((.105, .052), (.127, .092), -.38, 3), (.129, .108), (.121, .112), (.117, .100), (.098, .055), (.076, .008), (.004, .008), (.004, .118), (0, .118)]),
          'halfround': np.concatenate([[(.150 + .009 * math.cos(a), .100 + .009 * math.sin(a)) for a in np.radians([-150, -60, 30, 120, 200])], [(.076 + .070 * math.cos(a), .096 + .070 * math.sin(a)) for a in np.radians([-8, -35, -65, -95, -125, -155, -178])], [(.004, .13), (0, .13)], [(.076 + .076 * math.cos(a), .096 + .076 * math.sin(a)) for a in np.radians([-180, -155, -125, -95, -65, -35, -5])]]),
          'box': arr([(0, 0), (.16, 0), (.165, .02), (.165, .15), (.185, .165), (.185, .185), (.155, .185), (.15, .02), (.005, .01), (.005, .185), (0, .185)])}
CU = 'copper_brown'


def later(b, f): b.extras.append(f)


def gutter(b, path, z, kind='ogee', mat=None, closed=False, step=.85, outlets=(), caps=True):
    """Hanging gutter along an eave: path seen from outside with the building on its left, z = its bottom. Brackets every `step`, a lapped joint every 3 m, end caps. outlets: distances along the path."""
    g = b.g; m = mat or b.sty['gutter']; P = arr(path)
    if b.lod == 2: return b
    W = .165
    if b.lod: g.sweep(P, [(0, 0), (.12, 0), (.14, .11), (0, .11)], m, z=z, closed=closed); return b
    pr = GUTTER[kind]; pr = np.concatenate([pr[len(pr) - 7:], pr[:len(pr) - 7]]) if kind == 'halfround' else pr; g.sweep(P, pr, m, z=z, closed=closed, bevel=0, smooth=48, caps=caps); s = 0
    for i, (a, c) in enumerate(seg(P, closed)):
        L = float(np.linalg.norm(c - a)); d = (c - a) / L; F = Frame((*a, z), (*d, 0), (0, 0, 1)); T = Frame.wall(a, c, z)
        def br(p):
            S = Frame((0, 0, 0), (0, 0, 1), (0, 1, 0))
            if kind == 'halfround': t = np.radians(np.linspace(-185, 15, 12)); o = np.stack([.076 + .080 * np.cos(t), .096 + .080 * np.sin(t)], 1); q = np.stack([.076 + .0765 * np.cos(t), .096 + .0765 * np.sin(t)], 1); p.plate(np.concatenate([o, q[::-1]]), -.012, .012, m, F=S, back=True, bevel=0); p.box(-.012, .012, .09, .20, -.001, .004, m, bevel=0, skip='b')
            else: p.box(-.013, .013, .112, .118, .0, .125 if kind == 'ogee' else .17, m, bevel=.001); p.lathe([(.007, .126 if kind == 'ogee' else .186), (.006, .131 if kind == 'ogee' else .19), (0, .132 if kind == 'ogee' else .192)], m, Frame((0, .1, 0)), seg_=6, bevel=0)
        for u in spots(L, step, .12): place(b, ('gbr', kind, str(m)), br, T.at(u, 0, 0))
        if kind != 'box':
            for u in np.arange(3.05 - (s % 3.05), L - .1, 3.05): k = pr[:9] if kind == 'ogee' else pr[:8]; g.sweep([a + d * (u - .02), a + d * (u + .02)], offset(k, .0015, closed=False), m, z=z, bevel=0, smooth=48, caps=False)
        s += L
        for u in outlets:
            u -= s - L
            if 0 < u < L: g.lathe([(.040, -.09), (.040, -.012), (.056, .0)], m, T.at(u, 0, .062 if kind != 'halfround' else .076) * Frame((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), seg_=12, bevel=0)
    return b


def bent(P, ra=.09, n=4):
    """Round the corners of a pipe run."""
    P = [arr(p) for p in P]; S = [P[0]]
    for a, c, d in zip(P[:-2], P[1:-1], P[2:]): r = min(ra, .45 * np.linalg.norm(c - a), .45 * np.linalg.norm(d - c)); p, q = c - unit(c - a) * r, c + unit(d - c) * r; S += [(1 - t) ** 2 * p + 2 * t * (1 - t) * c + t * t * q for t in np.linspace(0, 1, n)]
    return S + [P[-1]]


def downpipe(w, u, v1, v0=None, kind='round', r=.045, mat=None, hopper=False, inlet=None, foot='shoe', out=None, step=1.9, jogs=()):
    """Downpipe on a wall. v1: its top (under the gutter). inlet: how far out the gutter outlet is, gives a swan neck. hopper: a rainwater head at the top.
    foot: shoe (kicks out over a splash stone), boot (cast iron into the drain), ground. jogs: ((v, out), ...) where it steps round a projecting course. kind: round or square."""
    b = w.b; g = b.g; m = mat or b.sty['gutter']; gz = b.ground(*w.xy(u, .3)); v0 = gz if v0 is None else v0; o = (out if out is not None else .028) + r
    if b.lod == 2: return w
    if b.lod: pipe(g, [(u, v1, o), (u, v0, o)], r, m, w.F, n=4, square=kind == 'square', caps=False); return w
    sq = kind == 'square'; top = v1; P = []
    if hopper:
        hh = .26; H = w.F.at(u, v1 - hh, 0)
        def make(p):
            A = lie(WORLD); a = lambda x, d, y: [(-x, -.006, y), (-x, -d, y), (x, -d, y), (x, -.006, y)]; R = [a(.05, .10, 0), a(.055, .11, .03), a(.115, .17, .14), a(.125, .18, .155), a(.125, .18, .215), a(.142, .197, .228), a(.142, .197, .252), a(.13, .185, .252), a(.13, .185, .20)]
            for q0, q1 in zip(R[:-1], R[1:]):
                for i in range(3): p.face([q0[i], q0[i + 1], q1[i + 1], q1[i]], m, F=A, n=unit(np.cross(arr(q0[i + 1]) - q0[i], arr(q1[i]) - q0[i])))
            p.box(-.125, .125, -.18, 0, .198, .202, 'metal_dark', F=A, bevel=0, skip='d'); p.lathe([(.022, .180), (.018, .186), (.008, .19), (0, .191)], m, Frame((0, .185, 0)), seg_=8, bevel=0)
        place(b, ('hopper', str(m)), make, H); top = v1 - hh + .01; P = [(u, top, .056)]; P.append((u, top - .06, .056)) if abs(o - .056) > .02 else None
    elif inlet: P = [(u, v1, inlet), (u, v1 - .10, inlet), (u, v1 - .10 - max(.18, (inlet - o) * .8), o)]
    else: P = [(u, v1, o)]
    last = o
    for v, z in sorted(jogs, key=lambda q: -q[0]):
        zz = z + .012 + r
        if zz > last + .015 and v < P[-1][1] - .3: P += [(u, v + .20 + (zz - o), o), (u, v + .20, zz), (u, v - .16, zz), (u, v - .16 - (zz - o), o)]
    end = {'shoe': v0 + .16, 'boot': v0 + 1.25, 'ground': v0 - .05}[foot]; P.append((u, end + (.10 if foot == 'shoe' else 0), o))
    if foot == 'shoe': P.append((u, end - .02, o + .13))
    P = [p for i, p in enumerate(P) if i == 0 or np.linalg.norm(arr(p) - P[i - 1]) > 1e-3]; pipe(g, bent(P, .08, 3 if not sq else 2), r, m, w.F, n=10, square=sq)
    if foot == 'boot':
        ci = 'iron_black'; g.lathe([(r * 1.25, -.1), (r * 1.25, 1.18), (r * 1.55, 1.19), (r * 1.55, 1.27), (r * 1.15, 1.275)], ci, Frame(w.F.p((u, v0, o + .012)), (*w.d, 0), (*(-w.n), 0)), seg_=12, bevel=0, smooth=25); [g.box(-r * 2.1, r * 2.1, -.02, .02, -.002, o, ci, F=w.F.at(u, v0 + y, 0), bevel=.003, skip='b') for y in (.25, 1.05)]
    if foot == 'shoe': g.box(-.17, .17, -.62, -.10, -.03, .045, 'concrete_precast', F=w.plan(u, v0), bevel=.01, skip='d')
    lo, hi = v0 + (1.6 if foot == 'boot' else .5), P[0][1] - .5 - (.2 if inlet else 0); V = spots(hi - lo, step) + lo if hi - lo > .8 else [(lo + hi) / 2]
    def band(p):   # hinged strap and its standoff
        if sq: p.box(-r - .003, r + .003, -.016, .016, 0, o + r + .003, m, bevel=.001, skip='b')
        else: p.lathe([(r + .003, -.016), (r + .003, .016)], m, Frame((0, 0, o), (1, 0, 0), (0, 0, -1), (0, 1, 0)), seg_=12, bevel=0); p.box(-.010, .010, -.016, .016, -.001, o - r * .9, m, bevel=0, skip='b')
        p.box(-r - .034, r + .034, -.016, .016, -.001, .004, m, bevel=.001, skip='b'); [screw(p, q * (r + .022), 0, .004, .005, m) for q in (-1, 1)]
    for v in V:
        if not any(abs(v - j[0]) < .45 for j in jogs): place(b, ('pband', r, sq, round(o, 3), str(m)), band, w.F.at(u, v, 0))
    for v in np.arange(hi - 1.1, lo + .3, -3.05): pipe(g, [(u, v - .03, o), (u, v + .03, o)], r + .0025, m, w.F, n=10, square=sq, caps=True)
    return w


def scupper(w, u, v, mat=None, W=.22, H=.12):
    """Outlet through a parapet, lined with metal, with a lip."""
    b = w.b; g = b.g; m = mat or b.sty['gutter']
    if b.lod: return w
    F = w.F.at(u, v, 0); g.plate(sbox(-W / 2 - .03, -.03, W / 2 + .03, H + .03).difference(sbox(-W / 2, 0, W / 2, H)), -.002, .007, m, F=F, bevel=.001); g.plate(rect(-W / 2, 0, W / 2, H), .0008, .0035, ('metal_dark', (.3, .3, .3)), F=F, sides=False, bevel=0); g.box(-W / 2, W / 2, -.05, -.001, 0, .004, m, F=Frame(F.p((0, 0, .003)), F.A[0], F.A[2]).turn(-14, 'x'), bevel=0); return w


# ------------------------------------------------------------------ on the slopes
def faces_of(r): return [f for f in getattr(r, 'faces', ()) if not f.poly.is_empty and f.poly.area > 1 and hasattr(f.poly, 'boundary')]


def free_at(b, f, x, y, pad=.3, me=None):
    """Is this plan point on open roof: inside the slope, clear of dormers, chimneys and edges?"""
    p = Point(x, y)
    if not f.poly.contains(p) or f.poly.boundary.distance(p) < pad: return False
    z = f.z(x, y)
    return not any(m is not me and m.top > z + .05 and m.z0 < z + .6 and m.poly.distance(p) < pad for m in b.masses)


def snow_guards(b, r, sides=None, kind='pad', rows=3, step=.55, start=.55, gap=.45, mat=None):
    """Snow guards on pitched roofs. pad: small bronze fins in staggered rows, loop: bent wire loops, rail: two pipes on brackets."""
    if b.lod: return b
    m = mat or (CU if kind != 'rail' else 'metal_dark')
    def draw():
        g = b.g
        def fin(p):
            p.box(-.014, .014, -.02, .17, .0005, .0035, m, bevel=0, skip='d')
            if kind == 'pad': p.plate(np.concatenate([[(-.036, .002), (.036, .002), (.038, .035)], pf.curve((.036, .04), (-.036, .04), .75, 5), [(-.038, .035)]]), -.0025, .0025, m, F=Frame((0, -.02, 0), (1, 0, 0), (0, .18, 1)), back=True, bevel=.0008, smooth=40); p.plate(arr([(0, 0), (.055, 0), (0, .05)]), -.002, .002, m, F=Frame((0, -.017, .002), (0, 1, 0), (0, 0, 1)), back=True, bevel=0)
            else: t = np.linspace(0, math.pi, 9); pipe(p, [(-.034, .0, .002)] + [(-.034 * math.cos(a), -.012 - .012 * math.sin(a), .035 + .055 * math.sin(a) ** .8) for a in t] + [(.034, 0, .002)], .0032, m, n=5, caps=False)
        def bracket(p): p.box(-.016, .016, -.05, .20, .0005, .006, m, bevel=0, skip='d'); p.plate(arr([(-.045, .004), (.09, .004), (-.012, .165), (-.045, .165)]), -.004, .004, m, F=Frame((0, 0, 0), (0, 1, 0), (0, 0, 1)), back=True, bevel=.001)
        for f in faces_of(r):
            if sides is not None and not any(abs((f.side - {'E': 0, 'NE': 45, 'N': 90, 'NW': 135, 'W': 180, 'SW': 225, 'S': 270, 'SE': 315}[q] + 180) % 360 - 180) < 30 for q in sides): continue
            if not .3 < f.tan < 2.6: continue
            F = f.frame(); L = float(np.linalg.norm(f.p1 - f.p0)); X = arr([((arr([x, y, f.z(x, y)]) - F.o) @ F.A.T)[:2] for q in getattr(f.poly, 'geoms', [f.poly]) for x, y in q.exterior.coords]); top = X[:, 1].max()
            if kind == 'rail':
                y = start; U = np.arange(.35, L, 1.1); ok = [free_at(b, f, *F.p((u, y, 0))[:2], .12) for u in U]; [place(b, ('sgb', str(m)), bracket, F.at(u, y, 0)) for u, k in zip(U, ok) if k]; i = 0
                while i < len(U):
                    if ok[i]:
                        j = i
                        while j + 1 < len(U) and ok[j + 1]: j += 1
                        if j > i: [pipe(g, [(U[i] - .15, y + q, h), (U[j] + .15, y + q, h)], .0135, m, F, n=7) for q, h in ((-.018, .075), (-.026, .145))]
                        i = j
                    i += 1
                continue
            for k in range(rows):
                y = start + k * gap
                if y > top - .4: break
                for u in np.arange(.2 + (k % 2) * step / 2, L, step):
                    if free_at(b, f, *F.p((u, y, 0))[:2], .15): place(b, ('sg', kind, str(m)), fin, F.at(u + g.rng.uniform(-.02, .02), y, .016).turn(g.rng.uniform(-3, 3)))
    later(b, draw); return b


def flashing(b, r, ring, up=.16, out=.13, mat='lead', cricket=False):
    """Metal skirt where a chimney or wall stands on a slope: apron below, stepped flashing at the sides, ring = its plan outline."""
    if b.lod: return b
    def draw():
        g = b.g; R = ccw(arr(ring)); z = lambda p: r.z(*p)
        for a, c in seg(R):
            L = np.linalg.norm(c - a); d = (c - a) / L; n = arr([d[1], -d[0]]); za, zc = z(a + n * .03 + d * .02), z(c + n * .03 - d * .02); sl = (zc - za) / L; W = Frame.wall(a, c, 0)
            if abs(sl) < .08: g.box(-.012, L + .012, 0, up, .001, .0045, mat, F=W.at(0, min(za, zc) - .01, 0), bevel=.001, skip='bd'); q = [a - d * .02 + n * .003, c + d * .02 + n * .003, c + d * .05 + n * (out + .03), a - d * .05 + n * (out + .03)]; g.face([(*p, z(p) + .010) for p in q], mat, n=(0, 0, 1)); continue
            k = max(2, int(round(L / .17)))
            for i in range(k):   # stepped soakers, each let into a joint
                u0, u1 = L * i / k, L * (i + 1) / k + .025; v0, v1 = za + sl * u0, za + sl * u1; h = max(v0, v1) + up * .72; g.plate(ccw(arr([(u0, v0 - .01), (u1, v1 - .01), (u1, h), (u0, h)])), .001 + .0012 * (i % 2), .0045 + .0012 * (i % 2), mat, F=W, bevel=.0008)
            q = [a - d * .02 + n * .004, c + d * .02 + n * .004, c + d * .02 + n * out, a - d * .02 + n * out]; g.face([(*p, z(p) + .012) for p in q], mat, n=(0, 0, 1))
    later(b, draw); return b


def ridge_tiles(b, r, kind='roll', mat=None, length=.45):
    """Pieces along the ridge and hips on top of the kit's cap. roll: clay half-round tiles with collars, crest: clay tiles with a pierced comb, saddle: metal saddles with seams every 0.6 m."""
    if b.lod: return b
    m = mat or {'saddle': b.sty['metal']}.get(kind, ('stucco', (.42, .17, .10)))
    def draw():
        for a, o, p0, p1 in ridge_lines(r):
            P0, P1 = arr([*p0, (a.z(*p0) + o.z(*p0)) / 2]), arr([*p1, (a.z(*p1) + o.z(*p1)) / 2]); L = np.linalg.norm(P1 - P0); e = (P1 - P0) / L; H = unit(np.cross(e, (0, 0, 1))); T = Frame(P0 + [0, 0, .012], H, np.cross(e, H)); T = T if T.A[1][2] > 0 else Frame(P0 + [0, 0, .012], -H, np.cross(e, -H)); n = max(1, int(round(L / (length if kind != 'saddle' else .6)))); s = L / n; flip = 1 if T.A[2] @ e > 0 else -1; ta = max(a.tan, .2)
            def tile(p):
                R = .105; t = np.radians(np.linspace(-15, 195, 11)); c = np.stack([R * np.cos(t), R * np.sin(t) * .95 - .02], 1); q = c * .86 + [0, -.004]; g0 = np.concatenate([c, q[::-1]]); p.plate(ccw(g0), .004, s - .004, m, bevel=.003, back=True, smooth=40); c2 = (c - [0, -.02]) * 1.09 + [0, -.02]; p.plate(ccw(np.concatenate([c2, c[::-1]])), s - .055, s + .012, m, bevel=.004, back=True, smooth=40)
                if kind == 'crest':
                    S = Frame((0, 0, 0), (0, 0, 1), (0, 1, 0)); A = shapely.unary_union([sbox(.02, .06, s - .02, .115)] + [Point((i + .5) * (s - .04) / 3 + .02, .15).buffer((s - .04) / 6.4, 6) for i in range(3)]).difference(shapely.unary_union([Point((i + .5) * (s - .04) / 3 + .02, .15).buffer((s - .04) / 14, 5) for i in range(3)])); p.plate(A, -.012, .012, m, F=S, back=True, bevel=.003)
            def saddle(p): h = .16; y = -h * math.sin(math.atan(ta)) ; x = h * math.cos(math.atan(ta)); c = arr([(x, y + .004), (.02, -.002), (0, .012), (-.02, -.002), (-x, y + .004)]); p.plate(ccw(np.concatenate([c, c[::-1] - [0, .004]])), .0, s - .001, m, bevel=0, back=True); c2 = c + [0, .007]; p.plate(ccw(np.concatenate([c2, c[::-1]])), s - .02, s, m, bevel=.001, back=True)
            for i in range(n): b.g.merge(b.cached(('fine', 'ridge', kind, round(s, 3), str(m), round(ta, 2)), saddle if kind == 'saddle' else tile, 1 if kind == 'saddle' else 3), Frame(T.p((0, 0, flip * i * s)), T.A[0] * flip, T.A[1]), tone(b.g, .1))
    later(b, draw); return b


def ridge_lines(r):
    """[(slope, slope, end, end)] of every ridge and hip of a kit roof."""
    F = faces_of(r); out = []
    for i, a in enumerate(F):
        for o in F[i + 1:]:
            for p in shapely.get_parts(a.poly.buffer(2e-4).intersection(o.poly.buffer(2e-4))):
                if p.is_empty or p.geom_type != 'Polygon' or p.minimum_rotated_rectangle.geom_type != 'Polygon': continue
                x = arr(p.minimum_rotated_rectangle.exterior.coords); e = [(x[k] + x[k + 1]) / 2 for k in range(4)]; k = 0 if np.linalg.norm(e[0] - e[2]) > np.linalg.norm(e[1] - e[3]) else 1; p0, p1 = e[k], e[k + 2]
                if np.linalg.norm(p1 - p0) < .3: continue
                m = (p0 + p1) / 2; q = unit(arr(a.full.centroid.coords[0]) - m) * .3
                if a.z(*(m + q)) < a.z(*m) + .01: out.append((a, o, p0, p1))
    return out


# ------------------------------------------------------------------ standing things. x, y in the building, z their foot or on=roof
def at_(b, x, y, z, on, turn=0): return Frame((x, y, z if z is not None else on.z(x, y) if on is not None else b.ground(x, y))).turn(turn)


def pot(b, x, y, z, h=.6, r=.13, kind='plain', mat=('stucco', (.45, .20, .12))):
    """Clay chimney pot. plain, tall (with a crown), louvre, square, cap (metal rain cap on a flue)."""
    F = Frame((x, y, z))
    if b.lod: b.g.lathe([(r, 0), (r, h)], mat, F, seg_=6, bevel=0) if b.lod == 1 else None; return b
    def make(g):
        g.lathe([(r * 1.9, -.02), (r * 1.6, .03), (r * 1.18, .07)], ('stucco', (.55, .53, .49)), seg_=14, bevel=0, smooth=30)       # cement flaunching
        if kind == 'square': g.sweep(rect(-r, -r, r, r), [(.02, .0), (.02, .06), (0, .08), (-.01, h - .08), (.02, h - .06), (.02, h), (-.025, h), (-.03, h - .2)], mat, closed=True, bevel=.003); g.box(-r * .9, r * .9, -r * .9, r * .9, h - .25, h - .2, 'metal_dark', skip='d', bevel=0); return
        if kind == 'cap': g.lathe([(r * .7, 0), (r * .7, h * .6), (r * .74, h * .62)], GALV_, seg_=14, bevel=0); [pipe(g, [(r * .68 * math.cos(a), r * .68 * math.sin(a), h * .58), (r * .8 * math.cos(a), r * .8 * math.sin(a), h * .82)], .005, GALV_, n=4) for a in np.arange(4) * TAU / 4]; g.lathe([(r * 1.15, h * .80), (r * 1.15, h * .82), (r * .3, h * .97), (0, h)], GALV_, seg_=14, bevel=0); g.lathe([(r * .69, h * .4), (0, h * .4)], 'metal_dark', seg_=10, bevel=0); return
        P = [(r * 1.12, 0), (r * 1.12, .05), (r, .07), (r * .86, h * .80), (r * .98, h * .84), (r * 1.06, h * .88), (r * 1.06, h * .95), (r * .98, h), (r * .74, h), (r * .72, h * .7)]; g.lathe(P, mat, seg_=18, bevel=.004, smooth=30); g.lathe([(r * .72, h * .72), (0, h * .72)], 'metal_dark', seg_=10, bevel=0)
        if kind == 'tall': n = 10; [g.box(-.012, .012, -.03, .03, -.02, .05, mat, F=Frame((r * .86 * math.cos(a), r * .86 * math.sin(a), h)).turn(math.degrees(a)), bevel=.004) for a in np.arange(n) * TAU / n]
        if kind == 'louvre': [g.box(-.03, .03, -.012, .012, 0, .05, 'metal_dark', F=Frame((r * .93 * math.cos(a), r * .93 * math.sin(a), h * q)).turn(math.degrees(a) + 90), bevel=0) for q in (.4, .52, .64) for a in np.arange(8) * TAU / 8]
    place(b, ('pot', kind, h, r, str(mat)), make, F, 2, tone(b.g, .1)); return b


GALV_ = ('aluminium', '#a7a9a8')


def rod(b, x, y, z=None, h=.45, on=None, ball=False):
    """Lightning rod (air terminal) on its base. ball: old one with a glass ball."""
    if b.lod: return b
    F = at_(b, x, y, z, on); place(b, ('rod', h, ball), lambda g: (g.box(-.04, .04, -.022, .022, 0, .006, CU, bevel=.001, skip='d'), g.lathe([(.016, .004), (.012, .02), (.0055, .03), (.0055, h * .86), (.0015, h)], CU, seg_=7, bevel=0), g.ball((0, 0, h * .55), .055, ('spandrel_glass', (6, 8, 11)), n=12) if ball else None), F); return b


def lightning(b, r, step=6., h=.45, ball=False, down=None):
    """Rods along the ridges of a roof with their cable. down: wall and position (w, u) where the cable runs to the ground."""
    if b.lod: return b
    def draw():
        g = b.g
        for a, o, p0, p1 in ridge_lines(r):
            z = lambda p: (a.z(*p) + o.z(*p)) / 2 + .07; L = np.linalg.norm(p1 - p0)
            if abs(z(p0) - z(p1)) > .1 * L or L < 2.5: continue
            d = (p1 - p0) / L; [rod(b, *(p0 + d * u), z(p0 + d * u) - .012, h, ball=ball) for u in spots(L, step, .5)]; s = arr([-d[1], d[0]]) * .03; pipe(g, [(*(p0 + d * u + s), z(p0 + d * u) + .004) for u in np.linspace(.2, L - .2, max(3, int(L / 1.2)))], .0055, CU, n=5)
    later(b, draw)
    if down: from .services import cable; w, u = down; cable(w, u, b.ground(*w.xy(u, .2)) - .1, w.z1)
    return b


def aerial(b, x, y, z=None, h=2.2, on=None, turn=0, kind='mast'):
    """mast (whip aerials on a pole with stays), dish (satellite dish 0.9 m), whip."""
    if b.lod == 2: return b
    F = at_(b, x, y, z, on, turn)
    if b.lod: pipe(b.g, [(0, 0, 0), (0, 0, h)], .02, GALV_, F, n=3); return b
    def make(g):
        if kind == 'dish':
            pipe(g, [(0, 0, 0), (0, 0, .8), (0, -.12, .95)], .03, GALV_, n=9); D = Frame((0, -.16, 1.0), (1, 0, 0), (0, .55, .83)); g.lathe([(0, -.012), (.2, .008), (.36, .058), (.45, .103), (.455, .112), (.45, .116), (.36, .070), (.2, .020), (0, 0)], ('paint_smooth', '#cfd0cc'), D, seg_=26, bevel=0, smooth=40); pipe(g, [(0, -.44, .1), (0, -.25, .42), (0, -.02, .5)], .012, GALV_, D, n=6); g.lathe([(.03, .46), (.035, .52), (0, .54)], ('paint_smooth', '#cfd0cc'), D, seg_=10, bevel=0); g.box(-.2, .2, -.2, .2, 0, .04, 'concrete_precast', skip='d'); return
        g.lathe([(.021, 0), (.021, h), (0, h + .005)], GALV_, seg_=8, bevel=0); g.box(-.1, .1, -.1, .1, 0, .012, GALV_, skip='d', bevel=.002)
        if kind == 'mast': pipe(g, [(-.45, 0, h * .8), (.45, 0, h * .8)], .011, GALV_, n=6); [g.lathe([(.011, h * .8 - .1), (.011, h * .8 + .75), (0, h * .8 + .76)], ('paint_smooth', '#dfe0dc'), Frame((q, 0, 0)), seg_=7, bevel=0) for q in (-.43, .43)]; [pipe(g, [(0, 0, h * .7), (.9 * math.cos(a), .9 * math.sin(a), 0)], .003, GALV_, n=3) for a in (.5, 2.6, 4.7)]
    place(b, ('aerial', kind, h), make, F); return b


def hatch(b, x, y, z=None, w=.92, d=.76, on=None, turn=0, rail=True):
    """Roof hatch with its curb and a guard rail."""
    F = at_(b, x, y, z, on, turn); m = ('aluminium', '#b0b2b1')
    if b.lod: b.g.box(-w / 2, w / 2, -d / 2, d / 2, 0, .38, m, F=F, skip='d') if b.lod == 1 else None; return b
    def make(g): g.box(-w / 2, w / 2, -d / 2, d / 2, 0, .30, m, skip='du', bevel=.004); g.box(-w / 2 - .06, w / 2 + .06, -d / 2 - .06, d / 2 + .06, .29, .37, m, bevel=.012); g.box(-w / 2 - .2, w / 2 + .2, -d / 2 - .2, d / 2 + .2, 0, .012, ('roof_membrane', (.5, .5, .5)), skip='d', bevel=0); g.box(-.05, .05, -d / 2 - .075, -d / 2 - .055, .31, .35, STEEL, bevel=.002); [pipe(g, P, .017, ('paint_smooth', '#b99a2c'), n=7, closed=False) for P in ([(-w / 2 - .1, -d / 2 - .1, 0), (-w / 2 - .1, -d / 2 - .1, 1.07), (-w / 2 - .1, d / 2 + .1, 1.07), (w / 2 + .1, d / 2 + .1, 1.07), (w / 2 + .1, -d / 2 - .1, 1.07), (w / 2 + .1, -d / 2 - .1, 0)], [(-w / 2 - .1, d / 2 + .1, 1.07), (-w / 2 - .1, d / 2 + .1, 0)], [(w / 2 + .1, d / 2 + .1, 1.07), (w / 2 + .1, d / 2 + .1, 0)], [(-w / 2 - .1, -d / 2 - .1, .55), (-w / 2 - .1, d / 2 + .1, .55), (w / 2 + .1, d / 2 + .1, .55), (w / 2 + .1, -d / 2 - .1, .55)])] if rail else None
    place(b, ('hatch', w, d, rail), make, F); return b


def fan(b, x, y, z=None, d=.8, on=None, kind='mushroom'):
    """Exhaust fan on its curb: mushroom (spun aluminium), upblast (kitchen), goose (gooseneck), turbine, stack (soil pipe), exhaust (tall lab stack)."""
    F = at_(b, x, y, z, on); m = ('aluminium', '#b4b6b4')
    if b.lod == 2: return b
    if b.lod: b.g.lathe([(d * .4, 0), (d * .5, d * .6)], m, F, seg_=7, bevel=0) if kind not in ('stack',) else None; return b
    def make(g):
        if kind == 'stack': g.lathe([(.055, 0), (.055, .42), (.047, .42), (.045, .2)], 'metal_dark', seg_=12, bevel=0); g.lathe([(.16, .003), (.09, .012), (.062, .13), (.060, .14)], 'lead', seg_=14, bevel=0, smooth=40); g.lathe([(.046, .25), (0, .25)], ('metal_dark', (.3, .3, .3)), seg_=8, bevel=0); return
        if kind == 'exhaust': h = d * 4; g.lathe([(d * .3, 0), (d * .3, h), (d * .27, h), (d * .27, h - .3)], m, seg_=18, bevel=0); [g.lathe([(d * .31, y), (d * .33, y + .01), (d * .33, y + .04), (d * .31, y + .05)], m, seg_=18, bevel=0) for y in np.arange(.4, h, .9)]; g.box(-d * .5, d * .5, -d * .5, d * .5, 0, .3, m, skip='d'); [pipe(g, [(0, 0, h * .7), (1.3 * math.cos(a), 1.3 * math.sin(a), .05)], .004, GALV_, n=3) for a in (.4, 2.5, 4.6)]; g.lathe([(d * .26, h - .25), (0, h - .25)], 'metal_dark', seg_=10, bevel=0); return
        if kind == 'goose': s = d * .5; g.box(-s * .6, s * .6, -s * .6, s * .6, 0, .25, m, skip='d', bevel=.004); pipe(g, bent([(0, 0, .2), (0, 0, s * 1.6), (0, -s * 1.2, s * 1.6), (0, -s * 1.2, s * .95)], s * .55, 6), s * .42, m, n=14); g.lathe([(s * .44, 0), (s * .44, .03)], m, Frame((0, -s * 1.2, s * .93)), seg_=14, bevel=0); return
        g.box(-d * .42, d * .42, -d * .42, d * .42, 0, .22, m, skip='d', bevel=.006); g.box(-d * .47, d * .47, -d * .47, d * .47, .2, .235, m, bevel=.004)
        if kind == 'turbine': g.lathe([(d * .2, .23), (d * .2, .36)], m, seg_=16, bevel=0); n = 18; [g.skin([[(d * r_ * math.cos(a + q), d * r_ * math.sin(a + q), h) for q in (0, .2)] for r_, h in ((.2, .36), (.31, .42), (.35, .52), (.31, .62), (.12, .70))], m, closed=False) for a in np.arange(n) * TAU / n]; g.lathe([(d * .14, .69), (.03, .72), (0, .725)], m, seg_=14, bevel=0); return
        k = d * .5; g.lathe([(k * .62, .23), (k * .62, .40), (k * .98, .37), (k * 1.0, .39), (k * 1.0, .43), (k * .9, .52), (k * .62, .60), (k * .30, .64), (k * .28, .72), (k * .2, .75), (0, .755)] if kind == 'mushroom' else [(k * .62, .23), (k * .70, .45), (k * .95, .62), (k * .97, .66), (k * .90, .66), (k * .5, .6), (k * .32, .62), (k * .3, .74), (0, .75)], m, seg_=26, bevel=0, smooth=42); [g.box(k * .96, k * 1.0, -.02, .02, .36, .44, STEEL, F=WORLD.turn(a), bevel=.002) for a in (20, 140, 260)]
    place(b, ('fan', kind, round(d, 2)), make, F); return b


def ahu(b, x, y, z=None, w=3.2, d=1.8, h=1.7, on=None, turn=0, duct=True):
    """Air handler or packaged unit: panels with latches, condenser coil, fans on top, feet on rails, a duct into the roof."""
    F = at_(b, x, y, z, on, turn); m = ('metal_panel_grey', '#b9bbb8'); g = b.g
    if b.lod: g.box(-w / 2, w / 2, -d / 2, d / 2, .1, h, m, F=F, skip='d'); return b
    c = ('paint_smooth', '#b7b8b2'); [g.box(-w / 2, w / 2, q * d * .42 - .05, q * d * .42 + .05, 0, .16, 'metal_dark', F=F, skip='d') for q in (-1, 1)]; g.box(-w / 2, w / 2, -d / 2, d / 2, .16, h, c, F=F, bevel=.012); n = max(2, int(round(w / .8)))
    for i in range(n):
        for sd in (0, 1):
            u0, u1 = -w / 2 + w * i / n + .03, -w / 2 + w * (i + 1) / n - .03; P = Frame(F.p((0, (-d / 2 if sd == 0 else d / 2), 0)), F.A[0] * (1 if sd == 0 else -1), (0, 0, 1))
            if i == 0: g.plate(rect(u0, .3, u1, h - .15), .001, .004, ('metal_dark', (.8, .8, .8)), F=P, sides=False, bevel=0); [g.box(u0, u1, y - .003, y + .003, .003, .012, c, F=P, bevel=0, skip='blr') for y in np.arange(.33, h - .16, .05)]
            else: g.plate(rect(u0, .22, u1, h - .06), .0, .018, c, F=P, bevel=.004, tint=tone(g, .04)); [g.box(u1 - .07, u1 - .045, y - .03, y + .03, .018, .035, 'metal_dark', F=P, bevel=.002) for y in (.5, h - .4)]
    for i in range(max(1, int(w / 1.6))): C = F.at(-w / 2 + .7 + i * 1.1, 0, h); g.lathe([(d * .28, -.01), (d * .28, .10), (d * .25, .10), (d * .25, .02)], ('metal_dark', (1.6, 1.6, 1.6)), C, seg_=22, bevel=0); g.lathe([(d * .25, .03), (0, .03)], ('metal_dark', (.35, .35, .35)), C, seg_=14, bevel=0); [pipe(g, [(q * math.cos(a), q * math.sin(a), .095) for a in np.linspace(0, TAU, 21)[:-1]], .003, 'metal_dark', C, n=3, closed=True) for q in d * arr([.07, .13, .19, .245])]; [g.box(-d * .26, d * .26, -.003, .003, .09, .096, 'metal_dark', F=C.turn(a), bevel=0) for a in (0, 60, 120)]
    if duct: pipe(g, [(w / 2 - .02, 0, h * .55), (w / 2 + .75, 0, h * .55), (w / 2 + .75, 0, 0)], .28, ('aluminium', '#a9acab'), F, square=True); [g.box(w / 2 + .75 - .30, w / 2 + .75 + .30, -.30, .30, y, y + .03, ('aluminium', '#a9acab'), F=F, bevel=.002) for y in (.05, .45)]
    return b


def ladder(b, F, h, cage=False, width=.42, mat=('aluminium', '#a9abaa'), off=.18):
    """Fixed ladder on a wall frame (x right, y up, z out), rungs every 0.3 m, with walk-through rails at the top; cage: safety hoops."""
    g = b.g
    if b.lod: return b
    for q in (-1, 1): pipe(g, [(q * width / 2, .1, off), (q * width / 2, h + 1.05, off)], .020, mat, F, n=6, square=True); [g.box(q * width / 2 - .02, q * width / 2 + .02, y - .03, y + .03, -.001, off, mat, F=F, bevel=.002, skip='b') for y in np.arange(.5, h, 1.8)]
    [pipe(g, [(-width / 2, y, off), (width / 2, y, off)], .0105, mat, F, n=6, caps=False) for y in np.arange(.3, h + .05, .305)]
    if cage:
        t = np.linspace(-math.pi * .04, math.pi * 1.04, 11); H = np.arange(2.2, h + 1.05, 1.2)
        for y in H: pipe(g, [(.36 * math.cos(a), y, off + .70 * math.sin(a) * .98) for a in t], .010, mat, F, n=4, square=True)
        for a in t[1:-1:2]: pipe(g, [(.36 * math.cos(a), H[0], off + .70 * math.sin(a)), (.36 * math.cos(a), H[-1], off + .70 * math.sin(a))], .010, mat, F, n=4, square=True)
    return b


def roof_rail(b, path, h=1.07, mat=('aluminium', '#b2b4b3'), step=2.0, closed=False):
    """Guard rail on a flat roof: two pipes, posts on weighted feet. path in 3-D at foot level."""
    P = arr(path); g = b.g
    if b.lod == 2: return b
    for y in (h, h * .52): pipe(g, P + [0, 0, y], .0215, mat, closed=closed, n=8 if b.lod == 0 else 4)
    for a, c in seg(P, closed):
        for u in spots(np.linalg.norm(c - a), step): p = a + unit(c - a) * u; pipe(g, [p, p + [0, 0, h]], .0215, mat, n=7 if b.lod == 0 else 4); g.box(-.2, .2, -.12, .12, 0, .07, ('metal_dark', (1.2, 1.2, 1.2)), F=Frame(tuple(p)), bevel=.01, skip='d') if b.lod == 0 else None
    return b
