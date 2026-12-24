"""Morrill Hall, 1866 to 1868, Wilcox and Porter. The first building of the university.

Counted from the 2009 to 2025 photographs, the 2010 quad photographs and aerials, measured in lidar and on the matched cameras (docs/quadcams.json)
  Plan        three parts, 16.2 + 18.0 + 16.2 m long, the end parts 0.57 m proud on both long sides. Turned 2.28 degrees (the outline in measure.json says 1.83).
  East, west  21 openings a floor, 7 + 7 + 7. End part: triple, door bay, triple. Middle: 3 singles, door bay, 3 singles.
              Basement 18 low windows a side (west, south part: 6 louvres). Ground floor 18 segment-headed windows and 3 doors.
              First and second floor 18 round-headed windows and 3 twin windows each. Sills run through on the middle part.
  South       2 windows a floor on 3 floors, 2 wide louvres below, 2 one-storey stone annexes at the corners (one flat-headed window south, one on the outer side).
  North       2 windows a floor on 3 floors, 1 low basement window at the west bay, downpipe in the middle that turns west near the ground.
  Dormers     17 a side: end part round, big, big, big, round; middle round, big, round, big, round, big, round. 2 big ones at each end. Small ones are full circles.
  Roof        steep hexagonal slates to 16.45, metal hip at 19 degrees, ridge 18.6. 2 chimneys on the ridge (21.2), 7 metal vents.
  Doors       3 a side. Middle: round arch, light and dark blocks, curved stair with balls. End parts: segment arch, square blocks and capped posts.
  Air conditioners stand where the 2010 photographs show them.
Guessed: the inside of the annexes' north ends, whether each air conditioner is still there today."""
from kit import *
from kit_ext import stone_row_a as sr, twins_fine as tf

INFO = dict(slug='morrill-hall', name='Morrill Hall', osm=[117968308], year=1868, old=True, landmark=True, rotation=-87.72, eye='-17,12,-7.4,-1,5', corner='nw', sun=[250, 30])
Z = dict(b0=.30, b1=1.54, wt=1.88, d=1.90, g0=2.42, g1=4.87, f0=6.30, f1=8.75, s0=10.0, s1=12.26, top=14.06, curb=16.42)
C0 = (.13, -.19)


class Morrill(tf.FineTwins):
    AC = {('s', 'E', 's'): [1], ('s', 'E', 'g'): [1], ('m', 'E', 's'): [0, 6], ('m', 'E', 'f'): [0, 2, 5], ('n', 'E', 'f'): [5], ('n', 'E', 'g'): [5],
          ('n', 'W', 's'): [1], ('n', 'W', 'f'): [0], ('n', 'W', 'g'): [2], ('m', 'W', 's'): [2, 4, 6], ('m', 'W', 'f'): [1], ('s', 'W', 's'): [2, 4], ('s', 'W', 'f'): [0], ('s', 'W', 'g'): [0, 1, 4, 6],
          ('s', 'S', 's'): [0, 1], ('s', 'S', 'g'): [1], ('n', 'N', 'g'): [0, 1], ('n', 'N', 'f'): [0]}


def shade(side, y, z):
    """How clean the stone is, read from photographs 2463, 2476, 1533, 2532 and the front views 01 and 03."""
    S = tf.smooth
    if side == 'S': return np.full(len(y), .98)
    if side == 'N': return .70 + .05 * S(z, 6, 13)
    if side == 'E': d = 1 - .10 * S(y, -9, -3) - .20 * S(y, -2, 5) + .05 * S(y, 9, 12); return d - .10 * (1 - S(z, .3, 2.6)) * S(y, -4, 3)
    d = .97 - .31 * S(y, -9.6, -7.5) + .04 * S(y, 9, 11); return d + .10 * S(-y, 0, 8) * S(z, 6, 12) * (y > -9)


def build(b):
    t = Morrill(b, C0, Z, wall=(1.0, 1.0, .97), wall_mid=(.98, .98, .97), small='round')
    t.fronts(louvred={('s', 'W')}); t.end(t.sp, 'S', base=False); t.end(t.np, 'N', base=False); w = t.np['N']; w.put(t.base, w.L / 2 + 2.05, Z['b0'] + .05)
    w = t.sp['S']; wide = sr.BaseLouvre(1.24, 1.62, recess=.2, fw=.08); [w.put(wide, w.L / 2 + q, -.08) for q in (-2.11, 2.08)]
    annexes(b, t); t.stonework(); t.roof(); t.dormers(); t.chimneys(); t.pipes(); doors(b, t); roofs(b, t); services(b, t)
    t.after([lambda: tf.stains(b, C0, shade), t.rooms])


PIPE = ('paint_smooth', (.052, .040, .038))


def services(b, t):
    top = tf.FineTwins.FOOT - .05; n = t.np['N']; sr.pipe(b, n, n.L / 2 - .04, top, kink=(2.57, n.L / 2 + 2.66), mat=PIPE, r=.06); q = t.sp['S']; sr.pipe(b, q, q.L / 2 + .01, top, r=.075, mat=PIPE); sr.pipe(b, q, q.L / 2 - .29, top - .1, r=.042, mat=PIPE, head=False)
    if b.lod < 2: b.g.tube([(*q.xy(q.L / 2 - .29, o), z) for o, z in ((.12, top - .3), (.12, top + .02), (.70, top + .16), (.70, top + 1.05), (.10, top + 1.3), (.10, top + 1.9))], .04, b.sty['frame'], n=8)
    white = ('paint_smooth', (.80, .80, .79))
    for side, u in (('E', -4.43), ('W', -5.69)): w = t.mid[side]; [w.text(s, w.L / 2 + u, v, h=h, font='sans', mat=white, raised=.03, out=.055, track=k) for s, v, h, k in (('MORRILL HALL', 5.845, .295, .13), ('ARTS AND SCIENCES', 5.52, .15, .16))]
    if b.lod: return
    g = b.g; e = t.sp['E']; F = e.F.at(e.L / 2 - 1.86, 8.62)   # rusty cream louvred box between the windows, on a pipe loop and two brackets
    R = ('paint_smooth', (.62, .47, .32)); g.box(-.46, .46, -.42, .42, .03, .58, R, F=F, bevel=.02); [g.box(.455, .475, -.3 + .075 * i, -.262 + .075 * i, .1, .52, ('paint_smooth', (.42, .36, .29)), F=F, bevel=.003) for i in range(9)]; g.box(-.4, .4, -.36, .36, .575, .59, ('paint_smooth', (.66, .55, .42)), F=F, bevel=.008); g.tube([(-.25, .41, .3), (-.25, .5, .3), (0, .56, .3), (.25, .5, .3), (.25, .41, .3)], .02, R, F=F, n=8); [g.tube([(q, -.72, .01), (q, -.42, .5)], .015, 'iron_black', F=F) for q in (-.3, .3)]
    # conduit on the south-west annex, and small wall lamps over the side doors
    for m, sd in ((t.sp, 'E'), (t.np, 'E'), (t.sp, 'W'), (t.np, 'W')): w = m[sd]; G = w.F.at(w.L / 2, Z['g1'] - .22, -.30); g.box(-.17, .17, -.03, .04, 0, .11, ('paint_smooth', (.7, .69, .66)), F=G, bevel=.01); g.box(-.15, .15, -.036, -.029, .02, .10, ('paint_smooth', (.95, .93, .85)), F=G, bevel=0); b.lamp(*G.p((0, -.1, .1)), .5)


def annexes(b, t):
    """Two square stone rooms at the south corners, quite rough, under small mansards of hexagonal slates."""
    lod = b.lod; T = b.sty['trim']; yw = t.c[1] - t.yp; y0 = t.c[1] - 27.62; win = sr.RowWindow(.96, 2.42, 'flat', rows=2, recess=.2); hs = 5.88
    for s in (-1, 1):
        x0, x1 = sorted((t.c[0] + s * 3.17, t.c[0] + s * 6.82)); m = b.mass(rect(x0, y0, x1, yw), hs, tint=(1.0, .98, .9), name='annex', rough=False, v0=t.sp.v0); m.hide('N'); f = m['S']; o = m['W' if s < 0 else 'E']; fu = f.L / 2 if s < 0 else f.L / 2; sd = [m[k] for k in 'WSE'] if False else ['S', 'E', 'W']
        for w, u in ((f, fu), (o, o.L / 2 + .06 * s)): w.put(win, u, 2.42); w.put(sr.LongSill(1.3, (-.45, .45), h=.16, rocky=.018), u, 2.42); b.extras.append(lambda w=w, u=u: lintel_(b, w, u, T))
        P = arr([(x0, yw), (x0, y0), (x1, y0), (x1, yw)]); tf.laid(b, P, [(-.02, 0), (.07, 0), (.075, .01), (.075, .23), (.03, .26), (0, .27)], 1.6, T, closed=False, rocky=.03, face=(.03, .205, .075), simple=[(0, 0), (.075, 0), (.075, .25), (0, .27)], var=.1)
        tf.laid(b, P, tf.ANNEX, 5.6, b.sty['frame'], closed=False, lo=3, hi=5, joint=.002, jit=.001, w=.35, top=.45, simple=[(0, 0), (.03, 0), (.18, .2), (.19, .28), (0, .29)], var=.02)
        for w in m.walls:
            if w.on: tf.faces(b, w, -2, 1.6, amp=.03); tf.faces(b, w, 1.88, 5.6, amp=.026, keep=[rect(q - .74, 4.84, q + .74, 5.13) for q in ((fu,) if w is f else (o.L / 2 + .06 * s,) if w is o else ())] + [rect(q - .72, 2.05, q + .72, 2.43) for q in ((fu,) if w is f else (o.L / 2 + .06 * s,) if w is o else ())])
        E = offset(m.R, .2); I = arr([(x0 + .22, y0 + .31), (x1 - .22, y0 + .31), (x1 - .22, yw + .02), (x0 + .22, yw + .02)]); E[2:, 1] = yw + .02; skip = (2,); sr.slopes(b, E, I, hs + .02, 7.22, None, 'slate_grey', skip=skip, hip=('zinc', (1.2, 1.2, 1.2)))
        for i, (F, Q, S) in enumerate(sr.slope_faces(E, I, hs + .02, 7.22)): sr.scales(b, F, Q, tints=t.slate) if i != 2 else None; b.g.plate(Q, -.035, -.025, ('metal_dark', (.6, .6, .6)), F=F, front=False, back=True, sides=False, bevel=0) if i != 2 and lod == 0 else None      # its underside: between eaves and slates one saw the sky
        b.g.prism(I, 7.2, 7.26, ('zinc', (.9, .9, .9)), bevel=.01, sides=lod < 2, corner=0)
        if lod < 2: b.g.sweep(I[[3, 0, 1, 2]], [(-.02, 0), (.06, -.02), (.075, .01), (.07, .06), (-.02, .085)], ('zinc', (1.25, 1.25, 1.25)), z=7.2)


def lintel_(b, w, u, T):
    if b.lod < 2: p = b.part(); t = tone(p, .06); p.plate(rect(-.64, 4.85, .64, 5.12), -.03, .045, T, bevel=.012, tint=t); tf.split_face(p, WORLD, -.6, .6, 4.885, 5.085, .045, .022, T, t); b.g.merge(p, w.F.at(u, 0))


def doors(b, t):
    lime = tf.COPING
    for side in 'EW':
        w = t.mid[side]; gz = b.ground(*w.xy(w.L / 2, 3.3)); tf.main_stair(b, w, w.L / 2, Z['d'], n=8 if side == 'E' else max(7, round((Z['d'] - gz) / .185)), extras=side == 'E')
        for m in (t.sp, t.np): q = m[side]; sr.block_stair(b, q, q.L / 2, Z['d'], tread=('bluestone_smooth', (.75, .76, .78)), pale=lime, rail=side == 'W')
    w = t.mid['E']; c = w.L / 2; tf.lantern(b, w.F.at(c - .01, 4.86, .055))
    if b.lod: return
    g = b.g; slab = ('marble_white', (.60, .61, .64)); p = b.part(); p.plate(rect(-.91, 0, .91, .615), -.03, .03, slab, bevel=.008); b.g.merge(p, w.F.at(c, 5.482)); ink = ('marble_white', (.20, .20, .21))
    for s, v, h in (('MORRILL HALL', .505, .085), ('NATIONAL HISTORIC LANDMARK', .40, .036), ('FIRST BUILDING OF THE UNIVERSITY', .335, .036), ('ERECTED 1868', .13, .062)): b.letters(w.F.at(c, 5.482 + v, .0305), s, h, mat=ink, raised=.0015, font='serif')
    # bronze plaque left of the door, dark plate in the jamb on the right
    B = ('bronze_patina', (1.05, .72, .55)); G = w.F.at(c - 2.02, 3.315); g.box(-.232, .232, -.215, .215, -.01, .028, B, F=G, bevel=.006); g.plate(Polygon(rect(-.232, -.215, .232, .215), [rect(-.21, -.193, .21, .193)]), .026, .036, B, F=G, bevel=.003)
    for i in range(11): y = .15 - .028 * i; a = float(g.rng.uniform(.1, .18)); [g.box(x0, x1, y - .0045, y + .0045, .027, .0295, ('bronze_patina', (2.0, 1.5, 1.2)), F=G, bevel=0, skip='d') for x0, x1 in tf_words(g.rng, -a, a)]
    H = w.F.at(c + 1.13, 3.18); g.box(-.19, .19, -.125, .125, .0, .100, ('metal_dark', (1.6, 1.3, 1.1)), F=H, bevel=.006); [b.letters(H.at(0, q, .1005), s, k, mat=('paint_smooth', '#b89c62'), raised=.003, font='serif') for s, q, k in (('MORRILL', .055, .045), ('HALL', -.02, .045), ('1868', -.085, .03))]
    door_things(b, w, c)
    for m, sd in ((t.sp, 'E'), (t.np, 'E'), (t.sp, 'W'), (t.np, 'W')): side_things(b, m[sd], sd)
    side_things(b, t.mid['W'], 'W', z=-.43)


def tf_words(r, a, c):
    x = a
    while x < c - .012: L = min(float(r.uniform(.016, .05)), c - x); yield x, x + L; x += L + .008


def door_things(b, w, c):
    """Card lock, pull, no-smoking sticker, hinges and closer on the east door."""
    g = b.g; z = -.43; F = w.F.at(c, Z['d'], z); S = ('aluminium', '#c4c8ca')
    g.box(.03, .10, .98, 1.26, 0, .035, S, F=F, bevel=.006); g.box(.045, .085, 1.17, 1.245, .034, .038, ('metal_dark', (.5, .5, .55)), F=F, bevel=0); g.tube([(.065, 1.05, .03), (.065, 1.05, .07), (.165, 1.05, .07)], .009, S, F=F, n=8); g.tube([(-.05, 1.02, .0), (-.05, 1.02, .05), (-.05, 1.23, .05), (-.05, 1.23, 0)], .009, S, F=F, n=8)
    g.box(-.42, -.32, 1.38, 1.53, .001, .004, ('paint_smooth', (.95, .95, .94)), F=F, bevel=0); g.lathe([(.034, 0), (.034, .002), (.026, .002), (.026, 0)], ('paint_smooth', (.7, .05, .05)), F.at(-.37, 1.475, .004), seg_=20); g.box(-.022, .022, -.004, .004, .004, .0055, ('paint_smooth', (.7, .05, .05)), F=F.at(-.37, 1.475, .001).turn(45), bevel=0)


def side_things(b, w, sd, z=None):
    g = b.g; F = w.F.at(w.L / 2, Z['d'], -.55 if z is None else z); S = ('aluminium', '#b9bdbf'); [g.tube([(q, .98, 0), (q, .98, .05), (q, 1.24, .05), (q, 1.24, 0)], .009, S, F=F, n=8) for q in (-.055, .055)]; g.box(-.36, -.27, 1.44, 1.57, .001, .003, ('paint_smooth', (.92, .92, .9)), F=F, bevel=0); g.box(-.33, -.3, 1.49, 1.53, .003, .0036, ('paint_smooth', (.12, .2, .5)), F=F, bevel=0)


def roofs(b, t):
    """Vents, hatches and hoods, placed from the aerials."""
    if b.lod == 2: return
    g = b.g; al = ('aluminium', '#a9acad'); P = lambda x, y, up=0: Frame((t.c[0] + x, t.c[1] + y, t.rz(x, y) + up))
    for x, y in ((-3.35, -17.0), (-3.46, 17.84)): g.box(-.62, .62, -.62, .62, -.3, .55, al, F=P(x, y), bevel=.03); g.box(-.7, .7, -.7, .7, .55, .62, al, F=P(x, y), bevel=.02); [g.box(-.5, .5, .06 + k * .11, .1 + k * .11, -.632, -.622, ('metal_dark', (.8, .8, .8)), F=P(x, y).turn(90 * q) * Frame((0, 0, 0), (1, 0, 0), (0, 0, 1)), bevel=0) for k in range(4) for q in range(4)]
    for x, y in ((-3.2, -11.4), (-3.17, .12), (-2.98, 11.5)): g.lathe([(.3, -.3), (.3, .32), (.46, .34), (.46, .52), (.3, .66), (.1, .72), (0, .72)], al, P(x, y), seg_=18)
    for x, y in ((3.1, -14.6), (2.6, -11.6)): g.box(-.45, .45, -.4, .4, -.3, .42, al, F=P(x, y), bevel=.02); g.lathe([(.34, 0), (.34, .5)], al, Frame(P(x, y).p((.2, -.5, .5)), (1, 0, 0), (0, 0, 1)), seg_=16); g.lathe([(.4, 0), (.34, .12), (.0, .12)], al, Frame(P(x, y).p((.2, .52, .5)), (1, 0, 0), (0, 0, 1)), seg_=16) if b.lod == 0 else None
    for x, y in ((2.4, 9.6), (1.6, -5.8), (-1.4, 5.0)): g.lathe([(.16, -.2), (.16, .5), (.26, .52), (.26, .6), (0, .72)], ('copper_brown', (.8, .8, .8)), P(x, y), seg_=12)


from kit.core import WORLD
from kit.openings import tone
