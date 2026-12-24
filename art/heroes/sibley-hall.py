"""Sibley Hall: west wing 1870 and later, east wing, dome 1902. North side of the Arts Quad.

Counted from 56 photographs (2 to 15 March 2010 and 2008 to 2025), the lidar and five aerials. Local metres: x east, y north, z above 246.19.
Bays and roofs stand where the lidar has them (0.1 m); sizes come from photographs with exact cameras (3674, 1275, 1289, 1104, 3627) straightened
at 60 to 150 px/m. Those cameras see the front about 0.15 m further west than the lidar does, from the middle eastwards.
  Whole front   15 bays, dome block, 15 bays. Each wing is five parts of three bays: set back, pavilion, set back, pavilion, set back.
  Wing storeys  basement (segmental lights under tall stones cut to their arch), first floor, second floor, dormers in a steep slate slope.
  Openings      round-headed sashes 1.12 wide, 2 panes wide, 2 high in each sash, white casing with a round bead. First floor: keystone and two
                diagonal stones, string course near the springing. Second floor: the same plus 2 springers. Sills on two small corbels.
  West wing     A -64.1 to -53.75, dormers T S T     B pavilion to -43.8, S T S, white double door, 7 arch stones, three-sided steps, 2 handrails
                C to -33.87, T, wide gable with 2 windows and a gilt medallion, T; small blank tablet over the string course
                D pavilion to -23.88, S T S, shop glass over a white panel in the doorway     E to the dome block, T S T   (T triangular, S segmental)
                Quoins on every pavilion corner and on the west corners. West end 3 bays, double basement door in the middle, NO dormers.
  East wing     A' to 18.7, T S T     B' pavilion to 28.5, oculus, twin gable with brown carving, oculus; shop glass in the doorway
                C' to 38.2, T S T     D' pavilion to 48.0, oculus, twin gable, oculus; white double door     E' to 58.2, T S T
                East end: pale yellow brick, 4 bays, 2 pilaster strips, mansard gable with a coping. Milstein Hall runs into it.
  Dome block    limestone corner pavilions: 26 courses with sunk joints between piers, arch stones that turn into the courses (key and 5 a side
                below, key and 3 a side above), open arch to the south and to the side, a corner porch inside.
                Centre 5 bays of llenroc: 5 basement lights, 5 flat-headed 2 over 2 windows under 3 separate stones, 5 round-headed windows with
                5 stones. Triglyph frieze, white mutule cornice, attic with 1 + 3 + 1 round windows, dentil cornice broken forward over the piers.
                White dome on a stepped drum: 20 ribs, lantern with 20 square openings, brown conical roof, turned finial.
                Low walls ending in capped piers beside the porches, 5 brown steps up to a landing, 4 more into the side arches.
  North         west wing: 14 dormers, T and S by turns (aerials), low annex with hipped roof at x -53 to -44. East wing: 10 + 8 flat dormers,
                stair tower with a gable at x 33.7 to 37.9, two long roof lights beside the ridge. Milstein's roof meets the wall at z 11.1.
Guessed (no photograph): every opening on the north side, the annex and tower walls, the north wall of the dome block (yellow brick)."""
from kit import *
from kit import profiles as pf, roofs
from kit_ext.stone_row_b import *
from kit_ext import fine

INFO = dict(slug='sibley-hall', name='Sibley Hall', osm=[155288339], year=1870, old=True, landmark=True, corner='sw', eye='-26,-34,-6,0,9,62', sun=[222, 34])

XW, XE, YS, YP, YNW, YNE = -64.1, 58.2, -6.97, -7.53, 6.05, 8.5                      # wall faces: west end, east end, south, pavilions, north of each wing
X0, X1, D0, DC, D1, DP = -14.13, 8.60, -12.35, -11.9, 12.1, -6.85                    # dome block: west, east, pavilion front, centre front, north, back of the pavilions
XA, XB_, PO = -8.83, 3.28, .17                                                       # inner edges of the corner pavilions, how far their piers stand out
CT, CE, ZB = 10.0, 11.15, 14.2                                                       # wooden cornice: foot and top; break of the roof
W = dict(A=(-61.6, -58.47, -55.35), B=(-51.62, -48.74, -45.68), C=(-41.95, -38.85, -35.7), D=(-31.87, -28.93, -25.78), E=(-22.05, -18.95, -15.85))
E = dict(A=(11.05, 14.15, 17.2), B=(20.6, 23.6, 26.6), C=(30.2, 33.3, 36.4), D=(40.1, 43.05, 46.05), E=(49.6, 52.65, 55.65))
WX, WY = (-53.75, -43.8, -33.87, -23.88), (3.5, -.52, -4.55)
EX = (18.7, 28.5, 38.2, 48.0)
# heights of the two wings: sills, string course (foot, height), water table (foot, joint, top), door sill
HW = dict(low=2.08, up=7.0, string=(4.42, .32), table=(.93, 1.245, 1.42), door=1.48)
HE = dict(low=2.0, up=6.9, string=(4.30, .28), table=(.80, 1.065, 1.33), door=1.40)
WHITE_, SLATE = ('paint_smooth', '#f3f2ee'), ('slate_grey', (.36, .39, .50))
TW, TE = ('limestone_smooth', (.62, .60, .58)), ('limestone_smooth', (.90, .92, .97))      # trim: tan-grey in the west, near white in the east
STONE = [('llenroc_rockface', c) for c in ((.66, .72, .80), (.55, .59, .70), (.50, .53, .66), (.34, .38, .56), (.62, .60, .62))]   # west, its east part, east first part, east, dome block
LIME = ('limestone_smooth', (.98, .92, .82)); BUFF = ('brick_buff', (1.05, 1.02, .84)); METAL = ('zinc', (1.15, 1.13, 1.08))
ROOF = ('asphalt_shingle', (1.12, 1.16, 1.12))
K_NORTH = dict(trim=TE, corbels=False, sill_h=.12, ext=.1, seg=5)


def build(b):
    b.style(wall='llenroc_rockface', trim=TW, roof=SLATE, frame=WHITE_, metal=METAL, iron='iron_black', door=WHITE_, gutter=('metal_dark', (1.5, 1.45, 1.4)))
    west(b); east(b); block(b); fine.finish(b, front='S', rain=False, doors=False, roof=False, services=False, lamps=False, wear=.3)


# ------------------------------------------------------------------ what both wings share
def openings(b, trim):
    k = dict(trim=trim); return dict(lower=ArchSash(1.12, 3.17, LOWER, **k), upper=ArchSash(1.12, 2.45, UPPER, seg=5, **k), door=FanDoor(trim=trim), shop=FanDoor(leaf='glass', trim=trim), upper_ac=ArchSash(1.12, 2.45, UPPER, ac=True, seg=5, **k), lower_ac=ArchSash(1.12, 3.17, LOWER, ac=True, **k))


def tone_of(m, k): return (m[0], tuple(v * k for v in m[1]))


def cellar(b, m, pts, trim, H, solid=False, w=1.14, ac=()):
    """Basement lights: crown 0.15 up the water table, foot just above the ground, none where the ground is too high."""
    z0, zj, z1 = H['table']; top = z0 + .15
    for i, (x, y) in enumerate(pts):
        q = m.at(x, y); u = float((arr([x, y]) - q.p0) @ q.d); g = max(b.ground(*q.xy(u + d, .35)) for d in (-.5, .5)); z = max(g + .14, .02)
        if top - z > .36: z = math.ceil(z * 10 - 1e-6) / 10; op = b.kept.setdefault(('cellar', z, str(trim), solid, w, i in ac), CellarSash(w, top - z, z0 - z, z1 - z, trim=trim, solid=solid, ac=i in ac)); q.put(op, u, z)


def bands(m, trim, H, sides=None):
    """Water table of two courses, the upper one weathered, and the string course."""
    z0, zj, z1 = H['table']; k = z1 - zj; m.band([(0, 0), (.05, 0), (.05, zj - z0 - .004), (0, zj - z0 - .004)], z0, mat=tone_of(trim, 1.1), sides=sides, lod=1); m.band([(0, 0), (.05, 0), (.046, .06), (.018, k - .01), (0, k)], zj, mat=tone_of(trim, .82), sides=sides, lod=1)
    z, h = H['string']; m.band([(0, 0), (.04, .0), (.05, .02), (.05, h - .03), (.03, h - .01), (0, h)], z, mat=trim, sides=sides, lod=1)


def part(b, kind):
    f = {'T': lambda p: dormer(p, 'T', WHITE_, SLATE), 'S': lambda p: dormer(p, 'S', WHITE_, SLATE), 'O': lambda p: oculus(p, WHITE_, SLATE), 'G': lambda p: twin(p, WHITE_, SLATE), 'H': lambda p: twin(p, WHITE_, SLATE, half=1.5, over=1.85, base=3.05, apex=4.25, tymp=('sandstone_red', (.62, .92, .95)), gilt=False), 'N': lambda p: flat_dormer(p)}[kind]; return b.cached(('dormer', kind), f)
HOLE = dict(T=(.68, .18, 2.36), S=(.68, .18, 2.36), O=(.52, .74, 2.3), G=(1.53, .2, 2.95), H=(1.47, .2, 2.95), N=(.92, .25, 2.7))


def dormers(b, m, L):
    """L: ((x, y), kind). Puts the parts on the wall lines and returns the holes for the slope."""
    H = []
    for p, k in L: q = m.at(*p); u = float((arr(p) - q.p0) @ q.d); b.g.merge(part(b, k), q.F.at(u, CE, 0)); H.append((*p, *HOLE[k]))
    return H


def flat_dormer(p):
    """North side of the east wing: a row of wide, flat-topped dormers. Shape from the aerials and the lidar, window guessed."""
    f = WHITE_; zf = .10
    if p.lod: p.plate(rect(-.98, .2, .98, 2.78), -1.5, zf, f, side=SLATE); p.glass(rect(-.78, .5, .78, 2.5), zf + .03, (1.56, 2.0), org=(-.78, .5), lights=(3, 2), bar=.05, frame=.07); return
    O = rect(-.78, .45, .78, 2.45); p.plate(poly(rect(-.98, .2, .98, 2.7)).difference(poly(O)), zf - .14, zf, f, bevel=.01); p.plate(rect(-.98, .2, .98, 2.7), -1.6, zf - .14, SLATE, front=False); p.box(-1.05, 1.05, 2.68, 2.82, -1.6, zf + .14, METAL, bevel=.012)
    glazed(p, O, zf - .05, 'casement', (3, 1), mat=f, size=(1.56, 2.0), org=(-.78, .45), light_n=(1, 2))


def quoins_at(b, m, idx, trim, H):
    for i in idx: corner_quoins(b, m.walls[i - 1], m.walls[i], H['table'][2] + .01, CT, mat=trim)


def pipes(b, L, r=.055):
    """Rainwater pipes in the corners of the pavilions."""
    for m, x, y in L: w = m.at(x, y); w.downpipe(float((arr([x, y]) - w.p0) @ w.d), CT - .1, r=r)


# ------------------------------------------------------------------ west wing
def west(b):
    lod, g = b.lod, b.g; T = TW; o = openings(b, T); a, c, d, e = WX; H = HW
    m1 = b.mass([(XW, YS), (a, YS), (a, YP), (c, YP), (c, YS), (d, YS), (d, YNW), (XW, YNW)], CE - .1, wall=STONE[0], name='west wing'); m1.walls[5].off()
    m2 = b.mass([(d, YP), (e, YP), (e, YS), (X0, YS), (X0, YNW), (d, YNW)], CE - .1, wall=STONE[1], name='west wing, east part'); m2.walls[3].off(); b.solid([(XW, YP), (X0, YP), (X0, YNW), (XW, YNW)], -1, ZB)
    for m, k, y in ((m1, 'A', YS), (m1, 'B', YP), (m1, 'C', YS), (m2, 'D', YP), (m2, 'E', YS)):
        P = [(x, y) for x in W[k]]; [put(m, o['upper_ac' if (k, i) in (('A', 2), ('D', 0), ('E', 2)) else 'upper'], [q], H['up']) for i, q in enumerate(P)]
        if y == YP: put(m, o['lower'], [P[0], P[2]], H['low']); put(m, o['door' if k == 'B' else 'shop'], [P[1]], H['door'])
        else: put(m, o['lower'], P, H['low']); cellar(b, m, P, T, H, ac=(2,) if k == 'A' else ())
    # west end: three bays, double basement door in the middle, no dormers
    Q = [(XW, y) for y in WY]; put(m1, o['upper'], Q[:2], H['up']); put(m1, o['upper_ac'], Q[2:], H['up']); put(m1, o['lower'], Q, H['low']); cellar(b, m1, [Q[0], Q[2]], T, H, ac=(1,)); cellar(b, m1, [Q[1]], T, H, solid=True, w=1.42)
    # north: the same bays, but for the annex
    N = [(x, YNW) for k in 'ACDE' for x in W[k]]; [put(m1 if x < d else m2, o['upper'], [(x, y)], H['up']) for x, y in N]; [put(m1 if x < d else m2, o['lower'], [(x, y)], H['low']) for x, y in N] if lod < 2 else None; cellar(b, m1, [p for p in N if p[0] < d], T, H); cellar(b, m2, [p for p in N if p[0] > d], T, H)
    bands(m1, T, H); bands(m2, T, H); quoins_at(b, m1, (0, 2, 3, 7), T, H); quoins_at(b, m2, (0, 1), T, H)
    if lod < 2: g.plate(rect(-.62, 6.02, .62, 6.62), -.02, .05, T, F=m1.walls[4].F.at(W['C'][1] - c, 0, 0), bevel=.02, w=.5)      # blank tablet
    # cornice and roofs
    path = arr([(X0, YNW), (XW, YNW), (XW, YS), (a, YS), (a, YP), (c, YP), (c, YS), (d, YS), (d, YP), (e, YP), (e, YS), (X0, YS)]); wood_cornice(b, path, CT, h=CE - CT)
    K = dict(A='TST', B='STS', C='TGT', D='STS', E='TST'); H_ = []; q = 0
    for k, m, y in (('A', m1, YS), ('B', m1, YP), ('C', m1, YS), ('D', m2, YP), ('E', m2, YS)): H_ += dormers(b, m, [((x, y), t) for x, t in zip(W[k], K[k])])
    for k in 'ABCDE':
        for x in W[k]:
            if x < -17: H_ += dormers(b, m1 if x < d else m2, [((x, YNW), 'TS'[q % 2])])
            q += 1
    B = slope(b, offset(path, .6, False), CE, ZB, 1.12, SLATE, H_, hips=METAL, curb=(METAL, .10, .08), scale=lambda n: n[1] < .5); up = roofs.make(b, m1, 'hip', 20.2, ring=B, gables=[len(B) - 1], z=ZB + .07, overhang=0, verge=0, eave=None, mat=ROOF, rows=False, join=False, cap=METAL)
    pipes(b, [(m1, a - .18, YS), (m1, c + .18, YS), (m1, d - .18, YS), (m2, e + .18, YS)])
    # roof furniture: three vents, a square stack, the flat lift head beside the dome block
    if lod < 2:
        for x, y in ((-54.5, .35), (-51.6, .35), (-22.7, .35)): vent(b, x, y, up.z(x, y), .42, .75)
        g.box(-49.17, -48.57, .75, 1.35, 15.4, 17.22, ('metal_panel_grey', '#a9adad'), skip='d', bevel=.012); g.box(-49.22, -48.52, .7, 1.4, 17.22, 17.29, ('metal_panel_grey', '#8f9494'), bevel=.01)
    g.box(-17.1, X0, 2.0, 5.2, 13.2, 16.2, SLATE, skip='d'); g.box(-17.2, X0, 1.9, 5.3, 16.2, 16.32, METAL)
    annex(b, m1); front_steps(b, m1, W['B'][1], YP, H['door'], rails=True, mat=('granite_grey', (.80, .74, .62)), w=2.9); front_steps(b, m2, W['D'][1], YP, H['door']); memorial(b)
    if lod < 2:   # sunk area with a railing at the west end, floodlight and conduit, lamp by the door, fire inlet
        x = XW - 1.9; h = lambda y: b.ground(x, y); rail = [(XW - .05, 2.3, h(2.3)), (x, 2.3, h(2.3)), (x, .5, h(.5)), (x, -1.25, h(-1.25))]; b.railing(rail, h=1.12, step=0, post=1.3, rails=(.52,), r=.024); g.tube([(x + .05, 1.6, h(1.6) + .1), (x + .05, .1, h(.1) + 1.1)], .021, 'iron_black', n=6)
        w = m1.walls[7]; u = lambda y: YNW - y; fine.lamp(w, u(1.72), 4.56, 'pack'); fine.conduit(w, [(u(1.5), 4.6), (u(.2), 4.6), (u(.08), 4.45), (u(.08), 1.5), (u(-.25), 1.3)], r=.014); fine.lamp(m1.walls[2], -49.95 - a, 4.2, 'jar')
        F = m1.walls[4].F.at(W['C'][0] - c, .62, -.10); [g.lathe([(.05, 0), (.05, .05), (.082, .055), (.082, .10), (.03, .105), (0, .11)], ('paint_smooth', '#a5201b'), F.at(k, 0, 0), seg_=14, bevel=0) for k in (-.17, .17)]


def vent(b, x, y, z, r, h):
    b.g.lathe([(r * .7, -.4), (r * .7, h * .55), (r, h * .6), (r, h * .82), (r * .5, h), (0, h * 1.02)], ('paint_smooth', '#dcdcd8'), Frame((x, y, z)), seg_=[14, 6, 4][b.lod], smooth=50, bevel=0)


def front_steps(b, m, x, y, z, rails=False, mat=('granite_grey', (.62, .60, .56)), sides=(1, 1), w=3.0, d=.55, n=None, run=.32, srun=.32):
    q = m.at(x, y); u = float((arr([x, y]) - q.p0) @ q.d); gz = b.ground(*q.xy(u, 2.4)); n = n or max(3, int(round((z - gz) / .205))); rise = (z - gz) / n; F = q.plan(u, z); steps3(b, F, w, d, n, rise, run, mat, sides, srun=srun)
    if rails: [handrail(b, F, s * w * .42, d, n, rise, run) for s in (-1, 1)]


def memorial(b):
    """Stone bench with a tablet on the grass before the middle part."""
    if b.lod == 2: return
    x, y = W['C'][1] - .05, -10.4; z = b.ground(x, y); M = ('granite_grey', (.42, .42, .42)); b.box(x - 2.8, x + 2.8, y - .42, y + .42, z - .3, z + .46, M, skip='d', bevel=.025, w=.5); b.box(x - .8, x + .8, y - .22, y + .36, z + .46, z + 1.42, M, skip='d', bevel=.03, w=.5); b.box(x - .5, x + .5, y - .245, y - .2, z + .66, z + 1.22, 'bronze_patina', skip='b', bevel=.008); b.solid([(x - 2.8, y - .42), (x + 2.8, y - .42), (x + 2.8, y + .42), (x - 2.8, y + .42)], z, z + 1)


def annex(b, m):
    """Low wing behind the first pavilion. Outline and roof from the lidar, walls guessed."""
    R = [(-53.3, YNW - .1), (-44.3, YNW - .1), (-44.3, 11.6), (-53.3, 11.6)]; a = b.mass(R, 9.05, wall=STONE[0], name='annex'); a.walls[0].off(); op = sash(1.0, 1.9, lights=(2, 2), surround='lintel', trim=TW); [a.walls[2].put(op, u, z) for u in (1.9, 7.1) for z in (1.6, 5.3)] if b.lod < 2 else None; a.walls[2].put(door(1.15, 2.4, style='panel', surround='lintel', trim=TW), 4.5, b.ground(-48.8, 12.2) + .1) if b.lod < 2 else None; a.walls[1].put(op, 2.6, 5.3)
    a.band('flat', 8.85, h=.22, out=.12, mat=WHITE_); a.roof('hip', 15, ring=offset(ccw(arr(R)), 0), overhang=.32, mat=ROOF, rows=False)


# ------------------------------------------------------------------ east wing
def east(b):
    lod, g = b.lod, b.g; T = TE; o = openings(b, T); a, c, d, e = EX; xb = XE - .45; D = STONE[3]; H = HE
    m1 = b.mass([(X1, YS), (a, YS), (a, 0), (X1, 0)], CE - .1, wall=STONE[2], name='east wing, first part'); [m1.walls[i].off() for i in (1, 2, 3)]
    m2 = b.mass([(a, YP), (c, YP), (c, YS), (d, YS), (d, YP), (e, YP), (e, YS), (xb, YS), (xb, 0), (a, 0)], CE - .1, wall=D, name='east wing'); [m2.walls[i].off() for i in (7, 8)]
    mn = b.mass([(X1, 1), (xb, 1), (xb, YNE), (X1, YNE)], CE - .1, wall=BUFF, name='east wing, north wall'); [mn.walls[i].off() for i in (0, 1, 3)]; b.solid([(X1, YP), (XE, YP), (XE, YNE), (X1, YNE)], -1, ZB)
    for m, k, y in ((m1, 'A', YS), (m2, 'B', YP), (m2, 'C', YS), (m2, 'D', YP), (m2, 'E', YS)):
        P = [(x, y) for x in E[k]]; [put(m, o['upper_ac' if (k, i) in (('D', 2), ('E', 0)) else 'upper'], [q], H['up']) for i, q in enumerate(P)]
        if y == YP: put(m, o['lower'], [P[0], P[2]], H['low']); put(m, o['shop' if k == 'B' else 'door'], [P[1]], H['door'])
        else: [put(m, o['lower_ac' if (k, i) in (('E', 0), ('E', 2)) else 'lower'], [q], H['low']) for i, q in enumerate(P)]; cellar(b, m, P, T, H)
    bands(m1, T, H, [m1.walls[0]]); bands(m2, T, H); quoins_at(b, m2, (0, 1, 4, 5), T, H)
    # yellow brick end
    me = b.mass([(xb, YS), (XE, YS), (XE, YNE), (xb, YNE)], CE - .1, wall=BUFF, name='east end'); [me.walls[i].off() for i in (2, 3)]; w = me.walls[1]; zr = 16.72; ty = (YS + YNE) / 2; z_ = lambda y: min(CE + (YS - .6 - y) * -3 / 1.12, CE + (YNE + .45 - y) * 3 / 1.5, zr - abs(y - ty) * .335) + .14; w.top = [(y - YS, z_(y)) for y in (YS, -6.45, ty, 7.45, YNE)]
    k = K_NORTH; ew = ArchSash(1.15, 2.55, None, **k); e1 = ArchSash(1.15, 3.1, None, **k); e2 = ArchSash(1.1, 2.1, None, **k); Y = (-4.15, -.5, 2.05, 5.7); [w.put(op, y - YS, z) for y in Y for op, z in ((ew, 6.95), (e1, 2.1), (e2, 12.1))]
    cellar(b, me, [(XE, y) for y in Y], TE, H); base = [(xb + .1, YS - .06), (XE + .06, YS - .06), (XE + .06, YNE), (xb + .1, YNE)]; mb = b.mass(base, .98, wall=D, name='east end, base'); [mb.walls[i].off() for i in (2, 3)]; me.band([(0, 0), (.07, 0), (.07, .1), (0, .14)], .98, mat=TE, sides=[me.walls[0], w])
    if lod < 2:
        for y in (-2.35, 4.0): F = w.F.at(y - YS, 0, 0); g.box(-.45, .45, .985, 13.9, -.02, .22, BUFF, F=F, skip='d', bevel=.01); g.plate(arr([(-.02, 0), (.26, 0), (.26, .06), (-.02, .42)]), -.48, .48, TE, F=F * Frame((0, 13.9, 0), (0, 0, 1), (0, 1, 0)), back=True, bevel=.012)
    gable(b, w, z_, ty); east_pipes(b, m2.walls[6])
    # cornice, slopes, upper roof
    S = arr([(X1, YS), (a, YS), (a, YP), (c, YP), (c, YS), (d, YS), (d, YP), (e, YP), (e, YS), (XE, YS)]); N = arr([(XE, YNE), (X1, YNE)]); wood_cornice(b, np.concatenate([S, [(XE, YS + .55)]]), CT, h=CE - CT, only=lambda x, y: x < XE - .1); g.sweep(N - [[.012, 0], [0, 0]], [(0, 0), (.08, 0), (.08, .12), (.3, .3), (.44, .36), (.44, .56), (0, .6)] if lod < 2 else [(0, .1), (.44, .36), (.44, .56), (0, .6)], WHITE_, z=CE - .56)
    K = dict(A='TST', B='OHO', C='TST', D='OHO', E='TST'); H_ = []
    for k, m, y in (('A', m1, YS), ('B', m2, YP), ('C', m2, YS), ('D', m2, YP), ('E', m2, YS)): H_ += dormers(b, m, [((x, y), t) for x, t in zip(E[k], K[k])])
    X = np.concatenate([np.linspace(10.4, 31.9, 10), np.linspace(39.4, 56.2, 8)]); HN = dormers(b, mn, [((x, YNE), 'N') for x in X]); S2, N2 = S.copy(), N.copy(); S2[-1, 0] = N2[0, 0] = XE - .365; BS = slope(b, offset(S2, .6, False), CE, ZB, 1.12, SLATE, H_, hips=METAL, curb=(METAL, .10, .08), scale=True); BN = slope(b, offset(N2, .45, False), CE, ZB, 1.5, SLATE, HN, hips=None, curb=(METAL, .12, .10)); BS[-1, 0] = BN[0, 0] = XE - .36
    up = roofs.make(b, m2, 'hip', 18.0, ring=np.concatenate([BS, BN]), gables=[len(BS) - 1, len(BS) + 1], z=ZB + .07, overhang=0, verge=0, eave=None, mat=ROOF, rows=False, join=False, cap=METAL)
    pipes(b, [(m1, a - .18, YS), (m2, c + .18, YS), (m2, d - .18, YS), (m2, e + .18, YS)])
    # long roof lights, vents, lift head, stair tower
    F = up.face('N').frame(); G = lambda x: F.o[0] - x
    for x0, x1 in ((12.1, 27.5), (41.0, 55.0)):
        L = x1 - x0; v0, v1 = 4.75, 6.75; Q = F.at(G(x1), v0, 0); g.plate(poly(rect(0, 0, L, v1 - v0)).difference(poly(rect(.12, .12, L - .12, v1 - v0 - .12))), -.1, .30, METAL, F=Q, bevel=.01) if lod == 0 else None; g.glass(rect(.1, .1, L - .1, v1 - v0 - .1) if lod == 0 else rect(0, 0, L, v1 - v0), .22, (L, v1 - v0), org=(0, 0), F=Q, lights=(int(L / .78), 1), bar=.05, frame=.04, color='#8d9190', lit=.4)
        if lod == 0: [g.box(x - .025, x + .025, .1, v1 - v0 - .1, .2, .27, METAL, F=Q, bevel=0, skip='dfb') for x in np.linspace(0, L, int(L / .78) + 1)[1:-1]]
    if lod < 2: [vent(b, x, y, up.z(x, y), .5, .9) for x, y in ((29.2, 1.9), (30.5, 3.3), (34.9, 1.1))]
    g.box(X1, 11.8, .9, 4.4, 14.5, 16.65, SLATE, skip='d'); tower(b, up)
    front_steps(b, m2, E['B'][1], YP, H['door'], w=3.2); front_steps(b, m2, E['D'][1], YP, H['door'], rails=True, mat=('granite_grey', (1.0, .98, .93)), w=3.0, d=.9)
    nw = ArchSash(1.1, 2.7, None, **K_NORTH); [mn.walls[2].put(nw, xb - x, 2.0) for x in X]; [mn.walls[2].put(nw, xb - x, 6.9) for x in X[:2]]


def gable(b, w, z_, ty):
    """Brick gable that follows the mansard, with its coping, back face and the feet over the cornice."""
    g, lod = b.g, b.lod; Y = [YS - .52, YS, -6.45, ty, 7.45, YNE, YNE + .36]; T = arr([(y - YS, z_(y)) for y in Y]); g.sweep(T[::-1], [(0, -.42), (.09, -.42), (.12, -.18), (.09, .06), (0, .06), (0, 0)] if lod == 0 else [(0, -.42), (.1, -.42), (.1, .06), (0, .06)], TE, F=w.F, turn=5, w=.55)
    B = np.concatenate([T, [(YNE + .36 - YS, CE), (YS - .52 - YS, CE)]]); g.plate(B, -.37, -.355, BUFF, F=w.F, back=True, front=False, sides=False, bevel=0, uv=(w.u0, -w.m.v0), w=.45); [g.plate(q, -.02, 0, BUFF, F=w.F, bevel=0, sides=False) for q in (arr([(-.52, CE), (0, CE), (0, z_(YS)), (-.52, z_(YS - .52))]), arr([(w.L, CE), (w.L + .36, CE), (w.L + .36, z_(YNE + .36)), (w.L, z_(YNE))]))]


def east_pipes(b, w):
    """Test header and standpipes at the south-east corner (photograph of 2015)."""
    if b.lod: return
    g = b.g; red = ('paint_smooth', '#a81f1a'); al = ('aluminium', '#b9bbba'); F = w.F; z = b.ground(56.6, YS - .5)
    g.tube([(*w.xy(6.55, -.1), z + .62), (*w.xy(6.55, .30), z + .62), (*w.xy(7.55, .34), z + .56), (*w.xy(8.75, .36), z + .50)], .085, al, n=10); g.lathe([(.085, 0), (.13, 0), (.13, .025), (.085, .025)], al, w.plan(6.55, z + .62, .06) * Frame((0, 0, 0), (1, 0, 0), (0, 0, 1)), seg_=14, bevel=0)
    for u_ in (8.85, 9.25):
        p = w.xy(u_, .42); g.tube([(*p, z - .2), (*p, z + 1.02)], .057, red, n=10); g.lathe([(.09, .82), (.09, .86), (.075, .88), (.075, .98), (.09, 1.0), (.09, 1.04), (.05, 1.08), (.05, 1.14), (0, 1.15)], red, Frame((*p, z)), seg_=14, smooth=50)
        for q in (.35, .7): g.tube([(*p, z + q), (*(p + w.n * .17), z + q)], .038, red, n=8); g.lathe([(.062, 0), (.062, .02), (.05, .022), (0, .022)], red, Frame((*(p + w.n * .17), z + q), (*w.d, 0), (0, 0, 1)), seg_=12, bevel=0)


def tower(b, up):
    """Stair tower behind the east wing, 4.1 by 3.5 m, ridge at 15.0 (lidar). Walls guessed."""
    m = b.mass([(33.75, YNE - .4), (37.85, YNE - .4), (37.85, 12.0), (33.75, 12.0)], 14.4, wall=BUFF, name='stair tower'); m.walls[0].off(); m.roof('gable', 15.5, ridge='y', ring=[(33.75, 5.0), (37.85, 5.0), (37.85, 12.0), (33.75, 12.0)], gables=[0, 2], overhang=.12, verge=.12, mat=ROOF, rows=False, eave='thin'); m.walls[2].top = [(0, 14.4), (2.05, 14.92), (4.1, 14.4)]
    if b.lod < 2: m.walls[2].put(sash(1.2, 1.9, lights=(2, 2)), 2.05, 11.75)


# ------------------------------------------------------------------ the dome block
def block(b):
    lod, g = b.lod, b.g; ring = arr([(X0, D0), (XA, D0), (XA, DC), (XB_, DC), (XB_, D0), (X1, D0), (X1 + .003, DP), (X1, D1), (X0, D1), (X0 - .003, DP)]); LL = STONE[4]
    pv = b.mass(ring, 12.38, bottom=.85, wall=LIME, name='dome block', corner=.02); [pv.walls[i].off() for i in (2, 6, 7, 8)]
    ct = b.mass([(XA, DC), (XB_, DC), (XB_, DC + 1), (XA, DC + 1)], 12.38, bottom=.85, wall=LL, name='dome block, centre'); [ct.walls[i].off() for i in (1, 2, 3)]
    P1 = PO + .10; bs = b.mass([(X0 - P1, D0 - P1), (XA + .10, D0 - P1), (XA + .10, DC - .10), (XB_ - .10, DC - .10), (XB_ - .10, D0 - P1), (X1 + P1, D0 - P1), (X1 + P1, DP), (X0 - P1, DP)], .92, wall=LL, name='dome block, base'); bs.walls[6].off()
    nb = b.mass([(X0, DP), (X1, DP), (X1, D1), (X0, D1)], 12.38, wall=BUFF, name='dome block, north'); nb.walls[0].off(); b.solid(ring, -1, 17.9)
    # basement lights; plinth course; second course under the windows
    c = -2.70; X = c + (np.arange(5) - 2) * 2.28; bw = Window(1.12, .62, kind='fixed', lights=(2, 1), sill=None, recess=.18); q = bs.walls[2]; zb = .18; [q.put(bw, float(x - q.p0[0]), zb) for x in X] if lod < 2 else None; sb = Window(.72, .62, kind='fixed', lights=(1, 1), sill=None, recess=.18)
    for i, xc in ((0, (X0 + XA) / 2), (4, (XB_ + X1) / 2)): q = bs.walls[i]; [q.put(sb, float(xc + s * .72 - q.p0[0]), zb) for s in (-1, 1)] if lod < 2 else None
    g.sweep(np.concatenate([[(X0 - P1, DP)], bs.R[:7]]), [(-.1, 0), (.03, 0), (.03, .40), (-.02, .48), (-.12, .50)], LIME, z=.90, w=.5); g.sweep([(XA, DC), (XB_, DC)], [(0, 0), (.09, 0), (.09, .24), (.02, .35), (0, .36)], LIME, z=1.96, w=.5)
    # centre: five flat-headed windows under three separate stones, five round ones with five
    k = dict(lights=(2, 1), trim=LIME, corbels=False, sill_h=.15, ext=.20); lw = ArchSash(1.47, 2.71, [('j',)], head='flat', **k); uw = ArchSash(1.47, 2.78, [(0, .82, 1.17, .24, .33)] + [(t * s, .83, r, .22, v) for t, r, v in ((37, 1.17, .30), (71, 1.05, .27)) for s in (-1, 1)], seg=7, **k); w = ct.walls[0]
    for x in X: u = float(x - XA); w.put(lw, u, 3.21); w.put(uw, u, 7.79)
    for s, i, j in ((-1, 0, 9), (1, 4, 5)): pavilion(b, pv, i, j, s)
    order(b, ring); attic(b, ring); dome(b); north(b, nb); side_walls(b)


UA, UB = .88, 1.05                                                                   # width of the corner pier on each face, of the other pier
R_, ZA, ZF = 1.165, 4.735, 1.5                                                       # side arches: half width, height of their centre, porch floor
RW, ZW, ZS = .73, 9.80, 7.78                                                         # windows over them: half width, centre of the arch, sill
HC, TC = .354, 11.70                                                                 # height of a course, top joint
GAP = .07                                                                            # the hole in the wall is this much wider than the arch: the stones line it


def pavilion(b, m, i, j, s):
    """One corner: its south face (wall i) and outer face (wall j). s = -1 west, 1 east. Porch behind the arches."""
    lod, g = b.lod, b.g; uo = b.kept.setdefault('pavwin', ArchSash(2 * RW, 2.75, None, lights=(2, 1), trim=LIME, corbels=False, sill_h=.14, ext=.16, seg=7))
    for k, w in ((0, m.walls[i]), (1, m.walls[j])):
        L = w.L; a, e = (UA, L - UB) if (s < 0) == (k == 0) else (UB, L - UA); uc = (a + e) / 2; F = w.F; w.put(uo, uc, ZS); hw = R_ + (GAP if lod == 0 else 0); w.hole(opening_ring(2 * hw, ZA + hw - ZF, 'round', None, (10, 4, 2)[lod]), .5, LIME, uc, ZF)
        if lod == 2: g.plate(opening_ring(2 * R_, ZA + R_ - ZF, 'round', None, 2) + [uc, ZF], -.02, .02, ('metal_dark', (1.2, 1.1, 1.0)), F=F, sides=False)
        elif lod == 0: banded(b, w, a, e, uc)
        if lod < 2: g.box(a, uc - R_, 1.40, 2.52, -.02, .07, LIME, F=F, bevel=.014, skip='d'); g.box(uc + R_, e, 1.40, 2.52, -.02, .07, LIME, F=F, bevel=.014, skip='d')
        if k == 0 and lod < 2: pierced(b, w, uc)
        if k == 0: xm = float(w.xy(uc)[0])
        else: yc = float(w.xy(uc)[1])
    piers(b, s)
    if lod == 2: return
    # the porch: floor, brick walls, ceiling, glazed door in the north wall
    x0, x1 = (X0 + .5, XA - .45) if s < 0 else (XB_ + .45, X1 - .5); y0, y1, z0, z1 = D0 + .5, -8.2, ZF + .005, 6.35; g.box(x0 - .49, x1 + .49, y0 - .40, y1 + .1, z0 - .3, z0, 'bluestone_smooth', skip='d', bevel=.01); br = ('brick_red_old', (1.35, 1.25, 1.1)); g.face([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], ('stucco', '#cfc6b4'), n=(0, 0, -1), w=.5)
    xi, n = (x1, -1) if s < 0 else (x0, 1); g.face([(xi, y0, z0), (xi, y1, z0), (xi, y1, z1), (xi, y0, z1)], br, n=(n, 0, 0), w=.4); O = opening_ring(2 * (R_ + GAP), ZA + R_ + GAP - ZF, 'round', None, 8)
    x, n = (x0, 1) if s < 0 else (x1, -1); V, I = tri_poly(poly(rect(y0, z0, y1, z1)).difference(poly(O + [yc, ZF]))); g.add(np.c_[np.full(len(V), x), V], (n, 0, 0), V, I, br, w=.4)          # inner faces round the arches
    V, I = tri_poly(poly(rect(x0, z0, x1, z1)).difference(poly(O + [xm, ZF]))); g.add(np.c_[V[:, 0], np.full(len(V), y0), V[:, 1]], (0, 1, 0), V, I, br, w=.4)
    F = Frame.wall((x0, y1), (x1, y1)); dr = b.kept.setdefault('porchdoor', FanDoor(1.95, 3.85, leaf='glazed', bar_y=2.75, stones=(), frame=('paint_smooth', '#cfcabd'))); L = x1 - x0; D = opening_ring(1.95, 3.85, 'round', None, 8) + [xm - x0, z0]; g.plate(poly(rect(0, z0, L, z1)).difference(poly(D)), -.2, 0, LIME, F=F, bevel=.01); p = b.cached('porchdoor', lambda p: dr.draw(p, p.lod)); g.merge(p, F.at(xm - x0, z0, 0)); b.lamp(xm, (y0 + y1) / 2, 5.9)
    b.walk([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0)


def tri_poly(P):
    from kit.core import tri2d
    V, I, n = [], [], 0
    for R in polys(P): v, t = tri2d(R); V.append(v); I.append(t + n); n += len(v)
    return np.concatenate(V), np.concatenate(I)


def banded(b, w, a, e, uc):
    """Limestone in courses with sunk level joints. Round the arches the joints leave the opening square to it and then turn level, as in the photographs.
    The stones of the lower arch run through the wall and line the opening, so the joints show in the soffit too."""
    g = b.g; F = w.F; gp = .046; Z = TC - HC * np.arange(28); deep = -.5
    lay = lambda P, z0=0.: [g.plate(tidy(r[0]), z0, .066, LIME, F=F, bevel=.02, tint=tone(g, .06), w=.40 + g.rng.uniform(-.04, .06)) for r in polys(P) if abs(area(r[0])) > .008]
    O = shapely.unary_union([Polygon(circle(uc, ZA, R_, 56)), sbox(uc - R_, 0, uc + R_, ZA)]); Ow = shapely.unary_union([Polygon(circle(uc, ZW, RW, 40)), sbox(uc - RW, ZS - .15, uc + RW, ZW), sbox(uc - RW - .17, ZS - .16, uc + RW + .17, ZS + .02)])
    def fan(zc, r, top, n, th0, z0):
        """Key and n - 1 stones a side: joint lines that start at the opening and end level at the piers."""
        lv = [top - HC * q for q in range(n)]; th = np.linspace(math.radians(th0), math.acos((lv[-1] - zc) / r), n); X = [((h - zc) * math.tan(t), h) for t, h in zip(th, lv)]; arc = lambda t0, t1: [(r * math.sin(t), zc + r * math.cos(t)) for t in np.linspace(t0, t1, 4)]
        lay(poly(arr(arc(-th[0], th[0]) + [X[0], (-X[0][0], X[0][1])]) + [uc, 0]).buffer(-gp / 2, join_style='mitre'), z0)
        for s in (-1, 1):
            edge = (e - uc) if s > 0 else (uc - a)
            for q in range(n - 1): P = arr(arc(th[q], th[q + 1]) + [X[q + 1], (edge + gp / 2, lv[q + 1]), (edge + gp / 2, lv[q]), X[q]]) * [s, 1] + [uc, 0]; lay(poly(P).buffer(-gp / 2, join_style='mitre'), z0)
        return lv
    lo = fan(ZA, R_, TC - HC * 14, 6, 8.5, deep); hi = fan(ZW, RW, TC - HC * 2, 4, 9.5, 0.)
    def course(zt, zb, hole=None, z0=0.):
        Q = sbox(a, zb + gp / 2, e, zt - gp / 2)
        if hole is not None: lay(Q.difference(hole), z0); return
        X = [a] + sorted(a + (e - a) * (np.arange(1, 3) / 3 + g.rng.uniform(-.12, .12, 2))) + [e]      # upright joints are hairlines
        for x0, x1 in zip(X[:-1], X[1:]): lay(Q.intersection(sbox(x0 + .002, 0, x1 - .002, 99)), z0)
    for q in range(27):
        zt, zb = Z[q], max(Z[q + 1], 2.52)
        if zt - zb < .1: continue
        if zt > hi[0] + .01: course(zt, zb)
        elif lo[0] + .01 < zt < hi[-1] + .01: course(zt, zb, Ow if zt > ZS - .2 else None)
        elif zt < lo[-1] + .01: course(zt, zb, O, deep)
    g.plate(rect(a, TC + gp / 2, e, 12.36), 0, .05, LIME, F=F, bevel=.01, w=.45)


DIE = [(0, 0), (.09, 0), (.09, .50), (.13, .53), (.13, .58), (.09, .60)]
FOOT = [(.09, 0), (.12, .0), (.12, .14), (.135, .16), (.145, .22), (.135, .28), (.09, .31), (.075, .36), (.09, .40), (.095, .44), (.075, .48), (.02, .52), (0, .58)]
CAP = [(0, 0), (.025, .01), (.025, .05), (0, .06), (0, .22), (.03, .24), (.03, .28), (.05, .31), (.10, .42), (.11, .46), (.14, .47), (.14, .60), (.15, .61), (.15, .64), (0, .66)]
def piers(b, s):
    """The corner pier wraps the corner; one more at the inner edge of the front and one at the back of the side."""
    g, lod = b.g, b.lod; T = LIME; o = PO; f = lambda P: arr(P) if s < 0 else arr([(X0 + X1 - x, y) for x, y in P])[::-1]; xi = X0 + (XA - X0 if s < 0 else X1 - XB_)
    runs = [f([(X0, D0 + UA), (X0 - o, D0 + UA), (X0 - o, D0 - o), (X0 + UA, D0 - o), (X0 + UA, D0)]), f([(xi - UB, D0), (xi - UB, D0 - o), (xi, D0 - o), (xi, DC + .02)]), f([(X0, DP), (X0 - o, DP), (X0 - o, DP - UB), (X0, DP - UB)])]
    plans = [f([(X0 + .05, D0 + UA), (X0 - o, D0 + UA), (X0 - o, D0 - o), (X0 + UA, D0 - o), (X0 + UA, D0 + .05), (X0 + .05, D0 + .05)]), f([(xi - UB, D0 + .05), (xi - UB, D0 - o), (xi + .001, D0 - o), (xi + .001, D0 + .05)]), f([(X0 + .05, DP), (X0 - o, DP), (X0 - o, DP - UB), (X0 + .05, DP - UB)])]
    if lod == 2: return
    for R, P in zip(runs, plans):
        P = ccw(P)
        if lod: g.prism(P, 1.40, 12.36, T, top=False, corner=0, bevel=0); continue
        Z = np.linspace(2.56, 11.76, 7); [g.prism(P, z0 + .002, z1 - .002, T, top=False, corner=.012, bevel=0, tint=tone(g, .05), w=.40) for z0, z1 in zip(Z[:-1], Z[1:])]
        for z, pr in ((1.40, DIE), (2.0, FOOT), (11.70, CAP)): g.sweep(R, pr, T, z=z, bevel=.005, w=.45)
        for p, q in seg(R, False):   # eggs under the abacus
            n = int(np.linalg.norm(q - p) / .125)
            if n > 1: d = unit(q - p); nn = arr([d[1], -d[0]]); [g.ball((*(p + (q - p) * (t + .5) / n + nn * .078), 12.075), .036, T, squash=1.35, n=5) for t in range(n)]


def pierced(b, w, uc):
    """Open stone panel in the porch arch: three wheels of petals between rails."""
    g = b.g; F = w.F.at(uc, ZF, 0); H = []; r = R_ + (GAP - .005 if b.lod == 0 else 0)
    if b.lod: g.box(-r, r, 0, .66, -.3, -.04, LIME, F=F, skip='lr', bevel=0); return
    for x in (-.74, 0, .74):
        for t in range(8): A = math.radians(t * 45 + 22.5); q = shapely.affinity.rotate(Polygon([(.05, -.0), (.16, -.052), (.235, -.03), (.235, .03), (.16, .052)]), math.degrees(A), origin=(0, 0)); H.append(shapely.affinity.translate(q, x, .30))
    g.plate(poly(rect(-r, .02, r, .56)).difference(shapely.unary_union(H)), -.22, -.10, LIME, F=F, bevel=.006, back=True)
    for y0, y1, o in ((-.02, .06, .0), (.53, .67, .03)): g.box(-r, r, y0, y1, -.3, o, LIME, F=F, bevel=.012, skip='lr')
    for x in (-1.13, -.37, .37, 1.13): g.box(x - .05, x + .05, .05, .54, -.24, -.05, LIME, F=F, bevel=.01, skip='fbd')


CROWN = [(0, 0), (.05, 0), (.05, .06), (.09, .08), (.12, .15), (.12, .44), (.88, .46), (.88, .42), (.92, .42), (.92, .66), (.94, .69), (.97, .76), (1.03, .86), (1.09, .93), (1.11, .96), (1.11, 1.02), (0, 1.13)]
ACROWN = [(0, 0), (.05, 0), (.05, .12), (.07, .14), (.07, .30), (.14, .34), (.17, .38), (.34, .40), (.34, .37), (.36, .37), (.36, .54), (.39, .57), (.43, .66), (.47, .74), (.47, .80), (0, .88)]
def order(b, ring):
    """Architrave, triglyph frieze and the white mutule cornice right round the block."""
    lod, g = b.lod, b.g; W_ = ('paint_smooth', '#dedcd3'); z = 12.36
    g.sweep(ring, [(0, -.05), (.07, 0), (.07, .15), (.10, .17), (.10, .34), (.13, .36), (.16, .40), (.16, .46), (.044, .47), (.044, 1.24)] if lod == 0 else [(.02, -.2), (.05, 0), (.05, 1.24)], LIME, z=z, closed=True, w=.45)
    g.sweep(ring, CROWN if lod == 0 else [(.05, 0), (.12, .44), (.9, .44), (1.1, .98), (0, 1.13)] if lod == 1 else [(.05, .1), (1.05, .5), (1.05, 1.02), (0, 1.13)], W_, z=13.56, closed=True, w=.42)
    if lod: return
    def bay(p):
        for x in (-.15, 0, .15): p.plate(rect(x - .055, 0, x + .055, .60), .03, .10, LIME, bevel=.008)
        p.box(-.25, .25, .60, .69, .03, .12, LIME, bevel=.006, skip='db'); p.box(-.25, .25, -.13, -.075, .05, .185, LIME, bevel=.006, skip='db'); [p.box(x - .025, x + .025, -.20, -.13, .06, .17, LIME, bevel=0, skip='db') for x in np.linspace(-.2, .2, 6)]
        p.box(-.27, .27, .92, 1.13, .1, .84, W_, bevel=.012, skip='db')
    vis = lambda x, y: y < DP or y > D1 - .1 or (x > X1 - .1 and y > YNE) or (x < X0 + .1 and y > YNW); along(b, ring, b.cached('dtri', bay), 1.14, True, 12.89, .28, only=vis)


def attic(b, ring):
    lod, g = b.lod, b.g; a = b.mass(ring, 17.15, bottom=14.6, wall=LIME, name='attic', corner=.02); oc = Window(1.10, 1.10, 'circle', kind='fixed', lights=(2, 2), sill=None, surround='ring', sw=.27, recess=.16, trim=LIME) if lod < 2 else None; zc = 16.0; ap = .12
    def field(w, us, strips, ends):
        """Raised rails and strips round sunk panels, a round window in each big one."""
        if oc: [w.put(oc, u, zc - .55) for u in us]
        if lod: return
        e0, e1 = ends; X = sorted([e0] + strips + [e1]); H = [rect(p + .10, 15.36, q - .10, 16.70) for p, q in zip(X[:-1], X[1:]) if q - p > .35]; rd = shapely.unary_union([Polygon(circle(u, zc, .815, 40)) for u in us]); P = poly(rect(e0, 14.62, e1, 17.06)).difference(MultiPolygon([Polygon(h) for h in H])).difference(rd); g.plate(P, 0, .10, LIME, F=w.F, bevel=.016, w=.42)
        for h in H: P = poly(h).difference(poly(offset(h, -.07))).difference(rd.buffer(.03)); g.plate(P, 0, .045, LIME, F=w.F, chamfer=(.03, .03))
    # piers, wrapped round the corners; the cornice breaks forward over them
    boxes = []
    for f in (lambda x: x, lambda x: X0 + X1 - x):
        for x0, x1, y0, y1 in ((X0 - ap, X0 + .85, D0 - ap, D0 + .02), (X0 - ap, X0 + .02, D0 - ap, D0 + .85), (X0 + 4.4, X0 + 5.3, D0 - ap, D0 + .02), (X0 - ap, X0 + .02, DP - .9, DP), (X0 - ap, X0 + .85, D1 - .02, D1 + ap), (X0 - ap, X0 + .02, D1 - .85, D1 + ap)): p, q = sorted((f(x0), f(x1))); boxes.append(sbox(p, y0, q, y1))
    R = ccw(tidy(arr(shapely.unary_union([Polygon(ring)] + boxes).buffer(0).exterior.coords), eps=.01, colinear=.001))
    if lod < 2: g.prism(shapely.unary_union(boxes).difference(Polygon(ring).buffer(-.03)), 14.6, 17.1, LIME, top=False, corner=.014 if lod == 0 else 0, bevel=0)
    if lod == 0: g.sweep(R, [(0, 0), (.055, 0), (.055, .34), (.02, .39), (0, .40)], LIME, z=14.6, closed=True, w=.5)
    for i in (0, 4): w = a.walls[i]; field(w, [w.L / 2], [], (.85, w.L - .9) if i == 0 else (.9, w.L - .85))
    w = a.walls[2]; u = w.L / 2 - .02; field(w, [u + k * 3.40 for k in (-1, 0, 1)], [u + k * 1.70 for k in (-3, -1, 1, 3)], (0, w.L))
    for i in (5, 9): w = a.walls[i]; field(w, [2.665 if i == 5 else w.L - 2.665], [], (.85, w.L - .9) if i == 5 else (.9, w.L - .85))
    for i in (6, 8): w = a.walls[i]; V = sorted((y - DP) if i == 6 else (D1 - y) for y in (-5.05, -1.65, 1.75, 5.15)); field(w, V, [(V[k] + V[k + 1]) / 2 for k in range(3)], (0, 13.7) if i == 6 else (w.L - 13.7, w.L))
    w = a.walls[7]; field(w, [w.L / 2 + k * 3.40 for k in (-2, -1, 0, 1, 2)], [w.L / 2 + k * 1.70 for k in (-5, -3, -1, 1, 3, 5)], (.85, w.L - .85))
    g.sweep(R if lod < 2 else ring, ACROWN if lod == 0 else [(.05, 0), (.34, .38), (.47, .8), (0, .88)], LIME, z=17.02, closed=True, w=.5)
    if lod == 0: along(b, R, b.cached('adent', lambda p: p.box(-.045, .045, .155, .285, .06, .14, LIME, bevel=0, skip='db')), .155, True, 17.02, .05, only=lambda x, y: y < -2)


def dome(b):
    """Drum, ribbed dome and lantern. Every radius and height from the lidar, 20 ribs and 20 lantern openings from the photographs."""
    lod, g = b.lod, b.g; M = ('paint_smooth', '#eceeec'); C = Frame((-2.617, .089, 0)); n = [80, 30, 14][lod]; deck = ('roof_membrane', (.22, .20, .17))
    R = arr([(X0, D0), (XA, D0), (XA, DC), (XB_, DC), (XB_, D0), (X1, D0), (X1, D1), (X0, D1)]); g.prism(offset(R, .04), 17.8, 17.89, deck, sides=False, corner=0, bevel=0)
    drum = [(10.80, 17.9), (10.74, 18.4), (10.62, 19.0), (10.52, 19.42), (10.56, 19.46), (10.66, 19.5), (10.70, 19.62), (10.68, 19.74), (10.58, 19.80), (10.44, 19.86), (10.24, 19.97), (10.0, 20.12), (9.76, 20.32), (9.60, 20.56), (9.53, 20.8)]; D = [(9.53, 20.8), (9.47, 21.05), (9.41, 21.25), (9.17, 21.75), (8.79, 22.25), (8.27, 22.70), (7.75, 23.03), (7.25, 23.31), (6.75, 23.60), (6.25, 23.84), (5.75, 24.05), (5.25, 24.25), (4.75, 24.42), (4.25, 24.57), (3.6, 24.73), (3.0, 24.82)]
    g.lathe(drum if lod == 0 else [(10.8, 17.9), (10.55, 19.4), (10.7, 19.6), (9.6, 20.5), (9.53, 20.8)] if lod == 1 else [(10.8, 17.9), (10.6, 19.6), (9.5, 20.9)], M, C, seg_=n, bevel=.0, smooth=40, w=.45); P = arr(D)[::[1, 2, 5][lod]]; P = P if lod < 2 else arr([(9.5, 20.9), (8.27, 22.7), (6.25, 23.84), (3.0, 24.82)]); sheets(g, D, M, C) if lod == 0 else g.lathe(P, M, C, seg_=n, bevel=0, smooth=60, w=.38)
    if lod < 2:
        Q = arr(D)[1:] if lod == 0 else arr(D)[1::3]; t = np.gradient(Q, axis=0); nn = unit(np.stack([t[:, 1], -t[:, 0]], 1)); hw, h = .17, .055
        for i in range(20):
            a = TAU * (i + .5) / 20; er, et = arr([math.cos(a), math.sin(a)]), arr([-math.sin(a), math.cos(a)]); A = Q + nn * -.01; B = Q + nn * h; mk = lambda q, s: np.c_[np.outer(q[:, 0], er) + et * s, q[:, 1]]; cols = [mk(A, -hw), mk(B, -hw), mk(B, hw), mk(A, hw)]
            for j in range(3):
                c0, c1 = cols[j], cols[j + 1]; m = len(Q); V = np.concatenate([c0, c1]); I = np.concatenate([[(k, k + 1, m + k + 1), (k, m + k + 1, m + k)] for k in range(m - 1)]); N = np.c_[np.outer(nn[:, 0], er), nn[:, 1]] if j == 1 else np.tile([*(et * (-1 if j == 0 else 1)), 0], (m, 1)); g.add(V, np.concatenate([N, N]), np.concatenate([np.c_[np.zeros(m), np.arange(m) * .5], np.c_[np.ones(m) * .3, np.arange(m) * .5]]), I, M, w=.4, F=C)
    # corner roofs of pale metal over the two front pavilions
    for s, x in ((1, X0 - .32), (-1, X1 + .32)):
        y = D0 - .32; o, e, k, t = [arr([x + s * dx, y + dy, z]) for dx, dy, z in ((0, 0, 17.905), (5.2, 0, 17.91), (3.9, 3.9, 18.86), (0, 5.2, 17.91))]; f = METAL
        for tri in ([o, e, k], [o, k, t]): q = arr(tri); nq = unit(np.cross(q[1] - q[0], q[2] - q[0])); g.face(tri, f, n=nq if nq[2] > 0 else -nq, w=.45)
        for p, q in ((e, k), (k, t)): g.face([p - [0, 0, .1], q - [0, 0, 1.0], q, p], f, n=(s * (1 if p is e else 0), (0 if p is e else 1), 0), w=.45)
        if lod < 2: g.tube([o + [0, 0, .02], k + [0, 0, .02]], .04, f, n=5)
    # lantern
    cw = ('standing_seam', '#8b7963'); g.lathe([(3.18, 24.6), (3.18, 25.18)], M, C, seg_=n, bevel=0); g.lathe([(3.14, 25.98), (3.18, 26.0), (3.2, 26.06), (3.28, 26.12), (3.42, 26.22), (3.62, 26.33), (3.8, 26.39), (3.84, 26.40), (3.84, 26.5)] if lod == 0 else [(3.14, 25.98), (3.3, 26.12), (3.84, 26.40), (3.84, 26.5)], M, C, seg_=n, bevel=0, smooth=45, w=.42)
    g.lathe([(3.88, 26.46), (3.88, 26.52), (3.25, 26.70), (2.25, 27.04), (1.25, 27.37), (.5, 27.62), (.16, 27.74)] if lod == 0 else [(3.88, 26.46), (3.88, 26.52), (.16, 27.74)], cw, C, seg_=n if lod else 40, bevel=0, smooth=20, w=.5)
    if lod == 2: g.lathe([(3.16, 25.18), (3.16, 25.98)], ('metal_dark', (2, 2, 2)), C, seg_=n, bevel=0); return
    for i in range(20):
        a = 360 * i / 20 + 9; F = C.turn(a) * Frame((3.12, 0, 25.18), (0, 1, 0), (0, 0, 1)); g.box(.30, .70, 0, .82, -.12, .06, M, F=F, bevel=.012 if lod == 0 else 0, skip='dfb'); lv = i in (3, 13)
        if lv and lod == 0: [g.box(-.32, .32, y, y + .10, -.12, -.03, M, F=F.at(0, 0, 0), bevel=0, skip='d') for y in np.arange(.02, .8, .14)]
        g.glass(rect(-.36, 0, .36, .82), -.10, (.72, .82), org=(-.36, 0), F=F, lights=(1, 1), bar=.03, frame=0 if lod == 0 else .06, lit=.1)
    if lod == 0: [g.tube([(*(arr([math.cos(q), math.sin(q)]) * r0), z0) for r0, z0 in ((3.86, 26.54), (1.9, 27.17), (.2, 27.75))], .022, cw, C, n=4, w=.5) for q in np.arange(20) * TAU / 20 + .16]; g.lathe([(.30, 27.66), (.30, 27.76), (.16, 27.82), (.11, 27.95), (.2, 28.03), (.28, 28.14), (.24, 28.26), (.10, 28.34), (.13, 28.42), (.16, 28.5), (.07, 28.6), (.035, 28.75), (.0, 29.05)], ('copper_brown', (1.3, 1.2, 1.1)), C, seg_=12, smooth=60, bevel=0)


def sheets(g, D, M, C, gores=20, sub=4):
    """The dome's skin sheet by sheet: 20 gores between the ribs, each course laps 9 mm over the one below, every sheet with its own tone and a slight dent."""
    D = arr(D); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))]); n = 13; at = np.linspace(0, L[-1], n + 1); f = lambda t: np.stack([np.interp(t, L, D[:, 0]), np.interp(t, L, D[:, 1])], 1); m = 3; r = g.rng
    for j in range(n):
        t = np.linspace(at[j], min(L[-1], at[j + 1] + .03), m + 1); P = f(t); q = f(t + .02) - f(t - .02); nn = unit(np.stack([q[:, 1], -q[:, 0]], 1)); P = P + nn * np.linspace(.009, .0, m + 1)[:, None]
        for i in range(gores):
            a = np.linspace(TAU * i / gores, TAU * (i + 1) / gores, sub + 1); dent = r.normal(0, .0025, (m + 1, sub + 1)); dent[:, [0, -1]] = 0; R = P[:, :1] + dent; X = np.stack([R * np.cos(a), R * np.sin(a), np.repeat(P[:, 1:], sub + 1, 1)], 2); tl = r.normal(0, .006, 2); N = np.stack([nn[:, :1] * np.cos(a), nn[:, :1] * np.sin(a), np.repeat(nn[:, 1:], sub + 1, 1)], 2) + np.stack([-np.sin(a) * tl[0], np.cos(a) * tl[0], np.full(sub + 1, tl[1])], 1)[None]
            ix = np.arange((m + 1) * (sub + 1)).reshape(m + 1, sub + 1); A, B, E_, G = ix[:-1, :-1].ravel(), ix[:-1, 1:].ravel(), ix[1:, 1:].ravel(), ix[1:, :-1].ravel(); uv = np.stack([np.repeat((a * P[0, 0])[None], m + 1, 0), np.repeat(t[:, None], sub + 1, 1)], 2) + r.uniform(0, 2, 2); w = np.repeat(np.linspace(.62, .34, m + 1)[:, None], sub + 1, 1)
            g.add(X.reshape(-1, 3), unit(N).reshape(-1, 3), uv.reshape(-1, 2), np.concatenate([np.stack([A, B, E_], 1), np.stack([A, E_, G], 1)]), M, tone(g, .035), w.ravel(), C)
        r0, z0 = P[0]; g.lathe([(r0 - .012, z0 - .004), (r0, z0)], M, C, seg_=80, bevel=0, tint=arr([.45] * 3), w=.7)


def north(b, m):
    """Back of the dome block: yellow brick, tall windows. Guessed."""
    w = m.walls[2]; op = sash(1.5, 2.9, head='segmental', lights=(3, 2), surround='brickarch', trim=LIME, fw=.06); U = w.bays(7, .9, .9); [w.put(op, u, z) for u in U for z in (3.0, 7.9)]; m.band('belt', 1.7, h=.35, out=.08, mat=LIME, sides=[w, m.walls[1], m.walls[3]], over=True)


def side_walls(b):
    """Low limestone walls with capped piers beside the porches (tops 2.28 and 2.42 in the lidar), five brown steps between wall and block to a landing at 0.76,
    four more into the side arch."""
    g, lod = b.g, b.lod; ST = ('limestone_smooth', (.74, .69, .60)); br = ('sandstone_red', (.85, 1.05, 1.1)); top = .76; yc = (D0 + UA + DP - UB) / 2
    for s, xf, xw in ((-1, X0 - PO - .1, -18.1), (1, X1 + PO + .1, 12.78)):
        gz = min(b.ground(xw, -12), b.ground(xw, -8)); y0, y1 = -12.0, YS - .02; t = 2.28; g.box(xw - .17, xw + .17, y0, y1, gz - .5, t - .12, ST, skip='db', bevel=.012, w=.6); g.sweep(rect(xw - .17, y0, xw + .17, y1), [(0, 0), (.05, .02), (.07, .05), (.07, .13), (0, .17)], ST, z=t - .14, closed=True, w=.7) if lod == 0 else None; g.box(xw - .165, xw + .165, y0, y1, t - .1, t + .02, ST, skip='d', bevel=0, w=.7)
        for yp in (y0, y1 - .5): g.box(xw - .40, xw + .40, yp - .40, yp + .40, gz - .5, t - .05, ST, skip='d', bevel=.014, w=.6); g.box(xw - .5, xw + .5, yp - .5, yp + .5, t - .05, t + .12, ST, bevel=.03, w=.75) if lod < 2 else None; g.box(xw - .44, xw + .44, yp - .44, yp + .44, gz - .5, gz + .24, ST, skip='d', bevel=.014, w=.7) if lod == 0 else None
        a, c = sorted((xf, xw - s * .17)); gs = b.ground((a + c) / 2, -12.7); n = 5; rise = (top - gs) / n; run = .37; yt = -10.9; g.box(a + .004, c - .004, yt, YS + .02, gs - .3, top, br, skip='d', bevel=.012, w=.5)
        for i in range(1, n) if lod < 2 else (): g.box(a + .003 * (i % 3), c - .003 * (i % 3), yt - run * i, yt - run * (i - 1) + .03, gs - .3, top - rise * i, br, skip='d', bevel=.012, w=.5, tint=tone(g, .05))
        for i in range(4) if lod < 2 else (0,): x0, x1 = sorted((xf - s * .28, xf + s * (.04 + .34 * i))); r = (ZF - top) / 4; h = 1.10 + .10 * i; g.box(x0, x1, yc - h, yc + h, top - .1, ZF - r * i - .006, br if i else 'bluestone_smooth', skip='d', bevel=.012, w=.5, tint=tone(g, .05))
        b.walk([(a, yt), (c, yt), (c, YS), (a, YS)], top); b.walk([(a, yt - run * (n - 1)), (c, yt - run * (n - 1)), (c, yt), (a, yt)], [0, rise / run, top - rise / run * yt]); x0, x1 = sorted((xf - s * .3, xf + s * 1.06)); sl = -s * (ZF - top) / 1.02; b.walk([(x0, yc - 1.1), (x1, yc - 1.1), (x1, yc + 1.1), (x0, yc + 1.1)], [sl, 0, ZF - sl * xf]); b.solid(rect(xw - .35, y0 - .4, xw + .35, y1), gz - 1, t)
