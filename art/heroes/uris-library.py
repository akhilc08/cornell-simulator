"""Uris Library, 1891, William Henry Miller. Joined to McGraw Tower.

STUDY (121 photographs of 2010, straightened walls, lidar 2020). Axes: x = the library's own east, y north, z above 242.28. u = metres from the left end of a wall seen from outside.
Wall lines are the lidar's; photographs taken from the west sit 0.33 m too far south, positions read from them are corrected (function wy).
- Nave: y -8.37..5.12, west gable x -24.43, east end a half octagon out to 27.48. Ridge y -1.7, z 22.9, 49.5 deg. North arm x -10.14..8.28 to y 25.22, 36.5 deg, hipped end 53. South arm x -9.94..3.45 to y -21.43, 44.5 deg, gable.
- One cornice everywhere, z 13.7..14.65: small moulding, plain frieze, cogs 0.15 wide every 0.30, slab, dark gutter.
- West and south gable: projecting bay (6.1 wide, 1 m deep). Two tall side windows with a white panel, middle one an arch over a stone transom over a sash; below a square window, a low window, then the same again lower down.
  Gable: three round arches (south: green louvres, middle one taller; west: glazed), a slit, coped rakes, kneelers, apex block. One small window on each shoulder.
- Stacks: strips of windows, west 2, south 1+4+1. Each strip: tall (two floors, white panel), short, tall, base. Red base to 2.9, but buff behind the group of four and between the two western strips, toothed edges.
- West arm north: 7 strips; projecting bay with colonnade of 3 columns, arch below, iron balcony, two weathered piers; loading door in the diagonal corner under a rust-red canopy.
- North arm west: octagon stair turret (copper cap), strip with leaded light, arch, sashes; half-octagon bay; chimney breast.
- North end: 2 columns of windows (4/1, 2/2, barred), door with carved half round, downpipe, big arch between short columns, 3 small lights. North arm east: 3+3 sashes, barred window between two narrow ones.
- Aisles: windows in threes and fours between twin columns; barred windows, and medallion grilles below. Rounded corner. South aisle east: broad arch with bronze doors.
GUESSED: south-west face of the bay, the wall between bay and corner, first group of the south aisle."""
import math
import numpy as np
import shapely
from shapely.geometry import Polygon, box as sbox
from kit import *
from kit.core import *
from kit.openings import Window, Opening, Cut, glazed, tone, rock, voussoirs, sill, UP, opening_ring
from kit.parts import column
from kit import profiles as pf
from kit_ext import quarry, fine, pane as see
from kit_ext.quarry import like, proud

INFO = dict(slug='uris-library', name='Uris Library', year=1891, old=True, landmark=True, origin=(-22.51, 17.3, 242.28), rotation=2.2, eye='30,34,10,8,9,60', corner='ne', sun=[150, 38])

STONE, RED = 'sandstone_buff_rockface', ('sandstone_red_rockface', (.86, .87, .78)); TEX = arr([.395, .337, .255]); TINT = arr([.85, .83, .79])      # mean of the stone's real texture (15 % brighter than the listed albedo, its hue is right); tint from sunlit snow and white paint in six photographs
SH = TEX * TINT; REV = (STONE, tuple(TINT))
BLOCK = ('sandstone_buff_rock', tuple(TINT * (1.04, 1.03, 1.04))); SMOOTH = like('limestone_smooth', SH * (1.22, 1.22, 1.24)); LINT = like('limestone_smooth', SH * (1.10, 1.09, 1.08)); STEP = like('limestone_smooth', (.185, .118, .098));
WHITE_, DARKF, BROWN, RUST = ('paint_smooth', '#e6e4dc'), ('paint_smooth', '#4a4743'), ('paint_smooth', '#2b2320'), ('paint_smooth', '#8a3a26')
COPPER, GRANITE = ('copper_leaded', (.52, .60, .52)), ('granite_grey', (.42, .44, .45)); BASE = 2.88; EAVE = 14.95
wy = lambda y: y + .33


# ------------------------------------------------------------------ openings
def win(w, h, head='flat', kind='sash', lights=(1, 1), recess=.26, frame=WHITE_, lint=True, sil=True, **k):
    """A window in rock-faced stone: broken lintel or arch, thick sill, deep reveal."""
    s = ('arch',) if head == 'round' else ('lintel',) if lint else None
    return Window(w, h, head, kind=kind, lights=lights, recess=recess, frame=frame, surround=s, trim=LINT, rough=.03 if s else 0, sill=LINT if sil else None, sill_h=.2, sill_out=.07, reveal=k.pop('reveal', REV), arch_d=k.pop('arch_d', .42), **k)


class Strip(Window):
    """Two floors of sashes in one slot, a white panel between them. panel: its height range."""
    def __init__(s, w, h, panel, **k): super().__init__(w, h, 'flat', kind='sash', recess=.26, frame=WHITE_, surround=('lintel',), trim=LINT, rough=.03, sill=LINT, sill_h=.2, reveal=REV, **k); s.panel = panel
    def fill(s, g, lod):
        z = -s.recess if lod < 2 else 0; a, c = s.panel; x = s.w / 2
        for y0, y1 in ((0, a), (c, s.h)): glazed(g, rect(-x, y0, x, y1), z, 'sash', (1, 1), mat=WHITE_)
        g.plate(rect(-x, a, x, c), z - .1, z + (.03 if lod < 2 else .01), WHITE_, bevel=.006)


class Barred(Window):
    """Low window behind a white iron grille; ring: with a medallion of scrolls."""
    def __init__(s, w, h, n=6, rows=2, ring=False, col=WHITE_, **k): super().__init__(w, h, 'flat', kind='fixed', lights=(1, 1), recess=.22, frame=DARKF, surround=('lintel',), trim=LINT, rough=.03, sill=LINT, sill_h=.17, reveal=REV, **k); s.nb, s.rb, s.ringed, s.col = n, rows, ring, col
    def trimwork(s, g, lod):
        super().trimwork(g, lod); w, h = s.w, s.h; z = -.05; B = lambda x0, x1, y0, y1: g.box(x0, x1, y0, y1, z - .011, z + .011, s.col, bevel=0); t = .011
        if lod:
            for x in np.linspace(-w / 2, w / 2, 5)[1:-1]: g.plate(rect(x - .02, 0, x + .02, h), z - .001, z, s.col, sides=False, bevel=0)
            return
        R = min(w, h) * .36; c = h / 2; free = lambda x: math.sqrt(max(0, R * R - x * x)) if s.ringed else 0
        for x in spread(s.nb, w + .02) - w / 2 - .01:
            f = free(x)
            for y0, y1 in (((-.02, c - f), (c + f, h + .02)) if f else ((-.03, h + .02),)): B(x - t, x + t, y0, y1)
        for y in np.linspace(.1, h - .1, s.rb):
            f = free(y - c)
            for x0, x1 in (((-w / 2, -f), (f, w / 2)) if f else ((-w / 2, w / 2),)): B(x0, x1, y - t, y + t)
        if s.ringed:
            g.tube([(x, y + c, z) for x, y in circle(0, 0, R, 24)], .013, s.col, closed=True, n=4); m = int(g.rng.integers(4, 9)); k = R * .33
            for i in range(m):
                a = TAU * i / m; p = arr([math.cos(a), math.sin(a)]) * R * .6; T = np.linspace(0, 1, 9); r = k * (1 - .75 * T); q = a + math.pi + T * 8; g.tube(np.stack([p[0] + r * np.cos(q), p[1] + c + r * np.sin(q), np.full(9, z)], 1), .009, s.col, n=4, caps=False)
            g.tube([(x, y + c, z) for x, y in circle(0, 0, R * .2, 10)], .01, s.col, closed=True, n=4)


class Group(Opening):
    """Several lights in one deep opening, stone piers behind, columns with carved capitals in front. lights: (centre, width); cols: centres; rails: stone transoms (y0, y1)."""
    def __init__(s, b, w, h, lights, cols, d=.17, recess=.42, rails=(), frame=DARKF, kind='fixed', bars=(1, 2), sil=True, twin=.105, foot=0., top=.0, mat=None):
        s.b, s.w, s.h, s.lights, s.cols, s.d, s.recess, s.rails, s.frame, s.kind, s.bars, s.sil, s.twin, s.foot, s.top, s.mat = b, w, h, lights, cols, d, recess, rails, frame, kind, bars, sil, twin, foot, top, mat or SMOOTH
    def cuts(s, lod): return [Cut(rect(-s.w / 2, 0, s.w / 2, s.h), s.recess, 0, REV, bottom=not s.sil)]
    def drips(s): return [(sg * s.w / 2, .07, -.15, .85, 1.5) for sg in (-1, 1)] + [(0, s.w * .4, -.15, .6, .9)]
    def draw(s, g, lod):
        z = -s.recess if lod < 2 else 0; Y = [0] + [v for r in s.rails for v in r] + [s.h]; H = [rect(c - w / 2, y0, c + w / 2, y1) for c, w in s.lights for y0, y1 in zip(Y[::2], Y[1::2])]
        g.plate(sbox(-s.w / 2, 0, s.w / 2, s.h).difference(shapely.unary_union([Polygon(q) for q in H])), z - .16, z + (.16 if lod < 2 else .01), SMOOTH, bevel=.012)
        for q in H: x0, y0, x1, y1 = q[0][0], q[0][1], q[2][0], q[2][1]; glazed(g, q, z, s.kind, s.bars if y1 - y0 > 1 else (1, 1), fw=.045, mat=s.frame)
        for q in g.gl: q[4][:, 1:3] = (.95, .008)
        if lod == 2: return
        for i, x in enumerate(s.cols):
            tw = (-s.twin, s.twin) if s.twin else (0,)
            for t in tw: column(s.b, x + t, .15, s.foot, s.h - s.foot - s.top, s.d, 'romanesque', mat=s.mat, F=UP, g=g, plinth=lod == 0)
            if s.foot: g.box(x - s.twin - .16, x + s.twin + .16, 0, s.foot, -s.recess, .02, BLOCK, bevel=.012)
        if s.sil: sill(g, s.w, s.recess, LINT, .2, .07)
        if lod: return
        e = -s.w / 2 - .18; ends = [e] + list(s.cols) + [s.w / 2 + .18]                       # lintels in single stones, joints over the columns
        for a, c in zip(ends[:-1], ends[1:]): quarry.block(g, WORLD, .0, a, c, s.h, s.h + g.rng.uniform(.36, .43), amp=.036, cell=.13, mat=LINT)


def border(g, w, h, z):
    x = w / 2 - .27; [g.box(q - .011, q + .011, .06, h - .06, z - .05, z + .002, WHITE_, bevel=0) for q in (-x, x)]; [g.box(-w / 2 + .05, w / 2 - .05, q - .011, q + .011, z - .05, z + .002, WHITE_, bevel=0) for q in (.25, h - .25)]


class Bordered(Window):
    def fill(s, g, lod): super().fill(g, lod); lod or border(g, s.w, s.h, -s.recess)


class Arched(Window):
    """Round light over a stone transom over a square one: the middle window of the bays. y1, y2: transom."""
    def __init__(s, w, h, y1, y2, lights=(1, 1), **k): super().__init__(w, h, 'round', recess=.3, frame=WHITE_, surround=('arch',), trim=LINT, rough=.03, sill=LINT, sill_h=.22, reveal=REV, arch_d=.45, **k); s.y1, s.y2, s.li = y1, y2, lights
    def fill(s, g, lod):
        z = -s.recess if lod < 2 else 0; R = Polygon(s.ring(lod)); T = lambda a, c: R.intersection(sbox(-9, a, 9, c)); lo, hi = T(-1, s.y1), T(s.y2, 99)
        glazed(g, polys(lo)[0][0], z, 'sash', s.li, mat=WHITE_); glazed(g, tidy(polys(hi)[0][0]), z, 'fixed', (2, 1), mat=WHITE_)
        for q in g.gl: q[4][:, 2] = .008
        if lod == 0 and s.y1 > 2: border(g, s.w, s.y1, z)
        if lod < 2: g.box(-s.w / 2 - .1, s.w / 2 + .1, s.y1, s.y2, z - .1, .03, BLOCK, bevel=.012)


class Flat(Opening):
    """Far away an opening is one dark pane on the wall."""
    def __init__(s, op): s.w, s.h, s.op = op.w, op.h, op
    def draw(s, g, lod): g.glass(rect(-s.w / 2, 0, s.w / 2, s.h), .015, (s.w, s.h), lights=(max(1, round(s.w / .8)), max(1, round(s.h / 1.7))), bar=.05, frame=.05, color='#cfcdc4')


# ------------------------------------------------------------------ masses
CORN = arr([(0, 0), (.03, 0), (.035, .10), (.07, .13), (.085, .22), (.085, .26), (.02, .30), (.02, .66), (.21, .68), (.235, .72), (.235, .84), (0, .9)])
def cornice(b, m, v=13.72, gutter=True, sides=None, skip=(), over=True):
    """The one cornice of the building: moulding, frieze, cogs, slab, and the brown gutter."""
    m.band(CORN, v, mat=SMOOTH, over=over, sides=sides, skip=skip, lod=2 if m.name in ('nave', 'north', 'south', 'stacks') else 1, blocks=dict(step=.30, w=.155, h=.25, d=.17, z=.415, out=.018))
    if gutter: sides, skip = (gutter, ()) if isinstance(gutter, (list, tuple)) else (sides, skip); m.band([(0, .86), (.24, .86), (.36, .93), (.375, 1.05), (.35, 1.05), (.335, .98), (0, .98)], v, mat=BROWN, over=True, sides=sides, skip=skip, lod=1)


def two(b, ring, top, name, red=True, cut=BASE, **k):
    """Upper walls and a separate base storey under them."""
    lo = b.mass(ring, cut, wall=RED if red else STONE, name=name + '-base', tint=None if red else TINT); up = b.mass(ring, top, bottom=cut, wall=STONE, name=name, tint=TINT, v0=cut, **k); return up, lo


def build(b):
    b.style(wall=STONE, trim=SMOOTH, roof='slate_grey', frame=WHITE_, metal=('metal_dark', (.75, .8, .8)), gutter=BROWN)
    M = {}; apse = [(23.52, -8.37), (27.48, -4.42), (27.48, 1.21), (23.57, 5.12)]
    # ---- nave
    nave = M['nave'] = b.mass([(-24.43, -8.37), *apse, (-24.43, 5.12)], EAVE, bottom=BASE, wall=STONE, tint=TINT, name='nave', v0=BASE); nw = b.mass(rect(-24.43, -8.37, -9, 5.12), BASE, wall=RED, name='nave-west-base'); ne = b.mass([(3, -8.37), *apse, (3, 5.12)], BASE, wall=STONE, tint=TINT, name='nave-east-base')
    cornice(b, nave, gutter=[w for w in nave.walls if w.n[0] > -.9]); nave['W'].band([(0, .86), (.25, .86), (.26, .92), (0, .97)], 13.72, mat=('lead', (.7, .7, .7)))
    r = M['roof'] = nave.roof('hip', 49.5, gables=['W'], parapet=.38, overhang=.33, eave=None, z=EAVE)
    # ---- arms
    north, nlo = two(b, rect(-10.14, -1.65, 8.28, 25.22), 14.75, 'north'); cornice(b, north, skip=['S']); rn = north.roof('hip', {'N': 52.7, 'E': 36.5, 'W': 36.5}, gables=['S'], overhang=.33, eave=None, z=14.75)
    b.mass(rect(2.0, 8, 8.29, 25.23), BASE, wall=STONE, tint=TINT, name='north-east-base'); nlo['E'].off()
    south, slo = two(b, rect(-9.94, -21.43, 3.45, -1.65), EAVE, 'south'); cornice(b, south, skip=['N'], gutter=['E', 'W']); south['S'].band([(0, .86), (.25, .86), (.26, .92), (0, .97)], 13.72, mat=('lead', (.7, .7, .7))); rs = south.roof('gable', 44.5, gables=['S', 'N'], parapet=.38, overhang=.33, eave=None, z=EAVE - .03)
    # ---- the bays under the gables
    bs, bslo = two(b, rect(-6.22, -22.48, -.20, -21.2), 14.6, 'south-bay'); bw, bwlo = two(b, rect(-25.40, wy(-5.06), -24.2, wy(1.06)), 14.6, 'west-bay')
    for m, s in ((bs, 'N'), (bw, 'E')): m.hide(s); cornice(b, m, gutter=False); m.cap(14.66, 'lead'); m.band([(0, .9), (.27, .9), (.28, .96), (0, 1.02)], 13.72, mat='lead', over=True, lod=1)
    for lo, s in ((bslo, 'N'), (bwlo, 'E')): lo.hide(s)
    # ---- stacks
    st, stlo = two(b, rect(-23.15, -20.87, -9.5, -8.0), 14.70, 'stacks'); cornice(b, st, gutter=False, skip=['N', 'E']); st.roof('flat', parapet=.66, mat='roof_membrane', cope='lead', cope_h=.05, cope_out=.27)
    b.box(-20.7, -13.3, -17.8, -11.4, 13.9, 14.92, 'roof_gravel', skip='d', tint=(.5, .5, .5)); b.box(-20.8, -13.2, -17.9, -11.3, 14.86, 14.95, 'metal_dark', skip='d')
    # ---- north side of the west arm
    nb, nblo = two(b, rect(-20.08, 5.0, -15.24, 6.43), 9.95, 'colonnade'); nb.hide('S'); nblo.hide('S'); nb.cap(9.95, 'lead')
    co, colo = two(b, [(-12.31, 5.0), (-9.9, 5.0), (-9.9, 7.29), (-10.14, 7.29)], 14.75, 'corner'); cornice(b, co, sides=['NW']); co.cap(14.9, 'lead')
    # ---- north arm, west side
    ba, balo = two(b, [(-9.9, 20.10), (-12.0, 20.10), (-14.12, 17.98), (-14.12, 14.25), (-12.1, 12.2), (-9.9, 12.2)], 14.65, 'bay'); [m.hide('E') for m in (ba, balo)]; cornice(b, ba, gutter=False, skip=['E', 'S']); ba.cap(14.72, 'lead')
    ro = ba.R; b.prism(offset(ro, .28), 14.60, 14.74, 'metal_dark', bottom=True)
    b.mass(rect(-11.88, 11.2, -9.6, 13.0), 16.9, wall=STONE, tint=TINT, name='breast', bottom=BASE, v0=BASE); b.mass(rect(-11.88, 11.2, -9.6, 13.0), BASE, wall=RED, name='breast-base')
    hood = lambda P: b.g.face(P, COPPER); q0, q1, q2, q3 = (-12.06, 11.02, 16.98), (-10.42, 11.02, 16.98), (-10.42, 13.16, 16.98), (-12.06, 13.16, 16.98); u0, u1, v0, v1 = (-10.75, 11.75, 21.3), (-10.42, 11.75, 21.3), (-10.75, 12.45, 21.3), (-10.42, 12.45, 21.3); hood([q3, q0, u0, v0]); hood([q0, q1, u1, u0]); hood([q2, q3, v0, v1]); hood([u0, u1, v1, v0]); b.masses[-2].band([(0, 0), (.05, .02), (.05, .22), (.16, .24), (.17, .34), (0, .36)], 16.62, mat=SMOOTH, over=True, lod=0, blocks=dict(step=.27, w=.13, h=.17, d=.1, z=.06, out=.05)); [b.g.tube([p, q], .035, COPPER, n=5) for p, q in ((q0, u0), (q3, v0))] if b.lod == 0 else None; [b.masses[-2]['N' if q else 'W'].put(Window(.32, .34, kind='plate', recess=.22, fw=0, sill=None, reveal=REV), v, 16.0) for q, v in ((1, 1.35), (1, 1.85), (0, .6), (0, 1.2))]; ch = b.mass(rect(-10.45, 11.3, -9.45, 12.97), 22.0, bottom=15.0, wall=STONE, tint=(.65, .63, .56), name='breast-stack'); ch.cap(22.0, 'metal_dark')
    O8 = ngon(-9.52, 24.56, 1.44, 8); tu, tulo = two(b, O8, 16.55, 'turret'); tu.band(pf.string(.16, .07), 16.36, mat=SMOOTH, over=True); tu.band(pf.string(.12, .05), 14.55, mat=SMOOTH, over=True, lod=0)
    cap = tu.roof('spire', h=2.2, overhang=.14, mat=COPPER, cap=COPPER); b.g.lathe([(.07, 18.7), (.09, 18.85), (.02, 19.05)], COPPER, Frame((-9.52, 24.56, 0)), bevel=0)
    # ---- pinnacle at the north-east corner
    pn = b.mass(ngon(8.02, 24.98, .60, 14), 15.75, wall=STONE, tint=TINT, name='pinnacle', smooth=True); pn.band(pf.string(.14, .06), 14.8, mat=SMOOTH, over=True); pn.band(pf.string(.12, .07), 15.62, mat=SMOOTH, over=True); pn.roof('spire', h=1.35, overhang=.1, mat=COPPER, cap=False)
    # ---- aisles
    na = M['na'] = b.mass(rect(8.0, 5.0, 23.60, 11.83), 10.15, wall=STONE, tint=TINT, name='north-aisle'); sa = M['sa'] = b.mass(rect(3.2, -15.09, 23.59, -8.2), 10.15, wall=STONE, tint=TINT, name='south-aisle'); na.hide('S', 'W'); sa.hide('N', 'W')
    AC = arr([(0, 0), (.03, 0), (.035, .06), (.02, .08), (.02, .30), (.16, .32), (.18, .42), (0, .44)])
    for m, s in ((na, 'N'), (sa, 'S')):
        m.band(AC, 9.70, mat=SMOOTH, over=True, sides=[s], lod=1, blocks=dict(step=.255, w=.13, h=.17, d=.13, z=.12, out=.018)); m.band([(0, .41), (.2, .41), (.33, .47), (.35, .6), (.32, .6), (.3, .52), (0, .52)], 9.70, mat=BROWN, over=True, sides=[s], lod=1)
        rf = m.roof('shed', 4, up='S' if s == 'N' else 'N', overhang=.25, verge=-.05, eave=None, z=10.25, mat=('metal_dark', (.8, .8, .82)), rows=False, cap=None); e = m['E']; L = e.L; up = (lambda u: u) if s == 'S' else (lambda u: L - u)
        T = [(0, 10.12), (2.1, 10.30), (2.1, 10.46), (4.9, 10.68), (4.9, 10.92), (L, 10.92)]; T = T if s == 'S' else [(L - u, v) for u, v in T][::-1]; e.top = T; rf.gables.discard(e.i)
        b.sweep(arr([(u, v) for u, v in T])[::-1], [(0, -.35), (.13, -.35), (.13, .09), (0, .09)], ('lead', (.50, .50, .53)), F=e.F, turn=5); b.sweep(arr([(u, v - .02) for u, v in T])[::-1], [(-.13, 0), (-.13, .05), (0, .07), (0, 0)][::-1], SMOOTH, F=e.F, turn=5)
        m.band([(0, -.6), (.07, -.6), (.07, -.03), (0, 0)], 2.55 if s == 'N' else 2.85, mat=RED, sides=[s, 'E'] if s == 'N' else [s])
    dr = b.mass(circle(23.26, 11.42, .63, 18), 10.12, wall=STONE, tint=TINT, name='drum', smooth=True); dr.band(AC, 9.70, mat=SMOOTH, over=True, lod=1); dr.band([(0, .41), (.2, .41), (.33, .47), (.35, .6), (.32, .6), (0, .56)], 9.70, mat=BROWN, over=True, lod=1); dr.cap(10.26, 'metal_dark'); dr.band([(0, -.6), (.1, -.6), (.1, -.03), (0, 0)], 2.55, mat=RED)
    windows(b, locals()); porch(b, na); chimneys(b, r, rn, rs); stairs(b); pipes(b, locals()); terrace(b); glasshouse(b, bw); slope(b)
    b.g.box(-6.5 - .45, -6.5 + .45, 0, 0, 0, 0) if False else rs.skylight('W', 9.6, 3.2, 1.7, 1.9)
    for w_, a, c in ((na['N'], 2.2, 9.7), (na['E'], 2.2, 7.1), (sa['E'], 1.6, 7.1), (bs['S'], 2.9, 5.0)): proud(b, w_, a, c)
    [proud(b, w_, 2.9, 5.6) for w_ in nave.walls if w_.L < 6 and w_.n[0] > .5]; [proud(b, w_, 1.6, 2.86) for w_ in ne.walls if w_.L < 6 and w_.n[0] > .5]
    pw = [m for m in b.masses if m.name == 'porch'][0]; proud(b, pw['E'], 3.3, 10.1, .66, pw['E'].L - .66, keep=Polygon(circle(3.15, 6.72, 2.34, 48)).union(sbox(3.15 - 2.0, 3, 3.15 + 2.0, 6.75)).union(sbox(0, 5.86, 9, 6.76)).union(sbox(0, 3, 9, 3.97))); proud(b, pw['N'], 2.2, 10.1, .66)
    for m in b.masses:
        if m.mat == 'sandstone_red_rockface':
            for w_ in m.walls:
                for op, _, _ in w_.ops:
                    if isinstance(op, Window) and not getattr(op, 'buff', 0): op.trim = ('sandstone_red', (.80, .80, .74)); op.reveal = RED; op.sil = op.trim if op.sil else None
    b.extras.append(lambda: [quarry.never_cull(b, w_) for w_ in (north['W'], nlo['W'], co['NW'], colo['NW'])]) if b.lod == 0 else None
    if b.lod == 2:
        for m in b.masses:
            for w_ in m.walls: w_.ops = [(Flat(op), u, v) for op, u, v in w_.ops if op.w * op.h > 2.6]; w_.holes = []
    fine.finish(b, rain=False, services=False, lamps=False, roof=False, front=pw['E'], ac=0)


def tooth(b, w, u0, u1, z0, z1, H):
    """Buff infill in the red base, toothed along both edges."""
    if b.lod == 2: return
    r = b.g.rng; P, z = [], z0; L, R = [], []; z = z0
    while z < z1 - .05: h = min(r.uniform(.24, .4), z1 - z); a, c = r.uniform(-.14, .14, 2); L += [(u0 + a, z), (u0 + a, z + h)]; R += [(u1 + c, z), (u1 + c, z + h)]; z += h
    P = Polygon(L + R[::-1]).buffer(0).difference(shapely.unary_union([sbox(*q) for q in H])); b.plate(P, 0, .012, STONE, F=w.F, bevel=0, tint=TINT, sides=True, uv=(w.u0, 0))


def windows(b, G):
    M = G['M']; nave, north, south, nlo, slo = (G[k] for k in ('nave', 'north', 'south', 'nlo', 'slo')); at = lambda w, x=None, y=None: ((arr([x if x is not None else w.p0[0], y if y is not None else w.p0[1]]) - w.p0) @ w.d)
    # ---- the two gables with their bays
    for m, lo, g, red in ((G['bs'], G['bslo'], south['S'], False), (G['bw'], G['bwlo'], nave['W'], True)):
        w = m['W' if red else 'S']; c = w.L / 2; dz = .08 if red else 0
        for s in (-1.80, 1.80): w.put(Strip(.78, 3.60, (1.72, 1.90)), c + s, 9.48 + dz); w.put(Strip(.78, 3.62, (1.72, 1.90)), c + s, 3.1)
        w.put(Arched(1.42, 3.62, 2.25, 2.52, (1, 1)), c, 9.48 + dz); w.put(Bordered(1.32, 1.72, 'flat', kind='fixed', lights=(1, 1), recess=.26, frame=WHITE_, surround=('lintel',), trim=LINT, rough=.03, sill=LINT, sill_h=.2, reveal=REV), c, 7.28); w.put(win(1.32, .72, kind='fixed'), c, 5.92)
        if not red: w.put(Arched(1.32, 2.28, 1.30, 1.44), c, 3.1)
        else: w.hole(opening_ring(1.6, 3.2, 'round', None, [10, 4, 2][b.lod]), .5, SMOOTH, c, 2.4); w.b.g.plate(opening_ring(1.6, 3.2, 'round'), -.5, -.48, WHITE_, F=w.F.at(c, 2.4), sides=False); [lo[0 if False else 'W'].put(Lou(.9, .85), lo['W'].L / 2 + q, -.45) for q in (-1.9, 1.9)]
        ax = at(g, y=-1.71) if red else at(g, x=-3.21)
        for i, s in enumerate((-2.0, 0, 2.0)):
            h = 1.68 if red else 2.2 if s == 0 else 1.88; q = Window(1.06 if red else 1.0, h, 'round', kind='fixed', lights=(1, 1), recess=.38, frame=WHITE_, surround=('arch',), trim=LINT, rough=.03, sill=LINT, arch_d=.5, reveal=REV) if red else louvre(1.0, h, 'round', recess=.3, step=.11, frame=('paint_smooth', '#1f3b30'), surround=('arch',), trim=LINT, rough=.03, sill=LINT, arch_d=.5, reveal=REV); g.put(q, ax + s, 15.45 if red else 15.12)
        g.put(Window(.22, 1.3, kind='plate', recess=.4, fw=0, sill=LINT, reveal=REV, surround=('lintel',), trim=LINT, rough=.03), ax, 19.0 if red else 18.62)
        for s in (-4.62, 4.5): g.put(win(.78, 1.75), ax + s, 7.3)
    lo = G['nw']['W']
    for s in (-4.6, 4.55): lo.put(win(.78, 1.65, reveal=RED), at(lo, y=-1.71) + s, .9)
    # ---- stacks
    S, W = G['st']['S'], G['st']['W']; s, w = G['stlo']['S'], G['stlo']['W']; tall = lambda q: Strip(q, 3.65, (1.70, 1.93)); short = lambda q: win(q, 1.75); X1 = (-21.6, -11.5); X4 = (-18.70, -17.27, -15.85, -14.45)
    for ww, U in ((S, [at(S, x=x) for x in X1 + X4]), (W, [at(W, y=y) for y in (-10.80, -18.27)])): ww.put(tall(.77), U, 9.50); ww.put(short(.77), U, 7.30); ww.put(tall(.77), U, 3.07); ww.band([(0, 0), (.007, .004), (.007, .366), (0, .37)], 9.13, mat=like('limestone_smooth', SH * (1.0, 1.0, 1.0)))
    HS, HW = [], []
    for ww, U, H in ((s, [at(s, x=x) for x in X1], None), (w, [at(w, y=y) for y in (-10.80, -18.27)], HW)): ww.put(win(.70, 1.28, reveal=RED), U, 1.1); ww.put(Barred(.66, .72, 6, 2), U, -.42)
    for x in X4: u = at(s, x=x); [(setattr(q, 'buff', True), s.put(q, u, z)) for q, z in ((win(.77, 1.66), .84), (Barred(.74, 1.05, 6, 3), -.42))]; HS += [(u - .39, .8, u + .39, 2.53), (u - .38, -.45, u + .38, .66)]
    tooth(b, s, at(s, x=-20.0), at(s, x=-12.95), s.z0, BASE - .25, HS); tooth(b, w, at(w, y=-12.5), at(w, y=-16.4), s.z0, BASE - .25, HW)
    # ---- west arm, north
    N, n = nave['N'], G['nw']['N']; U = lambda u: at(N, x=-12.31 - u); u_ = lambda u: at(n, x=-12.31 - u)
    for u, q in ((.75, 1.30), (2.42, .75), (3.87, .75), (5.27, .75), (6.72, .75), (8.15, .72), (9.85, 1.28)):
        N.put(Strip(q, 3.65, (1.85, 2.02)), U(u), 9.4)
        if u in (.75, 2.42, 8.15, 9.85): N.put(win(q, 1.68), U(u), 7.17); N.put(Strip(q, 3.52, (1.80, 1.97)), U(u), 3.08)
    for u, q in ((8.15, .72), (9.85, 1.28)): n.put(win(q, 1.65, reveal=RED), u_(u), .85)
    n.put(Lou(.75, 1.65), u_(8.15), -1.2); n.put(win(1.25, 1.35, kind='fixed', reveal=RED), u_(.78), -.85)
    F = G['nb']['N']; f = G['nblo']['N']; c = F.L / 2; F.put(Group(b, 3.70, 1.75, [(-1.5, .66), (-.5, .66), (.5, .66), (1.5, .66)], [-1., 0, 1.], .2, .36, frame=WHITE_, kind='sash', bars=(1, 1), twin=0), c, 7.27)
    for q in (-1.5, 1.5): F.put(Strip(.68, 3.60, (1.78, 1.92)), c + q, 3.06); f.put(win(.76, 1.65, reveal=RED), c + q * .95, .84); f.put(Lou(.76, 1.6), c + q * .95, -1.15)
    F.put(win(1.36, .72, kind='fixed'), c, 5.93); F.put(Arched(1.40, 2.22, 1.28, 1.42), c, 3.06); f.put(win(.76, 1.65, reveal=RED), c, .84); f.put(Lou(.76, 1.6), c, -1.15); balcony(b, F)
    C, d = G['co']['NW'], G['colo']['NW']; c = C.L / 2 - .1; C.put(Strip(1.28, 3.6, (1.75, 1.92)), c, 9.5); C.put(win(1.28, 1.6), c, 7.3); C.put(win(1.28, 1.65), c, 5.0); C.put(Window(1.6, 1.15, 'round', kind='fixed', lights=(1, 1), recess=.2, frame=WHITE_, surround=('arch',), trim=LINT, rough=.03, sill=None, arch_d=.3), c, 2.95)
    d.put(door(1.5, 2.15, leaves=2, style='metal', frame=WHITE_, recess=.2, sill=None) if False else door(1.5, 2.15, leaves=2, style='metal', recess=.2), c, -1.1)
    if b.lod < 2: E = d.F.at(c, 0, 0); b.box(-2.0, 3.1, 1.95, 2.12, 0, 2.6, RUST, F=E); b.box(-2.0, 3.1, 1.45, 1.72, 2.35, 2.6, RUST, F=E); [b.box(x - .06, x + .06, -2.2, 1.5, 2.4, 2.52, RUST, F=E, bevel=0) for x in (-1.8, 2.9)]; b.box(-1.9, 3.0, -1.6, -1.1, 0, 2.7, 'concrete_smooth', F=E)
    # ---- north arm, west side
    A, a = north['W'], nlo['W']; lead = lambda q, h: Window(q, h, kind='leaded', lights=(4, 4), recess=.22, frame=WHITE_, surround=('lintel',), trim=LINT, rough=.03, sill=LINT, reveal=REV)
    for y, q in ((21.75, 1.38), (8.85, .95)):
        u = at(A, y=y); A.put(lead(q, .78), u, 12.75); A.put(Arched(q, 3.62, 2.2, 2.4), u, 8.5); A.put(win(q, 2.05), u, 5.5); A.put(Barred(q, 1.2, 6, 4), u, 3.3); a.put(Barred(q, .95, 9, 2), at(a, y=y), 1.7)
    for t in (G['ba'], G['balo']):
        up = t is G['ba']
        for ww in t.walls:
            if not ww.on or ww.L < 1.5: continue
            c = ww.L / 2 + .1
            if abs(ww.n[1]) > .9:
                if ww.n[1] > 0: ww.put(win(.8, 1.95), .95, 5.2) if up else ww.put(Barred(.78, .85, 6, 2), .8, 1.65)
                continue
            if not up: ww.put(Barred(1.36, .92, 9, 2), c, 1.6); continue
            [ww.put(lead(.78, .8), c + q, 12.8) for q in (-.66, .66)]; ww.put(win(1.36, 2.05, lights=(1, 1)), c, 5.28); ww.put(Barred(1.36, 1.22, 7, 5), c, 3.12)
            if abs(ww.n[1]) < .1: ww.put(Window(1.3, 1.25, 'round', kind='fixed', recess=.3, frame=WHITE_, surround=('arch',), trim=LINT, rough=.03, sill=LINT, arch_d=.45, reveal=REV), c, 10.7)
            else: ww.put(Arched(1.38, 4.22, 2.42, 2.64), c, 7.8); balconet(b, ww, c, 7.8, 1.5)
    T = lambda q, h: Window(q, h, kind='plate', recess=.24, fw=0, sill=None, reveal=REV)
    for i, ww in enumerate(G['tu'].walls):
        if ww.n @ arr([1, -1]) > .3 or ww.n[1] < -.5: continue
        c = ww.L / 2; ww.put(T(.27, .5), c, [15.72, 14.93]); ww.put(T(.16, .62), c, [12.85, 10.75] if i % 2 else [12.45, 10.3])
        if i % 2 == 0: ww.put(T(.24, 1.05), c, 6.2)
    # ---- north end
    E = north['N']; e = nlo['N']; X = lambda x: at(E, x=x)
    for x in (5.15, 1.05): E.put(win(1.1, 2.15, lights=(2, 1)), X(x), 10.85); E.put(win(1.1, 1.72, lights=(2, 1)), X(x), 7.5)
    E.put(Barred(1.05, .95, 7, 2), X(5.15), 5.25); E.put(win(1.05, .85, kind='fixed', lights=(3, 2)), X(1.05), 5.15)
    E.put(Group(b, 2.36, 2.95, [(0, 1.42)], [-.98, .98], .16, .34, frame=WHITE_, kind='sash', bars=(1, 1), twin=0, foot=2.0), X(-5.95), 7.85); E.put(Window(2.36, 1.24, 'round', kind='fixed', lights=(1, 1), recess=.3, frame=WHITE_, surround=('arch',), trim=LINT, rough=.03, sill=LINT, arch_d=.55, reveal=REV), X(-5.95), 10.86)
    for x, q in ((-4.75, .62), (-5.95, .86), (-7.2, .62)): E.put(Window(q, .82, kind='leaded', lights=(3, 4), recess=.22, frame=WHITE_, surround=None, sill=LINT, reveal=REV), X(x), 12.85)
    E.put(door(.92, 2.0, head='flat', style='plank', recess=.35), X(3.0), 3.6); Fd = E.F.at(X(3.0), 5.62)
    if b.lod < 2: b.plate(circle(0, 0, .66, 16, 0, 180), -.2, -.1, SMOOTH, F=Fd); b.lathe([(.66, -.1), (.66, .02), (.72, .06), (.80, .06), (.84, .0)][::-1], SMOOTH, F=Fd, seg_=20 if b.lod == 0 else 8, a0=0, a1=180, bevel=0); voussoirs(b.g, .1, .1, 'round') if False else None
    # ---- north arm, east side
    E = north['E']; e = G['b'].masses; Y = lambda y: at(E, y=y)
    for y, q in ((20.1, 1.02), (21.75, 1.12), (23.45, 1.02)): E.put(win(q, 2.3, lights=(3, 1)), Y(y), 10.65); E.put(win(q, 1.72), Y(y), 7.32)
    E.put(Barred(1.12, 1.68, 7, 3), Y(21.75), 4.35)
    for y in (20.45, 23.15): E.put(Barred(.42, 1.0, 3, 2), Y(y), 5.05)
    for m in e:
        if m.name == 'north-east-base': [m['E'].put(Window(.42, .3, kind='plate', recess=.3, fw=0, sill=None, reveal=REV), at(m['E'], y=y), 2.52) for y in (20.7, 21.55, 22.4, 23.2)]
    # ---- clerestory and apse
    for ww, xs in ((nave['S'], (4.4, 6.35, 9.2, 11.3, 14.1, 16.15, 19.0, 21.1)), (nave['N'], (9.2, 11.3, 14.1, 16.15, 19.0, 21.1))): ww.put(Window(1.14, 1.95, kind='fixed', lights=(1, 2), recess=.3, frame=DARKF, surround=('lintel',), trim=LINT, rough=.03, sill=LINT, reveal=REV), [at(ww, x=x) for x in xs], 11.05)
    for m in (nave, G['ne']):
        for ww in m.walls:
            if ww.L > 6 or ww.n[0] < .5: continue
            c = ww.L / 2
            if m is nave:
                ww.put(Group(b, 3.28, 5.62, [(-1.03, 1.22), (1.03, 1.22)], [0], .23, .46, rails=((1.68, 2.12), (2.96, 3.22)), bars=(1, 1), twin=.16, foot=.42), c, 7.4); ww.put(Barred(1.22, .82, 7, 2), [c - 1.03, c + 1.03], 3.92)
                for u, k in ((0, 1),): shaft(b, ww)
            else: ww.put(Barred(1.26, 1.3, 9, 7, True), [c - 1.03, c + 1.03], 2.42 - .85) if False else None
    for ww in G['nave'].walls:
        if ww.L < 6 and ww.n[0] > .5: grilles(b, ww)
    # ---- aisles
    N, S = M['na']['N'], M['sa']['S']; tri = lambda: Group(b, 3.55, 1.72, [(-1.335, .86), (0, .86), (1.335, .86)], [-.67, .67], .2, .4); u0 = N.L - (23.60 - 8.0); q = lambda u: u
    for u in (3.5, 8.37): N.put(tri(), u, 7.37)
    for u in (2.16, 3.52, 4.89, 7.02, 8.40, 9.76): N.put(Barred(.88, .82, 6, 2), u, 3.83); N.put(Barred(.88, .80, 6, 3, True), u, 2.86)
    if b.lod < 2: carving(b, N, 5.95, 8.3)
    for c in (2.3, 7.05, 11.85): S.put(tri(), c, 7.34); [(S.put(win(.68, .62, kind='fixed', frame=BROWN, sil=False), c + k, 4.05), S.put(win(.68, .80, kind='fixed', frame=BROWN, lint=False), c + k, 3.12)) for k in (-1.42, -.47, .47, 1.42)]
    E = M['na']['E']; four = lambda: Group(b, 4.9, 1.72, [(-2.02, .86), (-.67, .86), (.67, .86), (2.02, .86)], [-1.345, 0, 1.345], .2, .4); E.put(four(), 3.0, 7.37)
    for u in (.95, 2.3, 3.65, 5.0): E.put(Barred(.88, .82, 6, 2), u, 3.83); E.put(Barred(.88, .95, 6, 3, True), u, 2.4)
    E = M['sa']['E']; E.put(four(), 3.76, 7.37); towerdoor(b, E, 3.72)


class Lou(Window):
    """White louvred panel in the red base."""
    def __init__(s, w, h): super().__init__(w, h, recess=.14, frame=WHITE_, surround=('lintel',), trim=(RED if False else 'sandstone_red'), rough=.03, sill='sandstone_red', reveal=RED)
    def fill(s, g, lod):
        x, z = s.w / 2, -s.recess if lod < 2 else 0; g.plate(rect(-x, 0, x, s.h), z - .12, z - .1 if lod < 2 else .005, ('paint_smooth', '#8d8f8c'), sides=False, bevel=0)
        if lod == 0:
            n = int(s.h / .095); [g.box(-x, x, -.045, .045, -.004, .004, ('paint_smooth', '#c9cbc7'), F=Frame((0, (i + .5) * s.h / n, z - .03)).turn(-35, 'x'), bevel=0) for i in range(n)]


def grilles(b, w):
    """Basement windows of the apse, whose wall is a mass of its own below BASE: grille and dark glass on the face."""
    for m in b.masses:
        if m.name == 'nave-east-base':
            q = min(m.walls, key=lambda v: np.linalg.norm((v.p0 + v.p1) / 2 - (w.p0 + w.p1) / 2)); q.put(Barred(1.26, 1.0, 8, 4, True), [q.L / 2 - 1.03, q.L / 2 + 1.03], 1.82)


def shaft(b, w):
    """Corner shaft of the apse with its little capital."""
    if b.lod: return
    p = w.xy(.0, .02); b.g.lathe([(.075, 7.0), (.075, 13.2), (.1, 13.22), (.1, 13.27), (.085, 13.3), (.15, 13.62), (.16, 13.72)], SMOOTH, Frame((*p, 0)), seg_=12, bevel=0)


def carving(b, w, u, v):
    """Foliate cross between the window groups: four leafy arms round a boss."""
    from kit.parts import leaf_
    g = b.g; F = w.F.at(u, v, .0); n = 1 if b.lod else 4
    if b.lod: g.plate(rect(-.45, -.45, .45, .45), 0, .05, SMOOTH, F=F, bevel=0); return
    g.lathe([(.17, 0), (.17, .07), (.12, .10), (.06, .06), (0, .05)], SMOOTH, F, seg_=16, bevel=0)
    for i in range(4):
        G = F.turn(90 * i); [leaf_(g, G.turn(a) * Frame((0, .12, .0)), .26, h, .06, SMOOTH) for a, h in ((0, .44), (-24, .36), (24, .36), (-45, .26), (45, .26))]
        for sg in (-1, 1): t = np.linspace(0, 1, 10); r = .11 * (1 - .75 * t); q = t * 9; g.tube(np.stack([sg * (.24 + r * np.cos(q)), .36 + r * np.sin(q), np.full(10, .045)], 1), .022, SMOOTH, G, n=5)


def balconet(b, w, u, v, W, h=.55, col=('iron_black', (3.4, 2.0, 1.4))):
    """Iron guard with fans in front of a tall window."""
    if b.lod: return
    g = b.g; F = w.F.at(u, v, .02); a = W / 2; t = lambda P, r=.008: g.tube([(x, y, 0) for x, y in P], r, col, F, n=4, caps=False); t([(-a, .06), (a, .06)], .011); t([(-a, h), (a, h)], .011); k = max(2, round(W / .5))
    for i in range(k + 1): x = -a + W * i / k; t([(x, 0), (x, h + .04)], .01)
    for i in range(k):
        x = -a + W * (i + .5) / k; r = W / k * .48; t(circle(x, h - r * 1.0, r, 10, 0, 180)); t(circle(x, h - r * 1.0, r * .5, 8, 0, 180), .006); [t([(x + r * s * .5, .06), (x + r * s * .5, h - r)], .007) for s in (-2, -1, 0, 1, 2)]


def balcony(b, F):
    """Slab with an iron balustrade over the colonnade, held between two piers that weather back into the wall."""
    g = b.g; L = F.L
    if b.lod < 2: F.band([(0, 0), (.05, 0), (.10, .1), (.12, .22), (0, .25)], 9.82, mat=BLOCK)
    for a, c in ((-.02, .74), (L - .74, L + .02)):
        S = Frame((*F.xy((a + c) / 2), 9.9), (*F.n, 0), (0, 0, 1)); g.plate(arr([(-1.35, 0), (.02, 0), (.02, .75), (-.35, 1.15), (-.55, 1.5), (-1.05, 1.95), (-1.35, 2.0)]), -(c - a) / 2, (c - a) / 2, BLOCK, F=S, back=True, bevel=.02)
    balconet(b, F, L / 2, 10.05, L - 1.5, .7, WHITE_)


def towerdoor(b, w, c):
    """Broad low arch to the tower's foot: rough voussoirs, smooth splayed reveal, bronze frames, two doors."""
    g = b.g; R = 2.24; v = 1.62; h = 2.42; lod = b.lod; ring = opening_ring(2 * R, h, 'round', h - .18, [16, 6, 2][lod]); w.hole(ring, .95, SMOOTH, c, v); F = w.F.at(c, v)
    if lod < 2: voussoirs(g if False else (p := b.part()), 2 * R, h, 'round', h - .18, .85, 27, BLOCK, rough=.035); g.merge(p, F)
    BR = ('gold_leaf', (.26, .25, .27)); z = -.95; P = Polygon(ring); D = [rect(-.98 + i, .1, -.02 + i, 2.12) for i in (0, 1)]; pane = [P.buffer(-.06).intersection(sbox(-3, .42, -1.06, 3)), P.buffer(-.06).intersection(sbox(1.06, .42, 3, 3)), P.buffer(-.06).intersection(sbox(-3, .06, -1.06, .36)), P.buffer(-.06).intersection(sbox(1.06, .06, 3, .36))] + [sbox(x0, y0, x1, y1) for x0, x1 in ((-.90, -.07), (.07, .90)) for y0, y1 in ((.22, .62), (.70, 1.02), (1.10, 2.02))]
    g.plate(P.difference(shapely.unary_union(pane)), z - .06, z, BR, F=F, bevel=.004); [g.glass(q.buffer(.02), z - .04, (2 * R, h), F=F, org=(-R, 0), room=None, lit=.8, blind=.008) for q in pane if not q.is_empty]
    if lod == 0: [g.tube([(s * .10, .95, z), (s * .10, .95, z + .06), (s * .10, 1.35, z + .06), (s * .10, 1.35, z)], .012, BR, F, n=6) for s in (-1, 1)]; g.box(-.62, .62, 3.42, 3.68, -.02, .02, ('paint_smooth', '#cfcdc4'), F=F, bevel=.004)
    if lod == 0: [g.box(-.6, .6, 3.44 + i * .035, 3.455 + i * .035, .02, .03, 'metal_dark', F=F, bevel=0) for i in range(7)]


# ------------------------------------------------------------------ entrance
def porch(b, na):
    g = b.g; lod = b.lod; x0, x1, y0, y1 = 8.0, 12.95, 11.83, 18.25; m = b.mass(rect(x0, y0, x1, y1), 14.75, wall=STONE, tint=TINT, name='porch'); m.hide('W'); w = m['E']; n = m['N']; L = w.L; c = 3.15; [b.extras.append(lambda q=q: quarry.never_cull(b, q)) for q in (w, n)]
    v0, sp, R = 3.42, 6.72, 1.46; a = R + .52                                                     # floor, springing, radius, half width at the columns
    ring = arr([(-a, 0), (a, 0), (a, 5.92 - v0), (R, 5.92 - v0), *arch(2 * R, sp - v0, 'round', None, [14, 5, 2][lod]), (-R, 5.92 - v0), (-a, 5.92 - v0)]); w.hole(ring, 1.15, SMOOTH, c, v0); F = w.F.at(c, 0)
    if lod < 2:
        # arch: plain inner ring, fine radiating stones, carved hood
        N = [40, 12][lod]; g.lathe([(R, .0), (R, .03), (R + .26, .03), (R + .26, .015)][::-1], SMOOTH, F.at(0, sp), seg_=N, a0=0, a1=180, bevel=.004 if lod == 0 else 0)
        if lod == 0:
            k = 64
            for i in range(k): q0, q1 = math.pi * (i + .1) / k, math.pi * (i + .9) / k; g.plate(arr([(r * math.cos(t), r * math.sin(t)) for r, t in ((R + .27, q0), (R + .68, q0), (R + .68, q1), (R + .27, q1))]), 0, .05, SMOOTH, F=F.at(0, sp), chamfer=(.012, .02), tint=tone(g, .05))
        else: g.lathe([(R + .26, .05), (R + .68, .05)][::-1], SMOOTH, F.at(0, sp), seg_=N, a0=0, a1=180, bevel=0)
        g.lathe([(R + .68, 0), (R + .68, .08), (R + .72, .13), (R + .83, .13), (R + .86, .06), (R + .86, 0)][::-1], SMOOTH, F.at(0, sp), seg_=N, a0=0, a1=180, bevel=0)
        if lod == 0: q = b.cached(('egg',), lambda p: p.ball((0, 0, 0), .035, SMOOTH, n=6)); [g.merge(q, F.at(0, sp).turn(180 * (i + .5) / 78 - 90).at(0, R + .775, .13)) for i in range(78)]
        # impost blocks, their moulding, and the carved belt running to the corners
        for sg in (-1, 1):
            e = -c + .012 if sg < 0 else L - .62 - c; s0, s1 = sorted((sg * (R - .03), e)); g.box(s0, s1, 5.94, 6.50, -1.12, .05, SMOOTH, F=F, bevel=.01, skip='d'); g.box(s0 - (.05 if sg > 0 else 0), s1 + (.05 if sg < 0 else 0), 6.50, 6.72, -1.12, .12, SMOOTH, F=F, bevel=.03, skip='d'); g.box(s0, s1, 5.88, 5.96, -.02, .08, SMOOTH, F=F, bevel=.02, skip='d')
            if lod == 0: t = b.cached(('dart',), lambda p: p.plate(arr([(-.03, 0), (.03, 0), (.04, .1), (0, .14), (-.04, .1)]), 0, .025, SMOOTH, bevel=.008)); [g.merge(t, F.at(u, 6.54, .12)) for u in np.arange(s0 + .05, s1 - .03, .095)]
            for d in (.26, .82): column(b, *w.xy(c + sg * (R + .24), -d), 4.02, 5.90 - 4.02, .36, 'romanesque', mat=SMOOTH, base=True) if lod else pillar(b, *w.xy(c + sg * (R + .24), -d), 4.02, 5.90, .175)
            g.box(*sorted((sg * R, sg * (a + .02))), v0 - 1.0, 4.03, -1.15, .10, BLOCK, F=F, bevel=.02); g.box(*sorted((sg * (a + .0), e if sg > 0 else e)), v0 - 1.0, 3.95, -.1, .09, BLOCK, F=F, bevel=.02)
        # soffit: red panels between ribs
        if lod == 0:
            for i in range(11):
                t0, t1 = math.pi * (i + .22) / 11, math.pi * (i + .78) / 11; t = (t0 + t1) / 2; q = F.at(0, sp) * Frame(((R - .004) * math.cos(t), (R - .004) * math.sin(t), -.57), (-math.sin(t), math.cos(t), 0), (0, 0, -1)); h = R * (t1 - t0) / 2; [g.box(-h, h, y, y + .36, 0, .014, ('sandstone_red', (.8, .62, .58)), F=q, bevel=.004) for y in (-.45, .09)]
        # room behind: red walls, inner arch with the golden half round, doors of bronze and gilt
        D = 3.7; B = F.at(0, 0, -D); rw = 2.35; RR = ('sandstone_red_rockface', (.42, .36, .34))
        for sg in (-1, 1): g.plate(rect(0, v0, D - 1.1, 6.0), -.05, 0, RR, F=Frame(F.p((sg * rw, 0, -1.1 if sg < 0 else -D)), -F.A[2] if sg < 0 else F.A[2], F.A[1]), sides=False); g.plate(rect(0, 6.0, D - 1.1, 9.2), -.05, .03, SMOOTH if False else RR, F=Frame(F.p((sg * rw, 0, -1.1 if sg < 0 else -D)), -F.A[2] if sg < 0 else F.A[2], F.A[1]), sides=False)
        g.plate(sbox(-rw, v0, rw, 9.2).difference(sbox(-1.35, v0, 1.35, 6.05)).difference(Polygon(circle(0, 6.05, 1.28, 24))), -.05, 0, RR, F=B, sides=False); g.plate(rect(-rw, 0, rw, D), 0, .02, 'wood_dark' if 'wood_dark' in MATID else BROWN, F=Frame(F.p((0, 8.7, -D)), F.A[0], F.A[2]), sides=False) if lod == 0 else None
        g.plate(rect(-rw, 0, rw, D), -.05, 0, 'sandstone_red', F=Frame(F.p((0, v0 + .006, 0)), F.A[0], -F.A[2]), sides=False, tint=(.8, .7, .66)); g.lathe([(1.12, -.05), (1.12, .05), (1.2, .1), (1.42, .1), (1.44, 0)][::-1], SMOOTH, B.at(0, 6.05), seg_=28 if lod == 0 else 10, a0=0, a1=180, bevel=0); g.plate(circle(0, 6.05, 1.14, 24, 0, 180), -.12, -.1, ('gold_leaf', (.62, .6, .5)), F=B, sides=False); g.lathe([(.27, -.01), (.27, .035), (.25, .045), (.225, .03), (0, .03)], 'iron_black', B.at(0, 6.5, -.1), seg_=28 if lod == 0 else 10, bevel=0)      # dark round shield on the gold (photograph 04)
        g.plate(sbox(-1.4, v0, 1.4, 6.08).difference(sbox(-1.12, v0, -.12, 5.52)).difference(sbox(.12, v0, 1.12, 5.52)), -.2, .06, SMOOTH, F=B, bevel=.012)
        if lod == 0: b.letters(B.at(0, 5.66, .062), 'URIS LIBRARY', .21, font='serif', mat=('gold_leaf', (.6, .55, .45))); [g.box(x - .11, x + .11, v0, 5.5, .06, .1, SMOOTH, F=B, bevel=.02) for x in (-1.26, 0, 1.26)]
        for x in (-.62, .62): O = sbox(x - .5, v0 + .02, x + .5, 5.52); I = sbox(x - .40, v0 + .30, x + .40, 5.40); g.plate(O.difference(I), -.18, -.12, 'gold_leaf', F=B, bevel=.006, tint=(.27, .24, .19)); g.glass(I.buffer(.03), -.15, (.8, 1.9), F=B, org=(x - .4, v0 + .3), lit=1., blind=.008); lod == 0 and g.box(x - .38, x + .38, 4.42, 4.46, -.12, -.06, 'gold_leaf', F=B, tint=(.6, .55, .45), bevel=.006)
        lantern(b, F.at(0, 0, -1.6)); b.walk([w.xy(c - rw, -D), w.xy(c + rw, -D), w.xy(c + rw, 0), w.xy(c - rw, 0)], v0)
    # corner pilasters of smooth stone
    if lod < 2:
        for ww, U in ((w, (0.0, L - .62)), (n, (0,))):
            for i, u in enumerate(U):
                z = 3.3 if ww is w and u else 9.95 if ww is w else 3.3
                while z < 13.93:
                    h = min(g.rng.choice([.3, .34, .4, .46]), 13.93 - z); g.box(u, u + .62, z + .003, z + h - .003, -.1, .045, SMOOTH, F=ww.F, bevel=.005, skip='d', tint=tone(g, .06)); z += h
                g.box(u - .02, u + .64, 13.02, 13.3, -.1, .10, SMOOTH, F=ww.F, bevel=.03, skip='d'); leaves(b, ww.F.at(u + .31, 13.95, .05), .60, .64); leaves(b, ww.F.at(u + .31, 13.03, .10), .62, .26)
        for ww, u0, u1 in ((w, .62, L - .62), (n, .62, n.L)):
            ww.band([(0, 0), (.05, 0), (.06, .08), (.05, .1), (.05, .28), (.12, .30), (.13, .36), (0, .38)], 10.12, u0, u1, mat=SMOOTH); ww.band([(0, 0), (.03, 0), (.03, .14), (.14, .16), (.15, .22), (0, .24)], 13.62, u0, u1, mat=SMOOTH); ww.band([(0, 0), (.09, .02), (.13, .1), (.12, .28), (.05, .33), (0, .33)], 10.48, u0, u1, mat=BLOCK)
            if lod == 0: b.blocks_along([ww.xy(u0 + .02), ww.xy(u1)], False, 10.23, SMOOTH, None, step=.15, w=.08, h=.13, d=.06, out=.05); b.blocks_along([ww.xy(u0 + .02), ww.xy(u1)], False, 13.67, SMOOTH, None, step=.13, w=.07, h=.09, d=.07, out=.03)
        frieze(b, w, .64, L - .64); g.plate(rect(.62, 13.88, n.L, 14.02), 0, .03, SMOOTH, F=n.F)
    P = [(0, 0), (.04, 0), (.05, .16), (.12, .2), (.14, .3), (.30, .33), (.31, .52), (.40, .60), (.42, .68), (0, .74)]; m.band(P, 14.68, mat=SMOOTH, over=True, lod=2, sides=['E', 'N', 'S']); m.band([(0, .70), (.44, .68), (.45, .72), (0, .78)], 14.68, mat=('copper_patina', (.5, .55, .55)), over=True, lod=1, sides=['E', 'N', 'S'])
    b.g.sweep([(8.4, y0), (x1, y0), (x1, y1), (8.4, y1)], [(-.12, 0), (-.03, 0), (-.03, .68), (-.12, .68)], 'metal_dark', z=14.7); b.box(x0, x1 - .02, y0 + .02, y1 - .02, 14.7, 15.08, 'lead', skip='d'); 
    if lod == 0:
        r = g.rng
        for i in range(46):
            u, v = r.uniform(.7, 4.6), r.uniform(8.6, 9.7); P = [(u, v)]
            for _ in range(int(r.integers(5, 11))): u, v = u + r.uniform(.10, .24), v + r.uniform(-.02, .10); P.append((u, v))
            P = [q for q in P if .65 < q[0] < L - .65 and q[1] < 10.1 and math.hypot(q[0] - c, q[1] - sp) > R + .92]
            if len(P) > 2: g.tube([(a_, b_, .035) for a_, b_ in P], .0045, ('wood_weathered', (.5, .42, .36)), w.F, n=3, caps=False); [g.tube([(a_, b_, .035), (a_ + r.uniform(-.05, .09), b_ - r.uniform(.04, .12), .03)], .003, ('wood_weathered', (.5, .42, .36)), w.F, n=3, caps=False) for a_, b_ in P]
    # three windows between columns
    G = Group(b, 5.06, 2.30, [(-1.92, 1.06), (0, 1.22), (1.92, 1.06)], [-1.05, 1.05], .19, .62, frame=WHITE_, kind='sash', bars=(1, 1), twin=.17, top=.42, sil=False); w.put(G, L / 2, 10.80)
    for x in (-2.44, 2.44) if lod < 2 else (): column(b, x, .15, 0, 1.88, .19, 'romanesque', mat=SMOOTH, F=w.F.at(L / 2, 10.8) * UP, g=g)
    if lod == 0:
        for x in (-2.44, -1.05, 1.05, 2.44): h = .52 if abs(x) < 2 else .3; g.box(x - h, x + h, 12.68, 13.10, -.4, .0, SMOOTH, F=w.F.at(L / 2, 0), bevel=.02); [(g.ball((x + s * (h + .03), 12.93, .02), .075, SMOOTH, F=w.F.at(L / 2, 0), n=10, squash=1.35), g.ball((x + s * (h + .01), 13.0, -.02), .095, SMOOTH, F=w.F.at(L / 2, 0), n=9), g.ball((x + s * (h + .02), 12.80, .0), .05, SMOOTH, F=w.F.at(L / 2, 0), n=7), g.box(x + s * h - .06, x + s * h + .12 * s, 12.86, 13.1, -.4, -.03, SMOOTH, F=w.F.at(L / 2, 0), bevel=.02)) for s in ((-1, 1) if abs(x) < 2 else (1,) if x < 0 else (-1,))]
    n.put(Group(b, 3.5, 2.30, [(-.88, .98), (.88, .98)], [0], .19, .62, frame=WHITE_, kind='sash', bars=(1, 1), twin=.17, top=.42, sil=False), 2.62, 10.80); [column(b, 2.62 * 0 + x, .15, 0, 1.88, .19, 'romanesque', mat=SMOOTH, F=n.F.at(2.62, 10.8) * UP, g=g) for x in ((-1.62, 1.62) if lod < 2 else ())]; [g.box(x - h, x + h, 12.68, 13.10, -.4, 0, SMOOTH, F=n.F.at(2.62, 0), bevel=.02) for x, h in (((-1.62, .3), (0, .5), (1.62, .3)) if lod == 0 else ())]
    n.put(Group(b, 2.05, .85, [(-.77, .34), (-.26, .34), (.26, .34), (.77, .34)], [-.51, 0, .51], .15, .34, frame=BROWN, bars=(1, 1), twin=0), 2.6, 5.05)
    # steps: a wide lower flight, a landing, the narrow upper one
    T = STEP; k = 8; gz = 2.1; r = .165; P0 = Frame((*w.xy(c, .10), 3.42), (*w.d, 0), (*(-w.n), 0)); up = 4; b.steps(P0, 2 * R + .02, up, r, .34, T); Q = Frame((*w.xy(c + .1, .10 + .34 * up), 3.42 - up * r), (*w.d, 0), (*(-w.n), 0)); W = 6.6
    if lod < 2: g.box(-W / 2, W / 2, -1.0, .34 * up + .1, -.9, 0, T, F=Q, bevel=.012, skip='d')
    b.steps(Q.at(0, -1.0), W, k - up, r, .36, T); g.box(-W / 2 + .02, W / 2 - .02, -1.0 - .36 * (k - up) + .03, -.9, -1.4, -r * (k - up) + .02, T, F=Q, skip='du', bevel=0)
    if lod == 0:
        A = lambda o, z: (*w.xy(c, o), z); z1 = 3.42 - up * r; e = .1 + .34 * up; BZ = 'bronze_patina'; pts = [A(-.1, 3.42), A(e - .05, z1), A(e + .95, z1), A(e + 1.0 + .36 * (k - up), gz)]; g.tube([(x, y, z + .92) for x, y, z in pts], .024, BZ, n=8); [g.tube([p, (p[0], p[1], p[2] + .92)], .018, BZ, n=6) for p in map(arr, pts)]


def pillar(b, x, y, z0, z1, r):
    """Polished granite shaft on a smooth base, leaf capital."""
    from kit.parts import base_, capital
    g = b.g; F = Frame((x, y, z0)); h = z1 - z0; hb = base_(g, 'romanesque', r, 0, SMOOTH, F); hc = .85 * 2 * r; g.lathe([(r, hb), (r * .96, h - hc)], ('granite_polished' if 'granite_polished' in MATID else 'granite_grey', (.30, .32, .33)), F, seg_=24, bevel=0); capital(g, 'romanesque', r * .96, h - hc, SMOOTH, F)


def lantern(b, F):
    if b.lod: return
    g = b.g; I = 'iron_black'; f = Frame(F.p((0, 6.85, 0))); g.lathe([(.02, -.42), (.06, -.38), (.05, -.32), (.20, -.22), (.27, -.05), (.25, .06), (.29, .08), (.29, .12), (.1, .14)], I, f, seg_=12, bevel=0); g.tube([(0, 0, .1), (0, 0, 2.1)], .012, I, f, n=5)
    for i in range(6): a = TAU * i / 6; c, s = math.cos(a), math.sin(a); g.tube([(c * .28, s * .28, .1), (c * .42, s * .42, .02), (c * .44, s * .44, .12)], .01, I, f, n=5); g.ball((c * .44, s * .44, .19), .055, ('paint_smooth', '#ffe2a8'), f, n=8); g.tube([(c * .25, s * .25, .1), (0, 0, .9)], .006, I, f, n=4)
    b.lamp(*f.o, 1.2)


def carve(b, F, w, h, strokes, bosses=(), cell=.013, depth=.055, margin=.03):
    """Carved panel as one height field: rounded ribs along strokes [(points, r0, r1)], raised round bosses (x, y, r), a sunk ground between."""
    X, Y = np.meshgrid(np.linspace(0, w, max(8, int(w / cell))), np.linspace(0, h, max(6, int(h / cell)))); Z = np.zeros_like(X)
    for P, r0, r1 in strokes:
        P = arr(P); T = np.linspace(0, 1, len(P)); lo, hi = P.min(0) - r0 * 1.2, P.max(0) + r0 * 1.2; k = (X > lo[0]) & (X < hi[0]) & (Y > lo[1]) & (Y < hi[1])
        if not k.any(): continue
        q = np.stack([X[k], Y[k]], 1); A, B = P[:-1], P[1:]; d = B - A; s = np.clip(((q[:, None] - A) * d).sum(2) / np.maximum((d * d).sum(1), 1e-9), 0, 1); D = np.linalg.norm(q[:, None] - A - s[..., None] * d, axis=2); m = D.argmin(1); r = r0 + (r1 - r0) * (T[m] + s[np.arange(len(m)), m] * (T[1] if len(T) > 1 else 0)); Z[k] = np.maximum(Z[k], depth * np.sqrt(np.clip(1 - (D.min(1) / np.maximum(r, 1e-4)) ** 2, 0, 1)) * np.clip(r / r0 + .25, 0, 1))
    for x, y, r in bosses: D = np.hypot(X - x, Y - y); Z = np.where(D < r + .03, 0, Z); Z = np.maximum(Z, np.where(D < r, depth * (.72 + .5 * np.sqrt(np.clip(1 - (D / r) ** 2, 0, 1))), 0)); 
    e = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y)); Z = np.where(e < margin, depth * 1.05, Z); b.g.skin(np.stack([X, Y, Z], 2), SMOOTH, F, closed=False, w=.45 if False else .5)


def scroll(x, y, R, s, turn, up, leafy=True):
    """A vine winding into (x, y), a comb of leaves along its outside."""
    t = np.linspace(0, 1, 44); r = R * (1 - .86 * t); a = up + s * t * turn * TAU; P = np.stack([x + r * np.cos(a), y + r * np.sin(a)], 1); S = [(P, .031, .016)]
    if leafy:
        for i in range(2, 34, 2):
            o = arr([math.cos(a[i]), math.sin(a[i])]); q = arr([-o[1], o[0]]) * s; n = R * (.30 - .15 * t[i]); S.append((arr([P[i] - o * .01, P[i] - o * n * .55 + q * n * .5, P[i] - o * n * .75 + q * n * 1.0]), .026, .008))
    S.append((arr([(x - .02, y), (x + .02, y)]), .035, .035)); return S


def frond(x, y, a, L, w=.028):
    """Curling acanthus frond with side lobes."""
    t = np.linspace(0, 1, 9); b_ = a + .9 * t ** 2 * (1 if math.cos(a) > 0 else -1); P = arr([x, y]) + np.cumsum(np.stack([np.cos(b_), np.sin(b_)], 1) * L / 8, 0); S = [(P, w, w * .45)]
    for i in (2, 3, 4, 5, 6):
        for g_ in (-1, 1): q = b_[i] + g_ * .75; S.append((arr([P[i], P[i] + arr([math.cos(q), math.sin(q)]) * L * .2 * (1 - i / 9)]), w * .62, w * .2))
    return S


def leaves(b, F, w, h):
    """Corner block: a symmetrical bush of fronds under two volutes."""
    if b.lod: b.g.plate(rect(-w / 2, 0, w / 2, h), 0, .03, SMOOTH, F=F, bevel=0) if b.lod == 1 else None; return
    S = [(arr([(w / 2, .04), (w / 2, h * .8)]), .022, .012)]
    for s in (-1, 1):
        for x, y, a, L in ((.02, .06, 88, .30), (.05, .05, 68, .33), (.08, .05, 48, .30), (.10, .05, 24, .22), (.03, .26, 60, .24)): S += [(P * [s, 1] + [w / 2, 0], r0, r1) for P, r0, r1 in frond(x, y, rad(a), L, .034)]
        S += [(P * [s, 1] + [w / 2, 0], r0, r1) for P, r0, r1 in scroll(w * .27, h * .80, .085, 1, 1.4, math.pi, False)]
    carve(b, F.at(-w / 2, 0, .004), w, h, S, cell=.016)


def frieze(b, w, u0, u1, v=13.93, h=.66):
    """Three medallions between leafy scrolls, positions read off the photograph."""
    g = b.g; F = w.F.at(u0, v, .018); W = u1 - u0; k = W / 5.18
    if b.lod: g.plate(rect(0, 0, W, h), 0, .03, SMOOTH, F=F, bevel=0); return
    M = [.69, 2.54, 4.39]; S = []; y = h / 2
    for x, R, s, up in ((.21, .20, 1, math.pi), (1.20, .235, -1, math.pi / 2), (1.77, .235, 1, -math.pi / 2), (3.31, .235, -1, -math.pi / 2), (3.88, .235, 1, math.pi / 2), (4.95, .20, -1, 0)): S += [(P * [k, 1], a, c) for P, a, c in scroll(x, y, R, s, 1.75, up)]
    for a, c in ((1.0, 1.98), (3.1, 4.1)): x = np.linspace(a, c, 30); S.append((np.stack([x * k, y + .235 * np.sin((x - a) / (c - a) * TAU) * 1.0], 1), .022, .022))
    for x, sg in ((2.2, -1), (2.88, 1), (.98, 1), (4.10, -1), (.42, -1), (4.68, 1)):
        for a, L in ((60, .27), (-60, .27), (25, .2), (-25, .2)): S += frond(x * k, y + (.03 if a > 0 else -.03), rad(a if sg > 0 else 180 - a), L, .032)
    for x in np.arange(.12, 5.1, .19):
        for sg in (-1, 1): S += frond(x * k, y + sg * (h / 2 - .05), rad(90 * -sg + g.rng.uniform(-50, 50)), .13, .024)
    carve(b, F, W, h, S, [(m * k, y, .235) for m in M], cell=.021)
    for m, q in zip(M, ('AD', 'SH', 'CU')): b.letters(F.at(m * k, y - .08, .066), q, .16, font='uncial')


# ------------------------------------------------------------------ roofscape, stairs, pipes
def chimneys(b, r, rn, rs):
    """Square stacks with a honeycomb of square flue holes under a plain top."""
    for x, y, top, on in ((-2.05, 19.2, 23.3, rn), (-1.95, 14.6, 23.4, rn), (-9.95, 2.05, 23.4, r), (-10.35, -4.45, 23.6, r), (-5.95, -7.95, 23.4, rs)):
        m = b.chimney(x, y, 1.15, .95, top, on=on, cap='flat', trim=LINT, tint=(.62, .60, .54), band=False)
        if b.lod == 0:
            for w in m.walls:
                for i in range(int(w.L / .24)): [b.box(-.065, .065, -.075, .075, -.01, .004, ('metal_dark', (.25, .25, .25)), F=w.F.at((i + .5) * w.L / int(w.L / .24), top - .22 - j * .27), bevel=0) for j in (0, 1)]


def stairs(b):
    """North door: porch with a pierced stone parapet, steps to the east, low walls; the ivy-covered terrace block."""
    m = b.mass(rect(-10.2, 25.0, -1.35, 31.2), 5.0, wall=STONE, tint=(.62, .62, .57), name='terrace'); m.hide('S'); m.cap(5.04, 'concrete_paving' if 'concrete_paving' in MATID else 'concrete_smooth'); m.band([(-.1, 0), (.07, 0), (.07, .14), (-.35, .16)], 5.0, mat=BLOCK, over=True)
    if b.lod == 2: return
    g = b.g; D = (.62, .62, .6); g.box(1.9, 4.6, 25.2, 26.9, .5, 3.58, BLOCK, skip='d', tint=D, bevel=.03); b.walk(rect(1.9, 25.2, 4.6, 26.9), 3.58)
    for x0, x1, y0, y1 in ((1.9, 4.6, 26.7, 26.95), (1.75, 2.0, 25.2, 26.95)):
        g.box(x0, x1, y0, y1, 3.58, 3.78, BLOCK, tint=D); g.box(x0 - .03, x1 + .03, y0 - .03, y1 + .03, 4.3, 4.48, BLOCK, tint=D); n = max(4, int(max(x1 - x0, y1 - y0) / .36)); [g.box(*(lerp(x0, x1, (i + .5) / n) - .09, lerp(x0, x1, (i + .5) / n) + .09, y0 + .03, y1 - .03) if x1 - x0 > 1 else (x0 + .03, x1 - .03, lerp(y0, y1, (i + .5) / n) - .09, lerp(y0, y1, (i + .5) / n) + .09), 3.76, 4.32, BLOCK, tint=D, bevel=.02) for i in range(n)]
    gz = b.ground(7.0, 26); k = max(2, int(round((3.58 - gz) / .17))); b.steps(Frame((4.6, 26.0, 3.58), (0, 1, 0), (-1, 0, 0)), 1.4, k, (3.58 - gz) / k, .33, like('limestone_smooth', (.10, .085, .08)))


def pipes(b, G):
    """Square brown downpipes, counted in the photographs."""
    at = lambda w, x=None, y=None: ((arr([x if x is not None else w.p0[0], y if y is not None else w.p0[1]]) - w.p0) @ w.d); M = G['M']; nv, no = G['nave'], G['north']
    L = [(M['na']['N'], 1.07, 10.1), (M['sa']['S'], 15.0, 10.1), (no['N'], at(no['N'], x=-.3), 14.6), (no['E'], at(no['E'], y=22.62), 14.6), (nv['N'], at(nv['N'], x=-23.9), 14.6), (no['W'], at(no['W'], y=20.35), 14.6)]
    for w in nv.walls:
        if w.L < 6 and w.n[0] > .5 and abs(w.n[1]) < .1: L += [(w, .52, 14.6), (w, w.L - .45, 14.6)]
    if b.lod < 2:
        for w in (nv['N'], nv['S']): u = at(w, x=22.75); b.box(u - .065, u + .065, 10.75, 14.5, .04, .16, BROWN, F=w.F, bevel=.01); b.box(u - .12, u + .12, 14.2, 14.5, .03, .27, BROWN, F=w.F, bevel=.02)
    for w, u, top in L:
        if b.lod == 2: continue
        v0 = b.ground(*w.xy(u, .3)); b.box(u - .065, u + .065, v0 + .1, top - .1, .04, .16, BROWN, F=w.F, bevel=.01)
        if b.lod == 0: b.box(u - .12, u + .12, top - .4, top - .12, .03, .27, BROWN, F=w.F, bevel=.02); b.box(u - .065, u + .065, v0 + .04, v0 + .17, .04, .32, BROWN, F=w.F, bevel=.01); [b.box(u - .1, u + .1, v - .03, v + .03, .0, .175, BROWN, F=w.F, bevel=.004) for v in np.arange(v0 + 1.2, top - .6, 2.3)]


def terrace(b):
    """South terrace: curved wall of pale split stone with a smooth coping, stone paving, three planters, the stair beside the tower."""
    g = b.g; PALE = ('limestone_rockface', (1., .97, .92)); C = [(-8.75, -21.4), (-8.65, -24), (-8.45, -26.6), (-7.95, -28.9), (-7.0, -30.8), (-5.7, -32.2), (-4.1, -33.3), (-2.3, -33.95), (-.4, -34.2), (16.6, -34.2)]; z = 2.46; top = 3.22
    P = arr(C) if b.lod == 2 else np.concatenate([_smooth(arr(C[:9]), 3 if b.lod == 0 else 1), arr(C[9:])]); I = offset(P, -.5, closed=False); m = b.mass(np.concatenate([P, I[::-1]]), top, bottom=-2.0, wall=PALE[0], tint=PALE[1], name='terrace-wall', smooth=True, rough=False); CO = like('limestone_smooth', (.27, .27, .26))
    b.sweep(P, [(-.56, 0), (.06, 0), (.06, .11), (-.56, .13)], CO, z=top); e = b.mass(rect(16.12, -28.9, 16.63, -22.4), 3.0, bottom=-.5, wall=PALE[0], tint=PALE[1], name='terrace-east'); b.box(16.04, 16.66, -28.96, -22.3, 3.0, 3.12, CO); b.mass(rect(16.63, -22.95, 18.5, -22.45), 3.0, bottom=-.5, wall=PALE[0], tint=PALE[1], name='terrace-return'); b.box(16.66, 18.5, -23.01, -22.39, 3.0, 3.12, CO); b.mass(rect(16.08, -34.28, 16.72, -33.6), 3.3, bottom=-.5, wall=PALE[0], tint=PALE[1], name='terrace-pier').cap(3.4, CO)
    if b.lod < 2:
        F = [w for w in m.walls if abs(w.n[1] + 1) < .01][-1]; u = lambda x: x - F.p0[0]; F.put(Curt(3.9, 1.65), u(3.0), -.45); F.put(door(1.05, 2.1, style='metal', leaves=1, recess=.12), u(6.3), -.85)
    A = Polygon(np.concatenate([I, [(16.6, -34), (16.6, -22.6), (18.42, -22.6), (18.42, -15.2), (3.5, -15.2), (3.5, -21.5), (-8.5, -21.5)]])).buffer(0); A = A.difference(sbox(-6.2, -22.45, -.2, -21)).buffer(-.02, join_style='mitre'); g.prism(A, z - .3, z - .012, ('concrete_smooth', (.45, .43, .4)), bevel=0, corner=0)
    b.walk(A, z); q = [rect(1.0, -28.1, 3.6, -24.4), rect(5.6, -28.1, 8.2, -24.4), rect(11.4, -28.1, 14.0, -24.4)]
    if b.lod == 0:
        r = g.rng; cols = [(.27, .27, .27), (.33, .29, .22), (.22, .24, .26), (.36, .32, .25), (.30, .25, .20)]; y = -34.0; hole = shapely.unary_union([sbox(*k[0], *k[2]) for k in q])
        while y < -15.3:
            h = r.choice([.45, .6, .75, .9]); x = -9 + r.uniform(-.5, 0)
            while x < 18.5:
                w = r.uniform(.6, 1.5); s = sbox(x + .006, y + .006, x + w - .006, y + h - .006).intersection(A).difference(hole); c = arr(cols[r.integers(5)]) * r.uniform(.85, 1.12)
                [g.plate([k], z - .02, z + r.uniform(-.002, .002), like('flagstone_cleft', c), sides=False, bevel=0, w=.4) for k in polys(s) if abs(area(k[0])) > .02]; x += w
            y += h
    for k in q if b.lod < 2 else ():   # planters: smooth grey stone, corners cut
        k = tidy(soften(k, .0)[0]); x0, y0, x1, y1 = bbox(k); O = arr([(x0 + .5, y0), (x1 - .5, y0), (x1, y0 + .5), (x1, y1), (x0, y1), (x0, y0 + .5)]); G = like('limestone_smooth', (.23, .235, .24)); g.sweep(O, [(0, 0), (0, .58), (.05, .6), (.05, .7), (-.35, .7), (-.35, .45)], G, z=z - .02, closed=True); g.prism(offset(O, -.3), z, z + .56, 'mulch', bevel=0, sides=False, corner=0)
    b.steps(Frame((16.6, -31.25, z), (0, 1, 0), (-1, 0, 0)), 4.6, 8, .165, .34, 'granite_grey')
    if b.lod == 0:
        for y in (-33.3, -31.25, -29.2): L = arr([(16.4, y, z), (16.6, y, z), (19.3, y, z - 1.32), (19.6, y, z - 1.32)]); g.tube(L + [0, 0, .9], .022, 'iron_black', n=8); [g.tube([v, v + [0, 0, .9]], .018, 'iron_black', n=6) for v in L[[1, 2]]]


def _smooth(P, k):
    """Round a polyline by corner cutting, ends kept."""
    for _ in range(k): Q = np.concatenate([P[:1], np.stack([P[:-1] * .75 + P[1:] * .25, P[:-1] * .25 + P[1:] * .75], 1).reshape(-1, 2), P[-1:]]); P = Q
    return P[np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > .05]] if k else P


class Curt(Opening):
    """Broad aluminium louvre in the terrace wall."""
    def __init__(s, w, h): s.w, s.h = w, h
    def cuts(s, lod): return [Cut(rect(-s.w / 2, 0, s.w / 2, s.h), .35, 0, LINT)]
    def draw(s, g, lod):
        x, h, A = s.w / 2, s.h, ('aluminium', '#9b9f9f'); g.plate(rect(-x, 0, x, h), -.35, -.33 if lod < 2 else .01, ('metal_dark', (.4, .4, .4)), sides=False, bevel=0)
        if lod == 2: return
        g.plate(sbox(-x, 0, x, h).difference(sbox(-x + .06, .06, x - .06, h - .06)), -.12, .02, A, bevel=.005); [g.box(-x, x, -.09, .09, -.006, .006, A, F=Frame((0, .16 + i * .27, -.05)).turn(-32, 'x'), bevel=0) for i in range(6)]


def glasshouse(b, bw):
    """Brown steel and bronze glass (1982). A strip of glass slopes in one line from the arch in the west bay to the front of an eight-sided pavilion, a little wider at the foot; the pavilion's side roofs
    rise to a level bar on the strip's edge. Eave, glass and concrete heights from three photographs of 2010, terrain and lidar; roof type, sill, white ring and columns from the views of October 2018."""
    g = b.g; lod = b.lod; BR = ('aluminium', '#5a4a3f'); PAINT = ('paint_smooth', '#d9dbd6'); yc = -1.69; xb = -25.44; cx, R = -32.60, 2.95; xf, xe, HF = -35.55, -29.65, 1.20; ze, z0, zt, zb = .75, -.40, 1.76, .68; zr = lambda x: ze + (x - xf) * (4.66 - ze) / (xb - xf); hy = lambda x: lerp(HF, .82, (x - xf) / (xb - xf)); xa, xt = -32.90, -31.40
    bar = lambda a, c, r=.045: g.tube([a, c], r, BR, square=True, n=4, caps=False); mid = lambda p, q, t=.5: tuple(lerp(arr(p), arr(q), t))
    def bolts(a, c, up=(0, 0, .06), step=.27):
        a, c = arr(a) + up, arr(c) + up; n = int(np.linalg.norm(c - a) / step); bolt = b.cached(('bolt',), lambda p: p.ball((0, 0, 0), .013, 'aluminium', n=4)); [g.merge(bolt, Frame(tuple(lerp(a, c, (k + .5) / n)))) for k in range(n)] if lod == 0 else None
    def pane(P, out=(0, 0, 1), tint=None):
        P = arr(P); n = unit(np.cross(P[1] - P[0], P[-1] - P[0]))
        if n @ arr(out) < 0: P = P[::-1]; n = unit(np.cross(P[1] - P[0], P[-1] - P[0]))
        x = unit(P[1] - P[0]); F = Frame(P[0], x, np.cross(n, x)); Q = (P - P[0]) @ F.A.T; lo, hi = Q[:, :2].min(0), Q[:, :2].max(0); see.clear(b, F, ccw(Q[:, :2]), tint=tint) if lod < 2 else g.glass(ccw(Q[:, :2]), 0, tuple(hi - lo), F=F, org=tuple(lo), lights=(1, 1), lit=.6, blind=.008)
    O = arr([(xf, yc - HF), (xa, yc - R), (xt, yc - R), (xe, yc - HF), (xe, yc + HF), (xt, yc + R), (xa, yc + R), (xf, yc + HF)]); b.solid(O, -2, zt)      # not a regular octagon: long front diagonals, short sides
    for i in range(len(O)):      # the sides; the one that opens to the stair stays free
        p0, p1 = O[i], O[(i + 1) % len(O)]; F = Frame.wall(p0, p1); L = np.linalg.norm(p1 - p0); q = rect(0, z0, L, ze)
        if p0[0] > xe - .01 and p1[0] > xe - .01: continue
        see.clear(b, F, q) if lod < 2 else g.glass(q, 0, (L, ze - z0), F=F, org=(0, z0), lights=(1, 1), lit=1., blind=.008)
    # base: concrete that deepens down the slope, a dark tarred foot, the bronze sill
    g.prism(offset(O, .02), -2.6, z0 - .16, 'concrete_board', bevel=.02); g.prism(offset(O, .07), -2.6, -1.37, ('metal_dark', (.35, .35, .36)), bevel=.01); g.sweep(O, [(-.1, -.17), (.13, -.17), (.14, -.05), (.03, 0), (-.1, 0)], BR, z=z0, closed=True, bevel=.006)
    # inside: white floor ring round the well of the stair, drum, columns with braces
    if lod < 2:
        g.plate(Polygon(O).difference(Polygon(circle(cx, yc, 1.75, 32 if lod == 0 else 12))), z0 - .03, z0 + .015, PAINT, bevel=0, sides=False); g.lathe([(1.75, z0 + .01), (1.75, -2.4)][::-1], PAINT, Frame((cx, yc, 0)), seg_=32 if lod == 0 else 12, bevel=0); g.prism(circle(cx, yc, 1.75, 16), -2.45, -2.4, ('paint_smooth', '#6d6a64'), bevel=0, sides=False); g.lathe([(.78, -2.4), (.78, z0 - .02), (.66, z0 - .02), (.66, -2.4)], PAINT, Frame((cx + .25, yc, 0)), seg_=24 if lod == 0 else 8, bevel=0)
    if lod == 0:
        g.tube([(cx + 1.62 * math.cos(q), yc + 1.62 * math.sin(q), z0 + .48) for q in np.linspace(.6, 5.6, 26)], .02, 'aluminium', n=6)
        for q in O: k = q + (arr([cx, yc]) - q) * .13; g.tube([(*k, z0), (*k, ze - .28), (*(k + (arr([cx, yc]) - k) * .36), ze + .22)], .065, PAINT, n=10)
    C = {(sg, i): (x, yc + sg * y, ze) for sg in (-1, 1) for i, x, y in ((0, xf, HF), (1, xa, R), (2, xt, R), (3, xe, HF))}; low = lambda q: (q[0], q[1], z0)
    for sg in (-1, 1):
        A, T = (xa, yc + sg * hy(xa), zt), (xt, yc + sg * hy(xt), zt); c0, c1, c2, c3 = [C[sg, i] for i in range(4)]
        [pane(q, tint=(.46, .46, .48)) for q in ([c0, c1, A], [c1, c2, T, A], [c2, c3, T])]      # the pavilion's roof is grey glass
        if lod < 2:
            for q in (c0, c1, c2, c3): bar(low(q), q, .062)
            for p, q in ((c0, c1), (c1, c2), (c2, c3)): bar(p, q, .085); bolts(p, q, (0, 0, .09)); bar(low(p), low(q), .035)
            for p, q in ((c1, A), (c2, T), (A, T), (c3, T)): bar(p, q, .05); bolts(p, q)
            bar(mid(c1, A), mid(c2, T), .028); bar(mid(c1, c2), mid(A, T), .024); bar(mid(c0, c1), mid(c1, A), .024); bar(mid(c1, A), mid(c0, A), .028); bar(mid(c2, T), mid(c3, T), .028)
        # stair wall above the side roof and on to the building
        out = (0, sg, 0); pane([A, T, (xt, T[1], zr(xt))] if zr(xa) <= zt + .03 else [A, T, (xt, T[1], zr(xt)), (xa, A[1], zr(xa))], out, see.BRONZE); X = [xt, xt + 2.1, xt + 4.2, xb] if lod < 2 else [xt, xb]
        for x0, x1 in zip(X[:-1], X[1:]):
            a_, c_ = (x0, yc + sg * hy(x0)), (x1, yc + sg * hy(x1)); pane([(*a_, zb), (*c_, zb), (*c_, zr(x1)), (*a_, zr(x0))], out, see.BRONZE)
            if lod < 2: bar((*a_, zb), (*a_, zr(x0)), .05); bar((*a_, zb), (*c_, zb), .055); bolts((*a_, zb), (*a_, zr(x0)), (0, sg * .055, 0))
        e0, e1 = (xf, yc + sg * hy(xf), ze), (xb, yc + sg * hy(xb), zr(xb))
        if lod < 2: bar(e0, e1, .07); bolts(e0, e1, (0, 0, .075)); bar((xb, e1[1], .5), e1, .06); K = yc + sg * (hy(-28) + .02); g.plate(arr([(xb, zb - .06), (xt + 1.4, zb - .06), (xt + .2, z0 - .5), (xt + .2, -2.2), (xt + 1.1, -2.2), (xb - 1.9, .18), (xb, .18)]), -.06, .06, 'concrete_board', F=Frame((0, K, 0), (1, 0, 0), (0, 0, 1)), back=True)
    if lod < 2: bar(C[-1, 0], C[1, 0], .095); bolts(C[-1, 0], C[1, 0], (0, 0, .1)); bar(low(C[-1, 0]), low(C[1, 0]), .035)
    if lod < 2:
        xs, n = xb - 2.4, 7; dz = (.68 - z0) / n; g.box(xs, xb, yc - .80, yc + .80, .56, .684, 'concrete_smooth', bevel=0)
        for i in range(n if lod == 0 else 0): g.box(xs - .30 * (i + 1), xs - .30 * i + .02, yc - .72, yc + .72, .68 - dz * (i + 1) - .10, .68 - dz * (i + 1), ('concrete_smooth', (.85, .84, .8)), bevel=.008)
        if lod: g.plate(arr([(xs, .68), (xs - .3 * n, z0), (xs - .3 * n, z0 - .1), (xs, .56)]), -.72, .72, 'concrete_smooth', F=Frame((0, yc, 0), (1, 0, 0), (0, 0, 1)), back=True)
        for s in (-1, 1):
            g.tube([(xb - .1, yc + s * .62, 1.58), (xs, yc + s * .62, 1.58), (xs - .3 * n, yc + s * .62, z0 + .9)], .022, 'aluminium', n=6)
            for x in (xb - .30, xs + .1, xs - 1.9): g.tube([(x, yc + s * (hy(x) - .16), .6 if x > xs else z0), (x, yc + s * (hy(x) - .16), zr(x) - .12)], .06, PAINT, n=10 if lod == 0 else 5)
        W = bw['W'].F.at(bw['W'].L / 2, 0, -.46); WD = ('wood_door', (1., .95, .9)); g.plate(sbox(-.72, .69, .72, 3.0).difference(sbox(-.56, .95, -.05, 2.8)).difference(sbox(.05, .95, .56, 2.8)), 0, .06, WD, F=W, bevel=.006)
    X = np.linspace(xf, xb, 9 if lod < 2 else 2)
    for x0, x1 in zip(X[:-1], X[1:]): pane([(x0, yc - hy(x0), zr(x0)), (x0, yc + hy(x0), zr(x0)), (x1, yc + hy(x1), zr(x1)), (x1, yc - hy(x1), zr(x1))]); lod < 2 and bar((x1, yc - hy(x1), zr(x1)), (x1, yc + hy(x1), zr(x1)), .03)
    if lod < 2: # hood round the arch, the frosted ring in it
        F = bw['W'].F.at(bw['W'].L / 2, 0); n = 28 if lod == 0 else 8; g.lathe([(.88, 0), (.88, .34), (.81, .34), (.81, 0)], BR, F.at(0, 4.70), seg_=n, a0=0, a1=180, bevel=0); g.lathe([(.80, -.30), (.80, -.26), (.50, -.26), (.50, -.30)], PAINT, F.at(0, 4.78), seg_=n, bevel=0); [g.box(s * .845 - .035, s * .845 + .035, .4, 4.72, 0, .34, BR, F=F, bevel=.005) for s in (-1, 1)]


def slope(b):
    """Pipe rail on the kerb round the stacks; concrete brow, rail and glass band of the reading room under the lawn."""
    g = b.g; lod = b.lod; K = arr([(-26.4, 6.8), (-26.4, 1.6)]), arr([(-26.4, -4.9), (-26.4, -21.8), (-25.9, -23.2), (-24.6, -23.75), (-9.4, -23.75)]); RL = ('paint_smooth', '#3a322d')
    for k in K if lod < 2 else ():
        g.sweep(k, [(-.2, -1.95), (.2, -1.95), (.2, 0), (-.2, .02)], ('concrete_smooth', (.62, .63, .64)), z=-.38)
        if lod < 2:
            S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(k, axis=0), axis=1))]; g.tube([(*p, .72) for p in k], .055, RL, n=8 if lod == 0 else 4)
            for s in np.linspace(.3, S[-1] - .3, max(2, int(S[-1] / 2.6))): p = (np.interp(s, S, k[:, 0]), np.interp(s, S, k[:, 1])); g.tube([(*p, -.4), (*p, .72)], .035, RL, n=6 if lod == 0 else 3)
    g.plate(arr([(0, -2.4), (8.6, -2.4), (8.6, -.95), (2.6, -.42), (0, -.38)]), -.16, .16, 'concrete_board', F=Frame((-26.3, 6.6, 0), (-1, 0, 0), (0, 0, 1)), back=True, bevel=.015)
    E = arr([(-41.0, 10), (-42.0, 6.5), (-42.6, 2), (-42.9, -3), (-42.9, -8), (-42.7, -13), (-42.2, -18), (-41.5, -22), (-40.6, -25), (-39.4, -28), (-38.4, -30.4), (-36.6, -33.4)]); E = _smooth(E, 2) if lod == 0 else E[::3] if lod == 2 else E
    g.sweep(E, [(-1.2, -1.95), (-.75, -1.25), (.12, -.1), (.12, 0), (-.6, .04)][::1], CONC, z=-1.62, turn=20); g.sweep(E, [(-1.35, -2.9), (-1.35, -1.2), (-1.2, -1.2)], ('metal_dark', (.5, .5, .5)), z=-1.62, turn=20)
    for p, q in seg(offset(E, -1.3, closed=False), False): F = Frame.wall(p, q); L = np.linalg.norm(q - p); g.glass(rect(0, -4.5, L, -2.9), 0, (L, 1.6), F=F, org=(0, -4.5), lit=.9, blind=.008)
    if lod < 2:
        R_ = offset(E, -.5, closed=False); g.tube([(*p, -.62) for p in R_], .06, RL, n=8 if lod == 0 else 4); S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R_, axis=0), axis=1))]
        for s in np.arange(.5, S[-1], 2.45): p = (np.interp(s, S, R_[:, 0]), np.interp(s, S, R_[:, 1])); g.tube([(*p, -1.75), (*p, -.62)], .022, RL, n=6 if lod == 0 else 3)
CONC = 'concrete_board'
