"""Rockefeller Hall, 1906, Carrere and Hastings. Plain red brick with deep dark eaves, an H in plan facing East Avenue.

Counted and measured from photographs (kit_ext/sciences_photo.py), aerials and lidar. x east, y north, z above 259.74.
  Levels        bluestone basement to 2.65, stone course 2.65-3.15, first floor windows 4.0-6.4 under a stone band 6.4-6.95, second floor 7.75-11.3, third 12.65-14.6, eaves 15.25.
  West front    middle block y -15.4 to 19.2: single, five triples, single, 4.73 apart; under a triple a pair. Name under the middle triple.
                Wings project to x -21.6: single, triple, single. Low links between (x -11.4) hold the two doors, stone stairs up to them.
  North side    nine triples. East side of the middle as the west. South-east block of two floors with a shallow double-pitched roof and a ventilator.
  Triples       iron frame two floors high: narrow, wide, narrow lights, panel with crosses between the floors.
  Roof          slate at 35 degrees, last two metres flatter (22). Ridges 21.6 wings, 20.9 links, 22.0 middle. Ventilators on the middle ridge.
Guessed: east and south sides below the first floor, doors, stairs' exact run, windows of the south-east block's hidden sides."""
from kit import *
from kit_ext import sciences as sc
from kit import profiles as pf
from kit.openings import tone, glazed
from shapely.geometry import Polygon, LineString

INFO = dict(slug='rockefeller-hall', rotation=2.3, name='Rockefeller Hall', osm=[107384398], year=1906, old=True, corner='nw', eye='-62,62,-14,18,8,60', sun=[262, 36])
BRICK, STONE, BASE, SLATE, GREENR = ('brick_red_old', (1., .98, .92)), ('sandstone_buff_smooth', (1., .97, .86)), ('llenroc_ashlar', (.86, .84, .80)), ('slate_mixed', (1., .90, .90)), ('slate_grey', (.95, 1., .92))
WOOD, FRAME, IRON, PIPE = ('paint_smooth', '#2b1f19'), ('paint_smooth', '#cdc8ba'), ('paint_smooth', '#2a201b'), ('paint_smooth', '#8b9196')
F1, F2, F3 = (4.0, 6.4), (7.75, 11.3), (12.65, 14.6); WT, EZ, KZ, KN = 14.95, 15.25, 16.12, 2.0


class Triple(openings.Opening):
    """Iron window two floors high: three lights, a panel of crosses, three lights."""
    w, h, sw = 2.9, F3[1] - F2[0] + .02, .1
    def __init__(s): s.margin = .06; s.vary = True
    def cuts(s, lod): return [Cut(rect(-s.w / 2, 0, s.w / 2, s.h), .2, 0)]
    def drips(s): return [(sg * 1.45, .06, -.12, .8, 1.2) for sg in (-1, 1)]
    def draw(s, g, lod):
        a = s.w / 2; z = -.2 if lod < 2 else 0; p0, p1 = F2[1] - F2[0], F3[0] - F2[0] - .02; X = [(-a + .06, -a + .60), (-.62, .62), (a - .60, a - .06)]
        if lod == 2:
            for y0, y1 in ((0, p0), (p1, s.h)): g.glass(rect(-a, y0, a, y1), 0, (s.w, y1 - y0), org=(-a, y0), lights=(3, 2), bar=.12, frame=.1, color=rgb(IRON[1]))
            g.plate(rect(-a, p0, a, p1), -.05, 0, IRON, sides=False); return
        for y0, y1 in ((0, p0), (p1, s.h)):
            for i, (x0, x1) in enumerate(X): glazed(g, rect(x0, y0 + .04, x1, y1 - .03), z, 'sash', ((1, 2), (3, 2), (1, 2))[i] if y0 == 0 else ((1, 1), (3, 1), (1, 1))[i], .05, .022, FRAME)
        for x0, x1 in ((-a, -a + .06), (-a + .60, -.62), (.62, a - .60), (a - .06, a)): g.box(x0, x1, 0, s.h, z - .08, z + .09, IRON, skip='bdu', bevel=.012)
        g.box(-a, a, p0, p1, z - .06, z + .03, IRON, skip='b', bevel=0); g.box(-a, a, s.h - .06, s.h, z - .06, z + .07, IRON, skip='b', bevel=0)
        if lod: return
        for y0, y1, o in ((p0, p0 + .14, .15), (p1 - .12, p1, .13)): g.box(-a, a, y0, y1, z, z + o, IRON, skip='lrb', bevel=.012)
        for k in range(13): x = -a + (k + .5) * s.w / 13; g.box(x - .05, x + .05, p0 + .14, p0 + .2, z + .02, z + .11, IRON, skip='b', bevel=.004)
        yb, yt = p0 + .26, p1 - .18
        for x0, x1 in X + [(-a + .60, -.62), (.62, a - .60)]:
            w = x1 - x0; n = 3 if w > 1 else 1
            if w < .3: g.box(x0, x1, p0, p1, z, z + .1, IRON, skip='bud', bevel=.012); continue
            for i in range(n):
                c0, c1 = x0 + w * i / n, x0 + w * (i + 1) / n; R = poly(rect(c0, yb, c1, yt)); D = shapely.unary_union([LineString([(c0, yb), (c1, yt)]).buffer(.032), LineString([(c0, yt), (c1, yb)]).buffer(.032), R.difference(poly(rect(c0 + .04, yb + .04, c1 - .04, yt - .04)))]).intersection(R); g.plate(D, z + .02, z + .065, IRON, bevel=0)
        r = g.rng
        if r.random() < .3: i = int(r.integers(3)); x = (X[i][0] + X[i][1]) / 2; hw = .25 if i != 1 else .33; y = .06 if r.random() < .6 else p1 + .06; g.box(x - hw, x + hw, y, y + .42, z - .1, z + .34, ('paint_smooth', '#d8d3c6'), bevel=.015); g.box(x - hw + .04, x + hw - .04, y + .05, y + .37, z + .335, z + .345, ('metal_dark', (1, 1, 1)), bevel=0)


class Pair(openings.Opening):
    """Two sashes with a stone post between."""
    w, h = 2.4, F1[1] - F1[0]
    def __init__(s, h=None): s.margin = .05; s.vary = True; s.h = h or s.h
    def cuts(s, lod): return [Cut(rect(-s.w / 2, 0, s.w / 2, s.h), .16, 0)]
    def drips(s): return [(sg * 1.2, .06, -.12, .8, 1.2) for sg in (-1, 1)]
    def draw(s, g, lod):
        z = -.16 if lod < 2 else 0
        for sg in (-1, 1): glazed(g, rect(*sorted((sg * .1, sg * 1.2))[:1], 0, sorted((sg * .1, sg * 1.2))[1], s.h), z, 'sash', (2, 2), .05, .022, FRAME)
        if lod < 2: g.box(-.11, .11, 0, s.h, z - .05, z + .13, STONE, skip='bud', bevel=.012)


def one(w, h, l): return sash(w, h, lights=l, frame=FRAME, recess=.16, sill=False)


def fill(b, w, us, kinds, first=True, base=True, door_=()):
    """One bay per u: 1 = single windows, 3 = triple over a pair. Sills and lintels are laid here so that bands can stop at doors."""
    g = b.g; lod = b.lod; s1, s2, s3, sb, t, p = b.kinds; F = w.F
    for i, (u, k) in enumerate(zip(us, kinds)):
        W = 1.6 if k == 1 else 2.9; w.put(s2, u, F2[0]) if k == 1 else w.put(t, u, F2[0])
        if k == 1: w.put(s3, u, F3[0])
        if i not in door_ and first: w.put(s1 if k == 1 else p, u, F1[0])
        if i not in door_ and base and b.ground(*w.xy(u, .8)) < 1.4: w.put(sb, u, .98)
        if lod == 2: continue
        S = [(F2[0], W)] + ([(F3[0], 1.6)] if k == 1 else []) + ([(F1[0], 1.6 if k == 1 else 2.4)] if i not in door_ and first else [])
        for z, q in S: g.box(u - q / 2 - .12, u + q / 2 + .12, z - .19, z, -.15, .07, STONE, F=F, skip='b', bevel=.012, tint=tone(g, .04))
        if k == 1: g.box(u - 1.02, u + 1.02, F2[1], F2[1] + .45, -.12, .018, STONE, F=F, skip='b', bevel=.01, tint=tone(g, .04))


def build(b):
    lod = b.lod; g = b.g; b.style(wall=BRICK, trim=STONE, roof=SLATE, frame=FRAME, metal='lead', iron='iron_black', gutter=PIPE, door=('paint_smooth', '#3b2a20')); b.kinds = (one(1.6, 2.4, (3, 2)), one(1.6, 3.55, (3, 3)), one(1.6, 1.95, (3, 1)), one(1.62, 1.6, (2, 1)), Triple(), Pair())
    NW, SW = -21.6, -21.6; R = [(NW, 41.1), (NW, 25.0), (-11.4, 25.0), (-11.4, 19.2), (-13.4, 19.2), (-13.4, -15.4), (-11.4, -15.4), (-11.4, -21.6), (SW, -21.6), (SW, -37.6), (-12.7, -37.6), (-12.7, -40.6), (-5.3, -40.6), (-5.3, -37.6), (3.7, -37.6), (3.7, 25.0), (22.6, 25.0), (22.6, 41.1)]
    m = b.mass(R, top=WT, name='main'); at = m.at; low = b.mass(offset(m.R, .05), top=2.65, wall=BASE, name='base', rough=False); lowof = {id(w): low.walls[w.i] for w in m.walls}
    bays = lambda w, xs, ax: [abs(x - w.p0[ax]) for x in xs]
    def put(w, xs, ax, kinds, **k): fill(b, w, bays(w, xs, ax), kinds, **k)
    c = at(-13.4, 2); ys = [1.9 + 4.73 * k for k in range(3, -4, -1)]; put(c, ys, 1, [1, 3, 3, 3, 3, 3, 1])
    for y0, y1, yc in ((41.1, 25.0, 33.3), (-21.6, -37.6, -29.45)): w = at(NW, yc); put(w, [y0 - 3.05, y0 - 7.85, y0 - 12.55 if y0 > 0 else y0 - 12.65], 1, [1, 3, 1])
    put(at(0, 41.1), [.5 + 4.73 * k for k in range(4, -5, -1)], 0, [3] * 9); put(at(-17, 25.0), [-17.4], 0, [1]); put(at(-17, -21.6), [-17.4], 0, [1]); put(at(13, 25.0), [6.4, 11.1, 15.8, 20.2], 0, [1, 3, 3, 1]); put(at(22.6, 33), [28.0, 33.0, 38.0], 1, [1, 3, 1], base=False)
    e = at(3.7, 0); put(e, [-12.2, -7.5, -2.8, 1.9, 6.6, 11.4, 16.1, 20.9], 1, [1, 3, 3, 3, 3, 3, 3, 1]); put(at(-17, -37.6), [-18.9, -15.2], 0, [1, 1], base=False); put(at(-1, -37.6), [-2.6, 1.4], 0, [1, 1], base=False); put(at(-9, -40.6), [-9.0], 0, [3], base=False)
    # basement openings must also cut the stone skin
    for w in m.walls:
        q = lowof[id(w)]
        for op, u, v in list(w.ops):
            if op is b.kinds[3]: q.put(op, u + (q.L - w.L) / 2, v); w.ops.remove((op, u, v))
    if lod < 2:
        course = [(0, 0), (.09, 0), (.09, .36), (.06, .42), (-.05, .5)]; low.band(course, 2.65, mat=STONE); m.band('flat', F1[1], h=.55, out=.02, mat=STONE)
    else: low.band('flat', 2.65, h=.5, out=.09, mat=STONE, lod=2); m.band('flat', F1[1], h=.55, out=.02, mat=STONE, lod=2)
    entrances(b, m, low, lod); eaves(b, m, lod); block(b, lod); w = c; b.letters(w.F.at(19.2 - 1.9, 7.27, .0), 'ROCKEFELLER HALL', h=.21, mat=STONE, raised=.035, font='sans', track=.12); b.letters(w.F.at(19.2 - 1.9, 7.03, .0), 'PHYSICS AND ENGINEERING PHYSICS', h=.09, mat=STONE, raised=.02, font='sans', track=.1)


# ------------------------------------------------------------------ eaves and slates
def eaves(b, m, lod):
    g = b.g; ov = 1.65; E = offset(m.R, ov); I = offset(E, -KN); base = [(0, EZ), (-KN, KZ)]
    g.sweep(E, base, SLATE, closed=True, bevel=0, turn=16, w=.42, caps=False, smooth=10); r = m.roof('hip', 35.2, ring=I, overhang=0, z=KZ - .01, eave=None, mat=SLATE, cap='lead', rows=False); b.mainroof = r
    g.sweep(E, [(-.03, EZ - .30), (.0, EZ - .28), (.0, EZ - .02), (-.05, EZ + .012)] if lod == 0 else [(-.02, EZ - .3), (0, EZ - .3), (0, EZ)], WOOD, closed=True, turn=16); P = [(-ov - .04, WT - .12), (-.02, WT - .02)]; g.sweep(E, P[::1], WOOD, closed=True, bevel=0, turn=16, caps=False, w=.3)
    if lod < 2: g.sweep(E, pf.gutter(.13, .13) if lod == 0 else [(0, 0), (.13, .02), (.13, .13), (0, .13)], PIPE, z=EZ - .13, closed=True, turn=16)
    if lod == 0:   # rafters under the eaves, a moulding where they meet the wall
        g.sweep(m.R, [(0, 0), (.05, 0), (.05, .1), (.12, .2), (.12, .3), (0, .3)], WOOD, z=WT - .34, closed=True); q = b.cached(('raft',), lambda p: p.plate(ccw([(0, -.26), (.35, -.26), (1.15, -.13), (1.58, -.1), (1.58, .05), (0, -.02)]), -.06, .06, WOOD, F=Frame((0, 0, 0), (0, 0, 1), (0, 1, 0)), back=True, bevel=.008))
        for w in m.walls:
            n = max(1, int(round(w.L / .93)))
            for u in spread(n, w.L): g.merge(q, w.F.at(u, WT - .06, 0))
        for w in m.walls:   # snow guards in two rows
            if w.L < 5: continue
            for u in np.arange(.4, w.L, .55): p0 = w.xy(u, ov - 1.15); g.box(-.04, .04, -.012, .012, 0, .07, 'lead', F=Frame((*p0, EZ + 1.15 * (KZ - EZ) / KN)), bevel=0, skip='d')
    pipes(b, m, lod); T = [(-4.9, y) for y in (9.4, 1.9, -5.9)]
    for x, y in T: g.lathe([(.32, -.4), (.32, .35), (.5, .42), (.5, .62), (.2, .82), (0, .82)], ('paint_smooth', '#5e5f60'), Frame((x, y, 22.0)), seg_=[16, 8, 5][lod], bevel=0)
    for x, y, h in ((-2.2, 27.6, .9), (-1.3, 21.0, 1.2), (-2.0, -13.6, .8), (-.6, -20.6, 1.3), (-8.6, -21.5, .7)): sc.stack(b, x, y, r.z(x, y) - .2, .28, h, ('paint_smooth', '#c9cac7'), 'fan') if lod < 2 else None
    # square ventilator housing and brick stack over the south wing
    q = b.mass(rect(.9, -24.6, 4.1, -21.6), top=21.3, bottom=16, wall=BRICK, name='vent'); q.is_part = True; q.cornice('block', 21.3, h=.3, out=.12); q.roof('hip', 30, mat='copper_patina', overhang=.25, cap=None) if lod < 2 else q.cap(mat='copper_patina')
    for x in (-3.6, .1):
        for y in (13.6, 12.4, 8.0, 4.4, .6, -3.6, -8.0, -12.0): (b.lod == 0) and g.box(-.42, .42, -.3, .3, 0, .09, 'metal_dark', F=Frame((x, y, r.z(x, y)), (1, 0, -.705 if x > -4 else .705), (0, 1, 0)), skip='d') if x > -3 else None
    b.box(15.6, 17.7, 31.6, 33.5, 19.4, 19.95, ('metal_panel_grey', '#7d8183'), skip='d')


def pipes(b, m, lod):
    if lod == 2: return
    for x, y, u in ((-21.6, 33, .95), (-21.6, 33, 15.1), (-13.4, 2, .75), (-13.4, 2, 10.1), (-13.4, 2, 24.5), (-13.4, 2, 33.9), (-21.6, -29, .95), (-21.6, -29, 15.1), (0, 41.1, 1.2), (0, 41.1, 14.6), (0, 41.1, 29), (0, 41.1, 43), (3.7, 0, 20), (3.7, 0, 34.5), (3.7, 0, 48.6), (13, 25, 9.8), (-17, 25, 8.9), (-17, -21.6, 1.2)):
        w = m.at(x, y); u = min(max(u, .4), w.L - .4); g = b.g; z0 = b.ground(*w.xy(u, .4)); p = lambda v, o: (*w.xy(u, o), v); g.tube([p(EZ - .1, 1.6), p(EZ - .38, 1.5), p(EZ - 1.0, .16), p(EZ - 1.25, .13), p(3.3, .13), p(2.6, .2), p(z0 + .3, .2), p(z0 + .05, .34)] if lod == 0 else [p(EZ - .2, 1.55), p(EZ - 1.1, .14), p(z0, .16)], .055, PIPE, n=8 if lod == 0 else 4)
        if lod == 0: [g.box(-.085, .085, -.03, .03, -.02, .19, PIPE, F=w.F.at(u, v, 0), skip='d', bevel=.004) for v in np.arange(z0 + 1.4, EZ - 1.6, 2.3)]


# ------------------------------------------------------------------ the two doors
def entrances(b, m, low, lod):
    g = b.g; Z = 3.17
    for yc, s in ((22.0, 1), (-18.4, -1)):
        w = m.at(-11.4, yc); u = abs(yc - w.p0[1]); w.put(b.kinds[2], u, F3[0]); w.put(b.kinds[1], u, F2[0]); d = door(1.7, 3.0, leaves=2, style='glazed', rows=2, over=2.3, recess=.3, surround='architrave', sw=.3, key=0); w.put(d, u, Z)
        if lod < 2: g.box(u - 1.45, u + 1.45, Z + 3.32, Z + 3.72, -.05, .32, STONE, F=w.F, bevel=.02); [parts_console(g, w.F, u + q * 1.12, Z + 3.32) for q in (-1, 1)]; g.box(u - 1.02, u + 1.02, F2[1], F2[1] + .45, -.12, .018, STONE, F=w.F, skip='b', bevel=.01); g.box(u - .92, u + .92, F2[0] - .19, F2[0], -.15, .07, STONE, F=w.F, skip='b', bevel=.01)
        gz = b.ground(-19.5, yc); n = int(round((Z - gz) / .165)); run = .31; F = Frame((-13.6, yc, Z), (0, -1, 0), (1, 0, 0)); b.steps(F, 2.5, n, (Z - gz) / n, run, 'granite_grey', landing=2.2)
        for q in (-1, 1):   # rock-faced cheeks with a sloping stone coping
            y0 = yc + q * 1.5; x0, x1 = -13.6, -13.6 - n * run; S = Frame((0, y0, 0), (-1, 0, 0), (0, 0, 1)); T = arr([(11.45, Z + .62), (-x0, Z + .62), (-x1 - .2, gz + .75), (-x1 + .55, gz + .75)]); g.plate(ccw(np.concatenate([T, [(-x1 + .55, gz - .5), (11.45, gz - .5)]])), -.25, .25, BASE, F=S, back=True, bevel=.015); g.plate(ccw(np.concatenate([T + [[0, 0], [0, 0], [0, 0], [.06, 0]], (T + [[0, 0], [0, 0], [0, 0], [.06, 0]])[::-1] + [0, .16]])), -.31, .31, STONE, F=S, back=True, bevel=.02)
        if lod == 0: G = m.at(-13.4, 2).F if s > 0 else m.at(-13.4, 2).F; [wall_lamp(b, w.F.at(u + q * 1.75, 5.6, 0)) for q in (-1, 1)]


def parts_console(g, F, x, y): openings.console(g, 0, 0, .2, .5, .26, STONE) if 0 else g.plate(arr([(0, 0), (.27, 0), (.27, -.12), (.12, -.3), (.1, -.5), (0, -.5)]), -.11, .11, STONE, F=Frame(F.p((x, y, 0)), F.A[2], F.A[1]), back=True, bevel=.015)


def wall_lamp(b, F):
    g = b.g; g.box(-.06, .06, -.16, .16, 0, .03, 'iron_black', F=F, bevel=.006); g.tube([(0, -.05, .02), (0, .0, .22), (0, .12, .26)], .014, 'iron_black', F=F, n=6); G = F * Frame((0, .12, .26), (1, 0, 0), (0, 0, -1)); g.lathe([(.06, -.02), (.1, .02)], 'iron_black', G, seg_=6, bevel=0); g.lathe([(.085, .02), (.12, .3)], ('paint_smooth', '#efe6c8'), G, seg_=6, bevel=0, smooth=5); g.lathe([(.15, .3), (.13, .36), (.03, .44), (0, .48)], 'iron_black', G, seg_=6, bevel=0); b.lamp(*G.p((0, 0, .15)), .7)


# ------------------------------------------------------------------ south-east block
def block(b, lod):
    g = b.g; R = rect(3.6, -37.45, 26.2, -15.45); m = b.mass(R, top=12.35, name='library'); m['W'].off(); low = b.mass(offset(m.R, .05), top=2.65, wall=BASE, name='librarybase', rough=False); low['W'].off(); hi = sash(1.35, 1.95, lights=(3, 1), frame=FRAME, recess=.16, sill=False); s1, pr = b.kinds[0], b.kinds[5]
    for k, us, kd in (('N', [3.0, 7.4, 11.8, 16.2, 20.2], (1, 3, 3, 3, 1)), ('E', [2.4, 6.6, 11.0, 15.4, 19.6], (1, 3, 3, 3, 1)), ('S', [2.4, 6.6, 11.0, 15.4, 19.6], (1, 3, 3, 3, 1))):
        w = m[k]
        for u, t in zip(us, kd):
            gz = b.ground(*w.xy(u, .8)); w.put(s1 if t == 1 else pr, u, F1[0]) if gz < 3.2 else None; tr = [0] if t == 1 else [-.78, .78]; [w.put(hi, u + d, 9.15) for d in tr]
            if gz < .5: low[k].put(b.kinds[3], u + .05, .95)
            if lod < 2: q = (1.35 if t == 1 else 2.95) / 2 + .1; g.box(u - q, u + q, 8.97, 9.15, -.15, .06, STONE, F=w.F, skip='b', bevel=.01); q = (1.6 if t == 1 else 2.4) / 2 + .1; g.box(u - q, u + q, F1[0] - .18, F1[0], -.15, .06, STONE, F=w.F, skip='b', bevel=.01) if gz < 3.2 else None
    low.band([(0, 0), (.09, 0), (.09, .36), (.06, .42), (-.05, .5)] if lod == 0 else pf.flat(.5, .09), 2.65, mat=STONE, lod=2); m.band('flat', F1[1], h=.55, out=.02, mat=STONE, lod=2)
    E = [(4.9, -38.35), (27.1, -38.35), (27.1, -14.6), (4.9, -14.6)]; ez, cz, run = 12.66, 16.9, 7.3; ov = .9; g.sweep(E, [(0, ez), (-run, cz)], GREENR, closed=True, bevel=0, w=.42, caps=False); C = offset(arr(E), -run); mid = C.mean(0); [g.face([(*C[i], cz), (*C[(i + 1) % 4], cz), (*mid, 17.65)], ('lead', (.85, .95, .9)), n=(0, 0, 1), w=.4) for i in range(4)]
    g.sweep(E, [(-ov - .05, ez - .42), (-.02, ez - .32), (0, ez - .3), (0, ez)], WOOD, closed=True, bevel=0); g.sweep(E, pf.gutter(.13, .13) if lod == 0 else [(0, 0), (.13, .02), (.13, .13), (0, .13)], PIPE, z=ez - .13, closed=True) if lod < 2 else None
    if lod < 2: [g.tube([(*C[i], cz + .01), (*E[i], ez + .02)], .05, 'lead', n=6) for i in range(4)]; g.sweep(C, [(.12, -.05), (.12, .05), (0, .1), (-.12, .06)], 'lead', z=cz, closed=True)
    g.lathe([(.45, 17.2), (.45, 18.1), (.62, 18.15), (.62, 18.5), (.3, 18.85), (0, 18.9)], 'copper_patina', Frame((*mid, 0)), seg_=[20, 8, 5][lod], bevel=0, smooth=40)
    if lod == 0: [g.box(-.05, .05, -.09, .09, -.34, 0, WOOD, F=Frame.wall(R[i], R[(i + 1) % 4], 12.3).at(u, 0, 0) * Frame((0, 0, .42), (1, 0, 0), (0, 0, 1)), bevel=0) for i in (0, 1, 2) for u in np.arange(.5, 22, 1.0)]
