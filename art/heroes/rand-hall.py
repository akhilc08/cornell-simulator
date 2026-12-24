"""Rand Hall, 1912, Gibb & Waltz; new roof and library inside, 2019, Wolfgang Tschapeller.

Read from three photographs with fitted cameras (1.2 px in front, 3 to 6 px at the sides) and the lidar. True rotation 2.36 degrees.
  Plan        51.65 x 14.97 m, front block 13.78 x 9.58 m to the south covering bays 3 to 5 of 11 (4.606 m each).
  Levels      plinth .70; windows 1.60..3.90, 5.86..7.69, 9.31..11.23 (segmental, springing 10.90); cornice band 8.13..9.30, upper 11.63..12.35, coping 13.57.
  Front       two bays of three narrow windows, entrance bay with a triple-stepped brick arch (outer radius 1.84, springing 2.75), RAND HALL over it.
  Sides       front block east and west: one window, three narrow, one window. South: 2 + 6 wide bays (3.46 m). East, west: 3 (3.2 m). North: 11.
  Every pier  stepped cap with a double tab, stone blocks on both cornices. Since 2019 single dark-framed panes, stone painted grey.
  Roof        metal hat 13.97..14.77 standing .75 m over the walls, white membrane, paved terrace, stair head 17.74 and 19.14, two steel stacks 19.5.
Guessed: north side (same bays), ground floor of the west end behind Milstein."""
from kit import *
from kit_ext import icons as ic

INFO = dict(slug='rand-hall', name='Rand Hall', osm=[155290563], year=1912, old=True, rotation=2.36, corner='sw', eye='-20,-41,-7,-14,6,60')

X0, X1, Y0, Y1, FX0, FX1, FY = -24.35, 27.3, -5.72, 9.25, -14.4, -.62, -15.3
R0 = [(X0, Y0), (FX0, Y0), (FX0, FY), (FX1, FY), (FX1, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]
BAY = [-21.56 + 4.606 * i for i in range(11)]
BR, ST, BK = ('brick_buff', (.455, .415, .44)), ('concrete_precast', (.80, .85, .94)), ('metal_dark', (.55, .56, .6))
AL = ('aluminium', (.84, .90, .97))
Z1, Z2, Z3, TOP = (1.55, 3.90), (5.86, 7.69), (9.31, 11.23), 13.43
D1, D2 = .10, .17                                              # bay frame and window field stand back from the piers


def build(b):
    b.style(wall=BR, trim=ST, roof=('roof_membrane', (.95, .95, .95)), frame=BK, metal=AL, iron='iron_black', door=('wood_door', (.62, .40, .34)))
    m = b.mass(offset(arr(R0), -D2), top=TOP, name='body'); m.roof('flat', parapet=.45, cope=AL, cope_h=.05, cope_out=.03, t=.34)
    for (d, at), L in walls().items(): side_(b, m, d, at, L)
    cornices(b); entrance(b, m); hat(b); fittings(b)


def walls():
    """Per wall: (kind, from, to) of the clear width between piers, world coordinates."""
    wide = lambda c, w=3.46: ('wide', c - w / 2 - .16, c + w / 2 + .16)
    side = [('one', -14.62, -13.02), ('three', -12.1, -8.92), ('one', -8.0, -6.4)]
    return {('S', Y0): [wide(BAY[0]), wide(BAY[1])] + [wide(c) for c in BAY[5:]], ('S', FY): [('three', -13.75, -10.17), ('gate', -9.44, -5.56), ('three', -4.79, -1.27)], ('W', FX0): side, ('E', FX1): side, ('N', Y1): [wide(c) for c in BAY], ('E', X1): [wide(c, 3.2) for c in (-3.05, 1.765, 6.58)], ('W', X0): [wide(c, 3.2) for c in (-3.05, 1.765, 6.58)]}


class Pane(openings.Window):
    """Fixed pane with its own outline; the head may be a piece of a wider arch."""
    def __init__(s, ring, recess=.09, **k): R = arr(ring); super().__init__(float(np.ptp(R[:, 0])), float(R[:, 1].max()), kind='fixed', recess=recess, sill=None, fw=.055, **k); s.R = R
    def ring(s, lod): return s.R
    def fill(s, g, lod):   # since 2019: one pane, black frame, no blinds
        R = ccw(s.R); z = -s.recess if lod < 2 else 0; x0, y0, x1, y1 = bbox(R)
        if lod < 2: g.plate(poly(R).difference(poly(offset(R, -.055))), z - .06, z, s.frame, bevel=.004)
        g.glass(offset(R, -.03) if lod < 2 else R, z - .02 if lod < 2 else 0, (x1 - x0, y1 - y0), org=(x0, y0), lights=(max(1, round((x1 - x0) / 1.8)), 1), bar=0, blind=0, lit=.75)


def arch_top(c, w, spring, rise, n):
    """Height of a segmental arch over x, centred on c."""
    R = (w * w / 4 + rise * rise) / (2 * rise); return lambda x: spring + rise - R + math.sqrt(max(0, R * R - (x - c) ** 2))


def side_(b, m, d, at, L):
    g, lod = b.g, b.lod; F = ic.side(d, at); s = (lambda v: v) if d in 'ES' else (lambda v: -v); f = {'S': FY if at == FY else Y0, 'N': Y1, 'E': at, 'W': at}[d]
    mid = (L[0][1] + L[-1][2]) / 2; probe = (at, mid) if d in 'EW' else (BAY[0] if at == Y0 and d == 'S' else mid, at); parts = [m.at(*probe)]
    if d == 'S' and at == Y0: parts = [m.at(BAY[0], Y0), m.at(BAY[7], Y0)]
    put = lambda op, x, v: min(parts, key=lambda w: abs(np.clip((arr([x, at] if d in 'NS' else [at, x]) - w.p0) @ w.d, 0, w.L) - (arr([x, at] if d in 'NS' else [at, x]) - w.p0) @ w.d)).put(op, float((arr([x, at] if d in 'NS' else [at, x]) - min(parts, key=lambda w: abs(np.clip((arr([x, at] if d in 'NS' else [at, x]) - w.p0) @ w.d, 0, w.L) - (arr([x, at] if d in 'NS' else [at, x]) - w.p0) @ w.d)).p0) @ min(parts, key=lambda w: abs(np.clip((arr([x, at] if d in 'NS' else [at, x]) - w.p0) @ w.d, 0, w.L) - (arr([x, at] if d in 'NS' else [at, x]) - w.p0) @ w.d)).d), v)
    hidden = d == 'W' and at == X0
    # piers between the bays
    ends = {('S', Y0): [(X0, FX0), (FX1, X1)], ('S', FY): [(FX0, FX1)], ('N', Y1): [(X0, X1)], ('E', X1): [(Y0, Y1)], ('W', X0): [(Y0, Y1)], ('E', FX1): [(FY, Y0)], ('W', FX0): [(FY, Y0)]}[(d, at)]
    P = []
    for e0, e1 in ends: B = sorted((a, c) for _, a, c in L if e0 < a < e1); P += [(p, q) for p, q in zip([e0] + [c for _, c in B], [a for a, _ in B] + [e1])]
    for p, q in P: pier(b, F, *sorted((s(p), s(q))), corner=(abs(p - e_of(ends, 0)) < .01, abs(q - e_of(ends, 1)) < .01), low=hidden)
    # bays
    for i, (kind, a, c) in enumerate(L):
        u0, u1 = sorted((s(a), s(c))); seed = int(abs(a) * 10) % 7
        if kind == 'three': w = (u1 - u0 - .30 - 2 * .23) / 3; wins = [(u0 + .15 + k * (w + .23), u0 + .15 + k * (w + .23) + w) for k in range(3)]
        elif kind == 'wide': wins = [(u0 + .16, u1 - .16)]
        elif kind == 'one': wins = [(u0 + .08, u1 - .08)]
        else: wins = [(u0 + .61, u1 - .61)]
        for (z0, z1), lv in ((Z1, 1), (Z2, 2), (Z3, 3)):
            if (kind == 'gate' and lv == 1) or (hidden and lv == 2): continue
            T = arch_top((u0 + u1) / 2, wins[-1][1] - wins[0][0], 10.90 - z0, .335, 0) if lv == 3 else None
            for a0, a1 in wins:
                xm = (a0 + a1) / 2; n = 1 if lv < 3 else [12 if kind in ('wide', 'gate') else 6, 4, 2][lod]; xs = np.linspace(a1, a0, n + 1); ring = [(a0 - xm, 0), (a1 - xm, 0)] + [(x - xm, T(x) if T else z1 - z0) for x in xs]; put(Pane(ring, frame=BK), xm * (1 if d in 'ES' else -1), z0)
            if lod < 2 and lv == 3:   # header arch over the whole bay
                h = lambda x: T(x) + z0; xs = np.linspace(wins[-1][1] + .02, wins[0][0] - .02, [17, 7][lod]); lo = arr([(x, h(clamp(x, wins[0][0], wins[-1][1]))) for x in xs]); hi = offset(lo, .27, closed=False); hi = hi if hi[len(hi) // 2, 1] > lo[len(lo) // 2, 1] else offset(lo, -.27, closed=False); brick_arch(g, F, lo, hi, -D2 - .05, -D2 + .035)
        if lod == 2: continue
        # stone sills across the bay, brick frames round the window fields
        for z0, h, o in ((Z1[0], .36, .03), (Z2[0], .39, .03)):
            if (kind == 'gate' and z0 < 2) or (hidden and z0 > 2): continue
            stone_run(b, F, u0 + .005, u1 - .005, z0 - h, z0, o, D2 + .1)
        for z0, z1 in ((Z1[0], 5.33), (Z2[0], 8.13)) if kind != 'gate' else ((Z2[0], 8.13),):
            if hidden and z0 > 2: continue
            fw = .12 if kind == 'wide' else .10 if kind == 'three' else .05 if kind == 'one' else .5
            for p, q in ((u0, u0 + fw), (u1 - fw, u1)): ic.wbox(g, p, q, z0, z1, -D2, -D1, BR, F=F, skip='bd' if lod else 'b', bevel=.004)
            ic.wbox(g, u0 + fw, u1 - fw, z1 - .16, z1, -D2, -D1, BR, F=F, skip='blr', bevel=.004)


def e_of(ends, k): return ends[0][0] if k == 0 else ends[-1][1]


def brick_arch(g, F, lo, hi, z0, z1):
    """Bricks on edge along an arch, in two rings."""
    seg = lambda R: np.stack([R[:-1], R[1:]], 1); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(lo, axis=0), axis=1))]); U = np.stack([s[:-1], s[1:]], 1); A, B = seg(lo), seg(hi); z = lambda X, q: np.concatenate([X, np.full(X.shape[:2] + (1,), q)], 2); g.quads(z(A, z1), z(B, z1), (0, 0, 1), (0, 0, 1), np.stack([0 * U, U], 2), np.stack([0 * U + .27, U], 2), BR, tint=arr([1.04, 1.02, .98]), F=F); g.plate(ccw(np.concatenate([lo, hi[::-1]])), z0, z1, BR, F=F, front=False, bevel=0)


def stone_run(b, F, u0, u1, z0, z1, out, back):
    """Sill or course laid in separate lengths, each a hair off."""
    g = b.g; r = g.rng; L = u1 - u0; n = max(1, round(L / 1.15)) if b.lod == 0 else 1; X = np.linspace(u0, u1, n + 1); j = .003 if b.lod == 0 else 0
    for a, c in zip(X[:-1], X[1:]):
        o = out + (r.uniform(-.002, .002) if b.lod == 0 else 0); g.plate(arr([(-back, z0), (o, z0), (o, z1 - .075), (o - .03, z1 - .045), (-back, z1)]), -c + j, -a - j, ST, F=F * Frame((0, 0, 0), (0, 0, 1), (0, 1, 0)), back=True, bevel=.006, tint=openings.tone(g, .04), w=.5) if b.lod == 0 else ic.wbox(g, a, c, z0, z1, -back, o, ST, F=F, skip='b')


def pier(b, F, u0, u1, corner=(False, False), low=False):
    """Brick pier with its base, caps and blocks, front face on z = 0."""
    g, lod = b.g, b.lod; w = u1 - u0; m = (u0 + u1) / 2; J = dict(F=F)
    for z0, z1 in ((.55, 8.13), (9.2, 11.7)): ic.wbox(g, u0, u1, z0, z1, -D2 - .02, 0, BR, skip='bdu' + ('' if not corner[0] else 'l') + ('' if not corner[1] else 'r'), bevel=.006, uv=(.216 * round(u0 / .216), 0), **J)
    if lod == 2: return
    cw = min(w, .78); c = u0 + cw / 2 if corner[0] and w > 1 else u1 - cw / 2 if corner[1] and w > 1 else m
    e0, e1 = (0 if corner[0] else .1), (0 if corner[1] else .1)
    for zt, k in ((8.13, 1.0), (11.63, .82)):   # stepped cap with a double tab
        ic.wbox(g, u0 - e0, u1 + e1, zt - .14 * k, zt, -.1, .13 * k, ST, bevel=.01, skip='b' + ('l' if corner[0] else '') + ('r' if corner[1] else ''), **J); ic.wbox(g, u0 - e0 * .45, u1 + e1 * .45, zt - .25 * k, zt - .14 * k, -.1, .075 * k, ST, bevel=.008, skip='bu' + ('l' if corner[0] else '') + ('r' if corner[1] else ''), **J)
        if lod == 0:
            for x in ([c] if w < 1.05 else [c]):
                ic.wbox(g, x - .10, x + .10, zt - .33 * k, zt - .25 * k, -.02, .055 * k, ST, bevel=.005, skip='bu', **J); [ic.wbox(g, x + sx - .035, x + sx + .035, zt - .49 * k, zt - .33 * k, -.02, .05 * k, ST, bevel=.005, skip='bu', **J) for sx in (-.06, .06)]
    for z0, h, o, k in ((9.30, .45, .03, .06), (12.35, .36, .02, .1)): ic.wbox(g, u0 + k * (not corner[0]), u1 - k * (not corner[1]), z0 - .02, z0 + h, -.3, o, ST, bevel=.012, skip='bd' + ('l' if corner[0] else '') + ('r' if corner[1] else ''), tint=openings.tone(g, .05), **J)


# ------------------------------------------------------------------ cornices and plinth round the outline
def cornices(b):
    g, lod = b.g, b.lod; R = arr(R0); q = dict(closed=True, w=.45)
    if lod == 2:
        for z0, z1, o in ((8.13, 8.71, .02), (8.71, 9.3, .28), (11.63, 12.35, .2), (-.6, .7, .1)): g.sweep(R, [(-.2, z0), (o, z0), (o, z1), (-.2, z1)], ST, **q)
        return
    P1 = [(-D2, 8.125), (.035, 8.125), (.035, 8.20), (.015, 8.215), (.015, 8.60), (.05, 8.64), (.09, 8.70), (.27, 8.71), (.285, 8.725), (.285, 9.20), (.26, 9.235), (-.15, 9.315)]; P2 = [(-D2, 11.625), (.04, 11.625), (.04, 11.70), (.02, 11.715), (.02, 11.86), (.09, 11.93), (.20, 11.945), (.245, 11.96), (.245, 12.24), (.225, 12.27), (-.15, 12.36)]; P3 = [(-.2, .74), (.0, .74), (.055, .70), (.055, .46), (.07, .44), (.12, .30), (.12, -.7)][::-1]
    if lod: P1 = [(-D2, 8.125), (.02, 8.125), (.02, 8.70), (.285, 8.71), (.285, 9.21), (-.15, 9.315)]; P2 = [(-D2, 11.625), (.03, 11.625), (.03, 11.93), (.245, 11.95), (.245, 12.25), (-.15, 12.36)]; P3 = [(.12, -.7), (.12, .30), (.06, .46), (.06, .72), (-.2, .74)]
    for P in (P1, P2): g.sweep(R, P, ST, wf=lambda X: np.where(X[..., 2] % 3 > 0, .5, .5), **{k: v for k, v in q.items() if k != 'w'})
    # plinth stops at the arch
    a, c = -7.56 - 1.86, -7.56 + 1.86; path = [(c, FY), (FX1, FY), (FX1, Y0), (X1, Y0), (X1, Y1), (X0, Y1), (X0, Y0), (FX0, Y0), (FX0, FY), (a, FY)]; g.sweep(path, P3, ST, w=.5, caps=True)
    if lod == 0:   # joints between the lengths of stone
        for i in range(len(R)):
            p, e = R[i], R[(i + 1) % len(R)]; L = np.linalg.norm(e - p); F = Frame.wall(p, e); n = max(1, round(L / 1.53))
            for u in np.arange(1, n) * L / n:
                for z0, z1, o in ((8.72, 9.2, .287), (8.22, 8.6, .0165), (11.96, 12.24, .247)): ic.wbox(g, u - .003, u + .003, z0, z1, o - .01, o, ('metal_dark', (1., 1., 1.)), F=F, bevel=0, skip='blrdu')


# ------------------------------------------------------------------ entrance
CX, RO, SPR = -7.56, 1.84, 2.75


def entrance(b, m):
    g, lod = b.g, b.lod; F = ic.side('S', FY).at(CX, 0, 0); gz = b.ground(CX, FY - .6); w = m.at(CX, FY); u = float((arr([CX, FY]) - w.p0) @ w.d); n = [14, 7, 4][lod]; dep = 2.6
    hole = lambda r: np.concatenate([[(-r, gz - .4), (r, gz - .4)], arch(2 * r, SPR, 'round', None, n)]); w.hole(hole(1.84 if lod < 2 else 1.2), .02 if lod < 2 else .3, None, u, 0)
    if lod == 2: g.plate(hole(1.2), -.5, -.45, ('metal_dark', (.5, .4, .35)), F=F, sides=False); return
    # three orders stepping back; the outer ring is bricks on edge, impost of stone
    OR = [(1.84, 1.52, .035), (1.52, 1.34, -.16), (1.34, 1.17, -.36)]
    for ro, ri, z in OR:
        lo, hi = arch(2 * ri, SPR, 'round', None, n), arch(2 * ro, SPR, 'round', None, n); zz = z - D1
        if lod == 0: soldiers(g, F, ri, ro, SPR, zz, .22 if ro > 1.8 else .2)
        else: g.plate(ccw(np.concatenate([lo, hi[::-1]])), zz - .22, zz, BR, F=F, bevel=0)
        for sg in (-1, 1):
            x0, x1 = sorted((sg * ri, sg * ro)); ic.wbox(g, x0, x1, gz - .3, SPR - .26, zz - .22, zz, BR, F=F, bevel=.006, skip='bdu'); ic.wbox(g, x0 - .012, x1 + .012, SPR - .26, SPR, zz - .22, zz + .014, ST, F=F, bevel=.008, skip='b'); ic.wbox(g, x0 - .02, x1 + .02, gz - .3, gz + .34, zz - .2, zz + .04, ST, F=F, bevel=.01, skip='bd')
    # porch: vault, side walls, floor, doors
    r = 1.17; V = arch(2 * r, SPR, 'round', None, n); P = arr([[(x, y, z) for x, y in V] for z in (-.5, -dep)]); g.skin(P[:, ::-1], BR, F, closed=False, smooth=60, w=.3); rz = np.linspace(-.5, -dep, 3)
    for sg in (-1, 1): g.add([F.p((sg * r, gz - .3, -.5)), F.p((sg * r, gz - .3, -dep)), F.p((sg * r, SPR, -dep)), F.p((sg * r, SPR, -.5))], F.v((-sg, 0, 0)), [(0, gz - .3), (2.1, gz - .3), (2.1, SPR), (0, SPR)], [(0, 1, 2), (0, 2, 3)], BR, None, .3); ic.wbox(g, sg * r - .02, sg * r + .02, SPR - .26, SPR, -dep, -.5, ST, F=F, bevel=0)
    ic.wbox(g, -1.5, 1.5, gz - .5, gz + .02, -dep - .2, .5, ('concrete_walk', (.95, .95, .95)), F=F, skip='bd', bevel=.006); b.walk([(CX - 1.17, FY + .1), (CX + 1.17, FY + .1), (CX + 1.17, FY + dep), (CX - 1.17, FY + dep)], gz + .02)
    d = door(2 * r - .02, SPR + r - gz - .02, head='round', leaves=2, style='glazed', over=SPR - gz - .12, recess=.0, frame=('wood_door', (.62, .40, .34)), rows=1, lit=.95); b.place(b.cached('rdoor', lambda p: d.draw(p, p.lod)), F=F.at(0, gz + .02, -dep + .1))
    globe(b, F.p((0, SPR + .28, -1.55)), .16, rod=.7)
    if lod == 0:
        x = 1.17 - .018; G = Frame(F.p((x, 1.62 + gz * 0, -1.5)), -F.A[2] * -1, F.A[1]); pl = Frame(F.p((r - .001, gz + 1.45, -1.45)), F.A[2], F.A[1]); pl = pl if pl.A[2] @ F.A[0] < 0 else Frame(F.p((r - .001, gz + 1.45, -1.45)), -F.A[2], F.A[1]); ic.wbox(g, -.42, .42, -.55, .55, 0, .03, 'bronze_patina', F=pl, bevel=.006); b.letters(pl.at(0, .36, .03), 'RAND HALL', h=.075, font='serif', mat=('gold_leaf', (.7, .7, .6)), raised=.004)
        for v, t in ((.2, 'ERECTED 1911'), (.08, 'GIFT OF'), (-.04, 'FLORENCE RAND LANG')): b.letters(pl.at(0, v, .03), t, h=.042, font='serif', mat=('gold_leaf', (.6, .6, .5)), raised=.003)
        b.letters(ic.side('S', FY).at(-7.535, 5.13, -D1 - .01), 'RAND HALL', h=.29, font='sans', mat=('paint_smooth', '#dfe2e3'), raised=.05, track=.16)
    # frame of the entrance bay: corbelled courses beside and over the arch
    H = ic.side('S', FY)
    for p, q in ((-9.44, -9.04), (-6.08, -5.68 + .12)): ic.wbox(g, p, q, 4.55, 5.33, -D2, -D1, BR, F=H, skip='b', bevel=.004)
    ic.wbox(g, -9.44, -5.56, 5.33 - .12, 5.33, -D2, -D1, BR, F=H, skip='b', bevel=.004)
    fill = Polygon(rect(-9.44, .5, -5.56, 4.58)).difference(shapely.affinity.translate(Polygon(np.concatenate([[(-1.84, .2), (1.84, .2)], arch(3.68, SPR, 'round', None, n)])), CX, 0)); g.plate(fill, -D2, -D1, BR, F=H, bevel=0, back=False)
    for x in (-9.8, -5.28): wall_lamp(b, H.at(x, 2.45, 0))


def soldiers(g, F, ri, ro, spring, z, depth):
    """Ring of bricks laid on edge, each its own tone and a hair proud."""
    r = g.rng; n = int(round(math.pi * (ri + ro) / 2 / .072)); t = np.linspace(0, math.pi, n + 1); j = .0045 / ((ri + ro) / 2)
    for a, c in zip(t[:-1], t[1:]):
        a, c = a + j, c - j; P = arr([(ri * math.cos(a), ri * math.sin(a)), (ro * math.cos(a), ro * math.sin(a)), (ro * math.cos(c), ro * math.sin(c)), (ri * math.cos(c), ri * math.sin(c))]) + [0, spring]; k = r.uniform(.72, 1.22); g.plate(P, z - depth, z + r.uniform(-.006, .007), ('brick_buff', (min(1, .52 * k), .46 * k, .45 * k)), F=F, bevel=.004, uv=(r.uniform(0, 3), .012))
    m = (ri + ro) / 2; Q = np.concatenate([arch(2 * ri + .01, spring, 'round', None, 14), arch(2 * ro - .01, spring, 'round', None, 14)[::-1]]); g.plate(ccw(Q), z - depth, z - .009, ('concrete_precast', (.5, .47, .42)), F=F, bevel=0)


def globe(b, p, r, rod=0):
    b.g.ball(p, r, ('enamel_panel', '#f6f1e6'), n=18 if b.lod == 0 else 8); b.g.lathe([(r * .4, 0), (r * .45, .05), (.02, .09)], 'iron_black', Frame((p[0], p[1], p[2] + r * .9)), seg_=10, bevel=0); b.lamp(*p, power=.6)
    if rod: b.g.tube([(p[0], p[1], p[2] + r), (p[0], p[1], p[2] + r + rod)], .012, 'iron_black', n=5)


def wall_lamp(b, F):
    """Bracket lamp with a globe hanging under a scrolled arm."""
    g = b.g; ic.wbox(g, -.07, .07, -.02, .42, 0, .03, 'iron_black', F=F, bevel=.006); g.tube([F.p(q) for q in ((0, .06, .02), (0, .14, .16), (0, .30, .27), (0, .38, .36), (0, .34, .44), (0, .27, .44))], .02, 'iron_black', n=8 if b.lod == 0 else 4); g.tube([F.p(q) for q in ((0, .36, .02), (0, .40, .2), (0, .38, .36))], .016, 'iron_black', n=6); g.lathe([(.02, .06), (.06, .04), (.085, 0), (.085, -.03)], 'iron_black', Frame(F.p((0, .19, .44))), seg_=12, bevel=0); globe(b, F.p((0, .03, .44)), .15)


# ------------------------------------------------------------------ the new roof
def hat(b):
    g, lod = b.g, b.lod; x0, x1, y0, y1 = -25.05, 28.06, -6.45, 10.17; R = rect(x0, y0, x1, y1); W = b.sty['roof']
    g.prism(rect(X0 + .05, Y0 + .05, X1 - .05, Y1 - .05), 13.2, 14.0, ('metal_dark', (1., 1., 1.)), top=False, corner=0, bevel=0)
    g.sweep(R, [(-1.2, 13.98), (-.06, 13.97), (0, 13.985), (0, 14.77), (-.05, 14.80), (-.32, 14.80), (-.32, 14.55)] if lod < 2 else [(-1.2, 13.98), (0, 13.98), (0, 14.79), (-.3, 14.79)], AL, closed=True, bevel=0, w=.12); g.prism(rect(x0 + .3, y0 + .3, x1 - .3, y1 - .3), 14.53, 14.58, W, sides=False, corner=0, bevel=0, w=.25)
    if lod == 0:
        for p, q in ((R[i], R[(i + 1) % 4]) for i in range(4)):
            L = np.linalg.norm(q - p); F = Frame.wall(p, q); n = round(L / 2.42)
            for u in np.arange(1, n) * L / n: ic.wbox(g, u - .006, u + .006, 13.985, 14.77, -.02, .002, 'metal_dark', F=F, bevel=0, skip='bdlru'); ic.wbox(g, u - .006, u + .006, 13.965, 13.975, -1.1, -.06, 'metal_dark', F=F, bevel=0, skip='ulrfb')
    # stair head, higher lift shaft, its window
    f = ('metal_panel_light', (.80, .87, .95)); A = rect(-19.5, -3.55, -13.75, 7.95); g.prism(A, 14.5, 17.74, f, corner=.0, w=.12); g.prism(rect(-19.3, -.4, -16.1, 3.3), 17.7, 19.14, f, corner=.0, w=.12)
    if lod < 2:
        g.sweep(A, [(0, 0), (.02, 0), (.02, .1), (-.1, .12)], AL, z=17.7, closed=True, bevel=0); ic.pane(g, 'S', -3.6, -16.4, -14.6, 15.35, 16.75, frame=.05, mat=BK, lit=1., blind=0); ic.pane(g, 'E', -13.7, -2.6, -.4, 14.75, 16.95, frame=.06, mat=BK, lit=1., blind=0)
        # stacks with collars and guys, on a plant box
        for x, y, rr, zt in ((-22.15, -3.9, .31, 19.5), (-21.6, -3.1, .22, 18.65)):
            g.lathe([(rr, 0), (rr, zt - 15.0), (rr - .02, zt - 15.0), (rr - .02, zt - 15.3)], ('aluminium', (.86, .86, .86)), Frame((x, y, 15.0)), seg_=24 if lod == 0 else 8, bevel=0)
            if lod == 0: [g.lathe([(rr, 0), (rr + .018, .01), (rr + .018, .07), (rr, .08)], ('aluminium', (.7, .7, .7)), Frame((x, y, z)), seg_=24, bevel=0) for z in np.arange(15.4, zt, .92)]
            if lod == 0: [g.tube([(x, y, zt - 1.2), (x + dx, y + dy, 14.6)], .008, 'metal_dark', n=3) for dx, dy in ((-1.9, 1.4), (1.7, 2.2), (.4, -2.1))]
        g.box(-22.7, -21.1, -4.5, -2.6, 14.5, 15.15, ('metal_panel_grey', (.8, .8, .8)), skip='d', bevel=.02)
        # paved terrace with a rail, low ridge of rooflights, stair to the front roof
        g.prism(rect(-13.4, -4.45, 6.6, 2.9), 14.6, 14.86, ('precast_paver', (1., .93, .82)), corner=0); b.walk(rect(-13.4, -4.45, 6.6, 2.9), 14.86); T = [(-13.4, -4.35, 14.86), (6.5, -4.35, 14.86), (6.5, 2.8, 14.86)]; b.railing(T, h=1.08, step=0, rails=(.35, .6, .85), post=1.7, mat=('aluminium', (.8, .8, .8)))
        g.box(-10.5, 20.3, 3.6, 4.35, 14.55, 15.14, ('paint_smooth', '#e4e5e3'), skip='d'); [g.box(x - .04, x + .04, 3.3, 7.6, 14.57, 14.66, ('paint_smooth', '#d8dad8'), skip='d', bevel=0) for x in np.arange(-9.9, 20.3, 1.72)] if lod == 0 else None
        for x, y in ((-5.0, -9.2), (-10.4, -12.6), (-3.0, -13.2)): g.lathe([(.12, 0), (.12, .3), (.19, .32), (.19, .42), (0, .47)], ('paint_smooth', '#d8d8d4'), Frame((x, y, 12.98)), seg_=10, bevel=0)
        F = Frame((-5.9, -6.2, 14.55), (1, 0, 0), (0, 1, 0)); b.steps(F, 1.2, 8, .19, .28, ('metal_panel_grey', (.8, .8, .8)), walk=False); [b.railing([(-5.9 + s * .6, -6.2, 14.55), (-5.9 + s * .6, -8.45, 13.0)], h=1.0, step=0, rails=(.5,), post=1.2, mat=('aluminium', (.8, .8, .8))) for s in (-1, 1)]


# ------------------------------------------------------------------ small things at the foot of the walls
def fittings(b):
    g, lod = b.g, b.lod
    if lod: return
    # fire department connection on the west side of the front block, sign, hydrants' standpipes, camera, downpipes at the back
    F = ic.side('W', FX0); y = 10.55; ic.wbox(g, y - .16, y + .16, .98, 1.3, 0, .02, ('paint_smooth', '#8f2a26'), F=F, bevel=.004); b.letters(F.at(y, 1.16, .02), 'FDC', h=.10, font='sans', mat=('paint_smooth', '#f0ece6'), raised=.003)
    for dx in (-.13, .13): g.tube([F.p((y + .3 + dx, .30, .1)), F.p((y + .3 + dx, .30, .30)), F.p((y + .3 + dx * 1.6, .24, .40))], .055, ('aluminium', (.8, .78, .72)), n=10); g.lathe([(0, 0), (.075, 0), (.075, .05), (0, .06)], ('aluminium', (.8, .78, .72)), Frame(F.p((y + .3 + dx * 1.6, .23, .40)), (1, 0, 0), (0, 0, 1)), seg_=12, bevel=0)
    g.lathe([(.14, 0), (.14, .03), (.06, .05)], ('aluminium', (.8, .78, .72)), Frame(F.p((y + .3, .30, .125)), F.A[0], F.A[1]), seg_=14, bevel=0)
    for x in (-17.9, -16.9): z = b.ground(x, -9.4); g.lathe([(.05, 0), (.05, .62), (.085, .64), (.085, .84), (.05, .88), (0, .9)], ('paint_smooth', '#a3201c'), Frame((x, -9.4, z)), seg_=12, bevel=0); g.tube([(x, -9.4, z + .74), (x, -9.57, z + .74)], .045, ('paint_smooth', '#a3201c'), n=8)
    w = [m for m in b.masses if m.name == 'body'][0].at(1.5, Y1)
    for x in (BAY[2] - 2.3, BAY[6] - 2.3, BAY[9] - 2.3): w.downpipe(float((arr([x, Y1]) - w.p0) @ w.d), 13.0, out=.24, r=.055, mat=('aluminium', (.55, .55, .55)))
