"""Day Hall, 1947 (Frederick L. Ackerman). Five flat stone boxes of different heights round a square court. Stripped classical, limestone slabs.

STUDY. Local metres (rotation 2.52), z 0 = ground on the north and west. L = lidar planes, P = photographs in data/refs/day-hall.
Blocks (L), wall planes and parapet: NORTH-EAST x 10.98..22.15, y 7.05..26.54, five storeys, 17.05.  NORTH x -22.33..10.98, y 9.18..24.47, four, 13.85.
  WEST x -25.41..-10.8, y -12.17..9.93, three, 10.55.  EAST x 9.98..24.51, y -11.69..9.9, three, 10.55.  SOUTH x -22.5..21.41, y -25.67..-11.46, two, 7.45.
Storeys 3.03 m: window sills at 0.98 + 3.03 k, heads at 2.86 + 3.03 k. Ground: 0 north and west, -1.5 along the south, +3.5 on East Avenue.
System (P 04, straight on): pilaster strips 1.12 wide, 9 cm proud, every 4.32 m, breaking through the parapet as fluted blocks with three channels in
  two tiers. Between them slabs the full width of the bay, jointed at every sill and head. Tooled ashlar on the corners.
WEST side: west block 5 pilasters, 4 bays: one window 1.40 wide (3 lights by 4) above, pairs of 0.97 (2 by 4) on the ground floor.
  North block 4 pilasters, 3 bays: 0.96, 1.32, 0.96; the middle one over the door, EDMUND EZRA DAY HALL, two seals on the inner pilasters, three steps.
  South block 4 pilasters, 3 bays: 1.0, 1.37, 1.0; plain door in the middle under DAY HALL ADMINISTRATION in metal letters.
SOUTH side (P 02): 9 pilasters, 8 bays of pairs on both floors; a double window in the ashlar at the ends.
EAST side (P 08): north-east block 4 pilasters, 3 bays, middle bay a pair over the main entrance with the same name and seals; ashlar and DAY HALL
  ADMINISTRATION at the north end. East block like the west one.
NORTH side and COURT: no photograph. North side drawn with the same system (6 bays and 2 bays), the court with plain walls and single windows."""
from kit import *
from kit.core import *
import kit_ext.quad_south as qs
INFO = dict(slug='day-hall', name='Day Hall', osm=[7814453], year=1947, old=False, corner='sw')

LS, ASH = ('limestone_smooth', '#fff8ec'), ('limestone_ashlar', '#fbf4e6'); FR = ('paint_smooth', '#c9cac6'); BLACK = ('metal_dark', '#1d1c1c'); BRASS = ('metal_panel_light', '#b0905a')
SILL, HEAD, ST = .98, 2.86, 3.03; PW, BAY, OUT = 1.12, 4.32, .09; T = .03      # T: slab thickness in front of the backing wall
OUT = .07
P10 = 17.05, 13.85, 10.55, 10.55, 7.45


def win(w): return Window(w, HEAD - SILL, kind='sash', lights=(3 if w > 1.2 else 2, 2), recess=.15, fw=.045, bar=.02, frame=FR, sill=None, reveal=LS)
WIDE, MID, NARROW, SMALL = win(1.40), win(1.34), win(.97), win(1.0)


def facade(b, w, us, bays, top, rows, side=(0, None), skip=(), base=None):
    """us: pilaster centres. bays: for every bay a list per storey of window lists [(offset, window)]. rows: storeys to draw. side: ashlar from .. to at both ends."""
    g = b.g; F = w.F; L = w.L; h = PW / 2; lo = w.z0; lod = b.lod; e0, e1 = us[0] - h, us[-1] + h; par = top - .17
    for i in range(len(us) - 1):
        c = (us[i] + us[i + 1]) / 2
        for k in rows:
            for du, op in bays[i][min(k, len(bays[i]) - 1)] if (i, k) not in skip else (): w.put(op, c + du, SILL + ST * k)
    if lod == 2:
        for u in us: g.box(u - h, u + h, lo, top + .1, 0, OUT + T, LS, F=F, bevel=0, skip='d'); g.box(u - h + .08, u + h - .08, top + .1, top + .42, -.3, OUT + T, LS, F=F, bevel=0, skip='')
        return
    V = [lo] + [z for k in range(max(rows) + 1) for z in (SILL + ST * k, HEAD + ST * k)] + [par]
    gr = [b.ground(*w.xy(u, .5)) for u in np.linspace(0, L, 9)]; low = min(gr) - .5
    # slabs between the pilasters
    for i in range(len(us) - 1):
        u0, u1 = us[i] + h, us[i + 1] - h; c = (u0 + u1) / 2
        for j, (v0, v1) in enumerate(zip(V[:-1], V[1:])):
            v0 = max(v0, low)
            if v1 - v0 < .05: continue
            k = (j - 1) // 2; hole = j % 2 == 1; ops = [(c + du, op.w) for du, op in (bays[i][min(k, len(bays[i]) - 1)] if hole and k in rows and (i, k) not in skip else [])]
            if hole and ops:
                x = u0
                for cu, ww in ops: qs.slab(g, F, x, cu - ww / 2, v0, v1, T, mat=LS); x = cu + ww / 2
                qs.slab(g, F, x, u1, v0, v1, T, mat=LS)
            elif (i, k) in skip and hole: continue
            else:
                kk = j // 2; above = [(c + du, op.w) for du, op in (bays[i][min(kk, len(bays[i]) - 1)] if kk in rows and j < len(V) - 2 and (i, kk) not in skip else [])]; last = j == len(V) - 2
                qs.slab(g, F, u0, u1, v0, v1, T, mat=LS, stain=.7 if last else .55 if above else 0, w=.62 if v1 > top - 5 else .4, ends=None if last or not above else [q for cu, ww in above for q in (cu - ww / 2 - .03, cu + ww / 2 + .03)], top=.5 if last else .12)
        for k in rows:      # thin metal sills
            if (i, k) in skip: continue
            for du, op in bays[i][min(k, len(bays[i]) - 1)]: g.box(c + du - op.w / 2 - .05, c + du + op.w / 2 + .05, SILL + ST * k - .035, SILL + ST * k + .004, -.14, T + .035, FR, F=F, bevel=.004, skip='d' if lod == 0 else 'dlr')
    # pilaster strips, their stones jointed like the wall
    for u in us:
        for v0, v1 in zip(V[:-1], V[1:]):
            v0 = max(v0, low)
            if v1 - v0 > .05 and v1 < top - 2.6: qs.slab(g, F, u - h, u + h, v0, v1, T + OUT, mat=LS, joint=.002, w=.55 if v1 > top - 5 else .38, stain=.3 if g.rng.random() < .5 else 0)
        flutes(b, F, u, max(v0_ for v0_ in V if v0_ < top - 2.5), top)
    # tooled ashlar at the ends, coping
    for a, c in ((side[0], e0), (e1, L if side[1] is None else side[1])):
        if c - a > .05: g.box(a, c, low, par, 0, T - .004, ASH, F=F, bevel=.006, skip='db', tint=(.88, .86, .83), w=.4)
    E = [side[0]] + [q for u in us for q in (u - h, u + h)] + [L if side[1] is None else side[1]]
    for a, c in zip(E[0::2], E[1::2]):
        if c - a > .03: qs.copings(g, F, a, c, par, .17, -.32, T + .035, LS, 1.6, tint=.72, w=.75)


def flutes(b, F, u, v0, top):
    """Head of a pilaster: three channels in two tiers, narrower block above the parapet."""
    g = b.g; h = PW / 2; z0, zf = 0, T + OUT; t = top + .16; t2 = top + .47; m = LS; r = g.rng; w = .55; tn = .9 - .1 * r.random()
    if b.lod: g.box(u - h, u + h, v0, t, z0, zf, m, F=F, skip='d', tint=.9); g.box(u - h + .1, u + h - .1, t, t2, -.34, zf, m, F=F, skip='f', tint=.8); return
    cw, gap = .305, .045; cs = [u + (i - 1) * (cw + gap) for i in range(3)]
    def ch(c, w_, a, e): return Polygon(np.r_[[(c - w_ / 2, a), (c + w_ / 2, a)], [(c + w_ / 2 * math.cos(q), e + w_ / 2 * math.sin(q)) for q in np.linspace(0, math.pi, 9)]])
    out = shapely.unary_union([Polygon(rect(u - h, v0, u + h, t)), Polygon(rect(u - h + .1, t - .01, u + h - .1, t2))])
    for c in cs: out = out.difference(Polygon(rect(c + cw / 2 + .01, t2 - .045, c + cw / 2 + gap - .01, t2 + .1))) if c < u + .2 else out
    a = v0 + .25; A = [ch(c, cw, a, t2 - .36 if i == 1 else t - .2) for i, c in enumerate(cs)]; B = [ch(c, cw - .05, a, t - 1.02) for c in cs]
    g.plate(out.difference(shapely.unary_union(A)), zf - .02, zf, m, F=F, bevel=.008, tint=tn, w=w); g.plate(shapely.unary_union(A).buffer(.004).difference(shapely.unary_union(B)), zf - .042, zf - .018, m, F=F, bevel=.01, tint=tn * .98, w=w)
    g.plate(shapely.unary_union(B).buffer(.004), z0, zf - .04, m, F=F, bevel=0, sides=False, tint=tn * .95, w=.6)
    g.plate(out, z0, zf - .02, m, F=F, front=False, tint=tn, w=w); g.box(u - h + .1, u + h - .1, t - .02, t2, -.34, 0, m, F=F, bevel=.01, skip='uf', tint=tn * .8, w=.8); g.box(u - h, u - h + .1, t - .02, t, z0 - .3, z0, m, F=F, bevel=0, skip='uf', tint=tn * .8); g.box(u + h - .1, u + h, t - .02, t, z0 - .3, z0, m, F=F, bevel=0, skip='uf', tint=tn * .8)


def seal(b, F, d=.8, portrait=True):
    """Bronze-red medallion with raised letters."""
    g = b.g; R = d / 2; red = ('metal_panel_light', '#7c4038'); pale = ('metal_panel_light', '#b7aca4'); vio = ('metal_panel_light', '#8b7385')
    if b.lod: g.prism(circle(0, 0, R, 16), 0, .03, red, F=F); return
    g.lathe([(R, 0), (R, .035), (R - .012, .045), (R - .02, .034)], pale, F=F, seg_=48, bevel=0); g.lathe([(R - .02, .034), (R - .1, .034)], red, F=F, seg_=48, bevel=0); g.lathe([(R - .1, .034), (R - .105, .046), (R - .117, .046), (R - .122, .03)], pale, F=F, seg_=48, bevel=0); g.lathe([(R - .122, .03), (R - .19, .03)], vio, F=F, seg_=40, bevel=0); g.lathe([(R - .19, .03), (R - .195, .044), (R - .205, .044), (R - .21, .022), (0, .022)], pale, F=F, seg_=40, bevel=0)
    f = F.at(0, 0, .033); qs.ringtext(g, f, 'CORNELL UNIVERSITY', R - .06, .052, 90, pale, .011); qs.ringtext(g, f, 'FOUNDED A.D. 1865' if portrait else 'FOUNDED BY EZRA CORNELL', R - .06, .052 if portrait else .044, 270, pale, .011, inward=True)
    q = q_ = F.at(0, 0, .022)
    if portrait:   # a bearded head in profile, looking right
        k = d / .8; P = lambda q: arr(q) * k
        for q, z0, z1, bv in ((circle(-.012, .045, .062, 18), 0, .026, .012), (arr([(-.075, -.13), (-.02, -.055), (.03, -.075), (.07, -.13)]), 0, .02, .01), (arr([(-.055, -.05), (.02, -.05), (.03, .02), (-.05, .02)]), 0, .02, .008), (arr([(.03, .045), (.062, .03), (.05, .062)]), .004, .022, .004), (arr([(.0, .02), (.055, .012), (.06, -.05), (.035, -.09), (.0, -.05)]), .002, .032, .01), (arr([(-.075, .06), (-.03, .118), (.03, .112), (.045, .078), (-.04, .07)]), .004, .034, .01)): g.plate(P(q), z0, z1, pale, F=q_, bevel=bv)
        g.ball((-.02 * k, .03 * k, .022), .016 * k, pale, F=q_, n=8)
    else:
        sh = arr([(-.095, .11), (.095, .11), (.095, 0), (.06, -.08), (0, -.125), (-.06, -.08), (-.095, 0)]) * (d / .8); g.plate(sh, 0, .014, pale, F=q, bevel=.006); g.plate(rect(-.075, .015, .075, .09), .012, .022, red, F=q, bevel=.004); g.plate(rect(-.004, .02, .004, .085), .02, .027, pale, F=q, bevel=0); g.plate(rect(-.05, -.075, .05, -.01), .012, .02, vio, F=q, bevel=.004)


def portal(b, w, u, v, W, H, name=True, wide=False):
    """Door recess: fluted splayed jambs, grooved metal lintel, name panel, seals, black metal doors."""
    g = b.g; F = w.F.at(u, v, 0); D = 1.05; dw = W - 1.15 if not wide else W - .7; p = Polygon(rect(-W / 2, 0, W / 2, H))
    w.hole(rect(-W / 2, 0, W / 2, H), .06, LS, u, v)
    if b.lod == 2: g.glass(rect(-W / 2, 0, W / 2, H), .02, (W, H), F=F, org=(-W / 2, 0), lights=(3, 1), bar=.1, frame=.2, color='#1d1c1c'); return
    s = W / 2 - dw / 2 - .28      # how far the jambs lean in
    fl = [(-W / 2, 0, -.05), (W / 2, 0, -.05), (W / 2 - s, 0, -D), (-W / 2 + s, 0, -D)]; g.face(fl, 'bluestone_smooth', F=F); g.face([(x, H, z) for x, _, z in fl][::-1], ('metal_dark', '#57585a'), F=F); g.face([(-W / 2 + s, 0, -D), (W / 2 - s, 0, -D), (W / 2 - s, H, -D), (-W / 2 + s, H, -D)], LS, F=F, tint=.95)
    for sg in (-1, 1):      # three hollows with scalloped tiers
        a, c = arr([sg * W / 2, -.05]), arr([sg * (W / 2 - s), -D]); d = c - a; L = float(np.hypot(*d)); d /= L; fx = Frame(F.p((a[0], 0, a[1])), F.v((d[0], 0, d[1])) * (1 if sg < 0 else 1), F.v((0, 1, 0))) if sg < 0 else Frame(F.p((c[0], 0, c[1])), -F.v((d[0], 0, d[1])), F.v((0, 1, 0)))
        if b.lod: g.face([(0, 0, 0), (L, 0, 0), (L, H, 0), (0, H, 0)], LS, F=fx); continue
        g.box(0, L, 0, .24, -.1, .05, LS, F=fx, bevel=.008, tint=.92, w=.6); n = 3; ww = (L - .16) / n
        for i in range(n):
            x0 = .08 + ww * i; tiers = np.linspace(.24, H, 7)
            for j in range(6):
                y0, y1 = tiers[j], tiers[j + 1]; pts = [(x0 + ww * .5 * (1 - math.cos(q)) + .012 * math.cos(q), 0, -.055 * math.sin(q) - .006 * j) for q in np.linspace(0, math.pi, 8)]
                g.skin([[(x, y0 + (0 if j == 0 else .07 * math.sin(math.pi * k_ / 7)), z) for k_, (x, _, z) in enumerate(pts)], [(x, y1 + (.07 * math.sin(math.pi * k_ / 7) if j < 5 else 0), z) for k_, (x, _, z) in enumerate(pts)]], LS, F=fx, closed=False, smooth=60, tint=.97 - .05 * (i == 1), w=.35)
            g.box(x0 - .012, x0 + .012, .24, H, -.06, .004, LS, F=fx, bevel=.004, skip='dfb')
        g.box(0, .07, .24, H, -.06, .02, LS, F=fx, bevel=.006, skip='dfb'); g.box(L - .09, L, .24, H, -.06, .02, LS, F=fx, bevel=.006, skip='dfb')
    # doors
    z = -D + .02; n = 2 if not wide else 4; lw = dw / n; dh = H - .42; g.panes += 1; rm = g.panes
    for r_ in (rect(-dw / 2 - .07, 0, -dw / 2, H - .04), rect(dw / 2, 0, dw / 2 + .07, H - .04), rect(-dw / 2, H - .1, dw / 2, H - .04), rect(-dw / 2, dh, dw / 2, dh + .06)): g.plate(r_, z - .06, z + .1, BLACK, F=F, bevel=.005)
    for i in range(n):
        a, c = -dw / 2 + lw * i + .004, -dw / 2 + lw * (i + 1) - .004; leaf = Polygon(rect(a, .01, c, dh)); hs = [rect(a + .11, .27, c - .1, .95), rect(a + .11, 1.1, c - .1, dh - .1)]
        g.plate(leaf.difference(shapely.unary_union([Polygon(q) for q in hs])), z, z + .05, BLACK, F=F, bevel=.004)
        for q in hs: x0, y0, x1, y1 = bbox(q); g.glass(q, z + .02, (x1 - x0, y1 - y0), F=F, org=(x0, y0), lights=(1, 1), room=rm, color='#1d1c1c', blind=0)
        g.glass(rect(a + .03, dh + .07, c - .03, H - .11), z + .02, (c - a - .06, H - .18 - dh), F=F, org=(a + .03, dh + .07), lights=(1, 1), room=rm, color='#1d1c1c', blind=0)
        if b.lod == 0:
            x = c - .055 if i % 2 == 0 else a + .055; g.tube([F.p((x, .92, z + .05)), F.p((x, .92, z + .1)), F.p((x, 1.22, z + .1)), F.p((x, 1.22, z + .05))], .011, ('aluminium', '#b9bbbb'), n=6); g.box(a + .02, c - .02, .02, .2, z + .05, z + .055, ('aluminium', '#6d6e6e'), F=F, bevel=0, skip='d')
            for y in (.25, 1.05, dh - .2): x = a + .012 if i % 2 == 0 else c - .012; g.box(x - .012, x + .012, y - .06, y + .06, z + .05, z + .062, BLACK, F=F, bevel=.002, skip='d')
    if b.lod == 0:
        g.plate(rect(.18, 1.2, .4, 1.5), z + .052, z + .054, ('paint_smooth', '#dfe5e2'), F=F, bevel=0); g.box(-.18, .18, H - .012, H + .02, -.62, -.5, ('paint_smooth', '#f0e2c2'), F=F, bevel=0); g.ball((W / 2 - s - .06, H - .5, -D + .12), .055, ('paint_smooth', '#d8d9d7'), F=F, n=10); b.lamp(*F.p((0, H - .1, -.55)), .8)
        for i in range(5): g.box(-W / 2 - .02, W / 2 + .02, H + .006 + .026 * i, H + .026 + .026 * i, -.02, T + .05 - .006 * abs(i - 2), ('aluminium', '#8d9192'), F=F, bevel=.005, skip='d')
        g.box(-W / 2 - .02, W / 2 + .02, H, H + .135, -.05, T + .028, ('metal_dark', '#3a3b3c'), F=F, bevel=0, skip='d')
    else: g.box(-W / 2, W / 2, H, H + .135, -.05, T + .05, ('metal_dark', '#6a6c6d'), F=F, skip='d')
    if name:
        g.plate(rect(-W / 2, H + .14, W / 2, H + 1.1), 0, T + .035, LS, F=F, bevel=.008, tint=.97, front=b.lod > 0)
        if b.lod == 0:
            f = F.at(0, H + .62, T + .035); qs.streaked(g, F, -W / 2 + .008, W / 2 - .008, H + .148, H + 1.092, T + .035, .5, LS, top=.5, n=14, m=5); qs.fitted(b, f, 'EDMUND EZRA DAY HALL', .17 * W / 2.97, W * .93, ('paint_smooth', '#8a8375'), .0035)
    b.walk([w.xy(u - W / 2 + s, -D), w.xy(u + W / 2 - s, -D), w.xy(u + W / 2, 0), w.xy(u - W / 2, 0)], v)


def rail3(b, w, u, v, n, wd, land):
    """Black posts with a brass handrail, left, middle and right."""
    if b.lod: return
    g = b.g; rise, run = .15, .36
    for x in (-wd / 2 + .12, 0, wd / 2 - .12):
        p = lambda o, z: (*w.xy(u + x, o), z); a = land - 1.0 if x else land - .1; P = [p(a, v + .88), p(land, v + .88), p(land + run * n + .05, v - rise * n + .84)]; g.tube(P, .024, BRASS, n=8); g.ball(P[-1], .03, BRASS, n=8); g.ball(P[0], .03, BRASS, n=8)
        for o in ([a + .05] if x else []) + [land + .02, land + run * n - .1]: z = v if o <= land + .05 else v - rise * n; g.tube([p(o, z - .02), p(o, v + .86 if o <= land + .05 else v - rise * n + .88)], .018, BLACK, n=6); g.lathe([(.045, 0), (.045, .012), (.02, .03)], BLACK, F=WORLD.at(*p(o, z)), seg_=10, bevel=0)


def build(b):
    b.style(wall=LS, trim=LS, roof='roof_membrane', frame=FR, metal='zinc', iron=BLACK, gutter='zinc'); g = b.g; t = T; mem = ('roof_membrane', '#dedfda')
    one = lambda *q: [(0, q[0])]; pair = [(-.73, NARROW), (.73, NARROW)]; std = [pair, [(0, WIDE)]]; pp = [pair, pair]
    def block(x0, y0, x1, y1, top, deck, bottom=None): m = b.mass(rect(x0 + t, y0 + t, x1 - t, y1 - t), top - .17, bottom, wall=LS, tint=.95); m.roof('flat', parapet=top - .17 - deck, mat=mem, t=.34, cope_h=.001, cope_out=-.02); return m
    ne = block(10.98, 7.05, 22.15, 26.54, 17.05, 15.9); no = block(-22.33, 9.18, 11.4, 24.47, 13.85, 12.5); we = block(-25.41, -12.17, -10.8, 9.93, 10.55, 9.5); ea = block(9.98, -11.69, 24.51, 9.9, 10.55, 9.5); so = block(-22.5, -25.67, 21.41, -11.46, 7.45, 6.5, -2.7)
    # west
    facade(b, we['W'], [2.41 + BAY * i for i in range(5)], [std] * 4, 10.55, (0, 1, 2))
    w = no['W']; facade(b, w, [2.9, 5.62, 9.86, 12.58], [[[(0, NARROW)]], [[(0, MID)]], [[(0, NARROW)]]], 13.85, (0, 1, 2, 3), skip={(1, 0)}); portal(b, w, 7.74, .52, 2.97, 2.44)
    for u, p in ((5.62, True), (9.86, False)): seal(b, w.F.at(u, 3.6, T + OUT), .8, p)
    land = 1.6; w = no['W']; F = Frame((*w.xy(7.74, land), .52), (*(w.d), 0), (*(-w.n), 0)); qs.stoop(b, w, 7.74, .52, 5.6, 3, .15, .36, land, wrap=.02); rail3(b, w, 7.74, .52, 3, 5.2, land); g.box(0, 2.1, -.6, .82, .1, .5, 'concrete_smooth', F=w.F.at(2.0, 0, 0), bevel=.02, skip='d')
    w = so['W']; facade(b, w, [2.74, 5.39, 8.29, 10.87], [[[(0, SMALL)]], [[(0, MID)]], [[(0, SMALL)]]], 7.45, (0, 1), skip={(1, 0)}); side_door(b, w, 6.84, .45)
    # south
    us = [4.67 + BAY * i for i in range(9)]; w = so['S']; facade(b, w, us, [pp] * 8, 7.45, (0, 1))
    for u in (1.85, w.L - 1.85):
        for k in (0, 1):
            for s in (-1, 1): w.put(SMALL, u + s * .53, SILL + ST * k)
    # east
    w = ne['E']; us = [q - 7.05 for q in (11.72, 14.7, 19.3, 22.28)]; E1 = win(1.24); two = [(-.74, E1), (.74, E1)]; facade(b, w, us, [[[(0, E1)]], [two], [[(0, E1)]]], 17.05, (1, 2, 3, 4), side=(2.86, None), skip={(1, 1)}); c = (us[1] + us[2]) / 2; portal(b, w, c, 3.56, 3.44, 2.5, wide=True)
    for u, p in ((us[1], True), (us[2], False)): seal(b, w.F.at(u, 6.66, T + OUT), .8, p)
    if b.lod == 0: metal_name(b, w.F.at(w.L - 1.75, 7.0, T))
    gz = b.ground(*w.xy(c, 2.4)); n = max(1, round((3.56 - gz) / .15)); qs.stoop(b, w, c, 3.56, 5.2, n, max(.06, (3.56 - gz) / n), .36, 1.9)
    w = ea['E']; us = [2.16 + BAY * i for i in range(5)]; hide = {(i, 0) for i in range(4) if b.ground(*w.xy((us[i] + us[i + 1]) / 2, .8)) > .7}; facade(b, w, us, [std] * 4, 10.55, (0, 1, 2), skip=hide)
    # north: same system, no photograph
    w = no['N']; us = [(w.L - .4 - 6 * BAY) / 2 + .4 + BAY * i for i in range(7)]; facade(b, w, us, [std] * 6, 13.85, (0, 1, 2, 3), side=(.42, None)); w = ne['N']; us = [w.L / 2 + BAY * (i - 1) for i in range(3)]; facade(b, w, us, [std] * 2, 17.05, (1, 2, 3, 4))
    # ends of the wings and walls above the lower roofs
    for m, top in ((we, 10.55), (ea, 10.55), (no, 13.85), (ne, 17.05), (so, 7.45)): plain(b, m, top)
    we['S'].put(win(.62), 1.45, [SILL + ST * k for k in (0, 1, 2)]); court(b, no, we, ea, so, ne)
    # on the roofs
    b.plant(-14.8, 11.6, 2.6, 2.9, 1.5, 12.5, 'box'); b.plant(14.4, 11.0, 4.4, 3.4, 2.0, 15.9, 'box')
    if b.lod == 0:
        for x, y, z in ((-18, 20, 12.5), (-6, 13, 12.5), (3, 21, 12.5), (17, 22, 15.9), (13, 18, 15.9), (-18, 3, 9.5), (-20, -6, 9.5), (17, -3, 9.5), (19, 4, 9.5), (-10, -18, 6.5), (4, -20, 6.5), (15, -16, 6.5)): g.lathe([(.06, z - .02), (.06, z + .4), (.09, z + .42), (.09, z + .46), (0, z + .47)], 'zinc', F=WORLD.at(x, y, 0), seg_=10, bevel=0)


DONE = {}
def plain(b, m, top):
    """Ashlar on the walls that carry no pilasters: wing ends and the parts that look over a lower roof."""
    g = b.g
    if b.lod == 2: return
    done = {('W', 0)}
    for w in m.walls:
        side = {0: 'E', 90: 'N', 180: 'W', 270: 'S'}[int(round(w.az / 90)) * 90 % 360]
        if (m.R[0][0], side) in WITH.get(m.name, ()) or side in FRONTS[b.masses.index(m)]: continue
        g.box(0, w.L, w.z0, top - .17, 0, T - .004, ASH, F=w.F, bevel=.006, skip='db', tint=(.88, .86, .83), w=.35) if not w.ops and side in ENDS[b.masses.index(m)] else None
        qs.copings(g, w.F, 0, w.L, top - .178, .17, -.314, T + .035, LS, 1.6, tint=.72, w=.75)
WITH = {}
FRONTS = ['EN', 'NW', 'W', 'E', 'WS']      # sides that have the pilaster system, in the order ne, no, we, ea, so
ENDS = ['SW', 'S', 'NS', 'NS', 'EN']


def court(b, no, we, ea, so, ne):
    """The court and the walls over lower roofs: plain slabs, single windows (guessed)."""
    for w, us, rows in ((no['S'], [13.5, 17.6, 21.7, 25.8], (0, 1, 2, 3)), (we['E'], [3.4, 7.6, 11.8, 16.0], (0, 1, 2)), (ea['W'], [3.6, 7.8, 12.0, 16.2], (0, 1, 2)), (so['N'], [14.5, 18.7, 22.9, 27.1], (0, 1)), (ne['S'], [3.4, 7.8], (3, 4)), (ne['W'], [4.0, 8.6, 13.2], (4,))):
        for k in rows: w.put(WIDE, [u for u in us if .8 < u < w.L - .8], SILL + ST * k)


def side_door(b, w, u, v):
    g = b.g; W, H = 1.87, 2.3; w.hole(rect(-W / 2, 0, W / 2, H), .06, LS, u, v); F = w.F.at(u, v, 0)
    if b.lod == 2: g.glass(rect(-W / 2, 0, W / 2, H), .02, (W, H), F=F, org=(-W / 2, 0), lights=(2, 1), bar=.1, frame=.15, color='#1d1c1c'); return
    D = .55
    for q in ([(-W / 2, 0, -.05), (W / 2, 0, -.05), (W / 2, 0, -D), (-W / 2, 0, -D)], [(-W / 2, H, -D), (W / 2, H, -D), (W / 2, H, -.05), (-W / 2, H, -.05)], [(-W / 2, 0, -.05), (-W / 2, 0, -D), (-W / 2, H, -D), (-W / 2, H, -.05)], [(W / 2, 0, -D), (W / 2, 0, -.05), (W / 2, H, -.05), (W / 2, H, -D)]): g.face(q, LS, F=F, tint=.9)
    g.panes += 1; O = Polygon(rect(-W / 2, 0, W / 2, H)); hs = []
    for s in (0, 1): x0 = -W / 2 + s * W / 2; hs += [rect(x0 + .12, .27, x0 + W / 2 - .12, .95), rect(x0 + .12, 1.1, x0 + W / 2 - .12, H - .14)]
    g.plate(O.difference(shapely.unary_union([Polygon(q) for q in hs])), -D - .02, -D + .05, BLACK, F=F, bevel=.005)
    for q in hs: x0, y0, x1, y1 = bbox(q); g.glass(q, -D + .01, (x1 - x0, y1 - y0), F=F, org=(x0, y0), lights=(1, 1), room=g.panes, color='#1d1c1c', blind=0)
    if b.lod == 0:
        for s in (-1, 1): x = s * .06; g.tube([F.p((x, .92, -D + .05)), F.p((x, .92, -D + .1)), F.p((x, 1.22, -D + .1)), F.p((x, 1.22, -D + .05))], .011, ('aluminium', '#b9bbbb'), n=6)
        metal_name(b, w.F.at(u, 3.62, T))
    gz = b.ground(*w.xy(u, 2)); n = max(1, round((v - gz) / .16)); qs.stoop(b, w, u, v, 2.6, n, (v - gz) / n, .34, 1.2)


def metal_name(b, F):
    m = ('aluminium', '#d5d6d4'); qs.fitted(b, F, 'DAY HALL', .33, 1.86, m, .05, 'sans'); qs.fitted(b, F.at(0, -.36, 0), 'ADMINISTRATION', .14, 1.72, m, .035, 'sans')
