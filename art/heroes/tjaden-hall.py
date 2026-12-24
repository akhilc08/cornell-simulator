"""Olive Tjaden Hall (Franklin Hall), 1881-83, Charles Babcock. Red sandstone Gothic with a tower at one corner.

STUDY. Local metres, turned 2.35 degrees (wall lines through 13,000 photo points and the lidar roof planes agree), z above 245.81.
Read off some 30 straightened photographs of March 2010 with the darkroom's cameras, heights checked by crossing sight lines from
two to six standpoints (2 to 5 cm), roofs from the 2020 lidar. North side: only aerials and lidar exist, its windows are a guess.

STONE   walls: random rock-faced ashlar, mauve-brown to red Medina sandstone with pink joints. Base (to 2.0): level courses of 0.262, 0.15 proud,
        a smooth red splayed course on top (2.0..2.2), a longer foot course at the ground. Trim: greyish buff sandstone. Quoins 0.40/0.25 long, 0.25 high,
        drafted margin round a rough panel. Names on cream half rounds. Two pink granite columns on the balcony, four slim ones at the door.
SOUTH   from the left. TOWER 5.50 square: door under a timber hood, 1 arched light, 2 medallions, 2 arched lights, corbel table, storey 0.2 wider with
        4 square lights on every side. HALL BAY: 3 basement lights, 3 windows (Galileo, Newton, Galvani), 4 tall windows (Paracelsus, Agricola,
        Van Helmont, Stahl), flat strip carrying the chimney. MIDDLE BAY: 2 + 2 (Volta, Rumford), 2 medallions, 3 square-headed. LEAN-TO: 1 window over 2
        lights, slate slope with a patch of darker slates, stone coping on its west edge. GABLE: door arch in three orders, 3 arched, 3 square,
        2 arched lights, 59 degree coping. EAST PART: 5 tall lights to the ground (Brewster, Young, Boyle, Ampere, Oersted), 4 above (Wolff,
        Boussingault, Hofmann, Bunsen), balcony on two piers with a roof of six stone slabs, 2 medallions (Dalton, Berzelius), 6 square-headed.
EAST    6 bays, second floor with 4 arched windows and 3 air conditioners, 4 plaques, attic storey hung with slates between maroon frames, 44 degree roof
        above it, 3 chimneys.   WEST  3 bays like the hall, a chimney breast corbelled out at 11..12 with a window in it, stone cap at 19.6, 1 dormer.
ROOF    67.6 degrees from the eave (y -8.73, z 13.06) to the deck edge (y -6.40, z 18.78). Slates 0.157 to the course, grey-green and buff, red ones at
        z 14.26..14.7, 15.95..16.4, 17.5..17.8. 8 dormers south, hood tip 17.35. Spire: eave 19.45, slates to 27.0 in 69 courses, metal cap 27.64, cresting."""
from kit import *
from kit.core import *
from kit.core import seg
from kit import profiles as pf
from kit_ext import tjaden as T
from kit_ext.tjaden import FAR, JOINT, RED, RROCK, BUFF, ROCK, CREAM, TRIM, PAINT, LEAD, GREY, WARM, Sash, rocks, frusta, rocky, coursed, run, quoins, slates, slope_frame, medallion, ring_of, foliate, shaft_base, arc_text, line_text, vary
from kit_ext import fine
from kit_ext.fine.doors import frame_leaf, butt, pull, notices
from kit_ext.fine.core import inside, OVOLO, pipe

INFO = dict(slug='tjaden-hall', name='Olive Tjaden Hall', osm=['w35068418'], year=1881, old=True, landmark=True, rotation=2.35, corner='sw', eye='-6,-34,1,-8,7,58', sun=[218, 34])

XW, XE, YS, YN, XA, YA = -20.0, 21.45, -8.37, 7.97, 5.15, 14.05        # main walls: west, east, south, north, and the north-east wing
TX0, TX1, TY0, TY1 = -20.53, -15.03, -10.47, -4.97; TC = (-17.78, -7.72)
GX0, GX1, GY, GC = .82, 6.90, -10.21, 3.86; LX, LY = -2.88, -10.13; DC = 3.84
RT = (.98, .98, .98); PINK = ('granite_grey', (1., .70, .64)); DARK = ('metal_dark', (.8, .8, .8)); GREYBLUE = ('paint_smooth', '#6f6d80')
E0, ED = 13.06, .36                                                    # eave of the slates: height, distance from the wall
ZS = [1.98 - .262 * k for k in range(11)]
SPLAY = [(-.01, 1.975), (.158, 1.975), (.158, 2.065), (.012, 2.2), (-.01, 2.2)]
STRING = [(-.01, 0), (.045, .0), (.07, .012), (.078, .035), (.082, .05), (.082, .195), (.05, .222), (-.01, .225)]


def U(w, x, y): return float((arr([x, y]) - w.p0) @ w.d)
def redz(z): return ((z > 14.26) & (z < 14.72)) | ((z > 15.94) & (z < 16.41)) | ((z > 17.49) & (z < 17.79))


def put(m, op, pts, z):
    for x, y in pts: w = m.at(x, y); w.put(op, U(w, x, y), z)


def band_blocks(b, w, z0, z1, spans, tint=TRIM):
    """Pale rough blocks between the lintels: they tie the windows of a storey together."""
    R = []
    for a, c in spans: a, c = sorted((a, c)); J = a + T.lengths(b.g.rng, c - a, .45, .8); R += [(p + .003, z0, q - .003, z1) for p, q in zip(J[:-1], J[1:])]
    w.keep = getattr(w, 'keep', []) + [sbox_(*r) for r in R]
    if b.lod == 0: t = vary(b.g.rng, len(R), .09, .03) * tint; frusta(b.g, w.F, R, .013, .005, BUFF, t, .45); rocks(b.g, w.F.at(0, 0, .012), arr(R) + [.03, .025, -.03, -.025], .02, ROCK, t, .5, None, (2, 1), edge=.015, base=.0005)
    elif b.lod == 1: [b.g.plate(rect(*r), 0, .012, BUFF, w.F, sides=False, bevel=0, tint=tint) for r in R]


def sbox_(*r):
    from shapely.geometry import box
    return box(*r)


# ------------------------------------------------------------------ walls
def masses(b):
    M = {}; WALL = JOINT if b.lod == 0 else FAR
    M['main'] = m = b.mass([(XW, YS), (XE, YS), (XE, YA), (XA, YA), (XA, YN), (XW, YN)], top=12.95, wall=WALL, name='main', rough=False, corner=.012)
    M['gable'] = g = b.mass([(GX0, GY), (GX1, GY), (GX1, YS + .3), (GX0, YS + .3)], top=13.1, wall=WALL, name='gable', rough=False, corner=.012); g['N'].off(); g['S'].top = [(0, 13.8), (GC - GX0, 19.1), (GX1 - GX0, 13.8)]
    M['lean'] = l = b.mass([(LX, LY), (GX0 + .1, LY), (GX0 + .1, YS + .3), (LX, YS + .3)], top=6.35, wall=WALL, name='lean-to', rough=False, corner=.012); l['N'].off(); l['E'].off(); w = l['W']; w.top = [(0, 9.45), (.3, 9.45), (w.L, 6.72)]
    M['tower'] = b.mass([(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)], top=16.4, wall=WALL, name='tower', rough=False, corner=.012)
    e = .22; M['top'] = b.mass([(TX0 - e, TY0 - e), (TX1 + e, TY0 - e), (TX1 + e, TY1 + e), (TX0 - e, TY1 + e)], top=19.3, bottom=16.36, wall=WALL, name='tower top', rough=False, corner=.012)
    for k, x0, x1 in (('p1', 11.75, 12.43), ('p2', 14.02, 14.70)): M[k] = p = b.mass([(x0, -9.03), (x1, -9.03), (x1, YS + .2), (x0, YS + .2)], top=4.52, wall=WALL, name='pier', rough=False, corner=.012); p['N'].off()
    M['strip'] = p = b.mass([(-7.12, YS - .10), (-6.33, YS - .10), (-6.33, YS + .2), (-7.12, YS + .2)], top=12.95, wall=WALL, name='strip', rough=False, corner=.012); p['N'].off()
    for k, y0, y1, o in (('e1', -6.75, -5.6, .22), ('e2', 2.25, 3.5, .55), ('e3', 11.55, 12.7, .25)): M[k] = p = b.mass([(XE - .2, y0), (XE + o, y0), (XE + o, y1), (XE - .2, y1)], top=13.3 if k != 'e2' else 10., wall=WALL, name='breast', rough=False, corner=.012); p['W'].off()
    M['e2b'] = p = b.mass([(XE - .2, 2.3), (XE + .36, 2.3), (XE + .36, 3.35), (XE - .2, 3.35)], top=13.3, bottom=9.9, wall=WALL, name='breast', rough=False, corner=.012); p['W'].off()
    M['w1'] = p = b.mass([(XW + .2, 5.07), (XW - .4, 5.07), (XW - .4, 2.64), (XW + .2, 2.64)], top=12., wall=WALL, name='breast', rough=False, corner=.012); p['E'].off()
    M['w2'] = p = b.mass([(XW + 1.6, 6.0), (XW - .412, 6.0), (XW - .412, 1.95), (XW + 1.6, 1.95)], top=15.6, bottom=11.85, wall=WALL, name='breast top', rough=False, corner=.012); w = p['W']; w.top = [(0, 15.5), (.65, 17.75), (3.0, 17.75), (4.05, 15.5)]
    M['w3'] = b.mass([(XW + .75, 5.35), (XW - .388, 5.35), (XW - .388, 3.0), (XW + .75, 3.0)], top=18.75, bottom=15.4, wall=WALL, name='shaft', rough=False, corner=.012)
    M['n1'] = p = b.mass([(-8.2, YN - .2), (-7.05, YN - .2), (-7.05, YN + .16), (-8.2, YN + .16)], top=13.3, wall=WALL, name='breast', rough=False, corner=.012); p['S'].off()
    for k in ('main', 'gable', 'tower', 'lean'): M[k].solid = True
    return M


def openings(b, M):
    m = M['main']; S = m['S']; r = b.g.rng
    lun = lambda w, h, n, **k: Sash(w, h, top='lunette', name=n, rough=True, **dict(dict(H=.24), **k)); sq = lambda w, h, **k: Sash(w, h, **k)
    # east part
    for x, bl in zip((8.36, 10.30, 12.27, 14.28, 16.23, 18.19), (1., 1., .97, 1., .98, .55)): put(m, sq(.98, 1.85, blind=bl), [(x, YS)], 9.82)
    for x, n, k in ((8.36, 'WOLFF', dict(blind=.3)), (10.28, 'BOUSSINGAULT', dict(blind=.3)), (16.17, 'HOFMANN', dict(blind=.5)), (18.11, 'BUNSEN', dict(blind=.01, unit=True))): put(m, lun(.98, 2.10, n, **k), [(x, YS)], 5.225)
    for x, n, bl in ((8.35, 'BREWSTER', .5), (10.28, 'YOUNG', .45), (13.22, 'BOYLE', .52), (16.15, 'AMPERE', .3), (18.07, 'OERSTED', .22)): put(m, lun(.98, 2.36, n, lights=(2, 2), blind=bl), [(x, YS)], .17)
    put(m, Sash(1.0, 2.42, lights=(1, 2), top='lintel', H=.16, ext=.1, blind=.01, unit=dict(y=1.93, k=.9), recess=.2), [(13.22, YS)], 4.78)
    # hall bay
    for x, n, bl in ((-13.80, 'PARACELSUS', .12), (-11.96, 'AGRICOLA', .7), (-10.07, 'VAN HELMONT', .72), (-8.27, 'STAHL', .78)): put(m, lun(1.0, 3.36, n, lights=(2, 2), H=.22, blind=bl), [(x, YS)], 7.57)
    for x, n, bl in ((-12.85, 'GALILEO', .01), (-11.03, 'NEWTON', .01), (-9.17, 'GALVANI', .8)): put(m, lun(.98, 2.57, n, lights=(2, 2), low=(1, 1), H=.22, own=True, blind=bl), [(x, YS)], 3.28); put(m, sq(1.0, 1.5, lmat='red', H=.22, ext=.15, blind=r.choice([.01, .3, .6])), [(x, YS)], .3)
    # middle bay
    for x in (-4.88, -3.06, -1.24): put(m, sq(1.0, 1.84, blind=.01), [(x, YS)], 9.83)
    for x, n in ((-5.45, 'VOLTA'), (-3.69, 'RUMFORD')): put(m, lun(.98, 2.58, n, lights=(2, 2), H=.22, own=True, blind=.12), [(x, YS)], 3.27); put(m, sq(1.0, 1.5, lmat='red', H=.22, ext=.15, blind=.35), [(x, YS)], .3)
    l = M['lean']; put(l, sq(1.0, 2.55, lights=(2, 2), blind=.12), [(-.76, LY)], 3.25); [put(l, sq(w, 1.45, lmat='red', H=.22, ext=.12, blind=.3), [(x, LY)], .3) for x, w in ((-1.36, .66), (-.05, .72))]
    # gable
    g = M['gable']
    for i, x in enumerate((2.53, 3.83, 5.12)): put(g, Sash(.65, 1.70, lights=(1, 1), top='lattice', ring=.25, blind=(.01, .01, .3)[i]), [(x, GY)], 6.28); put(g, sq(.68, 1.85, lights=(1, 1), ext=.1, blind=.01), [(x, GY)], 9.82)
    for x, bl in ((3.21, .3), (4.51, .52)): put(g, lun(.68, 1.82, None, lights=(1, 1), H=.23, ring=.21, own=True, ext=.13, blind=bl), [(x, GY)], 13.5)
    put(g, sq(.62, 1.2, lights=(1, 1), H=.2, ext=.08), [(GX1, -9.2)], 2.3)
    # tower: all sides alike above the roof of the hall
    t, q = M['tower'], M['top']; one = Sash(.62, 2.33, lights=(1, 2), top='arch', ring=.35, plain=True, blind=.01); two = Sash(.60, 2.32, lights=(1, 2), top='arch', ring=.26, own=True, blind=.01); four = Sash(.60, 1.70, lights=(1, 1), H=.22, rough=True, ext=.1, recess=.34, own=True)
    for s in 'SW':
        w = t[s]; w.put(one, w.L / 2, 5.98); w.put(two, [w.L / 2 - .615, w.L / 2 + .615], 12.33)
    for s in 'SWNE': w = q[s]; w.put(four, [w.L / 2 + k * 1.225 for k in (-1.5, -.5, .5, 1.5)], 16.74)
    # west end
    wn = lun(1.0, 3.36, None, lights=(2, 2), H=.22); wl = lun(.98, 2.57, None, lights=(2, 2), H=.22, own=True); wb = sq(1.0, 1.5, lmat='red', H=.22, ext=.15)
    for y in (.68, -1.07, -2.80): put(m, wn, [(XW, y)], 7.57); put(m, wl, [(XW, y)], 3.28); put(m, wb, [(XW, y)], .3)
    put(M['w2'], lun(.95, 1.83, None, own=True, blind=.98), [(XW - .4, 4.07)], 13.57)
    # east end
    for y, bl in zip((-4.72, -1.68, 1.37, 4.42, 7.37, 10.40), (1., 1., 1., .8, .7, 1.)): put(m, sq(.98, 1.85, blind=bl), [(XE, y)], 9.82)
    for y, k in ((-4.75, {}), (-1.66, dict(unit=dict(y=1.3))), (1.38, dict(unit=dict(y=1.0))), (7.36, dict(unit=dict(y=1.1), blind=.5))): put(m, lun(.98, 2.10, None, **k), [(XE, y)], 5.225)
    put(m, sq(.95, 1.45, own=True), [(XE, 7.4)], 3.28); b1 = sq(1.0, 1.40, lmat='red', H=.24, ext=.15, lights=(2, 2)); [put(m, b1, [(XE, y)], .3) for y in (-4.85, -1.72, 7.45, 10.45)]; put(m, door(1.0, 1.62, style='panel', leaf_mat=PAINT, frame=PAINT, reveal=RED), [(XE, 1.35)], .1)
    # north side: a guess, in the bays of the other sides
    if b.lod == 2: return
    nt = sq(.98, 1.85, simple=True); nl = lun(.98, 2.10, None, simple=True); nb = sq(1.0, 1.5, lmat='red', H=.22, ext=.15, simple=True); ng = sq(.98, 2.2, own=True, lights=(2, 2))
    for x in (3.4, 1.4, -.6, -2.6, -4.6, -6.2, -9.6, -11.6, -13.6, -15.6, -17.8):
        put(m, nt, [(x, YN)], 9.82); put(m, nl, [(x, YN)], 5.225)
        if not -1.6 < x < 2.8: put(m, ng, [(x, YN)], 2.35) if False else put(m, nb, [(x, YN)], .3)
    for x in (18.9, 16.4, 13.9, 11.4, 8.9, 6.9): put(m, nt, [(x, YA)], 9.82); put(m, nl, [(x, YA)], 5.225); put(m, nb, [(x, YA)], .3)
    for y in (12.6, 10.2): put(m, nt, [(XA, y)], 9.82); put(m, nl, [(XA, y)], 5.225); put(m, nb, [(XA, y)], .3)


def stonework(b, M):
    """Base courses, corner stones, strings, bands, then a face for every stone of the walls."""
    m, g, l, t, q = (M[k] for k in ('main', 'gable', 'lean', 'tower', 'top')); S, E, W, N2 = m['S'], m['E'], m['W'], m.at(0, YN); NA, WA = m.at(12, YA), m.at(XA, 11); sx = lambda w, x: x - w.p0[0]
    # quoins
    for lo, hi, k in ((2.2, 5.0, 0), (5.225, 9.6, 1), (9.825, 12.42, 0)): quoins(b, S, E, lo, hi, first=k); quoins(b, E, NA, lo, hi, first=k, fine=False); quoins(b, NA, WA, lo, hi, first=k, fine=False); quoins(b, N2, W, lo if lo != 5.225 else 5.225, hi, first=k, fine=False)
    for lo, hi, k in ((2.2, 3.65, 0), (3.77, 6.03, 1), (6.26, 9.6, 0), (9.825, 12.05, 1)): quoins(b, g['S'], g['E'], lo, hi, first=k); quoins(b, g['W'], g['S'], lo, hi, first=k, sides='AB' if lo > 9 else 'B')
    for A, B, f in (('W', 'S', 1), ('S', 'E', 1), ('N', 'W', 0)):
        for lo, hi, k in ((2.2, 5.75, 0), (5.975, 10.82, 1), (11.045, 15.45, 0)): quoins(b, t[A], t[B], lo, hi, first=k, fine=bool(f))
    for A, B in ('WS', 'SE', 'EN', 'NW'): quoins(b, q[A], q[B], 16.36, 19.16, long=.36, short=.22, fine=False)
    # tie blocks at the level of the lintels
    u = lambda x: sx(S, x); band_blocks(b, S, 7.28, 7.52, [(u(8.98), u(9.66)), (u(16.79), u(17.49))]); band_blocks(b, S, 2.48, 2.72, [(u(8.97), u(9.66)), (u(16.77), u(17.45))])
    band_blocks(b, S, 10.88, 11.10, [(u(a), u(c)) for a, c in ((-15.0, -14.43), (-13.17, -12.59), (-11.33, -10.70), (-9.44, -8.90), (-7.64, -7.14))]); band_blocks(b, S, 5.80, 6.02, [(u(a), u(c)) for a, c in ((-15.0, -13.47), (-12.23, -11.65), (-10.41, -9.79), (-8.55, -7.7), (-6.3, -6.07), (-4.83, -4.31), (-3.07, -2.9))])
    band_blocks(b, g['S'], 13.12, 13.35, [(1.0, 5.1)]); band_blocks(b, g['S'], 15.27, 15.50, [(1.0, 1.9), (2.87, 3.2), (4.17, 5.0)])
    for s in 'SW': L = t[s].L; band_blocks(b, t[s], 14.12, 14.38, [(.42, L / 2 - 1.18), (L / 2 - .05, L / 2 + .05), (L / 2 + 1.18, L - .42)], (.95, .82, .78))
    [band_blocks(b, S, z, z + .15, [(u(-6.33), u(-2.9))], (1., .82, .74)) for z in (7.70, 8.65)]
    # strings
    rk = (.055, .19, .080); st = lambda P, z, **k: run(b, P, STRING, z, rock=rk, tint=arr(TRIM) * [.72, .68, .66], w=.72, **k); back = dict(size=(.8, 1.4))
    st([(-6.33, YS), (GX0, YS), (GX0, GY), (GX1, GY), (GX1, YS), (XE, YS), (XE, YA), (XA, YA), (XA, YN), (XW, YN)], 9.6); st([(GX1, YS), (11.7, YS)], 5.0); st([(14.76, YS), (XE, YS), (XE, 3.6)], 5.0); st([(XE, 3.6), (XE, YA), (XA, YA), (XA, YN), (-9, YN)], 5.0)
    st([(GX0, GY), (GX1, GY), (GX1, YS)], 6.03); st([(TX1, YS), (-7.12, YS)], 7.345); st([(-9, YN), (XW, YN), (XW, TY1)], 7.345)
    st([(TX0, TY1), (TX0, TY0), (TX1, TY0), (TX1, YS)], 5.75); st([(TX0, TY1), (TX0, TY0), (TX1, TY0), (TX1, YS)], 10.82); st([(LX + .5, LY), (GX0, LY)], 3.03)
    # splayed course
    sp = lambda P: run(b, P, SPLAY, 0, RED, tint=(1., .98, .96), size=(.6, 1.05), corner=.4); ys = YS
    sp([(TX1, ys), (-7.12, ys), (-7.12, ys - .1), (-6.33, ys - .1), (-6.33, ys), (LX, ys), (LX, LY), (GX0, LY)]); sp([(GX0, GY), (DC - 1.42, GY)]); sp([(DC + 1.42, GY), (GX1, GY), (GX1, ys), (7.86, ys)]); sp([(8.85, ys), (9.78, ys)]); sp([(10.78, ys), (11.75, ys), (11.75, -9.03), (12.43, -9.03), (12.43, ys), (12.72, ys)]); sp([(13.72, ys), (14.02, ys), (14.02, -9.03), (14.70, -9.03), (14.70, ys), (15.65, ys)]); sp([(16.65, ys), (17.57, ys)])
    sp([(18.57, ys), (XE, ys), (XE, -6.75), (XE + .22, -6.75), (XE + .22, -5.6), (XE, -5.6), (XE, 2.25), (XE + .55, 2.25), (XE + .55, 3.5), (XE, 3.5), (XE, 11.55), (XE + .25, 11.55), (XE + .25, 12.7), (XE, 12.7), (XE, YA), (XA, YA), (XA, YN), (-7.05, YN), (-7.05, YN + .16), (-8.2, YN + .16), (-8.2, YN), (XW, YN), (XW, 5.07), (XW - .4, 5.07), (XW - .4, 2.64), (XW, 2.64), (XW, TY1)])
    sp([(TX0, TY1), (TX0, TY0), (-18.72, TY0)]); sp([(-16.77, TY0), (TX1, TY0), (TX1, ys)])
    # base
    c = lambda w, **k: coursed(b, w, ZS, **k); f_ = dict(fine=False); nn = dict(fine=False, size=(.45, .95))
    c(S, u0=sx(S, TX1), u1=sx(S, LX), ends=(False, False)); c(S, u0=sx(S, GX1), ends=(False, True)); c(E, **f_); c(NA, **nn); c(WA, ends=(True, False), **nn); c(N2, ends=(False, True), **nn); c(W, u1=YN - TY1, ends=(True, False), **f_)
    dr = [(DC - GX0 - 1.42, -2, DC - GX0 + 1.42, 2.0)]; c(g['S'], ends=(False, True), holes=dr, sub=(4, 3), size=(.24, .5)); c(g['E'], u1=1.84, ends=(True, False)); c(l['S'], u1=GX0 - LX, ends=(True, False)); c(l['W'], u0=.3, ends=(False, True)); c(t['S'], holes=[(-18.72 - TX0, -2, -16.77 - TX0, 2.0)]); c(t['W']); c(t['E'], u1=2.1, ends=(True, False))
    for k in ('p1', 'p2'): c(M[k]['S'], foot=0); c(M[k]['W'], u0=.2, ends=(False, True), foot=0); c(M[k]['E'], u1=.66, ends=(True, False), foot=0)
    c(M['strip']['S'], **f_); [c(M[k]['E'], **f_) for k in ('e1', 'e2', 'e3')]; c(M['w1']['W'], **f_); c(M['w1']['S'], ends=(True, False), u1=.4, **f_); c(M['w1']['N'], ends=(False, True), u0=.2, **f_); c(M['n1']['N'], **f_)
    # faces
    rocky(b, S, 2.2, 12.62, sx(S, TX1), None); up = lambda y: np.clip((y - 6.2) / 6, 0, .85); rocky(b, g['S'], 2.2, None, amp=.038, warm=up); rocky(b, g['E'], 2.2, 13.1, 0, 1.86); rocky(b, g['W'], 6.6, 13.1); rocky(b, l['S'], 2.2, 6.1); rocky(b, l['W'], 2.2, 9.2, .3); rocky(b, t['S'], 2.2, 16.1, warm=lambda y: np.clip((y - 9) / 6, 0, .7)); rocky(b, t['W'], 2.2, 16.1, fine=False, warm=lambda y: np.clip((y - 9) / 6, 0, .7)); rocky(b, t['E'], 2.2, 16.1, 0, 3.2); rocky(b, t['N'], 12, 16.1, fine=False)
    for s in 'SWEN': rocky(b, q[s], 16.4, 19.15, fine=s == 'S', warm=.7)
    for k in ('p1', 'p2', 'strip'): [rocky(b, M[k][s], 2.2, 12.62 if k == 'strip' else None) for s in 'SEW']
    rocky(b, E, 2.2, 12.62, fine=False, amp=.045, coarse=.125); rocky(b, W, 2.2, 12.62, 0, YN - TY1, fine=False, amp=.045); [rocky(b, w, 2.2, 12.62, fine=False, amp=.045, coarse=.20) for w in (N2, NA, WA)]
    for k in ('e1', 'e2', 'e2b', 'e3', 'w1', 'w2', 'w3', 'n1'):
        for w in M[k].walls:
            if w.on: rocky(b, w, 2.2 if w.z0 < 1 else None, None, fine=False, amp=.045)


def cornice(b):
    """Corbel table, two thin rough courses, a small hollow cornice, the dark drip of the roof."""
    A = [(TX1, YS), (GX0, YS), (GX0, GY + .4)]; B = [(GX1, GY + .4), (GX1, YS), (XE, YS), (XE, YA), (XA, YA), (XA, YN), (XW, YN), (XW, TY1)]; g = b.g
    P = np.concatenate([[(-.01, 12.86), (.115, 12.86), (.12, 12.885)], pf.curve((.13, 12.89), (.225, 12.945), -.35, 4), [(.235, 12.95), (.24, 12.965), (.27, 12.97), (.285, 12.985), (.285, 13.005), (-.01, 13.01)]])
    def corbel(p): p.box(-.10, .10, 12.575, 12.66, -.03, .115, RED, bevel=.006, skip='b', tint=RT); p.plate(np.concatenate([[(-.02, 12.42), (.03, 12.425)], pf.curve((.035, 12.43), (.095, 12.50), .45, 4), [(.10, 12.512), (.085, 12.52), (.108, 12.535), (.112, 12.575), (-.02, 12.575)]]), -.10, .10, BUFF, T.SIDE, back=True, bevel=0, smooth=40, tint=TRIM)
    for path in (A, B):
        if b.lod == 2: g.sweep(path, [(0, 12.6), (.3, 12.95), (.36, 13.05), (0, 13.05)], BUFF, bevel=0, tint=TRIM); continue
        if b.lod: g.sweep(path, [(0, 12.65), (.10, 12.65), (.10, 12.86), (0, 12.86)], RED, bevel=0, tint=RT); g.sweep(path, [(0, 12.86), (.12, 12.86), (.28, 12.96), (.28, 13.0), (0, 13.0)], BUFF, bevel=0, tint=TRIM)
        else:
            for z in (12.655, 12.76): run(b, path, [(-.01, z), (.095, z), (.095, z + .1), (-.01, z + .1)], 0, RED, tint=RT, size=(.3, .75), rock=(z + .008, z + .092, .094), rmat=RROCK, amp=.028, corner=.2)
            run(b, path, P, 0, BUFF, size=(.8, 1.7), corner=.45); c = b.cached(('corbel',), corbel)
            for a, e in seg(arr(path), False):
                L = np.linalg.norm(e - a); n = int((L - .3) / .52)
                if L > .8: W = Frame.wall(a, e); [g.merge(c, W.at(u, 0, 0), .97 + .05 * g.rng.uniform(-1, .6, 3)) for u in (L - (n - 1) * .52) / 2 + np.arange(n) * .52]
        g.sweep(path, [(-.01, 13.005), (.30, 13.005), (.335, 13.02), (.35, 13.05), (-.01, 13.055)], DARK, bevel=0)
    if b.lod == 0:   # corner blocks under the cornice
        for x, y, sx, sy in ((XE, YS, 1, -1), (XE, YA, 1, 1), (XW, YN, -1, 1), (XA, YA, -1, 1)):
            f = Frame((x, y, 0)); q = lambda o, i: sorted((sx * o, -sx * i)) + sorted((sy * o, -sy * i)); a = q(.10, .42); g.box(*a, 12.56, 12.86, BUFF, F=f, bevel=.008, tint=TRIM); a = q(.05, .40); g.box(*a, 12.42, 12.56, BUFF, F=f, bevel=.02, tint=TRIM)


# ------------------------------------------------------------------ roofs
def roofs(b, M):
    g = b.g; e = .157; top = 18.72; k67 = (E0, top); ys = YS - ED; run_ = 2.33; vg = (top - E0) / 3.36                       # vg: metres up per metre in, on the gable's roof
    def lay(p0, p1, q, z1, poly_, holes=(), z0=E0, red=redz, **k):
        F, s = slope_frame(p0, p1, z0, q, z1); P = shapely.Polygon([(x, (z - z0) * s) for x, z in poly_])
        for x0, za, x1, zb in holes: P = P.difference(sbox_(x0, (za - z0) * s, x1, (zb - z0) * s))
        slates(b, F, P, k.pop('e', e), red=lambda r, x, y: red(z0 + y / s), v0=.03, **k); return F, s
    DW, DE = (-12.87, -9.24, -4.75, -1.53), (8.41, 11.67, 14.92, 18.17); hole = lambda x: (x - .74, 13.62, x + .74, 15.3); gi = lambda z: (z - E0) / vg
    # south slope either side of the gable, and the gable's own roof
    x0 = TX1; x1 = GX0 - .32; lay((x0, ys), (x1, ys), (0, ys + run_), top, [(0, E0), (x1 - x0, E0), (x1 - x0 + 3.36, top), (0, top)], [hole(x - x0) for x in DW] + [(-7.10 - x0, 13.55, -6.38 - x0, 16.3)])
    x0 = GX1 + .32; x1 = XE + ED; lay((x0, ys), (x1, ys), (9, ys + run_), top, [(0, E0), (x1 - x0, E0), (x1 - x0 - run_, top), (-3.36, top)], [hole(x - x0) for x in DE])
    yf = GY + .36; ym = -5.9; vy = lambda z: ys + (z - E0) * run_ / (top - E0)
    lay((x1 := GX0 - .32, ym), (x1, yf), (GC, 0), top + .03, [(ym - ys, E0), (ym - yf, E0), (ym - yf, top), (ym - vy(top), top)]); lay((GX1 + .32, yf), (GX1 + .32, ym), (GC, 0), top + .03, [(0, E0), (ys - yf, E0), (vy(top) - yf, top), (0, top)])
    # east: steep at the corners, attic storey with a flatter roof between
    xe = XE + ED; lay((xe, ys), (xe, -5.7), (xe - run_, 0), top, [(0, E0), (3.0, E0), (3.0, top), (run_, top)]); yn = YA + ED; lay((xe, 11.6), (xe, yn), (xe - run_, 0), top, [(0, E0), (yn - 11.6, E0), (yn - 11.6 - run_, top), (0, top)])
    red2 = lambda z: ((z > 16.3) & (z < 16.6)) | ((z > 17.45) & (z < 17.8)); lay((22.1, -5.75), (22.1, 11.65), (19.1, 0), 18.75, [(0, 15.8), (17.4, 15.8), (17.4, 18.75), (0, 18.75)], [(7.95, 15.7, 9.15, 17.0)], z0=15.8, red=red2)
    # north wing: north and west slopes; west slope of the wing meets the north slope of the main roof
    lay((xe, yn), (XA - ED, yn), (0, yn - run_), top, [(0, E0), (xe - XA + ED, E0), (xe - XA + ED - run_, top), (run_, top)], [(xe - x - .74, 13.62, xe - x + .74, 15.3) for x in (7.75, 19.3)] + [(xe - 17.3, 14.6, xe - 9.4, 17.75)], e=.2, size=(.25, .42)); xa = XA - ED
    lay((xa, yn), (xa, YN + .2), (xa + run_, 0), top, [(0, E0), (yn - YN - .2, E0), (yn - YN - .2, 15.75), (yn - YN - .2 + 2.6, top), (run_, top)], [(yn - 10.75 - .74, 13.62, yn - 10.75 + .74, 15.3)])
    lay((xa, YN + ED), (XW - ED, YN + ED), (0, 5.95), 18.45, [(18.3, E0), (xa - XW + ED, E0), (xa - XW + ED - 2.38, 18.45), (18.3, 18.45)], e=.2)
    yv = lambda z: xa + (z - E0) * run_ / (top - E0); lay((7., 8.5), (-14.4, 8.5), (0, 5.85), 18.45, [(7 - yv(15.75), 15.75), (21.4, 15.75), (21.4, 18.45), (7 - yv(18.45), 18.45)], [(xx, 15.95, xx + 2.2, 17.95) for xx in (3.0, 6.2, 9.3, 12.4, 16.0)], z0=15.75, red=red2, e=.2, size=(.25, .42))
    # west
    xw = XW - ED; lay((xw, YN + ED), (xw, TY1), (-17.72, 0), 18.45, [(0, E0), (YN + ED - TY1, E0), (YN + ED - TY1, 18.45), (2.38, 18.45)], [(YN + ED + 1.05 - .74, 13.62, YN + ED + 1.05 + .74, 15.3), (YN + ED - 5.9, 12, YN + ED - 2.0, 15.4)])
    # lean-to, with its patch of odd slates
    def patch(r, x, y, c):
        d = ((x - 2.72) / .52) ** 2 + ((y - 1.45) / .95) ** 2; o = b.g.rng.random(len(x)); a = d < .7 + .5 * o; k = ((x - 2.75) / .42) ** 2 + ((y - 2.42) / .28) ** 2 < .7 + .5 * o; k |= (abs(y - 1.0) < .09) & (x < .5); c = np.where(a[:, None], arr([.335, .345, .29]) * (.9 + .25 * o[:, None]), c); return np.where(k[:, None], arr([.17, .16, .165]) * (.8 + .5 * o[:, None]), c)
    F, s = slope_frame((LX + .4, LY - .17), (GX0, LY - .17), 6.42, (0, YS), 9.2); slates(b, F, rect(0, 0, GX0 - LX - .4, 2.78 * s - .12), e, warm=.42, colour=patch)
    g.box(LX + .4, GX0, YS - .28, YS, 9.02, 9.09, LEAD, F=WORLD.at(0, 0, 0), bevel=0) if b.lod == 0 else None; F2 = F.at(0, 2.78 * s - .30, .012); g.plate(rect(0, 0, GX0 - LX - .4, .32), 0, .006, LEAD, F2, bevel=0)
    # hips and valleys in metal, ridge of the gable
    if b.lod < 2:
        H = lambda p, q, r=.035: g.tube([p, q], r, LEAD, n=6 if b.lod == 0 else 3, w=.35); H((xe, ys, E0 + .03), (xe - run_, ys + run_, top + .03)); H((xe, yn, E0 + .03), (xe - run_, yn - run_, top + .03)); H((xa, yn, E0 + .03), (xa + run_, yn - run_, top + .03)); H((xw, YN + ED, E0 + .03), (-17.72, 5.95, 18.48)); H((GC, yf, top + .06), (GC, -6.3, top + .06), .045)
        for x in (GX0 - .32, GX1 + .32): H((x, ys, E0 + .01), (GC, ys + run_, top + .01), .022)
        H((TX1 + .02, ys, E0 + .03), (TX1 + .02, ys + run_, top + .03), .025)
    deck(b); attic(b)
    # dormers
    if b.lod == 2 and False: return
    for i, (xs, bl) in enumerate(((DW, (.02, .3, .55, .25)), (DE, (.5, .35, .1, .08)))):
        for x, v in zip(xs, bl): dormer(b, Frame((x, -8.5, 15.27), (1, 0, 0), (0, 0, 1)), v)
    dormer(b, Frame((XW - .13, -1.05, 15.27), (0, -1, 0), (0, 0, 1)), .02); dormer(b, Frame((XA - .13, 10.75, 15.27), (0, -1, 0), (0, 0, 1)), .2)
    for x in (7.75, 19.3): dormer(b, Frame((x, YA + .13, 15.27), (-1, 0, 0), (0, 0, 1)), .2)


def dormer(b, F, blind): b.g.merge(b.cached(('dormer', blind), lambda p: T.hood_dormer(p, lambda r, x, y: redz(15.27 + .02 + y * .848), blind)), F)


def deck(b):
    """The nearly flat top: light metal edge, low step up to an inner deck, plant, roof lights, the little lantern behind the gable."""
    g = b.g; mem = ('roof_membrane', (.42, .43, .44)); R = arr([(-17.72, -6.40), (19.15, -6.40), (19.15, 12.05), (7.12, 12.05), (7.12, 5.95), (-17.72, 5.95)]); z = 18.70
    g.prism(R, z - .05, z, mem, sides=False, bevel=0, corner=0, w=.5)
    if b.lod < 2: g.sweep(R, [(-.02, 18.60), (.05, 18.60), (.06, 18.62), (.06, 18.79), (-.10, 18.79), (-.12, 18.70)], LEAD, closed=True, bevel=.004 if b.lod == 0 else 0)
    I = arr([(-12.9, -3.75), (17.4, -3.75), (17.4, 7.5), (8.2, 7.5), (8.2, 4.55), (-12.9, 4.55)]); g.sweep(I, [(.55, 18.70), (0, 19.42)], mem, closed=True, bevel=0); g.prism(I, 19.37, 19.42, mem, sides=False, bevel=0, corner=0, w=.45)
    g.box(-12.8, -1.0, .9, 4.5, 19.4, 20.35, mem, bevel=.02, skip='d');
    # lantern seen over the slope
    x0, x1, y0, y1 = .8, 2.35, -6.15, -4.2; g.box(x0, x1, y0, y1, 18.7, 19.28, RED, bevel=.01, skip='d', tint=RT); g.box(x0 - .07, x1 + .07, y0 - .07, y1 + .07, 19.25, 19.33, LEAD, bevel=.006); br = ('paint_smooth', '#6b4538')
    [g.box(x - .13 if x > 1.5 else x, x if x > 1.5 else x + .13, y - .13 if y > -5 else y, y if y > -5 else y + .13, 19.3, 20.38, br, bevel=.004) for x in (x0 + .02, x1 - .02) for y in (y0 + .02, y1 - .02)] if b.lod < 2 else None
    for F, w in ((Frame.wall((x0, y0 + .05), (x1, y0 + .05), 19.33), x1 - x0), (Frame.wall((x1, y1 - .05), (x0, y1 - .05), 19.33), x1 - x0), (Frame.wall((x1 - .05, y0), (x1 - .05, y1), 19.33), y1 - y0), (Frame.wall((x0 + .05, y1), (x0 + .05, y0), 19.33), y1 - y0)):
        g.glass(rect(.13, .05, w - .13, 1.0), 0, (w - .26, .95), F=F, org=(.13, .05), lights=(1, 1), color='#dfe2e3')
        if b.lod == 0: g.plate(sbox_(.1, .0, w - .1, 1.05).difference(sbox_(.18, .08, w - .18, .97)), -.02, .025, LEAD, F, bevel=.004)
    g.box(x0 - .10, x1 + .10, y0 - .10, y1 + .10, 20.36, 20.50, LEAD, bevel=.01); g.box(x0, x1, y0, y1, 20.5, 20.62, LEAD, bevel=.03, skip='d') if b.lod == 0 else None
    # roof lights: glass on metal bars
    for a0, a1, c0, c1, h in ((3.4, 5.9, -3.7, .7, .55), (15.3, 17.2, -3.6, -.5, .4), (-8.2, -6.3, -2.4, -.5, .35)):
        g.box(a0, a1, c0, c1, 19.4, 19.4 + h, LEAD, bevel=.01, skip='d'); Rr = rect(a0 + .06, c0 + .06, a1 - .06, c1 - .06); F = Frame((0, 0, 19.4 + h + .012)); g.glass(Rr, 0, (a1 - a0, c1 - c0), F=F, org=(a0, c0), lights=(3, 4), lit=.4, color='#d8dcde')
        if b.lod == 0: [g.box(x - .03, x + .03, c0, c1, 0, .05, LEAD, F=F, bevel=.004, skip='d') for x in np.linspace(a0 + .03, a1 - .03, 4)]; [g.box(a0, a1, y - .025, y + .025, .001, .04, LEAD, F=F, bevel=.004, skip='d') for y in np.linspace(c0 + .03, c1 - .03, 5)]
    if b.lod: g.box(10., 12.6, .4, 2.8, 19.4, 20.55, LEAD, bevel=0, skip='d')
    if b.lod: return
    b.plant(11.3, 1.6, 2.4, 2.6, 1.15, z=19.42, kind='ahu', turn=90); b.plant(-15.2, 1.2, 1.3, 1.0, .8, z=18.7, kind='box')
    if b.lod == 0: fine.hatch(b, 14.7, .6, z=19.42) if False else g.box(14.1, 15.3, 0, 1.2, 19.42, 19.72, ('paint_smooth', '#d9dbd9'), bevel=.03, skip='d'); [b.plant(x, y, .7, .7, .6, z=z_, kind='fan') for x, y, z_ in ((-10.5, 2.6, 20.35), (-4.2, 2.2, 20.35), (6.8, 2.6, 19.42), (9.6, 9.6, 18.7), (-15.6, -2.0, 18.7))]; [g.lathe([(.06, 0), (.06, .5), (.0, .5)], LEAD, Frame((x, y, z_)), seg_=8, bevel=0) for x, y, z_ in ((-6.3, -5.2, 18.7), (3.2, -5.4, 18.7), (12.2, -5.0, 18.7), (17.9, 3.0, 18.7), (-16.4, 3.6, 18.7))]


def attic(b):
    """Slate-hung storey with maroon frames: east side from photographs, north side after its pattern, with the row of north lights in the slope."""
    g = b.g; m = PAINT
    def side(F, L, wins, z0=13.06, zt=15.72, roof=.42):
        F0 = F.at(0, 0, 0); H = [(u - .50, 13.74, u + .50, 15.42) for u in wins]; P = shapely.Polygon(rect(0, 13.70, L, 15.46)).difference(shapely.unary_union([sbox_(h[0] - .1, 13, h[2] + .1, 16) for h in H]))
        def diamond(r, x, y): q = np.zeros(len(x), bool); [np.logical_or(q, (abs(x - c) / .26 + abs(y - 14.62) / .3 < 1) & (abs(x - c) + abs(y - 14.62) > .07), out=q) for c in (arr(wins[:-1]) + arr(wins[1:])) / 2 if (np.diff(sorted(wins)).min() > 2.4)]; return q
        for z in T.polys(P): slates(b, F0, shapely.Polygon(z[0]), .13, (.16, .26), red=diamond if b.lod == 0 else None, warm=.42, v0=13.70, cell=(.152, wins[0] + 1.52) if L < 18 else None)
        slates(b, Frame(F.p((0, 13.06, .30)), F.A[0], F.A[1] * .5 - F.A[2] * .26), rect(0, 0, L, .56), .14, warm=.3)
        [g.box(u - .505, u + .505, 15.425, 15.47, -.20, -.005, m, F=F0, bevel=0) for u in wins] if b.lod == 0 else None      # ceiling over every attic window, or one looks up behind the head board and out through the roof
        if b.lod < 2: g.box(0, L, 13.04, 13.062, -.1, .315, DARK, F=F0, bevel=0)      # soffit: the slates stand out past the cornice, and from the ground one looked in behind them and out through the roof
        g.plate(rect(0, 15.44, L, zt + .03), -.02, .06, m, F0, bevel=.008 if b.lod == 0 else 0); g.box(0, L, zt - .03, zt + .05, 0, roof - .03, m, F=F0, bevel=.006); g.plate(rect(0, 13.56, L, 13.72), -.05, .07, m, F0, bevel=.01)
        for u in wins:
            [g.box(u + sg * .55 - .06, u + sg * .55 + .06, 13.7, 15.46, -.12, .045, m, F=F0, bevel=.006, skip='b' if False else '') for sg in (-1, 1)] if b.lod < 2 else None
            if b.lod: g.glass(rect(u - .49, 13.72, u + .49, 15.44), .01, (.98, 1.72), F=F0, org=(u - .49, 13.72), lights=(2, 2), bar=.03, frame=.05, color=PAINT[1])
        if b.lod == 0:
            q = b.cached(('attwin',), lambda p: T.FineWindow(.98, 1.72, 'flat', kind='sash', lights=(2, 1), recess=.06, sill=None, frame=m).fill(p, 0)); [g.merge(q, F0.at(u, 13.72, 0)) for u in wins]
        [g.plate(arr([(0, 13.0), (0, 15.8), (-2.9, 18.6), (-3.2, 18.6), (-1.0, 13.0)]) if False else arr([(.05, 13.0), (.05, zt), (roof - .02, zt), (-2.7, 18.7), (-2.9, 18.7), (-.6, 13.0)]), -u - .03, -u + .03, m, Frame(F0.o, F0.A[2], F0.A[1]), back=True, bevel=0) for u in (.02, L - .02)] if b.lod < 2 else None
    side(Frame.wall((XE + .24, -5.7), (XE + .24, 11.62)), 17.32, [.98, 4.02, 7.07, 10.12, 13.10, 16.25]); xw = 4.9; side(Frame.wall((xw, YN + .24), (-14.4, YN + .24)), 19.3, [1.6, 3.6, 5.6, 7.6, 9.6, 14.5, 16.5, 18.2], zt=15.68)
    if b.lod == 2: return
    # north lights
    F, s = slope_frame((7., 8.5), (-14.4, 8.5), 15.75, (0, 5.85), 18.45)
    for x in (3.0, 6.2, 9.3, 12.4, 16.0):
        a, c = .20 * s, 2.2 * s; g.box(x - .04, x + 2.24, a - .05, c + .05, -.05, .14, LEAD, F=F, bevel=.01); G = F.at(0, 0, .145); g.glass(rect(x + .05, a + .04, x + 2.15, c - .04), 0, (2.1, c - a), F=G, org=(x + .05, a), lights=(4, 1), lit=.6, color='#cfd4d6')
        if b.lod == 0: [g.box(u - .022, u + .022, a, c, 0, .035, LEAD, F=G, bevel=.003, skip='d') for u in np.linspace(x + .02, x + 2.18, 5)]
    # two big studio lights in the wing
    for a0, a1 in ((9.45, 13.2), (13.5, 17.25)):
        g.plate(arr([(12.2, 17.75), (13.45, 17.62), (13.62, 15.0), (13.0, 14.4), (12.0, 17.0)]), -a1, -a0, ('standing_seam', (.3, .3, .3)), Frame((0, 0, 0), (0, 1, 0), (0, 0, 1)).turn(0), back=True, bevel=0) if False else g.box(a0, a1, 12.0, 13.42, 14.3, 17.70, LEAD, bevel=.02, skip='d'); W = Frame.wall((a1, 13.44), (a0, 13.44), 14.55); w = a1 - a0; g.glass(rect(.06, .05, w - .06, 3.05), 0, (w, 3.1), F=W, org=(0, 0), lights=(5, 2), lit=.6, color='#cfd4d6')
        if b.lod == 0: [g.box(u - .025, u + .025, 0, 3.1, -.01, .05, LEAD, F=W, bevel=.004) for u in np.linspace(.04, w - .04, 6)]; [g.box(0, w, v - .025, v + .025, -.01, .045, LEAD, F=W, bevel=.004) for v in (.03, 1.55, 3.07)]


def chimneys(b):
    """Red rough shaft, set-off, pale smooth shaft with a small dark stone, hipped cap."""
    g = b.g; lod = b.lod; WALL = JOINT if lod == 0 else FAR
    def stack(x0, x1, y0, y1, zb, zs, zt):
        m = b.mass(rect(x0, y0, x1, y1), top=zs, bottom=zb, wall=WALL, name='chimney', rough=False, corner=.01); m.is_part = True; e = .05; R = lambda d: rect(x0 - d, y0 - d, x1 + d, y1 + d)
        if lod == 0: [rocky(b, w, zb, None, fine=False, amp=.04) for w in m.walls]
        if lod == 2: g.box(x0 - .06, x1 + .06, y0 - .06, y1 + .06, zs, zt, BUFF, bevel=0, skip='d', tint=TRIM); return
        g.sweep(R(0), [(0, zs), (.02, zs), (.02, zs + .05), (-e - .01, zs + .13)], BUFF, closed=True, bevel=0, tint=arr(TRIM) * [.8, .82, .7], w=.8)
        z = zs + .12; n = 6; h = (zt - .31 - z) / n
        if lod: g.sweep(R(-e), [(0, z), (0, zt - .3)], BUFF, closed=True, bevel=0, tint=TRIM)
        else:
            for k in range(n):
                A = R(-e)
                for i in range(4):
                    W = Frame.wall(A[i], A[(i + 1) % 4], z + k * h); L = np.linalg.norm(A[(i + 1) % 4] - A[i]); J = [0, L] if k % 2 == 0 else [0, L * .3, L * .7, L]; frusta(g, W, [(p + .002, .002, q - .002, h - .002) for p, q in zip(J[:-1], J[1:])], .004, .004, BUFF, vary(g.rng, len(J) - 1, .12, .04) * TRIM * ([[1, 1, 1]] if k != 3 else arr([[1, 1, 1], [.45, .42, .42], [1, 1, 1]])), .55, None, .002)
        g.prism(R(-e), zs, zt - .2, ('stucco', (.42, .36, .30)), top=False, bevel=0, corner=0)
        g.sweep(R(-e), [(0, zt - .33), (.05, zt - .30), (.09, zt - .27), (.10, zt - .24), (.10, zt - .20), (.005, zt - .02), (.005, zt)], BUFF, closed=True, bevel=.004 if lod == 0 else 0, tint=arr(TRIM) * [.86, .86, .74], w=.8); g.prism(R(-e + .02), zt - .03, zt + .025, DARK, bevel=.004, corner=0)
    stack(-7.14, -6.32, -8.50, -7.30, 13.2, 17.45, 19.28); stack(20.92, 21.80, -6.65, -5.72, 13.0, 17.55, 19.2); stack(20.92, 21.80, 2.32, 3.30, 13.0, 17.55, 19.2); stack(20.92, 21.80, 11.62, 12.60, 13.0, 17.55, 19.2); stack(-8.15, -7.1, 7.42, 8.2, 13.0, 17.55, 19.2)
    if lod == 0:   # lead round the foot of the south one
        g.box(-7.22, -6.24, -8.60, -8.45, 13.42, 13.56, LEAD, bevel=.006); [g.plate(arr([(0, 13.45), (.16, 13.45), (.05, 14.0), (0, 14.0)]) * [k, 1] + [x, 0], .11, .125, LEAD, Frame((0, -8.40, 0), (1, 0, 0), (0, 0, 1)), bevel=0) for x, k in ((-6.32, 1), (-7.14, -1))]
    # the great breast of the west end: corbels, sloping shoulders, stone cap
    X = XW - .4
    if lod < 2:
        for (y0, y1) in ((6.0, 5.07), (2.64, 1.95)):
            for i in range(3):
                d = (i + 1) / 3; ya, yb = (5.07 + .93 * d, 5.0) if y0 == 6.0 else (2.70, 2.64 - .69 * d); z = 11.05 + .29 * i
                if lod == 0: g.box(X - .02, XW + .1, yb, ya, z, z + .26, RED, bevel=.07, tint=RT)
        for sg, ys_, yt in ((1, 6.0, 5.35), (-1, 1.95, 3.0)): g.quads(*[arr([[(X - .06, y, z), (XW + 1.5, y, z)]]) for y, z in ((ys_ + sg * .04, 15.45), (yt, 17.82))], *[unit(arr([0, sg * 2.3, abs(ys_ - yt)]))] * 2, arr([[(0, 0), (1.9, 0)]]), arr([[(0, 2.4), (1.9, 2.4)]]), BUFF, arr(TRIM) * .8, .7)
        if lod == 0:
            for sg, ys_, yt in ((1, 6.0, 5.35), (-1, 1.95, 3.0)):
                for i in range(8): t0, t1 = i / 8, (i + 1.15) / 8; y0, y1 = ys_ + (yt - ys_) * t0, ys_ + (yt - ys_) * t1; z0, z1 = 15.45 + 2.37 * t0, 15.45 + 2.37 * t1; n = unit(arr([0, sg * 2.37, abs(ys_ - yt)])); g.skin([[(X - .08, y0, z0) + n * .055, (XW + 1.5, y0, z0) + n * .055], [(X - .08, y1, z1) + n * .02, (XW + 1.5, y1, z1) + n * .02]], BUFF, closed=False, tint=vary(g.rng, 1, .12)[0] * arr(TRIM) * .8, w=.75)
    R = rect(X, 3.0, XW + .75, 5.35); g.sweep(R, [(0, 18.6), (.06, 18.66), (.11, 18.72), (.12, 18.86), (.10, 18.9), (-.16, 19.5), (-.18, 19.56)], BUFF, closed=True, bevel=.006 if lod == 0 else 0, tint=arr(TRIM) * [.8, .84, .74], w=.85); g.prism(offset(R, -.17), 19.5, 19.56, BUFF, bevel=0, corner=0, tint=arr(TRIM) * .7)
    if lod == 0: pipe(g, [(XW + .7, 3.1, 18.5), (-17.6, 2.0, 18.8)], .012, 'metal_dark', n=5)


# ------------------------------------------------------------------ tower
def tower_top(b, M):
    g = b.g; lod = b.lod; t = M['tower']; e = .22; cx, cy = TC; sq = lambda d: rect(TX0 - d, TY0 - d, TX1 + d, TY1 + d)
    # corbel table and corner corbels
    if lod == 0:
        def corb(p): p.plate(np.concatenate([[(-.02, 15.98), (.05, 15.98)], pf.curve((.06, 15.99), (.13, 16.08), .4, 3), [(.135, 16.12)], pf.curve((.14, 16.13), (.225, 16.24), .35, 3), [(.23, 16.36), (-.02, 16.36)]]), -.105, .105, BUFF, T.SIDE, back=True, bevel=.004, smooth=40, tint=arr(TRIM) * [1, .92, .86])
        c = b.cached(('mach',), corb)
        for s in 'SWEN':
            w = t[s]; n = 9; [g.merge(c, w.F.at(w.L / 2 + (i - (n - 1) / 2) * .485, 0, 0), .97 + .05 * g.rng.uniform(-1, .6, 3)) for i in range(n)]
        for x, y, sx, sy in ((TX0, TY0, -1, -1), (TX1, TY0, 1, -1), (TX1, TY1, 1, 1), (TX0, TY1, -1, 1)):
            f = Frame((x, y, 0))
            for o, z0, z1, r in ((.06, 15.47, 15.62, .02), (.15, 15.62, 15.86, .06), (.235, 15.86, 16.12, .06), (.235, 16.12, 16.37, .012)): g.box(*sorted((sx * o, -sx * .72)), *sorted((sy * o, -sy * .72)), z0, z1, BUFF, F=f, bevel=r, tint=vary(g.rng, 1, .06)[0] * TRIM)
        run(b, sq(e), [(-.05, 16.36), (.03, 16.36), (.045, 16.38), (.045, 16.42), (0, 16.45)], 0, BUFF, closed=True, size=(.6, 1.1))
    elif lod == 1: g.sweep(sq(0), [(0, 15.9), (e, 16.3), (e, 16.4)], BUFF, closed=True, bevel=0, tint=arr(TRIM) * .8)
    P = [(-.01, 19.16), (.10, 19.16), (.11, 19.19), (.19, 19.27), (.20, 19.30), (.20, 19.34), (-.01, 19.35)]; run(b, sq(e), P, 0, BUFF, closed=True, size=(1.0, 1.7), corner=.5); g.sweep(sq(e), [(-.05, 19.34), (.21, 19.34), (.235, 19.37), (.235, 19.44), (-.05, 19.45)], DARK, closed=True, bevel=0)
    # spire
    z0, z1 = 19.45, 27.0; h = 3.20; bx, by = .742, .30; C = [(cx - h, cy - h), (cx + h, cy - h), (cx + h, cy + h), (cx - h, cy + h)]; D = [(cx - bx, cy - by), (cx + bx, cy - by), (cx + bx, cy + by), (cx - bx, cy + by)]; n = 69
    bands = (6, 16, 24, 25, 26, 45, 46, 51, 52, 64, 65, 66, 67, 68, 69)
    for i in range(4):
        q = D[i]; F, s = slope_frame(C[i], C[(i + 1) % 4], z0, q, z1); L = 7.55 * s; ins = h - (bx if i % 2 == 0 else by); P = arr([(0, 0), (2 * h, 0), (2 * h - ins, L), (ins, L)]); e_ = L / n; c = .1175
        def motif(r, x, y):
            """Which slates belong to the figures: frieze, cross, eye."""
            u = x - h; v = (r - 12) * e_; k = (u + .705) % 1.41 - .705; small = (k + 1.41) % 1.41 - .705; big = (abs(k) / .27 + abs(v) / .40 < 1.0) & ~((abs(k) < .10) & (abs(v) < .07)); a = big | (abs(small) / .19 + abs(v) / .24 < 1) | (abs(v) < e_ * .5); a &= abs(r - 12) < 4.5
            v = (r - 36) * e_; ring = abs(u) / .40 + abs(v) / .46; w = (ring < 1) & (ring > .52)
            for du, dv in ((0, .60), (0, -.60), (.60, 0), (-.60, 0)): w |= abs(u - du) / .22 + abs(v - dv) / .26 < 1
            v = (r - 58) * e_; ring = abs(u) / .29 + abs(v) / .31; return a | w | ((ring < 1) & (ring > .42))
        red = lambda r, x, y: np.isin(r, bands) | motif(r, x, y)
        if lod == 0: slates(b, F, P, e_, red=red, warm=.12, cell=(c, h - c / 2), scale=motif, t=.009)
        else:
            slates(b, F, P, e_, warm=.1)
            for r0, r1 in ((6, 7), (16, 17), (24, 27), (45, 47), (51, 53), (64, 69)): y0, y1 = r0 * e_, r1 * e_; xx = lambda y: ins * y / L; g.plate(arr([(xx(y0), y0), (2 * h - xx(y0), y0), (2 * h - xx(y1), y1), (xx(y1), y1)]), 0, .01, RED, F, sides=False, bevel=0, tint=(.95, .76, .74))
            if lod == 1: dia = lambda u, r, a, d: g.plate(arr([(h + u - a, r * e_), (h + u, r * e_ - d), (h + u + a, r * e_), (h + u, r * e_ + d)]), 0, .012, RED, F, sides=False, bevel=0, tint=(.95, .76, .74)); [dia(u, 12, .24, .36) for u in (-1.41, 0, 1.41)]; [dia(u, 12, .15, .2) for u in (-2.115, -.705, .705, 2.115)]; [dia(u, 36 + v, .2, .24) for u, v in ((0, 5), (0, -5), (.6, 0), (-.6, 0), (0, 0))]; dia(0, 58, .26, .28)
        a = arr([*C[i], z0 + .02]); o = arr([*q, z1]); g.tube([a, o], .045, LEAD, n=6 if lod == 0 else 3, caps=False)
        if lod == 0: g.plate(arr([(0, 0), (.11, 0), (ins + .09, L), (ins, L)]), .004, .013, LEAD, F, bevel=0); g.plate(arr([(2 * h - .11, 0), (2 * h, 0), (2 * h - ins, L), (2 * h - ins - .09, L)]), .004, .013, LEAD, F, bevel=0)
    # metal cap and cresting
    q = arr(D); u = arr([(cx - .55, cy - .19), (cx + .55, cy - .19), (cx + .55, cy + .19), (cx - .55, cy + .19)])
    for i in range(4): j = (i + 1) % 4; g.face([(*q[i] + (q[i] - TC) * .04, z1 - .03), (*q[j] + (q[j] - TC) * .04, z1 - .03), (*u[j], 27.58), (*u[i], 27.58)], LEAD)
    g.box(cx - .60, cx + .60, cy - .24, cy + .24, 27.57, 27.65, LEAD, bevel=.01)
    if lod < 2:
        g.box(cx - .54, cx + .54, cy - .02, cy + .02, 28.0, 28.05, LEAD, bevel=.004)
        for k in range(6): x = cx - .52 + k * .208; g.box(x - .016, x + .016, cy - .016, cy + .016, 27.65, 28.0, LEAD, bevel=.003 if lod == 0 else 0, skip='du')
        if lod == 0: [g.tube([(cx - .416 + k * .208 + .088 * math.cos(a), cy, 27.90 + .088 * math.sin(a)) for a in np.linspace(0, math.pi, 6)], .012, LEAD, n=4) for k in range(5)]
        for sg in (-1, 1): g.tube([(cx + sg * .54, cy, 27.6), (cx + sg * .54, cy, 29.1)], .011, LEAD, n=5); g.ball((cx + sg * .54, cy, 28.22), .055, LEAD, n=8)


def tower_door(b, M):
    """Arched door in the tower: stone lintel, fanlight, one shaft each side, steps with rails, timber hood with a metal roof."""
    g = b.g; lod = b.lod; w = M['tower']['S']; x = -17.745; u = x - TX0; F = w.F.at(u, 0, 0); zs, zc = 1.2, 3.69; A = arch(1.52, zc, 'round', None, (9, 4, 2)[lod])
    if lod == 2: g.plate(rect(-.6, zs, .6, 3.45), 0, .02, GREYBLUE, F, sides=False, bevel=0); g.plate(arr([(-1.7, 4.35), (1.7, 4.35), (0, 5.55)]), .1, 1.4, LEAD, F); return
    w.hole(np.concatenate([[(-.79, 1.0), (.79, 1.0), (.79, zc)], A[1:-1], [(-.79, zc)]]), .55, (BUFF, arr(TRIM) * .9), u, 0); w.keep = getattr(w, 'keep', []) + [sbox_(u - 1.03, 3.41, u + 1.03, 3.70), *[sbox_(u - o - .004, 2.2 + i * .244, u + o + .004, 2.2 + i * .244 + .247) for i, o in enumerate((1.05, 1.20, 1.05, 1.20, 1.05))], shapely.Polygon(circle(u, zc, 1.03, 32))]; ring_of(g, zc, .765, 1.02, 11, F=F, mats=((BUFF, ROCK, TRIM), (BUFF, ROCK, arr(TRIM) * .93)), rough=False, z=.016)
    f = F.at(0, 0, -.54); g.plate(rect(-.78, zs - .3, .78, zs), -.1, .54, RED, f, bevel=.01, tint=RT)
    # fanlight and frame
    S = np.concatenate([[(-.70, zc + .02), (.70, zc + .02)], arch(1.40, zc + .02, 'round', None, (8, 4)[lod])[1:-1]]); g.glass(offset(S, -.05), .012, (1.4, .7), F=f, org=(-.7, zc), lights=(1, 1), color=GREYBLUE[1]); g.plate(shapely.Polygon(S).difference(shapely.Polygon(offset(S, -.09))), -.05, .035, GREYBLUE, f, bevel=.006 if lod == 0 else 0); g.plate(rect(-1.02, 3.42, 1.02, zc + .03), -.05, .54 + .02, BUFF, f, bevel=.012 if lod == 0 else 0, tint=TRIM)
    if lod: g.plate(rect(-.62, zs, .62, 3.42), 0, .02, GREYBLUE, f, sides=False, bevel=0); g.glass(rect(-.4, 2.3, .4, 3.2), .025, (.8, .9), F=f, org=(-.4, 2.3), lights=(1, 1))
    else:
        g.plate(sbox_(-.80, zs, .80, 3.43).difference(sbox_(-.545, zs - 1, .545, 3.35)), -.06, .05, GREYBLUE, f, bevel=.006); q = rect(-.535, zs + .012, .535, 3.34); H = [rect(-.40, 2.27, .40, 3.18), rect(-.40, zs + .22, .40, 2.02)]; frame_leaf(g, q, 0, .05, H, GREYBLUE)
        L = f; pt = b.part(); frame_leaf(pt, q, .02, .045, H, GREYBLUE); inside(pt, H[0], .02, OVOLO, GREYBLUE); inside(pt, H[1], .02, OVOLO, GREYBLUE); pt.plate(H[1], -.02, .004, GREYBLUE, sides=False, bevel=0); pt.panes += 1; pt.glass(H[0], .0, (.8, .9), org=(-.4, 2.27), lights=(1, 1), room=pt.panes, blind=.01); [butt(pt, -.535, y, .02, 1, fine.STEEL) for y in (1.45, 2.3, 3.1)]; pull(pt, 'lever', .47, 2.24, .0205, fine.STEEL, -1); pt.plate(rect(-.12, 2.42, .16, 2.64), .003, .005, ('paint_smooth', '#e9e7df'), bevel=0); g.merge(pt, f)
        # jamb stones, shafts
        for sg in (-1, 1):
            for i in range(5): h = 1.22 / 5; z = 2.2 + i * h; o = 1.20 if i % 2 else 1.05; g.plate(rect(*sorted((sg * .782, sg * o))[:1], z + .003, sorted((sg * .782, sg * o))[1], z + h - .003), -.5, .014, BUFF, F, bevel=.006, tint=vary(g.rng, 1, .08)[0] * TRIM)
            p = b.cached(('tshaft',), lambda p: (p.lathe([(.055, .13), (.053, .90)], PINK[0], seg_=14, bevel=0, tint=PINK[1]), shaft_base(p, .055, .14, n=14), p.merge(b.cached(('tcap',), lambda c: foliate(c, .053, .24, .115, n=14)), Frame((0, 0, .90))), p.box(-.11, .11, -.11, .11, -.14, 0, BUFF, tint=TRIM))); g.merge(p, Frame((x + sg * .885, TY0 - .045, 2.28)))
    # hood: two frames of timber, purlins, metal roof with standing seams, stepped flashing
    zt, za, hw, d0, d1 = 4.52, 5.36, 1.26, .02, 1.36; k = (za - zt) / hw; tb = lambda P, Q, s=.075: g.tube([F.p(P), F.p(Q)], s, GREYBLUE, square=True, n=4)
    for d in (d1 - .08, d0 + .06): tb((-hw - .10, zt, d), (hw + .10, zt, d)); tb((0, zt, d), (0, za - .08, d), .06); [tb((sg * (hw + .22), zt - .22 * k + .02, d), (0, za, d), .065) for sg in (-1, 1)]
    for sg in (-1, 1): tb((sg * hw, zt, d0), (sg * hw, zt, d1)); tb((sg * hw, 3.20, .07), (sg * hw, zt, .07)); tb((sg * hw, 3.32, .10), (sg * hw, zt - .02, d1 - .12), .07); g.box(sg * hw - .09, sg * hw + .09, 3.16, 3.26, 0, .16, GREYBLUE, F=F, bevel=.01) if lod == 0 else None
    for sg in (-1, 1):
        ex, ez = hw + .42, zt - .42 * k + .10; Q = [(sg * ex, ez), (0, za + .10)]; n = unit(arr([sg * k, 1, 0])); L = math.hypot(ex, za + .1 - ez); up = unit(arr([-sg * ex, za + .1 - ez, 0])); W = Frame(F.p((sg * ex, ez, 0)), F.v((0, 0, -sg)), F.v(up)); a, c = sorted((0, -sg * (d1 + .10))); g.plate(rect(a, 0, c, L), 0, .03, LEAD, W, back=True, bevel=0, w=.4)
        if lod == 0: [g.box(u - .008, u + .008, 0, L, .028, .062, LEAD, F=W, bevel=0, skip='d') for u in np.linspace(a + .03, c - .03, 5)]; [g.plate(rect(*sorted((sg * (ex - i * .24), sg * (ex - i * .24 - .26))), 0, 1) if False else rect(min(sg * (ex - i * .24), sg * (ex - i * .24 - .26)), ez + (i * .24) * k - .02, max(sg * (ex - i * .24), sg * (ex - i * .24 - .26)), ez + (i * .24) * k + .28), .03, .036, LEAD, F, bevel=0, tint=vary(g.rng, 1, .1)[0]) for i in range(7)]
    # steps down to the south, rails both sides
    y0 = TY0 - .15; gz = b.ground(x, -13.8); n = 7; rise = (1.02 - gz) / n; fs = Frame((x, -11.55, 1.02)); wd = 1.72; fine.steps(b, fs, wd, n - 1, rise, .32, RED, stone=1.2, kind='square', landing=-11.55 - y0 + 2 * (y0 + 11.55), wear=.6)
    if lod == 0:
        for s_ in (-1, 1): Rr = [(x + s_ * .745, y0 - .02, 1.02), (x + s_ * .745, -11.38, 1.02), (x + s_ * .745, -13.52, 1.02 - rise * 6)]; fine.handrail(b, Rr, h=.80, kind='square', posts=[0, 1], r=.019, ends=False)
        side_stones(b, x, wd, y0, -11.55, 1.02, n - 1, rise, .32)


def side_stones(b, x, wd, y0, y1, z, n, rise, run_):
    """Rough stones in the flanks of a flight, course by course."""
    g = b.g; r = g.rng
    for sg in (-1, 1):
        W = Frame((x + sg * (wd / 2 - .012), y0, 0), (0, -1, 0), (0, 0, 1)) if sg < 0 else Frame((x + sg * (wd / 2 - .012), y0, 0), (0, 1, 0), (0, 0, 1)); D = -1 if sg > 0 else 1; R = []
        for i in range(n + 1):
            L = (y0 - y1) + run_ * i - .02; J = T.lengths(r, L, .3, .6); zz = z - rise * i; R += [tuple([min(D * p, D * q) + .004, zz - rise + .004, max(D * p, D * q) - .004, zz - .13 if i == 0 else zz - .02]) for p, q in zip(J[:-1], J[1:])]
        R = [q for q in R if q[3] - q[1] > .03]; rocks(g, W, R, .03, RROCK, vary(r, len(R), .12) * RT, .65, None, (2, 1), base=-.003)


# ------------------------------------------------------------------ gable: coping, kneelers, the great door
def gable(b, M):
    g = b.g; lod = b.lod; w = M['gable']['S']; F = w.F; c = GC - GX0; apex = 19.16; k = (apex - 13.05) / (c + .45); m = arr([(c + (GC - GX0) + .47, 13.02), (c, apex + .01), (-.45, 13.02)])
    P = arr([(0, -.46), (.13, -.46), (.165, -.20), (.15, .06), (.13, .085), (.015, .085), (0, .07)])
    if lod: g.sweep(m, P[[0, 1, 3, 4, 5]], BUFF, F, turn=5, bevel=0, tint=arr(TRIM) * .92)
    else:
        for i in (0, 1):
            a, e = m[i], m[i + 1]; L = np.linalg.norm(e - a); J = T.lengths(g.rng, L, 1.4, 1.9)
            for p, q in zip(J[:-1], J[1:]): g.sweep([a + (e - a) * (p + .003) / L, a + (e - a) * (q - .003) / L], P + g.rng.normal(0, .002, 2), BUFF, F, bevel=.006, tint=vary(g.rng, 1, .09)[0] * TRIM * [.93, .95, .86], w=.72)
            for q in J[1:-1]: d = (e - a) / L; g.sweep([a + d * (q - .02), a + d * (q + .02)], P + [.006, 0], LEAD, F, bevel=0, tint=(.95, .95, .95));
    g.lathe([(0, -.55), (.085, -.55), (.095, -.52), (.095, .10), (.08, .135), (0, .14)], BUFF, F.at(c, apex + .26, 0), seg_=(14, 6, 4)[lod], bevel=0, smooth=30, tint=arr(TRIM) * [.9, .92, .84], w=.7)
    # kneelers: smooth blocks stepping out from the corner
    for sg in (-1, 1):
        x = lambda q: c + sg * q; O = arr([(c - .32, 12.02), (c, 12.02), *pf.curve((c + .01, 12.05), (c + .20, 12.28), .42, 4), (c + .22, 12.33), (c + .22, 12.62), (c + .31, 12.70), (c + .42, 12.98), (c + .42, 13.09), (c - .06, 13.86), (c - .52, 13.86)]);
        if lod: g.plate(ccw(O * [sg, 1] + [c, 0]), -.45, .016, BUFF, F, bevel=0, tint=arr(TRIM) * [1, .93, .86], back=True); continue
        for z0, z1, a in ((12.0, 12.36, .32), (12.36, 12.76, .46), (12.76, 13.12, .36), (13.12, 13.9, .5)):
            for q in T.polys(shapely.Polygon(O).intersection(sbox_(c - a, z0 + .002, 9, z1 - .002))): g.plate(ccw(q[0] * [sg, 1] + [c, 0]), -.45, .016, BUFF, F, bevel=.006, back=True, tint=vary(g.rng, 1, .06)[0] * arr(TRIM) * [1.03, .94, .86])
        w.keep = getattr(w, 'keep', []) + [sbox_(*sorted((c + sg * (c - .5), c + sg * 9))[:1], 12.0, sorted((c + sg * (c - .5), c + sg * 9))[1], 13.9)]


def entrance(b, M):
    g = b.g; lod = b.lod; w = M['gable']['S']; u = DC - GX0; F = w.F.at(u, 0, 0); zi = 3.76; z0 = .93
    if lod == 2: g.plate(rect(-1.03, z0, 1.03, 3.47), 0, .02, PAINT, F, sides=False, bevel=0); g.plate(np.concatenate([[(-1.5, zi), (1.5, zi)], arch(3.0, zi, 'round', None, 3)[1:-1]]), 0, .02, CREAM, F, sides=False, bevel=0, tint=(.8, .8, .8)); return
    A = arch(2.61, zi, 'round', None, (14, 5)[lod]); w.hole(np.concatenate([[(-1.49, z0 - .35), (1.49, z0 - .35), (1.49, zi)], A[1:-1] if False else A, [(-1.49, zi)]]), .02, (BUFF, TRIM), u, 0)
    w.keep = getattr(w, 'keep', []) + [shapely.Polygon(circle(u, zi, 1.585, 40)), sbox_(0, 3.64, 6.1, 3.77), *[sbox_(u - o - .004, 2.2 + i * .287, u + o + .004, 2.2 + i * .287 + .291) for i, o in enumerate((1.92, 1.72, 1.92, 1.72, 1.92))]]
    f = F.at(0, zi, 0); ang = (0, 180); n = 26 if lod == 0 else 8; L = lambda P, mat, t, a0=0, a1=180, nn=n: g.lathe(P, mat, f, seg_=nn * 2, a0=a0, a1=a1, bevel=0, smooth=38, tint=t, w=.45); buff = arr(TRIM)
    ring_of(g, 0, 1.30, 1.575, 11, F=f, rough=False, z=.016, mats=((BUFF, ROCK, buff * [.98, .9, .86]), (BUFF, ROCK, buff * [.92, .87, .84])))
    if lod: L([(1.31, .01), (1.17, -.20), (1.03, -.56)], BUFF, buff * [1, .85, .75], nn=5)
    else:
        L([(1.305, .010), (1.295, .0), (1.287, -.022), (1.274, -.030), (1.264, -.014), (1.247, -.004), (1.227, -.010), (1.213, -.030), (1.213, -.052), (1.20, -.058)], BUFF, buff); q = np.linspace(0, 180, 14)
        for i in range(13):   # hollow and two chamfers in two colours
            a, c = q[i] + .14, q[i + 1] - .14; red = i % 2; t = vary(g.rng, 1, .07)[0]; L([(1.20, -.058), (1.186, -.10), (1.176, -.15), (1.17, -.20)], BUFF, t * buff, a, c); L([(1.17, -.20), (1.10, -.285)], RED if red else BUFF, t * (arr([1., .95, .95]) if red else buff), a, c); L([(1.10, -.285), (1.106, -.30), (1.092, -.327), (1.07, -.335), (1.055, -.348), (1.05, -.37)], BUFF, t * buff * [.8, .86, .9], a, c); L([(1.05, -.37), (1.028, -.57)], RED if not red else BUFF, t * (arr([1., .95, .95]) if not red else buff), a, c)
    # stepped jambs, their sloping feet, plain red stone below
    up = [(1.49, 0), (1.49, .20), (1.27, .20), (1.27, .385), (1.06, .385), (1.06, .66)]; lo = [(1.40, -.15), (1.40, .06), (1.21, .06), (1.21, .26), (1.05, .26), (1.05, .66)]; pl = lambda sg, P: [(DC + sg * x, GY + d) for x, d in P]
    for sg in (-1, 1):
        for i in range(5 if lod == 0 else 1):
            h = (3.655 - 2.22) / (5 if lod == 0 else 1); z = 2.22 + i * h; o = 1.92 if i % 2 == 0 else 1.72; R = ccw(arr(pl(sg, [(o, .3), (o, -.014), (1.49, -.014)] + up[1:] + [(o, .66)]))); g.prism(R, z + .002, z + h - .002, BUFF, corner=.008 if lod == 0 else 0, bevel=.005 if lod == 0 else 0, tint=vary(g.rng, 1, .07)[0] * buff * [.98, .92, .88])
        g.prism(ccw(arr(pl(sg, [(1.6, .3), (1.6, -.15)] + lo + [(1.6, .66)]))), -.4, 1.98, RED, corner=.01 if lod == 0 else 0, bevel=0, tint=RT, w=.55)
        a, c = [arr([(*p, z) for p in pl(sg, P)]) for P, z in ((lo, 1.98), (up, 2.23))]
        for i in range(5): n_ = np.cross(a[i + 1] - a[i], c[i] - a[i]) * sg * -1; g.face([a[i], a[i + 1], c[i + 1], c[i]], RED, n=unit(n_) if np.linalg.norm(n_) > 1e-9 else (0, -1, 0), tint=(1., .98, .96), w=.6)
    if lod == 0:
        path = lambda sg: [(DC + sg * x, GY + d) for x, d in [(1.49, 0), (1.49, .20), (1.27, .20), (1.27, .385), (1.06, .385), (1.06, .60)]]; IM = [(-.02, 3.655), (.02, 3.655), (.035, 3.68), (.06, 3.70), (.07, 3.715), (.07, 3.745), (.05, 3.765), (-.02, 3.768)]
        run(b, [(GX0, GY)] + path(-1), IM, 0, BUFF, size=(.6, 1.0), corner=.05); run(b, path(1)[::-1] + [(GX1, GY), (GX1, YS)], IM, 0, BUFF, size=(.6, 1.0), corner=.05)
        cap = b.cached(('ecap',), lambda c: foliate(c, .060, .245, .135)); col = b.cached(('ecol',), lambda p: (p.lathe([(.064, 0), (.061, 1.02)], PINK[0], seg_=18, bevel=0, tint=PINK[1]), shaft_base(p, .064, .17)))
        for sg in (-1, 1):
            for x, d in ((1.394, .117), (1.173, .290)): P = Frame((DC + sg * x, GY + d, 2.24)); g.merge(col, P.at(0, 0, .0)); g.merge(col, P) if False else g.merge(cap, P.at(0, 0, 1.17)); g.lathe([(.062, 1.0), (.060, 1.18)], PINK[0], P, seg_=18, bevel=0, tint=PINK[1])
    [g.box(*sorted((DC + sg * a, DC + sg * c)), GY + y, GY + .62, 3.69, z, BUFF, bevel=0, tint=TRIM) for sg in (-1, 1) for a, c, y, z in ((1.04, 1.16, .36, 3.7585), (1.12, 1.31, .20, 3.7575), (1.25, 1.50, .03, 3.7565))]
    # head of the door: inscribed lintel, tympanum, medallion
    d = -.56; Y = (1., .99, .95); t = F.at(0, 0, d); D = np.concatenate([[(-1.04, zi - .02), (1.04, zi - .02)], arch(2.08, zi, 'round', None, (14, 5)[lod])[1:-1]]); hole = shapely.Polygon(circle(0, zi + .525, .325, 40)); g.plate(shapely.Polygon(D).difference(hole) if lod == 0 else D, -.05, 0, CREAM, t, sides=False, bevel=0, tint=Y, w=.5); g.plate(rect(-1.055, 3.47, 1.055, 3.70), -.1, .03, CREAM, t, bevel=.006, tint=Y); g.box(-1.055, 1.055, 3.70, 3.765, -.05, .055, CREAM, F=t, bevel=.014, tint=Y)
    medallion(b, t.at(0, zi + .525, 0), 'franklin', R=.325, plaque=False, tris=1900)
    if lod == 0:
        line_text(g, t.at(0, 3.585, 0), 'OLIVE TJADEN HALL 1981', .094, .031, tint=(.30, .13, .12), font='grotesk', track=.10)
        for s, x, z, h in (('In Honor', -.66, 4.13, .062), ('of', -.66, 4.02, .055), ('Erected', .66, 4.13, .062), ('1881.', .66, 4.02, .062), ('The First American Electrician.', 0, 3.885, .072)): line_text(g, t.at(x, z, 0), s, h, .0, tint=(.42, .40, .36), track=.09)
    the_door(b, F.at(0, z0, -.61)); lamp_arm(b, F.at(-.02, 5.45, 0))
    # steps: a landing, five risers, rails
    gz = b.ground(DC, -13.1); n = 5; top = .80; rise = (top - gz) / n; wd = 2.72; x = DC; fs = Frame((x, -11.55, top)); fine.steps(b, fs, wd, n - 1, rise, .30, RED, stone=1.5, kind='square', landing=11.55 - 10.42 + .1, wear=.6); g.box(DC - 1.05, DC + 1.05, GY - .20, GY + .75, top - .1, z0, RED, bevel=.012, tint=(1., .98, .96), w=.6)
    if lod == 0:
        for sg in (-1, 1): X = DC + sg * 1.05; fine.handrail(b, [(X, -10.44, top), (X, -11.42, top), (X, -12.69, top - rise * 4)], h=.80, kind='square', posts=[0, 1], r=.019, ends=False); pipe(g, [(X, -12.69, top - rise * 4 + .80), (X, -12.80, top - rise * 4 + .77), (X, -12.83, top - rise * 4 + .66), (X, -12.78, top - rise * 4 + .61)], .018, 'iron_black', n=6)
        side_stones(b, x, wd, GY - .16, -11.55, top, n - 1, rise, .30)
    if lod == 0: fine.reader(M['gable']['S'], 0, 0) if False else g.box(-.06, .06, -.13, .13, 0, .03, fine.STEEL, F=Frame((DC - 1.045, GY + .47, 1.95), (0, -1, 0), (0, 0, 1)), bevel=.012)


def the_door(b, F):
    """Two maroon leaves: a tall pane over a panel of diagonal boards, bright centre post, lever handle."""
    g = b.g
    if b.lod: g.plate(rect(-1.03, 0, 1.03, 2.54), -.02, 0, PAINT, F, sides=False, bevel=0); [g.glass(rect(x - .30, 1.21, x + .30, 2.35), .01, (.6, 1.14), F=F, org=(x - .3, 1.21), lights=(1, 1)) for x in (-.5, .5)]; return
    p = b.part(); m = PAINT; p.plate(sbox_(-1.05, 0, 1.05, 2.55).difference(sbox_(-.97, -1, .97, 2.47)), -.06, .06, m, bevel=.006); p.panes += 1; room = p.panes
    for sg in (-1, 1):
        x0, x1 = sorted((sg * .028, sg * .966)); q = rect(x0, .012, x1, 2.462); a, c = x0 + .165, x1 - .165; H = [rect(a, 1.21, c, 2.35), rect(a, .20, c, .93)]; frame_leaf(p, q, .02, .045, H, m); [inside(p, h, .02, OVOLO, m) for h in H]; p.glass(offset(H[0], .004), -.002, (.61, 1.14), org=(a, 1.21), lights=(1, 1), room=room, blind=.01)
        B = shapely.Polygon(H[1]).buffer(-.012, join_style='mitre')
        for i in np.arange(-1.6, 1.8, .072):   # boards at 45 degrees, meeting in a V across the pair
            s = shapely.affinity.rotate(sbox_(-3, i + .0015, 3, i + .0705), 45 * sg, origin=(0, 0)); s = shapely.affinity.translate(s, (a + c) / 2, .56)
            for z in T.polys(B.intersection(s)): len(z[0]) > 2 and abs(area(z[0])) > 1e-4 and p.plate(z[0], -.02, .006 + p.rng.uniform(-.001, .001), m, bevel=.003, sides=False)
        p.plate(H[1], -.03, -.004, m, sides=False, bevel=0, tint=(.6, .6, .6)); [butt(p, x0 if sg < 0 else x1, y, .02, 1 if sg < 0 else -1, m) for y in (.28, 1.2, 2.2)]
        p.plate(rect((a + c) / 2 - .19, .035, (a + c) / 2 + .19, .165), .02, .023, ('aluminium', '#bfc2c2'), bevel=.001); line_text(p, WORLD.at((a + c) / 2 + .05, .12, 0), 'NO SMOKING', .026, .0232, ('metal_dark', (1, 1, 1)), None, 'grotesk'); line_text(p, WORLD.at((a + c) / 2 + .05, .075, 0), 'WITHIN 50 FT', .018, .0232, ('metal_dark', (1, 1, 1)), None, 'grotesk')
    p.box(-.026, .026, .01, 2.465, -.02, .036, ('aluminium', '#c6c9ca'), bevel=.004); pull(p, 'lever', .10, 1.02, .0205, fine.STEEL, 1); p.box(-.075, -.035, .93, 1.12, .02, .05, 'metal_dark', bevel=.004); notices(p, ['hours'], -.62, 2.0, .004); notices(p, ['poster'], -.38, 1.88, .004); p.box(-1.0, 1.0, -.02, .014, -.05, .12, ('aluminium', '#9a9b98'), bevel=.004); g.merge(p, F)


def lamp_arm(b, F):
    """Iron arm with a glazed lantern standing on it."""
    g = b.g; m = 'iron_black'; b.lamp(*F.p((0, .42, .40)), 1.0)
    if b.lod: g.box(-.09, .09, .22, .62, .31, .49, ('paint_smooth', '#c9bd8a'), F=F, bevel=0); return
    g.box(-.07, .07, -.13, .13, 0, .03, m, F=F, bevel=.008); g.tube([(0, .02, .02), (0, .0, .16), (0, .04, .33), (0, .10, .40)], .022, m, F, n=7); g.tube([(0, -.10, .02), (0, -.06, .16), (0, .02, .28)], .012, m, F, n=6); C = Frame(F.p((0, 0, .40)), F.A[0], -F.A[2], F.A[1]); g.lathe([(.022, .08), (.05, .12), (.035, .16), (.075, .20), (.08, .225)], m, C, seg_=10, bevel=0)
    for k in range(6):
        a0, a1 = [rad(60 * k + q) for q in (-30, 30)]; R = lambda r, a, z: (r * math.cos(a), r * math.sin(a), z); g.face([R(.078, a0, .225), R(.078, a1, .225), R(.135, a1, .50), R(.135, a0, .50)], ('paint_smooth', '#cdbf86'), F=C, n=(math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), -.2)); g.tube([R(.080, a0, .22), R(.138, a0, .505)], .007, m, C, n=4, square=True)
    g.lathe([(.14, .495), (.165, .50), (.165, .515), (.12, .56), (.05, .62), (.055, .635), (.02, .66), (.012, .70), (.02, .715), (0, .74)], m, C, seg_=6, bevel=0, smooth=20)


# ------------------------------------------------------------------ balcony, lean-to edge, plaques, words
def balcony(b, M):
    g = b.g; lod = b.lod; x0, x1 = 11.72, 14.73; yf = -9.08; F = Frame.wall((0, -9.03), (1, -9.03)); buff = arr(TRIM) * [1., 1.02, 1.0]
    g.box(11.70, 14.75, -9.05, YS + .1, 4.52, 4.76, RED, bevel=.012 if lod == 0 else 0, tint=(1., .98, .96))
    lint = lambda: (g.plate(arr([(x0, 7.42), (12.55, 7.42), (12.60, 7.50), (13.85, 7.50), (13.90, 7.42), (x1, 7.42), (x1, 7.74), (x0, 7.74)]), 0, YS + .1 - yf, BUFF, Frame((0, yf, 0), (1, 0, 0), (0, 0, 1)).at(0, 0, -(YS + .1 - yf)), bevel=.012 if lod == 0 else 0, tint=buff), [g.box(a, c, yf - .002, YS + .1, 6.72, 7.42, BUFF, bevel=.012 if lod == 0 else 0, tint=buff) for a, c in ((x0, 12.44), (14.01, x1))])
    lint(); S = Frame((0, 0, 0), (0, -1, 0), (0, 0, 1)); n = 6; ya, za, yb, zb = -9.40, 7.74, YS + .02, 9.36
    for i in range(n):   # stone slabs, each a little under the next
        t0, t1 = i / n, (i + 1) / n; p = lambda t: arr([lerp(ya, yb, t), lerp(za, zb, t)]); a, c = p(t0), p(t1); e = .018 if lod == 0 else 0; q = arr([(-a[0], a[1]), (-a[0], a[1] + .05 + e), (-c[0], c[1] + .05), (-YS, c[1] + .05), (-YS, a[1])]); J = [x0 - .03, x0 + (x1 - x0) * (.36 if i % 2 else .62), x1 + .03] if lod == 0 else [x0 - .03, x1 + .03]
        for s0, s1 in zip(J[:-1], J[1:]): g.plate(ccw(q), -s1 + .003, -s0 - .003, BUFF, Frame((0, 0, 0), (0, -1, 0), (0, 0, 1), None) if False else S.at(0, 0, 0), back=True, bevel=.008 if lod == 0 else 0, tint=vary(g.rng, 1, .07)[0] * buff, w=.65)
        if lod == 0: g.box(x0 - .03, x1 + .03, a[0] - .003, a[0] + .02, a[1] + .06, a[1] + .078, LEAD, bevel=0) if i else None
    if lod == 2: return
    for x in (12.09, 14.36):
        P = Frame((x, -8.76, 4.76))
        if lod: g.box(x - .33, x + .33, -9.05, YS, 4.76, 5.0, BUFF, bevel=0, tint=buff); g.lathe([(.17, 5.0), (.16, 6.2)], PINK[0], Frame((x, -8.76, 0)), seg_=6, bevel=0, tint=PINK[1]); g.box(x - .28, x + .28, -9.03, -8.45, 6.2, 6.72, BUFF, bevel=0, tint=buff); continue
        p = b.cached(('bcol',), lambda p: (p.prism(rect(-.33, -.30, .33, .36), 0, .14, BUFF, bevel=.02, corner=.02, tint=TRIM), p.prism(rect(-.33, -.30, .33, .36), .14, .25, BUFF, chamfer=(.09, .10), corner=.05, bevel=.05, tint=TRIM) if False else p.lathe([(.32, .13), (.31, .17), (.27, .215), (.25, .225)], BUFF, seg_=24, bevel=0, smooth=50, tint=TRIM), shaft_base(p, .163, .21, spread=1.5) if False else p.merge(b.cached(('bbase',), lambda q: shaft_base(q, .163, .21, spread=1.5, n=24)), Frame((0, 0, .22))), p.lathe([(.163, .42), (.163, .9), (.157, 1.46)], PINK[0], seg_=24, bevel=0, tint=PINK[1]), p.merge(b.cached(('bcap',), lambda c: foliate(c, .157, .51, .30, n=24)), Frame((0, 0, 1.45))))); g.merge(p, P)
        for i in range(5): z = 5.0 + i * .345; [g.box(x + sg * .20 - .15 * (sg < 0), x + sg * .20 + .15 * (sg > 0), -8.55, YS, z + .002, z + .343, BUFF, bevel=.006, tint=vary(g.rng, 1, .07)[0] * TRIM) for sg in (-1, 1)]
    if lod == 0:
        for sx, X in ((-1, x0), (1, x1)): W = Frame((X, YS if sx < 0 else yf, 0), (0, -sx * -1 if False else (-1 if sx < 0 else 1), 0), (0, 0, 1)); L = YS - yf; rocks(g, W, [(.03, 6.75, L - .03, 7.40), (.03, 7.45, L - .03, 7.72)], .03, ROCK, vary(g.rng, 2) * buff, .55, None, (3, 2))


def lean_edge(b, M):
    """Coping slab over the west edge of the lean-to, its buff pier, the little cornice, the clutter of lead."""
    g = b.g; lod = b.lod; S = Frame((0, 0, 0), (0, -1, 0), (0, 0, 1)); a, c = arr([-YS - .02, 9.62]), arr([-LY + .26, 6.86]); d = unit(c - a); n = arr([-d[1], d[0]]) * -1; n = n if n[1] > 0 else -n
    g.plate(ccw(arr([a, a + n * .16, c + n * .16, c + n * .16 + [.0, -.16] * 1, c, c - [.0, .10]])), 2.46, 2.93, BUFF, S, back=True, bevel=.012 if lod == 0 else 0, tint=arr(TRIM) * [.98, 1.0, .92], w=.65)
    if lod == 2: return
    yf = LY - .10; P = Frame.wall((LX, yf), (LX + .55, yf))
    if lod: g.box(LX - .012, LX + .54, yf, LY, 2.2, 6.4, BUFF, bevel=0, tint=TRIM); return
    k = 15; h = (6.05 - 2.2) / k; g.box(LX - .008, LX + .54, yf + .006, LY + .05, 2.2, 6.06, BUFF, bevel=.004, tint=arr(TRIM) * .8)
    for F_, wd in ((P, .55), (Frame((LX - .0, YS + .0, 0), (0, -1, 0), (0, 0, 1)), None)):
        R = [(0.003, 2.2 + i * h + .003, .545 - .10 * (i % 2) * 0, 2.2 + (i + 1) * h - .003) for i in range(k)] if wd else [(YS - yf - (.42 if i % 2 else .28), 2.2 + i * h + .003, YS - yf - .003, 2.2 + (i + 1) * h - .003) for i in range(k)]; t = vary(g.rng, k, .08) * TRIM; frusta(g, F_, R, .012, .004, BUFF, t, .45, None, .001, base=-.004); rocks(g, F_.at(0, 0, .012), arr(R) + [.03, .03, -.03, -.03], .022, ROCK, t, .5, None, (2, 1), edge=.015, base=.0005)
    g.plate(np.concatenate([[(0, 6.05), (.02, 6.05)], pf.curve((.03, 6.06), (.10, 6.22), .4, 4), [(.12, 6.24), (.12, 6.46), (.16, 6.5), (.16, 6.75), (0, 6.75)]]), -LX - .50, -LX + .03, BUFF, Frame((0, LY, 0), (0, -1, 0), (0, 0, 1)), back=True, bevel=.006, tint=TRIM)
    run(b, [(LX + .55, LY), (GX0, LY)], np.concatenate([[(-.01, 6.10), (.03, 6.10), (.035, 6.13)], pf.curve((.04, 6.14), (.12, 6.24), -.35, 4), [(.13, 6.25), (.13, 6.29), (.15, 6.31), (.15, 6.37), (-.01, 6.39)]]), 0, BUFF, size=(.9, 1.4)); g.sweep([(LX + .42, LY), (GX0, LY)], [(-.01, 6.385), (.165, 6.385), (.18, 6.41), (-.01, 6.42)], DARK, bevel=0)


def words_and_faces(b, M):
    g = b.g; S = M['main']['S']; E = M['main']['E']; t = M['tower']; P = lambda w, u, z: (w.hole(circle(0, 0, .312, 40), .07, CREAM, u, z) if b.lod == 0 else None, setattr(w, 'keep', getattr(w, 'keep', []) + [sbox_(u - .415, z - .415, u + .415, z + .415)]), w.F.at(u, z, 0))[2]; ux = lambda x: x - XW
    for x, z, who in ((9.33, 8.78, 'dalton'), (17.19, 8.77, 'berzelius'), (-5.27, 8.25, 'm1'), (-3.84, 8.25, 'm2')): medallion(b, P(S, ux(x), z), who, tint=arr(TRIM) * [1.08, .95, .86])
    for s in 'SW':
        for x, who in ((-1.31, 't1'), (1.33, 't2')): medallion(b, P(t[s], t[s].L / 2 + x, 9.27), who, tint=arr(TRIM) * [1.06, .97, .9])
    for y, z, who in ((-3.22, 8.22, 'e1'), (-.17, 8.22, 'e2'), (5.93, 8.42, 'e3'), (8.95, 8.42, 't2')): medallion(b, P(E, y - YS, z), who, tris=700)
    if b.lod: return
    F = S.F.at(ux(17.455), 4.555, 0); from kit.parts import glyphs
    G, w = glyphs('OLIVE  TJADEN  HALL', .27, 'sans', .24); k = 3.70 / w; white = ('paint_smooth', '#e6e6e6')
    for q in G: q = shapely.affinity.scale(q, k, 1, origin=(0, 0)); g.plate(q.simplify(.001), .05, .075, white, F, bevel=.003); c = q.representative_point(); g.box(c.x - .008, c.x + .008, c.y - .008, c.y + .008, 0, .052, 'metal_dark', F=F, bevel=0)
    # vent beside the left plaque
    v = S.F.at(ux(10.33), 8.52, 0); S.keep = S.keep + [sbox_(ux(9.79), 8.36, ux(10.87), 8.68)]; g.plate(sbox_(-.52, -.13, .52, .13).difference(sbox_(-.495, -.105, .495, .105)), -.02, .02, LEAD, v, bevel=.003); g.plate(rect(-.5, -.11, .5, .11), -.03, -.02, ('metal_dark', (.4, .4, .4)), v, sides=False, bevel=0); [g.box(-.5, .5, y - .004, y + .004, -.018, .012, LEAD, F=v, bevel=0) for y in np.linspace(-.09, .09, 7)]; [g.box(x - .005, x + .005, -.105, .105, -.016, .014, LEAD, F=v, bevel=0) for x in np.linspace(-.46, .46, 22)]


def odds(b, M):
    """What hangs on the back and the east side, the porch, gravel at the foot of the walls."""
    g = b.g; m = M['main']; N2 = m.at(0, YN); E = m['E']
    p = b.mass([(-1.3, YN), (2.5, YN), (2.5, 10.5), (-1.3, 10.5)], top=3.05, wall=JOINT if b.lod == 0 else FAR, name='porch', rough=False); p['S'].off(); p['N'].put(fine.door(1.7, 2.3, style='glazed', leaves=2, leaf_mat=PAINT, frame=PAINT, reveal=RED), 1.9, .12); p.roof('flat', parapet=.12, mat=('roof_membrane', (.4, .4, .4)), cope=BUFF)
    if b.lod: return
    [rocky(b, p[s], .2, 2.9, fine=False) for s in 'NEW']; fine.lamp(p['N'], .5, 2.35, 'jar'); fine.camera(E, 4.0, 2.75); fine.bell(E, 11.8 - YS, 1.95, strobe=True); fine.fdc(E, 11.0 - YS, .95); fine.tap(N2, 12.2); fine.downpipe(N2, 1.1, 12.4, kind='round', hopper=True); fine.downpipe(N2, 13.6, 12.4, kind='round', hopper=True); fine.meter(N2, 16.2, 1.6); fine.lightning
    # gravel strip that follows the ground
    ring = [(XE, YS), (XE, YA), (XA, YA), (XA, YN), (2.6, YN)]; ring2 = [(-1.4, YN), (XW, YN), (XW, 5.07), (XW - .4, 5.07), (XW - .4, 2.64), (XW, 2.64), (XW, TY1), (TX0, TY1), (TX0, TY0), (-18.9, TY0)]; ring3 = [(-16.6, TY0), (TX1, TY0), (TX1, YS), (LX, YS), (LX, LY), (DC - 1.6, GY)]; ring4 = [(DC + 1.5, GY), (GX1, GY), (GX1, YS), (XE, YS)]
    for R in (ring, ring2, ring3, ring4):
        P = []
        for a, c in seg(arr(R), False): k = max(1, int(np.linalg.norm(c - a) / .9)); P += [a + (c - a) * i / k for i in range(k)]
        P = arr(P + [R[-1]]); O = offset(P, .16, False), offset(P, .60, False); O[1][:] += g.rng.normal(0, .025, O[1].shape); A = [np.c_[o, [b.ground(*q) + dz for q in o]] for o, dz in ((O[0], .04), (O[1], -.05))]; g.skin(A[::1], 'gravel', closed=False, w=.4)


def build(b):
    b.style(wall=JOINT if b.lod == 0 else FAR, trim=BUFF, roof='slate_grey', frame=PAINT, metal=LEAD, door=PAINT); b.g.bevel = .008; T.keep_mortar()
    M = masses(b); openings(b, M); entrance(b, M); tower_door(b, M); gable(b, M); balcony(b, M); lean_edge(b, M); words_and_faces(b, M); stonework(b, M); cornice(b); roofs(b, M); chimneys(b); tower_top(b, M); odds(b, M)
