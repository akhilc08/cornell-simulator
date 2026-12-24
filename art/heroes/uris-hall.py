"""Uris Hall, 1972, Skidmore, Owings & Merrill (Gordon Bunshaft, Roy Allen). Weathering steel box on eight legs over a concrete podium.

Read from two photographs with fitted cameras (1.1 and 2.8 px) and the lidar.
  Box         46.84 x 46.74 m, 15 x 15 bays of 3.089 m, three storeys of 3.80 m. Plates at 6.76, 7.98 / 11.06, 11.78 / 14.86, 15.58 / 18.74, roof 19.60.
              Every column is a pair of plates 0.42 m apart with a web set back 0.22 m, every floor the same lying down; glass 0.50 m behind.
              Corners: a solid post, a narrow web, one plate.
  Windows     two lights over a low rail 0.62 m above the sill.
  Legs        under columns 3 and 12 of each side: tapered concrete, base 2.0 m, top 1.3 m at 6.14, steel pyramids meeting at a pin at 6.41.
  Terrace     floor 3.94, parapet band 3.98..4.47; glass box two bays inside. Open to Tower Road between x -2.1 and 5.3.
  Podium      54.9 m square, walls lean in about 5 degrees, joints every bay; south: 12 + 12 louvred slots, entrance x -2.7..6.6.
Guessed: east side (steps to the terrace), entrance details, plant screen heights."""
from kit import *
from kit_ext import icons as ic

INFO = dict(slug='uris-hall', name='Uris Hall', osm=[107457278], year=1972, old=False, rotation=2.37, corner='sw', eye='-47,-45,0,-6,9,60')

CX, CY, HX, HY, P = 1.92, 1.95, 23.42, 23.37, 3.0893
ZB, ZT, FL = 6.76, 19.60, 3.94
PL = [(7.98, 11.06), (11.78, 14.86), (15.58, 18.74)]           # window storeys: sill plate, head plate
ST_, ST_D, WEB = ('corten', (.56, .70, .86)), ('corten', (.46, .56, .70)), ('paint_smooth', '#4a3f42')
AGG, BAND, LEG = ('concrete_precast', (.80, .78, .73)), ('concrete_precast', (.86, .84, .79)), ('concrete_precast', (.98, .80, .62))
FR = ('metal_dark', (.95, .9, .85))
PO = 27.45                                                     # podium half width at the parapet


def build(b):
    b.style(wall=AGG, trim=BAND, roof=('roof_membrane', (.16, .17, .18)), frame=FR, metal='corten', iron='metal_dark', door=('metal_dark', (1., .95, .9)))
    ic.ghost(b, rect(CX - PO, CY - PO, CX + PO, CY + PO), FL, -1.4, name='podium'); b.solid(rect(CX - PO, CY - PO, CX + PO, CY + PO), -2, FL); steel(b); under(b); terrace(b); podium(b); roof(b)


def axes():
    """The four faces: direction, plane, centre along the wall, half length, centre lines of the columns in wall coordinates."""
    for d, at, c, h in (('S', CY - HY, CX, HX), ('E', CX + HX, CY, HY), ('N', CY + HY, CX, HX), ('W', CX - HX, CY, HY)): s = 1 if d in 'ES' else -1; yield d, at, s * c, h, [s * c + (k - 7.5) * P for k in range(16)]


# ------------------------------------------------------------------ steel
def steel(b):
    g, lod = b.g, b.lod; t, dp, wb = .042, .50, .22
    for d, at, c, h, X in axes():
        F = ic.side(d, at); u0, u1 = c - h, c + h; r = g.rng
        if lod == 2:
            g.plate(rect(u0, ZB, u1, ZT), -.3, -.1, WEB, F=F, sides=False)
            for z0, z1 in PL: g.glass(rect(u0 + .7, z0, u1 - .7, z1), -.08, (h * 2, z1 - z0), F=F, org=(u0, z0), lights=(15, 1), bar=.5, frame=.2, color=rgb('#4a2f22'), lit=.7, blind=0)
            continue
        kw = dict(F=F, bevel=.004 if lod == 0 else 0)
        # upright plates and their webs
        for k, x in enumerate(X):
            if k in (0, 15): continue
            for sg in (-1, 1): ic.wbox(g, x + sg * .21 - t / 2, x + sg * .21 + t / 2, ZB, ZT, -dp - .02, 0, ST_D, skip='bdu', **kw)
            ic.wbox(g, x - .19, x + .19, ZB, ZT, -wb - .03, -wb, WEB, skip='bdulr', tint=openings.tone(g, .06), **kw)
        for sg, x in ((-1, u0), (1, u1)):   # corner: web and one plate beside the post
            q = x - sg * .69; ic.wbox(g, q - t / 2, q + t / 2, ZB, ZT, -dp - .02, 0, ST_D, skip='bdu', **kw); a, e = sorted((x - sg * .29, q)); ic.wbox(g, a, e, ZB, ZT, -wb - .03, -wb, WEB, skip='bdulr', **kw)
        # level plates and webs
        lv = [(ZB, PL[0][0])] + [(PL[i][1], PL[i + 1][0]) for i in range(2)] + [(PL[2][1], ZT)]
        for z0, z1 in lv:
            for z, up in ((z0, 1), (z1, -1)): zz = sorted((z, z + up * t)); ic.wbox(g, u0 + .28, u1 - .28, zz[0], zz[1], -dp - .02, -.005, ST_, skip='blr', w=.5, **kw)
            cuts = [u0 + .69] + [q for x in X[1:-1] for q in (x - .21, x + .21)] + [u1 - .69]
            for a, e in zip(cuts[::2], cuts[1::2]): ic.wbox(g, a, e, z0, z1, -wb - .045, -wb - .012, WEB, skip='bdulr', tint=openings.tone(g, .09), w=.45, **kw)
        # windows
        for z0, z1 in PL:
            cuts = [u0 + .69] + [q for x in X[1:-1] for q in (x - .21, x + .21)] + [u1 - .69]
            for i, (a, e) in enumerate(zip(cuts[::2], cuts[1::2])): window(b, F, a + t / 2, e - t / 2, z0 + .001, z1 - .001, dp, r)
    if lod < 2:
        for sx in (-1, 1):
            for sy in (-1, 1): x, y = CX + sx * HX, CY + sy * HY; g.prism(rect(*sorted((x, x - sx * .30))[:1], sorted((y, y - sy * .30))[0], sorted((x, x - sx * .30))[1], sorted((y, y - sy * .30))[1]), ZB, ZT, ST_, bottom=True, corner=.012 if lod == 0 else 0)
    R = rect(CX - HX, CY - HY, CX + HX, CY + HY); g.sweep(R, [(-.6, 0), (.012, 0), (.012, .05), (-.02, .06), (-.5, .06)], ST_D, z=ZT - .002, closed=True, bevel=0); b.solid(R, ZB, ZT)
    if lod == 0:   # lightning rods along the edge
        for d, at, c, h, X in axes():
            for k in (2, 5, 8, 11, 14): p = ic.side(d, at).p((X[k] + .4, ZT + .05, -.12)); g.tube([p, p + [0, 0, .52]], .007, ('aluminium', (.6, .5, .4)), n=4)


def window(b, F, u0, u1, z0, z1, dp, r):
    g, lod = b.g, b.lod; w, h = u1 - u0, z1 - z0; bl = r.choice([0, 0, 0, 0, 0, .2, .35, .5, .75]); m = (u0 + u1) / 2; rail = z0 + .62
    g.glass(rect(u0, z0, u1, z1), -dp + .01, (w, h), F=F, org=(u0, z0), lights=(2, 1), bar=.07 if lod else 0, frame=.07 if lod else 0, color=(.05, .045, .04), blind=float(bl), lit=float(r.choice([.3, .6, .85])))
    if lod: return
    def make(p):
        f = .045; p.plate(sbox(-w / 2, 0, w / 2, h).difference(shapely.union_all([sbox(-w / 2 + f, .06, -.03, .62 - .03), sbox(.03, .06, w / 2 - f, .62 - .03), sbox(-w / 2 + f, .62 + .03, -.03, h - f), sbox(.03, .62 + .03, w / 2 - f, h - f)])), -.05, .035, FR, bevel=.004)
        p.box(-w / 2, w / 2, 0, .03, 0, .12, ('corten', (1., .62, .36)), bevel=0, skip='bdlr')   # rust gathers on the sill plate
    g.merge(b.cached(('uw', round(w, 3), round(h, 3)), make), F.at(m, z0, -dp + .01))


# ------------------------------------------------------------------ soffit, legs, glass box
def under(b):
    g, lod = b.g, b.lod; ST = ('stucco', (.62, .50, .36)); IN = HX - 2 * P; r = g.rng
    if lod == 0:   # plaster panels with open joints
        for i in range(15):
            for j in range(15):
                if 2 <= i <= 12 and 2 <= j <= 12: continue
                x, y = CX + (i - 7) * P, CY + (j - 7) * P; a = P / 2 - .008; q = [max(x - a, CX - HX + .02), max(y - a, CY - HY + .02), min(x + a, CX + HX - .02), min(y + a, CY + HY - .02)]; q = [q[0] if i else CX - HX + .02, q[1] if j else CY - HY + .02, q[2] if i < 14 else CX + HX - .02, q[3] if j < 14 else CY + HY - .02]; g.prism(rect(*q), ZB + .012, ZB + .05, ST, top=False, bottom=True, corner=0, bevel=0, tint=openings.tone(g, .05))
        g.prism(rect(CX - HX + .02, CY - HY + .02, CX + HX - .02, CY + HY - .02), ZB + .035, ZB + .06, ('metal_dark', (.6, .5, .4)), top=False, bottom=True, sides=False, corner=0, bevel=0)
    else: g.prism(rect(CX - HX, CY - HY, CX + HX, CY + HY), ZB + .01, ZB + .05, ST, top=False, bottom=True, sides=False, corner=0, bevel=0)
    leg = b.cached('leg', lambda p: leg_(p))
    for k in (3, 12):
        q = (k - 7.5) * P
        for x, y in ((CX + q, CY - HY + .25), (CX + q, CY + HY - .25), (CX - HX + .25, CY + q), (CX + HX - .25, CY + q)): b.place(leg, x, y, 0); b.solid(rect(x - 1, y - 1, x + 1, y + 1), FL, ZB)
    # glass walls two bays inside, black fascia over them
    for d, at, c in (('S', CY - IN, CX), ('E', CX + IN, CY), ('N', CY + IN, CX), ('W', CX - IN, CY)):
        F = ic.side(d, at); s = 1 if d in 'ES' else -1; u0, u1 = s * c - IN, s * c + IN; n = 22; X = np.linspace(u0, u1, n + 1); k = 2 if lod < 2 else n
        for i in range(0, n, k): g.glass(rect(X[i], FL, X[i + k], 6.32), 0, (X[i + k] - X[i], 6.32 - FL), F=F, org=(X[i], FL), lights=(k, 1), bar=0 if lod == 0 else .06, frame=0 if lod == 0 else .03, color=(.05, .045, .04), lit=.9, blind=0)
        ic.wbox(g, u0, u1, 6.30, ZB + .02, -.06, .05, ('metal_dark', (.45, .42, .40)), F=F, skip='bu', bevel=0)
        if lod == 0:
            for i, x in enumerate(X): ic.wbox(g, x - .032, x + .032, FL, 6.31, -.1, .06, FR, F=F, bevel=.003, skip='bdu')
            ic.wbox(g, u0, u1, FL, FL + .10, -.06, .045, FR, F=F, bevel=0, skip='bd')
            if d in 'NS':
                for x0 in (s * c - 1.545, s * c): dd = door(1.42, 2.3, leaves=2, style='glazed', recess=0, leaf_mat=FR, frame=FR, rows=1, lit=.9); b.place(b.cached('udoor', lambda p: dd.draw(p, p.lod)), F=F.at(x0 + .77, FL, .07))
    b.solid(rect(CX - IN, CY - IN, CX + IN, CY + IN), FL, ZB)
    for k in range(5):
        for x, y in ((CX - HX + 3, CY + (k - 2) * 9.2), (CX + HX - 3, CY + (k - 2) * 9.2), (CX + (k - 2) * 9.2, CY - HY + 3), (CX + (k - 2) * 9.2, CY + HY - 3)):
            b.lamp(x, y, ZB - .05, power=.35)
            if lod == 0: g.lathe([(.11, 0), (.11, -.02), (.08, -.022), (0, -.01)][::-1], ('paint_smooth', '#efe6d2'), Frame((x, y, ZB + .014)), seg_=12, bevel=0)


def leg_(p):
    """Tapered pier and the two pyramids that meet at the pin."""
    a0, a1, z0, z1, zp, c = .995, .65, FL - .02, 6.14, 6.41, .06; q = lambda a, z: [(x, y, z) for x, y in rect(-a, -a, a, a)]
    if p.lod == 0:
        o = lambda a, z: [(x, y, z) for x, y in ((-a + c, -a), (a - c, -a), (a, -a + c), (a, a - c), (a - c, a), (-a + c, a), (-a, a - c), (-a, -a + c))]; zs = [z0, z0 + .5, z1 - .8, z1 - .25, z1]; R = [o(a0 + (a1 - a0) * (z - z0) / (z1 - z0), z) for z in zs]; W = [.55, .35, .45, .7, .85]
        for i in range(4):
            for k in range(8):
                A, B_, C, D = arr(R[i][k]), arr(R[i][(k + 1) % 8]), arr(R[i + 1][(k + 1) % 8]), arr(R[i + 1][k]); n = np.cross(B_ - A, D - A); tn = [1, .92, .84] if i == 3 else None; p.add([A, B_, C, D], unit(n), [(0, zs[i]), (np.linalg.norm(B_ - A), zs[i]), (np.linalg.norm(B_ - A), zs[i + 1]), (0, zs[i + 1])], [(0, 1, 2), (0, 2, 3)], LEG, tn, [W[i], W[i], W[i + 1], W[i + 1]])
    else:
        for k in range(4): A, B_, C, D = [arr(v) for v in (q(a0, z0)[k], q(a0, z0)[(k + 1) % 4], q(a1, z1)[(k + 1) % 4], q(a1, z1)[k])]; p.add([A, B_, C, D], unit(np.cross(B_ - A, D - A)), [(0, 0), (2, 0), (1.7, 2.2), (.3, 2.2)], [(0, 1, 2), (0, 2, 3)], LEG)
    e = a1 + .02
    for za, zb, base in ((z1 + .03, zp + .02, 1), (ZB, zp - .02, -1)):
        E = e if base > 0 else .62
        for k in range(4): A, B_ = arr(q(E, za)[k]), arr(q(E, za)[(k + 1) % 4]); T = [arr(v) for v in (q(.09, zb)[(k + 1) % 4], q(.09, zb)[k])]; n = np.cross(B_ - A, T[1] - A) * (1 if base > 0 else -1); p.add([A, B_, *T], unit(n), [(0, 0), (1.3, 0), (.7, .7), (.6, .7)], [(0, 1, 2), (0, 2, 3)], ('corten', (.8, .74, .72)))
    if p.lod < 2: p.box(-e, e, -e, e, z1, z1 + .03, ('corten', (.8, .74, .72)), skip='', bevel=0); p.lathe([(.10, zp - .06), (.10, zp + .06)], 'metal_dark', seg_=10, bevel=0)


# ------------------------------------------------------------------ terrace with its rust halo
GAP = (-2.13, 5.34)
EST = (9.5, 11.7)


def terrace(b):
    g, lod = b.g, b.lod; IN = HX - 2 * P; Q = PO - .95; r = np.random.default_rng(11); b.walk(rect(CX - PO + .5, CY - PO + .5, CX + PO - .5, CY + PO - .5), FL); PV = ('precast_paver', (.98, .92, .82))
    if lod == 2: g.prism(rect(CX - PO + .4, CY - PO + .4, CX + PO - .4, CY + PO - .4), FL - .05, FL, ('precast_paver', (.95, .78, .56)), sides=False, corner=0, bevel=0); return
    st = 1.03 if lod == 0 else 4.0; n = int(round(2 * Q / st)); X = np.linspace(-Q, Q, n + 1); U, V = np.meshgrid(X, X); no = r.random((n + 1, n + 1)); no = (no + np.roll(no, 1, 0) + np.roll(no, 1, 1)) / 3; D = np.maximum(abs(U), abs(V)) - HX; s = np.exp(-(D / np.where(D > 0, 1.25, .7)) ** 2) * (.45 + .9 * no); s = np.clip(s, 0, 1)[..., None]; C = (1 - s) * arr([.98, .92, .82]) * (.93 + .14 * no[..., None]) + s * arr([1., .62, .30]); Pt = np.stack([CX + U, CY + V, np.full_like(U, FL)], 2); q = np.arange((n + 1) ** 2).reshape(n + 1, n + 1); a, e, c, d = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); m = (np.maximum(abs(U[:-1, :-1] + st / 2), abs(V[:-1, :-1] + st / 2)) > IN - .3).ravel(); I = np.concatenate([np.stack([a, e, c], 1)[m], np.stack([a, c, d], 1)[m]]); g.add(Pt.reshape(-1, 3), (0, 0, 1), Pt.reshape(-1, 3)[:, :2], I, 'precast_paver', C.reshape(-1, 3), .3)
    # parapet: a band of single lengths over a dark joint, open to the north and east
    for d, at, c0 in (('S', CY - PO, CX), ('E', CX + PO, CY), ('N', CY + PO, CX), ('W', CX - PO, CY)):
        F = ic.side(d, at); s_ = 1 if d in 'ES' else -1; sp = [(-PO, PO)] if d in 'SW' else [(GAP[0] - CX, GAP[1] - CX)] if d == 'N' else [(EST[0] - CY, EST[1] - CY)]
        run = [(-PO, PO)] if d in 'SW' else [(-PO, sp[0][0]), (sp[0][1], PO)]
        for a0, a1 in run:
            u0, u1 = sorted((s_ * (c0 + a0), s_ * (c0 + a1))); n = max(1, round((u1 - u0) / P)) if lod == 0 else 1; E = np.linspace(u0, u1, n + 1)
            for i in range(n):
                p, e = E[i] + (.006 if i else 0), E[i + 1] - (.006 if i < n - 1 else 0); c = [u0 + 0 if False else p, e]; g.plate(arr([(-.86, FL - .02), (-.86, 4.30), (-.80, 4.34), (-.05, 4.47), (0, 4.44), (0, 3.97), (-.86, 3.97)][::-1]), p, e, BAND, F=F * Frame((0, 0, 0), (0, 0, -1), (0, 1, 0)) if False else flip(F), back=True, bevel=.008 if lod == 0 else 0, tint=openings.tone(g, .04), w=.4)
            if lod == 0: ic.wbox(g, u0 + .02, u1 - .02, 3.90, 3.975, -.5, -.055, ('metal_dark', (.7, .65, .6)), F=F, skip='bud', bevel=0)
    if lod == 0:
        F = ic.side('N', CY + PO); L = dict(mat=('metal_dark', (.8, .75, .7)), raised=.02, font='sans'); b.letters(F.at(23.47, 4.215, 0), 'URIS HALL', h=.17, **L); b.letters(F.at(3.4, 4.215, 0), '109 TOWER ROAD', h=.13, **L)


def flip(F):
    """Frame whose x runs out of the wall and whose z runs along it."""
    f = Frame.__new__(Frame); f.o = F.o; f.A = np.stack([F.A[2], F.A[1], F.A[0]]); return f


# ------------------------------------------------------------------ podium walls
SL = [-17.6 + 1.03 * i for i in range(12)] + [12.0 + 1.0 * i for i in range(12)]
ENT = (-2.7, 6.6, .32, 2.96)
LEANW = .092


def podium(b):
    g, lod = b.g, b.lod; zt, o0 = 3.90, .04; zb = -1.3
    for d, at, c in (('S', CY - PO, CX), ('E', CX + PO, CY), ('N', CY + PO, CX), ('W', CX - PO, CY)):
        s = 1 if d in 'ES' else -1; F0 = ic.side(d, at); up = unit(F0.v((0, 1, -LEANW))); F = Frame(F0.p((0, zt, -o0)), F0.A[0], up); H = math.hypot(1, LEANW); y = lambda z: (z - zt) * H; ex = lambda z: PO - o0 + (zt - z) * LEANW   # outline widens downwards
        O = Polygon([(s * c - ex(zb), y(zb)), (s * c + ex(zb), y(zb)), (s * c + ex(zt), 0), (s * c - ex(zt), 0)]); holes = []
        if d == 'S':
            holes = [sbox(x - .16, y(.92), x + .16, y(3.03)) for x in SL] if lod < 2 else []; holes.append(sbox(ENT[0], y(-.6), ENT[1], y(ENT[3])))
        W = O.difference(shapely.union_all(holes)) if holes else O; J = [s * c + (k - 8.5) * P for k in range(18)] if lod == 0 else []
        cells = [W]
        if J: cells = [W.intersection(sbox(p + .006, -99, q - .006, 9)) for p, q in zip([-99] + J, J + [99])]
        for q in cells:
            for piece in shapely.get_parts(q):
                if piece.geom_type != 'Polygon' or piece.area < .01: continue
                wall_piece(b, F, piece, y, lod)
        if J: g.plate(O.difference(shapely.union_all(holes)) if holes else O, -.06, -.02, ('metal_dark', (1., .97, .92)), F=F, sides=False, bevel=0)
        if d != 'S' or lod == 2: continue
        # slots: sides run back to upright louvres
        yb = .52
        for x in SL:
            for z0, z1 in ((.92, 3.03),):
                P0, P1 = [F0.p((x + e, z, -o0 + (zt - z) * LEANW)) for e, z in ((-.16, z0), (-.16, z1))], [F0.p((x + e, z, -o0 + (zt - z) * LEANW)) for e, z in ((.16, z0), (.16, z1))]; B0, B1 = [F0.p((x - .16, z, -yb)) for z in (z0, z1)], [F0.p((x + .16, z, -yb)) for z in (z0, z1)]; ax = F0.A[0]
                g.add([P0[0], P0[1], B0[1], B0[0]], ax, [(0, z0), (0, z1), (.5, z1), (.7, z0)], [(0, 1, 2), (0, 2, 3)], AGG, None, .5); g.add([P1[0], P1[1], B1[1], B1[0]], -ax, [(0, z0), (0, z1), (.5, z1), (.7, z0)], [(0, 1, 2), (0, 2, 3)], AGG, None, .5)
                g.add([P0[0], P1[0], B1[0], B0[0]], (0, 0, 1), [(0, 0), (.3, 0), (.3, .7), (0, .7)], [(0, 1, 2), (0, 2, 3)], AGG, None, .7); g.add([P0[1], P1[1], B1[1], B0[1]], (0, 0, -1), [(0, 0), (.3, 0), (.3, .5), (0, .5)], [(0, 1, 2), (0, 2, 3)], AGG, None, .3)
                if lod == 0:
                    ic.wbox(g, x - .16, x + .16, z0, z1, -yb - .06, -yb - .05, ('metal_dark', (.3, .3, .3)), F=F0, bevel=0, skip='bdulr')
                    for i in range(21): zz = z0 + .05 + i * .1; ic.wbox(g, -.16, .16, -.045, .045, -.004, .004, ('metal_dark', (.8, .75, .7)), F=F0.at(x, zz, -yb).turn(-40, 'x'), bevel=0, skip='lr')
                else: ic.wbox(g, x - .16, x + .16, z0, z1, -yb - .06, -yb, ('metal_dark', (.4, .4, .4)), F=F0, bevel=0, skip='bdulr')
        entrance(b, F0, zt, o0)


def wall_piece(b, F, Q, y, lod):
    """One panel of the leaning wall, dirtier at the foot."""
    g = b.g; t = openings.tone(g, .05)
    if lod: g.plate(Q, -.05, 0, AGG, F=F, sides=False, bevel=0, tint=t, w=.35); return
    from kit.building import grid
    x0, y0, x1, y1 = Q.bounds; V, I = grid(Q, [x0, x1], [y0, y1 - 1.2, y1 - .25, y1]); C = np.interp(V[:, 1], [y0, y1 - 1.2, y1 - .25, y1], [.45, .3, .5, .75]); g.add(np.c_[V, np.zeros(len(V))], (0, 0, 1), V + g.uvo(AGG), I, AGG, t, C, F)


def entrance(b, F, zt, o0):
    """South entrance: deep recess, dark metal doors between two blank panels, name on the east side wall."""
    g, lod = b.g, b.lod; x0, x1, gz, zh = ENT; dp = 2.9; o = lambda z: -o0 + (zt - z) * LEANW; gz = b.ground(1.9, CY - PO - 1.) + .02
    for x, n in ((x0, 1), (x1, -1)): g.add([F.p((x, gz - .6, o(gz - .6))), F.p((x, zh, o(zh))), F.p((x, zh, -dp)), F.p((x, gz - .6, -dp))], F.v((n, 0, 0)), [(0, gz - .6), (0, zh), (dp, zh), (dp + .3, gz - .6)], [(0, 1, 2), (0, 2, 3)], AGG, None, .4)
    g.add([F.p((x0, zh, o(zh))), F.p((x1, zh, o(zh))), F.p((x1, zh, -dp)), F.p((x0, zh, -dp))], (0, 0, -1), [(x0, 0), (x1, 0), (x1, dp), (x0, dp)], [(0, 1, 2), (0, 2, 3)], AGG, None, .25); ic.wbox(g, x0, x1, gz - .5, gz, -dp - .1, .9, ('concrete_walk', (.95, .93, .9)), F=F, skip='b', bevel=.01); b.walk([(x0, CY - PO - .9), (x1, CY - PO - .9), (x1, CY - PO + dp), (x0, CY - PO + dp)], gz)
    pw = 1.12; ic.wbox(g, x0, x0 + pw, gz, zh, -dp - .05, -dp, ('metal_dark', (.9, .85, .8)), F=F, skip='bdulr'); ic.wbox(g, x1 - pw, x1, gz, zh, -dp - .05, -dp, ('metal_dark', (.9, .85, .8)), F=F, skip='bdulr'); n = 7; w = (x1 - x0 - 2 * pw) / n
    for i in range(n):
        a = x0 + pw + i * w; g.glass(rect(a, gz, a + w, zh), -dp + .005, (w, zh - gz), F=F, org=(a, gz), lights=(1, 1), bar=0 if lod == 0 else .08, frame=0 if lod == 0 else .06, color=(.05, .05, .05), lit=.95, blind=0)
        if lod: continue
        g.plate(sbox(a, gz, a + w, zh).difference(shapely.union_all([sbox(a + .10, gz + .28, a + w - .10, gz + 2.12), sbox(a + .05, gz + 2.26, a + w - .05, zh - .06)])), -dp - .04, -dp + .04, FR, F=F, bevel=.004); h = a + (.17 if i % 2 else w - .17); g.tube([F.p(q) for q in ((h, gz + 1.0, -dp + .04), (h, gz + 1.0, -dp + .10), (h, gz + 1.34, -dp + .10), (h, gz + 1.34, -dp + .04))], .012, ('aluminium', (.8, .78, .74)), n=6); ic.wbox(g, a + .1, a + w - .1, gz + 1.02, gz + 1.08, -dp + .04, -dp + .09, ('aluminium', (.55, .53, .5)), F=F, bevel=.004)
    for x in np.linspace(x0 + 1.4, x1 - 1.4, 4): p = F.p((x, zh - .02, -1.4)); b.lamp(*p, power=.5); g.lathe([(.12, .02), (.12, 0), (.085, -.004), (0, .006)][::-1], ('paint_smooth', '#f3ead8'), Frame(p), seg_=12, bevel=0) if lod == 0 else None
    if lod == 0: G = Frame(F.p((x1 - .004, 1.72, -1.35)), -F.A[2] if (np.cross(-F.A[2], F.A[1]) @ F.A[0]) < 0 else F.A[2], F.A[1]); b.letters(G, 'URIS HALL', h=.20, font='sans', mat=('metal_dark', (.7, .65, .6)), raised=.03, track=.1)


# ------------------------------------------------------------------ roof
def roof(b):
    g, lod = b.g, b.lod; M = b.sty['roof']; x0, y0, x1, y1 = CX - HX + .5, CY - HY + .5, CX + HX - .5, CY + HY - .5; g.prism(rect(x0, y0, x1, y1), ZT - .06, ZT - .01, M, sides=False, corner=0, bevel=0)
    SC, GY = ('metal_panel_grey', (.62, .65, .68)), ('metal_dark', (1., 1., 1.)); L = [(-9.3, .9), (7.2, .9), (7.2, 15.3), (4.2, 15.3), (4.2, 14.9), (-6.3, 9.6), (-9.3, 9.6)]; core = rect(-3.8, 6.7, 1.9, 13.6)
    g.prism(core, ZT - .05, 21.54, ('metal_panel_grey', (.42, .43, .45)), corner=0)
    if lod == 2: g.prism(rect(-9.3, .9, 7.2, 9.6), ZT - .05, 21.2, SC, corner=0); return
    path = [(-6.4, 9.6), (-9.3, 9.6), (-9.3, .9), (7.2, .9), (7.2, 15.3), (4.3, 15.3)]; g.sweep(path, [(0, 0), (0, 2.0), (-.12, 2.0), (-.12, 0)], SC, z=ZT, bevel=0); g.sweep(path, [(.02, 1.95), (.02, 2.05), (-.14, 2.05), (-.14, 1.95)], ('aluminium', (.7, .72, .74)), z=ZT, bevel=0)
    r = np.random.default_rng(2)
    for x, y, w, d_, h, k in ((-7.6, 3.2, 2.2, 1.5, 1.4, 'ahu'), (-4.6, 3.0, 1.6, 1.6, 1.3, 'fan'), (-1.8, 3.4, 2.6, 1.4, 1.5, 'ahu'), (1.6, 3.0, 1.5, 1.5, 1.2, 'fan'), (4.6, 3.8, 2.0, 1.8, 1.6, 'ahu'), (4.7, 8.6, 1.8, 2.6, 1.7, 'ahu'), (4.9, 12.3, 1.7, 1.7, 1.4, 'fan'), (-7.4, 6.8, 1.4, 1.4, 1.2, 'fan')): b.plant(x, y, w, d_, h, z=ZT - .01, kind=k)
    # patched strips on the membrane, vents
    pa = ('roof_membrane', (.33, .32, .29))
    for x, y, a, e, t in ((-15.5, 16.4, 7.5, .5, -14), (-14.8, 13.2, 6.5, .6, 12), (19, 15.2, 5.5, .5, -10), (18.5, 5.2, 7.2, 1.0, 8), (18.2, 1.4, 6.6, .9, -8), (-15.4, -6.6, 7.5, .6, -10), (-3.2, -7.9, 10, .5, 7), (13.8, -8.6, 8.5, .6, -9), (19.4, -6.8, 5, 1.0, 14), (4, -10.6, 9, .4, 9), (-13, -11.8, 6, .35, -5), (.5, -.6, 9.5, 1.1, 2)):
        F = Frame((x, y, ZT - .004)).turn(t); th = np.linspace(0, TAU_, 15)[:-1]; q = np.stack([a / 2 * np.cos(th) * r.uniform(.75, 1.1, 14), e / 2 * np.sin(th) * r.uniform(.6, 1.3, 14)], 1); g.plate(q, 0, .002, pa, F=F, sides=False, bevel=0)
    for x, y, k in ((9.6, 6.0, .5), (13.6, 10.6, .3), (12.0, -6.0, .45), (5.2, -6.2, .55), (-13.4, 4.2, .3)): g.lathe([(k * .6, 0), (k * .6, .4), (k, .45), (k, .7), (k * .5, .85), (0, .86)], ('paint_smooth', '#dcdcd6'), Frame((x, y, ZT - .01)), seg_=14 if lod == 0 else 6, bevel=0)


TAU_ = 2 * math.pi
