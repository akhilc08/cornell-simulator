"""McGraw Hall, 1868 to 1872, Archimedes Russell. The middle of the Old Stone Row, with the tower on the slope side.

Counted from photographs (2009 to 2015, 2010 quad set, 1871), aerials and lidar. Turned 2.28 degrees (measure.json says 1.83).
  Plan        wing 15.2 + main block 30.6 + wing 15.2 m. East pavilion 11.6 m wide, 3.9 m forward. Tower 6.4 m square on the west side.
  East        south wing: pair, pair, door (from the south) on the ground floor, pair, pair, single above. Main block: 3 bays, pavilion 3 bays with the door
              in the middle, 3 bays; four storeys: tall segment-headed, flat, round (its sill is the lintel below), short round. North wing mirrored.
              Low windows in the basement under every window. Belt over the ground floor of block, pavilion and tower, not on the wings.
  West        the same wings. Main block 4 bays each side of the tower, same storeys.
  Tower       west: double door, belt, pair, single, eye with 8 stones, belt, belfry pair. North and south: single, single, eye, belfry pair. East: belfry pair.
              Slate cap ends in a rectangle 3.2 x 1.8 m: 3 round lucarnes east and west, 1 north and south. 7 + 3 crest points a side, 4 corner spikes.
  South end   2 windows on both floors, 1 basement window (east bay). North end: 2 pairs below, cut by a later floor, 2 singles above, 2 basement windows.
  Pavilion    returns: one bay on the three upper floors, blank below.
  Dormers     east: wings hood, gable, eye / hood, gable, hood; block 1 gabled each side; pavilion eye, gable, eye (one eye on each return).
              west: wings hood, gable, hood; block small round, large hipped with a stone front, small round, each side. Ends: 2 hoods.
  Chimneys    6: one in the middle of each end, two on each end of the main block.
Guessed: the lower windows on the tower's north and south faces (hidden by trees in every photograph), which windows hold air conditioners, the roof hatch."""
from kit import *
from kit_ext import stone_row_a as sr
from kit import parts as kp, profiles as pf

INFO = dict(slug='mcgraw-hall', name='McGraw Hall', osm=[155290562], year=1872, old=True, landmark=True, rotation=-87.72, eye='30,-9,11,-1,9,62', corner='se', sun=[140, 34])
Z = dict(b0=.2, b1=1.36, wt=1.75, d=1.76, g0=2.56, g1=6.36, belt=8.2, l=11.22, t0=14.9, u0=8.22, wing=13.68, main=19.66, tower=30.3)
XW, YW, XM, YM, XP, YP = 7.72, 30.5, 8.5, 15.3, 12.4, 5.8   # half widths and lengths: wings, main block, pavilion
TX0, TX1, TY = -14.45, -8.05, 3.2                             # tower
WALL = ('llenroc_rockface', (.84, .83, .7)); LIME = ('limestone_smooth', (.9, .95, 1.07)); CREAM = ('paint_smooth', '#d3c288'); DARK = ('metal_dark', (.9, .92, .98)); SEAM = ('standing_seam', '#3b3c3d')
SL = [(.42, .46, .55), (.38, .41, .5), (.46, .49, .56), (.41, .43, .48)]


def build(b):
    b.style(wall='llenroc_rockface', trim=LIME, roof='slate_grey', frame=CREAM, metal=DARK, door=sr.LEAF, gutter=('paint_smooth', '#3a2e2a')); t = WALL[1]; lod = b.lod
    m = b.mass([(-XM, -YM), (XM, -YM), (XM, -YP), (XP, -YP), (XP, YP), (XM, YP), (XM, YM), (-XM, YM), (-XM, TY), (-XM + .44, TY), (-XM + .44, -TY), (-XM, -TY)], Z['main'] - .06, tint=t, name='main block', rough=False)
    [m.walls[i].off() for i in (8, 9, 10)]; v0 = m.v0; ws = b.mass(rect(-XW, -YW, XW, -YM), Z['wing'] - .06, tint=t, name='south wing', rough=False, v0=v0); wn = b.mass(rect(-XW, YM, XW, YW), Z['wing'] - .06, tint=t, name='north wing', rough=False, v0=v0); ws.hide('N'); wn.hide('S'); tw = b.mass(rect(TX0, -TY, TX1, TY), Z['tower'] - .06, tint=t, name='tower', rough=False, v0=v0)
    openings(b, m, ws, wn, tw); stonework(b, m, ws, wn, tw); roofs(b, m, ws, wn); cap(b, tw); doors(b, m, ws, wn, tw); details(b, m, ws, wn, tw)


# ------------------------------------------------------------------ openings
def openings(b, m, ws, wn, tw):
    r = np.random.default_rng(12); K = dict(out=.06); rd = dict(at=(.5,), d=.35, key=(.105, .17, 1.3), side=(.115, .175), imp=(.29, .21, .1), **K); sg = dict(at=(.62,), d=.33, key=(.1, .16, 1.3), side=(.11, .165), imp=(.27, .19, .03), **K)
    W = lambda w, h, head, rise=None, st=None, **k: (sr.RowWindow(w, h, head, rise, stones=st, **k), sr.RowWindow(w, h, head, rise, stones=st, ac=1, **k)); pick = lambda q, p=.14: q[1] if r.random() < p else q[0]
    g = W(1.13, Z['g1'] - Z['g0'], 'segmental', .24, sg); u = W(1.13, 3.08, 'round', None, rd); f = W(1.08, 2.72, 'flat', detail=0); a = W(1.08, 2.32, 'round', None, rd, detail=0); t = W(1.08, 2.1, 'round', None, rd, rows=1, detail=0); base = sr.RowWindow(1.08, Z['b1'] - Z['b0'], 'flat', rows=1, recess=.2)
    split = [sr.Split(1.13, Z['g1'] - Z['g0'], head='segmental', rise=.24, stones=sg, ac=q) for q in (0, 1, 2)]; one, two, lint = sr.LongSill(1.46, (-.5, .5)), sr.LongSill(3.06, (-1.3, -.42, .42, 1.3)), sr.LongSill(1.5, (), h=.24, out=.11)
    P = .8
    def pair(w, x, ground, basement=True):
        for d in (-P, P): w.put(split[int(r.integers(3))] if ground is split else pick(g), x + d, Z['g0']); w.put(pick(u), x + d, Z['u0']); basement and w.put(base, x + d, Z['b0'])
        w.put(two, x, Z['g0']); w.put(two, x, Z['u0'])
    for w, xs, xd, gr in ((ws['E'], (3.6, 8.8), 13.6, g), (wn['E'], (6.4, 11.6), 1.6, split), (ws['W'], (6.4, 11.6), 1.6, g), (wn['W'], (3.6, 8.8), 13.6, g)): [pair(w, x, gr) for x in xs]; w.put(pick(u), xd, Z['u0']); w.put(one, xd, Z['u0'])
    s = ws['S']
    for x in (s.L / 2 - 4.65, s.L / 2 + 4.65): s.put(pick(g), x, Z['g0']); s.put(pick(u), x, Z['u0']); s.put(one, x, [Z['g0'], Z['u0']])
    s.put(base, s.L / 2 + 4.65, Z['b0']); n = wn['N']
    for q in (-1, 1): x = n.L / 2 + q * 3.65; n.put(split[1], x - .97, Z['g0']); n.put(split[int(r.integers(3))], x + .97, Z['g0']); n.put(sr.LongSill(3.4, (-1.45, -.5, .5, 1.45)), x, Z['g0']); n.put(pick(u), n.L / 2 + q * 4.6, Z['u0']); n.put(one, n.L / 2 + q * 4.6, Z['u0']); n.put(base, n.L / 2 + q * 4.6, Z['b0'])
    def bay(w, x, ground=True, low=True):
        if ground: w.put(pick(g), x, Z['g0']); w.put(one, x, Z['g0'])
        if low: w.put(base, x, Z['b0'])
        w.put(pick(f), x, Z['belt'] + .02); w.put(lint, x, Z['l']); w.put(pick(a), x, Z['l']); w.put(pick(t), x, Z['t0']); w.put(one, x, Z['t0'])
    for w, xs in ((m[1], (2.36, 4.73, 7.1)), (m[5], (2.4, 4.77, 7.14)), (m[7], (2.2, 4.84, 7.47, 10.1)), (m[11], (2.0, 4.63, 7.26, 9.9))): [bay(w, x) for x in xs]
    e = m[3]; [bay(e, x) for x in (2.65, 8.95)]; bay(e, 5.8, False, False); bay(m[2], 1.95, False, False); bay(m[4], 1.95, False, False)
    # tower
    w = tw['W']; c = w.L / 2; pr = sr.RowWindow(1.1, 3.1, 'round', None, stones=dict(rd, d=.34)); si = W(1.1, 3.55, 'round', None, rd)[0]; bl = sr.Louvres(1.24, 4.62, stones=dict(rd, d=.36)); eye = sr.Eye(1.02, mat=LIME); two_b = sr.LongSill(3.3, (-1.4, -.47, .47, 1.4)); w.put(pr, [c - .84, c + .84], Z['belt'] + .02); w.put(si, c, 12.74); w.put(one, c, 12.74); w.put(eye, c, 19.58 - .51)
    for q in (tw['S'], tw['N']): x = 3.0 if q is tw['S'] else q.L - 3.0; q.put(pr, x, Z['belt'] + .02); q.put(si, x, 12.74); q.put(one, x, 12.74); q.put(eye, x, 19.58 - .51)
    for q in tw.walls: q.put(bl, [q.L / 2 - .875, q.L / 2 + .875], 23.28); q.put(two_b, q.L / 2, 23.28)
    # doors
    D = lambda w_, h, stones, **k: sr.RowDoor(w_, h, 'round', None, stones=dict(out=.06, **stones), recess=.36, **k); wing = D(2.1, 3.86, dict(at=(.36, .67, .95), d=.52, key=(.17, .27, 1.3), side=(.15, .22), imp=None), fw=.2, panels=((.05, .2), (.27, .72), (.79, .93)), fan=4)
    for w, x in ((ws['E'], 13.6), (wn['E'], 1.6), (ws['W'], 1.6), (wn['W'], 13.6)): w.put(wing, x, Z['d'])
    e.put(D(2.3, 4.36, dict(at=(.31, .59, .87), d=.52, key=(.17, .26, 1.3), side=(.14, .2), imp=None, jamb=5, jw=.45, jh=.3), fw=.17, panels=((.04, .19, 2), (.24, .8, 2), (.85, .955, 2)), fan=3), 5.8, Z['d']); tw['W'].put(D(2.6, 4.42, dict(at=(.31, .585, .87), d=.6, key=(.21, .31, 1.28), side=(.16, .235), imp=None, jamb=5, jw=.46, jh=.31), fw=.28, panels=((.05, .27, 2), (.33, .78, 1, True), (.84, .95, 2)), gl=(2, 2), fan=4), c, 1.82)


# ------------------------------------------------------------------ stone
def stonework(b, m, ws, wn, tw):
    wt = [(-.02, 0), (.1, 0), (.105, .01), (.105, .25), (.07, .31), (0, .34)]; bt = [(-.02, 0), (.105, 0), (.115, .012), (.115, .32), (.1, .335), (0, .345)]; q = Z['wt']; out = {id(ws): 'SEW', id(wn): 'NEW'}
    for x, top, crown, e in ((m, Z['main'], None, 0), (ws, Z['wing'], None, 0), (wn, Z['wing'], None, 0), (tw, Z['tower'], DARK, -.004)):
        sd = out.get(id(x)); sr.course(b, x, wt, q - .34 + e, LIME, sides=sd, lo=1.0, hi=1.8); sr.stone_cornice(b, x, top, crown, sides=sd)
        if x is m or x is tw: sr.course(b, x, bt, Z['belt'] - .345 + e, LIME, over=True, lo=1.1, hi=1.9)
    sr.course(b, tw, [(-.02, 0), (.09, 0), (.1, .012), (.1, .43), (.085, .445), (0, .455)], 21.92 - .455, LIME, over=True, lo=1.1, hi=1.8)
    k = dict(long=.74, short=.5, h=.44, out=.095, cham=.032)
    for x, top, sk in ((ws, Z['wing'], ('N',)), (wn, Z['wing'], ('S',)), (tw, Z['tower'], ())):
        hid = {x[s_].i for s_ in sk}
        for i in range(4):
            if i in hid or (i - 1) % 4 in hid: continue
            sr.quoins(b, x.walls[i - 1], x.walls[i], q, top - 1.47, start=i, **k)
    for i in (0, 1, 3, 4, 6, 7): sr.quoins(b, m.walls[i - 1], m.walls[i], q, Z['main'] - 1.47, start=i, **k)
    for x in (m, ws, wn, tw):
        for w in x.walls:
            if w.on: sr.relief(b, w, -2, q - .35); sr.relief(b, w, q, q + 1.3, amp=.04, edge=.1)


# ------------------------------------------------------------------ roofs
RW = [('g', .06), ('p', .09), ('r', .1), ('p', .08), ('s', .37), ('r', .1), ('p', .09), ('g', .08)]; RP = [('p', .13), ('p', .13), ('r', .15), ('p', .13), ('p', .13), ('p', .13), ('r', .16), ('g', .03)]
CURB = [(-.14, -.03), (.03, -.03), (.05, .0), (.075, .02), (.085, .06), (.085, .12), (.06, .15), (-.14, .17)]
def mansard(b, R, z0, z1, ins, up, rows, skip=(), cuts=None, open_=None, curb=CREAM):
    """Steep slope round R with a wooden roll on top. Returns the outline of the upper roof. open_: the edge that runs into the main block."""
    E, I = offset(R, -ins), offset(R, -up)
    if open_ is not None:
        a, c = open_, (open_ + 1) % 4; E[[a, c], 1] = R[[a, c], 1]; I[[a, c], 1] = R[[a, c], 1]
    sr.slopes(b, E, I, z0, z1, rows, 'slate_grey', skip=skip, hip=curb, hip_r=.075, cuts=cuts, slate=SL, p=.24)
    if b.lod < 2:
        P = I if open_ is None else np.roll(I, -(open_ + 1), 0); b.g.sweep(P, CURB if b.lod == 0 else [(-.1, 0), (.08, 0), (.08, .15), (-.1, .15)], curb, z=z1, closed=open_ is None, caps=False)
        b.g.sweep(P, [(-.2, .165), (.1, .15), (.1, .175), (-.2, .2)], DARK, z=z1, closed=open_ is None, caps=False, bevel=0)
    return E, I


def roofs(b, m, ws, wn):
    f = Z['wing'] + .04; z1 = 15.96; hood = sr.RowWindow(.88, 1.42, 'round', rows=1, fw=.05, recess=.1); gab = sr.RowWindow(.88, 1.42, 'round', rows=1, fw=.05, recess=.12); C = dict(depth=1.0, cream=CREAM, top=('zinc', (.8, .82, .85)))
    HB = [(-.62, -.3), (.62, -.3), (.62, 1.35), (.4, 1.75), (-.4, 1.75), (-.62, 1.35)]; EB = [(-.46, -.3), (.46, -.3), (.5, .9), (.3, 1.25), (-.3, 1.25), (-.5, .9)]
    big = lambda w, u: sr.hooded(b, w.F.at(u, f, -.1), hood, w=1.34, eave=.98, rise=.67, ear=.2, **C); ped = lambda w, u: sr.pedimented(b, w.F.at(u, f, -.1), gab, w=1.4, eave=1.22, pitch=36, ov=.17, sill=.03, **C); eye = lambda w, u: sr.oculus(b, w.F.at(u, f, -.08), r=.36, cy=.7, hood=.66, w=1.36, depth=.9, cream=CREAM, top=C['top'], keys=0)
    D = {id(ws): dict(E=((3.6, big), (8.8, ped), (13.6, eye)), W=((1.6, big), (6.4, ped), (11.6, big)), S=((XW - 4.65, big), (XW + 4.65, big))), id(wn): dict(E=((1.6, big), (6.4, ped), (11.6, big)), W=((3.6, big), (8.8, ped), (13.6, big)), N=((XW - 4.65, big), (XW + 4.65, big)))}
    for x, op in ((ws, 2), (wn, 0)):
        R = x.R; E = offset(R, .1); E[[op, (op + 1) % 4], 1] = R[[op, (op + 1) % 4], 1]; cuts = {}
        for side, L in D[id(x)].items():
            w = x[side]; cuts[w.i] = [sr.foot(E, w.i, w.xy(u), EB if fn is eye else HB) for u, fn in L]; [fn(w, u) for u, fn in L]
        e = x['S' if x is ws else 'N']; cuts[e.i].append(sr.foot(E, e.i, e.xy(XW), [(-1.02, -.3), (1.02, -.3), (1.02, 3), (-1.02, 3)])); E, I = mansard(b, R, f - .01, z1, -.1, 1.12, RW, skip=(op,), cuts=cuts, open_=op)
        up = offset(I, .1); y0, y1 = (up[0, 1], -YM) if x is ws else (YM, up[2, 1]); up = rect(up[0, 0], y0, up[1, 0], y1); make_roof(b, x, 'hip', 17.4, ring=up, gables=[op], z=z1 + .1, overhang=0, verge=0, mat=SEAM, eave=None, join=False, rows=False, cap=SEAM)
    # main block: low metal hip behind the cornice
    zm = Z['main'] + .03; X, Y = XM + .42, YM + .42; make_roof(b, m, 'hip', {0: 23.6, 2: 23.6, 1: 18.3, 3: 18.3}, ring=rect(-X, -Y, X, Y), z=zm, overhang=0, verge=0, mat=SEAM, eave=None, join=False, rows=False, cap=SEAM); mz = lambda x: zm + (X - abs(x)) * math.tan(rad(18.3))
    # pavilion
    w = m[3]; F = lambda u, o=-.1: w.F.at(u, zm + .02, o); R = rect(-2., -YP, XP, YP); E = offset(R, .08); PB = [(-.78, -.3), (.78, -.3), (.78, 1.5), (0, 2.15), (-.78, 1.5)]; OB = [(-.44, .1), (.44, .1), (.5, .95), (.3, 1.3), (-.3, 1.3), (-.5, .95)]; cuts = {1: [sr.foot(E, 1, w.xy(5.8), PB)] + [sr.foot(E, 1, w.xy(u), OB) for u in (2.76, 8.84)]}; d = dict(r=.33, cy=.72, hood=.56, w=1.0, ear=.17, cream=CREAM, top=C['top'], keys=0, foot=False)
    sr.pedimented(b, F(5.8), sr.RowWindow(.92, 1.5, 'round', rows=1, fw=.05, recess=.12), w=1.62, eave=1.4, pitch=31, ov=.2, sill=.04, **dict(C, depth=1.1)); scrolls(b, F(5.8), .81, 1.12)
    for u in (2.76, 8.84): sr.oculus(b, F(u, -.2), depth=.8, **d)
    for i in (2, 4): q = m[i]; u = 1.75 if i == 2 else q.L - 1.75; cuts[{2: 0, 4: 2}[i]] = [sr.foot(E, {2: 0, 4: 2}[i], q.xy(u), OB)]; sr.oculus(b, q.F.at(u, zm + .02, -.2), depth=.8, **d)
    E, I = mansard(b, R, zm, 21.75, -.08, 1.12, RP, skip=(3,), cuts=cuts); up = offset(I, .1); make_roof(b, m, 'hip', {0: 22.5, 2: 22.5, 1: 30, 3: 24}, ring=up, z=21.94, overhang=0, verge=0, mat=SEAM, eave=None, join=False, rows=False, cap=SEAM)
    # gabled dormers of the main block: one a side to the east, one large stone-fronted a side to the west with two round ones
    zf = zm - .02; gw = sr.RowWindow(.98, 1.55, 'round', rows=1, fw=.05, recess=.12)
    for i, y in ((1, -9.1), (5, 9.1)): q = m[i]; sr.pedimented(b, q.F.at(abs(y - q.p0[1]), zf, -.12), gw, w=1.72, eave=1.6, pitch=32, ov=.24, sill=.08, back=6.6, **dict(C, depth=5.4)); scrolls(b, q.F.at(abs(y - q.p0[1]), zf, -.12), .86, 1.25)
    for i, y in ((7, 9.2), (11, -9.2)): west(b, m[i], abs(m[i].p0[1] - y), y, zf, C)
    # chimneys
    L = [(.16, .1, 'trim'), (.13, .03, 'wall'), (.16, .15, 'trim'), (.13, .06, 'wall'), (.19, .21, 'trim')]
    for x in (-3.55, 3.55):
        for y in (-14.92, 14.92): sr.stack(b, x, y, 2.05, 1.05, Z['main'] - .1, 23.55, mat=WALL, trim=LIME, layers=L, plinth=.8, blind_h=1.4)
    for y in (-30.02, 30.02): sr.stack(b, 0, y, 1.95, .98, Z['wing'] - .1, 18.16, mat=WALL, trim=LIME, layers=L, plinth=.62)
    if b.lod < 2:   # roof lights, hatch, vents
        g = b.g; k = 17.4
        def light(x, y, z, w=1.1, h=1.0, pitch=k): s = 1 if x > 0 else -1; F_ = Frame((x, y, z), (0, s, 0), (-s * math.cos(rad(pitch)), 0, math.sin(rad(pitch)))); g.box(-w / 2, w / 2, -h / 2, h / 2, -.05, .13, DARK, F=F_, bevel=.01, skip='d'); g.glass(rect(-w / 2 + .07, -h / 2 + .07, w / 2 - .07, h / 2 - .07), .133, (w - .14, h - .14), F=F_, org=(-w / 2 + .07, -h / 2 + .07), lit=.3)
        wz = lambda x: z1 + .1 + (XW - 1.02 - abs(x)) * math.tan(rad(k)); [light(x, y, wz(x)) for x, y in ((-2.6, 21.4), (-.9 - .5, 25.8), (4.2, 23.6))]; g.box(-1.9, -.9, -17.9, -16.9, wz(1.4) - .3, wz(1.4) + .5, ('metal_panel_light', '#d8d8d2'), bevel=.03)
        for x, y in ((4.4, -3.2 - 4.6), (-1.6, 3.4), (-1.2, -6.4)): g.lathe([(.14, -.3), (.14, .45), (.24, .47), (.24, .56), (0, .7)], ('copper_brown', (.7, .7, .7)), Frame((x, y, mz(x))), seg_=12)


def scrolls(b, F, a, h):
    """Carved consoles at both sides of a gabled dormer, a rosette at the foot."""
    if b.lod: return
    g = b.g
    for s in (-1, 1):
        P = np.concatenate([[(0, 0), (.24, 0)], pf.curve((.27, .05), (.2, .36), .5, 6), pf.curve((.19, .38), (.05, h), -.42, 6), [(0, h)]]) * [s, 1] + [s * (a - .01), 0]; g.plate(ccw(P), -.12, .015, CREAM, F=F, back=True, smooth=50, bevel=.012); g.lathe([(.1, .012), (.095, .035), (.05, .045), (.03, .03), (0, .05)], CREAM, F.at(s * (a + .125), .15, 0), seg_=14); g.lathe([(.05, .012), (.045, .03), (0, .035)], CREAM, F.at(s * (a + .05), h - .1, 0), seg_=10)


def west(b, w, u, y, z, C):
    """Large dormer on the slope side: stone front with quoins, steep hipped roof to 23.9, small round lucarnes at both sides."""
    g = b.g; lod = b.lod; h = 1.8; F = w.F.at(u, z, -.05); st = dict(at=(.5,), d=.33, key=(.1, .16, 1.3), side=(.11, .165), imp=(.27, .2, .1), out=.05); win = sr.RowWindow(1.0, 1.62, 'round', rows=1, fw=.06, recess=.16)
    d = b.mass([w.xy(u - 1.12, -.05), w.xy(u + 1.12, -.05), w.xy(u + 1.12, -5.2), w.xy(u - 1.12, -5.2)][::1], z + h, z - .4, wall=WALL, name='dormer', rough=False); d.is_part = True; d.walls[2].off(); fr = d.walls[0]; fr.mat = 'llenroc_rockface'; d.walls[1].mat = d.walls[3].mat = 'slate_grey'; fr.put(sr.RowWindow(1.0, 1.55, 'round', rows=1, fw=.06, recess=.16, stones=st), fr.L / 2, z + .1); sr.quoins(b, d.walls[3], d.walls[0], z + .02, z + h, long=.4, short=.24, h=.3, out=.05, amax=.05); sr.quoins(b, d.walls[0], d.walls[1], z + .02, z + h, long=.4, short=.24, h=.3, out=.05, bmax=.05)
    x0 = w.xy(u, .42)[0]; R = rect(x0, y - 1.72, x0 + 6.4, y + 1.72); sl = make_roof(b, d, 'hip', 54, ring=R, z=z + h - .02, overhang=0, verge=0, mat='slate_grey', eave=None, join=False, cap=('zinc', (.9, .92, .95)))
    if lod < 2: g.sweep(R[[3, 0, 1, 2]], [(-.3, -.14), (.02, -.14), (.03, -.1), (.07, -.06), (.08, .0), (-.02, .05)], CREAM, z=z + h, turn=5)
    G = w.F.at(u, z + h - .1, .38); a, r = 1.78, .98; k = r / a   # pediment across the hipped end
    g.plate([(-a, 0), (a, 0), (0, r)], -.6, -.12, CREAM, F=G, bevel=.01); g.sweep([(a + .12, -.12 * k), (0, r), (-a - .12, -.12 * k)], [(-.22, -.14), (-.2, .0), (-.1, .04), (-.05, .12), (.0, .14), (.04, .2), (.08, .21), (.08, -.6)][::-1] if lod == 0 else [(-.2, -.1), (-.1, .1), (.08, .2), (.08, -.6)][::-1], CREAM, F=G, turn=5, bevel=.004)
    if lod < 2:
        for s in (-1, 1): g.box(*sorted((s * 1.05, s * (a + .16))), -.2, -.02, -.5, .2, CREAM, F=G, bevel=.014)
        g.plate([(-.1, r - .32), (.1, r - .32), (.13, r + .16), (-.13, r + .16)], -.1, .27, CREAM, F=G, bevel=.015)
        for s in (-1, 1): g.plate(np.concatenate([[(0, 0), (.05, 0)], pf.curve((.06, .03), (.32, .34), -.4, 5), [(.32, .4), (0, .4)]]), -.07, .07, CREAM, F=G * Frame((s * .98, -.6, -.42), (0, 0, 1), (0, 1, 0)), back=True, smooth=50, bevel=.01)
    for s in (-1, 1): sr.oculus(b, w.F.at(u + s * 2.75, z, -.1), r=.3, cy=.56, hood=.54, w=1.1, depth=1.9, cream=CREAM, top=C['top'], keys=0, foot=False)


# ------------------------------------------------------------------ tower cap
def cap(b, tw):
    g = b.g; lod = b.lod; c = arr([(TX0 + TX1) / 2, 0]); z0, z1 = Z['tower'] + .05, 38.35; E = rect(-3.3, -3.3, 3.3, 3.3) + c; I = rect(-.95, -1.62, .95, 1.62) + c; rows = [('s', .405), ('p', .026), ('r', .034), ('s', .14), ('p', .024), ('r', .03), ('s', .341)]; HIP = ('zinc', (.95, .97, 1.0))
    g.prism(offset(tw.R, .5), Z['tower'] - .02, Z['tower'] + .04, DARK, bevel=.01, bottom=True); sr.slopes(b, E, I, z0, z1, rows, 'slate_grey', hip=HIP, hip_r=.07, slate=[(.36, .39, .47), (.33, .36, .43), (.4, .42, .49)], p=.24)
    if lod == 0: g.sweep(E, [(-.02, -.02), (.1, -.02), (.1, .03), (-.03, .1)], HIP, z=z0, closed=True)
    # lucarnes: drums that stand out level from the slope
    for i, (F, T, S) in enumerate(sr.slope_faces(E, I, z0, z1)):
        x = F.A[0]
        for u, z in (((0, 36.35),) if i in (0, 2) else ((-.97, 34.85), (.97, 34.85), (0, 37.05))):
            v = (z - z0) / F.A[1][2]; p = F.p((T[1][0] / 2 + u, v, 0)); lucarne(b, Frame(p + Frame(p, x, (0, 0, 1)).A[2] * .3, x, (0, 0, 1)))
    # curb, deck and ironwork
    zd = 38.85; Q = offset(I, .02); g.sweep(Q, [(-.05, -.04), (.13, -.04), (.17, .0), (.17, .1), (.09, .13), (.07, .2), (.07, .38), (.1, .42), (.16, .44), (.16, .5), (-.05, .52)] if lod == 0 else [(-.05, -.04), (.16, -.04), (.08, .2), (.15, .5), (-.05, .5)], DARK, z=z1, closed=True); make_roof(b, tw, 'hip', 24, ring=offset(I, .05), z=zd, overhang=0, verge=0, mat=DARK, eave=None, join=False, rows=False, cap=None)
    if lod == 2: [g.box(p[0] - .06, p[0] + .06, p[1] - .06, p[1] + .06, zd, zd + 2.9, 'iron_black') for p in I]; return
    K = offset(I, .02); iron = 'iron_black'; [g.tube([(*p, zd + h) for p in K], .016, iron, closed=True, n=6 if lod == 0 else 3) for h in (.2, .44)]
    def crest(p):
        p.tube([(0, 0, .02), (0, 0, .7)], .015, iron, n=6); p.lathe([(.0, .62), (.045, .7), (.012, .8), (0, .98)], iron, seg_=6 if p.lod == 0 else 3, bevel=0)
        if p.lod == 0:
            p.lathe([(0, .02), (.04, .06), (.05, .1), (.03, .14), (0, .16)], iron, seg_=8, bevel=0); t = np.linspace(0, 1.55 * math.pi, 9)
            for s in (-1, 1): p.tube([(s * (.015 + .1 * math.sin(a * .5) * (1 - .3 * a / 5)), 0, .5 + .085 * math.cos(a) - .05) for a in t], .01, iron, n=5); p.ball((s * .11, 0, .5), .022, iron, n=6)
    def spike(p): p.lathe([(.05, 0), (.11, .03), (.1, .08), (.2, .16), (.23, .26), (.19, .36), (.08, .42), (.07, .46), (.15, .52), (.17, .6), (.13, .68), (.055, .74), (.05, .95), (.032, 1.25), (.032, 1.32), (.07, 1.36), (.07, 1.42), (.028, 1.46), (.026, 2.0), (.055, 2.05), (.055, 2.1), (.022, 2.14), (.014, 2.75), (.0, 3.2)], iron, seg_=10 if p.lod == 0 else 5, bevel=0, smooth=50)
    q, s = b.cached('crest', crest), b.cached('spike', spike)
    for i in range(4):
        a, d = K[i], K[(i + 1) % 4]; n = 7 if i % 2 else 3; t = math.degrees(math.atan2(*(d - a)[::-1])); [g.merge(q, Frame((*lerp(a, d, k / (n + 1)), zd)).turn(t)) for k in range(1, n + 1)]; g.merge(s, Frame((*a, zd - .02)))


def lucarne(b, G):
    g = b.g; lod = b.lod; c = CREAM; r = .27
    if lod == 2: g.lathe([(.46, -.5), (.46, 0), (0, 0)], c, G, seg_=6, bevel=0); return
    g.lathe([(.44, -1.0), (.44, -.12), (.5, -.1), (.52, -.05), (.5, .0), (.44, .02), (.42, .05), (.37, .05), (.35, .01), (.31, -.01), (r, -.03), (r, -.2)] if lod == 0 else [(.46, -.9), (.46, .02), (r, .02), (r, -.1)], c, G, seg_=28 if lod == 0 else 8, bevel=0, smooth=40); g.glass(circle(0, 0, r + .01, 20 if lod == 0 else 6), -.13, (2 * r, 2 * r), F=G, org=(-r, -r), lit=.05)
    if lod == 0: g.lathe([(.56, -.95), (.57, -.12), (.53, -.08)], ('zinc', (.7, .72, .78)), G, seg_=20, a0=-10, a1=190, bevel=0); [g.ball((.56 * math.cos(rad(a)), .56 * math.sin(rad(a)), -.06), .062, c, G, n=9) for a in (90, 200, -20)]


# ------------------------------------------------------------------ stairs, lamps, names
def doors(b, m, ws, wn, tw):
    dark = ('granite_grey', (.46, .47, .5)); worn = ('sandstone_buff_smooth', (.55, .6, .68)); e = m[3]; sr.straight_stair(b, e, 5.8, Z['d'], width=2.75, n=10, run=.31, stone_=LIME, tread=dark, wallm=WALL, posts='ball')
    for w, u in ((ws['E'], 13.6), (wn['E'], 1.6)): sr.straight_stair(b, w, u, Z['d'], width=2.55, n=10, run=.3, stone_=LIME, tread=dark, wallm=WALL, posts=None, cheek=.34, rail=True, open_under=1 if w.m is wn else -1)
    for w, u in ((ws['W'], 1.6), (wn['W'], 13.6)): sr.straight_stair(b, w, u, Z['d'], width=2.4, n=9, run=.3, stone_=('bluestone_smooth', (.95, .92, .82)), tread=worn, wallm=WALL, posts=None, cheek=.36, rail=True)
    w = tw['W']; sr.straight_stair(b, w, w.L / 2, 1.82, width=3.1, n=9, run=.36, stone_=LIME, tread=worn, wallm=WALL, posts='ball', cheek=.4, landing=.6)
    for w, u in ((ws['E'], 13.6), (wn['E'], 1.6), (ws['W'], 1.6), (wn['W'], 13.6)): sr.lantern(b, w.F.at(u, 5.86, .1), .62, .22, chains=False)
    sr.lantern(b, e.F.at(5.8, 6.25, .1), 1.2, .75)


def details(b, m, ws, wn, tw):
    white = ('paint_smooth', '#eceae3'); up = Z['wing'] - 1.36; um = Z['main'] - 1.36
    for w, u in ((ws['E'], 6.25), (ws['W'], 9.0)): w.text('McGRAW HALL', u, 7.3, h=.27, font='sans', mat=white, raised=.03, out=.075); w.text('HISTORY AND GOVERNMENT', u, 6.98, h=.135, font='sans', mat=white, raised=.02, out=.075)
    e = m[3]; e.text('ANTHROPOLOGY', 5.8 + 2.1, 7.2, h=.155, font='sans', mat=white, raised=.02, out=.075); tw['W'].text('141', tw['W'].L / 2 - 2.35, 4.9, h=.16, font='sans', mat=white, raised=.02, out=.075)
    if b.lod < 2: p = b.part(); p.plate(rect(-.93, 0, .93, .56), -.02, .06, LIME, bevel=.014 if b.lod == 0 else 0); b.g.merge(p, e.F.at(5.8, 6.9))
    pipes = [(ws['E'], 6.2), (wn['E'], 9.0), (ws['W'], 9.0), (wn['W'], 6.2)]; [sr.pipe(b, w, u, up, r=.055) for w, u in pipes]; [sr.pipe(b, x, x.L / 2 + .15, up, r=.06) for x in (ws['S'], wn['N'])]; [sr.pipe(b, m[i], u, um, r=.06, out=.16) for i, u in ((1, m[1].L - .2), (5, .2), (7, m[7].L - .2), (11, .2))]
    if b.lod: return
    g = b.g; red = ('paint_smooth', '#a02a20'); g.lathe([(.17, .02), (.17, .07), (.13, .1), (.04, .13), (0, .13)], red, e.F.at(5.8 - 4.45, 3.3, .02), seg_=20)   # alarm bell and fire connection seen in photograph 02
    G = e.F.at(5.8 + 4.4, .95, 0); g.box(-.24, .24, -.13, .13, .02, .06, 'bronze_patina', F=G, bevel=.01); [g.lathe([(.05, .05), (.05, .17), (.075, .18), (.075, .24), (0, .24)], ('bronze_patina', (1.6, 1.35, .9)), G.at(q, 0, 0), seg_=12) for q in (-.12, .12)]; g.box(-.2, .2, -.14, .14, .02, .05, 'bronze_patina', F=e.F.at(5.8 + 1.62, 3.45), bevel=.008)
    # ramp rail along the south wing's quad side
    w = ws['E']; P = [w.xy(-.6, 1.5), w.xy(1.2, 1.5), w.xy(9.6, 1.5)]; Q = [(*p, b.ground(*p) + .02) for p in P]; b.railing(Q, h=.95, step=0, post=1.7, r=.022, rails=(.5,))
