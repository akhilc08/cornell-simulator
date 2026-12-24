"""Sage Chapel, 1873 to 1875 (Charles Babcock). East apse 1898, north transept 1904, nave lengthened west in the 1940s, Memorial Antechapel 1883.
Orange-red brick, black brick courses, cream stone arches, slate at 56 degrees.

STUDY. Local metres (true rotation 2.45, dossier 2.01), z 0 = lawn at the middle of the church. L = lidar planes, P = cameras fitted to the photographs.
Ridges (L): nave y -3.17 z 14.70; south-west transept x .14, main transept x 10.37, both z 14.66; between them roofs falling south and north at 33.5 degrees.
Walls (L): west gable x -26.9; nave y -8.73 / 2.39; transepts x -5.3 / 15.73, south fronts y -13.47, north ends y 7.28 (short) and 17.44 (long). Eaves 6.12.
Apse: half octagon round (16.65, -3.17), 5.4 to its walls; its east side is a gabled bay (front x 22.2, apex 10.75) with a big four-light window.
NAVE SOUTH (P 11, 01, 02), from the west: buttresses at x -26.5, -24.12, -20.73, -17.33, -13.22, -6.14; two blank bays; lancets at -19.0 (red brick
  arch, new part) and -15.06 (cream arch); porch -11.4; three lancets -8.86, -7.96, -7.04; basement door in the first bay. The newer brick ends at -17.6.
WEST GABLE: wheel window 3.70 across, 12 spokes and 12 foils, centre z 7.87, four rings of brick; foiled roundel z 13.0; three basement windows.
SOUTH FRONTS, twice the same (P 04, 02, 03): rose 3.33 across, one eight-lobed light and eight quatrefoils, centre z 8.2, black ring; stone band z 12.2;
  roundel z 13.35; two lancets on each side of the porch, 2.45 and 3.75 from the axis; buttresses at the ends and between. Porch arch 1.94 wide. Blue doors;
  the east porch has Christ on gold in its arch. Transept west wall: two lancets.
EAST SIDE of the north transept (P 09, 02b): porch, lancets y 8.15 and 9.55, buttress 10.8, lancet 12.05, buttress 13.6, small hooded window 15.4, buttress.
ANTECHAPEL (P 05, 12, L): walls x -15.05 / -7.93, y 5.95 / 17.2, hipped roof with ridge y 9.05 .. 14.2 at 13.45, iron cresting; west front two gables with
  three-light windows at y 8.75 and 13.85, a statue in a spired niche between them. The lidar shows the same three peaks on the east side.
NO PHOTOGRAPH: both north gables (drawn like the south ones, no porch), nave north side (mirrored), antechapel north and east sides."""
from kit import *
from kit.core import *
from kit.core import seg
from kit import openings as op, profiles as pf
from kit.openings import UP, foil, light
from kit_ext import brick as bk, fine
import kit_ext.quad_south as qs
INFO = dict(slug='sage-chapel', name='Sage Chapel', osm=[5670295], year=1875, old=True, landmark=True, rotation=2.45, corner='sw')

BR, BN = ('brick_orange', '#e3d9e2'), ('brick_red_new', '#e0e6f2')      # the old church, and the smoother, browner nave extension
BLACK = ('brick_brown', '#8a94a6'); CREAM = ('limestone_smooth', '#fff7e2'); ST = ('sandstone_buff_smooth', '#e9ecf2'); WS = ('limestone_smooth', '#dcdad2'); WO = ('sandstone_buff_smooth', '#d3d6d2'); CP = ('sandstone_buff_smooth', '#cfd0cc'); ROCK = 'llenroc_rockface'
SL = ('slate_grey', '#c3c8d0'); GUT = 'copper_brown'; BLUE = ('paint_smooth', '#435a6e'); BLUE2 = ('paint_smooth', '#374b5d'); LEADW = ('metal_panel_light', '#b9bdc0')
T56 = math.tan(rad(56)); ZG = 6.12; XW, XE = .14, 10.37; YR = -3.17
OLD = [('c', .22, 10, CREAM), ('k', .06)]; NEW = [('b', .11, 22), ('b', .11, 26)]; PORCH = [('v', .25, 14, (CREAM, BR)), ('k', .055), ('b', .075, 44), ('k', .10)]


def arc(a, rise, n=8, x=0, y=0): return bk.arc(a, rise, n, x, y)


# ------------------------------------------------------------------ openings
class Lancet(Opening):
    """Narrow pointed light: brick reveal, dark frame, leaded glass, stone sill, coloured arch."""
    vary = True
    def __init__(s, w=.6, h=2.95, rise=None, rings=OLD, clip=(9, 9), sill=True, deep=.2): s.w, s.h, s.rise, s.spec, s.cl, s.sil, s.deep, s.margin = w, h, rise or w * 1.0, rings, clip, sill, deep, 0; s.over = sum(q[1] for q in rings)
    def ring(s, k): return opening_ring(s.w, s.h, 'pointed', s.rise, k)
    def cuts(s, lod): return [Cut(s.ring((8, 3, 2)[lod]), s.deep, .02, None)]
    def block(s, v, lo, hi):
        if hi <= v - .02 or lo >= v + s.h + s.over: return None, None
        r = s.w / 2 + (s.over if hi > v + s.h - s.rise + .02 else .0); return -min(r, s.cl[0]), min(r, s.cl[1])
    def drips(s): return [(-s.w / 2 - .05, .05, -.3, .8, 1.0), (s.w / 2 + .05, .05, -.3, .8, 1.1)] if s.sil else []
    def draw(s, g, lod):
        z = -s.deep if lod < 2 else 0; R = offset(s.ring((8, 3, 2)[lod]), -.02) if lod < 2 else s.ring(2); g.panes += 1; size = (s.w, s.h); org = (-s.w / 2, 0)
        g.glass(poly(R), z + (.012 if lod == 0 else 0), size, org=org, lights=(max(3, round(s.w / .13)), round(s.h / .15)), room=g.panes, bar=.009 if lod == 0 else .012, frame=.03, color=(.045, .045, .048), blind=0)
        if lod: 
            if lod == 1 and s.spec is not NEW: g.plate(poly(np.concatenate([arc(s.w / 2, s.rise, 3, 0, s.h - s.rise), offset(arc(s.w / 2, s.rise, 3, 0, s.h - s.rise), .22, closed=False)[::-1]])).intersection(shapely.box(-s.cl[0], 0, s.cl[1], 99)), 0, .015, CREAM, sides=False, bevel=0)
            return
        g.plate(poly(R).difference(poly(offset(R, -.035))), z - .03, z + .035, 'metal_dark', bevel=.004)
        for y in np.arange(.55, s.h - s.rise, .55): g.box(-s.w / 2 + .02, s.w / 2 - .02, y - .008, y + .008, z, z + .03, 'metal_dark', bevel=0, skip='lrd')
        bk.rings(g, s.w / 2, s.rise, s.spec, 0, s.h - s.rise, shapely.box(-s.cl[0] + .002, -9, s.cl[1] - .002, 99))
        if s.sil:
            g.plate(arr([(-s.w / 2 - .1, -.2), (s.w / 2 + .1, -.2), (s.w / 2 + .1, .12), (s.w / 2, .12), (s.w / 2, 0), (-s.w / 2, 0), (-s.w / 2, .12), (-s.w / 2 - .1, .12)]), -.1, .02, ST, bevel=.008, tint=bk.tn(g), w=.5)
            g.plate([(-.0, -.0), (s.deep, .05), (s.deep, -.1), (0, -.1)][::-1] if False else arr([(-.02, -.09), (s.deep, -.09), (s.deep, .05), (-.02, .0)]), -s.w / 2 + .003, s.w / 2 - .003, ST, F=Frame((0, 0, 0), (0, 0, -1), (0, 1, 0)), back=True, bevel=0, w=.55)


class Traced(op.Stone):
    """Stone window with its own list of lights (polygons)."""
    def __init__(s, w, h, rise, make, spec, mull=.09, leads=(.14, .16), trim=CREAM, head='pointed', recess=.2, **k):
        super().__init__(w, h, head, rise, mull=mull, leads=leads, trim=trim, surround=(), sill=None, recess=recess, splay=.05, plate_=.13, **k); s.make, s.spec = make, spec; s.over = sum(q[1] for q in spec); s.margin = 0
    def holes(s):
        if s.P is None: s.P = [Polygon(r[0]).simplify(.003) for q in s.make(s) for r in polys(q)]
        return s.P
    def block(s, v, lo, hi):
        if hi <= v or lo >= v + s.h + s.over: return None, None
        r = s.w / 2 + (s.over if hi > v + s.h - s.rise else 0); return -r, r
    def cuts(s, lod): return [Cut(s.ring(lod), s.recess, s.splay, None)]
    def draw(s, g, lod):
        s.fill(g, lod); s.around(g, lod)
    def around(s, g, lod):
        if lod < 2: bk.rings(g, s.w / 2, s.rise, s.spec, 0, s.h - s.rise, k=12)
    def fill(s, g, lod):
        if lod != 1: return super().fill(g, lod)
        R = offset(s.ring(1), -s.splay); z = -s.recess; g.panes += 1; g.glass(R, z - .06, (s.w, s.h), org=(-s.w / 2, 0), lights=(3, 5), room=g.panes, bar=0, color=(.05, .05, .05)); S = poly(R).buffer(.01).difference(shapely.unary_union([q.simplify(.03) for q in s.holes() if q.area > .02])); g.plate(S, z - .05, z, s.trim, sides=False, bevel=0)


class Wheel(Traced):
    """Rose window: stone frame, tracery, rings of brick round it. rings: (depth, bricks, material) from the inside."""
    def __init__(s, d, make, brick, **k): super().__init__(d, d, d / 2, make, [], head='circle', **k); s.brick = brick; s.over = sum(q[0] for q in brick)
    def ring(s, lod): return circle(0, s.h / 2, s.w / 2, (64, 20, 10)[lod])
    def block(s, v, lo, hi): return (None, None) if hi <= v - s.over or lo >= v + s.h + s.over else (-s.w / 2 - s.over, s.w / 2 + s.over)
    def around(s, g, lod):
        R = s.w / 2; c = (0, s.h / 2)
        if lod == 2: return
        if lod == 1:
            for d, n, m in s.brick: g.plate(Polygon(circle(*c, R + d, 24)).difference(Polygon(circle(*c, R, 20))), 0, .015, m, sides=False, bevel=0) if m is BLACK else None; R += d
            return
        g.sweep(circle(*c, R - .02, 72), arr([(.02, -.2), (-.02, -.12), (-.02, -.06), (.03, -.04), (.05, .0), (.045, .03), (.0, .035), (0, -.2)]), s.trim, closed=True, turn=40, smooth=50, bevel=0, w=.45)
        for d, n, m in s.brick:
            t = np.arange(n) * TAU / n + g.rng.random(); h = TAU / n / 2 * .9
            for a in t: k = R + .004, R + d - .004; e = g.rng.uniform(.003, .010); g.plate(arr([(k[0] * math.cos(a - h), k[0] * math.sin(a - h)), (k[1] * math.cos(a - h), k[1] * math.sin(a - h)), (k[1] * math.cos(a + h), k[1] * math.sin(a + h)), (k[0] * math.cos(a + h), k[0] * math.sin(a + h))]) + c, -.01, e, m, bevel=0, tint=1 - .22 * g.rng.random(), w=.35)
            R += d


def deepfoil(x, y, r, n, turn):
    """Foil with strong cusps between its lobes."""
    k = r * math.sin(math.pi / n) / (1 + math.sin(math.pi / n)) * 1.13; q = r - k; t = np.radians(turn) + np.arange(n) * TAU / n; return shapely.unary_union([Polygon(circle(x + q * math.cos(a), y + q * math.sin(a), k, 14)) for a in t] + [Polygon(circle(x, y, max(q * .93, .3 * r), 16))])


def wheel12(s):
    R = s.w / 2 - s.splay; H = [Polygon(circle(0, 0, .17, 20))]; n = 12
    for i in range(n):
        t = TAU * i / n; e = arr([math.cos(t), math.sin(t)]); f = arr([-e[1], e[0]]); p = lambda r, q: tuple(e * r + f * q)
        H.append(Polygon([p(.30, -.034), p(.30, .034), p(.78, .165), p(.90, .182), p(.985, .13), p(1.045, 0), p(.985, -.13), p(.90, -.182), p(.78, -.165)]).buffer(.012))
        q = 1.415; H.append(deepfoil(*(e * q), .345, 3, math.degrees(t) + 180)); t2 = t + TAU / n / 2; e2 = arr([math.cos(t2), math.sin(t2)]); H.append(Polygon(circle(*(e2 * 1.115), .07, 10))); H.append(Polygon([tuple(e2 * 1.70 + arr([-e2[1], e2[0]]) * .1), tuple(e2 * 1.58), tuple(e2 * 1.70 - arr([-e2[1], e2[0]]) * .1), tuple(e2 * 1.755)]).buffer(-.012))
    I = Polygon(circle(0, 0, R - .05, 64)); return [shapely.affinity.translate(q.intersection(I), 0, s.h / 2) for q in H]


def rose8(s):
    R = s.w / 2 - s.splay; H = [deepfoil(0, 0, .665, 8, 22.5)]
    for i in range(8):
        t = 90 + 45 * i; a = rad(t); H.append(deepfoil(1.14 * math.cos(a), 1.14 * math.sin(a), .395, 4, t)); a2 = rad(t + 22.5); e = arr([math.cos(a2), math.sin(a2)]); f = arr([-e[1], e[0]]); H.append(Polygon([tuple(e * 1.50 + f * .17), tuple(e * 1.33), tuple(e * 1.50 - f * .17), tuple(e * 1.565)]).buffer(-.012)); H.append(Polygon(circle(*(e * .80), .045, 10)))
    I = Polygon(circle(0, 0, R - .05, 64)); return [shapely.affinity.translate(q.intersection(I), 0, s.h / 2) for q in H]


def three(s):
    lw = .52; sp = s.h - s.rise; I = poly(offset(opening_ring(s.w, s.h, 'pointed', s.rise, 14), -.1)); H = [light(x, lw, .08, y, 'pointed', True) for x, y in ((-.605, sp - .42), (0, sp - .2), (.605, sp - .42))]; H += [foil(sg * .37, sp + .36, .31, 4, 90) for sg in (-1, 1)] + [foil(0, sp + .93, .215, 6, 90)]
    return [q.intersection(I) for q in H]


def four(s):
    lw = .66; sp = s.h - s.rise; I = poly(offset(opening_ring(s.w, s.h, 'pointed', s.rise, 16), -.11)); H = [light(x, lw, .08, sp - .3, 'pointed', True) for x in (-1.19, -.4, .4, 1.19)]
    def drop(x, y, r, a, k=1.):
        t = np.linspace(0, TAU, 25)[:-1]; P = np.stack([r * np.cos(t) * (1 - .42 * np.sin(t)), r * 1.55 * np.sin(t)], 1) * k; return shapely.affinity.translate(shapely.affinity.rotate(Polygon(P), a, origin=(0, 0)), x, y)
    H += [foil(sg * .8, sp + .55, .29, 4, 45) for sg in (-1, 1)] + [drop(sg * .33, sp + .62, .2, sg * 28) for sg in (-1, 1)] + [foil(0, sp + 1.3, .33, 4, 90)] + [drop(sg * .45, sp + 1.12, .12, sg * 50) for sg in (-1, 1)] + [drop(0, sp + .22, .11, 180)] + [drop(sg * 1.2, sp + .24, .1, sg * 30) for sg in (-1, 1)]
    return [q.intersection(I) for q in H]


class PorchArch(Opening):
    """Church door in two orders: coloured voussoirs, colonnettes in the nook, striped inner arch, blue doors, tympanum."""
    def __init__(s, a=.83, spring=2.27, rise=1.45, tymp='board', cols=True, spec=PORCH): s.a, s.spring, s.rise, s.tymp, s.cols, s.spec = a, spring, rise, tymp, cols, spec; s.w, s.h, s.margin = 2 * a, spring + rise, 0; s.over = sum(q[1] for q in spec)
    def cuts(s, lod): return [Cut(opening_ring(s.w, s.h, 'pointed', s.rise, (12, 4, 2)[lod]), .22 if lod < 2 else .01, 0, None, bottom=False)]
    def block(s, v, lo, hi):
        if hi <= v or lo >= v + s.h + s.over: return None, None
        r = s.a + (s.over if hi > v + s.spring + .02 else 0); return -r, r
    def draw(s, g, lod):
        sp = s.spring
        if lod == 2: g.plate(opening_ring(s.w, s.h, 'pointed', s.rise, 2), -.02, .02, BLUE, sides=False); return
        n = (12, 4)[lod]; a2 = s.a - .19; r2 = s.rise * (a2 + .04) / s.a; O = poly(opening_ring(s.w + .03, s.h + .02, 'pointed', s.rise, n)); I = poly(opening_ring(2 * a2, sp + r2, 'pointed', r2, n)); D = -.5
        g.plate(O.difference(I), D, -.215, BR, bevel=.004, tint=.92, w=.3); bk.rings(g, s.a, s.rise, s.spec, 0, sp, k=12)
        if lod == 0:
            for z0, z1 in ((-.5, -.2),): bk.vring(g, arc(a2 - .008, r2 - .01, 12, 0, sp), .16, 14, (('brick_buff', '#e8d59a'), BR), z0, z1 + .004, joint=.005)
            for sg in (-1, 1) if s.cols else ():
                p = UP.at(sg * (s.a - .1), .09, 0); g.box(-.13, .13, -.12, .12, -.3, .3, ST, F=p, bevel=.012, skip='d', w=.5); g.plate(arr([(-.13, .3), (.13, .3), (.1, .4), (-.1, .4)]), -.1, .1, ST, F=p * Frame((0, 0, 0), (1, 0, 0), (0, 0, 1)), back=True, bevel=.01); bk.colonnette(g, sp - .4, .058, p.at(0, 0, .4), cap=.2, base=.16, shaft=ST, stone=ST, block=.09, bw=.24, bd=.24)
        z = D + .06; f = .06; J = poly(opening_ring(2 * a2 - .002, sp + r2 - .002, 'pointed', r2, n)); K = poly(opening_ring(2 * (a2 - f), sp + r2 - f * 1.4, 'pointed', r2 - f, n)); g.plate(J.difference(K), D - .05, z + .05, BLUE2, bevel=.008); g.box(-a2, a2, sp - .06, sp + .03, D - .04, z + .06, BLUE2, bevel=.01, skip='lrd'); g.box(-a2, a2, -.05, .02, D - .04, -.02, ST, skip='lrd', bevel=.01, w=.5)
        for i, (x0, x1) in enumerate(((-a2 + f, -.003), (.003, a2 - f))): xdoor(g, x0, x1, .025, sp - .062, z, i)
        T = K.intersection(shapely.box(-9, sp + .03, 9, 9))
        if s.tymp == 'board':
            g.plate(T, D - .03, z - .02, BLUE, sides=False, bevel=0)
            if lod == 0: [g.box(x - .005, x + .005, sp + .03, sp + max(.05, r2 - f - 1.75 * abs(x)), z - .021, z - .014, BLUE2, bevel=0, skip='d') for x in np.arange(-a2 + .16, a2 - .1, .11)]
        else:
            g.plate(T, D - .03, z - .03, ('gold_leaf', '#ffcf5a'), sides=False, bevel=0, tint=.8); qs.half_figure(type('B', (), dict(g=g, lod=g.lod)), Frame((0, sp + .04, z - .03)), (r2 - f) * .9)
            if lod == 0:
                m = ('metal_panel_light', '#6d7a58'); P = op.resample(offset(arc(a2 - f, r2 - f, 12, 0, sp + .03), -.075, closed=False), 40)
                for i, p in enumerate(P): g.ball((*p, z), .035 + .012 * (i % 3 == 0), (m, ('metal_panel_light', '#b59a4c'), ('metal_panel_light', '#7f8f5e'))[i % 3], n=6, squash=.8); q = p + g.rng.uniform(-.03, .03, 2); g.ball((*q, z + .01), .03, m, n=5)
                c = (0, sp + .04 + (r2 - f) * .73, z - .02); g.lathe([(.0, .004), (.17, .004), (.18, .012), (.2, .012), (.2, .0)][::-1], ('gold_leaf', '#ffe08a'), F=Frame(c), seg_=24, bevel=0)


def xdoor(g, x0, x1, y0, y1, z, i):
    """Ledged door leaf: frame, vertical boards, an X brace below, brass pull."""
    if g.lod: g.plate(rect(x0, y0, x1, y1), z - .04, z, BLUE, sides=False, bevel=0); return
    s, h = .095, y1 - y0; m0, m1 = y0 + h * .4, y0 + h * .455; g.plate(rect(x0, y0, x1, y1), z - .05, z - .022, BLUE, bevel=.003, sides=True)
    O = Polygon(rect(x0, y0, x1, y1)); A = rect(x0 + s, m1, x1 - s, y1 - s); B = rect(x0 + s, y0 + .13, x1 - s, m0); g.plate(O.difference(Polygon(A)).difference(Polygon(B)), z - .03, z, BLUE, bevel=.006, w=.35)
    for x in np.arange(x0 + s + .1, x1 - s - .03, .105): g.box(x - .004, x + .004, m1, y1 - s, z - .024, z - .019, BLUE2, bevel=0, skip='d'); 
    X0, Y0, X1, Y1 = bbox(B); X = shapely.unary_union([shapely.LineString([(X0, Y0), (X1, Y1)]).buffer(.045, cap_style='flat'), shapely.LineString([(X0, Y1), (X1, Y0)]).buffer(.045, cap_style='flat')]).intersection(Polygon(B)); g.plate(X, z - .026, z - .004, BLUE, bevel=.005)
    k = 1 if i == 0 else -1; x = (x1 if i == 0 else x0) - k * .06; br = ('metal_panel_light', '#8d7a4e'); g.box(x - .032, x + .032, y0 + h * .37, y0 + h * .55, z, z + .004, br, bevel=.001, skip='d'); g.tube([(x, y0 + h * .385, z + .004), (x, y0 + h * .39, z + .05), (x, y0 + h * .45, z + .05), (x, y0 + h * .455, z + .004)], .011, br, n=7)
    for y in (y0 + .22, y0 + h * .52, y1 - .2): xx = x0 + .004 if i == 0 else x1 - .004; g.tube([(xx, y - .055, z + .004), (xx, y + .055, z + .004)], .009, 'metal_dark', n=6)
    g.box(x0 + .02, x1 - .02, y0 + .004, y0 + .1, z, z + .002, ('metal_panel_light', '#77736a'), bevel=0, skip='d', w=.6) if i else None


# ------------------------------------------------------------------ masonry
def gab(w, c, zr, t, drop=.05): L = w.L; w.top = [(0, zr - c * t - drop), (c, zr - drop), (L, zr - (L - c) * t - drop)]


def rake(b, w, c, zr, t, foot, out=.07, back=-.40, h=.155, stone=1.15, mat=CP, apex=True, kneel=.36, blocks=()):
    """Gable coping in single stones, apex stone, corbelled feet, and the stones that tooth into the brick. foot: u of both ends."""
    g = b.g; F = w.F; lod = b.lod
    for sg, ua in ((-1, foot[0]), (1, foot[1])):
        A, B = arr([ua, zr - abs(ua - c) * t]), arr([c, zr]); L = float(np.hypot(*(B - A))); d = (B - A) / L; n = arr([-d[1], d[0]]) * (1 if sg < 0 else -1); k = max(1, round(L / stone)) if lod == 0 else 1
        q = lambda s0, s1, a, e: ccw(arr([A + d * s0 + n * a, A + d * s1 + n * a, A + d * s1 + n * e, A + d * s0 + n * e]))
        for i in range(k):
            s0, s1 = L * i / k + (.003 if i else 0), L * (i + 1) / k - .003; tn = 1 - .13 * g.rng.random(); j = g.rng.uniform(-.004, .004)
            if lod: g.plate(q(s0, s1, -.04, h), back, out, mat, F=F, back=lod == 1, bevel=0, w=.6); continue
            g.plate(q(s0, s1, -.06, h * .42), back, out * .45 + j, mat, F=F, bevel=.01, tint=tn, w=.5); g.plate(q(s0, s1, h * .4, h), back - .03, out + j, mat, F=F, back=True, bevel=.018, tint=tn * .97, w=.75)
        if lod == 0:
            u0 = ua if sg < 0 else ua - .42
            if kneel:
                z = A[1] + .02
                for i, (ww, hh) in enumerate(((.42, .26), (.33, .2), (.22, .16)) if kneel > .3 else ((.3, .2),)): a = (ua + (.0 + .06 * i) if sg < 0 else ua - ww - .06 * i); g.box(a, a + ww, z - hh, z, back + .02, out * .6 - .012 * i, mat, F=F, bevel=.03 if i else .012, tint=1 - .1 * g.rng.random(), w=.55); z -= hh
            for z in blocks: u = c + sg * (zr - z) / t; a = (u - .02, u + .46) if sg < 0 else (u - .46, u + .02); g.plate(arr([(a[0] + (.17 if sg < 0 else 0), z), (a[1] - (.17 if sg > 0 else 0), z), (a[1], z - .26), (a[0], z - .26)][::-1]), -.02, .012, ST, F=F, bevel=.006, tint=1 - .1 * g.rng.random())
    if apex and lod < 2:
        g.plate(arr([(c - .2, zr - .16), (c + .2, zr - .16), (c + .13, zr + h + .16), (c - .13, zr + h + .16)]), back - .03, out + .02, mat, F=F, back=True, bevel=.02 if lod == 0 else 0, w=.7)
        if lod == 0: g.box(c - .15, c + .15, zr + h + .155, zr + h + .2, back - .05, out + .035, mat, F=F, bevel=.012, tint=.8, w=.8)


def butt(b, w, u, wd=.65, st=((2.3, .67, 3.19), (4.11, .40, 5.25)), mat=BR, plinth=.45, cap=None, courses=(3, 4)):
    """Two-stage buttress. st: (top of the brick, depth, where its stone slope ends), from the ground up."""
    cap = cap or (WS if mat is BN else WO); g = b.g; P = w.plan(u, 0, 0); G = P * Frame((0, 0, 0), (0, -1, 0), (0, 0, 1)); lod = b.lod; d0 = st[0][1]; lo = min(b.ground(*w.xy(u + s, d0 + .1)) for s in (-wd / 2, wd / 2)) - .55; x = wd / 2; b.solid([w.xy(u - x, 0), w.xy(u - x, d0), w.xy(u + x, d0), w.xy(u + x, 0)], lo, st[0][0])
    if lod == 2:
        O = [(0, lo)] + [p for i, (z, d, e) in enumerate(st) for p in ((d, lo if i == 0 else st[i - 1][2]), (d, z))] + [(0, st[-1][2])]; g.plate(arr(O), -x, x, mat, F=G, back=True); return
    for i, (z, d, e) in enumerate(st):
        zl = lo if i == 0 else st[i - 1][0] + .1; d1 = st[i + 1][1] if i + 1 < len(st) else 0.; g.box(-x, x, -d, .0, zl, z, mat, F=P, bevel=.012, skip='bdu', tint=1 - .06 * g.rng.random(), w=.35)
        n = courses[i] if lod == 0 else 1; g.plate(arr([(0, z), (d - .04, z), (max(d1 - .04, .0), e), (0, e)]), -x + .004, x - .004, mat, F=G, back=True, bevel=0)
        for j in range(n):
            t0, t1 = j / n, (j + 1) / n; za, zb = lerp(z, e, t0), lerp(z, e, t1); da, db = lerp(d + .06, d1, t0), lerp(d + .06, d1, t1); inn = max(0., db - g.rng.choice([.16, .3])) if lod == 0 else 0; g.plate(arr([(inn, za + .003), (da + (.012 if j else 0), za + .003), (db, zb), (inn, zb)]), -x - .012, x + .012, cap, F=G, back=True, bevel=.01 if lod == 0 else 0, tint=1 - .16 * g.rng.random(), w=.75)
    if plinth is not None and lod == 0: g.box(-x - .09, x + .09, -d0 - .1, 0, lo, plinth, ROCK, F=P, bevel=.02, skip='bdu'); g.plate(arr([(0, plinth), (d0 + .12, plinth), (d0 + .12, plinth + .05), (d0 - .0, plinth + .17), (0, plinth + .17)]), -x - .11, x + .11, ST, F=G, back=True, bevel=.012, w=.6)


def corbels(b, w, top, h, pitch, out, a, c):
    """Stepped brick corbels: three courses, each wider and further out than the one below, under a level course."""
    g = b.g; m = w.m.mat; tt = w.m.tint; mm = (m, tuple(tt)) if tt is not None else m
    if b.lod: g.box(a, c, top - h * .55, top, 0, out * .8, mm, F=w.F, skip='bu', bevel=0, tint=.8); return
    def unit_(p):
        q = h * .72 / 3
        for i, (k, d) in enumerate(((.2, .4), (.42, .7), (.66, 1.))): p.box(-pitch * k / 2, pitch * k / 2, i * q, (i + 1) * q + .001, -.03, out * d, mm, bevel=.004, skip='d', tint=1 - .16 * p.rng.random())
    g.box(a, c, top - h * .28, top, -.03, out, mm, F=w.F, bevel=.005, skip='bd', uv=(w.u0, 0)); n = max(1, round((c - a) / pitch)); k = (c - a) / n
    for i in range(n): g.merge(b.cached(('corbel', h, pitch, out, str(mm)), unit_, 4), w.F.at(a + (i + .5) * k, top - h, 0))


def corb(b, w, a, c, under=True):
    """Two tables of stepped brick corbels with a band between them."""
    if b.lod == 2: return
    corbels(b, w, 6.0, .34, .47, .17, a, c)
    if b.lod: return
    b.g.box(a, c, 5.505, 5.72, -.03, .066, w.m.mat, F=w.F, bevel=.004, skip='bu', uv=(w.u0, 0), tint=w.m.tint)


def low_corb(b, w, a, c):
    if b.lod == 0 and c - a > .5: corbels(b, w, 5.5, .28, .46, .075, a, c)


def courses_(b, w, a=None, c=None, hi=True):
    """Black brick: two single courses at the springing of the windows, three together at their sills."""
    if b.lod: return
    if hi: bk.line(w, 3.98, .0677, BLACK, .006, a=a, b=c); bk.line(w, 4.18, .0677, BLACK, .006, a=a, b=c)
    bk.line(w, 2.03, .203, BLACK, .006, a=a, b=c)


def sillband(b, w, a, c):
    if b.lod == 0:
        n = max(1, round((c - a) / 1.1)); g = b.g; H = Frame((0, 0, 0), (0, 0, 1), (0, 1, 0))
        for i in range(n): g.plate(arr([(-.03, 1.44), (.09, 1.44), (.09, 1.55), (-.03, 1.78)]), a + (c - a) * i / n + .002, a + (c - a) * (i + 1) / n - .002, ST, F=w.F * Frame((0, 0, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0)).turn(0) if False else w.F * Frame((0, 0, 0), (0, 0, 1), (0, 1, 0)) * Frame((0, 0, 0)), back=True, bevel=.006, tint=1 - .1 * g.rng.random(), w=.6) if False else g.sweep([(a + (c - a) * i / n + .002, 0), (a + (c - a) * (i + 1) / n - .002, 0)], arr([(-.03, 1.44), (.09, 1.44), (.09, 1.55), (-.03, 1.78)]), ST, F=w.plan(0, 0, 0), bevel=.006, tint=1 - .1 * g.rng.random(), w=.6)
    elif b.lod == 1: b.g.box(a, c, 1.44, 1.7, 0, .06, ST, F=w.F, skip='dlr')


# ------------------------------------------------------------------ porches
def porch(b, face, c, front, back, W=3.5, ze=2.95, zr=5.62, a=.83, sp=2.5, rise=1.45, floor=.27, tymp='board', name='porch', steps=0, slit=True, lamp=True):
    """Small gabled porch. face: 'S' or 'E'; c: axis; front, back: its front plane and the wall behind."""
    h = W / 2; R = rect(c - h, front, c + h, back) if face == 'S' else rect(back, c - h, front, c + h); m = b.mass(R, ze, wall=BR, v0=0, name=name); i = 0 if face == 'S' else 1; w = m.walls[i]; m.walls[(i + 2) % 4].off(); t = (zr - ze) / h; g = b.g
    r = m.roof('gable', math.degrees(math.atan(t)), ring=R, gables=[i, i + 2], overhang=.16, verge=0, z=ze, eave=None, mat=SL); gab(w, h, zr, t); w.put(PorchArch(a, sp - floor, rise, tymp), h, floor); sides = [m.walls[(i + 1) % 4], m.walls[(i + 3) % 4]]
    rake(b, w, h, zr, t, (-.17, W + .17), h=.13, out=.06, stone=.95, kneel=.2)
    if b.lod < 2:
        m.band([(-.02, -.14), (.03, -.14), (.05, -.09), (.05, -.05), (.085, -.03), (.085, .0), (-.02, .02)], sp + .005, mat=ST, sides=[w, *sides]); m.band([(-.02, -1.6), (.1, -1.6), (.1, -.1), (-.02, -.1)], floor + .3, mat=ROCK, sides=[w, *sides], lod=0); m.band([(-.02, -.1), (.12, -.1), (.12, -.05), (.0, .08), (-.02, .08)], floor + .3, mat=ST, sides=[w, *sides], lod=1)
    if b.lod == 0:
        for q in (w, *sides):
            for z in (floor + .62, floor + 1.3, floor + 1.42): bk.line(q, z, .0677, BLACK, .006)
        [bk.line(w, z, .0677, BLACK, .006, a=h - (zr - z) / t + .2, b=h + (zr - z) / t - .2) for z in (sp + rise + .44, sp + rise + .575)]
        for u in (0, W - .36): g.plate(rect(u, sp + .1, u + .36, sp + .42), -.02, .013, CREAM, F=w.F, bevel=.006); g.plate(rect(u + (.0 if u else .1), sp + .42, u + (.26 if u else .36), sp + .68), -.02, .013, CREAM, F=w.F, bevel=.006)
        for q in sides:
            n = q.xy(q.L / 2, 0)
            if slit and q.L > 1.6: q.put(slit_(), q.L / 2 + (.2 if q is sides[0] else -.2), floor + 1.0)
        for q in sides: fine.gutter(b, [q.xy(.1 if q is sides[0] else 0, .17), q.xy(q.L if q is sides[0] else q.L - .1, .17)], ze - .17, mat=GUT)
    if lamp and b.lod == 0: fine.lamp(w, h, sp + rise + .5, 'globe', 1.35)
    if steps: qs.stoop(b, w, h, floor + .0, 2 * a + 1.1, steps, .16, .34, .5, 'bluestone_smooth', wrap=.12)
    else: g.box(-a - .3, a + .3, -.5, .015, .0, .42, 'bluestone_smooth', F=w.F.at(h, floor, 0), bevel=.012, skip='d', w=.5)
    b.walk([w.xy(h - a, -.45), w.xy(h - a, .45), w.xy(h + a, .45), w.xy(h + a, -.45)], floor)
    return m


def slit_(): return Window(.2, .95, kind='plate', recess=.2, fw=.0, sill=ST, sill_h=.2, sill_out=.02)


# ------------------------------------------------------------------ roofs
def lucarne(b, x, y, side, z, w=1.3, h=1.22, tan=T56, slate=SL):
    """Triangular louvred dormer. (x, y): middle of its front, z: roof there."""
    g = b.g; n = {'S': (0, -1), 'N': (0, 1), 'E': (1, 0), 'W': (-1, 0)}[side]; r = (-n[1], n[0]); F = Frame((x, y, z - .03), (*r, 0), (0, 0, 1)); o = .1; k = h / tan + .05; wood = ('paint_smooth', '#8f979b'); hw = w / 2
    for sg in (-1, 1):
        A, B, C = arr([sg * hw * 1.08, -.03, o]), arr([0, h + .06, o]), arr([0, h + .06, -k]); N = unit(np.cross(B - A, C - A)); N = N if N[0] * sg > 0 else -N; L = np.hypot(hw, h); T = arr([(0, 0), (0, L), (k + o, L)]); g.add([A, B, C], N, T + g.rng.uniform(0, 3, 2), [(0, 1, 2)], slate, .95, .4, F)
        if b.lod == 0:
            D = arr([sg * hw, -.03, 0]); d = unit(arr([-sg * hw, h, 0])); q = arr([sg * d[1], sg * -d[0], 0]) * (1 if sg > 0 else 1); P = arr([(sg * hw * 1.08, -.05), (0, h + .05), (0, h - .14), (sg * (hw * 1.08 - .13), -.05)]); g.plate(ccw(P), .03, o + .015, wood, F=F, bevel=.005)
    if b.lod == 2: g.face([(-hw, 0, .0), (hw, 0, 0), (0, h, 0)], 'metal_dark', F=F); return
    g.face([(-hw, -.03, -.04), (hw, -.03, -.04), (0, h, -.04)], ('metal_dark', '#6f7274'), F=F)
    if b.lod == 0:
        for i in range(5): y0 = .1 + .19 * i; hh = hw * (1 - y0 / h) - .06; hh > .06 and g.box(-hh, hh, -.012, .012, -.07, .07, wood, F=F.at(0, y0 + .04, .0).turn(38, 'x'), bevel=.003)
        g.box(-hw, hw, -.06, .02, -.02, .05, wood, F=F, bevel=.004)


def big_roofs(b, nw, ne, wt, et, ap):
    k = dict(eave=None, mat=SL, verge=0); o = lambda zr, hw: (zr - hw * T56 - ZG) / T56
    r1 = nw.roof('gable', 56, ring=rect(-26.9, -8.73, XE, 2.39), gables=[1, 3], overhang=o(14.70, 5.56), z=14.70 - 5.56 * T56, **k); gab(nw.walls[3], 5.56, 14.70, T56)
    for m, x, hw, y1 in ((wt, XW, 5.44, 7.28), (et, XE, 5.36, 17.44)):
        m.roof('gable', 56, ring=rect(x - hw, -13.47, x + hw, y1), gables=[0, 2], overhang=o(14.66, hw), z=14.66 - hw * T56, **k)
        for w in (m.walls[0], m.walls[2]): gab(w, abs(x - w.p0[0]), 14.66, T56)
    d = b.mass(rect(4, -4, 6, -2), 7, 6, wall=BR, name='void'); [w.off() for w in d.walls]; t = math.tan(rad(33.5))
    d.roof('shed', 33.5, ring=rect(XW, -13.47, XE, YR), up=2, overhang=0, z=14.66 - (YR + 13.47) * t, **k); d.roof('shed', 33.5, ring=rect(XW, YR, XE, 7.28), up=0, overhang=0, z=14.66 - (7.28 - YR) * t, **k)
    ap.roof('hip', 56, ring=APSE, gables=[5], overhang=o(14.66, 5.4), z=14.66 - 5.4 * T56, **k)
    return r1


APSE = arr([(XE, -8.57), (18.887, -8.57), (22.05, -5.407), (22.05, -.933), (18.887, 2.23), (XE, 2.23)])


# ------------------------------------------------------------------ the sides
def nave(b, nw, ne):
    g = b.g
    for side in 'SN':
        wn, wo = nw[side], ne[side]; X = (lambda x: x + 26.9) if side == 'S' else (lambda x: -17.6 - x); Xo = (lambda x: x + 17.6) if side == 'S' else (lambda x: wo.p0[0] - x)
        for x in (-24.12, -20.73): butt(b, wn, X(x), mat=BN, plinth=None)
        for x in (-17.27, -13.22, -6.14): butt(b, wo, Xo(x)) if not (side == 'N' and x == -13.22) else None
        wn.put(Lancet(.62, 3.0, .62, NEW), X(-19.0), 2.0); wo.put(Lancet(.6, 2.92, .6), Xo(-15.06), 2.04)
        for i, x in enumerate((-8.86, -7.96, -7.04)): wo.put(Lancet(.5, 2.88, .52, clip=((9, .455), (.445, .455), (.465, 9))[i] if side == 'S' else ((.455, 9), (.455, .445), (9, .465))[i]), Xo(x), 2.04)
        s = lambda f, a, c: sorted((f(a), f(c)))
        corb(b, wn, *s(X, -26.5, -17.6)); corb(b, wo, *s(Xo, -17.6, -5.3))
        for a, c in ((-26.1, -24.45), (-23.8, -21.06), (-20.4, -17.6)): low_corb(b, wn, *s(X, a, c))
        for a, c in ((-16.95, -13.55), (-12.9, -6.47)): low_corb(b, wo, *s(Xo, a, c)); 
        for a, c in ((-16.9, -13.6), (-9.6, -6.5)): courses_(b, wo, *s(Xo, a, c)); sillband(b, wo, *s(Xo, a, c))
        sillband(b, wn, *s(X, -19.6, -18.4))
    # corner buttresses at the west end, facing south, north and west
    butt(b, nw['S'], .42, mat=BN, plinth=None); butt(b, nw['N'], nw['N'].L - .42, mat=BN, plinth=None); w = nw['W']; butt(b, w, .42, mat=BN, plinth=None); butt(b, w, w.L - .42, mat=BN, plinth=None)
    # west gable: u runs from north to south
    u = 2.39 + 3.17; w.put(Wheel(3.7, wheel12, [(.11, 108, BN), (.11, 116, BN), (.11, 122, BN), (.11, 128, BN), (.07, 130, BN)], recess=.24), u, 7.87 - 1.85); roundel(b, w, u, 13.0, .44, BN)
    rake(b, w, u, 14.70, T56, (-.27, w.L + .27), blocks=(8.5, 10.8, 12.9))
    for k in (-2.26, 0, 2.26): w.put(Window(.8, 1.42, kind='fixed', lights=(1, 2), recess=.24, frame=('paint_smooth', '#e8e8e4'), sill=None), u + k, -1.46)
    if b.lod == 0:
        n = 8
        for i in range(n): a, c = .82 + (w.L - 1.64) * i / n, .82 + (w.L - 1.64) * (i + 1) / n; g.box(a + .003, c - .003, .03, .33, -.05, .02 + g.rng.uniform(0, .004), ST, F=w.F, bevel=.008, skip='d', tint=1 - .12 * g.rng.random(), w=.5)
    elif b.lod == 1: g.box(.8, w.L - .8, .03, .33, 0, .02, ST, F=w.F, skip='d')
    # basement door under a stone lintel
    w = nw['S']; x = 26.9 - 24.93; z = b.ground(*w.xy(x, .7)); d = clamp(.03 - z, 1.95, 2.15); w.put(fine.door(.86, d, style='panel', leaf_mat=('paint_smooth', '#6b7378'), over=None, recess=.3), x, .03 - d)
    if b.lod == 0: g.box(x - .6, x + .6, .03, .29, -.1, .1, ST, F=w.F, bevel=.012, w=.6); fine.lamp(w, x + .85, .55, 'globe', 1.0); g.box(x + 3.1, x + 3.55, .03, .24, -.05, .03, ST, F=w.F, bevel=.01)
    if b.lod == 0:   # iron rails round the way down
        ir = 'iron_black'; p = lambda u_, o: arr([*w.xy(u_, o), b.ground(*w.xy(u_, o))])
        for P in ([p(x + 1.0, 1.0), p(x + 1.0, 2.6)], [p(x + 3.6, .9), p(x + 5.2, .95), p(x + 6.6, 1.3)]): fine.handrail(b, P, h=.95, mat=ir, step=1.3)


def roundel(b, w, u, z, r, brick, stone=True):
    g = b.g
    if b.lod == 2: return
    F = w.F.at(u, z, 0); S = Polygon(circle(0, 0, r * .74, 28 if b.lod == 0 else 10)); H = foil(0, 0, r * .5, 4 if brick is not None else 3, 45 if brick is not None else 90); g.plate(S.difference(H) if b.lod == 0 else S, -.0, .012, ST, F=F, bevel=.01); g.plate(H.buffer(.005), 0, .004, ('metal_dark', '#4a4a4a'), F=F, sides=False, bevel=0) if b.lod == 0 else None
    if b.lod: g.plate(Polygon(circle(0, 0, r, 12)).difference(S), 0, .012, CREAM, F=F, sides=False, bevel=0); return
    n = 26
    for i in range(n): t0, t1 = TAU * (i + .04) / n, TAU * (i + .96) / n; a, c = r * .76, r * 1.02; g.plate(arr([(a * math.cos(t0), a * math.sin(t0)), (c * math.cos(t0), c * math.sin(t0)), (c * math.cos(t1), c * math.sin(t1)), (a * math.cos(t1), a * math.sin(t1))]), -.01, .018 + g.rng.uniform(0, .004), CREAM, F=F, bevel=.004, tint=1 - .12 * g.rng.random())
    if brick is BN: [g.plate(arr([(r * 1.05 * math.cos(t), r * 1.05 * math.sin(t)), (r * 1.3 * math.cos(t), r * 1.3 * math.sin(t)), (r * 1.3 * math.cos(t + .1), r * 1.3 * math.sin(t + .1)), (r * 1.05 * math.cos(t + .1), r * 1.05 * math.sin(t + .1))]), -.01, .008, brick, F=F, bevel=0, tint=1 - .2 * g.rng.random()) for t in np.arange(0, TAU - .05, .115)]


def front(b, w, c, zr=14.66, south=True, ends=(.33, None), foot=None):
    """One transept gable: rose, stone band, roundel, two lancets on each side."""
    g = b.g; w.put(Wheel(3.33, rose8, [(.115, 100, BR), (.115, 106, BR), (.09, 112, BLACK)]), c, 8.2 - 1.665); roundel(b, w, c, 13.35, .6, BR)
    for k in (-3.75, -2.45, 2.45, 3.75): inner = abs(k) < 3; l = (.65 if k in (-2.45, 3.75) else 9); r = (.65 if k in (-3.75, 2.45) else 9); w.put(Lancet(.58, 2.86, .62, clip=(l, r)), c + k, 2.26)
    if b.lod < 2:
        hh = (zr - 12.2) / T56 - .12
        if b.lod == 0:
            n = 5; [g.box(c - hh + 2 * hh * i / n + .002, c - hh + 2 * hh * (i + 1) / n - .002, 12.06, 12.34, -.04, .015 + g.rng.uniform(0, .004), CREAM, F=w.F, bevel=.006, skip='d', tint=1 - .1 * g.rng.random()) for i in range(n)]; g.box(c - hh, c + hh, 11.99, 12.06, -.02, .008, BLACK, F=w.F, bevel=.002, skip='dlr'); g.box(c - hh, c + hh, 12.34, 12.41, -.02, .008, BLACK, F=w.F, bevel=.002, skip='dlr')
        else: g.box(c - hh, c + hh, 12.06, 12.34, 0, .015, CREAM, F=w.F, skip='dlr')
    rake(b, w, c, zr, T56, foot, blocks=(9.35, 7.9))


def transepts(b, wt, et):
    g = b.g; ws, es = wt.walls[0], et.walls[0]; Xw, Xe = XW - ws.p0[0], XE - es.p0[0]
    front(b, ws, Xw, foot=(-.3, 5.15 + 5.3)); front(b, es, Xe, foot=(.12, es.L + .38))
    for w, c in ((ws, Xw), (es, Xe)):
        a, e = (.75, 10.3) if w is ws else (.35, w.L - .75); courses_(b, w, a, e); sillband(b, w, c - 4.4, c - 1.75); sillband(b, w, c + 1.75, c + 4.4)
    butt(b, ws, .36, wd=.72); butt(b, es, es.L - .36, wd=.72); butt(b, ws, 10.5, wd=.95)
    # west wall of the south-west transept, east wall of the main one
    w = wt['W']; Y = lambda y: 7.28 - y; [w.put(Lancet(.55, 2.6, .56, clip=q), Y(y), 2.3) for y, q in ((-11.68, (.75, 9)), (-10.22, (9, .75)))]; butt(b, w, Y(-13.11), wd=.72); corb(b, w, Y(-8.73), Y(-12.7)); low_corb(b, w, Y(-9.0), Y(-12.7)); courses_(b, w, Y(-8.8), Y(-12.7)); sillband(b, w, Y(-9.4), Y(-12.5))
    corb(b, w, .3, Y(2.39)); [w.put(Lancet(.55, 2.6, .56), Y(y), 2.3) for y in (4.8,)]
    w = et['E']; Y = lambda y: y + 13.47; butt(b, w, Y(-13.11), wd=.72); corb(b, w, .5, Y(-8.57)); low_corb(b, w, .8, Y(-8.6))
    for y in (10.8, 13.6, 17.05): butt(b, w, Y(y), wd=.62)
    [w.put(Lancet(.6, 2.86, .62, clip=q), Y(y), 2.28) for y, q in ((8.15, (9, .7)), (9.55, (.7, 9)), (12.05, (9, 9)))]; corb(b, w, Y(2.23), Y(16.9)); [low_corb(b, w, Y(a), Y(c)) for a, c in ((7.1, 10.4), (11.2, 13.2), (14.0, 16.6))]; [(courses_(b, w, Y(a), Y(c)), sillband(b, w, Y(a) + .15, Y(c) - .15)) for a, c in ((7.0, 10.45), (11.15, 13.25))]
    w.put(Lancet(.74, 2.0, .74, [('c', .2, 10, CREAM)]), Y(15.35), 2.32); [w.put(Window(.75, .62, kind='fixed', lights=(2, 1), recess=.2, frame=('paint_smooth', '#dfe2de'), sill=None, surround=('lintel',), trim=ST), Y(y), .55) for y in (9.55, 12.05)]
    w = et['W']; Y = lambda y: 17.44 - y; [butt(b, w, Y(y), wd=.62) for y in (17.05, 13.6, 10.8)]; [w.put(Lancet(.6, 2.86, .62), Y(y), 2.28) for y in (15.3, 12.2, 9.2)]; corb(b, w, .4, Y(7.4)); courses_(b, w, .7, Y(7.4))
    # north gables: no photograph, the composition of the south fronts without porches
    w = et.walls[2]; front(b, w, w.p0[0] - XE, foot=(-.38, w.L + .3)); courses_(b, w, .7, w.L - .7); butt(b, w, .36, wd=.72); butt(b, w, w.L - .36, wd=.72); w = wt.walls[2]; front(b, w, w.p0[0] - XW, foot=(.1, w.L + .3)); courses_(b, w, .4, w.L - .7); butt(b, w, w.L - .36, wd=.72)
    # where the roof between the gables ends: a lead box and a square pipe
    if b.lod < 2:
        F = ws.F.at(5.22 + 5.3, 0, 0); g.box(-.46, .46, 7.0, 7.5, -.3, .26, LEADW, F=F, bevel=.02, skip='', w=.6); g.plate(arr([(-.46, 7.5), (.46, 7.5), (.3, 7.86), (-.3, 7.86)]), -.3, .2, ST, F=F, bevel=.02, w=.7)
        if b.lod == 0: g.box(-.52, .52, 7.44, 7.53, -.3, .31, LEADW, F=F, bevel=.012); fine.downpipe(ws, 5.22 + 5.3, 7.02, 5.2, kind='square', r=.07, mat=GUT, hopper=False, foot='ground', out=.03)


def apse(b, ap):
    g = b.g; bay = b.mass(rect(19.3, -5.45, 22.2, -.89), 6.62, wall=BR, v0=0, name='east bay'); bay.walls[3].off(); t = (10.75 - 6.62) / 2.28; r = bay.roof('gable', math.degrees(math.atan(t)), ring=rect(19.0, -5.45, 22.2, -.89), gables=[1, 3], overhang=.12, verge=0, z=6.62, eave=None, mat=SL); w = bay.walls[1]; gab(w, 2.28, 10.75, t); c = 2.28
    w.put(Traced(3.3, 5.1, 2.02, four, [('v', .36, 18, (CREAM, BR)), ('k', .1)], mull=.12, recess=.3, trim=CREAM), c, 3.55); roundel(b, w, c, 9.8, .36, None); rake(b, w, c, 10.75, t, (-.2, w.L + .2), h=.17, stone=1.0)
    SC = [(-.02, -.2), (.03, -.2), (.1, -.13), (.1, -.05), (-.02, .16)]
    for m in (ap, bay): m.band(SC, 2.9, mat=ST, sides=[q for q in m.walls if q.on and q.p0[0] > 16 or q.p1[0] > 21.5]) if b.lod < 2 else None
    if b.lod < 2: g.box(c - 1.8, c + 1.8, 3.2, 3.56, -.1, .1, ST, F=w.F, bevel=.012, skip='d', w=.6)
    if b.lod == 0:
        qs.fitted(b, w.F.at(c, 2.36, 0), 'SAGE CHAPEL', .38, 2.75, ('paint_smooth', '#e9e9e4'), .035, 'sans')
        for sg in (-1, 1):   # nook shafts beside the bay
            q = w.plan(c + sg * 2.44, 0, 0); bk.colonnette(g, 3.1, .075, q.at(0, .1, 3.0), cap=.26, base=.2, shaft=ST, stone=ST, bw=.34, bd=.3)
    for i in (1, 3):   # two square lights with a shaft between them
        q = ap.walls[i]; c2 = q.L / 2; [q.put(Window(.62, 1.88, kind='plate', recess=.2, fw=.03, frame='metal_dark', sill=None, lights=(4, 11)), c2 + k, 3.55) for k in (-.55, .55)]
        if b.lod < 2: g.box(c2 - 1.05, c2 + 1.05, 5.43, 5.72, -.05, .02, CREAM, F=q.F, bevel=.01, skip='d'); g.box(c2 - 1.0, c2 + 1.0, 3.28, 3.55, -.1, .035, ST, F=q.F, bevel=.012, skip='d', w=.6)
        if b.lod == 0: g.box(c2 - .22, c2 + .22, 3.55, 5.43, -.2, .006, CREAM, F=q.F, bevel=.006, skip='d'); bk.colonnette(g, 1.84, .07, q.plan(c2, 0, 0).at(0, -.07, 3.58), cap=.24, base=.2, shaft=ST, stone=ST, bw=.3, bd=.26)
        corb(b, q, .05, q.L - .05)
    for i in (0, 4): q = ap.walls[i]; u = q.L - (18.887 - 17.5) if i == 0 else 18.887 - 17.5; q.put(Window(.62, 1.88, kind='plate', recess=.2, fw=.03, frame='metal_dark', sill=None, lights=(4, 11)), u, 3.55); corb(b, q, *( (q.L - 3.1, q.L - .05) if i == 0 else (.05, 3.1))); b.lod == 0 and (g.box(u - .5, u + .5, 5.43, 5.72, -.05, .02, CREAM, F=q.F, bevel=.01, skip='d'), g.box(u - .45, u + .45, 3.28, 3.55, -.1, .035, ST, F=q.F, bevel=.012, skip='d'))


def base(b):
    """Rock-faced plinth round the old church."""
    if b.lod == 2: return
    P = [(-17.6, -8.73), (-5.3, -8.73), (-5.3, -13.47), (15.73, -13.47), (15.73, -8.57), (18.887, -8.57), (22.0, -5.45), (22.2, -5.45), (22.2, -.89), (22.0, -.89), (18.887, 2.23), (15.73, 2.23), (15.73, 17.44), (5.01, 17.44), (5.01, 7.28), (-5.3, 7.28), (-5.3, 2.39), (-17.6, 2.39)]
    b.sweep(P, [(-.02, -1.4), (.12, -1.4), (.12, .42), (-.02, .42)], ROCK, bevel=.01, turn=20, w=.6); b.sweep(P, [(-.02, .42), (.14, .42), (.14, .47), (.0, .6), (-.02, .6)], ST, bevel=.006, turn=20, w=.6)


def antechapel(b):
    g = b.g; x0, x1, y0, y1 = -15.05, -7.93, 5.95, 17.2; m = b.mass(rect(x0, y0, x1, y1), 6.72, wall=BR, v0=0, name='antechapel'); hw = (x1 - x0) / 2; xm = (x0 + x1) / 2; tw = (13.45 - 6.72) / hw; tn_ = (13.45 - 6.72) / 3.05
    r = m.roof('hip', dict(W=math.degrees(math.atan(tw)), E=math.degrees(math.atan(tw)), N=math.degrees(math.atan(tn_)), S=math.degrees(math.atan(tn_))), overhang=.09, eave=None, mat=SL, cap=LEADW); b.lod == 0 and fine.snow_guards(b, r, kind='loop', rows=4, step=.95, start=.7, gap=.85, mat='metal_dark')
    ST2 = [(-.02, -.28), (.03, -.28), (.1, -.2), (.1, -.1), (-.02, .1)]
    if b.lod < 2: m.band(ST2, 2.62, mat=ST); m.band([(-.02, -1.2), (.16, -1.2), (.16, 0), (-.02, 0)], .33, mat=ROCK, lod=0); m.band([(-.02, 0), (.18, 0), (.18, .1), (.06, .26), (-.02, .26)], .33, mat=ST); m.band([(-.02, -.14), (.05, -.14), (.08, -.06), (.08, 0), (-.02, 0)], 6.5, mat=ST, lod=0)
    if b.lod == 0: [bk.line(m[s], z, .0677, BLACK, .006) for s in 'WENS' for z in (6.28, 6.05)]
    o = .1; [fine.gutter(b, P, 6.62, kind='box', mat=LEADW) for P in ([(x0 - o, 15.65), (x0 - o, y1 + o)][::-1], [(x0 - o, 12.05), (x0 - o, 10.55)], [(x0 - o, 6.95), (x0 - o, y0 - o), (x1 + o, y0 - o), (x1 + o, 6.95)], [(x1 + o, 10.55), (x1 + o, 12.05)], [(x1 + o, 15.65), (x1 + o, y1 + o), (x0 - o, y1 + o)])] if b.lod == 0 else None
    for q in (m['W'], m['E']):
        for yc in (8.75, 13.85): q.hole(rect(-1.0, 2.8, 1.0, 6.62), .6, BR, (y1 - yc) if q is m['W'] else (yc - y0), 0)
    for sx, xf, side in ((-1, x0, 'W'), (1, x1, 'E')):
        for yc in (8.75, 13.85):
            R = rect(xf - .2, yc - 1.75, xf + 2.6, yc + 1.75) if sx < 0 else rect(xf - 2.6, yc - 1.75, xf + .2, yc + 1.75); q = b.mass(R, 6.12, wall=BR, v0=0, name='gable'); i = 3 if sx < 0 else 1; w = q.walls[i]; q.walls[(i + 2) % 4].off(); t = (9.05 - 6.12) / 1.75
            q.roof('gable', math.degrees(math.atan(t)), ring=R, gables=[i, (i + 2) % 4], overhang=.05, verge=0, z=6.12, eave=None, mat=SL, cap=LEADW); gab(w, 1.75, 9.05, t); w.put(Traced(1.9, 3.62, 1.5, three, [('v', .36, 18, (CREAM, BR)), ('k', .09)], mull=.085, recess=.24), 1.75, 2.95); roundel(b, w, 1.75, 7.82, .42, None, True); rake(b, w, 1.75, 9.05, t, (-.12, 3.62), h=.14, stone=.9, kneel=0, apex=False)
            if b.lod < 2: q.band(ST2, 2.62, mat=ST, sides=[w]); g.box(.55, 2.95, 2.72, 2.97, -.1, .09, ST, F=w.F, bevel=.012, skip='d', w=.6)
            if b.lod == 0:
                b.finial('fleur', Frame((*w.xy(1.75, -.1), 9.1), (*w.d, 0), (*(-w.n), 0)).at(0, 0, .02), ST); [g.ball((*w.xy(u, .1), 6.0), .12, ST, n=8) for u in (-.05, 3.55)]
        niche(b, m[side], 11.42 if side == 'E' else 11.42, side)
        w = m[side]; Y = (lambda y: y1 - y) if side == 'W' else (lambda y: y - y0)
        if b.lod == 0:
            for y in (16.12, 12.28, 10.62): fine.downpipe(w, Y(y), 6.5, kind='square', r=.05, mat=LEADW, foot='ground', out=.13)
    S2 = ((2.3, 1.0, 2.62), (4.75, .62, 6.05))
    for w, u in ((m['W'], .38), (m['W'], m['W'].L - .38), (m['E'], .38), (m['E'], m['E'].L - .38), (m['N'], .38), (m['N'], m['N'].L - .38), (m['S'], .38), (m['S'], m['S'].L - .38)): butt(b, w, u, .74, S2, plinth=.38, courses=(1, 5), cap=ST)
    w = m['N']; w.put(Traced(1.9, 3.62, 1.5, three, [('v', .36, 18, (CREAM, BR)), ('k', .09)], mull=.085, recess=.24), w.L / 2, 2.75)
    lucarne(b, -13.02, 11.6, 'W', 13.45 - (xm + 13.02) * tw, 1.25, 1.1, tw); lucarne(b, -9.96, 11.6, 'E', 13.45 - (-9.96 - xm) * tw, 1.25, 1.1, tw)
    # iron cresting between two leaded finials
    if b.lod < 2:
        g.box(xm - .07, xm + .07, y0 + 3.0, y1 - 3.0, 13.42, 13.56, LEADW, bevel=.02); crest(b, xm, y0 + 3.35, y1 - 3.35, 13.55)
        for y in (y0 + 3.05, y1 - 3.05): g.lathe([(.26, 13.2), (.2, 13.5), (.1, 13.75), (.055, 14.0), (.05, 14.05)], LEADW, F=WORLD.at(xm, y, 0), seg_=12 if b.lod == 0 else 5, bevel=0, smooth=50); cross(g, WORLD.at(xm, y, 14.0), .95)
    # low link to the nave
    k = b.mass(rect(-13.05, 2.3, -9.05, 6.0), 3.1, wall=BR, v0=0, name='link'); k.walls[0].off(); k.walls[2].off(); k.roof('gable', math.degrees(math.atan((5.72 - 3.1) / 2)), gables=[0, 2], overhang=.16, verge=0, eave=None, mat=SL)
    for s in 'WE': k[s].put(Lancet(.45, 1.7, .5), k[s].L / 2, 1.1)


def crest(b, x, y0, y1, z):
    """Iron cresting: two rails, crossed bars, a fleur-de-lis on every post."""
    g = b.g; m = ('paint_smooth', '#3e4a5e'); n = round((y1 - y0) / .4); s = (y1 - y0) / n; F = Frame((x, y0, z), (0, 1, 0), (0, 0, 1))
    [g.box(0, y1 - y0, v - .012, v + .012, -.012, .012, m, F=F, bevel=0) for v in (.05, .34)]
    def fleur(p):
        p.box(-.011, .011, 0, .5, -.011, .011, m, bevel=0); p.plate(arr([(-.018, .44), (.018, .44), (.028, .54), (0, .68), (-.028, .54)]), -.01, .01, m, back=True, bevel=0); p.box(-.045, .045, .44, .465, -.014, .014, m, bevel=0)
        for q in (-1, 1): p.plate(ccw(arr([(q * .01, .46), (q * .05, .5), (q * .105, .5), (q * .12, .55), (q * .08, .59), (q * .06, .56), (q * .035, .54)])), -.009, .009, m, back=True, bevel=0)
    def lattice(p): [p.tube([(a, .05, 0), (c, .34, 0)], .008, m, square=True, caps=False) for a, c in ((0, s / 2), (s / 2, 0), (s / 2, s), (s, s / 2))]; p.box(s / 2 - .007, s / 2 + .007, 0, .42, -.007, .007, m, bevel=0)
    for i in range(n + 1): g.merge(b.cached('fleur', fleur), F.at(i * s, 0, 0)); (b.lod == 0 and i < n) and g.merge(b.cached('lattice', lattice), F.at(i * s, 0, 0))


def cross(g, F, h):
    m = 'iron_black'
    if g.lod: g.box(-.025, .025, -.025, .025, 0, h, m, F=F, skip='d'); g.box(-.02, .02, -h * .22, h * .22, h * .62, h * .68, m, F=F); return
    g.tube([(0, 0, 0), (0, 0, h)], .022, m, F, n=6); g.tube([(0, -h * .24, h * .66), (0, h * .24, h * .66)], .02, m, F, n=6)
    for p in ((0, 0, h), (0, -h * .26, h * .66), (0, h * .26, h * .66)): g.ball(p, .045, m, F, n=6)
    for s in (-1, 1): g.tube([(0, s * .03, h * .3), (0, s * .14, h * .36), (0, s * .1, h * .46), (0, s * .03, h * .42)], .012, m, F, n=5)
    g.lathe([(.05, h * .1), (.05, h * .14)], m, F, seg_=8, bevel=0)


def niche(b, w, y, side):
    """Pier, statue under a gabled canopy on two shafts, stone spire."""
    g = b.g; u = 17.2 - y if side == 'W' else y - 5.95; P = w.plan(u, 0, 0); d = .62; h = .52
    if b.lod == 2: g.box(-h, h, -d, 0, -.5, 8.1, BR, F=P, skip='bd'); g.skin([rect(-h, -d, h, .4) @ arr([[1, 0], [0, 1]]) if 0 else np.c_[rect(-h, -d, h, .4), np.full(4, 8.1)], np.c_[rect(-.05, -.2, .05, -.1), np.full(4, 10.6)]], ST, P); return
    g.box(-h, h, -d, 0, -1, 5.05, BR, F=P, bevel=.012, skip='bd'); g.box(-h - .06, h + .06, -d - .07, 0, -1, .42, ROCK, F=P, bevel=.02, skip='bdu')
    for z0, z1, o in ((.42, .62, .07), (2.35, 2.62, .06), (3.95, 4.12, .03), (4.3, 4.42, .03), (5.05, 5.32, .1)): g.box(-h - o, h + o, -d - o, 0, z0, z1, ST, F=P, bevel=.015, skip='b' if z0 > 5 else 'b', w=.6)
    c = P.at(0, -.32, 5.32); qs.saint(b, c.at(0, .0, .22), 1.82, ('paint_smooth', '#dedbd0')); g.box(-.3, .3, -.27, .27, 0, .13, WS, F=c, bevel=.01)
    if b.lod == 0:
        for sg in (-1, 1): bk.colonnette(g, 1.95, .06, P.at(sg * .4, -d + .12, 5.32), cap=.24, base=.16, shaft=('granite_grey', '#c98f7e'), stone=ST, bw=.28, bd=.26)
        W = arr([(-h, 7.27), (-.3, 7.27), *(arc(.3, .5, 8, 0, 7.27)[::-1]), (.3, 7.27), (h, 7.27), (h, 8.0), (-h, 8.0)]); G = P * Frame((0, 0, 0), (1, 0, 0), (0, 0, 1)); g.plate(tidy(W, colinear=0), d - .16, d, ('sandstone_buff_smooth', '#f3e6bb'), F=G, back=True, bevel=.012)
        for sg in (-1, 1): g.box(sg * h - .08, sg * h + .08, -d, .2, 7.27, 8.0, ST, F=P, bevel=.012); g.plate(foil(sg * .39, 7.8, .07, 3), d, d + .012, ST, F=G, bevel=.004)
        for x in np.linspace(-h, h, 9): g.ball((x, -d - .06, 8.07), .035, ST, P, n=6)
    g.box(-h - .02, h + .02, -d - .02, .45, 7.95, 8.1, ST, F=P, bevel=.015); g.box(-h - .12, h + .12, -d - .12, .5, 8.1, 8.24, ST, F=P, bevel=.02, w=.7)
    R = [np.c_[rect(-h - .02, -d - .02, h + .02, .46), np.full(4, 8.24)], np.c_[rect(-.07, -.17, .07, -.03), np.full(4, 10.45)]]
    for i in range(4): a, e = R[0][i], R[0][(i + 1) % 4]; c_, f = R[1][(i + 1) % 4], R[1][i]; g.face([a, e, c_, f], ST, F=P, w=.7)
    if b.lod == 0: b.finial('fleur', P.at(0, -.1, 10.4), ST)


def gutters(b, *_):
    if b.lod == 2: return
    V = offset(APSE, (14.66 - 5.4 * T56 - ZG) / T56); w, e = XW - 5.44 - .32, XE + 5.36 + .40; ys, yn = -8.96, 2.62
    for P in ([(-26.6, ys), (w, ys), (w, -13.2)], [(w, 7.0), (w, yn), (-26.6, yn)], [(e, -13.2), (e, V[1][1]), V[1], V[2] + [-.0, 0]], [V[3], V[4], (e, V[4][1]), (e, 17.2)], [(XE - 5.36 - .4, 17.2), (XE - 5.36 - .4, 7.5)]): fine.gutter(b, P, ZG + .03, mat=GUT) if b.lod == 0 else b.sweep(P, [(-.02, -.12), (.13, -.12), (.13, .02), (-.02, .02)], GUT, z=ZG)


def court(b):
    """The paved court in front of the south porches: brick squares between stone strips, low brick walls, the notice board."""
    g = b.g; x0, x1, y0, y1 = -1.6, 12.4, -24.0, -16.9; Z = lambda x, y: max(b.ground(x + dx, y + dy) for dx in (-.4, 0, .4) for dy in (-.4, 0, .4)) + .015
    if b.lod == 2: return
    n, m = 7, 4; xs, ys = np.linspace(x0, x1, n + 1), np.linspace(y0, y1, m + 1)
    for i in range(n):
        for j in range(m):
            q = [(xs[i], ys[j]), (xs[i + 1], ys[j]), (xs[i + 1], ys[j + 1]), (xs[i], ys[j + 1])]; z = [Z(*p) for p in q]
            for t in ((0, 1, 2), (0, 2, 3)): g.face([(*q[k], z[k]) for k in t], 'brick_paver', n=(0, 0, 1), w=.5)
    ed = [(x, ys[0]) for x in xs] + [(xs[-1], y) for y in ys[1:]] + [(x, ys[-1]) for x in xs[::-1][1:]] + [(xs[0], y) for y in ys[::-1][1:]]
    for p, q in zip(ed[:-1], ed[1:]): g.face([(*p, Z(*p) - .3), (*q, Z(*q) - .3), (*q, Z(*q) + .008), (*p, Z(*p) + .008)], 'concrete_precast', w=.6)
    for i in range(n + 1): [g.face([(xs[i] - .16, ys[j], Z(xs[i], ys[j]) + .006), (xs[i] + .16, ys[j], Z(xs[i], ys[j]) + .006), (xs[i] + .16, ys[j + 1], Z(xs[i], ys[j + 1]) + .006), (xs[i] - .16, ys[j + 1], Z(xs[i], ys[j + 1]) + .006)], 'concrete_precast', w=.4) for j in range(m)]
    for j in range(m + 1): [g.face([(xs[i], ys[j] - .16, Z(xs[i], ys[j]) + .009), (xs[i + 1], ys[j] - .16, Z(xs[i + 1], ys[j]) + .009), (xs[i + 1], ys[j] + .16, Z(xs[i + 1], ys[j]) + .009), (xs[i], ys[j] + .16, Z(xs[i], ys[j]) + .009)], 'concrete_precast', w=.4) for i in range(n)]
    for r in (rect(-2.5, -21.6, -2.12, -17.2), rect(13.0, -23.0, 13.38, -16.6), rect(10.6, -23.4, 13.38, -23.02), rect(-2.5, -22.0, -.4, -21.62)):
        z = max(b.ground(*p) for p in r) + .52; b.mass(r, z, wall=BR, v0=0, name='court wall'); a = bbox(r); L = max(a[2] - a[0], a[3] - a[1]); k = max(1, round(L / 1.2)) if b.lod == 0 else 1; X = a[2] - a[0] > a[3] - a[1]
        for i in range(k): s0, s1 = L * i / k + .003, L * (i + 1) / k - .003; g.box(*((a[0] + s0, a[0] + s1, a[1] - .05, a[3] + .05) if X else (a[0] - .05, a[2] + .05, a[1] + s0, a[1] + s1)), z, z + .09, ST, bevel=.012, tint=1 - .1 * g.rng.random(), w=.6)
    if b.lod == 0:
        x, y = 2.6, -16.9; z = Z(x, y); wh = ('paint_smooth', '#ecece8'); F = Frame((x, y, z), (1, 0, 0), (0, 0, 1)); [g.box(s - .045, s + .045, -.3, 1.95, -.05, .05, wh, F=F, bevel=.006) for s in (-.72, .72)]; g.box(-.68, .68, .55, 1.92, -.04, .04, wh, F=F, bevel=.006); g.box(-.64, .64, 1.68, 1.9, .04, .055, ('paint_smooth', '#4c4438'), F=F, bevel=.004); qs.fitted(b, F.at(0, 1.79, .055), 'SAGE CHAPEL', .11, 1.05, wh, .004)
        for s in (-1, 1): g.box(s * .33 - .29, s * .33 + .29, .62, 1.6, .04, .046, ('metal_dark', '#3b3b3b'), F=F, bevel=0); g.box(s * .33 - .12, s * .33 + .1, .85, 1.25, .046, .049, ('paint_smooth', '#d9e2d4'), F=F, bevel=0)


def build(b):
    b.style(wall=BR, trim=ST, roof=SL, frame=('paint_smooth', '#d8dad6'), metal='lead', iron='iron_black', door=BLUE, gutter=GUT); g = b.g
    zn = 14.70 - 5.56 * T56; nw = b.mass(rect(-26.9, -8.73, -17.6, 2.39), zn, wall=BN, v0=0, name='nave west'); ne = b.mass(rect(-17.6, -8.73, 9.9, 2.39), zn, wall=BR, v0=0, name='nave'); nw['E'].off(); ne['W'].off(); ne['E'].off()
    wt = b.mass(rect(-5.3, -13.47, 5.25, 7.28), 14.66 - 5.44 * T56, wall=BR, v0=0, name='south-west transept'); et = b.mass(rect(5.25, -13.47, 15.73, 17.44), 14.66 - 5.36 * T56, wall=BR, v0=0, name='transept'); wt['E'].off(); ap = b.mass(APSE, 14.66 - 5.4 * T56, wall=BR, v0=0, name='apse'); ap.walls[5].off()
    et.R[0, 0] = et.R[0, 0]; big_roofs(b, nw, ne, wt, et, ap)
    nave(b, nw, ne); transepts(b, wt, et); apse(b, ap); base(b); antechapel(b); gutters(b)
    porch(b, 'S', -11.4, -11.55, -8.6, W=3.5, zr=5.66, a=.95, sp=2.5, rise=1.5, name='nave porch', steps=2)
    for x, t in ((XW, 'board'), (XE - .05, 'christ')): porch(b, 'S', x, -16.2, -13.3, W=3.34, ze=3.05, zr=5.55, a=.97, sp=2.8, rise=1.53, floor=max(.45, b.ground(x, -16.9) + .05), tymp=t, name='porch')
    porch(b, 'E', -10.95, 18.75, 15.6, W=4.2, ze=2.55, zr=5.5, a=.88, sp=2.4, rise=1.42, floor=max(.12, b.ground(19.3, -10.95) + .06), name='south-east porch'); porch(b, 'E', 4.85, 18.75, 15.6, W=4.0, ze=2.6, zr=5.45, a=.88, sp=2.4, rise=1.42, floor=max(.12, b.ground(19.3, 4.85) + .06), name='north-east porch')
    zs = lambda d, zr=14.66: zr - d * T56
    for x, y, s, z in ((-11.5, -4.6, 'S', zs(1.43, 14.7)), (-11.5, -1.74, 'N', zs(1.43, 14.7)), (XW + 1.43, -9.4, 'E', zs(1.43)), (XW + 1.43, 2.7, 'E', zs(1.43)), (XE + 1.43, -9.4, 'E', zs(1.43)), (XE + 1.43, 2.7, 'E', zs(1.43))): lucarne(b, x, y, s, z)
    if b.lod < 2: cross(g, WORLD.at(16.65, YR, 14.62), .95)
    if b.lod == 0:
        fine.downpipe(nw['S'], .95, 5.9, r=.055, mat=GUT, foot='shoe', inlet=.3); fine.downpipe(ne['S'], -5.55 + 17.6, 5.9, r=.055, mat=GUT, foot='shoe', inlet=.3); q = ap.walls[1]; fine.downpipe(q, q.L - .35, 5.9, r=.05, mat=GUT, foot='shoe', inlet=.3); q = ap.walls[3]; fine.downpipe(q, .35, 5.9, r=.05, mat=GUT, foot='shoe', inlet=.3)
    court(b)
    fine.finish(b, front='S', stones=False, doors=False, windows=False, rain=False, roof=False, services=True, lamps=False)
