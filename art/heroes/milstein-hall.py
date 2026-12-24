"""Milstein Hall, 2011, OMA (Rem Koolhaas, Shohei Shigematsu). A slab on five trusses between Sibley and Rand, over University Avenue.

Read from three photographs with fitted cameras (0.6 to 6 px), the 2012 aerial and the lidar.
  Slab        L plan: 52.35 x 44.85 m plus the strip along Sibley's east gable, 11.85 x 14.95 m. Soffit 4.80, glass 5.90..9.62, top 10.72, roof 10.49.
              Bands of striped marble under and over the glass; MILSTEIN HALL set in the stripes of the lower band, east side, y -34.3..-23.3.
  Glass       mullions every 1.83 m (6 ft) on the east and west faces, 1.71 m on the south face, a narrow pane at each corner.
  Trusses     mint green. East: / \\ / \\ | \\ then uprights; west from the north: \\ / \\ / \\ then uprights 3.4 m apart towards Sibley.
  Roof        sedum in circles, 41 wedge skylights in nine rows (3 4 5 6 5 6 5 4 3), three sizes, glass to the north.
  Below       pressed metal ceiling, 1.22 m panels; black steel columns; glass walls that lean out 12.7 degrees, the east one 25 degrees off,
              mullions 1.44 m apart, both running up the flank of the concrete dome; white seats on its foot; eyelid window to the street.
  West        stair tower in metal mesh 7.4 x 3.9 m, top 14.15; name wall with glass rail; granite cubes.
Guessed: columns of the inner rows, the dome's north flank, the north ground floor."""
from kit import *
from kit_ext import icons as ic

INFO = dict(slug='milstein-hall', name='Milstein Hall', osm=[311206871], year=2011, old=False, landmark=True, corner='se', eye='37,-46,14,-20,6,55')

XW, XE, YS, YN, XS, YM = -26.85, 25.5, -35.5, 24.3, 13.65, -20.55
SO, G0, G1, TP, RF = 4.80, 5.90, 9.62, 10.72, 10.49
SLAB = [(XW, YM), (XS, YM), (XS, YS), (XE, YS), (XE, -6.35), (24.55, -6.35), (24.55, 9.65), (XE, 9.65), (XE, YN), (XW, YN)]
MB, MINT = 'marble_white', '#8fc4ae'
FR, BLK, ALU = ('paint_smooth', '#43524e'), ('metal_dark', (.55, .55, .6)), ('aluminium', (.82, .83, .84))
PZ = 1.03                                                      # plaza under the slab
OPEN = .008                                                    # glass without blinds (0 would mean: hang some)


def build(b):
    b.style(wall='concrete_smooth', trim='marble_white', roof='green_roof', frame=FR, metal='aluminium', iron='metal_dark')
    ic.ghost(b, SLAB, TP, 0.2); b.solid(SLAB, SO, TP); bands(b); glazing(b); roof(b); soffit(b); ground_floor(b); dome(b); tower(b); west(b)


# ------------------------------------------------------------------ striped marble
def stripes(b, d, at, a, c, z0, z1, seed, name=None):
    """A band of upright stripes, cut from veined marble. name: (polygons in world coordinates along the wall) that shift the stripes."""
    g, lod = b.g, b.lod; r = np.random.default_rng(seed); u0, u1 = ic.span(d, a, c); F = ic.side(d, at); L = u1 - u0
    if lod == 2: g.plate(rect(u0, z0, u1, z1), -.1, 0, (MB, (.62, .63, .67)), F=F, sides=False, bevel=0); return
    n = int(L / .036) + 8 if lod == 0 else int(L / .45) + 2; w = np.exp(r.normal(-3.35, .62, n)).clip(.010, .16) if lod == 0 else r.uniform(.25, .65, n); w *= L / w.sum(); X = u0 + np.concatenate([[0], np.cumsum(w)]); X[-1] = u1
    # tones: white and grey strips in drifts, now and then a dark vein
    drift = np.interp(np.arange(n), np.arange(0, n + 30, 30), r.uniform(.2, .8, len(np.arange(0, n + 30, 30)))) if lod == 0 else np.full(n, .5); k = r.random(n); t = np.where(k < drift, r.uniform(.80, 1.0, n), np.where(k < drift + .30, r.uniform(.52, .74, n), r.uniform(.30, .50, n))); t = np.where(r.random(n) < .07, r.uniform(.16, .28, n), t) if lod == 0 else r.uniform(.55, .74, n)
    P, C, T, I = [], [], [], []; hue = r.normal(0, .012, (n, 3)) + [-.012, 0, .035]; J = 0
    def quad(x0, x1, y0, y1, v, h):
        nonlocal J
        P.extend([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)]); C.extend([np.clip(v * (1 + h), 0, 1)] * 4); T.extend([(x0 * .7 + J * .13, y0), (x1 * .7 + J * .13, y0), (x1 * .7 + J * .13, y1), (x0 * .7 + J * .13, y1)]); q = 4 * J; I.extend([(q, q + 1, q + 2), (q, q + 2, q + 3)]); J += 1
    for i in range(n):
        x0, x1 = X[i], X[i + 1]; cut = []
        if name is not None and lod == 0:
            xm = (x0 + x1) / 2; s = name.intersection(shapely.LineString([(xm, z0), (xm, z1)]))
            cut = [(round(q.bounds[1] / .045) * .045, round(q.bounds[3] / .045) * .045) for q in shapely.get_parts(s) if not q.is_empty and q.length > .03]
        y = z0
        for a0, a1 in sorted(cut):
            a0, a1 = max(z0, a0 + r.choice([-.045, 0, 0, .045])), min(z1, a1 + r.choice([-.045, 0, 0, .045]))
            if a1 <= a0: continue
            if a0 > y: quad(x0, x1, y, a0, t[i], hue[i])
            quad(x0, x1, a0, a1, 1.0 if t[i] < .78 else .56, hue[i]); y = a1
        quad(x0, x1, y, z1, t[i], hue[i])
    s_ = len(P); P, C = arr(P), arr(C); N = np.tile([0, 0, 1.], (s_, 1)); w_ = np.full(s_, .15); base = b.g.base; g.add(P, N, T, I, MB, C, w_, F)
    if lod == 0:   # joints between slabs, end faces
        for x in np.arange(u0 + 1.22, u1 - .2, 1.22): ic.wbox(g, x - .002, x + .002, z0, z1, -.01, .0012, ('paint_smooth', '#5d5e62'), F=F, bevel=0, skip='bdulr')


def bands(b):
    g, lod = b.g, b.lod; from kit.parts import glyphs
    W = [('E', XE, YS, -6.35), ('E', XE, 9.65, YN), ('N', YN, XW, XE), ('W', XW, YM, YN), ('S', YS, XS, XE)]; nm = None
    if lod == 0: q, w = glyphs('MILSTEIN HALL', .86, 'sans', .22); nm = shapely.affinity.translate(shapely.affinity.scale(shapely.union_all(q), 11.0 / w, 1, origin=(0, 0)), -28.82, 5.35)
    for i, (d, at, a, c) in enumerate(W): stripes(b, d, at, a, c, SO, G0, 40 + i, nm if i == 0 else None); stripes(b, d, at, a, c, G1, TP, 60 + i)
    # edges: folded metal cap, drip under the lower band, frames at the glass
    path = SLAB; cap = ('aluminium', (.9, .9, .92))
    g.sweep(path, [(0, 0), (.025, 0), (.025, .035), (-.34, .05), (-.34, -.2)] if lod == 0 else [(0, 0), (.02, .04), (-.34, .05), (-.34, -.2)], cap, z=TP, closed=True, bevel=0)
    if lod < 2:
        g.sweep(path, [(-.12, 0), (0, 0), (0, .03)], cap, z=SO - .002, closed=True, bevel=0); g.sweep(path, [(-.12, 0), (.012, 0), (.012, .05), (-.12, .05)], FR, z=G1 - .045, closed=True, bevel=0); g.sweep(path, [(-.12, -.01), (.018, -.01), (.018, .035), (-.12, .05)], FR, z=G0 - .01, closed=True, bevel=0)


# ------------------------------------------------------------------ glass and what stands behind it
W_D = [((23.18, 22.52), (21.9, 21.15)), ((18.32, 17.72), (20.0, 19.36)), ((17.25, 16.62), (15.9, 15.12)), ((12.62, 12.02), (14.12, 13.45)), ((10.94, 10.32), (9.9, 9.2)), ((6.55, 5.95), (7.9, 7.25)), ((5.0, 4.4), (3.95, 3.25)), ((.84, .22), (1.12, .48)), ((-1.95, -2.57), (-1.92, -2.54)), ((-4.81, -5.55), (-4.78, -5.52)), ((-8.45, -9.2), (-8.45, -9.2)), ((-12.02, -12.82), (-12.02, -12.82)), ((-15.62, -16.42), (-15.62, -16.42))]
E_D = [((-33.72, -33.08), (-35.28, -34.44)), ((-32.84, -32.2), (-31.4, -30.52)), ((-27.4, -26.6), (-29.3, -28.45)), ((-26.05, -25.4), (-24.75, -24.05)), ((-23.35, -22.6), (-23.85, -22.8)), ((-22.15, -21.45), (-20.1, -19.2)), ((-18.72, -18.05), (-18.72, -18.05)), ((-15.95, -15.3), (-15.95, -15.3)), ((-13.6, -12.95), (-13.6, -12.95)), ((-11.0, -10.35), (-11.0, -10.35)), ((-8.4, -7.75), (-8.4, -7.75))]
S_D = [((22.3, 21.7), (20.75, 20.1))]
# curtains, as they hung in the photographs: from, to, foot, 0 net / 1 dark drape
CURT = {'W': [(23.3, 23.0, 0, 0), (22.15, 21.88, 0, 0), (21.75, 20.05, 0, 0), (19.93, 18.2, 0, 0), (18.1, 16.95, 0, 0), (15.6, 14.6, 0, 0), (14.4, 13.2, 0, 0), (-.7, -1.9, 0, 0), (-1.98, -3.7, 0, 0), (-3.82, -5.5, 0, 0), (-13.0, -13.6, 0, 0)],
        'E': [(-34.9, -33.75, 0, 1), (-33.5, -32.3, 0, 1), (-13.2, -12.1, 0, 0), (-10.2, -9.0, 0, 0), (11.2, 12.4, 0, 0), (17.9, 20.0, 0, 0)],
        'S': [(18.25, 19.6, 0, 0), (21.45, 22.6, 0, 0), (23.2, 23.75, 0, 0), (24.35, 25.3, 0, 0)], 'N': [(-19, -16.2, 0, 0), (-9, -7.4, 0, 0), (3, 6.4, 0, 0), (15.2, 16.6, 0, 0)]}


def glazing(b):
    g, lod = b.g, b.lod; E1 = [-35.42 + 1.8288 * (i + 1) for i in range(15)]; E2 = [10.9 + 1.8288 * i for i in range(7)] + [23.66]; W1 = [23.66 - 1.8288 * i for i in range(24)]; S1 = [24.79 - 1.714 * i for i in range(7)]; N1 = [XW + .62 + 1.8288 * i for i in range(28)]; zg, zt, zc = (-.045, -.033, -.021) if lod == 0 else (-.10, -.05, -.045)
    for d, at, a, c, X, D in (('E', XE, YS, -6.35, E1, E_D), ('E', XE, 9.65, YN, E2, [q for q in W_D if min(q[0] + q[1]) > 9.9]), ('W', XW, YM, YN, W1, W_D), ('S', YS, XS + .2, XE, S1, S_D), ('N', YN, XW, XE, N1, [])):
        X = sorted(x for x in X if a + .3 < x < c - .3); F = ic.side(d, at); s = lambda v: v if d in 'ES' else -v; E_ = [a] + X + [c]; k = 6 if lod < 2 else 12
        for i in range(0, len(E_) - 1, k):   # one open studio: rooms are six panes long
            x0, x1 = E_[i], E_[min(len(E_) - 1, i + k)]; u0, u1 = sorted((s(x0), s(x1))); n = min(k, len(E_) - 1 - i)
            g.glass(rect(u0, G0, u1, G1), zg if lod < 2 else -.1, (u1 - u0, G1 - G0), F=F, org=(u0, G0), lights=(n, 1), bar=0 if lod == 0 else .06, frame=0 if lod == 0 else .05, color=(.05, .075, .07), lit=.85, blind=OPEN)
        if lod == 2: continue
        for (t0, t1), (q0, q1) in D: member(g, F, s, t0, t1, q0, q1, lod, zt)
        for x0, x1, _, dark in CURT[d]:
            if a < min(x0, x1) and max(x0, x1) < c: curtain_(g, F, *sorted((s(x0), s(x1))), G0 + .03, G1 - .05, zc, dark, lod)
        if lod: continue
        for x in X:   # two slim fins with an open joint, glass edge green between them
            u = s(x); [ic.wbox(g, u + q - .011, u + q + .011, G0 + .02, G1 - .03, zg, .006, FR, F=F, bevel=0, skip='bdu') for q in (-.019, .019)]; ic.wbox(g, u - .008, u + .008, G0 + .02, G1 - .03, zg, -.012, ('enamel_panel', '#2c4a41'), F=F, bevel=0, skip='bdulr')
        for u in (s(a), s(c)):
            v = a if u == s(a) else c; w = .05 if u == min(s(a), s(c)) else -.05
            if min(abs(v - q) for q in (XS + .2, -6.35, 9.65, YM)) < .1: ic.wbox(g, u, u + w, G0, G1, zg, .008, FR, F=F, bevel=0, skip='bdu')
    if lod == 0:   # clear glass corners: only a joint and a thin edge
        for x, y, sx, sy in ((XE, YS, 1, -1), (XE, YN, 1, 1), (XW, YN, -1, 1)): g.box(x - sx * .012, x + sx * .002, y - sy * .012, y + sy * .002, G0, G1, ('enamel_panel', '#48605a'), bevel=0, skip='du')
    ic.wbox(g, XS, XS + .2, SO, TP, -.1, .02, ('metal_panel_grey', (.62, .62, .64)), F=ic.side('S', YS), skip='b')   # metal strip against Sibley's gable
    # blind sides towards Sibley and Rand: dark, never seen once those stand there, but no hole either
    dk = ('stucco', (.16, .16, .16)); ic.wbox(g, -XS, -XW, SO, TP, -.05, -.02, dk, F=Frame((0, YM, 0), (-1, 0, 0), (0, 0, 1)) if False else ic.side('S', YM), skip='bdulr') if False else g.face([(XW, YM + .01, SO), (XS, YM + .01, SO), (XS, YM + .01, TP), (XW, YM + .01, TP)], dk, n=(0, -1, 0)); g.face([(XS + .01, YS, SO), (XS + .01, YM, SO), (XS + .01, YM, TP), (XS + .01, YS, TP)], dk, n=(-1, 0, 0)); g.face([(24.54, -6.35, SO), (24.54, 9.65, SO), (24.54, 9.65, TP), (24.54, -6.35, TP)], dk, n=(1, 0, 0))


def member(g, F, s, t0, t1, q0, q1, lod, z):
    """Built-up truss member seen through the glass: flange, shaded web, stiffener, flange, splice plate half way."""
    z0, z1 = G0 + .03, G1 - .05; A, B_ = sorted((s(t0), s(t1))), sorted((s(q0), s(q1))); f = lambda k, e: B_[0] + (B_[1] - B_[0]) * k + (A[0] + (A[1] - A[0]) * k - B_[0] - (B_[1] - B_[0]) * k) * e; M = rgb(MINT)
    def strip(k0, k1, t, e0=0, e1=1, dz=0): g.add([(f(k0, e0), z0 + (z1 - z0) * e0, z + dz), (f(k1, e0), z0 + (z1 - z0) * e0, z + dz), (f(k1, e1), z0 + (z1 - z0) * e1, z + dz), (f(k0, e1), z0 + (z1 - z0) * e1, z + dz)], (0, 0, 1), [(0, 0), (.5, 0), (.5, 3.6), (0, 3.6)], [(0, 1, 2), (0, 2, 3)], 'enamel_panel', M * t, .1, F)
    if lod: strip(0, 1, .5); return
    for k0, k1, t in ((0, .44, .62), (.44, .50, .20), (.50, .80, .36), (.80, .83, .16), (.83, 1, .55)): strip(k0, k1, t)
    if abs(A[0] - B_[0]) > .8: strip(-.05, .52, .56, .52, .70, .002); strip(.80, 1.05, .50, .52, .70, .002)


def curtain_(g, F, u0, u1, z0, z1, z, dark, lod):
    """Pleated net (pale) or drape (dark, white embroidery) hanging behind the glass."""
    r = g.rng; n = max(3, int((u1 - u0) / (.055 if lod == 0 else .5))); X = np.linspace(u0, u1, n + 1); col = rgb('#4b4743') * .55 if dark else rgb('#8fa79c') * .42
    for i in range(n):
        k = 1 if i % 2 else -1; t = (.82 + .30 * (i % 2)) * r.uniform(.92, 1.08); nn = unit(arr([k * .55, 0, 1])); g.add([(X[i], z0, z), (X[i + 1], z0, z), (X[i + 1], z1, z), (X[i], z1, z)], nn, [(0, 0), (.05, 0), (.05, 3.6), (0, 3.6)], [(0, 1, 2), (0, 2, 3)], 'enamel_panel' if dark else 'canvas', col * t, .1, F)
    if lod == 0 and dark:   # embroidered lines and knots
        for _ in range(int((u1 - u0) * 9)):
            x, y, a, L = r.uniform(u0 + .1, u1 - .1), r.uniform(z0 + .2, z1 - .6), r.uniform(-1.2, 1.2), r.uniform(.12, .38); dx, dy = L * math.sin(a), L * math.cos(a); q = arr([(x, y), (clamp(x + dx, u0, u1), y + dy)]); w = arr([dy, -dx]) / L * .006; g.add([(*(q[0] - w), z + .002), (*(q[0] + w), z + .002), (*(q[1] + w), z + .002), (*(q[1] - w), z + .002)], (0, 0, 1), [(0, 0), (.01, 0), (.01, .3), (0, .3)], [(0, 1, 2), (0, 2, 3)], 'canvas', arr([.42, .44, .42]), .1, F)


# ------------------------------------------------------------------ roof: sedum circles and 41 skylights
ROWS = [(224, [(755, 0), (882, 1), (1009, 0)]), (290, [(694, 0), (822, 2), (949, 1), (1077, 1)]), (359, [(635, 1), (761, 1), (888, 2), (1016, 1), (1143, 1)]), (428, [(573, 1), (700, 1), (827, 2), (955, 2), (1081, 1), (1207, 1)]), (497, [(639, 1), (766, 2), (893, 2), (1020, 2), (1147, 1)]), (567, [(579, 1), (705, 1), (832, 2), (959, 2), (1083, 2), (1212, 0)]), (636, [(645, 1), (770, 1), (898, 2), (1025, 2), (1151, 1)]), (705, [(711, 1), (838, 1), (964, 1), (1090, 1)]), (774, [(777, 1), (903, 1), (1030, 1)])]


def sky_xy():
    """Aerial pixels -> local metres (corners of the slab as reference)."""
    out = []
    for y, R in ROWS:
        xm = np.mean([x for x, _ in R])
        for x, k in R: yy = y - (x - xm) * .0385 + (0 if True else 0); dx, dy = x - 387, yy - 60; out.append((XW + (dx * 18.76 + dy * .503) / 351. , YN - (dy * 18.70 + dx * .765) / 351., k))
    return out


def roof(b):
    g, lod = b.g, b.lod; inner = offset(ccw(arr(SLAB)), -.32); SK = sky_xy(); W = (1.62, 2.26, 2.9); r = np.random.default_rng(3)
    base = ('green_roof', (1., .80, .86)); P = Polygon(inner)
    if lod == 2: g.prism(P, RF - .05, RF, base, sides=False, corner=0, bevel=0)
    else:
        holes = shapely.union_all([sbox(x - W[k] / 2, y - W[k] / 2, x + W[k] / 2, y + W[k] / 2) for x, y, k in SK]); C = []; row = 0; y = YN - 2.2
        while y > YS + 1.5:
            x = XW + 2.0 + (1.7 if row % 2 else 0)
            while x < XE - 1:
                q = Polygon(circle(x + r.normal(0, .05), y + r.normal(0, .05), r.uniform(1.28, 1.52), 20 if lod == 0 else 9)).intersection(P.buffer(-.5, join_style='mitre')).difference(holes.buffer(.25, join_style='mitre'))
                if q.area > 1.2: C.append(q)
                x += 3.4
            y -= 1.92 * 1.532; row += 1
        U = shapely.union_all(C); g.prism(P.buffer(-.5, join_style='mitre').difference(U).difference(holes), RF - .05, RF, base, sides=False, corner=0, bevel=0); g.prism(P.difference(P.buffer(-.5, join_style='mitre')), RF - .05, RF - .01, ('gravel', (.9, .9, .9)), sides=False, corner=0, bevel=0)
        for q in C: t = r.uniform(.82, 1.0); g.prism(q, RF - .05, RF + .02, ('green_roof', (t, .52 * t * r.uniform(.9, 1.15), .62 * t)), sides=False, corner=0, bevel=0)
    wh = ('paint_smooth', '#d9dcdb')
    for x, y, k in SK:
        a = W[k] / 2; lo, hi = RF + .36, RF + .36 + (.52, .66, .74)[k]; Q = arr([(x - a, y - a, hi), (x + a, y - a, hi), (x + a, y + a, lo), (x - a, y + a, lo)]); f = .14
        if lod == 2: g.face(Q, ('spandrel_glass', (1., 1., 1.)), n=(0, .3, 1)); continue
        for p, q, n in ((0, 1, (0, -1, 0)), (1, 2, (1, 0, 0)), (2, 3, (0, 1, 0)), (3, 0, (-1, 0, 0))): g.face([(*Q[p][:2], RF - .1), (*Q[q][:2], RF - .1), Q[q], Q[p]], wh, n=n, w=.2)
        I = arr([(x - a + f, y - a + f), (x + a - f, y - a + f), (x + a - f, y + a - f), (x - a + f, y + a - f)]); zz = lambda p: hi + (lo - hi) * (p[1] - y + a) / (2 * a); n = unit(arr([0, (hi - lo) / (2 * a), 1.])); IQ = arr([(*p, zz(p)) for p in I]); g.face(Q, wh, n=n, holes=[IQ], w=.25)
        dn = .05 * n; F = Frame(IQ[3] - dn, (-1, 0, 0), (0, -1, (hi - lo) / (2 * a))); F = Frame(IQ[2] - dn, IQ[3] - IQ[2], IQ[1] - IQ[2]); ww, hh = np.linalg.norm(IQ[3] - IQ[2]), np.linalg.norm(IQ[1] - IQ[2]); g.glass(rect(0, 0, ww, hh), 0, (ww, hh), F=F, org=(0, 0), lights=(1, 1), lit=.8, blind=0)
        if lod == 0:
            for p, q in ((0, 1), (1, 2), (2, 3), (3, 0)): g.add([IQ[p], IQ[q], IQ[q] - dn, IQ[p] - dn], unit(IQ[(p + 2) % 4] - IQ[p] - 0 * n), [(0, 0), (1, 0), (1, .05), (0, .05)], [(0, 1, 2), (0, 2, 3)], wh)
    if lod < 2:
        g.lathe([(.22, 0), (.22, .5), (.3, .52), (.3, .66), (0, .74)], ('aluminium', (.8, .8, .8)), Frame((20.6, -3.4, RF)), seg_=14 if lod == 0 else 6)
        if lod == 0: [g.lathe([(.07, 0), (.07, .3), (0, .33)], ('paint_smooth', '#c9cbca'), Frame((x, y, RF)), seg_=8, bevel=0) for x, y in ((-14.6, 17.5), (-13.8, 17.6), (24.4, -7), (24.6, -14), (-26, 12))]


# ------------------------------------------------------------------ pressed metal ceiling
def soffit(b):
    """Stamped steel panels, 4 ft square: studs along the rim, a cove, a round moulding, a square in the middle. Lamps in every second panel both ways."""
    g, lod = b.g, b.lod; S = Polygon(SLAB); M = ('aluminium', (.46, .43, .42)); m = 1.2192
    if lod: g.prism(S, SO, SO + .05, ('metal_panel_grey', (.60, .57, .56)), top=False, bottom=True, sides=False, corner=0, bevel=0); return
    h = m / 2 - .003; L = [(h, 0), (h - .088, 0), (h - .102, .012), (h - .135, .046), (h - .150, .034), (h - .166, .034), (h - .182, .048), (h - .200, .062), (.236, .062), (.228, .055), (.220, .062)]
    def panel(p, studs):
        E = arr([(0, -1), (1, 0), (0, 1), (-1, 0)])
        for (a, za), (c, zc) in zip(L[:-1], L[1:]):
            A, B_ = rect(-a, -a, a, a), rect(-c, -c, c, c)
            for k in range(4): e = E[k]; n = unit(arr([-e[0] * (zc - za), -e[1] * (zc - za), -(a - c)])); p.add([(*A[k], za), (*A[(k + 1) % 4], za), (*B_[(k + 1) % 4], zc), (*B_[k], zc)], n, [(-a, 0), (a, 0), (c, a - c), (-c, a - c)], [(0, 1, 2), (0, 2, 3)], M)
        c = L[-1][0]; p.add([(-c, -c, .062), (c, -c, .062), (c, c, .062), (-c, c, .062)], (0, 0, -1), rect(-c, -c, c, c), [(0, 1, 2), (0, 2, 3)], M)
        if not studs: return
        P, N, I = [], [], []; q = .0085   # studs in two staggered rows along every rim
        for k in range(4):
            e, t = E[k], arr([-E[k][1], E[k][0]])
            for row, o in ((h - .024, 0), (h - .066, .5)):
                for i in range(17):
                    c = e * row + t * (-(h - .05) + (i + o) * (2 * h - .1) / 16.5); j = len(P); ring = [c + q * arr([math.cos(v), math.sin(v)]) for v in (k, k + 2.094, k + 4.189)]; P += [(*v, 0) for v in ring] + [(*c, -.007)]; N += [unit((*(v - c) / q, -.35)) for v in ring] + [(0, 0, -1)]; I += [(j, j + 1, j + 3), (j + 1, j + 2, j + 3), (j + 2, j, j + 3)]
        p.add(P, N, arr(P)[:, :2], I, M)
    near, far = b.cached('pressA', lambda p: panel(p, True)), b.cached('pressB', lambda p: panel(p, False)); flat = []; lamp = b.cached('dl', lambda p: p.lathe([(.088, .062), (.088, .054), (.070, .052), (.062, .070), (0, .070)], ('enamel_panel', '#fff1d2'), seg_=16, bevel=0)); spr = b.cached('spr', lambda p: (p.lathe([(0, -.07), (.016, -.066), (.008, -.05), (.012, -.02), (.034, 0)], ('metal_dark', (.8, .7, .5)), seg_=8, bevel=0)))
    X = np.arange(10.5 + m / 2 - 32 * m, XE + m, m); Y = np.arange(-19.7 + m / 2 - 14 * m, YN + m, m); N_ = 0
    for i, x in enumerate(X):
        for j, y in enumerate(Y):
            c = sbox(x - m / 2, y - m / 2, x + m / 2, y + m / 2); A = c.intersection(S).area
            if A < .01: continue
            if A > m * m - .01: g.merge(near if y < -5 or (y > 8.5 and x < 12) else far, Frame((x, y, SO)))
            else: flat.append(c.intersection(S)); continue
            bi, ai = round((10.5 - x) / m - .5), round((y + 19.7) / m - .5)
            if bi % 2 == 1 and ai % 2 == 0:
                g.merge(lamp, Frame((x, y, SO))); N_ += 1
                if bi % 4 == 1 and ai % 4 == 0: b.lamp(x, y, SO - .02, power=.4)
            if bi % 5 == 3 and ai % 3 == 1: g.merge(spr, Frame((x + m / 2, y + m / 2, SO)))
    g.prism(shapely.union_all(flat), SO, SO + .05, M, top=False, bottom=True, sides=False, corner=0, bevel=0); g.prism(S, SO + .066, SO + .08, ('metal_dark', (.5, .5, .5)), top=False, bottom=True, sides=False, corner=0, bevel=0)


# ------------------------------------------------------------------ ground floor
AE, AW, LEAN, MOD = 21.0, 13.87, .235, 1.29                    # leaning walls: directions, lean, module
P_E, P_W = (21.1, -11.2), (-22.7, -11.87)
ST_LINE = lambda x, y0: y0 + .0928 * (x + 26.85)               # everything on the north side runs with the street
Y_PL, Y_NG = 9.45, 7.42                                        # plinth front and north glass at x = -26.85
COLS = [(-25.3, -16.5), (-15.4, -16.5), (-5.5, -16.5), (4.6, -16.55), (14.2, -16.6), (23.95, -16.1), (23.95, -4.3), (-25.3, -5.85)] + [(x, ST_LINE(x, Y_PL) - .5) for x in (-19.5, -13.3, -7.1, -.9, 5.3, 11.5, 17.7, 23.9)]
def floor_z(x): return 1.03 - .13 * clamp((x - 6) / 15, 0, 1)


def ground_floor(b):
    g, lod = b.g, b.lod; LT = ('aluminium', (.72, .71, .68))
    for x, y in COLS: hcol(b, x, y, floor_z(x) if y < 0 else 1.05)
    def wall(F, u0, u1, z0, z1=SO, step=MOD, lit=.95):
        n = max(1, round((u1 - u0) / step)); X = np.linspace(u0, u1, n + 1); k = 5 if lod < 2 else n
        for i in range(0, n, k): j = min(n, i + k); g.glass(rect(X[i], z0, X[j], z1), 0, (X[j] - X[i], z1 - z0), F=F, org=(X[i], z0), lights=(j - i, 1), bar=0 if lod == 0 else .06, frame=0 if lod == 0 else .06, color=(.35, .35, .33), lit=lit, blind=OPEN)
        if lod < 2: ic.wbox(g, u0, u1, z0 - .5, z0, -.12, .05, ('concrete_smooth', (1., .97, .92)), F=F, skip='bd')
        if lod == 0:
            for x in X: ic.wbox(g, x - .03, x + .03, z0, z1, -.05, .11, LT, F=F, bevel=.003, skip='bdu'); ic.wbox(g, x - .008, x + .008, z0, z1, .109, .115, ('metal_dark', (.8, .8, .8)), F=F, bevel=0, skip='bdu')
            ic.wbox(g, u0, u1, z0, z0 + .06, -.03, .05, LT, F=F, bevel=0, skip='bdlr'); ic.wbox(g, u0, u1, z1 - .09, z1, -.03, .06, LT, F=F, bevel=0, skip='bulr')
    ym = lambda x: ST_LINE(x, Y_NG)
    wall(ic.side('W', -22.7), -ym(-22.7), 11.87, 1.08); wall(ic.side('E', 21.1), -8.0, ym(21.1), .98)
    # north walls along the street, up to where the dome takes over
    for x0, x1 in ((-22.7, -14.2), (8.8, 21.1)): p, q = (x1, ym(x1)), (x0, ym(x0)); F = Frame.wall(p, q); wall(F, 0, float(np.linalg.norm(arr(p) - arr(q))), 1.28)
    for x0, x1 in ((-14.2, -7.4), (3.2, 8.8)):   # over the flank of the dome
        n = 5; X = np.linspace(x0, x1, n + 1); F = Frame.wall((x1, ym(x1)), (x0, ym(x0))); L = lambda x: float(np.linalg.norm(arr((x1, ym(x1))) - arr((x, ym(x))))); R = [(L(x), max(1.28, min(SO, north_z(x, ym(x) + .05) - .02))) for x in np.linspace(x1, x0, 9)]; g.glass(ccw(arr(R + [(L(x0), SO), (0, SO)])), 0, (L(x0), SO - 1.2), F=F, org=(0, 1.2), lights=(5, 1), bar=0 if lod == 0 else .06, color=(.35, .35, .33), lit=.95, blind=OPEN)
        if lod == 0: [ic.wbox(g, L(x) - .03, L(x) + .03, min(SO - .02, north_z(x, ym(x) + .05) - .05), SO, -.05, .11, LT, F=F, bevel=.003, skip='bdu') for x in X if north_z(x, ym(x)) < SO - .1]
    # entrance beside the corner: pale portal, pair of glass doors
    F = ic.side('E', 21.1); zf = floor_z(21); g.glass(rect(-11.2, zf, -8.0, SO), 0, (3.2, SO - zf), F=F, org=(-11.2, zf), lights=(2, 1), bar=0 if lod == 0 else .06, frame=0 if lod == 0 else .05, color=(.35, .35, .33), lit=.95, blind=OPEN)
    if lod < 2:
        from kit_ext.fine import doors as fd
        fr = ('paint_smooth', '#cfccc2'); ic.wbox(g, -10.62, -10.44, zf, 3.42, -.02, .14, fr, F=F, skip='bd'); ic.wbox(g, -8.18, -8.0, zf, 3.42, -.02, .14, fr, F=F, skip='bd'); ic.wbox(g, -10.62, -8.0, 3.26, 3.42, -.02, .42, fr, F=F, skip='b'); d = fd.door(2.26, 3.26 - zf, leaves=2, style='storefront', over=2.2, recess=.0, leaf_mat=LT, frame=LT, lit=.95); b.place(b.cached('mdoor', lambda p: d.draw(p, p.lod)), F=F.at(-9.31, zf, .05))
    leaning(b, P_E, 180 - AE, 10, 1); leaning(b, P_W, AW, 22, -1); b.solid([(-22.7, -11.87), (5.0, -5.05), (21.1, -11.2), (21.1, 11.8), (-22.7, 7.8)], 0, SO)


def hcol(b, x, y, z):
    """Black built-up column, H on plan, flanges north and south, standing on a plate."""
    g = b.g; a, c, t = .33, .27, .045
    if b.lod: g.box(x - c, x + c, y - a, y + a, z - .3, SO, BLK, skip='du'); return
    for sg in (-1, 1): g.box(x - c, x + c, *sorted((y + sg * a, y + sg * (a - t))), z, SO, BLK, skip='du', bevel=.004)
    g.box(x - t / 2, x + t / 2, y - a + t, y + a - t, z, SO, BLK, skip='dufb', bevel=0); g.box(x - c - .07, x + c + .07, y - a - .07, y + a + .07, z - .3, z + .045, BLK, skip='d', bevel=.005); b.solid(rect(x - c, y - a, x + c, y + a), z, SO)
    for sx in (-1, 1):
        for sy in (-1, 1): g.lathe([(.022, 0), (.022, .02), (.012, .024), (.012, .045), (0, .047)], ('metal_dark', (.9, .9, .9)), Frame((x + sx * .15, y + sy * .16, z + .044)), seg_=6, bevel=0)


def leaning(b, p0, deg, n, sg):
    """Glass wall that leans out over the plaza; its foot climbs the dome. Light strips run beside the mullions."""
    g, lod = b.g, b.lod; e = arr([math.cos(rad(deg)), math.sin(rad(deg))]); o = arr([e[1], -e[0]]); o = o if o[1] < 0 else -o; z0 = floor_z(p0[0]); K = math.hypot(1, LEAN); up = unit(arr([*(o * LEAN), 1.])); x = arr([*e, 0.]); A = arr([*p0, z0]); F = Frame(A, x, up); rev = F.A[2] @ arr([*o, 0.]) < 0
    if rev: F = Frame(A + x * MOD * n, -x, up)
    U = lambda s: MOD * n - s if rev else s; top = (SO - z0) * K; LT = ('aluminium', (.66, .65, .60))
    def foot(s):
        h = 0.
        for _ in range(12): q = arr(p0) + e * s + o * LEAN * h; h = .5 * h + .5 * clamp(dome_z(*q) - z0, 0, 9)
        return min(top, h * K)
    S_ = np.linspace(0, MOD * n, n + 1); low = [foot(s) for s in S_]; gr = 5 if lod < 2 else n
    for k in range(0, n, gr):
        a, c = S_[k], S_[min(n, k + gr)]; sm = np.linspace(a, c, 3 * gr + 1 if lod < 2 else 9); R = [(U(s), foot(s)) for s in sm]; R = [q for q in R if q[1] < top - .03]
        if len(R) < 2: continue
        P = arr(R + [(R[-1][0], top), (R[0][0], top)]); g.glass(ccw(P), 0, (MOD * gr, top), F=F, org=(min(U(a), U(c)), 0), lights=(gr, 1), bar=0 if lod == 0 else .08, color=(.3, .3, .28), lit=.95, blind=OPEN)
    if lod == 2: return
    if lod == 1: return
    for i, s in enumerate(S_):
        if low[i] > top - .12: continue
        u = U(s); ic.wbox(g, u - .05, u + .05, low[i] - .06, top, -.10, .17, LT, F=F, bevel=.004, skip='bdu'); ic.wbox(g, u - .012, u + .012, low[i], top, .169, .176, ('metal_dark', (.8, .8, .8)), F=F, bevel=0, skip='bdu'); v = -1 if rev else 1; q = sorted((u + v * .052, u + v * .082)); ic.wbox(g, *q, low[i] + .03, top - .03, .02, .06, ('enamel_panel', '#fff6e6'), F=F, bevel=0, skip='bdu')
        if i % 3 == 1: p = F.p((u + .08, (low[i] + top) / 2, .12)); b.lamp(*p, power=.3)
    for a, c, s0, s1 in zip(low[:-1], low[1:], S_[:-1], S_[1:]):
        if a > top - .05: continue
        Q = [F.p((U(s), min(top, foot(s)) + .035, .05)) for s in np.linspace(s0, s1, 4)]; g.tube(Q, .04, LT, n=4, square=True, caps=False)
    g.tube([F.p((U(0), top - .05, .05)), F.p((U(S_[-1]), top - .05, .05))], .05, LT, n=4, square=True, caps=False)


# ------------------------------------------------------------------ the dome
DC, DA, DB = (3.0, -4.5), 13.1, 6.0                            # south half: an ellipse on plan, fitted to the dome line on both glass walls
DG = (arr([0, .2, .285, .37, .44, .516, .6, .69, .79, .888, .96, 1.0, 1.06]), arr([1.08, 1.02, .933, .79, .667, .53, .385, .255, .145, .066, .02, .004, 0]))
def dome_z(x, y):
    r = math.hypot((x - DC[0]) / DA, min(0, y - DC[1]) / DB if y < DC[1] else 0); return floor_z(x) + 3.87 * float(np.interp(r, *DG))
WAVE = (arr([-14, -12.0, -10.76, -9.69, -8.59, -7.68, -6.75, -5.78, -5.0, -4.28, -2.97, -1.89, -1.06, .08, .95, 2.5]), arr([1.08, 1.12, 1.42, 1.87, 2.42, 2.90, 3.26, 3.42, 3.45, 3.42, 3.11, 2.50, 2.05, 1.45, 1.17, 1.08]))
FLANK = (arr([-15.5, -14.3, -13, -11.5, -10.35, -9.4, -8.4, -7.3, 3.2, 4.3, 5.3, 6.3, 7.6, 8.8, 10]), arr([1.05, 1.2, 1.75, 2.6, 3.3, 3.85, 4.35, 4.95, 4.95, 4.35, 3.8, 3.1, 2.1, 1.25, 1.05]))
def smooth_(T, x, w=.45): return float(np.mean([np.interp(x + d, *T) for d in (-w, -w / 2, 0, w / 2, w)]))
def north_z(x, y):
    """Shell between the north glass and the wave on the street."""
    a, c = ST_LINE(x, Y_NG), ST_LINE(x, Y_PL); t = clamp((y - a) / (c - a), 0, 1); t = t * t * (3 - 2 * t); return lerp(smooth_(FLANK, x), smooth_(WAVE, x), t)


def dome(b):
    g, lod = b.g, b.lod; C = ('concrete_precast', (.80, .72, .60)); PV = ('concrete_walk', (.97, .92, .85))
    yW, yE = lambda x: P_W[1] + math.tan(rad(AW)) * (x - P_W[0]), lambda x: P_E[1] + math.tan(rad(AE)) * (P_E[0] - x)
    n, m = [(72, 26), (22, 8), (10, 4)][lod]; X = np.linspace(-10.4, 16.4, n + 1); rows = []
    for j in range(m + 1):
        t = j / m; R = []
        for x in X: yb = DC[1] - DB * math.sqrt(max(0, 1 - ((x - DC[0]) / DA) ** 2)) - .06; yt = min(yW(x), yE(x)) + .22; y = yb + (yt - yb) * t ** 1.1 if yt > yb else yt; z = dome_z(x, y); R.append((x, y, min(SO + .15, z) + (.006 if j else -.03)))
        rows.append(R)
    g.skin(arr(rows), C, closed=False, w=.28)
    # street side: shell, wave-shaped edge, eyelid window, plinth
    X = np.linspace(-15.4, 9.8, [58, 18, 8][lod] + 1); m = [12, 4, 2][lod]; g.skin(arr([[(x, y, min(SO + .15, north_z(x, y))) for x in X for y in [ST_LINE(x, Y_NG) - .1 + (Y_PL - Y_NG + .1) * j / m]] for j in range(m + 1)]), C, closed=False, w=.3)
    F = Frame.wall((24.8, ST_LINE(24.8, Y_PL)), (-26.85, Y_PL)); U = lambda x: float(np.linalg.norm(arr((24.8, ST_LINE(24.8, Y_PL))) - arr((x, ST_LINE(x, Y_PL))))); zf = lambda x: min(b.ground(x, ST_LINE(x, Y_PL) + .5), .55) - .35
    top = [(x, smooth_(WAVE, x)) for x in np.linspace(-15.4, 4, [60, 18, 8][lod] + 1)]; O = Polygon([(U(24.8), zf(24)), (U(24.8), 1.08)] + [(U(x), z) for x, z in top[::-1]] + [(U(-26.85), 1.05), (U(-26.85), zf(-26))]); win = [(-10.96, .52), (-9.9, 1.06), (-9.03, 1.56), (-8.13, 2.02), (-7.2, 2.42), (-6.2, 2.75), (-5.2, 2.88), (-4.2, 2.8), (-3.2, 2.48), (-2.3, 2.05), (-1.3, 1.5), (-.3, .98), (.67, .52)]; W = ccw(arr([(U(x), z) for x, z in win])); g.plate(O.difference(Polygon(W)), -.42, 0, ('concrete_smooth', (.98, .90, .78)), F=F, bevel=.012 if lod == 0 else 0, w=.35)
    g.glass(W, -.2, (11.7, 2.5), F=F, org=(W[:, 0].min(), .5), lights=(9, 1), bar=.05, frame=.05, color=(.16, .17, .17), lit=1., blind=OPEN)
    ring = [(-26.85, Y_PL - .02), (-26.85, ST_LINE(-26.85, Y_NG) - .1), (-15.2, ST_LINE(-15.2, Y_NG) - .1), (-15.2, ST_LINE(-15.2, Y_PL) - .02)]; g.prism(ring, .9, 1.06, PV, sides=False, corner=0, bevel=0); b.walk(ring, 1.06); ring = [(9.6, ST_LINE(9.6, Y_PL) - .02), (9.6, ST_LINE(9.6, Y_NG) - .1), (24.8, ST_LINE(24.8, Y_NG) - .1), (24.8, ST_LINE(24.8, Y_PL) - .02)]; g.prism(ring, .9, 1.06, PV, sides=False, corner=0, bevel=0); b.walk(ring, 1.06)
    if lod == 2: return
    # paving of the plaza on its low wall towards Sibley
    ys = -17.3; Q = [(-26.6, ys), (6, ys), (6, -4.6), (-22.6, -11.75), (-22.6, 7.6), (-26.6, 7.2)]; g.prism(Q, .5, 1.03, PV, corner=0, sides=False, bevel=0); b.walk(Q, 1.03); P = [(6, ys, 1.03), (19.2, ys, floor_z(19.2)), (25.4, ys, floor_z(25)), (25.4, -3.9, floor_z(25)), (21.0, -3.9, floor_z(21)), (21.0, -11.1, floor_z(21)), (6, -5.4, 1.03)]; g.face(P, PV, n=(0, 0, 1)); b.walk([p[:2] for p in P], .95)
    c = ic.Cast(b, [('concrete_smooth', (1., .95, .88))], tone=.03, joints=(0,), seams=lambda a, v, sg, z0, z1: [-22 + 2.44 * i for i in range(18)] if a == 1 else None, tops=(1.03,)); c.add(-26.6, 19.2, ys - .22, ys, -.6, 1.035); c.add(-26.6, -26.38, ys, 7.2, .2, 1.035); c.build(); b.solid(rect(-26.6, ys - .22, 14, ys), -.6, 1.03)
    pods(b); rail(b, [(-26.3, ys - .08), (19.0, ys - .08)]); low = lambda p0, deg, n: [arr(p0) + arr([math.cos(rad(deg)), math.sin(rad(deg))]) * MOD * s + arr([0, -.75]) for s in (0, n)]
    for q in (low(P_W, AW, 9.2), low(P_E, 180 - AE, 5.6)): rail(b, q, .32, 1.29, .012)   # low bumper rail in front of the leaning glass


def rail(b, pts, h=.98, step=.82, r=.02):
    """Rail of flat bars, posts every 0.8 m."""
    g = b.g; M = ('aluminium', (.52, .49, .45)); p, q = arr(pts[0]), arr(pts[1]); L = np.linalg.norm(q - p); n = max(1, round(L / (step if b.lod == 0 else step * 3))); d = (q - p) / L; z = lambda x: floor_z(x)
    P = [(*(p + (q - p) * t), z((p + (q - p) * t)[0]) + h) for t in np.linspace(0, 1, 9)]; g.sweep([v[:2] for v in P], [(-.025, 0), (.025, 0), (.025, .035), (-.025, .035), (-.025, 0)], M, z=P[0][2], bevel=0) if abs(P[0][2] - P[-1][2]) < .01 else g.tube(P, .022, M, n=4, square=True)
    for t in np.linspace(0, 1, n + 1): v = p + (q - p) * t; g.box(v[0] - r, v[0] + r, v[1] - r, v[1] + r, z(v[0]) - .02, z(v[0]) + h, M, skip='du', bevel=0)


def pods(b):
    """Moulded seats that glow at night: three rows of half eggs standing square on the slope."""
    g = b.g; W = ('enamel_panel', '#f1efec'); q = b.cached('pod', lambda p: p.lathe([(.5 * math.cos(t), .5 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 11 if p.lod == 0 else 4)], W, seg_=30 if p.lod == 0 else 8, bevel=0, smooth=80))
    R1 = [(8.04 - 1.66 * i, -11.75 + .05 * i) for i in range(8)]; R2 = [(7.3 - 1.62 * i, -10.25 + .07 * i) for i in range(7)]; R3 = [(6.5 - 1.6 * i, -8.75 + .10 * i) for i in range(6)]
    for k, (x, y) in enumerate(R1 + R2 + R3):
        h = dome_z(x, y); e = .12; gx, gy = (dome_z(x + e, y) - dome_z(x - e, y)) / (2 * e), (dome_z(x, y + e) - dome_z(x, y - e)) / (2 * e); z = unit(arr([-gx, -gy, 1.])); f = Frame((x, y, h - .02), np.cross((0, 1, 0), z), np.cross(z, np.cross((0, 1, 0), z))); S = arr([1.0, 1.0, 1.02]); t = 1 + g.rng.uniform(-.03, .02)
        for c in q.op: g.op.append((f.o + (c[0] * S) @ f.A, unit(c[1] / S) @ f.A, c[2], c[3] * arr([t, t, t, 1]), *c[4:]))
        g.lathe([(.505, -.02), (.512, 0), (.500, .012)], ('metal_dark', (.7, .7, .7)), f, seg_=30 if b.lod == 0 else 8, bevel=0) if b.lod == 0 else None
        if k % 2 == 0: b.lamp(x, y, h + .35, power=.3)


# ------------------------------------------------------------------ stair tower
def tower(b):
    g, lod = b.g, b.lod; x0, x1, y0, y1, zt = -34.25, -26.9, 6.05, 9.4, 14.15; MS = ('metal_perforated', (.86, .86, .84)); LN = ('metal_panel_grey', (1., 1., .98)); z0 = min(b.ground(x0, y0), b.ground(x0, y1)) - .4; b.solid(rect(x0, y0, x1, y1), z0, zt); lv = [2.98, 5.45, 7.85, 10.45, 12.95]
    ic.ghost(b, rect(x0, y0, x1, y1), zt, z0, name='tower', part=True); T = Polygon(rect(x0, y0, x1, y1))
    for d, at, a, c, V in (('W', x0, y0, y1, [7.1, 8.3]), ('N', y1, x0, x1, [x0 + 1.24 * i for i in range(1, 6)]), ('S', y0, x0, x1, [x0 + 1.24 * i for i in range(1, 6)]), ('E', x1, y0, y1, [7.1, 8.3])):
        u0, u1 = ic.span(d, a, c); F = ic.side(d, at); lo = TP if d == 'E' else z0; g.plate(rect(u0, lo, u1, zt), -.05, 0, MS, F=F, bevel=0, sides=False, uv=(.3, .2), w=.2)
        if lod == 2: continue
        s = (lambda v: v) if d in 'ES' else (lambda v: -v); ln = lambda p, q, w=.05, z=.012: g.plate(np.concatenate([(p + unit(q - p) @ arr([[0, 1], [-1, 0]]) * k * w)[None] for p, q, k in ((arr(p), arr(q), .5), (arr(p), arr(q), -.5))] + [(q + unit(q - p) @ arr([[0, 1], [-1, 0]]) * k * w)[None] for p, q, k in ((arr(p), arr(q), -.5), (arr(p), arr(q), .5))]), 0, z, LN, F=F, bevel=0, sides=lod == 0)
        for v in V: ln((s(v), max(lo, z0)), (s(v), zt))
        for h in lv:
            if h > lo: ln((u0, h), (u1, h), .07)
        for u in (u0 + .04, u1 - .04): ln((u, lo), (u, zt), .08, .02)
        ln((u0, zt - .05), (u1, zt - .05), .1, .02)
        if d in 'WE' and lod == 0:   # bracing in the outer bays
            H = [z0 + .4] + lv + [zt - .1]
            for i, (p, q) in enumerate(zip(H[:-1], H[1:])):
                if p < lo: continue
                e = s(V[0]), s(V[1]); a_, c_ = min(e), max(e); ln((u0 + .06, q if i % 2 else p), (a_, p if i % 2 else q), .09, .010); ln((u1 - .06, q if i % 2 else p), (c_, p if i % 2 else q), .09, .010)
    g.prism(T, zt - .22, zt - .2, ('paint_smooth', '#d9dbd8'), sides=False, corner=0, bevel=0) if lod < 2 else g.prism(T, zt - .02, zt, ('paint_smooth', '#d9dbd8'), sides=False, corner=0, bevel=0)
    if lod == 2: return
    g.sweep(rect(x0, y0, x1, y1), [(0, 0), (.03, 0), (.03, .09), (-.12, .09), (-.12, -.25)], ALU, z=zt - .05, closed=True, bevel=0)
    F = ic.side('N', y1); ic.wbox(g, 32.5, 33.5, b.ground(-33, 9.8) - .1, 2.98, -.02, .022, ('metal_dark', (.8, .8, .82)), F=F, bevel=0, skip='b')
    for y in (7.1, 8.3):   # floodlights
        g.lathe([(0, 0), (.13, .02), (.15, .1), (.15, .42), (.12, .46), (0, .46)], ALU, Frame((x0 - .24, y, 12.95), (1, 0, .2), (0, 1, 0)), seg_=14 if lod == 0 else 6, bevel=0); g.tube([(x0, y, 13.3), (x0 - .24, y, 13.3)], .03, ALU, n=6); b.lamp(x0 - .3, y, 12.9, power=.8, warm=False)


# ------------------------------------------------------------------ west side: name wall, rail, cubes
def west(b):
    g, lod = b.g, b.lod
    if lod == 2: return
    CO = ('concrete_smooth', (1., .985, .95)); xw = -37.9; c = ic.Cast(b, [CO], tone=.03, seams=lambda a, v, sg, z0, z1: [4.6, 1.1, -2.4, -5.9, -9.4, -12.9] if a == 0 else None, tops=(.72,)); c.add(xw, xw + .3, -15.5, 8.2, -1.2, .72); c.add(xw, -34.6, 7.9, 8.2, -1.2, .72); c.build(); b.solid(rect(xw, -15.5, xw + .3, 8.2), -1, .72)
    if lod == 0: b.letters(ic.side('W', xw).at(-6.35, .42, .001), 'MILSTEIN HALL', h=.21, font='grotesk', mat=('metal_dark', (1., 1., 1.)), raised=.004, track=.13)
    # glass rail
    GR, RL = ('enamel_panel', '#7e9891'), ('aluminium', (.9, .9, .88))
    for p, q in (((xw + .15, 8.05), (xw + .15, -3.0)), ((xw + .15, -3.0), (-34.8, -3.0))):
        p, q = arr(p), arr(q); L = np.linalg.norm(q - p); n = max(1, round(L / 1.75)); F = Frame.wall(p, q)
        for i in range(n): ic.wbox(g, L * i / n + .012, L * (i + 1) / n - .012, .72, 1.84, -.008, .008, GR, F=F, bevel=0)
        ic.wbox(g, 0, L, 1.84, 1.90, -.03, .03, RL, F=F, bevel=.004)
    for i in range(8):
        y = -3.1 - 2.06 * i; x = -36.4; z = b.ground(x, y); g.box(x - .27, x + .27, y - .27, y + .27, z - .1, z + .55, ('granite_grey', (.95, .97, 1.)), bevel=.012, skip='d'); b.solid(rect(x - .27, y - .27, x + .27, y + .27), z, z + .55)
