"""Herbert F. Johnson Museum of Art, 1973, I. M. Pei (project architect John Sullivan); north wing 2011, Pei Cobb Freed.

Sizes come from four photographs whose cameras were fitted to the lidar (errors 1 to 5 px), so most are good to 5 cm.
  Plan        19.94 x 35.76 m. Tall block y -5.3..8.93 (top 34.0), south box over the void (soffit 21.61, top 27.75, end y -26.83),
              two piers 3.1 x 4.1 m (y -23.06..-18.97), the east one hollowed on its south face, low blocks between them (parapet 12.12).
  Lifts       level joints at 4.85, 11.13, then every 3.81 m: 14.94, 18.75, 22.56, 26.37, and 32.62. Boards stand upright, about 12 cm.
  East, west  the same on both sides: strip window 22.61..24.42 on a 45 degree sill, 5 slots above it (24.77..25.43), 2.76 m apart;
              1.4 m slot 10.0..34 in the tall block with a pane per floor at its back; low block 9.6 m wide with a recess 8.4 x 2.9 m.
  South       strip window with 7 slots; terrace parapet; tall window beside the inner fin; cafe recess with rail and 5 lights.
  North       top strip 27.15..29.56 the whole width; 3 rows of 7 deep windows (sills 22.76, 18.95, 15.14, 2.67 high); low strip in the east half.
  Void        north wall: window 5.03..6.95 up to the soffit, terrace doors, balcony; ceiling: 15 ribs 1.41 m apart behind a metal grille with small lights.
  Roof        two light wells beside the slots, one of six cells in the north parapet, stair heads on both piers; white membrane since 2020.
Guessed: insides of the recesses, the terrace well, the wing's north and west walls (garden court known from one photograph)."""
from kit import *
from kit_ext import icons as ic

INFO = dict(slug='johnson-museum', name='Herbert F. Johnson Museum of Art', osm=[6057417], year=1973, old=False, landmark=True, corner='se', eye='33,-30,2,-9,13,62')

X, N, S, SP, SN, T0 = 9.97, 8.93, -26.83, -23.06, -18.97, -5.3
TOP, BOX, ROOF, SOF, DECK, PAR, HALL = 34.0, 27.75, 26.33, 21.61, 11.13, 12.12, 1.2
LIFTS = (4.85, 11.13, 14.94, 18.75, 22.56, 26.37, 32.62)
B0, B1 = -17.57, -7.97                                         # low blocks: south and north side
SLY = [(-19.03, -16.5), (-16.2, -13.72), (-13.42, -10.92), (-10.62, -8.14), (-7.84, -5.32)]
SLX = [(-9.33, -7.05), (-6.77, -4.30), (-4.04, -1.52), (-1.25, 1.25), (1.52, 4.04), (4.30, 6.77), (7.05, 9.33)]
CON, GREY, WARM = ('concrete_board', (1., .885, .73)), ('concrete_board', (.92, .915, .89)), ('concrete_smooth', (1., .87, .70))
DARK_, BRONZE_ = ('metal_dark', (.7, .68, .64)), ('paint_smooth', '#4b3627')
ZB = -1.4


def build(b):
    b.style(wall=CON, trim=WARM, roof=('roof_membrane', (.95, .95, .95)), frame=DARK_, metal='metal_dark', iron='iron_black', door=BRONZE_)
    ic.ghost(b, rect(-X, SP, X, N), TOP, ZB); body(b); roofs_(b); terrace(b); entrance(b); wing(b)
    for r, z0, z1 in ((rect(-X, T0, X, N), ZB, TOP), (rect(-X, SP, -6.9, SN), ZB, SOF), (rect(6.88, SP, X, SN), ZB, SOF), (rect(-6.9, -19.05, 6.88, T0), ZB, DECK), (rect(7.1, B0, X, B0 + .6), ZB, DECK), (rect(7.1, B1 - .63, X, B1), ZB, DECK), (rect(-X, B0, -7.1, B0 + .4), ZB, DECK), (rect(-X, B1 - .65, -7.1, B1), ZB, DECK)): b.solid(r, z0, z1)


def seams(a, v, sg, z0, z1):
    """Upright pour joints, read off the photographs where they show, else on the 2.76 m grid."""
    if z1 - z0 < .7: return None
    m = (z0 + z1) / 2; k = int(m // 3.9)
    if a == 0 and abs(abs(v) - X) < .01: return {0: [-3.17, -1.05, 1.65, 4.3, 7.07], 1: [-3.17, 1.65, 4.3, 7.07, -13.4], 2: [4.3], 5: [-25.89, -8.06, 7.1], 6: [-25.89, -23.12, -20.2, -13.4, -8.06, 4.35], 7: [7.1], 8: [-2.56, 7.1]}.get(k, [4.35] if k % 2 else [-2.6, 7.1])
    if a == 1 and abs(v - S) < .01: return [-7.05, -4.2, 0, 4.2, 7.1, 9.2] if m > 26.4 else [-4.2, 0, 4.2] if m < 22.6 else [-7, 7]
    if a == 1 and abs(v - SP) < .01: return [.6] if 5 < m < 11 else [-6.9, -2.4, 2.8, 6.9] if m > 11 else [-6.9, 0, 6.9]
    if a == 1 and abs(v - N) < .01: return [-6.9, -1.4, 4.2] if k % 2 else [-4.2, 1.4, 7]
    if a == 1 and abs(v - T0) < .01: return [-6.0, -1.4, 3.6] if k % 2 else [-3.4, 1.8]
    return None


# ------------------------------------------------------------------ the concrete
def body(b):
    g, lod = b.g, b.lod; c = ic.Cast(b, [CON, GREY, WARM], LIFTS, seams, tops=(TOP, BOX, PAR), under=(22.56,), tone=.045)
    # south box over the void, tall block, roofs behind their parapets
    c.add(-X, X, S, T0, SOF, BOX); c.cut(-X + .25, X - .25, S + .25, T0, ROOF, 30); c.add(-X, X, T0, N, ZB, TOP); c.cut(-X + .33, X - .33, T0 + .33, N - .33, 33.73, 40)
    c.cut(-6.88, 6.85, -26.5, -5.55, SOF, SOF + .12)
    # light wells and the rims of the slots
    c.add(-3.7, 3.3, 6.95, N, 33.4, TOP)
    if lod < 2: [c.cut(-3.4 + i * 1.087, -3.4 + i * 1.087 + .965, 7.25, 8.6, 33.0, 40) for i in range(6)]
    for sg in (1, -1):
        s = lambda a, e: (sg * a, sg * e)
        c.add(*s(7.12 - .32, X), -1.42, 1.88, 33.4, TOP)
        if lod < 2: [c.cut(*s(7.55 + i * .72, 7.55 + i * .72 + .6), .62, 1.56, 33.0, 40) for i in range(3)]
        c.cut(*s(7.12, X + 1), -1.1, .3, 10.0, 40)
        for z0, z1 in SLOTW if lod < 2 else (): c.cut(*s(6.98, 7.12), -1.02, .22, z0, z1)
        # strip window with its slots
        c.cut(*s(X - .72, X + 1), -19.03, -5.32, 22.61, 24.42)
        for y0, y1 in SLY: c.cut(*s(X - .72, X + 1), y0, y1, 24.77, 25.43)
        # low block, its parapets, the two glazed links
        c.add(*s(7.1, X), B0, B1, ZB, DECK); c.add(*s(X - .27, X), B0, B1, DECK, PAR); c.add(*s(7.1, X), B0, B0 + .27, DECK, PAR); c.add(*s(7.1, X), B1 - .27, B1, DECK, PAR)
    c.add(-6.9, 6.88, SP, T0, ZB, DECK); c.add(6.88, 7.1, SN, T0, ZB, DECK); c.add(-7.1, -6.9, SN, T0, ZB, DECK)
    for x0, x1 in ((-X, -6.9), (6.88, X)): c.add(x0, x1, SP, SN, ZB, SOF); c.add(x0, x1 if x0 < 0 else X, SP, SN, ROOF - .1, BOX)
    c.cut(7.52, 9.37, SP - 1, -20.8, ZB - 1, SOF); c.add(-6.9, 6.88, SP, SP + .27, DECK, PAR)
    for sg in (1, -1):
        s = lambda a, e: (sg * a, sg * e); z0 = HALL if sg > 0 else -.15
        for y0, y1 in ((SN, B0), (B1, T0)):
            c.add(*s(7.1 - .27, 7.1), y0, y1, DECK, PAR); c.cut(*s(6.3, 7.2), y0, y1, z0, 10.45)
            if lod < 2: c.add(*s(6.3, 6.85), y0, y1, 4.5, 4.87)
    # south face: strip window, cafe, tall window
    c.cut(-9.33, 9.33, S - 1, S + .72, 22.61, 24.42)
    for x0, x1 in SLX: c.cut(x0, x1, S - 1, S + .72, 24.77, 25.43)
    c.cut(-6.9, 6.88, SP - 1, -19.12, ZB - 1, 4.12); c.cut(-6.9, 6.88, -19.12, -19.0, 1.23, 4.12); c.cut(4.82, 6.88, SP - 1, SP + .28, 4.9, 9.1)
    if lod < 2:
        c.add(-6.9, 6.88, -19.12, -19.03, 1.64, 1.93)
        for x in CAFE: c.add(x - .13, x + .13, -19.12, -19.03, 1.23, 1.64)
    # recesses of the low blocks: entrance in the east, lobby windows in the west
    c.cut(5.57, X + 1, -16.97, -8.6, HALL, 4.1); c.cut(5.36, 5.57, -16.97, -8.6, HALL, 4.1); c.cut(-X - 1, -5.57, -17.2, -8.62, ZB - 1, 4.15); c.cut(-5.57, -5.36, -17.2, -8.62, 1.23, 4.15)
    if lod < 2:
        c.add(5.36, 6.07, -13.53, -10.41, HALL, 3.51); c.cut(5.3, 7, -13.06, -10.87, HALL, 3.37); c.add(5.42, 5.57, -16.97, -13.53, 1.63, 1.95); c.add(5.42, 5.57, -10.41, -8.6, 1.63, 1.95); c.add(-5.57, -5.42, -17.2, -8.62, 1.64, 1.93)
        for y in WLOB: c.add(-5.57, -5.42, y - .13, y + .13, 1.23, 1.64)
    # north face
    c.cut(-9.25, 9.3, N - .42, N + 1, 27.15, 29.56); c.cut(1.44, 6.9, N - .42, N + 1, 12.0, 13.87)
    for z in NROW:
        for x0, x1 in SLX: c.cut(max(x0, -9.28), min(x1, 9.28), N - .8, N + 1, z, z + 2.67)
    # north wall of the void: tall window, terrace doors, balcony, a small vent; doors on the roof
    c.cut(5.03, 6.95, T0 - 1, T0 + .22, 14.95, SOF); c.cut(5.03, 7.0, T0 - 1, T0 + .2, DECK, 13.9); c.cut(7.62, 8.02, T0 - .01, T0 + .5, 19.43, 20.07)
    c.cut(-6.44, -4.42, T0 - .01, T0 + .2, 14.98, 17.56); c.cut(-6.44, -4.42, T0 - .01, T0 + .2, DECK, 13.7)
    c.add(-7.2, -3.9, -6.75, T0, 13.98, 14.98); c.add(-7.2, -3.9, -6.75, -6.53, 14.98, 15.75); c.add(-7.2, -6.98, -6.75, T0, 14.98, 15.75); c.add(-4.12, -3.9, -6.75, T0, 14.98, 15.75)
    for x0, x1 in ((-7.0, -5.55), (-2.6, -1.5)): c.cut(x0, x1, T0 - .01, T0 + .16, ROOF, 28.65)
    c.build(); fills(b)


SLOTW = [(11.5, 14.1), (15.2, 17.95), (19.0, 21.75), (22.8, 25.5), (26.5, 29.62)]
NROW, CAFE, WLOB = (22.76, 18.95, 15.14), (-6.75, -4.13, -1.35, 1.39, 4.22, 6.62), (-17.05, -14.35, -11.5, -8.78)


def fills(b):
    """Glass, sloping sills, doors, grille."""
    g, lod = b.g, b.lod; P = ic.pane; sl = lambda pts: g.face(pts, CON, w=.55 if lod == 0 else .3, uv=[(p[0] + p[1], p[2] * 1.4) for p in pts]); thin = ('paint_smooth', '#4a5251')
    for sg, d in ((1, 'E'), (-1, 'W')):
        at = sg * (X - .7); sl([(sg * X, -19.03, 22.61), (sg * X, -5.32, 22.61), (at, -5.32, 23.31), (at, -19.03, 23.31)]); P(g, d, at, -19.03, -5.32, 23.31, 24.42, 5, 1, .014, mat=thin, rooms=2, blind=0)
        for y0, y1 in SLY if lod < 2 else (): P(g, d, at, y0, y1, 24.77, 25.43, 1, 1, 0, room=None, lit=.3)
        if lod == 2: P(g, d, at, -19.03, -5.32, 24.77, 25.43)
        sl([(sg * X, -1.1, 10.0), (sg * X, .3, 10.0), (sg * 7.12, .3, 10.75), (sg * 7.12, -1.1, 10.75)])
        for z0, z1 in SLOTW if lod < 2 else (): P(g, d, sg * 7.03, -1.02, .22, z0, z1, 1, 2, .05, .04, thin)
        for y0, y1 in ((SN, B0), (B1, T0)): z = HALL if sg > 0 else -.15; P(g, d, sg * 6.38, y0, y1, z, 4.5, 1, 1, .04, .04, DARK_, lit=.8, blind=0); P(g, d, sg * 6.38, y0, y1, 4.87, 10.45, 1, 1, .04, .04, DARK_, lit=.8, blind=0)
    y = S + .7; sl([(-9.33, S, 22.61), (9.33, S, 22.61), (9.33, y, 23.31), (-9.33, y, 23.31)]); P(g, 'S', y, -9.33, 9.33, 23.31, 24.42, 7, 1, .014, mat=thin, rooms=3, blind=0)
    for x0, x1 in SLX if lod < 2 else (): P(g, 'S', y, x0, x1, 24.77, 25.43, 1, 1, 0, lit=.3)
    if lod == 2: P(g, 'S', y, -9.33, 9.33, 24.77, 25.43)
    P(g, 'S', -19.05, -6.9, 6.88, 1.23, 4.12, 5, 1, .05, .05, DARK_, rooms=3, lit=.9, blind=0); P(g, 'S', SP + .22, 4.82, 6.88, 4.9, 9.1, 1, 1, 0, .035, thin, blind=0)
    P(g, 'E', 5.4, -16.97, -13.06 if lod < 2 else -8.6, HALL, 4.1, 2, 1, .05, .05, DARK_, lit=.9, blind=0); P(g, 'W', -5.4, -17.2, -8.62, 1.23, 4.15, 3, 1, .05, .05, DARK_, rooms=2, lit=.9, blind=0)
    if lod < 2:
        P(g, 'E', 5.4, -10.87, -8.6, HALL, 4.1, 1, 1, .05, .05, DARK_, lit=.9, blind=0); d = door(2.19, 2.17, leaves=2, style='glazed', recess=.02, leaf_mat=BRONZE_, frame=BRONZE_, rows=1, lit=.9); b.place(b.cached('jdoor', lambda p: d.draw(p, p.lod)), F=ic.side('E', 5.72).at(-11.965, HALL, 0))
        b.letters(ic.side('E', 6.07).at(-11.97, 3.44, 0), 'HERBERT F. JOHNSON MUSEUM OF ART', h=.075, font='sans', mat=('metal_dark', (1., .95, .9)), raised=.008, track=.12)
    # north windows
    P(g, 'N', N - .38, -9.25, 9.3, 27.15, 29.56, 7, 1, .02, .04, thin, rooms=3, blind=0); P(g, 'N', N - .38, 1.44, 6.9, 12.0, 13.87, 2, 1, .02, .04, thin)
    for z in NROW:
        for x0, x1 in SLX: x0, x1 = max(x0, -9.28), min(x1, 9.28); sl([(x0, N, z), (x1, N, z), (x1, N - .77, z + .5), (x0, N - .77, z + .5)]); P(g, 'N', N - .77, x0, x1, z + .5, z + 2.67, 1, 1, 0, .03 if lod == 0 else 0, thin)
    # void
    P(g, 'S', T0 + .17, 5.03, 6.95, 14.95, SOF, 1, 2, .05, .04, DARK_, blind=0, lit=.8); P(g, 'S', T0 + .3, 7.62, 8.02, 19.43, 20.07, frame=.03)
    for x0, x1, z0, z1, n in ((5.03, 7.0, DECK, 13.9, 2), (-6.44, -4.42, 14.98, 17.56, 2), (-6.44, -4.42, DECK, 13.7, 2)): P(g, 'S', T0 + .12, x0, x1, z0, z1, n, 1, .09, .08, ('metal_dark', (.5, .55, .6)), blind=0)
    for x0, x1 in ((-7.0, -5.55), (-2.6, -1.5)): g.box(x0, x1, T0 + .06, T0 + .12, ROOF, 28.65, ('paint_smooth', '#d9d8d2'), skip='bdlru')
    if lod < 2: g.box(-10.0 + .04, -X + .12, -20.6, -19.9, DECK, 13.2, ('paint_smooth', '#a9a58f'), skip='b')
    # ceiling: concrete ribs show as pale bands through a grille of slats; small lights
    z = SOF + .06; GR, RB = ('metal_perforated', (.30, .245, .17)), ('metal_perforated', (.52, .43, .30)); ys = [-26.5 + .02] + [-25.18 + 1.41 * i for i in range(14)]
    if lod == 2: slab_down(g, -6.88, 6.85, -26.5, -5.55, z, GR); return
    e = -26.5
    for y in ys[1:]: slab_down(g, -6.88, 6.85, e, y - .14, z, GR); slab_down(g, -6.88, 6.85, y - .14, y + .14, z, RB); e = y + .14
    slab_down(g, -6.88, 6.85, e, -5.55, z, GR)
    if lod == 0:
        for i in range(15): x = -6.88 + 13.73 * (i + .5) / 15; g.box(x - .012, x + .012, -26.5, -5.55, z - .03, z, ('paint_smooth', '#6a5f4b'), bevel=0, skip='fbu')
        r = g.rng
        for _ in range(170): x, y = r.uniform(-6.6, 6.6), r.uniform(-26.2, -5.8); g.box(x - .022, x + .022, y - .022, y + .022, z - .045, z - .02, ('paint_smooth', '#fff6e0'), bevel=0, skip='u')
    for x in (-4.6, 0, 4.6):
        for y in (-23.6, -18.4, -13.2, -8.0): b.lamp(x, y, z - .1, power=.35)


def slab_down(g, x0, x1, y0, y1, z, mat): g.face([(x0, y0, z), (x0, y1, z), (x1, y1, z), (x1, y0, z)], mat, n=(0, 0, -1), w=.2)


# ------------------------------------------------------------------ roofs
def roofs_(b):
    g, lod = b.g, b.lod; W, GY = b.sty['roof'], ('roof_membrane', (.30, .30, .27)); L = lambda z, *r: g.prism(rect(*r), z - .03, z + .02, W, sides=False, corner=0, bevel=0, w=.3)
    q = shapely.union_all([sbox(-X + .33, T0 + .33, X - .33, N - .33)]).difference(shapely.union_all([sbox(-3.7, 6.95, 3.3, 9), sbox(6.8, -1.42, X, 1.88), sbox(-X, -1.42, -6.8, 1.88)])); g.prism(q, 33.70, 33.75, W, sides=False, corner=0, bevel=0, w=.3)
    q = sbox(-X + .25, S + .25, X - .25, T0).difference(shapely.union_all([sbox(-X, SP, -6.9, SN), sbox(6.88, SP, X, SN)])); g.prism(q, ROOF - .03, ROOF + .02, W, sides=False, corner=0, bevel=0, w=.3)
    if lod == 2: return
    for pts, z in ((((-7.6, .4), (-7.6, 5.7), (6.5, 5.7), (6.5, .5)), 33.75), (((-4.5, T0 - .4), (-4.5, -22.3)), ROOF + .02), (((-6.9, -22.3), (5.0, -22.3)), ROOF + .02), (((5.0, -22.2), (5.0, -24.2), (7.0, -24.2), (7.0, -23.2)), ROOF + .02)): g.sweep(pts, [(.14, 0), (.14, .035), (-.14, .035), (-.14, 0)], GY, z=z, bevel=0)
    up = lambda x0, x1, y0, y1, z: g.glass(rect(x0, y0, x1, y1), 0, (x1 - x0, y1 - y0), F=Frame((0, 0, z)), org=(x0, y0), lights=(1, 1), lit=.4, blind=0)
    for i in range(6): up(-3.4 + i * 1.087, -3.4 + i * 1.087 + .965, 7.25, 8.6, 33.1)
    for sg in (1, -1):
        for i in range(3): a, c = sorted((sg * (7.55 + i * .72), sg * (7.55 + i * .72 + .6))); up(a, c, .62, 1.56, 33.1)
    # stair heads: louvres in the west one, a hatch, vents, aerials
    g.box(-8.45, -7.2, -22.7, -19.2, BOX, BOX + .1, ('paint_smooth', '#dcdad2'), skip='d')
    if lod == 0: [g.box(-8.35, -7.3, y, y + .22, BOX + .1, BOX + .16, 'metal_dark', skip='d', bevel=0) for y in np.arange(-22.55, -19.4, .32)]
    for x, y, z in ((-7.2, -9.5, ROOF), (5.6, -9.9, ROOF), (3.0, -14.2, ROOF), (-5.2, 3.4, 33.73), (4.4, 3.9, 33.73)): g.lathe([(.16, 0), (.16, .28), (.24, .3), (.24, .42), (0, .48)], ('paint_smooth', '#e3e1da'), Frame((x, y, z)), seg_=10 if lod == 0 else 5, bevel=0)
    for x, y, h in ((-1.5, 5.2, 2.6), (3.6, 7.0, 1.9), (6.4, 4.2, 2.2)): g.tube([(x, y, 33.73), (x, y, TOP + h)], .022, ('aluminium', '#b9bbbb'), n=5)


# ------------------------------------------------------------------ sculpture terrace in the void
def terrace(b):
    g, lod = b.g, b.lod; TI = ('brick_paver', (.74, .72, .80))
    ring = [(-X + .27, B0 + .27), (-6.85, B0 + .27), (-6.85, SP + .27), (6.85, SP + .27), (6.85, B0 + .27), (X - .27, B0 + .27), (X - .27, B1 - .27), (6.85, B1 - .27), (6.85, T0), (-6.85, T0), (-6.85, B1 - .27), (-X + .27, B1 - .27)]; b.walk(ring, DECK + .02)
    if lod == 2: return
    P = Polygon(ring); well = sbox(-5.9, -13.6, -.4, -8.4); fl = P.difference(well); inner = P.buffer(-1.1, join_style='mitre').difference(well.buffer(.75, join_style='mitre')); g.prism(fl.difference(inner), DECK - .03, DECK + .02, ('concrete_walk', (1., .93, .82)), sides=False, corner=0, bevel=0); g.prism(inner, DECK - .03, DECK + .022, TI, sides=False, corner=0, bevel=0)
    c = ic.Cast(b, [CON], tops=(12.02,), tone=.04); x0, y0, x1, y1 = well.bounds; c.add(x0, x1, y0, y1, DECK - .2, 12.02); c.cut(x0 + .25, x1 - .25, y0 + .25, y1 - .25, DECK - .1, 13); c.add(-5.6, 6.0, -21.85, -21.62, DECK, 12.0); c.add(5.77, 6.0, SP + .2, -21.62, DECK, 12.0); c.add(-5.6, -5.37, SP + .2, -21.62, DECK, 12.0); c.build()
    g.prism(rect(-5.4, SP + .25, 5.8, -21.83), DECK, 11.85, 'mulch', sides=False, corner=0, bevel=0); g.glass(rect(x0 + .25, y0 + .25, x1 - .25, y1 - .25), 0, (x1 - x0, y1 - y0), F=Frame((0, 0, DECK - .05)), org=(x0, y0), lights=(4, 4), lit=.9, blind=0)


# ------------------------------------------------------------------ steps, ramp, banners
def entrance(b):
    g, lod = b.g, b.lod; XT, ys, yn = 16.26, -16.65, B1; gz = b.ground(19.2, -12.3); n = 7; rise = (HALL - gz) / n; ST = WARM
    b.walk(rect(5.6, -16.97, X, -8.6), HALL); b.walk(rect(X, B0, XT, yn), HALL)
    c = ic.Cast(b, [WARM, CON, GREY], tone=.03, joints=(1, 2), upright=True); c.add(5.4, X + .3, -16.97, -8.6, HALL - .3, HALL + .004); c.add(X, XT, B0, yn, ZB, HALL)
    c.add(16.3, 18.72, B0, ys, ZB, 2.1, 1)
    # ramp behind its parapet, down to the north
    c.add(11.3, 11.62, -5.25, 9.3, ZB, 2.0, 2)
    if lod < 2: c.add(10.4, 11.62, yn - .3, yn, HALL, 2.02, 1)
    c.build(); b.solid(rect(16.3, B0, 18.72, ys), ZB, 2.1); b.solid(rect(11.3, -5.25, 11.62, 9.3), ZB, 2.0)
    b.steps(Frame((XT, (ys + yn) / 2, HALL), (0, 1, 0), (-1, 0, 0)), yn - ys, n, rise, .39, ST)
    z1 = b.ground(10.6, 10.2) + .03; g.face([(X, yn, HALL), (11.35, yn, HALL), (11.35, 9.3, z1), (X, 9.3, z1)], ('concrete_walk', (1., .95, .86)), n=(0, 0, 1)); k = (z1 - HALL) / (9.3 - yn); b.walk([(X, yn), (11.3, yn), (11.3, 9.3), (X, 9.3)], [0, k, HALL - k * yn])
    if lod < 2:
        R = ('metal_dark', (.45, .55, .5)); y = yn - .12; xe = XT + n * .39
        g.tube([(11.62, y, 1.95), (15.5, y, 2.02), (XT + .1, y, 2.02), (xe - .3, y, gz + .95), (xe - .3, y, gz)], .024, R, n=8 if lod == 0 else 4); g.tube([(11.62, y, HALL + .1), (15.5, y, HALL + .1)], .018, R, n=6)
        for x in (13.4, 15.5, XT + .1): g.tube([(x, y, HALL - .02), (x, y, 2.02)], .022, R, n=6)
        g.tube([(X + .1, yn + .1, 1.93), (10.4, yn + .1, 1.93)], .024, R, n=6); g.box(11.7, 15.4, y - .008, y + .008, HALL + .12, 1.98, ('enamel_panel', '#6f837f'), bevel=0)
    # three banners, our own designs
    F = ic.side('E', X + .03)
    for y0, y1, col in ((-17.07, -14.91, '#a8283f'), (-14.19, -11.41, '#23262c'), (-10.75, -8.58, '#24489c')):
        cl = ('canvas', col); ic.wbox(g, y0, y1, 5.47, 10.36, -.006, .006, cl, F=F, bevel=0, skip='b')
        if lod: continue
        for u in (y0, y1):
            k = -.35 if u == y0 else .35
            for v, dv in ((10.36, .62), (5.47, -.42)): g.tube([(X + .036, u, v), (X + .036, u + k, v + dv)], .009, ('canvas', '#d8d5cc'), n=4); g.box(X, X + .05, u + k - .03, u + k + .03, v + dv - .03, v + dv + .03, 'metal_dark', bevel=0)
    if lod == 0:
        w = ('canvas', '#f1ede4'); t = lambda u, v, s, h, f='text', m=w: b.letters(F.at(u, v, .007), s, h=h, mat=m, raised=.002, font=f, track=.03)
        for v, s in ((9.55, 'Herbert'), (9.0, 'F.'), (8.45, 'Johnson'), (7.55, 'Museum'), (7.0, 'of Art')): t(-15.99, v, s, .27)
        for i, (r, col) in enumerate(((.98, '#c98a2e'), (.72, '#d9d2c0'), (.44, '#8e2f2a'))): g.lathe([(0, .008 + i * .002), (r, .008 + i * .002)], ('canvas', col), F.at(-12.8, 8.35, 0), seg_=40, bevel=0)
        for v, s, h in ((6.65, 'Permanent', .2), (6.3, 'Collection', .2), (5.85, 'always free', .13)): t(-12.8, v, s, h, 'sans')
        for v, s, h in ((9.7, 'OPEN', .2), (9.2, 'Tuesday', .17), (8.88, 'to Sunday', .17), (8.2, 'Floor 5', .2), (7.85, 'lake views', .15), (7.1, 'Garden', .2), (6.75, 'lower level', .15)): t(-9.665, v, s, h, 'sans')


# ------------------------------------------------------------------ north wing and its garden court
WX0, WX1, WY0, WY1, WT = -7.6, 7.85, 22.8, 38.2, 7.3
WC = ('concrete_board', (1., .905, .77))


def wing(b):
    g, lod = b.g, b.lod; ic.ghost(b, rect(WX0, WY0, WX1, WY1), WT, -6, name='wing'); b.solid(rect(WX0, WY0, WX1, WY1), -7, WT); G = lambda x, y: b.ground(x, y); P = ic.pane; thin = ('paint_smooth', '#494f4e')
    sm = lambda a, v, sg, z0, z1: ([-4.8, -1.2, 2.4] if z0 > 2 else None) if a == 1 else [26.5, 30.3, 34.1]
    c = ic.Cast(b, [WC], (-1.3, 2.6), sm, tops=(WT, 4.1), tone=.035); c.add(WX0, WX1, WY0, WY1, -7, WT); c.cut(WX0 + .3, 5.3, WY0 + .3, 35.4, 7.07, 9)
    # glazed trough along the north and east
    c.cut(5.6, WX1 - .55, WY0 + .55, WY1 - .55, 6.4, 9); c.cut(WX0 + .3, 5.7, 35.7, WY1 - .55, 6.4, 9); c.cut(5.1, WX1 + 1, WY0 - 1, WY0 + .55, 4.6, 9)
    # south windows along the ground
    for x0, x1 in ((-6.26, -3.9), (-3.53, -1.14), (-.8, 1.53), (1.93, 4.37), (4.75, 7.2)): c.cut(x0, x1, WY0 - 1, WY0 + .55, .03, 1.94)
    # entrance under the east wall, court windows on the west
    c.cut(5.0, WX1 + 1, 29.2, 37.6, -.75, 2.02)
    for y0, y1 in ((27.9, 30.6), (30.9, 33.6), (33.9, 36.6)): c.cut(WX0 - 1, WX0 + .4, y0, y1, -1.0, 2.5)
    c.cut(WX0 - 1, WX0 + .4, 27.9, 33.6, -5.4, -2.5); c.cut(WX0 - 1, WX0 + .4, 33.95, 36.6, -5.4, -2.5)
    # little block on the court's south side, court walls
    c.add(-11.4, WX0, 22.3, 27.0, -7, 4.1); c.cut(-10.9, -8.4, 23.0, 26.3, 3.9, 6)
    if lod < 2: c.add(-20.4, -20.0, 26.2, 38.2, -7, -.4); c.add(-20.4, -11.4, 26.2, 26.6, -7, -.4); c.add(-20.4, WX0, 37.8, 38.2, -7, -3.4); c.add(-7.75, -7.35, 17.0, 22.3, -3, .75)
    c.build(); g.plate([(5.1, 4.6), (WX1, 4.6), (WX1, WT - .1), (WX1 - .12, WT)], -.55, 0, WC, F=ic.side('S', WY0), back=True, bevel=.012 if lod == 0 else 0, uv=(1.3, 2.2)) if lod < 2 else g.plate([(5.1, 4.6), (WX1, 4.6), (WX1, WT)], -.55, 0, WC, F=ic.side('S', WY0))
    g.prism(rect(WX0 + .3, WY0 + .3, 5.3, 35.4), 7.05, 7.1, ('roof_gravel', (1., .93, .82)), sides=False, corner=0, bevel=0)
    for x0, x1 in ((-6.26, -3.9), (-3.53, -1.14), (-.8, 1.53), (1.93, 4.37)): P(g, 'S', WY0 + .4, x0, x1, .03, 1.94, 1, 1, 0, .03, thin, blind=0)
    P(g, 'S', WY0 + .5, 4.75, 7.2, 1.3, 1.94, frame=.03, mat=thin); g.face([(4.75, WY0 + .02, .03), (7.2, WY0 + .02, .03), (7.2, WY0 + .5, 1.3), (4.75, WY0 + .5, 1.3)], WC, w=.4); P(g, 'E', 5.1, 29.2, 37.6, -.75, 2.02, 6, 1, .06, .06, DARK_, rooms=2, lit=.9, blind=0)
    for y0, y1 in ((27.9, 30.6), (30.9, 33.6), (33.9, 36.6)): P(g, 'W', WX0 + .3, y0, y1, -1.0, 2.5, 1, 1, 0, .05, thin, lit=.8, blind=0)
    P(g, 'W', WX0 + .3, 27.9, 33.6, -5.4, -2.5, 5, 2, .06, .06, DARK_, lit=.8, blind=0); P(g, 'W', WX0 + .3, 33.95, 36.6, -5.4, -2.5, 1, 1, 0, .05, thin, lit=.8, blind=0)
    if lod == 2: return
    # glass over the trough, its end in the notch
    for r, n, ax in ((rect(5.3, WY0 + .3, WX1 - .5, WY1 - .5), 11, 1), (rect(WX0 + .3, 35.6, 5.3, WY1 - .5), 9, 0)):
        x0, y0, x1, y1 = bbox(r); g.glass(r, 0, (x1 - x0, y1 - y0), F=Frame((0, 0, 6.72)), org=(x0, y0), lights=(1, n) if ax else (n, 1), bar=0 if lod == 0 else .06, lit=.7, blind=0)
        for i in range(n + 1 if lod == 0 else 0):
            t = (i + .0) / n; q = (x0, x1, y0 + (y1 - y0) * t - .03, y0 + (y1 - y0) * t + .03) if ax else (x0 + (x1 - x0) * t - .03, x0 + (x1 - x0) * t + .03, y0, y1); g.box(*q, 6.7, 6.8, ('metal_panel_grey', '#8f9a98'), bevel=0, skip='d')
    g.glass([(5.12, 4.66), (WX1 - .3, 6.95), (WX1 - .3, 7.0), (5.12, 7.0)], 0, (2.5, 2.4), F=ic.side('S', WY0 + .5), org=(5.1, 4.6), lights=(2, 1), bar=.05, lit=.7, blind=0); g.box(5.1, WX1 - .3, WY0 + .3, WY0 + .6, 6.95, 7.12, 'metal_dark', skip='')
    g.prism(rect(-10.9, 23.0, -8.4, 26.3), 3.88, 3.92, ('roof_gravel', (1., .93, .82)), sides=False, corner=0, bevel=0); g.box(-10.3, -9.0, 23.8, 25.4, 3.9, 4.15, ('spandrel_glass', (1., 1., 1.)), skip='d')
