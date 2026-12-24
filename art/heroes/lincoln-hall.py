"""Lincoln Hall. Old part 1888, Charles Babcock, red-brown sandstone, on the east side of the Arts Quad. East part 2000, Shepley Bulfinch, brick, on East Avenue.

Measured from eight photographs solved together against the lidar (art/kit_ext/fits/lincoln-hall.txt, median error 1 px) and the lidar itself. x east, y north, z above the datum, axis of symmetry y = C.
  Old part    two end blocks (21.5 x 12.2) joined by a range (14 deep, flat-topped mansard), a gabled middle bay, a porch in each inner corner. Half-sunk basement.
    West      block 3 windows a floor (centre 24.4 from the axis, 3.3 apart), big timber dormer with 3 sashes and one in its shingled gable;
              range 5 windows and 2 above the porch, 4 small dormers; middle bay 3 windows on 4 floors under a red shingled gable; and the same again to the north.
    South, north  two red shingled gables (2 windows a floor, 4 in a row in the gable, a round one, louvred on the west gable) and a recess (2 windows a floor) under a big louvred dormer.
    East      brick above the stone base, 3 windows a floor, dormer as on the west. Ten small dormers over the link roof.
    Porch     round arch of red brick with a toothed edge on a stout column, open to the side, oak doors under a lunette, ten concrete steps with two pipe rails.
    North block only: louvres instead of the outer basement windows, a segmental service door with two barn lamps between them.
  Links       brick on a red stone base, window band above, zinc fascia; a glazed strip with a door in the corner beside each old block.
  New part    two blocks with gables to the south and north, 4 paired windows one above the other, bands of pale rock-faced stone; east front with 2 window pairs a floor in each block,
              glazed strips, ribbon windows and an arched entrance under a low pediment.
Guessed: north front and north link (mirrored from the south), east side of the north block, the inner court roofs' small plant."""
from kit import *
from kit_ext import brick as bk, fine
from kit.core import seg, TAU, WORLD
from kit.openings import rise_of

INFO = dict(slug='lincoln-hall', name='Lincoln Hall', osm=[200984208], year=1888, old=True, landmark=True, rotation=2.35, corner='sw', eye='-33,-26,-20,-16,5,62')

C, CA = -.135, -.12
X0, XR, XM, X1 = -21.41, -18.95, -19.85, .04           # west walls: end blocks, range, middle bay; east wall of the end blocks
XA, XB = -12.93, -8.43                                 # recess of the end fronts
T0, T1, TR = 18.3, 30.455, 29.68                       # inner, outer and recessed wall of an end block, from the axis
WT, SC, EV = 2.2, 6.76, 10.02                          # water table, sill course, top of the walls
F1, F2, BA = (3.08, 2.31), (SC, 2.12), (.30, 1.40)     # sill height and height of the windows: first, second floor, basement
GX = (-17.08, -4.24)                                   # the two gables
KS = (2.0, 1.55)                                       # stones of the wall are this much smaller than the shared texture, along and up
RANGE, OVER = (5.58, 7.45, 9.25, 11.05, 12.88), (15.75, 17.3)
DW, DE = (5.52, 9.2, 12.9, 16.6), (5.35, 8.4, 11.4, 14.4, 17.4)

STONE = ('sandstone_red_rockface', (.70, .73, .76)); TRIM = ('sandstone_buff_rock', (.80, .88, 1.0)); DRESS = ('sandstone_buff_smooth', (.72, .80, .92)); JAMB = ('sandstone_buff_smooth', (.55, .50, .55)); PINK = ('sandstone_buff_smooth', (.92, .78, .88))
MAUVE = ('paint_smooth', '#4a3940'); BOARD = ('canvas', '#3a2e2f');      # window frames and gable boards as in the photographs of 2025; the older ones show faded paint
PALE = ('paint_smooth', '#6f5863'); RED = ('canvas', '#84322c'); TILES = ['#88342d', '#802f29', '#8e3931', '#83322e', '#792d27']      # matt paint on wood: measured against the stone below in photo 02. paint_smooth shines and went pink in the sun
TAN = ('limestone_smooth', (.80, .80, .76)); TANS = [(.95, .95, .90), (.80, .82, .78), (.70, .74, .76), (.92, .86, .72), (.62, .66, .70), (.86, .84, .78)]
SLATE = ('slate_mixed', (.98, .92, 1.0)); ZINC = ('zinc', (.62, .66, .72)); PIPE = ('zinc', (.88, .90, .93)); NIGHT = ('zinc', (.13, .135, .145)); SEAM = ('standing_seam', '#6d7478')
OLDBR = ('brick_red_old', (1.0, 1.0, 1.0)); NEWBR = ('brick_red_new', (1.0, .96, .92)); LIME = ('limestone_smooth', (.94, .97, 1.0)); BASE = ('sandstone_red_rockface', (.84, .84, .85))
WHITE_ = ('paint_smooth', '#e8e6df')
Y = lambda sg, t: C + sg * t
YA = lambda sg, t: CA + sg * t


def build(b):
    b.style(wall=STONE, trim=TRIM, roof=SLATE, frame=MAUVE, metal=ZINC, iron='iron_black', door=('wood_door', (1.0, .92, .80)), gutter=ZINC); lod = b.lod
    main = rng(b, lod); P = [block(b, sg, lod) for sg in (-1, 1)]; roofs_old(b, main, lod)
    for sg in (-1, 1): ends(b, sg, lod); porch(b, sg, lod)
    middle(b, main, lod); links(b, lod); new = addition(b, lod); entrance(b, lod); extras(b, main, P, lod)
    fine.finish(b, stones=True, doors=False, windows=False, rain=False, roof=False, services=False, lamps=False, wear=.4)
    bk.finer(b, {STONE[0]: KS})


# ------------------------------------------------------------------ windows of the old part
class Old(fine.FineWindow):
    """Two over two sash in a mauve box frame, deep in the stone: rock-faced lintel, slab sill on the first floor."""
    vary = True
    def __init__(s, w=1.0, h=2.12, lintel=.29, ext=.10, slab=False, mat=TRIM, recess=.25, reveal=JAMB, lights=(2, 2), proud=.028, **k): super().__init__(w, h, lights=lights, recess=recess, reveal=reveal, frame=MAUVE, sill=None, **k); s.lin, s.ext, s.slab, s.lm, s.proud = lintel, ext, slab, mat, proud
    def fill(s, g, lod):
        super().fill(g, lod)
        if lod == 0: R = s.ring(0); g.plate(poly(R).difference(poly(offset(R, -.055))), -s.recess - .02, -s.recess + .035, MAUVE, bevel=.012); g.plate(poly(offset(R, -.052)).difference(poly(offset(R, -.075))), -s.recess - .02, -s.recess + .012, MAUVE, bevel=.004)
    def trimwork(s, g, lod):
        w, h = s.w, s.h
        if s.lin: bk.lump(g, WORLD, -w / 2 - s.ext, w / 2 + s.ext, h, h + s.lin, s.proud, .035, s.lm, back=s.recess - .02)
        if s.slab and lod == 0: g.box(-w / 2 - .11, w / 2 + .11, -.12, -.004, -s.recess, .075, DRESS, bevel=.014, tint=openings.tone(g)); g.sweep([(-w / 2 + .01, 0), (w / 2 - .01, 0)], [(-s.recess, .02), (.05, -.006), (.05, -.02), (-s.recess, -.02)][::-1], DRESS, F=openings.UP, bevel=0)
        elif s.slab: g.plate(rect(-w / 2 - .1, -.12, w / 2 + .1, 0), 0, .06, DRESS, bevel=0)
    def drips(s): e = s.w / 2 + .06; return [(-e, .05, -.12, .7, 1.0), (e, .05, -.12, .7, .9)]


class Slats(openings.Opening):
    """Louvred opening in a mauve frame."""
    def __init__(s, w, h, recess=.2, mat=('metal_dark', (1.5, 1.45, 1.5)), frame=MAUVE, step=.075, reveal=JAMB, lintel=.29, head='flat'): s.w, s.h, s.recess, s.mat, s.frame, s.step, s.reveal, s.lin, s.head = w, h, recess, mat, frame, step, reveal, lintel, head
    def ring(s, lod): return opening_ring(s.w, s.h, s.head, None, (12, 3, 2)[lod])
    def cuts(s, lod): return [Cut(s.ring(lod), s.recess, 0, s.reveal)] if lod < 2 and s.recess > .01 else []
    def draw(s, g, lod):
        R = s.ring(lod); z = -s.recess if lod < 2 else 0
        if lod: g.plate(R, z - .02, z + (.012 if lod == 1 else .02), s.mat, sides=False, bevel=0, tint=arr([.55] * 3)); return
        g.plate(poly(R).difference(poly(offset(R, -.06))), z - .08, z + .02, s.frame, bevel=.008); g.plate(R, z - .1, z - .085, 'metal_dark', sides=False, bevel=0, tint=arr([.4] * 3)); I = poly(offset(R, -.055)); n = int(s.h / s.step)
        for i in range(n):
            y = (i + .5) * s.h / n; c = I.intersection(sbox(-9, y - .004, 9, y + .004))
            if not c.is_empty: x0, _, x1, _ = c.bounds; g.quads(arr([[(x0, y - .03, z + .0), (x1, y - .03, z + .0)]]), arr([[(x0, y + .024, z - .06), (x1, y + .024, z - .06)]]), (0, .8, .6), (0, .8, .6), arr([[(x0, 0), (x1, 0)]]), arr([[(x0, .08), (x1, .08)]]), s.mat); g.box(x0, x1, y - .036, y - .028, z - .004, z + .003, s.mat, bevel=0, skip='lrb')
        if s.lin: bk.lump(g, WORLD, -s.w / 2 - .1, s.w / 2 + .1, s.h, s.h + s.lin, .028, .035, TRIM, back=.18)


def pane(b, g, F, x, y, w, h, lights=(2, 2), frame=MAUVE, recess=.05, **k):
    """A sash set into timber."""
    if g.lod: g.glass(rect(x - w / 2, y, x + w / 2, y + h), .02, (w, h), F=F, org=(x - w / 2, y), lights=(lights[0], 2 * lights[1]), bar=.03, frame=.05, color=rgb(frame[1])); return
    q = b.cached(('pane', round(w, 2), round(h, 2), lights, str(frame), recess, str(k)), lambda p: fine.FineWindow(w, h, lights=lights, recess=recess, frame=frame, sill=None, **k).fill(p, 0), 3); g.merge(q, F.at(x, y, 0))


# ------------------------------------------------------------------ walls of the old part
def courses(b, m, W, low=True, high=True, corn=True):
    """Water table, sill course and the stone under the eaves."""
    if low: m.band([(0, -.27), (.05, -.27), (.085, -.24), (.10, -.21), (.10, -.10), (.085, -.075), (0, .0)], WT, mat=TRIM, sides=W, over=False)
    if high: m.band([(0, -.33), (.03, -.33), (.055, -.30), (.055, -.205), (.03, -.175), (.03, -.165), (.075, -.155), (.095, -.13), (.095, -.06), (.08, -.04), (0, .0)], SC, mat=TRIM, sides=W, over=True)
    if corn: m.band([(0, -.27), (.03, -.27), (.05, -.24), (.13, -.09), (.13, .0), (0, .0)], EV, mat=DRESS, sides=W, over=True)


def rng(b, lod):
    m = b.mass([(XR, Y(-1, T0 + .5)), (-4.95, Y(-1, T0 + .5)), (-4.95, Y(1, T0 + .5)), (XR, Y(1, T0 + .5)), (XR, Y(1, 3.6)), (XM, Y(1, 3.6)), (XM, Y(-1, 3.6)), (XR, Y(-1, 3.6))], top=EV, name='range'); o1, o2, ob = Old(1.0, F1[1], slab=True), Old(1.0, F2[1]), Old(1.0, BA[1], lintel=.26, frost=.5)
    for sg in (-1, 1):
        bk.put(m, o2, [(XR, Y(sg, t)) for t in RANGE + OVER], F2[0]); bk.put(m, o1, [(XR, Y(sg, t)) for t in RANGE], F1[0]); bk.put(m, ob, [(XR, Y(sg, t)) for t in RANGE], BA[0]); w, _ = bk.at(m, XR, Y(sg, 10)); w.put(oak(), bk.at(m, XR, Y(sg, 16.77))[1], 1.2)
    W = [w for w in m.walls if w.n[0] < -.9 or (abs(w.n[1]) > .9 and w.L < 1.2)]; courses(b, m, [w for w in W if w.n[0] < -.9 or w.L < 1.2]); [w.off() for w in m.walls if w not in W]; bk.put(m, Old(1.0, F1[1], slab=True), [(XM, C + d) for d in (-1.83, 0, 1.83)], F1[0]); bk.put(m, o2, [(XM, C + d) for d in (-1.83, 0, 1.83)], F2[0]); bk.put(m, ob, [(XM, C + d) for d in (-1.83, 0, 1.83)], BA[0]); bk.put(m, Old(.95, 1.76, lintel=.28), [(XM, C + d) for d in (-1.8, 0, 1.8)], 10.74)
    f, _ = bk.at(m, XM, C); f.top = [(0, 11.55), (.62, 12.8), (f.L - .62, 12.8), (f.L, 11.55)]
    for w in m.walls:
        if w.on and w.L < 1.2: w.top = [(0, 11.5), (w.L, 11.5)]
    f.band([(0, -.2), (.03, -.2), (.05, -.17), (.075, -.07), (.075, -.03), (0, .0)], 10.74, mat=TRIM)
    for w in m.walls:
        if w.on: bk.rocky(b, w, KS, v1=2.95, amp=.042); bk.rocky(b, w, KS, v0=2.95, amp=.032, bold=False, chance=.5)
    return m


def block(b, sg, lod):
    """One end block: outline with the recess, stone all round except the brick east wall."""
    R = [(X0, Y(sg, T0)), (X0, Y(sg, T1)), (XA, Y(sg, T1)), (XA, Y(sg, TR)), (XB, Y(sg, TR)), (XB, Y(sg, T1)), (X1, Y(sg, T1)), (X1, Y(sg, T0))]; low = b.mass(R, top=2.1, name='foot'); up = b.mass(R, top=EV, bottom=2.1, name='block', v0=low.v0)
    for w, q in zip(up.walls, low.walls): w.u0 = q.u0
    east = [w for w in up.walls if w.n[0] > .9 and w.L > 5][0]; east.mat = OLDBR[0]; inner = [w for w in up.walls if w.n[1] * sg < -.9 and w.L > 9]; out = [w for w in up.walls if w not in inner]; W = lambda m: [m.walls[w.i] for w in out]
    for w in up.walls:
        if w.n[1] * sg > .9 and w.L > 6: w.top = [(0, 10.42), (w.L, 10.42)]
        if w.n[1] * sg > .9 and w.L < 6: w.top = [(0, 10.12), (w.L, 10.12)]
        if abs(w.n[0]) > .9 and w.L < 1: w.top = [(0, 11.0), (w.L, 11.0)]
    courses(b, low, W(low), high=False, corn=False); courses(b, up, out, low=False, corn=False); up.band([(0, -.27), (.03, -.27), (.05, -.24), (.13, -.09), (.13, .0), (0, .0)], EV, mat=DRESS, sides=[w for w in out if abs(w.n[0]) > .9 and w.L > 5] + inner, over=True)
    o1, o2, ob = Old(1.0, F1[1], slab=True), Old(1.0, F2[1]), Old(1.0, BA[1], lintel=.26, frost=.5); lv = Slats(1.0, BA[1], lintel=.26)
    # fronts to the south and north
    P = [(gx + d, Y(sg, T1)) for gx in GX for d in (-1.605, 1.605)]; Q = [(-10.69 + d, Y(sg, TR)) for d in (-.92, .92)]; bk.put(up, o1, P + Q, F1[0]); bk.put(up, o2, P + Q, F2[0]); bk.put(low, ob, P, BA[0]); bk.put(low, lv, Q, BA[0])
    # west and east
    G = [Y(sg, 24.4 + d) for d in (-3.29, 0, 3.29)]; bk.put(up, o1, [(X0, y) for y in G], F1[0]); bk.put(up, o2, [(X0, y) for y in G], F2[0]); H = [Y(sg, 24.6 + d) for d in (-3.23, 0, 3.23)]; e1, e2 = Old(.92, F1[1], slab=True, reveal=OLDBR), Old(.92, F2[1], reveal=OLDBR); bk.put(up, e1, [(X1, y) for y in H], F1[0]); bk.put(up, e2, [(X1, y) for y in H], F2[0]); bk.put(low, ob, [(X1, y) for y in H], BA[0])
    if sg < 0: bk.put(low, ob, [(X0, y) for y in G], BA[0])
    else:
        bk.put(low, lv, [(X0, y) for y in (G[0], G[2])], .45); bk.put(low, Service(), [(X0, G[1])], .42)
        for d in (-1.2, 1.2): w, u = bk.at(low, X0, G[1] + d); barn_lamp(b, w.F.at(u, 1.78, 0))
    for w in out:
        q = low.walls[w.i]; bk.rocky(b, q, KS, amp=.042)
        if w is not east: bk.rocky(b, w, KS, v1=2.95, amp=.042); bk.rocky(b, w, KS, v0=2.95, amp=.032, bold=False, chance=.5)
    for w in inner: L = abs(XR - X0); bk.rocky(b, w, KS, u0=0 if sg > 0 else w.L - L, u1=L if sg > 0 else w.L, amp=.03, bold=False)
    # stones of the south front tooth into the brick
    if lod == 0:
        for i in range(17):
            z = 2.26 + i * .447; u0 = 0; L = .52 if i % 2 else .28; F = east.F; a, c = (0, L) if sg < 0 else (east.L - L, east.L)
            if z + .43 < 6.42 or z > 6.78: bk.lump(b.g, F, a + .004, c - .004, z + .004, min(z + .440, 9.72), .012, .03, (STONE[0].replace('_rockface', ''), (1.0, 1.0, 1.0)) if False else ('sandstone_buff_rock', (.62, .50, .52)), back=.03)
    return low, up


class Service(openings.Opening):
    """Segmental door to the cellar of the north block, under big voussoirs."""
    w, h = 1.78, 1.28
    def cuts(s, lod): return [Cut(opening_ring(s.w, s.h, 'segmental', .30, (8, 3, 2)[lod]), .55, 0, JAMB)] if lod < 2 else []
    def draw(s, g, lod):
        R = opening_ring(s.w, s.h, 'segmental', .30, (8, 3, 2)[lod]); z = -.5 if lod < 2 else .01; d = ('paint_smooth', '#8d7f77'); g.plate(poly(R).difference(sbox(-.004, 0, .004, 9)), z - .05, z, d, bevel=.004, sides=lod == 0)
        if lod == 0:
            for sg in (-1, 1): g.box(sg * .06 - .012, sg * .06 + .012, .62, .80, z, z + .05, 'metal_dark', bevel=.004); [g.box(sg * .86 - .03, sg * .86 + .03, y - .05, y + .05, z, z + .012, 'metal_dark', bevel=.002) for y in (.2, .75)]
        openings.voussoirs(g, s.w, s.h, 'segmental', .30, .26, 9, TRIM, out=.03, z0=-.3, rough=.03 if lod == 0 else 0)


def barn_lamp(b, F):
    g = b.g; b.lamp(*F.p((0, -.1, .34)), .5); m = 'iron_black'
    if g.lod: return
    g.box(-.05, .05, -.06, .06, 0, .02, m, F=F, bevel=.004); g.tube([F.p((0, 0, 0)), F.p((0, .03, .22)), F.p((0, .02, .34))], .014, m, n=7); g.lathe([(.17, -.12), (.175, -.11), (.165, -.04), (.12, .02), (.05, .05), (.045, .10), (0, .11)], m, F.at(0, 0, .34) * Frame((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), seg_=16, bevel=0, smooth=50); g.lathe([(0, -.10), (.12, -.09)][::-1], ('paint_smooth', '#e9dfc0'), F.at(0, 0, .34) * Frame((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), seg_=12, bevel=0)


# ------------------------------------------------------------------ roofs of the old part
TM, TR_, TG, TD, TS = 1.46, 1.50, 1.54, 1.46, 1.65        # tangents: end blocks, range, middle gable, big and small dormers


def roofs_old(b, main, lod):
    S = []; P = bk.plane; deck = lambda p: dict(p, mat=SEAM)
    for sg in (-1, 1):
        n = (0, sg); i = (0, -sg); y0, y1 = sorted((Y(sg, 17.6), Y(sg, 30.72))); wst, est = P((-21.92, 0), (-1, 0), 10.05, TM), P((.55, 0), (1, 0), 10.05, TM); ym = Y(sg, 24.35)
        S.append(([wst, est, P((0, Y(sg, 17.6)), i, 10.05, TM), P((0, Y(sg, 31.06)), n, 10.05, TM), P((0, Y(sg, 30.72)), n, 13.62, .784)], rect(-21.92, y0, .55, y1)))
        for gx, e in zip(GX, (wst, est)): x0, x1 = (-21.92, gx + 4.42) if gx < -10 else (gx - 4.42, .55); f = P((gx + (4.42 if gx < -10 else -4.42), 0), (1 if gx < -10 else -1, 0), 10.05 + TM * (4.87 if gx < -10 else 4.79) - 4.42 * TM, TM); S.append(([e, f], rect(x0, *sorted((ym, Y(sg, T1 + .27))), x1, max(ym, Y(sg, T1 + .27))) if False else rect(x0, min(ym, Y(sg, T1 + .27)), x1, max(ym, Y(sg, T1 + .27)))))
        for x0, x1 in ((-21.78, -11), (-10, .40)): S.append(([P((0, Y(sg, 24.42 - 3.08)), i, 17.72 - 3.08 * TD, TD), P((0, Y(sg, 24.42 + 3.08)), n, 17.72 - 3.08 * TD, TD)], rect(x0, Y(sg, 24.42) - 3.08, x1, Y(sg, 24.42) + 3.08), 'kid'))
        S.append(([P((-10.69 - 2.27, 0), (-1, 0), 19.45 - 2.27 * 1.55, 1.55), P((-10.69 + 2.27, 0), (1, 0), 19.45 - 2.27 * 1.55, 1.55)], rect(-10.69 - 2.27, min(ym, Y(sg, 30.5)), -10.69 + 2.27, max(ym, Y(sg, 30.5))), 'kid'))
        for t in DW: S.append(([P((0, Y(sg, t) - 1.16), (0, -1), 14.36 - 1.16 * TS, TS), P((0, Y(sg, t) + 1.16), (0, 1), 14.36 - 1.16 * TS, TS)], rect(-19.36, Y(sg, t) - 1.16, -14, Y(sg, t) + 1.16), 'kid'))
        for t in DE: S.append(([P((0, Y(sg, t) - 1.05), (0, -1), 14.22 - 1.05 * TS, TS), P((0, Y(sg, t) + 1.05), (0, 1), 14.22 - 1.05 * TS, TS)], rect(-9.5, Y(sg, t) - 1.05, -4.66, Y(sg, t) + 1.05), 'kid'))
    S.append(([P((-19.42, 0), (-1, 0), 10.05, TR_), P((-4.55, 0), (1, 0), 10.1, TR_), deck(P((-15.88, 0), (-1, 0), 15.38, .158)), deck(P((-8.05, 0), (1, 0), 15.38, .158))], rect(-19.42, Y(-1, 23), -4.55, Y(1, 23))))
    S.append(([P((0, C - 3.92), (0, -1), 17.5 - 3.92 * TG, TG), P((0, C + 3.92), (0, 1), 17.5 - 3.92 * TG, TG)], rect(-20.16, C - 3.92, -4.15, C + 3.92)))
    r = bk.roofscape(b, main, S, SLATE, cap=NIGHT); b.old_roof = r
    # eaves
    e = lambda P_, z, ov, **k: bk.eave(b, P_, z, ov, ZINC, MAUVE, **k)
    for sg in (-1, 1):
        o = lambda *p: list(p) if sg < 0 else list(p)[::-1]
        e(o((-21.92, Y(sg, 17.6)), (-21.92, Y(sg, T1 + .27))), 10.05, .50); e(o((.55, Y(sg, T1 + .27)), (.55, Y(sg, 17.6))), 10.05, .50); e(o((-19.42, Y(sg, 17.6)), (-21.92, Y(sg, 17.6))), 10.05, .66); e(o((.55, Y(sg, 17.6)), (-4.55, Y(sg, 17.6))), 10.05, .66)
        e(o((-14.60, Y(sg, 30.72)), (-6.72, Y(sg, 30.72))), 13.62, 1.0); e([(-19.42, Y(sg, 3.95)), (-19.42, Y(sg, 17.6))][::-sg], 10.05, .46)
        for y in (C + sg * 3.92,): e([(-20.16, y), (-18.4, y)][::-sg], 17.5 - 3.92 * TG, .30, strap=0)
    # metal curbs where the steep slates meet the low roof, ridge finials
    if lod < 2:
        for sg in (-1, 1): [b.box(x - .10, x + .10, min(Y(sg, 1.4), Y(sg, 21.2)), max(Y(sg, 1.4), Y(sg, 21.2)), 15.32, 15.47, ZINC, bevel=.02, skip='d') for x in (-15.90, -8.03)]
        for sg in (-1, 1):
            for x in (-15.3, -5.75): finial(b, x, Y(sg, 23.78), 19.06)      # on the two ends of the ridge (photograph 02)


def finial(b, x, y, z):
    """Photograph 02: a four-sided skirt of dark sheet on ridge and slopes that sweeps up into a slim neck, a flat collar, a pointed knob. Nearly black."""
    g = b.g; F = Frame((x, y, z)); d = z - float(b.old_roof.z(x, y + .34)); q = math.sqrt(2)
    if b.lod: g.lathe([(.34 * q, .05 - d), (.12 * q, .22), (.05 * q, .74), (.13, .78), (.13, .86), (.05, .90), (.12, 1.02), (.0, 1.20)], NIGHT, F, seg_=4, a0=45, a1=405, bevel=0, smooth=30); return
    g.lathe([(r * q, h) for r, h in ((.36, -d), (.36, .05 - d), (.27, -.04), (.185, .09), (.125, .24), (.085, .42), (.062, .60), (.055, .74))], NIGHT, F, seg_=4, a0=45, a1=405, bevel=0, smooth=30)
    g.lathe([(.05, .73), (.135, .735), (.145, .75), (.145, .82), (.135, .835), (.05, .845), (.042, .88), (.075, .91), (.118, .965), (.125, 1.01), (.10, 1.08), (.05, 1.14), (.0, 1.20)], NIGHT, F, seg_=12, bevel=0, smooth=40)


# ------------------------------------------------------------------ gables, shingles, big dormers of the end blocks
def round_window(b, F, cx, cy, r=.55, louvred=False):
    g = b.g; sq = rect(cx - .67, cy - .72, cx + .67, cy + .74); C_ = circle(cx, cy, r, [28, 12, 8][g.lod])
    if g.lod: g.plate(sq, 0, .035, MAUVE, F=F, bevel=0, sides=False); g.plate(C_, 0, .045, 'metal_dark', F=F, sides=False, bevel=0) if louvred or g.lod == 2 else g.glass(C_, .05, (2 * r, 2 * r), F=F, org=(cx - r, cy - r), lights=(2, 2), bar=.035, frame=.05, color=rgb(MAUVE[1])); return
    g.plate(poly(sq).difference(poly(C_)), -.12, .045, MAUVE, F=F, bevel=.012); g.sweep(rect(cx - .67, cy - .72, cx + .67, cy + .74), [(.0, .0), (.03, .0), (.03, .05), (.0, .062)], MAUVE, F=F, closed=True, bevel=.004); g.box(cx - .73, cx + .73, cy - .80, cy - .71, -.02, .10, MAUVE, F=F, bevel=.012); g.lathe([(r + .055, .04), (r + .05, .07), (r + .01, .075), (r - .005, .04), (r - .02, -.05)], MAUVE, F.at(cx, cy, 0), seg_=36, bevel=0, smooth=30)
    if louvred: G = Slats(2 * r, 2 * r, recess=.02, step=.07, head='circle', lintel=0); q = b.part(); G.draw(q, 0); g.merge(q, F.at(cx, cy - r, 0))
    else:
        g.glass(C_, -.06, (2 * r, 2 * r), F=F, org=(cx - r, cy - r), lights=(2, 2)); g.box(cx - .018, cx + .018, cy - r, cy + r, -.075, -.035, MAUVE, F=F, bevel=.003, skip='fbd'); g.box(cx - r, cx + r, cy - .018, cy + .018, -.075, -.035, MAUVE, F=F, bevel=.003, skip='lr')


def casing(b, F, xs, y0, w, h, side=.115, sill=True, lights=(2, 2)):
    """A row of sashes in one timber frame: head board, sill, casings, shingles may stand between them. Returns the outline to keep free of shingles."""
    g = b.g; x0, x1 = xs[0] - w / 2 - side, xs[-1] + w / 2 + side; H = y0 + h; boxes = [rect(x - w / 2 - side, y0 - .03, x + w / 2 + side, H + .02) for x in xs]
    for x in xs: pane(b, g, F, x, y0, w, h, lights, recess=.075)
    if g.lod: [g.plate(poly(q).difference(poly(rect(x - w / 2, y0, x + w / 2, H))), 0, .03, MAUVE, F=F, bevel=0, sides=False) for x, q in zip(xs, boxes)]
    else:
        for x, q in zip(xs, boxes): g.plate(poly(q).difference(poly(rect(x - w / 2, y0 - .001, x + w / 2, H))), -.16, .035, MAUVE, F=F, bevel=.008); g.plate(poly(rect(x - w / 2 - .035, y0 - .001, x + w / 2 + .035, H + .035)).difference(poly(rect(x - w / 2, y0 - .001, x + w / 2, H))), .03, .055, MAUVE, F=F, bevel=.008)
        g.sweep([(x0 - .03, H + .02), (x1 + .03, H + .02)][::-1], [(0, -.02), (0, .05), (.03, .055), (.07, .055), (.085, .085), (.105, .085), (.115, -.02)][::-1], MAUVE, F=F, bevel=.004)
        if sill: g.box(x0 - .04, x1 + .04, y0 - .10, y0 - .015, -.1, .11, MAUVE, F=F, bevel=.014); g.box(x0, x1, y0 - .16, y0 - .10, -.02, .045, MAUVE, F=F, bevel=.01)
    return boxes + [rect(x0 - .02, H + .022, x1 + .02, H + .115), rect(x0 - .02, y0 - .15, x1 + .02, y0)]


def ends(b, sg, lod):
    """Everything above the stone on one end block."""
    g = b.g; fr = lambda x0, x1, t: Frame.wall((x0, Y(sg, t)), (x1, Y(sg, t))) if sg < 0 else Frame.wall((x1, Y(sg, t)), (x0, Y(sg, t))); fx = lambda x0, x1, x: x - x0 if sg < 0 else x1 - x
    for gx, x0, x1 in ((GX[0], X0, XA), (GX[1], XB, X1)):
        F = fr(x0, x1, T1); L = x1 - x0; cx = fx(x0, x1, gx); ap = 10.05 + TM * 4.83; under = lambda x, d=.06: ap - d / math.cos(math.atan(TM)) - TM * abs(x - cx); P = [(max(0, cx - (ap - 10.42) / TM + .06), 10.42), (min(L, cx + (ap - 10.42) / TM - .06), 10.42), (cx, under(cx, .10))]; P = arr([(0, 10.42), (L, 10.42), (L, max(10.43, under(L, .1))), (cx, under(cx, .10)), (0, max(10.43, under(0, .1)))])
        keep = casing(b, F, [cx + d for d in (-2.02, -.675, .675, 2.02)], 10.86, .86, 1.72) + [rect(cx - .668, 14.50 - .718, cx + .668, 14.50 + .738)]; round_window(b, F, cx, 14.50, .55, louvred=(gx < -10)); bk.scales(b, F, P, RED, out=.03, tones=TILES, holes=keep, vary=.09)
        if lod < 2: g.box(-.02, L + .02, 10.40, 10.47, -.05, .07, PINK, F=F, bevel=.014)
        e = 4.46; T = [(cx + e, under(cx + e)), (cx, under(cx)), (cx - e, under(cx - e))]; bk.rake(b, F, T, .22, BOARD, w=.33)
        if lod == 0: [g.box(cx + s * (e - .24) - .15, cx + s * (e - .24) + .15, under(cx + e) - .20, under(cx + e) + .26, .02, .19, MAUVE, F=F, bevel=.02) for s in (-1, 1)]
        # strip of the inner slope that passes under the eave of the recess
        s = 1 if gx < -10 else -1; xa, xb = gx + s * 2.2, gx + s * 4.42; za, zb = ap - TM * 2.2, ap - TM * 4.42; ya, yb = Y(sg, TR), Y(sg, T1 + .27)
        if lod < 2: nn = unit(arr([s * TM, 0, 1])); g.face([(xa, ya, za), (xb, ya, zb), (xb, yb, zb), (xa, yb, za)], SLATE, n=nn); g.face([(xa, ya, za - .07), (xb, ya, zb - .07), (xb, yb, zb - .07), (xa, yb, za - .07)], MAUVE, n=-nn); g.face([(xb, ya, zb), (xb, yb, zb), (xb, yb, zb - .07), (xb, ya, zb - .07)], MAUVE, n=(s, 0, 0))
    # recess: shingled wall with two sashes
    F = fr(XA - 1.75, XB + 1.75, TR); L = XB - XA + 3.5; cx = fx(XA - 1.75, XB + 1.75, -10.69); keep = [q for d in (-.92, .92) for q in casing(b, F, [cx + d], 10.92, 1.0, 1.76)]; bk.scales(b, F, rect(0, 10.12, L, 13.42), RED, out=.03, tones=TILES, holes=keep, vary=.09)
    if lod < 2: g.box(1.75, L - 1.75, 10.10, 10.17, -.05, .08, PINK, F=F, bevel=.014)
    # louvred dormer above it
    F = fr(-10.69 - 2, -10.69 + 2, 30.12); timber(b, F.at(2, 13.98, 0), W=3.84, wall=1.86, apex=19.45 - 13.98, half=2.27, over=.38, deep=3.2, tan=1.55, xs=(-1.15, 0, 1.15), ww=1.03, wh=1.66, louvre=True, gab=(RED, TILES), sides=SLATE)
    # west and east dormers
    for x, f in ((X0 - .01, (-1, 0)), (X1 + .01, (1, 0))): yc = Y(sg, 24.42); F = Frame.wall((x, yc + 1), (x, yc - 1)) if f[0] < 0 else Frame.wall((x, yc - 1), (x, yc + 1)); timber(b, F.at(1, 10.88, 0), W=5.18, wall=2.36, apex=17.72 - 10.88, half=3.08, over=.36, deep=4.6, tan=TD, xs=(-1.53, 0, 1.53), ww=.98, wh=1.98, gab=(TAN, TANS), top=(3.52, .92, 1.62), sides=SLATE)


def timber(b, F, W, wall, apex, half, over, deep, tan, xs, ww, wh, louvre=False, gab=None, top=None, sides=None, y0=.16, small=False):
    """Timber dormer. F: wall frame at the middle of its foot. wall: height of the posts, apex: ridge of its roof (drawn with the main roof), half: half width at the eaves, over: how far the gable's boards stand out, top: (sill, w, h) of a window in the gable."""
    g = b.g; lod = g.lod; a = W / 2; u = lambda x, d=.06: apex - d / math.cos(math.atan(tan)) - tan * abs(x); e = half
    G = arr([(-a, wall), (a, wall), (a, u(a, .1)), (0, u(0, .1)), (-a, u(a, .1))])
    if lod == 2: g.plate(rect(-a, 0, a, wall), -.1, 0, MAUVE, F=F, sides=False, bevel=0); g.plate(G, -.05, .02, gab[0], F=F, sides=False, bevel=0); [g.glass(rect(x - ww / 2, y0, x + ww / 2, y0 + wh), .02, (ww, wh), F=F, org=(x - ww / 2, y0), lights=(2, 4), bar=.04, frame=.06, color=rgb(MAUVE[1])) for x in xs] if not louvre else None; return
    holes = [rect(x - ww / 2, y0, x + ww / 2, y0 + wh) for x in xs]
    g.plate(poly(rect(-a, 0, a, wall)).difference(shapely.unary_union([poly(q) for q in holes])), -.16, 0, PALE if not louvre else MAUVE, F=F, bevel=.008, sides=lod == 0)
    for x in xs:
        if louvre: q = b.cached(('lv', ww, wh), lambda p: Slats(ww, wh, recess=.06, step=.085, lintel=0).draw(p, p.lod)); g.merge(q, F.at(x, y0, 0))
        else: pane(b, g, F, x, y0, ww, wh, recess=.085)
    # cheeks in slate
    for s in (-1, 1):
        zc = lambda d: max(0, d * 1.46); P = [F.p((s * (a - .02), 0, -.02)), F.p((s * (a - .02), wall + .35, -.02)), F.p((s * (a - .02), wall + .35, -deep)), F.p((s * (a - .02), 0, -deep))]; g.face(P, sides, n=F.v((s, 0, 0)))
    if lod == 0:
        for s in (-1, 1): g.box(s * a - .055, s * a + .055, 0, wall, -.10, .035, PALE if not louvre else MAUVE, F=F, bevel=.01); g.box(s * (a - .0) - .03, s * a + .03, wall - .30, wall + .02, -deep * .55, .0, MAUVE, F=F, bevel=.01, skip='b')
        posts = [(xs[i] + ww / 2, xs[i + 1] - ww / 2) for i in range(len(xs) - 1)] + [(-a, xs[0] - ww / 2), (xs[-1] + ww / 2, a)]
        for p, q in posts:
            if q - p > .2: g.box(p + .035, q - .035, y0, y0 + wh, -.02, .022, PALE if not louvre else MAUVE, F=F, bevel=.006)
            if q - p > .4: g.box((p + q) / 2 - .012, (p + q) / 2 + .012, y0, y0 + wh, .0, .040, PALE, F=F, bevel=.006)
        g.box(-a - .09, a + .09, -.03, .07, -.06, .13, MAUVE, F=F, bevel=.016); g.box(-a - .03, a + .03, .07, .13, -.03, .055, MAUVE, F=F, bevel=.01); g.box(-a - .03, a + .03, y0 + wh + .03, wall - .10, -.03, .03, PALE if not louvre else MAUVE, F=F, bevel=.008)
    g.sweep([(a + .05, wall - .06), (-a - .05, wall - .06)], ([(0, -.05), (0, .06), (.04, .07), (.045, .10), (.10, .115), (.12, .115), (.14, .0), (.14, -.05)] if lod == 0 else [(0, -.02), (0, .09), (.13, .09), (.13, -.02)])[::-1], MAUVE, F=F, bevel=.004)
    keep = []
    if top:
        ty, tw, th = top; keep = casing(b, F.at(0, 0, .07), [0], ty, tw, th, side=.13)
    bk.scales(b, F, G, gab[0], out=.07, tones=gab[1], holes=keep, vary=.10); T = [(e, u(e)), (0, u(0)), (-e, u(e))]; bk.rake(b, F, T, over - .06, BOARD, w=.24 if small else .30)
    if lod == 0:   # boards under the eaves that stand out beside the cheeks
        for s in (-1, 1): x0, x1 = s * (a - .05), s * (e - .01); g.face([F.p((x0, u(x0) - .01, .0)), F.p((x1, u(x1) - .01, .0)), F.p((x1, u(x1) - .01, -deep * .8)), F.p((x0, u(x0) - .01, -deep * .8))], MAUVE, n=-F.v(unit(arr([s * tan, 1, 0])))); g.box(min(x1, x1 - s * .035), max(x1, x1 - s * .035), u(e) - .13, u(e) - .0, -deep * .8, over - .08, MAUVE, F=F, bevel=.006)


# ------------------------------------------------------------------ middle bay and the small dormers
def middle(b, main, lod):
    g = b.g; F = Frame.wall((XM, C + 3.6), (XM, C - 3.6)); ap = 17.5; u = lambda x, d=.06: ap - d / math.cos(math.atan(TG)) - TG * abs(x - 3.6); P = arr([(.66, 12.82), (6.54, 12.82), (3.6 + (ap - .2 - 12.82) / TG, 12.82), (3.6, u(3.6, .1)), (3.6 - (ap - .2 - 12.82) / TG, 12.82)]); h = (u(3.6, .1) - 12.82) / TG
    bk.scales(b, F, [(3.6 - h, 12.82), (3.6 + h, 12.82), (3.6, u(3.6, .1))], RED, out=.03, tones=TILES, vary=.09); T = [(3.6 + 3.9, u(7.5)), (3.6, u(3.6)), (3.6 - 3.9, u(-.3))]; bk.rake(b, F, T, .24, BOARD, w=.36)
    if lod < 2: g.box(.5, 6.7, 12.80, 12.87, -.05, .075, PINK, F=F, bevel=.014)
    if lod == 0:
        [bk.lump(g, F, 3.6 + s * 3.42 - .24, 3.6 + s * 3.42 + .24, 11.05, 11.50, .16, .03, TRIM, back=.2) for s in (-1, 1)]; bk.words(b, F.at(3.6, 6.60, .10), 'LINCOLN HALL', .27, mat=WHITE_, raised=.03, font='sans', track=.16); P = rect(3.6 - .60, 2.34, 3.6 + .60, 3.02); g.plate(P, -.02, .03, ('limestone_smooth', (.85, .82, .78)), F=F, bevel=.012); bk.words(b, F.at(3.6, 2.68, .0305), '1888', .26, mat=('limestone_smooth', (.55, .52, .5)), raised=.004, font='serif'); big_lantern(b, F.at(3.6, 6.05, .06))
    # brick back of the middle roof
    E = Frame.wall((-4.42, C - 3.7), (-4.42, C + 3.7)); g.plate([(0, 9.9), (7.4, 9.9), (7.4, 17.4 - TG * 3.7), (3.7, 17.36), (0, 17.4 - TG * 3.7)], -.1, 0, OLDBR, F=E, sides=False, bevel=0); bk.rake(b, E, [(3.7 + 3.9, 17.42 - TG * 3.9), (3.7, 17.42), (3.7 - 3.9, 17.42 - TG * 3.9)], .22, BOARD, w=.24)
    if lod == 0: D = arr([(3.7, 14.45), (4.05, 14.9), (3.7, 15.35), (3.35, 14.9)]); g.plate(poly(offset(D, .06)).difference(poly(D)), -.01, .02, DRESS, F=E, bevel=.006); g.plate(D, -.02, .004, 'metal_dark', F=E, sides=False, bevel=0)
    for sg in (-1, 1):
        for t in DW: y = Y(sg, t); timber(b, Frame.wall((XR, y + 1), (XR, y - 1)).at(1, 10.80, 0), W=1.42, wall=1.94, apex=14.36 - 10.80, half=1.16, over=.38, deep=3.0, tan=TS, xs=(0,), ww=.88, wh=1.58, gab=(TAN, TANS), sides=SLATE, small=True)
        for t in DE: y = Y(sg, t); timber(b, Frame.wall((-5.04, y - 1), (-5.04, y + 1)).at(1, 10.80, 0), W=1.32, wall=1.86, apex=14.22 - 10.80, half=1.05, over=.36, deep=2.6, tan=TS, xs=(0,), ww=.84, wh=1.50, gab=(TAN, TANS), sides=SLATE, small=True)


def big_lantern(b, F):
    """Six-sided iron lantern on a scrolled bracket over the middle windows."""
    g = b.g; m = 'iron_black'; b.lamp(*F.p((0, -.55, .85)), 1.2); g.box(-.07, .07, -.35, .35, 0, .03, m, F=F, bevel=.006); a = np.linspace(0, 1, 14); g.tube([F.p((0, .26 + .10 * math.sin(math.pi * t), .02 + .86 * t)) for t in a], .016, m, n=7); g.tube([F.p((0, -.22 + .46 * t ** 1.6, .02 + .62 * t)) for t in a], .013, m, n=6)
    th = np.linspace(0, TAU * 1.4, 22); g.tube([F.p((0, .06 + (.11 - .06 * q / th[-1]) * math.sin(q), .34 + (.11 - .06 * q / th[-1]) * math.cos(q))) for q in th], .010, m, n=5); g.tube([F.p((0, .27, .86)), F.p((0, .06, .86))], .008, m, n=5)
    K = F.at(0, -.42, .86) * Frame((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)); g.lathe([(0, -.36), (.03, -.35), (.045, -.30), (.02, -.27), (.12, -.235), (.125, -.21)], m, K, seg_=6, bevel=0, smooth=20); g.lathe([(.235, .22), (.27, .225), (.27, .245), (.15, .33), (.10, .40), (.10, .43), (.05, .46), (.02, .50), (0, .51)], m, K, seg_=6, bevel=0, smooth=20); n = 6; R = lambda r, k, z: (r * math.cos(k), r * math.sin(k), z)
    for k in range(n): q0, q1 = TAU * k / n, TAU * (k + 1) / n; g.tube([K.p(R(.12, q0, -.215)), K.p(R(.235, q0, .225))], .009, m, n=4, square=True); g.face([K.p(R(.115, q0, -.21)), K.p(R(.115, q1, -.21)), K.p(R(.23, q1, .22)), K.p(R(.23, q0, .22))], ('paint_smooth', '#cfc8b2'), n=K.v((math.cos((q0 + q1) / 2), math.sin((q0 + q1) / 2), -.2)))


# ------------------------------------------------------------------ porch
def oak(): return Oak()


class Oak(openings.Opening):
    """Pair of oak doors with glass in their upper halves, a lunette above, stone arch round them."""
    w, h = 1.86, 3.12; margin = .2
    def ring(s, lod): return opening_ring(s.w, s.h, 'round', None, (12, 4, 2)[lod])
    def cuts(s, lod): return [Cut(s.ring(lod), .30, 0, JAMB)] if lod < 2 else []
    def draw(s, g, lod):
        R = s.ring(lod); z = -.30 if lod < 2 else .02; m = g.sty['door']; a = s.w / 2; sp = s.h - a
        if lod: g.plate(poly(R).intersection(sbox(-9, 0, 9, sp)), z - .02, z, m, sides=False, bevel=0); g.glass(poly(R).intersection(sbox(-9, sp, 9, 9)), z, (s.w, a), org=(-a, sp), lights=(1, 1), bar=0, frame=.06, color=(.05, .04, .04)); return
        I = poly(offset(R, -.07)); g.plate(poly(R).difference(I.intersection(sbox(-9, -.1, 9, sp - .10))).difference(I.intersection(sbox(-9, sp + .04, 9, 9))), z - .10, z, ('paint_smooth', '#3b2b2b'), bevel=.008); q = polys(I.intersection(sbox(-9, sp + .04, 9, 9)))[0][0]; g.glass(q, z - .05, (s.w, a), org=(-a, sp), lights=(1, 1))
        for sg in (-1, 1):
            p = b_leaf(g, a - .075, sp - .115); g.merge(p, Frame((sg * (a - .072) / 2 * 1.0, .012, z - .045)) if sg > 0 else Frame((-(a - .072) / 2, .012, z - .045)))
        g.box(-a, a, -.05, .012, z - .1, .02, 'bluestone_smooth', bevel=.006, skip='lr'); openings.voussoirs(g, s.w, s.h, 'round', None, .30, 11, DRESS, out=.03, z0=-.2, joint=.007)


def b_leaf(g, w, h):
    """One oak leaf: glass above, six panels below, a long pull."""
    p = bk.geo_like(g); m = g.sty['door']; a = w / 2; gl = rect(-a + .13, h * .53, a - .13, h - .15); P = [rect(-a + .12 + i * (w - .24 + .05) / 2, y0, -a + .12 + i * (w - .24 + .05) / 2 + (w - .29) / 2, y1) for i in (0, 1) for y0, y1 in ((.14, h * .15), (h * .19, h * .31), (h * .35, h * .475))]
    p.plate(poly(rect(-a + .003, 0, a - .003, h)).difference(shapely.unary_union([poly(q) for q in P + [gl]])), -.045, 0, m, bevel=.004)
    for q in P: p.plate(q, -.04, -.022, m, sides=False, bevel=0); p.plate(offset(q, -.02), -.03, -.006, m, chamfer=(.022, .012))
    p.glass(offset(gl, .01), -.026, (w * .7, h * .32), org=(gl[0][0], gl[0][1])); p.sweep(gl[::-1], [(0, -.012), (0, .008), (.02, .008), (.028, 0)][::-1], m, closed=True, bevel=.002); x = a - .07; p.tube([(x, h * .40, 0), (x, h * .40, .055), (x, h * .40 + .30, .055), (x, h * .40 + .30, 0)], .011, 'bronze_patina', n=7); p.box(x - .025, x + .025, h * .54, h * .60, 0, .012, 'bronze_patina', bevel=.003)
    if g.rng.random() < .8: p.plate(rect(-a + .17, h * .55, -a + .17 + .20, h * .55 + .26), -.018, -.015, ('paint_smooth', '#f1efe8'), sides=False, bevel=0)
    return p


def porch(b, sg, lod):
    """Lean-to porch in the inner corner. t runs from the outer corner column (15.05) to the end block (18.3)."""
    g = b.g; xf, FL = -21.36, 1.17; ta, tb = 15.06, T0; y = lambda t: Y(sg, t); im = 3.34; o = lambda *p: list(p) if sg < 0 else list(p)[::-1]; zr = lambda t: 4.52 + (t - 15.06) * .565; ac = 16.86   # impost, slope of the roof, centre of the arch
    # front wall above the impost, with the arch; side wall above its lintel
    fr = b.mass([(xf, y(ta)), (xf + .5, y(ta)), (xf + .5, y(tb)), (xf, y(tb))], top=5.0, bottom=im, name='porch', v0=0.); w, u = bk.at(fr, xf, y(ac)); L = w.L; ua = bk.at(fr, xf, y(ta))[1]; T = [(0, zr(ta if ua < 1 else tb)), (L, zr(tb if ua < 1 else ta))]; w.top = T; bw = [q for q in fr.walls if q.n[0] > .9][0]; bw.top = [(0, T[1][1]), (L, T[0][1])]
    ring = arch(2.0, 0, 'round', None, [14, 5, 2][lod]); w.holes.append((Cut(ring, .5, 0, OLDBR, bottom=False), u, im)); bw.holes.append((Cut(ring, .02, 0, None, bottom=False), bw.L - u, im)); [q.off() for q in fr.walls if q.n[1] * sg > .9]
    side = [q for q in fr.walls if q.n[1] * sg < -.9][0]; side.off(); sm = b.mass([(xf, y(ta)), (XR + .05, y(ta)), (XR + .05, y(ta + .42)), (xf, y(ta + .42))], top=zr(ta) - .02, bottom=im, name='porch side', v0=0.); sm.capped = None; [q.off() for q in sm.walls if q.n[0] > .9 or q.n[0] < -.9]
    if lod < 2: [bk.rocky(b, q, KS, amp=.036, keep=[circle(u, im, 1.30, 24)] if q is w else ()) for q in (w, [q for q in sm.walls if q.n[1] * sg < 0][0])]
    F = w.F.at(u, im, 0)
    # brick arch: a ring of bricks on edge, every other one steps forward into the opening
    if lod == 0:
        n = 55; dt = math.pi / n
        for i in range(n):
            t = (i + .5) * dt; K = F.turn(math.degrees(t)); j = .0045; tn = openings.tone(g, .13); cut = 1.205 if i % 2 else 1.10
            for r0, r1 in ((1.004 if i % 2 else 1.004, cut - j), (cut + j, 1.305)): a0, a1 = r0 * dt / 2 - j / 2, r1 * dt / 2 - j / 2; g.plate([(r0, -a0), (r1, -a1), (r1, a1), (r0, a0)], -.06, .012 + g.rng.uniform(-.002, .002), (OLDBR[0], (.95, .9, .88)), F=K, bevel=.003, tint=tn, uv=(g.rng.uniform(0, 3), .008 + .064 * g.rng.integers(9)))
            if i % 2 == 0: g.box(.935, 1.004, -1.0 * dt / 2 + .006, 1.0 * dt / 2 - .006, -.11, .012, (OLDBR[0], (.95, .9, .88)), F=K, bevel=.004, tint=tn, skip='r')
        g.plate(np.concatenate([arch(2.61, 0, 'round', None, 20), arch(2.008, 0, 'round', None, 20)[::-1]]), -.05, .003, ('sandstone_red', (.9, .7, .65)), F=F, bevel=0)
    elif lod == 1: g.plate(np.concatenate([arch(2.6, 0, 'round', None, 5), arch(2.0, 0, 'round', None, 5)[::-1]]), 0, .02, OLDBR, F=F, bevel=0, sides=False)
    bk.words(b, w.F.at(u, 4.80, .045), 'MUSIC', .15, mat=WHITE_, raised=.03, font='sans', track=.12)
    # coping along the slope, slates behind it, eave to the side
    s_ = 1 if ua < 1 else -1; A, B_ = (ua - s_ * .10, zr(ta - .10)), (ua + s_ * L, zr(tb)); path = [B_, A] if s_ > 0 else [A, B_]
    if lod < 2: g.sweep(path, ([(-.02, -.55), (-.02, .06), (.02, .085), (.15, .085), (.19, .05), (.20, -.10), (.20, -.55)] if lod == 0 else [(0, -.5), (0, .08), (.19, .08), (.19, -.5)])[::-1], (DRESS[0], (.62, .68, .62)), F=w.F, bevel=.012)
    ry = lambda t: zr(t) + .06; nn = unit(arr([0, -sg * -.565 * -1, 1])); nn = unit(arr([0, sg * -.565, 1])); Q = [(xf + .42, y(ta - .28), ry(ta - .28)), (XR + .02, y(ta - .28), ry(ta - .28)), (XR + .02, y(tb), ry(tb)), (xf + .42, y(tb), ry(tb))]; g.face(Q, SLATE, n=nn)
    if lod == 0: g.face([(p[0], p[1], p[2] - .05) for p in Q], MAUVE, n=-nn); bk.eave(b, [(xf + .30, y(ta - .28)), (XR, y(ta - .28))] if sg < 0 else [(XR, y(ta - .28)), (xf + .30, y(ta - .28))], ry(ta - .28), .28, ZINC, MAUVE, drop=.16, soffit=False) if False else g.box(xf + .42, XR, y(ta - .28) - .02, y(ta - .28) + .02, ry(ta - .28) - .10, ry(ta - .28) - .0, ZINC, bevel=.008)
    # corner column, responds, lintel of the side opening
    if lod < 2:
        col(b, (xf + .29, y(ta + .30)), FL, im); [respond(b, p, d, FL, im) for p, d in (((xf + .29, y(tb - .02)), (0, -sg)), ((XR + .02, y(ta + .30)), (-1, 0)))]; g.box(xf + .02, XR, y(ta + .02), y(ta + .46), im - .02, im + .20, DRESS, bevel=.02)
        F2 = sm.at((xf + XR) / 2, y(ta)).F
    # base: floor, side wall, soffit
    gz = min(b.ground(xf - .3, y(ta)), b.ground(xf - .3, y(tb))) - .5; base = b.mass([(xf + .03, y(ta + .03)), (XR, y(ta + .03)), (XR, y(tb)), (xf + .03, y(tb))], top=FL - .09, bottom=gz, name='porch base'); [q.off() for q in base.walls if q.n[0] > .9 or q.n[1] * sg > .9]
    if lod < 2: [bk.rocky(b, q, KS, amp=.042) for q in base.walls if q.on]; g.box(xf - .04, XR, min(y(ta - .02), y(tb)), max(y(ta - .02), y(tb)), FL - .10, FL, ('concrete_smooth', (1, 1, 1)), bevel=.012)
    if lod == 0: g.box(xf + .5, XR, y(ta + .42), y(tb), 4.36, 4.40, ('stucco', '#8a7668'), bevel=0); lampy = y(ac); g.lathe([(.10, .0), (.10, -.03), (.02, -.05), (.02, -.28), (.05, -.30)][::-1], 'bronze_patina', Frame((-20.2, lampy, 4.36)), seg_=12, bevel=0); g.ball((-20.2, lampy, 3.92), .15, ('paint_smooth', '#f2e3b4'), n=12)
    b.lamp(-20.2, y(ac), 3.9, .8); b.walk([(xf - .04, y(ta)), (XR, y(ta)), (XR, y(tb)), (xf - .04, y(tb))], FL)
    # steps and rails
    ym = y(16.92); gb = b.ground(xf - 3.2, ym); n = int(clamp(round((FL - gb) / .145), 7, 11)); rise = (FL - gb) / n; S = Frame((xf - .02, ym, FL), (0, -1, 0), (1, 0, 0), (0, 0, 1)) if False else Frame((xf - .02, ym, FL), (0, -1, 0), (1, 0, 0)); fine.steps(b, S, 2.12, n, rise, .30, ('concrete_smooth', (1.0, 1.0, .98)), stone=9, kind='square', wear=.3); e = xf - .02 - .30 * n
    for d in (-.93, .93):
        if lod == 0: H = .92; P0, P1, P2 = arr([xf + .35, ym + d, FL]), arr([xf - .15, ym + d, FL]), arr([e + .10, ym + d, FL - rise * (n - .4)]); br = ('paint_smooth', '#6f6048'); g.tube([P0 + [0, 0, H], P1 + [0, 0, H], P2 + [0, 0, H], P2 + [-.34, 0, H]], .024, br, n=8); [g.tube([p, p + [0, 0, H]], .019, PIPE, n=8) for p in (P1, (P1 + P2) / 2, P2 + [-.12, 0, -.02])]; [g.lathe([(.05, 0), (.05, .01), (.028, .03)], PIPE, Frame(tuple(p)), seg_=10, bevel=0) for p in (P1, (P1 + P2) / 2, P2 + [-.12, 0, -.02])]


def leafy(g, F, r0, r1, h, mat, n=10):
    """Carved bell of a capital: two rows of leaves that curl out, a rope at the foot."""
    g.lathe([(r0, 0), (r0 * 1.12, .015), (r0 * 1.12, .05), (r0, .065), (r0 * 1.02, h * .3), (lerp(r0, r1, .5), h * .75), (r1, h)], mat, F, seg_=18, bevel=0, smooth=50)
    for row, (y, hh, c, k) in enumerate(((.06, .55, .75, 0), (.10, .86, 1.0, .5))):
        for i in range(n): bk.leaf(g, F.turn(360 * (i + k) / n) * Frame((lerp(r0, r1, .12 * row) * 1.0, 0, h * y), (0, 1, 0), (0, 0, 1)), TAU * r0 / n * 1.35, h * hh, (r1 - r0) * c, mat, n=5, m=6)


def col(b, p, z0, z1, d=.42):
    """Stout pink column: rock block, dressed pedestal, moulded base, carved capital, abacus."""
    g = b.g; F = Frame((*p, 0)); r = d / 2; top = z1; q = .29
    if g.lod: g.box(-q, q, -q, q, -.3, z0 + .28, DRESS, F=F, bevel=0, skip='d'); g.lathe([(r, z0 + .3), (r, top - .5), (.30, top - .13)], PINK, F, seg_=8, bevel=0); g.box(-.33, .33, -.33, .33, top - .13, top, DRESS, F=F, bevel=0); return
    gz = b.ground(p[0] - .4, p[1]) - .3
    for i in range(4): f = F.turn(90 * i) * Frame((0, -q, 0), (1, 0, 0), (0, 0, 1)); bk.lump(g, f, -q, q, max(gz, -.6), z0 - .18, .0, .04, ('sandstone_buff_rock', (.72, .56, .56)), back=.02)
    g.box(-q - .015, q + .015, -q - .015, q + .015, z0 - .19, z0 + .19, ('sandstone_buff_smooth', (.95, .86, .80)), F=F, bevel=.016); g.lathe([(.285, z0 + .19), (.30, z0 + .215), (.30, z0 + .25), (.275, z0 + .28), (.235, z0 + .295), (.225, z0 + .33), (.245, z0 + .35), (.25, z0 + .375), (.235, z0 + .40), (r, z0 + .41)], DRESS, F, seg_=24, bevel=0, smooth=50); g.lathe([(r, z0 + .41), (r * 1.0, (z0 + top) / 2), (r * .97, top - .56)], PINK, F, seg_=24, bevel=0); leafy(g, F.at(0, 0, top - .57), r * .97, .315, .42, DRESS, 9)
    g.box(-.33, .33, -.33, .33, top - .155, top - .10, DRESS, F=F, bevel=.012); g.box(-.365, .365, -.365, .365, top - .10, top, DRESS, F=F, bevel=.014)


def respond(b, p, d, z0, z1):
    """Half pillar against a wall with the same capital, d: direction away from the wall."""
    g = b.g; F = Frame((*p, 0), (-d[1], d[0], 0), (d[0], d[1], 0)); F = Frame((*p, 0), (d[1], -d[0], 0), (-d[0], -d[1], 0)); a = .23; out = .30; top = z1
    if g.lod: g.box(-a, a, -out, 0, z0, top, STONE, F=F, bevel=0, skip='db'); return
    g.box(-a - .03, a + .03, -out - .03, 0, z0, z0 + .32, DRESS, F=F, bevel=.02, skip='b'); g.box(-a, a, -out, 0, z0 + .32, top - .52, (STONE[0].replace('_rockface', ''), (1, 1, 1)), F=F, bevel=.02, skip='b'); g.box(-a - .02, a + .02, -out - .02, 0, top - .56, top - .51, DRESS, F=F, bevel=.012, skip='b')
    P = arr([(-out, top - .51), (-out - .02, top - .40), (-out - .10, top - .16), (0, top - .16), (0, top - .51)]); g.plate(P, -a, a, DRESS, F=F * Frame((0, 0, 0), (0, 1, 0), (0, 0, 1)), back=True, bevel=.006)
    for i in range(4): bk.leaf(g, F * Frame((-a + (i + .5) * a / 2, -out, top - .50), (1, 0, 0), (0, 0, 1)), .13, .33, .10, DRESS, n=5, m=6)
    g.box(-a - .05, a + .05, -out - .10, 0, top - .16, top, DRESS, F=F, bevel=.014, skip='b')


# ------------------------------------------------------------------ links between the two parts
class Pair(openings.Opening):
    """Modern window: units side by side in mauve metal, each a wide light and a narrow one, a hopper at the foot. units: [(width, side of the narrow light: -1, 0, 1)]."""
    def __init__(s, units=((1.32, -1), (1.32, 1)), h=2.42, post=.10, head=.26, recess=.10, rows=(.62, 1.40), reveal=None, louvre=False, blind=None): s.units, s.h, s.post, s.head, s.recess, s.rows, s.reveal, s.louvre, s.blind = units, h, post, head, recess, rows, reveal, louvre, blind; s.w = sum(u for u, _ in units) + post * (len(units) + 1)
    def cuts(s, lod): return [Cut(rect(-s.w / 2, 0, s.w / 2, s.h), s.recess, 0, s.reveal)] if lod < 2 and s.recess > .01 else []
    def drips(s): return [(0, s.w / 2, -.02, .5, .6)]
    def draw(s, g, lod):
        z = -s.recess if lod < 2 else .02; m = MAUVE; x = -s.w / 2 + s.post; H = s.h - s.head; bar = .05
        if lod: g.plate(rect(-s.w / 2, H, s.w / 2, s.h), z - .02, z + .02, m, sides=False, bevel=0)
        else: g.box(-s.w / 2, s.w / 2, H, s.h, z - .06, .045, m, bevel=.008, skip='b'); g.box(-s.w / 2, s.w / 2, H + .10, H + .13, z, .065, m, bevel=.004, skip='lrb'); g.box(-s.w / 2, s.w / 2, 0, .055, z - .06, .02, m, bevel=.006, skip='b')
        for i in range(len(s.units) + 1):
            q = -s.w / 2 + sum(u for u, _ in s.units[:i]) + s.post * i
            if lod == 0: g.box(q + .004, q + s.post - .004, 0, H, z - .06, .012, m, bevel=.006, skip='fbd'); g.box(q + s.post / 2 - .012, q + s.post / 2 + .012, 0, s.h, .0, .050, m, bevel=.004, skip='fbd')      # on a wall u is the front, d the back: with 'du' one looked through between the windows
            elif lod == 1: g.plate(rect(q, 0, q + s.post, H), z - .02, z + .03, m, sides=False, bevel=0)
        for u, nar in s.units:
            if s.louvre: Q = g.merge(cached_slats(g, u, H), Frame((x + u / 2, 0, z + .02))) if lod == 0 else g.plate(rect(x, 0, x + u, H), z - .02, z, ('metal_dark', (.8, .8, .8)), sides=False, bevel=0); x += u + s.post; continue
            g.panes += 1; rm = g.panes; g.glass(rect(x, 0, x + u, H), z - .03, (u, H), org=(x, 0), lights=(2, 3), room=rm, bar=.04 if lod else 0, frame=.04 if lod else 0, color=rgb(m[1]), blind=s.blind)
            if lod == 0:
                B = lambda x0, x1, y0, y1, d=.0: g.box(x0, x1, y0, y1, z - .055, z + .012 + d, m, bevel=.004, skip='b'); B(x, x + u, 0, .06); B(x, x + u, H - .05, H); B(x, x + .045, 0, H); B(x + u - .045, x + u, 0, H); c = x + .30 if nar < 0 else x + u - .30 if nar > 0 else None
                if c: B(c - bar / 2, c + bar / 2, 0, H)
                for y in s.rows: B(x, x + u, y - bar / 2, y + bar / 2)
                a0, a1 = (c + bar / 2, x + u - .045) if nar < 0 else (x + .045, (c - bar / 2) if nar > 0 else x + u - .045); y1 = s.rows[0] - bar / 2; [B(*q, d=.012) for q in ((a0, a1, .06, .11), (a0, a1, y1 - .055, y1), (a0, a0 + .055, .06, y1), (a1 - .055, a1, .06, y1))]
            x += u + s.post


def cached_slats(g, w, h): p = bk.geo_like(g); Slats(w, h, recess=0, step=.085, lintel=0).draw(p, 0); return p


def ribbon(b, F, units, z0, h=2.42):
    """Band of windows flush with a wall frame, from x = 0 on: [(kind, width)] with p post, n narrow light, w window."""
    g = b.g; x = 0
    for k, w in units:
        if k == 'p': g.box(x, x + w, z0, z0 + h - .26, -.10, .05, MAUVE, F=F, bevel=.008, skip='fbd') if g.lod < 2 else g.plate(rect(x, z0, x + w, z0 + h), -.02, .01, MAUVE, F=F, sides=False, bevel=0)
        else:
            op_ = b.__dict__.setdefault('rib', {}).setdefault((k, round(w, 2)), Pair(((w, 0 if k == 'n' else -1 if len(units) % 2 else 1),), h - .0, post=.0, head=.26, recess=0)); q = b.cached(('rib', k, round(w, 2)), lambda p: (setattr(p, 'wallmat', NEWBR), op_.draw(p, p.lod)), 3 if g.lod == 0 else 1); g.merge(q, F.at(x + w / 2, z0, 0))
        x += w
    if g.lod < 2: g.box(0, x, z0 + h - .26, z0 + h, -.12, .075, MAUVE, F=F, bevel=.008, skip='b'); g.box(0, x, z0 + h - .15, z0 + h - .12, .06, .095, MAUVE, F=F, bevel=.004, skip='b')


def band(b, w, z, h=.28, u0=0, u1=None, d=.035, mat=LIME, amp=.03):
    """Course of pale rock-faced blocks on one wall."""
    g = b.g; u1 = w.L if u1 is None else u1; I = [(p, q) for p, q in bk.spans(w, z, z + h, 0, u0, u1)] if w.ops else [(u0, u1)]
    for p, q in I:
        if g.lod: g.plate(rect(p, z, q, z + h), 0, d + .01, mat, F=w.F, sides=g.lod == 1, bevel=0); continue
        n = max(1, int(round((q - p) / 1.05))); X = np.linspace(p, q, n + 1); X[1:-1] += g.rng.uniform(-.14, .14, n - 1)
        for a, c in zip(X[:-1], X[1:]): bk.lump(g, w.F, a, c, z, z + h, d + g.rng.uniform(-.004, .004), amp, mat, back=.03, cell=.21)


def fascia(b, P, z0, z1, closed=False, out=.05, cornice=.0, seams=.55):
    """Zinc fascia with upright seams and a moulded top along a plan line."""
    g = b.g; pr = [(-.02, z0), (out, z0), (out + .02, z0 + .05), (out + .02, z0 + .14), (out, z0 + .17), (out, z1 - .12), (out + .05, z1 - .09), (out + .06, z1), (-.12, z1 + .01)] if g.lod == 0 else [(0, z0), (out, z0), (out + .03, z1), (-.12, z1)]; g.sweep(P, pr, ZINC, closed=closed, bevel=.004)
    if g.lod == 0:
        for a, c in seg(arr(P), closed):
            F = Frame.wall(a, c, 0)
            for u in bk.spread_(np.linalg.norm(c - a), seams): g.box(u - .008, u + .008, z0 + .17, z1 - .11, out - .01, out + .016, ZINC, F=F, bevel=0, skip='b')


def links(b, lod):
    g = b.g; TL, XL = 16.07, -.30
    m = b.mass([(-4.95, Y(-1, TL)), (XL, Y(-1, TL)), (12.6, Y(-1, TL)), (12.6, Y(1, TL)), (-4.95, Y(1, TL))], top=10.0, wall=NEWBR, name='link', rough=False); m.capped = (10.08, SEAM, None); ex = [b.mass([(-4.95, Y(sg, TL - .02)), (XL, Y(sg, TL - .02)), (XL, Y(sg, T0)), (-4.95, Y(sg, T0))], top=10.0, wall=NEWBR, name='link corner', rough=False) for sg in (-1, 1)]
    for sg, q in zip((-1, 1), ex):
        q.capped = (10.08, SEAM, None); w = [k for k in m.walls if k.n[1] * sg > .9][0]; w.top = [(0, 6.6), (w.L, 6.6)]; F = w.F; X = lambda x: (x + 4.95) if sg < 0 else (12.6 - x); fw = (lambda a, c: Frame.wall((a, Y(sg, TL)), (c, Y(sg, TL)))) if sg < 0 else (lambda a, c: Frame.wall((c, Y(sg, TL)), (a, Y(sg, TL))))
        U = [('w', .42), ('p', .16), ('n', .50), ('p', .16), ('w', 1.40), ('p', .16), ('w', 1.40), ('p', .16), ('n', .50), ('p', .16), ('w', 1.40), ('p', .16), ('w', 1.40), ('p', .16), ('n', .50), ('p', .16), ('w', 1.40), ('p', .16), ('w', 1.40), ('p', .16), ('w', .56)]; k = (12.48 + .0) / sum(v for _, v in U); U = [(a, v * k) for a, v in U]; A = fw(0, 12.48); ribbon(b, A.at(0, 0, .01), U if sg < 0 else U[::-1], 6.78)
        band(b, w, 6.49, .29, *sorted((X(XL), X(12.48)))); gz = lambda x: b.ground(x, Y(sg, TL + .5)); st = [(XL, .95, .40), (.95, 4.6, .68), (4.6, 8.35, .98), (8.35, 12.48, 1.20)]
        for a, c, z in st: band(b, w, z, .24, *sorted((X(a), X(c))), d=.06); L = sorted((X(a), X(c))); low = min(gz(a), gz(c)) - .5; g.plate(rect(L[0], low, L[1], z), 0, .05, BASE, F=F, bevel=0, uv=(w.u0, -low), sides=lod == 0)
        for x in (.75, 4.6, 8.45, 12.2):
            for z in (2.68, 5.35): lod == 0 and bk.lump(g, F, X(x) - .10, X(x) + .10, z - .14, z + .14, .02, .012, LIME, back=.02)
        fascia(b, [(XL, Y(sg, T0)), (XL, Y(sg, TL)), (12.48, Y(sg, TL))][::-sg], 9.20, 10.20)
        # glazed strip with the lower door in the corner
        E = Frame.wall((XL, Y(-1, T0)), (XL, Y(-1, TL))) if sg < 0 else Frame.wall((XL, Y(1, TL)), (XL, Y(1, T0))); L = T0 - TL; z0 = min(gz(.6), gz(1.6)) + .02; H = 9.2 - z0; dk = q.at(XL, Y(sg, 17)); dk.off(); n = max(4, int(round((H - 2.35) / .86))); rows = [2.35 + i * (H - 2.35) / n for i in range(n)]; c = Curtain(L - .04, H, cols=2, rows=rows, mull=.07, depth=.08, cap=.05, mat=MAUVE, recess=0, storey=3.4); p = b.part(); c.draw(p, lod); g.merge(p, E.at(L / 2, z0, -.12))
        if lod == 0: g.box(L / 2 + .02, L / 2 + .06, z0 + .9, z0 + 1.25, -.10, -.02, 'metal_dark', F=E, bevel=.006)
    # low penthouse from the middle gable to the new part
    pm = b.mass(rect(-4.42, CA - 2.0, 9.3, CA + 2.0), top=13.6, bottom=9.9, wall=ZINC, name='penthouse', rough=False); pm.capped = (13.72, SEAM, None); [q.off() for q in pm.walls if abs(q.n[0]) > .9]
    for s in (-1, 1): fascia(b, [(-4.42, CA + s * 2.0), (9.2, CA + s * 2.0)][::-s], 13.0, 13.80, out=.06)
    if lod == 0:
        for x, y, k in ((2.2, 5.2, 'ahu'), (6.4, -8.6, 'fan'), (3.2, -12.0, 'fan'), (7.4, 9.4, 'fan'), (-2.2, 6.3, 'box'), (-2.4, -7.6, 'box')): (fine.roof.ahu(b, x, y, 10.08, 2.6, 1.5, 1.3) if k == 'ahu' else fine.roof.fan(b, x, y, 10.08, d=.8) if k == 'fan' else b.plant(x, y, .9, .7, .8, z=10.08, kind='box'))


# ------------------------------------------------------------------ the part of 2000
def addition(b, lod):
    g = b.g; XW, XE, XMd = 12.48, 24.95, 23.4; TB, TS_, TF = 8.55, 18.87, 19.41; P = bk.plane; S = []; W2 = Pair(); Lv = Pair(louvre=True, h=2.42); out = []; ew = [12.05, 16.25]
    mid = b.mass([(9.2, YA(-1, 6.6)), (12.48, YA(-1, 6.6)), (12.48, YA(-1, TB + .3)), (XMd, YA(-1, TB + .3)), (XMd, YA(1, TB + .3)), (12.48, YA(1, TB + .3)), (12.48, YA(1, 6.6)), (9.2, YA(1, 6.6))], top=12.92, wall=NEWBR, name='new middle', rough=False)
    for sg in (-1, 1):
        R = [(XW, YA(sg, TB)), (XW, YA(sg, TS_)), (16.14, YA(sg, TS_)), (16.14, YA(sg, TF)), (24.40, YA(sg, TF)), (24.40, YA(sg, TS_ + .2)), (XE, YA(sg, TS_ + .2)), (XE, YA(sg, TB))]; m = b.mass(R, top=12.92, wall=NEWBR, name='new block', rough=False); out.append(m); fr = [w for w in m.walls if w.n[1] * sg > .9 and w.L > 6][0]; e = [w for w in m.walls if w.n[0] > .9 and w.L > 6][0]; ws = [w for w in m.walls if w.n[1] * sg > .9 and 2 < w.L < 6][0]; ww = [w for w in m.walls if w.n[0] < -.9 and w.L > 6][0]; ux = lambda w, x: (x - w.p0[0]) * w.d[0]
        cx = ux(fr, 20.27); ap = 13.6 + 5.4 * TM; un = lambda x: ap - .1 - TM * abs(x - cx); xr = lambda z: (ap - .1 - z) / TM; fr.top = [(0, min(12.92, un(0))), (0, un(0)), (cx, un(cx)), (fr.L, un(fr.L)), (fr.L, min(12.92, un(fr.L)))][1:4]
        fr.put(W2, cx, [3.05, 6.78, 10.48]); fr.put(Lv, cx, 14.20)
        for z, h in ((6.49, .29), (10.18, .29), (13.93, .27), (16.44, .27)): a = max(0, cx - xr(z + h)); c = min(fr.L, cx + xr(z + h)); band(b, fr, z, h, a, c)
        band(b, fr, 2.78, .26, d=.05); [band(b, q, z, .29) for q in (e, ws, ww) for z in (6.49, 10.18)]; [band(b, q, 2.78, .26, d=.05) for q in (e, ws, ww)]
        for q in m.walls:
            if q.L < .7 and lod < 2: [band(b, q, z, .29) for z in (6.49, 10.18)]
            low = min(b.ground(*q.xy(u, .4)) for u in (0, q.L / 2, q.L)) - .5
            if low < 2.6: g.plate(rect(0, low, q.L, 2.78), 0, .035, BASE, F=q.F, bevel=0, uv=(q.u0, -low), sides=lod == 0)
        # east windows, stone caps on the piers between the top ones
        U = [(YA(sg, t) - e.p0[1]) * e.d[1] for t in ew]; [e.put(W2, u, [3.05, 6.78, 10.48]) for u in U]; hw = W2.w / 2; piers = sorted([0] + [q for u in U for q in (u - hw, u + hw)] + [e.L]); [band(b, e, 12.62, .30, piers[i], piers[i + 1]) for i in range(0, len(piers), 2)]; band(b, ws, 12.62, .30)
        ww.put(W2, [ww.L * .3, ww.L * .7], 10.48)
        # dark glazed slot beside the gable bay
        s0 = ux(ws, 15.62); c = Curtain(.30, 10.0, cols=1, rows=12, mull=.03, cap=.02, mat=MAUVE, recess=.10); ws.put(c, s0, 2.62) if .2 < s0 < ws.L - .2 else None
        # roundel with a diamond
        q = fr.F.at(cx, 18.85, 0)
        if lod == 0: g.lathe([(.50, 0), (.50, .035), (.36, .035), (.36, -.05)], (NEWBR[0], (.9, .85, .8)), q, seg_=28, bevel=.004); g.lathe([(0, .0), (.36, .0)][::-1], ZINC, q, seg_=24, bevel=0); g.plate(arr([(0, -.30), (.30, 0), (0, .30), (-.30, 0)]), 0, .03, PIPE, F=q, bevel=.012)
        elif lod == 1: g.plate(circle(cx, 18.85, .42, 10), 0, .02, ZINC, F=fr.F, sides=False, bevel=0)
        # zinc frieze and eaves
        y0, y1 = YA(sg, 19.57), YA(sg, 7.9); o = lambda *p: list(p)[::1 if sg < 0 else -1]
        fascia(b, o((XW, YA(sg, TB)), (XW, YA(sg, TS_)), (16.12, YA(sg, TS_))), 12.92, 13.42, out=.10); fascia(b, o((24.42, YA(sg, TS_ + .2)), (XE, YA(sg, TS_ + .2)), (XE, YA(sg, TB))), 12.92, 13.42, out=.10); ev = lambda p, ov: bk.eave(b, p, 13.6, ov, PIPE, ZINC, drop=.17, strap=.9); ev(o((11.80, y1), (11.80, y0), (15.05, y0)), .58); ev(o((25.6, YA(sg, TF + .27)), (25.6, y1)), .55)
        T = [(cx + 5.36, ap - .07 - TM * 5.36), (cx, ap - .07), (cx - 5.36, ap - .07 - TM * 5.36)]; bk.rake(b, fr.F, T, .20, ZINC, w=.34)
        # roof solids
        n, i = (0, sg), (0, -sg); west, east = P((11.80, 0), (-1, 0), 13.6, TM), P((25.6, 0), (1, 0), 13.6, TM); S.append(([west, east, P((0, y0), n, 13.6, TM), P((0, y1), i, 13.6, TM)], rect(11.80, min(y0, y1), 25.6, max(y0, y1)))); S.append(([east, P((14.8, 0), (-1, 0), 13.6, TM)], rect(14.8, min(YA(sg, TF + .27), YA(sg, 13.7)), 25.6, max(YA(sg, TF + .27), YA(sg, 13.7)))))
        for x, d in ((25.0, 1), (12.42, -1)):
            yc = YA(sg, 13.9); a, c = sorted((x + d * .32, x - d * 6)); S.append(([P((0, yc - 1.9), (0, -1), 19.0 - 1.9 * 1.43, 1.43), P((0, yc + 1.9), (0, 1), 19.0 - 1.9 * 1.43, 1.43)], rect(a, yc - 1.9, c, yc + 1.9), 'kid')); F = Frame.wall((x, yc - 1), (x, yc + 1)) if d > 0 else Frame.wall((x, yc + 1), (x, yc - 1)); zinc_dormer(b, F.at(1, 14.35, 0), lod)
    top = dict(bk.flat_(19.6), mat=SEAM); S.append(([P((24.05, 0), (1, 0), 13.6, 1.5), P((11.80, 0), (-1, 0), 13.6, TM), top], rect(11.80, YA(-1, 13.75), 24.05, YA(1, 13.75)))); S.append(([P((9.0, 0), (-1, 0), 16.6, TM), P((0, YA(-1, 7.3)), (0, -1), 13.6, TM), P((0, YA(1, 7.3)), (0, 1), 13.6, TM), top], rect(9.0, YA(-1, 7.3), 20, YA(1, 7.3)))); S.append(([P((0, CA - 3.95), (0, -1), 13.74, .376), P((0, CA + 3.95), (0, 1), 13.74, .376)], rect(21, CA - 3.95, 26.98, CA + 3.95)))
    r = bk.roofscape(b, mid, S, SLATE, cap=ZINC); b.new_roof = r
    if lod == 0:      # ceiling under everything that stands out past the walls: from the ground one looked in behind the eaves and out through the slates
        from kit.core import tri2d
        over = shapely.unary_union([sbox(11.80, min(y0, y1), 25.6, max(y0, y1)) for y0, y1 in ((YA(sg, 19.57), YA(sg, 7.9)) for sg in (-1, 1))] + [sbox(x0, min(y0, y1), x1, max(y0, y1)) for y0, y1 in ((YA(sg, TF + .27), YA(sg, 13.7)) for sg in (-1, 1)) for x0, x1 in ((14.8, 16.14), (24.40, 25.6))] + [sbox(11.80, YA(-1, 13.75), 24.05, YA(1, 13.75)), sbox(21, CA - 3.95, 26.98, CA + 3.95)]).buffer(-.03).difference(shapely.unary_union([sbox(16.10, *sorted((YA(sg, TF - .3), YA(sg, 21.0))) [:1], 24.44, sorted((YA(sg, TF - .3), YA(sg, 21.0)))[1]) for sg in (-1, 1)])).difference(shapely.unary_union([Polygon(q.R) for q in b.masses if np.min(np.asarray(q.R)[:, 0]) > 9]).buffer(-.05))
        for R in polys(over): V, I = tri2d(R); g.add(np.c_[V, np.full(len(V), 13.585)], (0, 0, -1), V, I, ZINC, w=.3)
    # west end of the middle part rises above the link: zinc wall up to its roof
    w = [q for q in mid.walls if q.n[0] < -.9 and q.L > 9][0]; w.mat = ZINC[0]; w.top = [(0, 13.6), (2.1, 16.6), (w.L - 2.1, 16.6), (w.L, 13.6)]
    for q in mid.walls:
        if abs(q.n[1]) > .9 and q.xy(q.L / 2)[0] < 12: q.mat = ZINC[0]; q.top = [(0, 13.5), (q.L, 13.5)]
    # snow guards seen on the east slopes
    if lod == 0: fine.snow_guards(b, r, sides=['E'], kind='pad', rows=4, step=.62, start=.55, gap=.42, mat='metal_dark')
    return r


def zinc_dormer(b, F, lod):
    """Pointed dormer of the new part: paired louvres, sheet zinc gable with standing seams."""
    g = b.g; apex, half_, wall, a = 4.65, 1.9, 1.95, 1.62; u = lambda x: apex - .08 - 1.43 * abs(x)
    if lod == 2: g.plate(rect(-a, 0, a, wall), -.1, 0, MAUVE, F=F, sides=False, bevel=0); g.plate([(-a, wall), (a, wall), (0, u(0))], -.1, .02, ZINC, F=F, sides=False, bevel=0); return
    q = b.cached('zd', lambda p: Pair(((1.28, 0), (1.28, 0)), 1.90, post=.10, head=.14, recess=0, louvre=True).draw(p, p.lod)); g.merge(q, F.at(0, .02, 0)); g.plate(poly(rect(-a, 0, a, wall)).difference(poly(rect(-1.4, .02, 1.4, 1.92))), -.12, .0, ZINC, F=F, bevel=.006, sides=lod == 0); g.plate([(-a, wall), (a, wall), (a, u(a)), (0, u(0)), (-a, u(a))], -.1, .02, ZINC, F=F, sides=False, bevel=0); [g.face([F.p((s * a, 0, 0)), F.p((s * a, wall + .3, 0)), F.p((s * a, wall + .3, -3)), F.p((s * a, 0, -3))], ZINC, n=F.v((s, 0, 0))) for s in (-1, 1)]
    bk.rake(b, F, [(half_, u(half_)), (0, u(0)), (-half_, u(half_))], .26, ZINC, w=.16)
    if lod == 0: g.box(-a - .05, a + .05, wall - .02, wall + .08, -.02, .10, ZINC, F=F, bevel=.01); [g.box(x - .008, x + .008, wall + .08, u(x) - .12, .01, .038, ZINC, F=F, bevel=0, skip='b') for x in np.arange(-1.35, 1.4, .30)]


# ------------------------------------------------------------------ entrance on East Avenue
def entrance(b, lod):
    g = b.g; XF, XMd, h = 26.6, 23.4, 3.62; m = b.mass(rect(XMd - .5, CA - h, XF, CA + h), top=10.5, wall=NEWBR, name='entrance', rough=False); w = m['E']; w.top = [(0, 10.5), (1.12, 10.5), (1.12, 9.93), (w.L - 1.12, 9.93), (w.L - 1.12, 10.5), (w.L, 10.5)]; c = w.L / 2; z0 = b.ground(XF + .5, CA) + .02
    ring = opening_ring(5.24, 8.56 - z0, 'segmental', .36, [10, 4, 2][lod]); w.hole(ring, 2.6 if lod < 2 else .1, None, c, z0)
    # brick arch, stone sill of the bay window, bands
    if lod == 0: openings.voussoirs(g, 5.24, 8.56 - z0, 'segmental', .36, .36, 57, NEWBR, out=.012, z0=-.02, joint=.008) if False else [g.merge(p, w.F.at(c, z0)) for p in [b.cached('earch', lambda p: openings.voussoirs(p, 5.24, 8.56 - z0, 'segmental', .36, .34, 61, NEWBR, out=.014, z0=-.05, joint=.008))]]
    band(b, w, 9.65, .28, 1.12, w.L - 1.12, d=.06); [band(b, w, 10.22, .28, *q, d=.05) for q in ((0, 1.15), (w.L - 1.15, w.L))]
    # bay window between big mauve posts
    F = Frame.wall((XF, CA - h), (XF, CA + h)); L = 2 * h; ribbon(b, F.at(.82, 0, -.02), [('p', .04), ('n', .52), ('p', .30), ('w', 1.52), ('n', .42), ('w', 1.62), ('p', .30), ('n', .52), ('p', .04)], 9.95, 3.0); [g.box(x0, x1, 10.5, 12.95, -.3, .03, MAUVE, F=F, bevel=.012, skip='d') for x0, x1 in ((.02, .80), (L - 1.08, L - .02))]
    for q0, q1 in (((XMd, CA - h), (XF, CA - h)), ((XF, CA + h), (XMd, CA + h))): ribbon(b, Frame.wall(q0, q1).at(0, 0, -.02), [('p', .30), ('w', 1.20), ('p', .20), ('w', 1.20), ('p', .30)], 10.5, 2.45)      # the sides of the bay: they were open, one looked right through
    fascia(b, [(XMd, CA - h), (XF, CA - h), (XF, CA + h), (XMd, CA + h)], 12.92, 13.62, out=.14)
    # pediment
    if lod < 2: T = [(h + 3.9, 13.70), (h, 15.17), (h - 3.9, 13.70)]; g.plate([(h - 3.7, 13.66), (h + 3.7, 13.66), (h, 15.06)], -.1, .02, ZINC, F=F, sides=False, bevel=0); g.box(h - 3.95, h + 3.95, 13.56, 13.70, -.3, .36, PIPE, F=F, bevel=.02); bk.rake(b, F, T, .28, ZINC, w=.14)
    else: g.plate([(h - 3.9, 13.6), (h + 3.9, 13.6), (h, 15.15)], -.1, .1, ZINC, F=F, sides=False, bevel=0)
    if lod == 0: [g.box(x - .008, x + .008, 13.70, 15.0 - .376 * abs(x - h), .01, .036, ZINC, F=F, bevel=0, skip='b') for x in np.arange(h - 3.0, h + 3.05, .43)]
    bk.words(b, F.at(h, 9.41, .0), 'LINCOLN HALL', .215, mat=WHITE_, raised=.028, font='sans', track=.16); bk.words(b, F.at(h, 9.15, .0), 'MUSIC', .135, mat=WHITE_, raised=.02, font='sans', track=.12); bk.words(b, F.at(h, 8.96, .0), '256 EAST AVE', .085, mat=WHITE_, raised=.015, font='sans', track=.12)
    # deep recess: curtain wall at the back, glass box in front of it
    B = Frame.wall((XF - 2.55, CA - 2.62), (XF - 2.55, CA + 2.62)); cw = Curtain(5.24, 8.5 - z0, cols=6, rows=9, mull=.06, depth=.08, cap=.05, mat=MAUVE, recess=0); p = b.part(); cw.draw(p, lod); g.merge(p, B.at(2.62, z0, 0))
    if lod < 2:
        g.box(XF - 2.55, XF - .1, CA - 2.6, CA + 2.6, 8.15, 8.22, ('stucco', '#8f8a86'), bevel=0) if False else None; x0, x1, ya, yb, H = XF - 1.75, XF - .05, CA - 1.75, CA + 1.52, 2.15
        for (p0, p1), k in ((((x1, ya), (x1, yb)), 'f'), (((x0, ya), (x1, ya)), 's'), (((x1, yb), (x0, yb)), 's')):
            G = Frame.wall(p0, p1, z0); L_ = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); q = b.part(); (Vest(L_, H + .35) if k == 'f' else Curtain(L_, H + .35, cols=2, rows=[.55, 1.25, 1.95], mull=.08, depth=.06, cap=.03, mat=PALE, recess=0)).draw(q, lod); g.merge(q, G.at(L_ / 2, 0, 0))
        zt = z0 + H + .35; g.sweep([(x0, ya), (x1, ya), (x1, yb), (x0, yb)], [(0, 0), (.10, 0), (.12, .10), (.08, .14), (-.05, .16)], PALE, z=zt - .02, bevel=.006); g.face([(x0, ya, zt + .12), (x1, ya, zt + .12), ((x0 + x1) / 2 - .3, (ya + yb) / 2, zt + .48)], MAUVE); g.face([(x1, ya, zt + .12), (x1, yb, zt + .12), ((x0 + x1) / 2 - .3, (ya + yb) / 2, zt + .48)], MAUVE); g.face([(x1, yb, zt + .12), (x0, yb, zt + .12), ((x0 + x1) / 2 - .3, (ya + yb) / 2, zt + .48)], MAUVE)
    b.lamp(XF - 1.2, CA, z0 + 2.4, 1.0)
    if lod == 0:   # banners beside the arch
        for y in (CA - 3.10, CA + 3.10): G = Frame.wall((XF, y - .45), (XF, y + .45), 0); g.box(.02, .88, 3.25, 8.62, .07, .085, ('canvas', '#1f5a78'), F=G, bevel=.003); g.plate(rect(.02, 7.62, .88, 8.62), .085, .088, ('canvas', '#2f86a6'), F=G, sides=False, bevel=0); g.plate(rect(.02, 3.25, .88, 3.62), .085, .088, ('canvas', '#e8e6df'), F=G, sides=False, bevel=0); [bk.words(b, G.at(.45, z, .0865), t, .15, mat=('canvas', '#e9ece8'), raised=.0045, font='text', track=.04) for t, z in (('Listen', 6.35), ('Study', 5.60), ('Perform', 4.85))]; [g.tube([G.p((-.0, z, .078)), G.p((.92, z, .078))], .012, 'metal_dark', n=6) for z in (3.24, 8.63)]; [g.box(.42, .48, z - .03, z + .03, 0, .08, 'metal_dark', F=G, bevel=.004) for z in (3.24, 8.63)]
    # middle part: ribbon windows, stair strips, small windows beside the bay
    mid = next(q for q in b.masses if q.name == 'new middle'); e = [q for q in mid.walls if q.n[0] > .9 and q.L > 9][0]; e.top = [(0, 10.3), (e.L, 10.3)]; uy = lambda y: (y - e.p0[1]) * e.d[1]; band(b, e, 10.18, .29)
    for sg in (-1, 1):
        a, c = sorted((CA + sg * h, CA + sg * 8.5)); F2 = Frame.wall((XMd, a), (XMd, c)); U = [('p', .06), ('w', .98), ('p', .18), ('n', .30), ('w', .98), ('p', .16), ('w', .98), ('n', .30), ('p', .18), ('w', .84), ('p', .06)]; k = (c - a) / sum(v for _, v in U); ribbon(b, F2.at(0, 0, .02), [(p, v * k) for p, v in (U if sg < 0 else U[::-1])], 10.47, 2.45)
        s = Curtain(1.0, 5.82, cols=2, rows=[.86 * i for i in range(1, 7)], mull=.05, cap=.02, mat=MAUVE, recess=.12); e.put(s, uy(CA + sg * 7.88), 3.05); band(b, e, 8.87, .28, uy(CA + sg * 7.88) - .52, uy(CA + sg * 7.88) + .52); s2 = Curtain(.78, 5.82, cols=2, rows=[.86 * i for i in range(1, 7)], mull=.05, cap=.02, mat=MAUVE, recess=.12); e.put(s2, uy(CA + sg * 4.10), 3.05) if h + .45 < 4.10 else None; band(b, e, 8.87, .28, uy(CA + sg * 4.10) - .41, uy(CA + sg * 4.10) + .41)
        fascia(b, [(XMd, a), (XMd, c)], 12.92, 13.42, out=.08); a2, c2 = sorted((CA + sg * 3.95, CA + sg * 7.9)); bk.eave(b, [(24.05, a2), (24.05, c2)], 13.6, .5, PIPE, ZINC, drop=.17, strap=.9)


class Vest(openings.Opening):
    """Front of the glass box: two leaves between side lights."""
    def __init__(s, w, h): s.w, s.h = w, h
    def draw(s, g, lod):
        a = s.w / 2; X = [-a, -a + .62, 0, a - .62, a]; T = 2.12
        for x0, x1 in zip(X[:-1], X[1:]): g.panes += 1; g.glass(rect(x0, 0, x1, s.h), -.03, (x1 - x0, s.h), org=(x0, 0), lights=(1, 3), bar=.05 if lod else 0, frame=.05 if lod else 0, color=rgb(PALE[1]))
        if lod: return
        B = lambda x0, x1, y0, y1, d=0: g.box(x0, x1, y0, y1, -.07, .0 + d, PALE, bevel=.005)
        for x in X: B(max(-a, x - .045), min(a, x + .045), 0, s.h)
        B(-a, a, T, T + .10); B(-a, a, s.h - .10, s.h); [B(x0, x1, y - .025, y + .025) for x0, x1 in ((X[0], X[1]), (X[3], X[4])) for y in (.30, 1.05)]
        for x0, x1, s_ in ((X[1], X[2], 1), (X[2], X[3], -1)): B(x0 + .05, x1 - .05, .01, .22, .008); B(x0 + .05, x1 - .05, T - .11, T, .008); B(x0 + .045, x0 + .13, 0, T, .008); B(x1 - .13, x1 - .045, 0, T, .008); B(x0 + .1, x1 - .1, .98, 1.06, .008); x = x1 - .10 if s_ > 0 else x0 + .10; g.tube([(x, .86, 0), (x - s_ * .0, .86, .07), (x, 1.22, .07), (x, 1.22, 0)], .013, ('aluminium', '#d3d3cf'), n=7)
        g.plate(rect(X[1] + .25, 1.12, X[1] + .55, 1.40), -.026, -.022, ('paint_smooth', '#f1efe8'), sides=False, bevel=0); g.plate(rect(X[2] + .30, 1.12, X[2] + .48, 1.30), -.026, -.022, ('paint_smooth', '#f1efe8'), sides=False, bevel=0)


# ------------------------------------------------------------------ pipes, plates, small things
def pipe(b, w, u, top, v0=None, ov=.50, r=.055):
    """Square leaded downpipe with a swan neck from the trough."""
    fine.downpipe(w, u, top - .16, v0, kind='square', r=r, mat=PIPE, inlet=ov + .06, foot='shoe', step=2.4, jogs=((SC - .15, .10), (WT - .12, .11)))


class Off:
    """A wall seen a little in front of itself, for things that sit on a dressed stone."""
    def __init__(s, w, d): s.b, s.F = w.b, w.F.at(0, 0, d)


def extras(b, main, P, lod):
    g = b.g
    for sg, (low, up) in zip((-1, 1), P):
        w, u = bk.at(up, X0, Y(sg, 22.9)); pipe(b, w, u, 10.0); w, u = bk.at(up, X1, Y(sg, 22.8)); pipe(b, w, u, 10.0)
        w, u = bk.at(up, -10.69, Y(sg, TR)); pipe(b, w, u - .05, 13.55, ov=1.0)
        w, u = bk.at(main, XR, Y(sg, 4.15)); pipe(b, w, u, 10.0); w, u = bk.at(main, XR, Y(sg, 14.32)); pipe(b, w, u, 10.0)
        if lod == 0: w, u = bk.at(low, X0, Y(sg, 18.72)); g.plate(rect(u - .29, 1.42, u + .29, 1.84), -.02, .05, DRESS, F=w.F, bevel=.01); fine.plaque(Off(w, .05), u, 1.63, ['LINCOLN', 'HALL'], W=.46, H=.30, kind='bronze', size=.075)
    if lod == 0:
        w, u = bk.at(P[0][1], X1, Y(-1, 20.85)); bk.words(b, w.F.at(u, 6.20, .0), 'LINCOLN HALL', .23, mat=WHITE_, raised=.03, font='sans', track=.16); bk.words(b, w.F.at(u, 5.86, .0), 'MUSIC', .12, mat=WHITE_, raised=.02, font='sans', track=.12)
        # recess of the south front: standpipe and a flood light
        w, u = bk.at(P[0][0], -8.75, Y(-1, TR)); F = w.F.at(u, .55, 0); red = ('paint_smooth', '#8d2c22'); g.tube([F.p((0, 0, .02)), F.p((0, 0, .20))], .06, red, n=10); [(g.ball(F.p((s * .11, y, .22)), .075, red, n=10), g.lathe([(.05, 0), (.055, .06), (.04, .09), (0, .1)], 'bronze_patina', F.at(s * .11, y, .28), seg_=10, bevel=0)) for s in (-1, 1) for y in (-.02, .26, .5)]; g.box(-.05, .05, -.1, .6, .12, .2, red, F=F, bevel=.02)
        w, u = bk.at(P[0][0], -12.35, Y(-1, TR)); F = w.F.at(u, 1.72, 0); g.box(-.18, .18, -.12, .10, .10, .34, ('paint_smooth', '#dcdad2'), F=F, bevel=.02); g.box(-.03, .03, -.35, .0, .02, .12, 'metal_dark', F=F, bevel=.006); b.lamp(*F.p((0, -.1, .4)), .6)
        # vents and a hatch on the low roof
        for x, y in ((-12.9, 13.6), (-12.6, 8.9), (-12.7, -8.8), (-12.4, -11.4), (-14.6, 20.2)): z = 16.0 - .158 * abs(x + 12); fine.roof.fan(b, x, y + C, z - .05, d=.7)
        fine.snow_guards(b, b.old_roof, sides=['W'], kind='pad', rows=2, step=.75, start=.75, gap=.5, mat='metal_dark')
