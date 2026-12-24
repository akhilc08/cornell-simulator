"""Goldwin Smith Hall, 1904-06, Carrere and Hastings, with the Dairy Building of 1893 (Charles F. Osborne) built into its north-east wing.

Frame: turned 2.2 degrees (lidar roof planes; the dossier's outline says 2.76), origin moved to the one its lidar.ply was cut with. Everything is symmetric about y = YC.
Measured from the lidar (roof edges, breaks, ridges to 0.1 m) and from photographs whose cameras were solved on those roof corners (openings to about 0.1 m).

Counted
  West, bar       5 arched bays a side at 4.685 m: basement window 3 over 3 in an eared frame, round-arched window 4 wide (2 rows a sash) in a niche that runs to
                  the ground, wide archivolt with keystone, upper window 3 wide (2 rows a sash) with a splayed rock-faced arch. Next to the portico one narrow bay:
                  window 2 wide, louvre at the foot. Northernmost basement opening is a dark louvre. 6 downpipes.
  Portico         4 smooth Tuscan columns in drums, axes +-2.32 and +-6.93, GOLDWIN SMITH HALL cut in the frieze, dentils on the level and raking cornices,
                  plain tympanum, 3 arched double doors with fanlight and 5-light transom, 3 windows over them, 2 bronze brackets with 3 globes, 5 risers.
  Pavilions       west 5 pairs of small windows 2 over 2 at 3.77 m over 5 basement windows; ends 3 pairs at 4.06 m over 3 basement windows; raised letters in two
                  lines under the middle pair (west face of the north one, south face of the south one). North one: 3 of the 6 small windows are louvres,
                  one basement opening is walled up. Returns to the bar: 1 pair, 1 narrow basement window.
  South wing      entrance bay (pair of windows over an arched door), 5 bays at 4.0 m (6 over 6 below, 3 over 3 above), end bay (pair over an arched window),
                  dormers wide, small, wide (triple windows), brown vent pipe at the south-east corner. North side the same (2011 view from East Avenue).
  Dairy, north    10 upper windows with a small light over each, 4 + 4 arched windows under one running hood, gabled stone porch on clustered shafts.
  Between         entrance bay like the south one, stair of 10 steps, sign Arts and Sciences Admissions Office.
  Bar, east       6 hipped dormers with slate cheeks, raised clerestory on the ridge, half-round lecture room (now inside Klarman Hall).
Not in any photograph: east and south walls of the Dairy, middle of the bar's east wall, east end of the south wing (number of windows from one distant view)."""
from kit import *
from kit_ext import quad_east as qe, quarry
from kit import profiles as pf
from kit.core import seg, TAU
from kit.openings import glazed, voussoirs, tone, around, sill

INFO = dict(slug='goldwin-smith-hall', name='Goldwin Smith Hall', year=1904, old=True, landmark=True, rotation=2.2, origin=[131.90, 166.64, 247.38], corner='sw', eye='-52,-20,-14,0,7,52')

YC = .23
ROCK, ASH, SMOOTH = ('sandstone_buff_rockface', (.97, 1.0, 1.06)), ('sandstone_buff_ashlar', (.98, 1.0, 1.05)), ('sandstone_buff_smooth', (.98, 1.0, 1.05))
CREAM = ('paint_smooth', '#e9e0c6'); DARK = ('metal_dark', '#6d625a'); STRIP = ('standing_seam', '#5b5856'); BRONZE = 'bronze_patina'
BAYS = [15.0 + 4.685 * k for k in range(5)]; NARROW = 9.84
COLX, COLS = -18.78, (6.93, 2.315, -2.315, -6.93)
FL = .92                                                  # portico floor
qe.ROCK, qe.ASH, qe.SMOOTH = ROCK, ASH, SMOOTH


def build(b):
    b.style(wall=ROCK, trim=SMOOTH, roof='slate_grey', frame=CREAM, metal=('lead', (.82, .82, .84)), iron='iron_black', door=CREAM, gutter=DARK)
    qe.Sweeper(b); bar(b); portico(b); pavilion(b, 1); pavilion(b, -1); south(b); link(b); dairy(b); joins(b); rotunda(b); roofscape(b)


# ------------------------------------------------------------------ joinery of the hall
def cased(g, R, z, c, kind, lights, meet=.5, lod=0, size=None, org=None, mat=CREAM):
    """Window with a flat cream casing of width c round it."""
    x0, y0, x1, y1 = bbox(R); size = size or (x1 - x0, y1 - y0); org = org or (x0, y0)
    if lod: glazed(g, R, z, kind, lights, c + .03, .03, mat, meet, size=size, org=org); return
    I = offset(ccw(arr(R)), -c); g.plate(poly(R).difference(poly(I)), z - .13, z + .012, mat, bevel=.006); g.plate(poly(offset(ccw(arr(R)), -c * .45)).difference(poly(I)), z + .011, z + .026, mat, bevel=.004); glazed(g, I, z - .006, kind, lights, .05, .024, mat, meet, size=size, org=org)


class Win(qe.FWin):
    """Sash window in its cream casing. lights: panes across and up in each sash. ac: an air conditioner in the lower sash."""
    def __init__(s, w, h, lights, jack=0, case=.075, ac=None, **k): super().__init__(w, h, lights=lights, jack=jack, **dict(dict(recess=.17, sill_h=.14, sill_out=.075, trim=SMOOTH), **k)); s.case, s.ac = case, ac
    def fill(s, g, lod):
        if lod == 2: super().fill(g, lod); return
        cased(g, s.ring(lod), -s.recess, s.case, s.kind, s.lights, s.meet, lod)
        if s.ac and lod == 0:
            u, w = s.ac, .56; z = -s.recess; m = ('metal_panel_grey', '#cfcbbd'); g.box(u - w / 2, u + w / 2, .1, .47, z - .1, z + .3, m, bevel=.008)
            for k in range(8): g.box(u - w / 2 + .04, u + w / 2 - .04, .15 + k * .036, .163 + k * .036, z + .296, z + .306, 'metal_dark', bevel=0)
            g.box(-s.w / 2 + s.case, s.w / 2 - s.case, .08, .5, z - .055, z - .045, CREAM, bevel=0)


class ArchBay(qe.Lies, Opening):
    """Bay of the west front between plinth and upper floor: niche, arched window, panel, basement window in its eared frame, archivolt, piers. Height 0 is the datum."""
    w, h, vary = 2.72, 6.70, True; sp = 5.34; R2 = 1.96
    def __init__(s, low='sash'): s.low = low
    def cuts(s, lod): return [] if lod == 2 else [Cut(opening_ring(2.72, 7.5, 'round', n=[14, 5][lod]) + [0, -.8], .2, 0, SMOOTH)]
    def outline(s):   # everything of dressed stone round the niche: no rough stones here
        return np.concatenate([[(-s.R2, 0), (s.R2, 0)], arch(2 * s.R2, s.sp, 'round', n=12)])
    def draw(s, g, lod):
        A = opening_ring(2.42, 3.0, 'round', n=[14, 5, 3][lod]) + [0, 3.55]; B = rect(-.82, .36, .82, 2.03); z = -.2
        if lod == 2: glazed(g, A, .03, 'sash', (4, 2), .1, .03, CREAM, .49); (glazed(g, B, .03, 'sash', (3, 1), .1, .03, CREAM) if s.low == 'sash' else g.plate(B, 0, .03, 'metal_dark', sides=False)); return
        N = opening_ring(2.76, 7.54, 'round', n=[14, 5][lod]) + [0, -.82]
        if lod == 1:
            g.plate(poly(N).difference(shapely.unary_union([poly(A), poly(B)])), z - .02, z, ASH, bevel=0, sides=False); cased(g, A, z - .02, .1, 'sash', (4, 2), .49, 1); cased(g, B, z - .02, .08, 'sash', (3, 1), .5, 1)
            r = np.concatenate([arch(2.72, s.sp, 'round', n=5), arch(2 * s.R2, s.sp, 'round', n=5)[::-1]]); g.plate(ccw(r), 0, .02, SMOOTH, bevel=0); [g.plate(rect(*sorted((sg * 1.36, sg * s.R2))[:1], 1.68, sorted((sg * 1.36, sg * s.R2))[1], s.sp), 0, .02, SMOOTH, bevel=0) for sg in (-1, 1)]; g.box(-1.33, 1.33, 3.42, 3.55, z, z + .13, SMOOTH, skip='bd'); return
        g.plate(poly(N).difference(shapely.unary_union([poly(A), poly(B)])), z - .15, z, ASH, uv=(float(g.rng.uniform(0, 4)), 0), bevel=.006, w=.38)
        cased(g, A, z - .13, .1, 'sash', (4, 2), .49)
        if s.low == 'sash': cased(g, B, z - .13, .08, 'sash', (3, 1))
        else: louvre_in(g, B, z - .1, ('metal_dark', '#4b4742'))
        # sill, eared frame, panel lines
        g.sweep([(-1.34, 0), (1.34, 0)], arr([(-.13, -.02), (.0, -.14), (.115, -.14), (.115, -.03), (-.13, .015)]), SMOOTH, F=Frame((0, 3.55, z), (1, 0, 0), (0, 0, -1), (0, 1, 0)), w=.5, tint=tone(g))
        E = shapely.unary_union([sbox(-1.02, -.7, 1.02, 2.44), sbox(-1.13, 1.56, 1.13, 2.44)]).difference(poly(B)); g.plate(E, z - .01, z + .055, SMOOTH, bevel=.012, tint=tone(g)); g.box(-.9, .9, .25, .36, z - .1, z + .085, SMOOTH, bevel=.01, w=.5)
        # archivolt, keystone, piers, bead along the arris
        voussoirs(g, 2.712, 6.70, 'round', None, .6, 15, SMOOTH, out=.022, z0=-.05); T = arr([(-.155, 6.64), (.155, 6.64), (.29, 7.64), (-.29, 7.64)]); g.plate(T, -.05, .075, SMOOTH, bevel=.016, tint=tone(g))
        n = 7; y = np.linspace(1.68, s.sp, n + 1)
        for sg in (-1, 1):
            for i in range(n): a, c = sorted((sg * 1.356, sg * s.R2)); g.plate(rect(a, y[i] + .003, c, y[i + 1] - .003), -.05, .02 + g.rng.uniform(-.002, .002), SMOOTH, bevel=.008, tint=tone(g, .06))
        P = around(2.72, 6.70, 'round', None, 14, 1.12); g.sweep(P, arr([(-.045, -.19), (-.045, -.05), (-.02, -.035), (.0, -.05), (.0, -.19)])[::-1], SMOOTH, turn=40, bevel=0, w=.5)


def louvre_in(g, R, z, m, step=.115):
    """Horizontal blades filling an outline."""
    x0, y0, x1, y1 = bbox(R); g.plate(R, z - .22, z - .2, ('metal_dark', (.25, .25, .25)), sides=False); g.plate(poly(R).difference(poly(offset(ccw(arr(R)), -.05))), z - .1, z, m, bevel=.004); n = int((y1 - y0 - .1) / step)
    for i in range(n): y = y0 + .05 + (i + .5) * (y1 - y0 - .1) / n; g.box(x0 + .05, x1 - .05, -.055, .055, -.006, .006, m, F=Frame((0, y, z - .05)).turn(-42, 'x'), bevel=0)


class Portal(qe.Lies, Opening):
    """Door of the portico: arch 2.5 wide, fanlight with a border of small panes, transom of five, two leaves with slit lights."""
    w, h = 2.5, 5.61
    def __init__(s, w=2.5, h=5.61, slim=False, drop=.6): s.w, s.h, s.slim, s.drop = w, h, slim, drop; s.sp = h - w / 2
    def cuts(s, lod): return [] if lod == 2 else [Cut(opening_ring(s.w, s.h, 'round', n=[14, 5][lod]), .34, 0, SMOOTH)]
    def draw(s, g, lod):
        W, H, sp = s.w, s.h, s.sp; R = opening_ring(W, H, 'round', n=[14, 5, 3][lod]); a = W / 2; c = .26 if not s.slim else .14; r = a - c - (.0 if s.slim else .0); z = -.34 if lod < 2 else .03; D = 2.52 if not s.slim else 1.98; dw = .87 if not s.slim else .86
        lo = sp - s.drop; fan = np.concatenate([[(-r, lo), (r, lo)], arch(2 * r, sp, 'round', n=[14, 5, 3][lod])]); tr = rect(-.93, 2.79, .93, 3.27); H_ = [poly(fan)] + ([poly(tr)] if not s.slim else []); L = rect(-dw, 0, dw, D)
        if lod:
            g.plate(poly(R).difference(shapely.unary_union(H_)), z - .02, z, CREAM, sides=False, bevel=0); g.glass(poly(fan), z - .01, (2 * r, r + s.drop), org=(-r, lo), lights=(5 if not s.slim else 3, 1), bar=.04, frame=.05, color=CREAM[1])
            if not s.slim: g.glass(tr, z - .01, (1.86, .48), org=(-.93, 2.79), lights=(5, 1), bar=.04, frame=.03, color=CREAM[1])
            for sg in (-1, 1): g.glass(rect(sg * .45 - .22, D * .46, sg * .45 + .22, D * .92), z + .012, (.44, 1.1), org=(sg * .45 - .22, D * .46), lights=(2, 1), bar=.05, frame=.02, color=CREAM[1])
            return
        g.plate(poly(R).difference(shapely.unary_union(H_ + [poly(L)])), z - .14, z, CREAM, bevel=.008); O = offset(R, -.05); g.plate(poly(O).difference(poly(offset(R, -.12))).difference(sbox(-9, -1, 9, .02)), z - .01, z + .03, CREAM, bevel=.008)
        # fanlight
        g.panes += 1; q = g.panes; g.glass(offset(ccw(fan), .02), z - .07, (2 * r, r + s.drop), org=(-r, lo), room=q, blind=0, lit=.75); bz0, bz1 = z - .09, z - .03
        if not s.slim:
            r1 = r - .13; t = np.linspace(0, math.pi, 29); ring = np.concatenate([np.stack([(r1 + .013) * np.cos(t), sp + (r1 + .013) * np.sin(t)], 1), np.stack([(r1 - .013) * np.cos(t[::-1]), sp + (r1 - .013) * np.sin(t[::-1])], 1)]); g.plate(ring, bz0, bz1, CREAM, bevel=0)
            for x in (-.6, -.2, .2, .6): g.plate(rect(x * r1 - .013, lo, x * r1 + .013, sp + math.sqrt(r1 * r1 - (x * r1) ** 2)), bz0, bz1, CREAM, bevel=0)
            [g.plate(rect(sg * r1 - .013, lo, sg * r1 + .013, sp + .01), bz0, bz1, CREAM, bevel=0) for sg in (-1, 1)]; [g.plate(rect(*sorted((sg * r1, sg * (r + .01)))[:1], v - .011, sorted((sg * r1, sg * (r + .01)))[1], v + .011), bz0, bz1, CREAM, bevel=0) for sg in (-1, 1) for v in (lo + (sp - lo) * .52, sp)]
            for d in np.radians([24, 47, 68, 90, 112, 133, 156]): e = arr([math.cos(d), math.sin(d)]); p = arr([-e[1], e[0]]) * .011; o = arr([0, sp]); g.plate(ccw(arr([o + e * r1 - p, o + e * (r + .01) - p, o + e * (r + .01) + p, o + e * r1 + p])), bz0, bz1, CREAM, bevel=0)
        else:
            for x in (-.33, .33): g.plate(rect(x * r - .02, lo, x * r + .02, sp + math.sqrt(r * r - (x * r) ** 2) + .01), bz0, bz1 + .03, CREAM, bevel=.004)
        for f in (offset(ccw(fan), .035),): g.plate(poly(f).difference(poly(fan)), z - .002, z + .018, CREAM, bevel=.004)
        # cornice under the fanlight
        y = lo - .08; e = a - .03; Pc = Frame((0, y, z), (1, 0, 0), (0, 0, -1), (0, 1, 0)); g.sweep([(-e, 0), (e, 0)], arr([(0, -.13), (.02, -.13), (.02, -.07), (.05, -.055), (.05, -.02), (.12, -.005), (.13, .03), (.1, .045), (0, .06)]), CREAM, F=Pc, bevel=.002)
        if not s.slim:
            k = 32
            for x in (np.arange(k) + .5) / k * (2 * e - .1) - e + .05: g.box(x - .019, x + .019, y - .055, y - .02, z + .02, z + .068, CREAM, bevel=0, skip='b')
            g.sweep([(-e, 0), (e, 0)], arr([(0, 0), (.03, .0), (.045, .03), (.045, .06), (0, .07)]), CREAM, F=Frame((0, 3.32, z), (1, 0, 0), (0, 0, -1), (0, 1, 0)), bevel=.002)
            g.panes += 1; g.glass(offset(tr, .015), z - .06, (1.86, .48), org=(-.93, 2.79), room=g.panes, blind=0, lit=.75)
            for i in range(1, 5): x = -.93 + 1.86 * i / 5; g.plate(rect(x - .014, 2.78, x + .014, 3.28), z - .09, z - .03, CREAM, bevel=0)
            g.plate(poly(offset(tr, .03)).difference(poly(tr)), z - .002, z + .016, CREAM, bevel=.004)
            for sg in (-1, 1):   # pilaster strips beside the leaves
                a0, a1 = sorted((sg * .955, sg * 1.13)); g.plate(rect(a0, .22, a1, 3.2), z - .01, z + .035, CREAM, bevel=.008); g.box(a0 - .02, a1 + .02, 0, .22, z - .01, z + .055, CREAM, bevel=.008); g.box(a0 - .02, a1 + .02, 3.13, 3.2, z - .01, z + .055, CREAM, bevel=.008); g.plate(rect(a0 + .045, .34, a1 - .045, 3.02), z + .034, z + .036, CREAM, bevel=0, w=.6)
        for i, sg in enumerate((-1, 1)): leaf(g, sg, dw, D, z - .05)
        g.box(-a + .01, a - .01, -.05, .018, z - .2, .02, 'bluestone_smooth', bevel=.008); g.box(-dw, dw, .016, .03, z - .11, z - .03, ('copper_brown', (1.15, 1.15, 1.1)), bevel=.003)


def leaf(g, sg, W, H, z):
    """One cream leaf: two slit lights over a raised panel, three hinges, bronze pull with its plate, kick plate, weather strip."""
    x0, x1 = (-W + .004, -.004) if sg < 0 else (.004, W - .004); m = CREAM; st = .15; cx = (x0 + x1) / 2; y0, y1 = H * .455, H - .19; s0, s1 = x0 + st, x1 - st; mid = .05; A = [rect(s0, y0, cx - mid / 2, y1), rect(cx + mid / 2, y0, s1, y1)]; P = rect(s0, .36, s1, y0 - .2)
    g.plate(poly(rect(x0, .008, x1, H - .004)).difference(shapely.unary_union([poly(q) for q in A + [P]])), z - .05, z, m, bevel=.005)
    for q in A:
        g.panes += 1; g.glass(offset(q, .012), z - .028, (q[1][0] - q[0][0], y1 - y0), org=(q[0][0], y0), room=g.panes, blind=0, lit=.75); g.plate(poly(offset(q, .018)).difference(poly(q)), z - .001, z + .009, m, bevel=.003)
    g.plate(offset(P, .004), z - .05, z - .022, m, sides=False, bevel=0); g.plate(offset(P, -.03), z - .03, z - .004, m, chamfer=(.035, .014)); g.plate(poly(offset(P, .02)).difference(poly(offset(P, -.004))), z - .001, z + .01, m, bevel=.004)
    hx = x1 - .075 if sg < 0 else x0 + .075; B = ('copper_brown', (1.15, 1.15, 1.1)); g.box(hx - .032, hx + .032, 1.0, 1.36, z, z + .006, B, bevel=.002); g.tube([(hx, 1.04, z), (hx, 1.045, z + .055), (hx, 1.3, z + .055), (hx, 1.305, z)], .011, B, n=8); g.lathe([(.017, 0), (.017, .012), (.0, .014)], B, Frame((hx, .93, z)), seg_=12)
    for y in (.22, H * .5, H - .22): g.tube([(x0 if sg < 0 else x1, y - .06, z + .004), (x0 if sg < 0 else x1, y + .06, z + .004)], .011, B, n=6)


# ------------------------------------------------------------------ the long bar
def bar(b):
    g = b.g; m = b.mass(rect(-13.66, -37.1, 2.6, 37.6), top=12.66, name='bar', rough=False); w = m['W']; u = lambda y: 37.6 - y; L = w.L
    up, nar, over = Win(1.86, 2.72, (3, 2), jack=.52, arch_n=9), Win(1.15, 2.72, (2, 2), jack=.52, arch_n=7), Win(1.95, 2.79, (3, 2), jack=.42, arch_n=9); upac = Win(1.86, 2.72, (3, 2), jack=.52, arch_n=9, ac=-.45); bay, bayl = ArchBay(), ArchBay('louvre'); lv = qe.FVent(.95, 1.14, step=.1, blade=CREAM, fw=.05, recess=.1, sill=None)
    less = []
    for s in (1, -1):
        for k, d in enumerate(BAYS):
            y = u(YC + s * d); w.put(upac if (s, k) in ((1, 1), (-1, 3)) else up, y, 8.2); o = bayl if (s, k) == (1, 4) else bay; w.put(o, y, 0); less.append(o.outline() + [y, 0]); less.append(arr([(y - .3, 6.5), (y + .3, 6.5), (y + .34, 7.7), (y - .34, 7.7)]))
        y = u(YC + s * NARROW); w.put(nar, y, 8.2); w.put(lv, y, 1.08)
    por = Portal()
    for d in (4.73, 0, -4.73): w.put(over, u(YC + d), 8.35); w.put(por, u(YC + d), .95)
    # dressed stone
    c = u(YC); full = lambda z0, z1: rect(0, z0, L, z1); S = [full(-2, 1.68), full(2.13, 2.62), full(11.5, 12.66), rect(0, 0, 1.66, 12), rect(L - 1.63, 0, L, 12)]
    for s in (1, -1): f = lambda p, q, z0, z1: rect(*sorted((c - s * p, c - s * q))[:1], z0, sorted((c - s * p, c - s * q))[1], z1); S += [f(10.95, 12.5, 0, 12), f(7.2, 8.62, 0, 12), f(NARROW - .78, NARROW + .78, 1.0, 2.62)]
    P = [rect(c - 7.6, 0, c + 7.6, 5.36), rect(c - 7.6, 10.98, c + 7.6, 12)] + [rect(c - d - .72, 0, c - d + .72, 12) for d in (6.93, 2.315, -2.315, -6.93)] + [rect(c - d - 1.0, 0, c - d + 1.0, 11.4) for d in (2.315, -2.315)] + [np.concatenate([[(-1.82, 0), (1.82, 0)], arch(3.64, 5.31, 'round', n=12)]) + [c - d, 0] for d in (4.73, 0, -4.73)] + [arr([(c - d - .32, 6.9), (c - d + .32, 6.9), (c - d + .36, 7.72), (c - d - .36, 7.72)]) for d in (4.73, 0, -4.73)]
    qe.dress(b, w, S + P, less, mat=ASH, rocks=[(1.6, 7.9), (7.9, 11.6, .4)])
    plinth(b, m, ('W',)); arches_over_doors(b, w, c)
    for y, turn in ((35.9, 1), (27.02, 1), (12.0, 1), (-11.55, -1), (-26.55, -1), (-35.4, -1)): pipe(b, w, u(y), 12.0, 1.53)
    # east wall: flat-headed windows on both floors
    e = m['E']; v = lambda y: y + 37.1; lo, bs, sm, tall = Win(1.7, 3.05, (3, 2), jack=.55, arch_n=9), Win(1.62, 1.55, (3, 1), jack=.4, arch_n=7), Win(1.25, 1.35, (3, 1)), Win(1.2, 2.72, (3, 2))
    for s in (1, -1):
        for d in BAYS: e.put(up, v(YC + s * d), 8.2); e.put(lo, v(YC + s * d), 3.6); e.put(bs, v(YC + s * d), .1)
    e.put(sm, [v(YC + d) for d in (-6.6, -3.3, 0, 3.3, 6.6)], 9.5); e.put(tall, [v(YC + d) for d in (10.2, 11.9)], 8.2); fe = lambda z0, z1: rect(0, z0, e.L, z1)
    qe.dress(b, e, [fe(-3, -.1), fe(2.1, 3.42), fe(11.5, 12.66), rect(0, 0, 1.66, 12), rect(e.L - 1.63, 0, e.L, 12)] + [rect(v(YC + a), 0, v(YC + c), 12) for a, c in ((-13.1, -11.8), (12.9, 13.6))], rocks=(3.3, 11.6, .12))
    n = m['N']; qe.dress(b, n, [rect(0, 11.5, n.L, 12.66)], rocks=False); n = m['S']; qe.dress(b, n, [rect(0, 11.5, n.L, 12.66)], rocks=False)
    E = rect(-15.27, -38.63, 4.22, 39.08); r = qe.bellcast(b, m, E, 12.16, 24.8, 13.52, 35.62, mat='slate_grey', metal=STRIP)
    x0, y0, x1, y1 = -15.27, -38.63, 4.22, 39.08; t = qe.T(24.8)
    qe.eaves(b, [(x0, YC - 7.5), (x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, YC + 7.5)], 12.16, t, 1.6, gut=DARK)
    dormers(b, m, r)


def plinth(b, m, sides, z=1.08, prof=None):
    """Base moulding: a roll on a chamfered block course, broken at the openings."""
    P = [(0, -.42), (.075, -.42), (.075, -.2), (.045, -.165), (.045, -.15), *curve((.05, -.15), (.05, -.012), 1.0, 7), (.035, 0), (0, .02)]
    for s in sides: m.band(P, z, mat=SMOOTH, sides=(s,)); m.band([(0, -.95), (.05, -.95), (.05, -.43), (.03, -.415), (0, -.41)], z, mat=SMOOTH, sides=(s,))


def arches_over_doors(b, w, c):
    def go():
        if b.lod: return
        for d in (4.73, 0, -4.73):
            F = w.F.at(c - d, .95, 0); voussoirs(b.g, 2.492, 5.61, 'round', None, .56, 15, SMOOTH, out=.02, z0=-.05) if 0 else None
            p = b.cached(('dooring', 1), lambda q: (voussoirs(q, 2.492, 5.61, 'round', None, .56, 15, SMOOTH, out=.022, z0=-.05), q.plate(arr([(-.15, 5.55), (.15, 5.55), (.28, 6.7), (-.28, 6.7)]), -.05, .085, SMOOTH, bevel=.016)), 3); b.g.merge(p, F)
            P = around(2.5, 5.61, 'round', None, 14, .02); b.g.sweep(P, arr([(-.05, -.33), (-.05, -.05), (-.02, -.03), (.0, -.05), (.0, -.33)])[::-1], SMOOTH, F=F, turn=40, bevel=0, w=.45)
    b.extras.append(go)


def pipe(b, w, u, top, over, foot=None, mat=DARK, r=.055, out=.13):
    """Downpipe with a swan neck from the gutter back to the wall, leaf head, brackets, cast shoe. over: how far the gutter stands out."""
    def go():
        g = b.g; v0 = b.ground(*w.xy(u, .4)) if foot is None else foot
        if b.lod == 2: return
        p = lambda v, o, du=0.: (*w.xy(u + du, o), v)
        if b.lod: g.tube([p(top + .1, over), p(top - .5, over), p(top - 1.5, out), p(v0, out)], r, mat, n=4); return
        g.tube([p(top + .1, over), p(top - .16, over), p(top - .3, over - .08), p(top - .95, out + .1), p(top - 1.15, out), p(v0 + .32, out), p(v0 + .12, out + .1), p(v0 + .06, out + .2)], r, mat, n=10); F = w.F.at(u, top - 1.5, 0)
        g.lathe([(r, -.13), (r * 1.25, -.12), (r * 1.7, .02), (r * 1.75, .06), (r * 1.3, .08), (r * 1.3, .12), (r, .13)], mat, Frame(F.p((0, 0, out)), (1, 0, 0), (0, 1, 0)), seg_=12)
        for v in np.arange(v0 + 1.0, top - 1.7, 1.9): g.lathe([(r, -.03), (r * 1.22, -.025), (r * 1.22, .025), (r, .03)], mat, Frame((*w.xy(u, out), v)), seg_=10); g.box(-r * 1.9, r * 1.9, -.022, .022, -.01, out, mat, F=w.F.at(u, v, 0), skip='b', bevel=.003)
        g.tube([p(v0 + .3, out), p(v0 + .9, out)], r * 1.18, mat, n=10)
    b.extras.append(go)


def dormers(b, m, main):
    """Six hipped dormers on the garden slope, slate cheeks, two double windows each; and the raised skylight at the ridge."""
    pair = PairWin(1.55, 1.36)
    for d in (-28.7, -19.7, -11.5, 11.5, 19.7, 29.0):
        y = YC + d; x = 2.72; W = 5.3; zb = 13.05; h = 1.72; ring = rect(-4.2, y - W / 2, x, y + W / 2); q = b.mass(ring, zb + h, bottom=zb - .5, wall='slate_grey', name='dormer', rough=False); q.is_dormer = True; q['W'].off(); q['E'].put(pair, [W * .27, W * .73], zb + .2)
        E = rect(-6, y - W / 2 - .52, x + .52, y + W / 2 + .52); r = make_roof(b, q, 'hip', 27, ring=E, gables=[3], overhang=0, z=zb + h - .02, eave=None, mat='slate_grey', valley=False); r.kid = True; r.ring = ring
        qe.eaves(b, [(-1.6, y - W / 2 - .52), (x + .52, y - W / 2 - .52), (x + .52, y + W / 2 + .52), (-1.6, y + W / 2 + .52)], zb + h, qe.T(27), .52, step=.46, bed=.12, gut=DARK, corners=False, gutter=True)
    # clerestory: low roof from the ridge to a glazed step
    y0, y1 = YC - 7.1, YC + 7.1; xg = -.95; zt = 16.32; q = b.mass(rect(-5.4, y0, xg, y1), zt - .12, bottom=14.6, wall='slate_grey', name='clerestory', rough=False); q.is_dormer = True; q['W'].off(); q['E'].put(Curtain(y1 - y0 - .3, .86, 14, 1, mull=.05, depth=.06, cap=.03, mat=('metal_dark', '#6f6b66'), recess=.03), (y1 - y0) / 2, 15.2)
    r = Roof(b, q, [Face(poly(rect(-5.53, y0 - .15, xg + .18, y1 + .15)), (xg + .18, y0 - .15), (xg + .18, y1 + .15), 16.27, qe.T(25.4))], 16.27, mat='slate_grey', eave=None, overhang=0, verge=0, valley=False); r.own, r.kid, r.ring = False, True, rect(-5.5, y0, xg, y1)


class PairWin(qe.FWin):
    """Two sash windows in one cream frame. n: how many side by side."""
    def __init__(s, w, h, n=2, lights=(2, 2)): super().__init__(w, h, recess=.02, sill=None, lights=(n * lights[0], lights[1])); s.k, s.li = n, lights
    def fill(s, g, lod):
        if lod: glazed(g, s.ring(lod), -.01 if lod == 1 else .03, 'sash', s.lights, .09, .035, CREAM); return
        X = np.linspace(-s.w / 2, s.w / 2, s.k + 1); g.plate(poly(s.ring(0)).difference(shapely.unary_union([sbox(a + .045, .06, c - .045, s.h - .06) for a, c in zip(X[:-1], X[1:])])), -.1, .035, CREAM, bevel=.006); g.box(-s.w / 2 - .05, s.w / 2 + .05, -.05, .02, -.02, .085, CREAM, bevel=.006)
        for a, c in zip(X[:-1], X[1:]): glazed(g, rect(a + .045, .06, c - .045, s.h - .06), .0, 'sash', s.li, .04, .02, CREAM)


# ------------------------------------------------------------------ portico
def drum_column(p, lod):
    """Tuscan column of seven drums, 10.45 m high, 1.38 m across at the foot. Joints are real, every drum has its own shade."""
    H, r0, r1 = 10.45, .69, .573; hb, hc = .42, .86; f = lambda z: r0 + (r1 - r0) * max(0, (z - hb) / (H - hb - hc)) ** 1.45 + .010 * math.sin(math.pi * min(1, max(0, (z - hb) / (H - hb - hc)) * 1.2))
    if lod == 2: p.lathe([(r0, 0), (r1, H - hc)], SMOOTH, seg_=8, bevel=0); p.box(-.9, .9, -.9, .9, H - .5, H, SMOOTH, skip='u'); return
    if lod == 1: p.lathe([(.88, 0), (.86, .2), (r0, hb)] + [(f(z), z) for z in np.linspace(hb, H - hc, 5)[1:]] + [(.86, H - .36)], SMOOTH, seg_=16, bevel=0); p.box(-.9, .9, -.9, .9, H - .36, H, SMOOTH, skip='u'); return
    n = 56; p.lathe(np.concatenate([[(.0, 0), (.875, 0), (.885, .02), (.885, .11), (.86, .125)], curve((.86, .13), (.85, .3), .85, 8), [(.79, .315), (.785, .335)], curve((.775, .34), (r0 + .012, hb), -.45, 5)]), SMOOTH, seg_=n, bevel=0, smooth=42, w=.5)
    z = np.array([hb, 1.9, 3.38, 4.86, 6.3, 7.72, 9.0, H - hc])
    for a, c in zip(z[:-1], z[1:]):
        t = 1 + p.rng.uniform(-.07, .07); h = np.linspace(a + .012, c - .012, 4); p.lathe([(f(a) - .007, a + .001), (f(a) - .001, a + .006)] + [(f(v), v) for v in h[1:-1]] + [(f(c) - .001, c - .006), (f(c) - .007, c - .001)], SMOOTH, seg_=n, bevel=0, smooth=18, tint=arr([t, t * p.rng.uniform(.985, 1.01), t * p.rng.uniform(.95, 1.03)]), w=.3)
    a = H - hc; p.lathe(np.concatenate([[(r1 - .01, a)], curve((r1, a + .0), (r1 + .045, a + .03), -.3, 3), curve((r1 + .05, a + .03), (r1 + .05, a + .09), .9, 5), [(r1 + .01, a + .1), (r1 + .004, a + .27), (r1 + .03, a + .28), (r1 + .03, a + .3), (r1 + .055, a + .31), (r1 + .055, a + .335)], curve((r1 + .07, a + .34), (.835, a + .53), .32, 8), [(.835, a + .55), (.6, a + .551)]]), SMOOTH, seg_=n, bevel=0, smooth=40)
    for i in range(24): q = TAU * i / 24; p.box(-.03, .03, a + .13, a + .235, r1 - .0, r1 + .018, SMOOTH, F=Frame((0, 0, 0), (-math.sin(q), math.cos(q), 0), (0, 0, 1)), bevel=.006, skip='b')   # the little carved band on the necking
    p.box(-.9, .9, -.9, .9, a + .55, a + .79, SMOOTH, bevel=.012); p.box(-.87, .87, -.87, .87, a + .79, a + .82, SMOOTH, bevel=.006); p.sweep(rect(-.58, -.58, .58, .58), [(.29, 0), (.352, 0), (.352, .035), (.33, .05), (.03, .4), (0, .4)], ('paint_smooth', '#cdd0ce'), z=a + .81, closed=True, bevel=0)


def portico(b):
    g = b.g; lod = b.lod; y0, y1 = YC - 7.45, YC + 7.45; xf = -19.35; xw = -13.66
    for d in COLS: b.place(b.cached(('gscol', round(d, 1) if lod == 0 else 0), lambda p: drum_column(p, lod)), COLX, YC + d, FL)
    # floor of big flags, five risers between two blocks, granite
    M = 'granite_grey'; fx = -19.86; S = ('bluestone_smooth', (1.15, 1.13, 1.05))
    if lod < 2:
        b.walk(rect(fx, YC - 8.0, xw, YC + 8.0), FL); ys = np.linspace(YC - 5.9, YC + 5.9, 8); xs = [fx, -18.0, -16.2, xw + .02]
        if lod == 0:
            for i in range(3):
                off = np.linspace(YC - 8.0, YC + 8.0, 10 + i % 2)
                for a, c in zip(off[:-1], off[1:]): g.box(xs[i] + .003, xs[i + 1] - .003, a + .003, c - .003, FL - .12, FL + g.rng.uniform(-.0015, .0015), S, bevel=.005, skip='d', tint=tone(g, .06), w=.5)
        else: g.box(fx, xw, YC - 8, YC + 8, FL - .5, FL, S, skip='d')
        g.box(fx + .012, xw, YC - 8, YC + 8, -.6, FL - .1, S, skip='d', w=.6); [g.box(fx - .37 * i + .005, fx + .1, YC - 5.98, YC + 5.98, -.6, FL - .184 * i - .004, S, skip='d', bevel=0, w=.6, tint=arr([.8, .79, .77])) for i in range(1, 5)] if lod == 0 else None
        for i in range(1, 5):
            z = FL - .184 * i; x = fx - .37 * i; js = np.linspace(YC - 5.98, YC + 5.98, 7 + i % 2)
            if lod: g.box(x, fx + .1, YC - 5.98, YC + 5.98, z - .3, z, S, skip='db'); continue
            for a, c in zip(js[:-1], js[1:]): t = g.rng.uniform(-.0015, .0015); g.box(x + g.rng.uniform(-.003, .003), x + .42, a + .0018, c - .0018, z - .22, z + t, S, bevel=.006, skip='db', tint=tone(g, .07), w=.55)
        k = .184 / .37; b.walk(rect(fx - 1.85, YC - 5.98, fx, YC + 5.98), [k, 0, FL - k * fx])
        for sg in (-1, 1): a, c = sorted((YC + sg * 5.98, YC + sg * 8.05)); g.box(fx - .62, fx + .05, a, c, -.6, FL, SMOOTH, bevel=.014, skip='d'); g.box(fx - .66, fx + .05, a - .03, c + .03, FL - .16, FL + .002, SMOOTH, bevel=.012)
    # entablature
    za, zf, zc = 11.42, 12.28, 13.32; path = [(-11.0, y1), (xf, y1), (xf, y0), (-11.0, y0)]
    if lod: g.sweep(path, [(-1.1, 0), (0, 0), (0, zc - za), (.75, zc - za + .22), (.75, zc - za + .54), (-.4, zc - za + .6)], SMOOTH, z=za, bevel=0)
    else:
        g.sweep(path, [(-1.13, .82), (-1.13, .0), (-1.0, .0), (-.98, .05), (-.2, .05), (-.18, 0), (0, 0), (0, .29), (.022, .3), (.022, .62), (.045, .63), *curve((.05, .64), (.1, .72), -.3, 4), (.12, .73), (.12, .79), (.02, .84), (0, .86), (0, zc - za)], SMOOTH, z=za, w=.36)
        # bed mould, dentils, corona with its drip
        g.sweep(path, [(0, 0), (.03, .0), (.045, .05), (.06, .06), (.06, .23), (.17, .245), *curve((.18, .25), (.26, .31), .35, 4), (.62, .315), (.62, .295), (.66, .295), (.66, .47), (.69, .48), (.7, .53), (-.3, .56)], SMOOTH, z=zc, w=.42); b.blocks_along(path, False, zc, SMOOTH, None, step=.212, w=.125, h=.155, d=.095, z=.065, out=.06)
        joints(b, path, za, zc, xf)
    # frieze lettering, ceiling, beams to the wall
    F = Frame((xf, YC, za + 1.38), (0, -1, 0), (0, 0, 1))
    b.extras.append(lambda: cut_letters(b, F, '· GOLDWIN · SMITH · HALL ·', .46))
    zceil = 12.25
    if lod < 2:
        g.plate(rect(xf + .3, y0 + .3, xw, y1 - .3), zceil, zceil + .05, SMOOTH, front=False, back=True, sides=False, bevel=0, w=.2)
        for d in COLS: beam(b, COLX + .55, xw + .3, YC + d, .98, za, zceil)
    pil = [(d, .33 if abs(d) < 3 else .62) for d in COLS]
    for d, out in pil: anta(b, xw, YC + d, 1.3, out, FL, za)
    pediment(b, xf, y0, y1, zc + .53)
    bracket_lamps(b, xw - .33, YC)


def joints(b, path, za, zc, xf):
    """Fine vertical joints of the big entablature stones: dark hairlines, on the front only where people look."""
    g = b.g
    for y in np.linspace(YC - 7.45, YC + 7.45, 8)[1:-1]: g.box(-.0025, .0025, 0, .84, -.002, .0035, SMOOTH, F=Frame((xf, y + .3, za), (0, -1, 0), (0, 0, 1)), bevel=0, tint=arr([.35] * 3), skip='b')


def cut_letters(b, F, text, h):
    if b.lod: return
    P, w = parts.glyphs(text, h, 'serif', .13); g = b.g; L = shapely.unary_union(P); X = [-5.05, -3.4, -1.55, .3, 2.1, 3.75, 5.05]
    for a, c in zip(X[:-1], X[1:]): g.plate(sbox(a + .003, -.5, c - .003, .5).difference(L), 0, .018, SMOOTH, F=F, bevel=0, tint=tone(g, .04), w=.34)
    for q in P: g.plate(q, 0, .003, SMOOTH, F=F, sides=False, bevel=0, tint=arr([.74, .72, .69]), w=.7)


def beam(b, x0, x1, y, w, z0, z1):
    """Ceiling beam from a column to the wall with a sunk panel in its soffit."""
    g = b.g; a = w / 2; B = Frame((0, 0, z0), (1, 0, 0), (0, -1, 0))   # looks down
    if b.lod: g.box(x0, x1, y - a, y + a, z0, z1, SMOOTH, skip='u'); return
    R = poly(rect(x0, -y - a, x1, -y + a)); I = poly(rect(x0 + .3, -y - a + .22, x1 - .3, -y + a - .22)); g.plate(R.difference(I), -(z1 - z0), 0, SMOOTH, F=B, bevel=.012, w=.2); g.plate(I, -.06, -.055, SMOOTH, F=B, sides=False, bevel=0, w=.2); g.plate(I.difference(I.buffer(-.05, join_style='mitre')), -.06, -.025, SMOOTH, F=B, bevel=.012, w=.2)
    for s in (-1, 1): g.sweep([(x0, y + s * a), (x1, y + s * a)][::s], [(0, 0), (.03, .02), (.05, .1), (.13, .16), (.14, .22), (0, .23)], SMOOTH, z=z1 - .23, w=.2)


def anta(b, x, y, w, out, z0, z1):
    """Flat pier on the wall behind a column: base, capital like the column's."""
    g = b.g; a = w / 2; path = [(x + .02, y + a), (x - out, y + a), (x - out, y - a), (x + .02, y - a)]
    if b.lod == 2: return
    if b.lod: g.sweep(path, [(0, 0), (0, z1 - z0)], SMOOTH, z=z0, bevel=0); return
    zs = np.linspace(z0 + .42, z1 - .86, 17)
    for p, q in zip(zs[:-1], zs[1:]): g.sweep(path, [(0, 0), (0, q - p - .006)], SMOOTH, z=p + .003, bevel=.004, tint=tone(g, .05), w=.32)
    g.sweep(path, [(-.02, .0), (-.012, 0), (-.012, z1 - z0), (-.02, z1 - z0)], SMOOTH, z=z0, bevel=0, tint=arr([.6] * 3), w=.6)
    g.sweep(path, [(0, 0), (.14, 0), (.14, .12), *curve((.12, .13), (.11, .3), .85, 5), (.06, .32), *curve((.05, .33), (0, .42), -.4, 3)], SMOOTH, z=z0, w=.5); g.sweep(path, [(0, 0), (.045, .02), (.045, .08), (.0, .1), (0, .27), (.03, .28), (.05, .33), *curve((.06, .34), (.15, .53), .3, 5), (.15, .55), (.2, .55), (.2, .83), (0, .86)], SMOOTH, z=z1 - .86, w=.35)
    g.box(x - out - .2, x + .02, y - a - .2, y + a + .2, z1 - .03, z1 + .003, SMOOTH, bevel=0)


def pediment(b, xf, y0, y1, z):
    """Tympanum of ashlar, raking cornice with dentils, slate roof with a metal edge."""
    g = b.g; lod = b.lod; F = Frame((xf, YC, z), (0, -1, 0), (0, 0, 1)); W = 7.45; pitch = 21.9; t = qe.T(pitch); top = 17.70; apex = top - .80 - z; ap = apex + .2
    T = arr([(-W - .1, 0), (W + .1, 0), (0, ap)]); g.plate(T, -.6, -.12, ASH, F=F, sides=False, bevel=0, uv=(1.3, .04))
    half = 8.53; z_ = lambda u, h: top - z - t * abs(u) - h   # height under the roof surface, measured square to the horizontal
    # raking cornice as a sweep from right foot over the apex to the left foot, profile measured down from the roof surface
    e = math.cos(rad(pitch)); foot = half; P = [(foot, z_(foot, 0)), (0, top - z), (-foot, z_(foot, 0))]
    prof = [(-.80, -.14), (-.80, .03), (-.77, .06), (-.56, .06), (-.55, .17), *curve((-.545, .18), (-.47, .26), .35, 4), (-.465, .60), (-.44, .60), (-.44, .66), (-.235, .66), (-.23, .69), *cyma((-.22, .70), (-.045, .86), 6), (-.04, .88), (0, .88), (.0, -.3)] if lod == 0 else [(-.80, -.14), (-.80, .05), (-.46, .2), (-.45, .64), (-.2, .68), (0, .88), (0, -.3)]
    g.sweep(P, prof[::-1], SMOOTH, F=F, bevel=.004 if lod == 0 else 0, w=.42, caps=True)
    if lod == 0:   # dentils on the rakes, upright to the slope
        s_, n = math.sin(rad(pitch)), int((foot - .75) / e / .212); q = b.cached(('rdent', 1), lambda p: p.box(-.0625, .0625, -.078, .078, .05, .155, SMOOTH, bevel=.006, skip='b'))
        for sg in (-1, 1):
            for i in range(n): d = .3 + i * .212; g.merge(q, F * Frame((sg * d * e - .668 * sg * s_, top - z - d * s_ - .668 * e, 0), (e, -sg * s_, 0), (sg * s_, e, 0)))
    # roof
    m = b.mass(rect(xf + .1, y0 + .1, -9, y1 - .1), z + .2, bottom=z - .4, name='pediment', rough=False); [w.off() for w in m.walls]; m.is_part = True
    xe = xf - .87; R = rect(xe, YC - half - .02, -5.6, YC + half + .02); hw = half + .02; zr = top + .015; ze = zr - t * hw; f = []
    N, S = Polygon(rect(xe, YC, -5.6, YC + hw)), Polygon(rect(xe, YC - hw, -5.6, YC)); so = lambda q, a, c: q.intersection(sbox(-99, a, 99, c))
    r = Roof(b, m, [Face(so(N, YC, YC + hw - 1.25), (-5.6, YC + hw - 1.25), (xe, YC + hw - 1.25), ze + 1.25 * t, t), Face(so(S, YC - hw + 1.25, YC), (xe, YC - hw + 1.25), (-5.6, YC - hw + 1.25), ze + 1.25 * t, t)], ze, mat='slate_grey', eave=None, overhang=0, verge=0, valley=False); r.own, r.kid, r.ring = False, False, R
    s = Roof(b, m, [Face(so(N, YC + hw - 1.25, YC + hw), (-5.6, YC + hw), (xe, YC + hw), ze, t), Face(so(S, YC - hw, YC - hw + 1.25), (xe, YC - hw), (-5.6, YC - hw), ze, t)], ze, mat=STRIP, eave=None, overhang=0, verge=0, valley=False, rows=False, cap=None); s.own, s.kid, s.ring = False, False, R; qe.seams(b, s, 1.25, .5, STRIP)
    # level cornice of the sides runs up to the eave of this roof
    for sg in (-1, 1): p = [(-11.0, YC + sg * W), (xf - .0, YC + sg * W)][::1 if sg > 0 else -1]; g.sweep(p, [(.6, 0), (.7, .0), *cyma((.71, .01), (.98, .3), 6), (1.0, .32), (1.05, .33), (1.05, .4), (0, .42)] if lod == 0 else [(.6, 0), (1.03, .33), (1.03, .4), (0, .42)], SMOOTH, z=z - .02, w=.45, bevel=.003 if lod == 0 else 0)


def bracket_lamps(b, x, yc):
    """Bronze brackets with three white globes on the piers beside the middle door."""
    g = b.g
    for d in (2.315, -2.315):
        y = yc + d; z = 4.35; b.lamp(x - .35, y, z + .3, 1.2)
        if b.lod: continue
        F = Frame((x, y, z), (0, -1, 0), (0, 0, 1)); g.lathe([(.0, .03), (.11, .025), (.13, .01), (.13, -.01)][::-1], BRONZE, F, seg_=16); g.box(-.05, .05, -.32, .3, -.01, .03, BRONZE, F=F, bevel=.01); a = np.linspace(0, 1, 9); g.tube([(0, -.25 + .1 * q, .02 + .34 * math.sin(q * math.pi / 2)) for q in a], .022, BRONZE, F, n=7)
        for ox, oz, h in ((0, .42, .05), (-.24, .3, -.04), (.24, .3, -.04)): g.tube([(0, -.14, .33), (ox * .6, -.17, (oz + .33) / 2 + .03), (ox, -.09 + h * 0, oz), (ox, .02 + h, oz)], .015, BRONZE, F, n=6); C = Frame(F.p((ox, .03 + h, oz)), (1, 0, 0), (0, 1, 0)); g.lathe([(.02, -.02), (.07, .0), (.085, .03), (.06, .045)], BRONZE, C, seg_=12); g.ball((0, 0, .15), .112, ('paint_smooth', '#f4f0e4'), C, n=14)


# ------------------------------------------------------------------ west pavilions
class Eared:
    """Outline of the smooth frame round a basement window of a pavilion."""
    @staticmethod
    def ring(u, z0=-3, w=1.65, z1=2.12): return shapely.unary_union([sbox(u - w / 2 - .34, z0, u + w / 2 + .34, z1 + .48), sbox(u - w / 2 - .44, z1 - .5, u + w / 2 + .44, z1 + .48)])


def pavilion(b, s):
    """s = 1 north, -1 south."""
    yo, yi = (58.03, 37.0) if s > 0 else (-57.55, -36.45); xe = -5.15 if s > 0 else -5.4; R = rect(-18.93, min(yo, yi), xe, max(yo, yi)); m = b.mass(R, top=8.86, name='pavilion', rough=False); g = b.g; mid = (yo + yi) / 2
    pw, pwac = Win(1.02, 1.6, (2, 1), jack=.5, arch_n=7, recess=.15, sill=None), Win(1.02, 1.6, (2, 1), jack=.5, arch_n=7, recess=.15, sill=None, ac=.0); lv = qe.FVent(1.02, 1.6, step=.13, recess=.13, sill=None, blade=('metal_dark', '#5d564e'), fw=.05); lv.jack = .5; bw = Win(1.65, 1.77, (3, 1), sill_h=.12, sill_out=.05); nb = Win(.95, 1.77, (2, 1), sill_h=.12, sill_out=.05)
    w = m['W']; u = lambda y: max(yo, yi) - y; L = w.L; cs = [u(mid + 3.77 * k) for k in (-2, -1, 0, 1, 2)]; S = lambda L: [rect(0, -3, L, 1.62), rect(0, 7.3, L, 8.86), rect(0, 4.86, L, 5.15), rect(0, -3, 1.45, 8.9), rect(L - 1.45, -3, L, 8.9)]
    for c in cs: w.put(pw, [c - .76, c + .76], 5.15); w.put(bw, c, .35)
    qe.dress(b, w, S(L) + [Eared.ring(c) for c in cs], rocks=[(1.5, 4.9), (4.9, 7.4, .6)])
    # end wall
    e = m['N'] if s > 0 else m['S']; Le = e.L; xm = (-18.93 + xe) / 2; ce = [qe.U(e, x=xm + 4.06 * k) for k in (-1, 0, 1)]
    for i, c in enumerate(sorted(ce)):
        for j, d in enumerate((-.8, .8)): e.put(lv if s > 0 and (i, j) in ((1, 0), (2, 0), (2, 1)) else pw, c + d, 5.15)
        if s > 0 and i == 0: e.hole(rect(-.86, 0, .86, 1.75), .24, SMOOTH, c, .35); b.extras.append(lambda c=c: b.g.plate(rect(-.87, -.01, .87, 1.76), -.26, -.24, SMOOTH, F=e.F.at(c, .35), sides=False, bevel=0, tint=arr([.86, .85, .86])) if b.lod < 2 else None)
        else: e.put(bw, c, .35)
    qe.dress(b, e, S(Le) + [Eared.ring(c) for c in ce], rocks=[(1.5, 4.9), (4.9, 7.4, .6)])
    # return towards the bar: one pair, one narrow basement window
    q = m['S'] if s > 0 else m['N']; c = qe.U(q, x=-16.25); q.put(pw, [c - .76, c + .76], 5.15); q.put(nb, c, .35); k = qe.U(q, x=-13.7); a, d = sorted((0 if s > 0 else q.L, k)); lim = [rect(k if s > 0 else 0, -3, q.L if s > 0 else k, 9)]
    qe.dress(b, q, [rect(0, -3, q.L, 1.62), rect(0, 7.3, q.L, 8.86), rect(0, 4.86, q.L, 5.15), rect(*((0, -3, 1.3, 9) if s > 0 else (q.L - 1.3, -3, q.L, 9))), Eared.ring(c, w=.95)] + lim, rocks=(1.5, 7.4, .7))
    o = m['E']; qe.dress(b, o, [rect(0, 7.3, o.L, 8.86), rect(0, -3, o.L, 1.62), rect(*((o.L - 1.45, -3, o.L, 9) if s > 0 else (0, -3, 1.45, 9)))], rocks=False)
    plinth(b, m, ('W', 'N', 'S')); side = w if s > 0 else e; cu = u(mid) if s > 0 else ce[1]
    b.extras.append(lambda: sign(b, side.F.at(cu, 4.55, .036), side.F.at(cu, 4.1, .036)))
    # roof: hip with a flat top, its inner side runs under the next roofs
    X0, X1 = -20.27, -3.75 if s > 0 else -4.0; Yo, Yi = (59.4, 35.66) if s > 0 else (-58.8, -35.0); E = rect(X0, min(Yo, Yi), X1, max(Yo, Yi)); r = qe.bellcast(b, m, E, 8.32, 26.3, 9.5, 37.45, mat='slate_grey', metal=STRIP)
    path = [(-13.4, Yi), (X0, Yi), (X0, Yo), (X1, Yo), (X1, Yo - s * 2.6)]; qe.eaves(b, path if s < 0 else path[::-1], 8.32, qe.T(26.3), 1.35, gut=DARK, bed=.62)
    if s > 0: pipe(b, e, e.L - .22, 8.2, 1.3)
    else: pipe(b, e, .35, 8.2, 1.3, mat=('copper_patina', (.8, .8, .8))); pipe(b, e, e.L - .25, 8.2, 1.3, mat=('copper_patina', (.8, .8, .8)))


def sign(b, F, G):
    """Raised metal letters, two lines."""
    if b.lod: return
    m = ('paint_smooth', '#cfcdc4')
    for f, t, h, tr in ((F, 'GOLDWIN SMITH HALL', .30, .10), (G, 'ARTS AND SCIENCES', .165, .16)):
        P, w = parts.glyphs(t, h, 'sans', tr)
        for q in P: b.g.plate(q, .012, .034, m, F=f, bevel=.002)
        for x in np.linspace(-w / 2 + .1, w / 2 - .1, 14): b.g.tube([(x, 0, -.02), (x, 0, .014)], .004, 'metal_dark', f, n=4)


# ------------------------------------------------------------------ south wing
class ArchWin(qe.FWin):
    """Round-headed sash window with dressed archivolt and keystone (end bay of the south wing)."""
    def __init__(s, w, h, lights, d=.6, key=.32, **k): super().__init__(w, h, 'round', lights=lights, **dict(dict(recess=.24, sill_h=.16, sill_out=.09, trim=SMOOTH), **k)); s.d, s.key_ = d, key; s.sp = h - w / 2
    def outline(s, u, v): r = s.w / 2 + s.d; return np.concatenate([[(-r, -.2), (r, -.2)], arch(2 * r, s.sp, 'round', n=12)]) + [u, v]
    def fill(s, g, lod):
        if lod == 2: super().fill(g, lod)
        else: cased(g, s.ring(lod), -s.recess, .09, 'sash', s.lights, .49, lod)
    def trimwork(s, g, lod):
        super().trimwork(g, lod)
        if lod == 0:
            voussoirs(g, s.w - .008, s.h, 'round', None, s.d, 13, SMOOTH, out=.022, z0=-.05); r = s.w / 2; T = arr([(-.14, s.h - .05), (.14, s.h - .05), (.27, s.h + s.d + s.key_), (-.27, s.h + s.d + s.key_)]); g.plate(T, -.05, .075, SMOOTH, bevel=.016, tint=tone(g)); n = max(1, round(s.sp / .52)); y = np.linspace(0, s.sp, n + 1)
            for sg in (-1, 1): [g.plate(rect(*sorted((sg * r, sg * (r + s.d)))[:1], y[i] + .003, sorted((sg * r, sg * (r + s.d)))[1], y[i + 1] - .003), -.05, .02, SMOOTH, bevel=.008, tint=tone(g, .06)) for i in range(n)]


def south(b):
    x0, x1, y0, y1 = -5.8, 28.87, -56.5, -40.15; m = b.mass(rect(x0, y0, x1, y1), top=11.16, name='south wing', rough=False); g = b.g
    hi, hiac, lo, loac, pr = Win(1.55, 1.93, (3, 1)), Win(1.55, 1.93, (3, 1), ac=.3), Win(1.62, 3.04, (3, 2), jack=.56, arch_n=9), Win(1.62, 3.04, (3, 2), jack=.56, arch_n=9, ac=.35), Win(1.2, 1.9, (3, 1), sill_h=.24, ext=.24); aw = ArchWin(2.24, 3.02, (4, 2)); pd = Portal(2.1, 3.42, slim=True, drop=.0); vent = qe.FVent(1.45, .34, step=.08, recess=.06, sill=None, blade='iron_black', fw=.03)
    w = m['S']; u = lambda x: x - x0; L = w.L; ent = -2.4; B = [3.55 + 4 * k for k in range(5)]; end = 25.63
    w.put(pr, [u(ent - .84), u(ent + .84)], 8.1); w.put(pd, u(ent), 3.12); w.put(hi, [u(x) for x in B[:4]], 8.1); w.put(hiac, u(B[4]), 8.1); w.put(lo, [u(x) for x in B[:4]], 3.6); w.put(loac, u(B[4]), 3.6); w.put(vent, [u(B[1] + 2), u(B[2] + 2), u(B[0] + 2)], 2.66)
    for x in (end - .85, end + .85): w.put(pr, u(x), 8.1)
    w.put(aw, u(end), 3.6); arch_ = np.concatenate([[(-1.62, -3), (1.62, -3)], arch(3.24, 2.37, 'round', n=12)]) + [u(ent), 3.12]; less = [aw.outline(u(end), 3.6), rect(u(end) - .3, 7, u(end) + .3, 7.6)]
    S = [rect(0, -3, L, 3.42), rect(0, 7.76, L, 8.06), rect(0, 10.08, L, 11.2), rect(0, 0, 1.0, 11), rect(u(-.6), 0, u(.75), 11), rect(u(22.15), 0, u(23.53), 11), rect(u(27.75), 0, L, 11), arch_, rect(u(ent) - .3, 6, u(ent) + .3, 7.62), rect(u(ent) - 1.75, 3, u(ent) + 1.75, 5.5), rect(u(end) - 1.72, 3, u(end) + 1.72, 5.97), rect(u(23.53), 3.3, u(27.75), 5.4)]
    qe.dress(b, w, S, less, rocks=[(3.3, 7.8), (7.8, 10.2, .4)]); door_arch(b, w, u(ent), 3.12, 2.1, 3.42)
    base = [(0, -1.2), (.055, -1.2), (.055, -.08), (.03, -.02), (0, 0)]; m.band(base, 3.44, mat=ASH, sides=('S', 'E', 'N'))
    # north side, as far as the one distant view shows: the same rhythm, basement windows because the court lies lower
    n = m['N']; v = lambda x: x1 - x; n.put(hi, [v(x) for x in B], 8.1); n.put(lo, [v(x) for x in B], 3.6); n.put(pr, [v(end - .85), v(end + .85)], 8.1); n.put(aw, v(end), 3.6); bs = Win(1.55, 1.5, (3, 1), jack=.4, arch_n=7); n.put(bs, [v(x) for x in B] + [v(end)], .15)
    qe.dress(b, n, [rect(0, -3, n.L, .1), rect(0, 2.2, n.L, 3.42), rect(0, 7.76, n.L, 8.06), rect(0, 10.08, n.L, 11.2), rect(0, 0, v(27.75), 11), rect(v(23.53), 0, v(22.15), 11), rect(v(.75), 0, v(-.6), 11), rect(v(end) - 1.72, 3, v(end) + 1.72, 5.97)], [aw.outline(v(end), 3.6)], rocks=(3.3, 10.2, .15))
    e = m['E']; ys = [2.7, 6.35, 10.0, 13.65]; e.put(hi, ys, 8.1); e.put(lo, ys, 3.6); qe.dress(b, e, [rect(0, -3, e.L, 3.42), rect(0, 7.76, e.L, 8.06), rect(0, 10.08, e.L, 11.2), rect(0, 0, 1.35, 11), rect(e.L - 1.35, 0, e.L, 11)], rocks=[(3.3, 7.8), (7.8, 10.2, .3)])
    q = m['W']; qe.dress(b, q, [rect(0, 6, q.L, 11.2)], rocks=False)
    X0, X1, Y0, Y1 = -7.15, 30.25, -57.92, -38.8; t = qe.T(25.6); r = qe.bellcast(b, m, rect(X0, Y0, X1, Y1), 10.62, 25.6, 11.55, 37.66, mat='slate_grey', metal=STRIP); qe.eaves(b, rect(X0, Y0, X1, Y1), 10.62, t, 1.4, closed=True, gut=DARK)
    # shed dormers: wide, small, wide on both slopes
    tri = PairWin(2.32, 1.5, 3, (2, 2))
    for sg, yf in ((-1, -55.4), (1, -41.3)):
        for xc, W, C in ((6.68, 5.75, (-1.33, 1.33)), (13.08, 3.15, (0,)), (19.48, 5.75, (-1.25, 1.25))):
            d = b.mass(rect(xc - W / 2, *sorted((yf, yf - sg * 6))[:1], xc + W / 2, sorted((yf, yf - sg * 6))[1]), 13.75, bottom=11.6, wall='slate_grey', name='dormer', rough=False); d.is_dormer = True; f = d['S'] if sg < 0 else d['N']; (d['N'] if sg < 0 else d['S']).off(); f.put(tri, [W / 2 + c for c in C], 12.05)
            o = .38; yo = yf + sg * o; A, C2 = ((xc - W / 2 - o, yo), (xc + W / 2 + o, yo))[::1 if sg < 0 else -1]; tq = qe.T(5.3); P = Polygon(rect(xc - W / 2 - o, *sorted((yo, yo - sg * 7))[:1], xc + W / 2 + o, sorted((yo, yo - sg * 7))[1])); k = Roof(b, d, [Face(P, A, C2, 13.8, tq)], 13.8, mat='slate_grey', eave=None, overhang=0, verge=0, valley=False); k.own, k.kid, k.ring = False, True, d.R
            if b.lod < 2: cut = [(xc - W / 2 - o, yo - sg * 1.9), (xc - W / 2 - o, yo), (xc + W / 2 + o, yo), (xc + W / 2 + o, yo - sg * 1.9)]; slope = lambda p: 13.8 + abs(p[1] - yo) * tq; shed_edge(b, [(*p, slope(p)) for p in (cut if sg < 0 else cut[::-1])], (xc, yf, W, sg, o))
    for x in (17.62, .1 + 5.45): pipe(b, w, u(x), 10.5, 1.36, foot=2.2, mat=DARK if x > 9 else ('copper_patina', (.8, .8, .8)))
    pipe(b, e, .4, 10.5, 1.34, foot=2.4); vent_pipe(b, 28.26, y0 - .16)
    areaway(b, w, u); stair_south(b, ent, y0)


def shed_edge(b, P, box):
    """Flat cream fascia and boarded soffit round a shed dormer's roof."""
    g = b.g; xc, yf, W, sg, o = box; P = arr(P)
    for a, c in zip(P[:-1], P[1:]):
        d = c - a; L = np.linalg.norm(d[:2]); q = d[:2] / L; k = d[2] / L; F = Frame(a, (*q, k), (0, 0, 1)); g.box(-.02, math.hypot(L, d[2]) + .02, -.2, .005, -.03, .012, CREAM, F=F, bevel=.004)
    y0, y1 = sorted((yf - sg * 1.8, yf + sg * o)); g.face([(xc - W / 2 - o, y0, 13.63), (xc + W / 2 + o, y0, 13.63), (xc + W / 2 + o, y1, 13.63), (xc - W / 2 - o, y1, 13.63)], CREAM, n=(0, 0, -1), w=.2)


def door_arch(b, w, u, v, W, H, d=.56):
    def go():
        if b.lod: return
        p = b.cached(('darch', W, H), lambda q: (voussoirs(q, W - .008, H, 'round', None, d, 13, SMOOTH, out=.022, z0=-.05), q.plate(arr([(-.14, H - .05), (.14, H - .05), (.27, H + d + .28), (-.27, H + d + .28)]), -.05, .08, SMOOTH, bevel=.016))); b.g.merge(p, w.F.at(u, v, 0)); P = around(W, H, 'round', None, 14, .02); b.g.sweep(P, arr([(-.05, -.33), (-.05, -.05), (-.02, -.03), (.0, -.05), (.0, -.33)])[::-1], SMOOTH, F=w.F.at(u, v, 0), turn=40, bevel=0, w=.45)
        y = np.linspace(0, H - W / 2, 5)
        for sg in (-1, 1): [b.g.plate(rect(*sorted((sg * W / 2, sg * (W / 2 + d)))[:1], y[i] + .003, sorted((sg * W / 2, sg * (W / 2 + d)))[1], y[i + 1] - .003), -.05, .02, SMOOTH, F=w.F.at(u, v, 0), bevel=.008, tint=tone(b.g, .06)) for i in range(4)]
    b.extras.append(go)


def vent_pipe(b, x, y):
    if b.lod == 2: return
    g = b.g; m = ('metal_dark', '#6a4a36'); z0 = b.ground(x, y) - .1; g.tube([(x, y, z0), (x, y, 13.4)], .085, m, n=10 if b.lod == 0 else 4)
    if b.lod == 0:
        for z in np.arange(z0 + 1.2, 10.3, 2.4): g.lathe([(.085, -.05), (.115, -.045), (.115, .045), (.085, .05)], m, Frame((x, y, z)), seg_=12); g.box(x - .14, x + .14, y, y + .2, z + .1, z + .14, m, bevel=.004)


def areaway(b, w, u):
    """Iron railing in front of the sunken vents along the foot of the south wall."""
    if b.lod: return
    for a, c in ((1.6, 5.2), (9.3, 12.1), (17.0, 23.4)):
        P = [w.xy(u(a), .05), w.xy(u(a), 1.05), w.xy(u(c), 1.05), w.xy(u(c), .05)]; z = [b.ground(*p) for p in P]; h = max(z); parts.railing(b, [(*p, h) for p in P], h=.72, step=0, post=1.3, r=.017, rails=(.18, .45), mat=('metal_dark', '#6b4f42'))


def stair_south(b, x, yw):
    """Level bridge to the south door between low concrete parapets, rail on the wall side."""
    g = b.g; z = 3.1; C = ('concrete_smooth', (1.0, .98, .93)); y1 = yw - 3.1
    if b.lod == 2: return
    g.box(x - 1.7, x + 1.7, y1, yw - .02, z - .5, z, C, bevel=.01, skip='d'); b.walk(rect(x - 1.55, y1, x + 1.55, yw), z)
    for sg in (-1, 1): X = sorted((x + sg * 1.55, x + sg * 1.85)); g.box(X[0], X[1], y1 - .1, yw - .05, z - 2.6, z + .42, C, bevel=.015, skip='d'); g.box(X[0] - .03, X[1] + .03, y1 - .14, yw - .05, z + .42, z + .5, C, bevel=.012)
    # ramp down to the path in the south-west
    k = 6; ex, ey = x - 2.2, y1 - 6.2; zg = b.ground(ex, ey) + .03; g.plate(poly([(x - 1.55, y1), (ex - 1.3, ey), (ex + 1.3, ey), (x + 1.55, y1)]), 0, .001, C, sides=False) if 0 else None
    P = arr([(ex - 1.35, ey, zg), (ex + 1.35, ey, zg), (x + 1.55, y1, z), (x - 1.55, y1, z)]); g.face(P, C, w=.5); d = (z - zg) / (y1 - ey); b.walk([p[:2] for p in P], [0, float(d), float(z - d * y1)])
    for i, j in ((3, 0), (1, 2)):
        a, c = P[i], P[j]; q = unit((c - a)[:2]); n = arr([q[1], -q[0]]) * .13; T = lambda p, h: (*p[:2], p[2] + h)
        for s0, s1 in ((-1, 1),): V = [(*(a[:2] + n), a[2] + .42), (*(c[:2] + n), c[2] + .42), (*(c[:2] - n), c[2] + .42), (*(a[:2] - n), a[2] + .42)]; g.face(V, C, w=.55, n=(0, 0, 1)); [g.face([(*(a[:2] + sg * n), a[2] - 1.6), (*(c[:2] + sg * n), c[2] - 1.2), (*(c[:2] + sg * n), c[2] + .42), (*(a[:2] + sg * n), a[2] + .42)], C, n=(*(sg * n), 0), w=.5) for sg in (-1, 1)]
    if b.lod == 0: parts.railing(b, [(x + 1.7, yw - .2, z + .5), (x + 1.7, y1, z + .5), (P[1][0], P[1][1], P[1][2] + .5)], h=.42, step=0, post=1.6, r=.02, rails=(), mat=('metal_dark', '#4e4a46'))


# ------------------------------------------------------------------ north: link and Dairy
def link(b):
    """Entrance bay between the pavilion and the Dairy."""
    x0, x1, yn = -5.3, 1.35, 56.9; m = b.mass(rect(x0, 44.2, x1, yn), top=11.0, name='north entrance', rough=False); w = m['N']; u = lambda x: x1 - x; c = u(-2.06)
    pr = Win(1.24, 1.55, (3, 1), sill_h=.24, ext=.2); w.put(pr, [c - .78, c + .78], 8.3); w.put(Portal(2.12, 3.8, slim=True, drop=.3), c, 3.12); A = np.concatenate([[(-1.62, -4), (1.62, -4)], arch(3.24, 2.74, 'round', n=12)]) + [c, 3.12]
    qe.dress(b, w, [rect(0, -3, w.L, 3.0), rect(0, 10.0, w.L, 11), rect(0, 0, 1.1, 11), rect(c + 1.62, 0, w.L, 11), A, rect(c - .3, 7.2, c + .3, 7.86), rect(c - 1.62, 3, c + 1.62, 5.86)], rocks=[(3.0, 7.9), (7.9, 10.1, .5)]); door_arch(b, w, c, 3.12, 2.12, 3.8)
    X0, X1, Y1 = -6.78, 8.5, 58.25; t = qe.T(26.5); r = qe.bellcast(b, m, rect(X0, 50.6, X1, Y1), 10.42, 26.5, 11.19, 33.8, mat='slate_grey', metal=STRIP, deck=14.0, deck_mat='slate_grey', gables=(0, 1)); qe.eaves(b, [(1.2, Y1), (X0, Y1), (X0, Y1 - 6.5)], 10.42, t, 1.37, gut=DARK)
    ts = .57; qe.planes(b, m, [(rect(-1.2, 43.6, X1, 50.62), (-1.2, 43.6), (X1, 43.6), 14.0 - 7.02 * ts, ts)], 'slate_grey', rect(-1.2, 43.6, X1, 50.6))
    if b.lod < 2:
        g = b.g; n_ = 10 if b.lod == 0 else 4; G_ = ('copper_patina', (.72, .75, .74)); g.tube([(-3.95, 57.75, 8.2), (-3.95, 57.72, 8.02), (-4.62, 57.08, 7.46), (-4.72, 57.03, 7.3), (-4.72, 57.03, 6.9)], .055, G_, n=n_); g.tube([(-4.72, 57.03, 6.95), (-4.72, 57.03, 3.45)], .055, DARK, n=n_)
        if b.lod == 0: g.lathe([(.055, -.14), (.07, -.13), (.1, .02), (.105, .07), (.075, .09), (.075, .13), (.055, .14)], G_, Frame((-4.72, 57.03, 6.95)), seg_=12); [g.lathe([(.055, -.03), (.068, -.025), (.068, .025), (.055, .03)], DARK, Frame((-4.72, 57.03, z)), seg_=10) for z in (6.2, 4.9, 3.8)]
    if b.lod == 0:   # jelly-jar lamps, sign
        g = b.g
        for d in (-1.27, 1.27): F = w.F.at(c + d, 5.36, .02); g.lathe([(.05, 0), (.05, .06), (.03, .07)], ('aluminium', '#b9b7b0'), F, seg_=10); g.lathe([(.055, -.1), (.075, -.08), (.075, .04), (.05, .07), (.0, .075)], ('paint_smooth', '#eceade'), Frame(F.p((0, 0, .12)), (1, 0, 0), (0, 1, 0)), seg_=12); b.lamp(*F.p((0, 0, .15)), .7)
        F = w.F.at(c - 1.95, 4.55, .015); g.box(-.46, .46, -.3, .3, 0, .035, ('metal_dark', '#39383a'), F=F, bevel=.004); [letters_plain(b, F.at(0, y, .036), t_, .062) for t_, y in (('Arts and Sciences', .13), ('Admissions Office', .02), ('Goldwin Smith Hall', -.15))]
    stair_north(b, -2.06, yn)


def letters_plain(b, F, t, h):
    P, w = parts.glyphs(t, h, 'grotesk', .03); [b.g.plate(q, 0, .002, ('paint_smooth', '#efeee8'), F=F, sides=False, bevel=0) for q in P]


def stair_north(b, x, yw):
    """Landing at the north door, ten steps down to the path between sloped cheeks, steel rails, passage opening under the west side."""
    g = b.g; z = 3.1; C = ('concrete_smooth', (1.0, .98, .94)); S = ('concrete_smooth', (.8, .79, .77)); y1 = yw + 1.9; n = 10; rise, run = .17, .31; W = 1.25; foot = z - n * rise
    if b.lod == 2: g.box(x - 3.2, x + 2.2, yw, y1, 0, z, C, skip='d'); g.box(x - W, x + W, y1, y1 + n * run * .6, 0, z - .8, S, skip='d'); return
    g.box(x - 1.6, x + 1.5, yw + .02, y1, z - .9, z, S, bevel=.01, skip='d'); b.walk(rect(x - 1.5, yw, x + 1.5, y1), z)
    F = Frame((x, y1, z), (-1, 0, 0), (0, -1, 0), (0, 0, 1)); parts.steps(b, F, 2 * W, n, rise, run, S, walk=True); g.plate(ccw(arr([(y1, z - .1), (y1, -.8), (y1 + n * run - .02, -.8), (y1 + n * run - .02, foot + .05)])), -W + .01, W - .01, S, F=Frame((x, 0, 0), (0, 1, 0), (0, 0, 1)), back=True, bevel=0)
    for sg in (-1, 1):
        a, c = sorted((x + sg * W, x + sg * (W + .3))); F2 = Frame((a, 0, 0), (0, 1, 0), (0, 0, 1)); top = arr([(y1 - .02, z + .12), (y1 + .1, z + .12), (y1 + n * run + .1, foot + .16), (y1 + n * run + .5, foot + .16)]); g.plate(ccw(np.concatenate([top, [(y1 + n * run + .5, -.8), (y1 - .02, -.8)]])), 0, c - a, C, F=F2, back=True, bevel=.014)
    # parapets of the landing: east one plain, west one over the passage
    X = [(x + W, x + 3.25), (x - 3.1, x - W)]
    for i, (a, c) in enumerate(X):
        R = [(a, y1 + .02), (c, y1 + .02)]; h = z + .42; o = rect(a, -.8, c, h); F3 = Frame((0, y1 + .02, 0), (-1, 0, 0), (0, 0, 1)); q = Polygon(rect(-c, -.8, -a, h)); q = q.difference(sbox(-c + .45, -.8, -a - .3, 2.1)) if i else q; g.plate(q, -.28, 0, C, F=F3, back=True, bevel=.014); g.box(a - .02, c + .02, y1 - .3, y1 + .06, h, h + .08, C, bevel=.01)
        side = c if i == 0 else a; g.box(*sorted((side, side + (-.28 if i == 0 else .28))), yw + .05, y1 - .26, -.8, h, C, bevel=.012, skip='d'); g.box(*sorted((side + (.03 if i == 0 else -.03), side + (-.3 if i == 0 else .3))), yw + .05, y1 - .26, h, h + .08, C, bevel=.01)
        if b.lod == 0: parts.railing(b, [((c if i == 0 else a) + (-.14 if i == 0 else .14), yw + .2, h + .08), ((c if i == 0 else a) + (-.14 if i == 0 else .14), y1 - .1, h + .08), (x + (W + .12 if i == 0 else -W - .12), y1 - .1, h + .08)], h=.42, step=0, post=1.2, r=.021, rails=(), mat=('aluminium', '#9c9c98'))
    if b.lod == 0:
        for sg in (-1, 1): q = x + sg * (W + .12); parts.railing(b, [(q, y1, z + .12), (q, y1 + n * run + .1, foot + .16), (q, y1 + n * run + .45, foot + .16)], h=.8, step=0, post=1.5, r=.021, rails=(.4,), mat=('aluminium', '#9c9c98'))


def dairy(b):
    """The older building: same stone, darker, with arched windows under one running hood and a gabled porch."""
    x0, x1, y0, y1 = 1.2, 28.62, 44.75, 58.35; D = ('sandstone_buff_rockface', (.80, .84, .90)); Ds = ('sandstone_buff_smooth', (.80, .83, .87)); m = b.mass(rect(x0, y0, x1, y1), top=10.9, wall=D, name='dairy'); g = b.g; w = m['N']; u = lambda x: x1 - x; c = 14.75
    up = Win(1.22, 1.78, (1, 1), trim=Ds, sill_h=.16, ext=.1, recess=.2); hop = Win(1.3, .5, (2, 1), trim=Ds, sill=None, recess=.16, case=.06); hop.kind = 'fixed'; gl = HoodWin(1.16, 2.56, Ds)
    O = [1.0, 4.5, 6.55, 8.6, 11.25]; xs = [c + s * d for s in (-1, 1) for d in O[1:]] + [c - 1.0, c + 1.0]
    for x in xs: w.put(up, u(x), 7.22); w.put(hop, u(x), 9.12)
    G = [c + s * d for s in (-1, 1) for d in O[1:]]; w.put(gl, [u(x) for x in G], 2.92)
    qe.dress(b, w, [rect(0, 10.02, w.L, 11)], mat=('sandstone_buff_ashlar', (.82, .85, .89)), rocks=[(1.2, 6.8), (6.8, 10.0, .4)])
    hood_course(b, w, [u(x) for x in G], 2.92 + 2.56 - .58, .58, .19, Ds); m.band([(0, 0), (.05, 0), (.05, .1), (.03, .12), (0, .12)], 10.0, mat=Ds, sides=('N', 'E', 'S', 'W'))
    b.extras.append(lambda: [b.blocks_along([w_.p0, w_.p1], False, 10.02, Ds, None, step=.235, w=.12, h=.17, d=.075, z=-.17, out=0) for w_ in (m['N'], m['E'], m['S'], m['W'])] if b.lod == 0 else None)
    m.band([(0, -2.2), (.3, -2.2), (.24, -1.0), (.1, -.12), (.06, 0), (0, .03)], 2.35, mat=D, sides=('N',))
    # south and east: no photograph. The same upper windows, plain ones below
    s = m['S']; v = lambda x: x - x0; lo = Win(1.22, 2.3, (1, 1), trim=Ds, sill_h=.16, recess=.2); [(s.put(up, v(x), 7.22), s.put(hop, v(x), 9.12), s.put(lo, v(x), 3.1)) for x in xs if x > 6]; e = m['E']; [(e.put(up, k, 7.22), e.put(hop, k, 9.12), e.put(lo, k, 3.4)) for k in (2.3, 5.3, 8.3, 11.3)]; qe.dress(b, s, [rect(0, 10.02, s.L, 11)], mat=('sandstone_buff_ashlar', (.82, .85, .89)), rocks=(2.8, 10.0, .2)); qe.dress(b, e, [rect(0, 10.02, e.L, 11)], mat=('sandstone_buff_ashlar', (.82, .85, .89)), rocks=(2.8, 10.0, .2))
    X0, X1, Y0, Y1 = .1, 29.95, 43.7, 59.65; r = qe.bellcast(b, m, rect(X0, Y0, X1, Y1), 10.25, 30.5, 10.25, 30.5, strip=1.3, mat='slate_grey', metal=STRIP); qe.eaves(b, rect(X0, Y0, X1, Y1), 10.25, qe.T(30.5), 1.3, closed=True, gut=DARK, bed=.5)
    pipe(b, w, u(c + 2.75), 10.1, 1.22, foot=5.6); porch(b, c + .1, y1, Ds, D)
    g.tube([(c + 6.2, 56.2, 12.2), (c + 6.2, 56.2, 13.6)], .09, ('aluminium', '#b5b7b5'), n=8) if b.lod < 2 else None


class HoodWin(qe.FWin):
    """Dairy ground floor: tall one-over-one with a round head in a deep reveal."""
    def __init__(s, w, h, trim): super().__init__(w, h, 'round', lights=(1, 1), recess=.26, sill_h=.17, sill_out=.08, trim=trim, ext=.12)
    def fill(s, g, lod):
        if lod == 2: super().fill(g, lod)
        else: cased(g, s.ring(lod), -s.recess, .085, 'sash', (1, 1), .52, lod)
    def trimwork(s, g, lod):
        super().trimwork(g, lod)
        if lod == 0: voussoirs(g, s.w - .006, s.h, 'round', None, .3, 9, s.trim, out=.02, z0=-.05)


def hood_course(b, w, us, spring, r, d, mat):
    """One rounded drip mould that runs level at the springing and jumps over every arch."""
    us = sorted(us); r1 = r + .34; P = [(0, spring)]; brk = []
    for u in us: P += [(u - r1, spring), *[(u - r1 * math.cos(t), spring + r1 * math.sin(t)) for t in np.linspace(0, math.pi, [15, 5, 3][b.lod])[1:-1]], (u + r1, spring)]
    P.append((w.L, spring)); lim = [i for i in range(len(us) - 1) if us[i + 1] - us[i] > 5]; Q = [[]]
    for p in P:   # the porch interrupts it
        Q[-1].append(p)
        if lim and abs(p[0] - (us[lim[0]] + r1)) < 1e-6 and abs(p[1] - spring) < 1e-6 and len(Q) == 1: Q[-1].append((p[0] + .5, spring)); Q.append([(us[lim[0] + 1] - r1 - .5, spring)])
    if b.lod < 2: b.extras.append(lambda: [b.g.sweep(q[::-1], arr([(-.02, -.02), (-.02, .05), *curve((0, .06), (.12, .05), -.7, 5), (.14, -.02)] if b.lod == 0 else [(-.02, 0), (-.02, .09), (.13, .09), (.13, 0)])[::-1], mat, F=w.F, turn=50, bevel=0, w=.5) for q in Q])


def porch(b, x, yw, T_, W_):
    """Gabled stone porch: wide round arch on short clustered shafts, slate roof with the ridge out from the wall, two steps."""
    g = b.g; a = 2.05; dep = 2.1; yf = yw + dep; z0 = b.ground(x, yf + .5); fl = max(z0 + .32, 2.62); ze, zr = 5.15, 7.55; m = b.mass(rect(x - a, yw - .3, x + a, yf), ze, wall=W_, name='porch'); m['S'].off(); f = m['N']; span = 2.5; sp = 4.35
    f.hole(opening_ring(span, sp - fl + span / 2, 'round', None, [14, 5, 3][b.lod]), .55, T_, a, fl)
    for s, k in (('E', 1), ('W', -1)): q = m[s]; q.hole(opening_ring(.9, 1.6, 'flat'), .4, T_, q.L / 2 + .1 * k, fl + 1.15)
    t = (zr - ze) / a; o = .22; R = rect(x - a - o, yw - .3, x + a + o, yf + .12); hw = a + o; r = Roof(b, m, [Face(Polygon(rect(x, yw - .3, x + hw, yf + .1)), (x + hw, yw - .3), (x + hw, yf + .1), zr - t * hw, t), Face(Polygon(rect(x - hw, yw - .3, x, yf + .1)), (x - hw, yf + .1), (x - hw, yw - .3), zr - t * hw, t)], zr, mat='slate_grey', eave=None, overhang=0, verge=0); r.own, r.kid, r.ring = False, True, R; f.top = [(0, ze), (a, zr - .05), (2 * a, ze)]
    if b.lod < 2:
        g.sweep([(2 * a + .28, ze - .28 * t - .02), (a, zr + .03), (-.28, ze - .28 * t - .02)], [(-.34, -.05), (-.34, .05), (-.2, .09), (-.08, .16), (0, .16), (0, -.3)][::-1], T_, F=f.F, w=.5); g.box(x - a - .1, x + a + .1, yw, yf + .5, fl - .6, fl, 'bluestone_smooth', bevel=.012, skip='d'); b.walk(rect(x - a, yw, x + a, yf + .5), fl)
        for i in range(2): g.box(x - 1.7, x + 1.7, yf + .5 + .34 * i, yf + .86 + .34 * i, fl - .17 * (i + 1) - .3, fl - .17 * (i + 1), 'bluestone_smooth', bevel=.012, skip='df')
        b.walk(rect(x - 1.7, yf + .5, x + 1.7, yf + 1.2), [0, -.5, fl + .5 * (yf + .5)])
    if b.lod == 0:
        F = f.F.at(a, fl, 0); voussoirs(g, span, sp - fl + span / 2, 'round', None, .5, 15, T_, out=.05, z0=-.1) if 0 else None; p = b.cached(('porcharch', 1), lambda q: voussoirs(q, span, sp - fl + span / 2, 'round', None, .46, 15, T_, out=.05, z0=-.1)); g.merge(p, F); g.sweep(offset(around(span, sp - fl + span / 2, 'round', None, 14, sp - fl), .47, closed=False), arr([(0, 0), (0, .1), (.05, .14), (.1, .1), (.1, 0)])[::-1], T_, F=F, turn=40, w=.5)
        for sg in (-1, 1):
            cx = x + sg * (span / 2 + .22)
            for dx, dy in ((-.13, .1), (.13, .1), (0, .24)): parts.column(b, cx + dx, yf - .12 + dy, fl + .95, sp - fl - .95 - .02, .17, 'romanesque', 0, T_)
            g.box(cx - .36, cx + .36, yf - .3, yf + .36, z0 - .3, fl + .95, T_, bevel=.014, skip='d'); g.box(cx - .4, cx + .4, yf - .3, yf + .4, fl + .87, fl + .95, T_, bevel=.012); g.box(cx - .4, cx + .4, yf - .3, yf + .34, sp - .03, sp + .16, T_, bevel=.014)
        d = m.b.masses; g.box(x - .75, x + .75, yw + .02, yw + .06, fl, fl + 2.2, ('wood_door', '#c9a77a'), bevel=.006)


# ------------------------------------------------------------------ joins between the parts, lecture room, roof
def joins(b):
    """What fills the angles between the bar, the pavilions and the wings: a flat top at 14.04 with slopes falling from it, and a windowed step above the south pavilion."""
    Z = 14.04; flat = ('roof_membrane', '#6f7173'); t1, t2 = qe.T(26.5), qe.T(37.4); S = 'slate_grey'
    for s in (1, -1):
        ya, yc = (36.0, 46.0) if s > 0 else (-49.5, -35.0); x1 = 2.05 if s > 0 else 1.2; Y = sorted((ya, yc)); m = b.mass(rect(-6.05, Y[0], x1, Y[1]), top=10.9, name='join', rough=False); [m[k].off() for k in 'NSW']; e = m['E']; qe.dress(b, e, [rect(0, -3, e.L, 3.4)], rocks=False)
        X1 = 3.42 if s > 0 else 2.6; xb = X1 - 1.9; zb = 10.32 + 1.9 * t1; xt = xb - (Z - zb) / t2; Y0, Y1 = (36.0, 50.0) if s > 0 else (-48.0, -35.2)
        qe.planes(b, m, [(rect(xb, Y0, X1, Y1), (X1, Y0), (X1, Y1), 10.32, t1), (rect(xt, Y0, xb, Y1), (xb, Y0), (xb, Y1), zb, t2)], S, rect(xt, Y0, X1, Y1)); qe.eaves(b, [(X1, Y0), (X1, Y1)], 10.32, t1, X1 - x1, gut=DARK, tails=False)
        if s > 0:
            qe.planes(b, m, [(rect(-12.05, 43.6, xt, 50.95), (-12.05, 43.6), (xt, 43.6), Z, 0.)], flat, rect(-12.05, 43.6, xt, 50.95), rows=False, cap=None)
            qe.planes(b, m, [(rect(-12.05, 38.6, -5.5, 43.6), (-12.05, 38.6), (-5.5, 38.6), Z - 5.0 * t2, t2), (rect(-9.6, 36.0, xt, 43.7), (-9.6, 43.7), (-9.6, 36.0), Z - (xt + 9.6) * .452, .452), (rect(-12.05, 50.93, .6, 57.2), (.6, 57.2), (-12.05, 57.2), Z - 6.27 * .669, .669)], S, rect(-12.05, 36, .6, 57.2))
        else:
            qe.planes(b, m, [(poly(rect(-12.05, -48.35, xt, -43.45)).union(poly(rect(-6.05, -43.5, xt, -35.2))), (-12.05, -48.35), (xt, -48.35), Z, 0.)], flat, rect(-12.05, -48.35, xt, -35.2), rows=False, cap=None)
            qe.planes(b, m, [(rect(-12.05, -55.0, xt, -48.35), (-12.05, -55.0), (xt, -55.0), Z - 6.65 * t2, t2), (rect(-12.05, -43.45, -6.05, -38.4), (-6.05, -38.4), (-12.05, -38.4), Z - 5.05 * t2, t2)], S, rect(-12.05, -55, xt, -38.4))
            k = b.mass(rect(-6.62, -43.9, -5.9, -34.6), 13.98, bottom=10.4, wall=CREAM, name='windowed step', rough=False); k.is_part = True; k['E'].off(); k['W'].put(PairWin(1.62, 1.0, 3, (2, 1)), [4.55, 6.35, 8.15], 12.62); b.g.box(-7.05, -5.8, -44.2, -34.5, 13.98, 14.16, CREAM, bevel=.01 if b.lod == 0 else 0)


def rotunda(b):
    """Half-round lecture room behind the bar, today the Blassberg-Rice Rotunda inside Klarman's atrium."""
    cy, cx, R = -.35, 2.9, 14.35; n = [26, 12, 6][b.lod]; t = np.radians(np.linspace(-88, 88, n + 1)); P = np.stack([cx + R * np.cos(t) - .3, cy + R * np.sin(t)], 1); ring = np.concatenate([[(2.6, cy - R)], P, [(2.6, cy + R)]]); m = b.mass(tidy(ring), 9.5, name='rotunda', smooth=True, bottom=-2.4)
    k = Win(1.25, 1.15, (3, 1))
    if b.lod < 2:
        for i, w in enumerate(m.walls):
            if w.n[0] > .1 and w.L > 1.3 and i % 2 == 0: w.put(Win(min(1.25, w.L - .1), 1.15, (3, 1), sill_h=.1), w.L / 2, 7.3)
    b.g.sweep(P, [(0, 0), (.05, 0), (.05, .5), (.45, .62), (.5, .66), (.5, .86), (-.2, .9)], CREAM, z=8.9, turn=50, bevel=0); q = [23, 11, 5][b.lod]; Q = np.stack([cx + (R + .55) * np.cos(t), cy + (R + .55) * np.sin(t)], 1)
    b.g.skin([np.c_[Q, np.full(len(Q), 9.72)], np.c_[np.stack([cx + 1.4 * np.cos(t), cy + 1.4 * np.sin(t)], 1), np.full(len(Q), 12.05)]], STRIP, closed=False, smooth=60)
    if b.lod == 0:
        for a in np.radians(np.linspace(-86, 86, 72)): e = arr([math.cos(a), math.sin(a)]); b.g.tube([(*(arr([cx, cy]) + e * (R + .5)), 9.76), (*(arr([cx, cy]) + e * 3.0), 11.82)], .016, STRIP, n=3, caps=False)


def roofscape(b):
    g = b.g; lod = b.lod
    if lod == 2: g.box(-9.4, -6.4, -47.2, -45.0, 14.0, 15.3, 'corten', skip='d'); return
    # white framed skylight on the west slope near the south hip
    F = Frame((-8.4, -24.6, 22.42 - .717 * 8.4), (0, -1, 0), (.8127, 0, .5827)); g.box(-.85, .85, -.55, .55, -.05, .22, ('paint_smooth', '#d9dadb'), F=F, bevel=.012, skip='d'); g.glass(rect(-.75, -.45, .75, .45), .225, (1.5, .9), F=F)
    # two round ridge ventilators
    for y in (-14.6, 14.2): g.lathe([(.16, -.3), (.16, .34), (.3, .36), (.3, .5), (.18, .62), (.0, .66)], 'zinc', Frame((-5.53, y, 18.46)), seg_=16 if lod == 0 else 6)
    # flat top of the south pavilion: rusty kitchen hood, flue, units
    H = ('corten', (1.15, 1.0, .9)); x, y = -7.9, -46.1; g.box(x - .8, x + .8, y - .6, y + .6, 14.05, 14.7, ('metal_panel_grey', '#8b8c88'), bevel=.01, skip='d')
    P = [(.7, 0), (1.55, .42), (1.6, .46), (1.6, 1.02), (1.5, 1.06), (0, 1.08)]; g.sweep(rect(x - .1, y - .1, x + .1, y + .1), [(a, z) for a, z in P], H, z=14.6, closed=True, bevel=.006 if lod == 0 else 0)
    g.box(-5.3, -4.3, -46.6, -45.5, 14.05, 15.1, ('metal_panel_grey', '#a9aba8'), bevel=.012, skip='d'); g.tube([(-10.3, -43.8, 14.0), (-10.3, -43.8, 15.1), (-10.3, -43.4, 15.35)], .14, 'zinc', n=10 if lod == 0 else 5)
    b.plant(-3.6, -41.5, 2.0, 1.3, 1.1, 14.05, 'ahu'); b.plant(-8.6, 46.8, 1.4, 1.1, .8, 14.06, 'hatch')
    g.tube([(-18.2, 50.6, 9.2), (-18.2, 50.6, 10.9)], .07, ('paint_smooth', '#dfe0dc'), n=8 if lod == 0 else 4)
