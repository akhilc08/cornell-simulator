"""Stimson Hall, 1901-03, William Henry Miller. Built for the medical college: grey-buff sandstone, rock-faced below, smooth above.

Frame: turned 2.42 degrees. x east, y north, z above the datum. Symmetric about x = 0. Measured on the photographs 2883, 2907 and 4054 (exact cameras of
docs/quadcams.json, laid on the wall planes), ledges and roof planes on the lidar, back and west side read off photos/04, q005 and the 2012 flight.
  North   recess 9 bays at 2.46; ends 4 bays at 2.68 centred on +-17.5. Ground floor 3 + door + 3 windows and 4 + 4, two over two; main floor one over one between
          pilasters under a pale two-course lintel; attic 3 x 2 panes in the recess, 4 x 2 in the ends. West end has basement windows, louvre beside the door steps.
          Door: arch radius 1.40, three rolls and a green hood out to 2.10, porch 2.1 deep with an orange brick vault, iron fanlight, three globes, two dark green leaves.
  West    main and ground floor 1, 1, 3 with pilasters, 1, 1 in rock-faced stone; attic pair, pair, 3, pair, pair; balcony over the basement door.
  East    11 bays at 2.46 with pilasters. Ground floor: windows where the 2025 picture shows them, the middle bays are INFERRED (1910 card: door and blanks, altered since).
  South   ends 4 bays as on the north; base windows in bays 1 and 4 of the west one. Middle projection rough stone, tall window, French window with a balcony, roof terrace.
  Court   east wing: two pairs of windows a floor (2012 flight), lean-to with a seamed roof. West wing's court side and the north wall of the court: INFERRED, never pictured."""
from kit import *
from kit_ext import fine, brick as bk, quarry
from kit.core import seg, mat_id, TAU, WORLD
from kit.openings import UP, tone, glazed
from kit.roofs import Face
from kit import profiles as pf, roofs
from kit_ext.fine.roof import bent

INFO = dict(slug='stimson-hall', name='Stimson Hall', year=1902, old=True, landmark=True, rotation=2.42, corner='ne', eye='9,34,0,11,7,60', sun=[300, 30])

XE, XW, XI, YN, YR, YS, YC = 23.84, -23.84, 11.14, 12.76, 11.84, -15.15, -2.8            # walls: ends, inner corner of the ends, north, recess, south, court
PX0, PX1, PY = -4.6, 4.8, -9.55                                                          # middle projection at the back
WT0, WT1, SG, HG, SC0, SM, HM, AR, SA, HA, EV = 1.10, 1.43, 2.13, 4.65, 5.83, 6.21, 9.07, 10.08, 11.62, 12.77, 13.5
BR, BE = 2.46, 2.68
END = [s * (17.5 + BE * k) for s in (1, -1) for k in (-1.5, -.5, .5, 1.5)]; REC = [BR * k for k in range(-4, 5)]
YM = -1.2; EAST = [YM + BR * k for k in range(-5, 6)]; WMAIN = [YM + s for s in (-10.97, -6.95, -BR, 0, BR, 6.95, 10.97)]
FLOOR, LAND, YF = .22, -.15, 18.0                                                       # porch floor, landing of the steps, front of the step walls

RT = (.93, .98, 1.0)
ROCK, FACE = ('sandstone_buff_rock', (.95, 1.0, 1.0)), ('sandstone_buff_rockface', RT); KS = (.45, .6)
WARM, PALE = ('sandstone_buff_smooth', (.90, .90, .95)), ('limestone_smooth', (.95, .97, .98)); GREY = ('sandstone_buff_smooth', (.84, .92, 1.0)); MOSS = ('sandstone_buff_smooth', (.47, .62, .57))
CRUST = ('sandstone_buff_rock', (.36, .39, .44)); PINKG = ('granite_grey', (.95, .80, .78))
BOX, SASHC, DOOR = ('paint_smooth', '#1c2826'), ('paint_smooth', '#8b8a7d'), ('paint_smooth', '#17231f')
BROWN, CU, IRON = ('paint_smooth', '#5d4c43'), ('copper_patina', (.98, .72, .78)), 'iron_black'
PURPLE, GREENS = ('slate_mixed', (.86, .77, .84)), ('slate_grey', (.93, 1.0, .84)); LEADC = ('zinc', (1.0, 1.0, 1.04))


def build(b):
    b.style(wall=FACE, trim=WARM, roof=PURPLE, frame=SASHC, metal=LEADC, iron=IRON, door=DOOR, gutter=CU)
    m = b.mass([(XW, YS), (-XI, YS), (-XI, YC), (PX0, YC), (PX0, PY), (PX1, PY), (PX1, YC), (XI, YC), (XI, YS), (XE, YS), (XE, YN), (XI, YN), (XI, YR), (-XI, YR), (-XI, YN), (XW, YN)], top=EV, name='hall', rough=False, corner=.012)
    windows(b, m); masonry(b, m); orders(b, m); door(b, m); front(b); roof(b, m); court(b, m); west(b, m); services(b, m)
    fine.finish(b, doors=False, windows=False, rain=False, roof=False, services=False, lamps=False, wear=.4, length=1.25)
    bk.finer(b, {FACE[0]: KS}); mark = []; b.extras.insert(0, lambda: mark.append(len(b.g.op))); fin = b.finish
    def finish():
        fin()
        if b.lod == 0: st = mat_id('stucco'); b.__dict__.setdefault('keep_chunks', set()).update([i for i, c in enumerate(b.g.op) if len(c[4]) and (i < mark[0] or c[4][0] == st)]); quarry._patch()
        return b
    b.finish = finish


# ------------------------------------------------------------------ joinery
class Light(Opening):
    """Window in a dark box frame, thin pale sashes. kind sash or fixed."""
    def __init__(s, w, h, lights, kind='sash', blind=None, open=0., recess=.30, ac=False, frost=0, reveal=WARM, sill=0, meet=.5):
        s.w, s.h, s.lights, s.kind, s.recess, s.reveal, s.sill_, s.blind, s.frost, s.meet = w, h, lights, kind, recess, reveal, sill, blind, frost, meet; s.margin = .1 if sill else .0
        s.q = fine.FineWindow(w - .14, h - .115, lights=lights, kind=kind, recess=0, frame=SASHC, sill=None, bar=.022, fw=.045, open=open, ac=1. if ac else None, blind=blind, subsill=False, frost=frost, meet=meet)
    def cuts(s, lod): return [Cut(rect(-s.w / 2, 0, s.w / 2, s.h), s.recess, 0, s.reveal)] if lod < 2 else []
    def draw(s, g, lod):
        w, h = s.w, s.h; R = rect(-w / 2, 0, w / 2, h); z = -s.recess; n = (s.lights[0], s.lights[1] * (2 if s.kind == 'sash' else 1))
        if lod: g.glass(R, (z if lod == 1 else .02), (w, h), lights=n, bar=.03, frame=.08, color=(.05, .065, .06) if s.kind == 'sash' else rgb(SASHC[1]), blind=s.blind, frost=s.frost)
        else:
            I = rect(-w / 2 + .07, .055, w / 2 - .07, h - .06); g.plate(poly(R).difference(poly(I)), z - .14, z + .02, BOX, bevel=.006); g.plate(poly(offset(I, .012)).difference(poly(offset(I, -.012))), z - .02, z + .034, BOX, bevel=.004, hide=lambda q: q[1] > h - .055)
            g.sweep([(-w / 2, 0), (w / 2, 0)], arr([(z + .02, -.004), (z + .09, .004), (z + .09, .02), (z - .02, .06)]), BOX, F=UP, bevel=.003, caps=False)
            q = g.__class__(0, int(g.rng.integers(1 << 30)), g.base, g.bevel); q.default, q.sty, q.wallmat = g.default, g.sty, getattr(g, 'wallmat', None); s.q.fill(q, 0); g.merge(q, Frame((0, .055, z - .03)))
        if s.sill_ and lod < 2:
            e = w / 2 + .11; t = tone(g, .05); g.sweep([(-e, 0), (e, 0)], arr([(z, -s.sill_), (.13, -s.sill_), (.14, -s.sill_ + .012), (.14, -.03), (.125, -.018), (z, .006)]) if lod == 0 else arr([(0, -s.sill_), (.13, -s.sill_), (.13, 0), (z, 0)]), (MOSS[0], (.44, .52, .50)), F=UP, tint=t, w=.6)


class Slats(Opening):
    def __init__(s, w, h, recess=.2, mat=('paint_smooth', '#6f6a5e')): s.w, s.h, s.recess, s.mat = w, h, recess, mat
    def cuts(s, lod): return [Cut(rect(-s.w / 2, 0, s.w / 2, s.h), s.recess, 0, GREY)] if lod < 2 else []
    def draw(s, g, lod):
        R = rect(-s.w / 2, 0, s.w / 2, s.h); z = -s.recess if lod < 2 else .02
        if lod: g.plate(R, z - .02, z, s.mat, sides=False, bevel=0, tint=arr([.4] * 3)); return
        g.plate(R, z - .1, z - .09, 'metal_dark', sides=False, bevel=0); g.plate(poly(R).difference(poly(offset(R, -.05))), z - .08, z + .02, s.mat, bevel=.005); n = max(3, int(s.h / .085))
        for i in range(n): g.box(-s.w / 2 + .05, s.w / 2 - .05, -.045, .045, -.004, .004, s.mat, F=Frame((0, (i + .5) * s.h / n, z - .03)).turn(-42, 'x'), bevel=0)


def windows(b, m):
    r = np.random.default_rng(5); lod = b.lod
    def pool(w, h, li, kinds, **k): return [Light(w, h, li, blind=q, **k) if np.ndim(q) == 0 else Light(w, h, li, blind=q[0], **{q[1]: q[2]}, **k) for q in kinds]
    B = (.01, .28, .5, .5, .97, .15, .62, (.3, 'open', .3)); low = pool(1.55, HG - SG, (2, 1), B, sill=.13, reveal=GREY); lowe = pool(1.68, HG - SG, (2, 1), B, sill=.13, reveal=GREY); lown = pool(1.42, HG - SG, (2, 1), B, sill=.13, reveal=GREY); mn = pool(1.75, HM - SM, (1, 1), B); mne = pool(1.92, HM - SM, (1, 1), B); mw = pool(1.45, HM - SM, (1, 1), B + ((.4, 'ac', True),), reveal=GREY)
    A = (.01, .5, .97, .5, .01, .3); at, ate, atp = [pool(w, HA - SA, (n, 2), A, kind='fixed', recess=.24) for w, n in ((1.75, 3), (2.0, 4), (1.08, 2))]; bas = pool(1.65, 1.95, (2, 1), (.01, .5, .97), reveal=GREY, frost=.0); basn = Light(.8, 1.6, (1, 1), reveal=GREY)
    pick = lambda P: P[int(r.integers(len(P)))]
    def put(P, xy, z):
        for x, y in xy: w = m.at(x, y); w.put(pick(P) if isinstance(P, list) else P, float((arr((x, y)) - w.p0) @ w.d), z)
    N = [(x, YR) for x in REC]; put(at, N, SA); put(mn, N, SM); put(low, [p for p in N if abs(p[0]) > 4], SG); put(Slats(1.65, .72), [(-3 * BR, YR)], .05)
    for y in (YN, YS): Q = [(x, y) for x in END]; put(ate, Q, SA); put(mne, Q, SM); put(lowe, Q, SG)
    put(bas, [(x, YN) for x in END if x < 0], -1.38); put(bas, [(x, YS) for x in (END[4], END[7])], -1.4); put(Slats(1.3, .4), [(END[0], YN), (END[2], YN)], .45)
    E = [(XE, y) for y in EAST]; put(at, E, SA); put(mn, E, SM); put(low, [p for i, p in enumerate(E) if i != 8], SG); put(Slats(1.4, .42), [(XE, EAST[1]), (XE, EAST[2])], .5)
    W = [(XW, y) for y in WMAIN]; put(mw, W, SM); put(lown, W, SG); put(at, [(XW, y) for y in WMAIN[2:5]], SA); put(atp, [(XW, YN - u) for u in (3.2, 4.8, 7.2, 8.8, 19.1, 20.7, 23.1, 24.7)], SA)
    put(bas, [W[i] for i in (0, 1, 5, 6)], -1.6); put(basn, [(XW, YM + s * 1.75) for s in (-1, 1)], -1.5); put(ServiceDoor(1.35, 2.45), [(XW, YM)], -2.9)
    # court and projection
    cw = pool(1.15, 2.6, (2, 1), B, reveal=GREY, sill=.12); cu = pool(1.15, 2.05, (2, 2), B, reveal=GREY, sill=.12); C = [(XI, y) for y in (-4.6, -6.4, -10.4)] + [(-XI, y) for y in (-4.6, -6.4, -10.4)] + [(x, YC) for x in (-9.3, -7.2, 6.6, 8.7)] + [(PX0, -7.6), (PX1, -7.6)]
    put(cw, C, SM); put(cu, C, 10.35); put(cw, [p for p in C if p[0] < 0], 2.1); put(cu, [(1.1 - 1.0, PY)], 9.4); put(Light(1.3, 3.0, (1, 1), reveal=GREY, blind=.01, meet=.72), [(.1, PY)], 4.35)


class ServiceDoor(Opening):
    def __init__(s, w, h, mat=DOOR): s.w, s.h, s.mat = w, h, mat; s.d = fine.door(w, h, style='steel', leaves=1, lite='half', leaf_mat=mat, frame=BOX, recess=.4)
    def cuts(s, lod): return [Cut(rect(-s.w / 2, 0, s.w / 2, s.h), .4, 0, GREY)] if lod < 2 else []
    def draw(s, g, lod): g.plate(rect(-s.w / 2, 0, s.w / 2, s.h), 0, .02, s.mat, sides=False) if lod == 2 else s.d.fill(g, lod)


# ------------------------------------------------------------------ masonry, stone by stone
def pitched(g, F, x0, x1, y0, y1, d, amp, cell, tint, mat=ROCK, corner=(0, 0)):
    """One rock-faced block: drafted joints, a broken face in between. corner: that end turns the corner of the building."""
    r = g.rng; J, M = .0075, .018; W, H = x1 - x0, y1 - y0; f, _ = quarry.broken(r, W, H, amp, 0); nx = max(1, int(round(W / cell))); ny = max(1, int(round(H / max(cell * .72, .09))))
    lean = cell > .3; e0, e1 = ([J * .7], [-J * .7]) if lean else ([0, J], [-J, 0])     # lean: the joint is simply left open
    X = np.concatenate([e0, np.linspace(J + M, W - J - M, nx + 1), W + arr(e1)]); Y = np.concatenate([e0, np.linspace(J + M, H - J - M, ny + 1), H + arr(e1)]);
    if lean: X[0], X[-1] = X[0] if not corner[0] else 0, X[-1] if not corner[1] else W;
    j = np.zeros(len(X), bool); j[[0, -1]] = True; XX, YY = np.meshgrid(X, Y); XX, YY = XX.copy(), YY.copy()
    if nx > 1: k = 2 if lean else 3; XX[1:-1, k:-k] += r.uniform(-.2, .2, XX[1:-1, k:-k].shape) * (W / nx)
    e = .02; h = f(XX, YY); gx = (f(XX + e, YY) - f(XX - e, YY)) / (2 * e); gy = (f(XX, YY + e) - f(XX, YY - e)) / (2 * e); jj = np.zeros(XX.shape, bool); jj[[0, -1]] = True; jj[:, 0] |= not corner[0]; jj[:, -1] |= not corner[1]; h = np.where(jj, -d * .8, h); PX = XX + x0; N = unit(np.stack([-gx, -gy, np.ones_like(gx)], 2)); N[jj] = (0, 0, 1)
    for i, c, s in ((0, corner[0], -1), (-1, corner[1], 1)):
        if c: k = np.where(np.arange(len(Y)) % (len(Y) - 1) == 0, -d * .8, .011); h[:, i] = k; PX[:, i] = (x0 if i == 0 else x1) + s * (d + k); N[:, i] = unit([s * .8, 0, 1.])
    n, m = XX.shape; q = np.arange(n * m).reshape(n, m); a, b_, c_, e_ = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); T = np.broadcast_to(tint, (n * m, 3)).copy(); T[jj.ravel()] *= .45
    P = np.stack([PX, YY + y0, d + h], 2).reshape(-1, 3); UV = np.stack([PX * .6, YY], 2).reshape(-1, 2) + r.uniform(0, 3, 2)
    alt = (np.arange(len(a)) + int(r.integers(2))) % 2 == 0; I = np.concatenate([np.where(alt[:, None], np.stack([a, b_, c_], 1), np.stack([a, b_, e_], 1)), np.where(alt[:, None], np.stack([a, c_, e_], 1), np.stack([b_, c_, e_], 1))]).ravel()
    V = P[I]; fn = unit(np.cross(V[1::3] - V[::3], V[2::3] - V[::3])); fn = np.where((fn * N.reshape(-1, 3)[I[::3]]).sum(1, keepdims=True) < 0, -fn, fn)     # crisp fracture planes, a little softened
    g.add(V, unit(np.repeat(fn, 3, 0) * .75 + N.reshape(-1, 3)[I] * .25), UV[I], np.arange(len(I)).reshape(-1, 3), mat, T[I], .4, F)


def gaps(w, z0, z1, lo, hi, keep):
    """Free stretches of a wall between two heights."""
    Q = [(lo, hi)]; B = [(u - op.w / 2, u + op.w / 2) for op, u, v in w.ops if v < z1 - .02 and v + op.h > z0 + .02] + [k(z0, z1) if callable(k) else (k[0], k[1]) for k in keep if callable(k) or (k[2] < z1 - .02 and k[3] > z0 + .02)]
    for a, c in [q for q in B if q is not None]: Q = [p for s, e in Q for p in ((s, min(e, a)), (max(s, c), e)) if p[1] - p[0] > .03]
    return Q


def joints(r, a, c, L):
    n = max(1, int(round((c - a) / (L * r.uniform(.8, 1.25))))); x = np.linspace(a, c, n + 1)
    if n > 1: x[1:-1] += r.uniform(-.3, .3, n - 1) * (c - a) / n
    return x


def coursed(b, w, rows, rock=True, u0=0., u1=None, keep=(), bays=False, L=1.25, cell=.2, amp=.034, out=.034, mat=None, k=.085, ends=(True, True), lintels=()):
    """Lay a wall in courses between the heights rows. rock: pitched faces, else dressed blocks with fine joints."""
    if b.lod:
        if rock or not w.on: return
        P = sbox(u0, rows[0], w.L if u1 is None else u1, rows[-1]).difference(shapely.unary_union([sbox(u - op.w / 2, v, u + op.w / 2, v + op.h) for op, u, v in w.ops] or [Polygon()]))
        b.extras.append(lambda: b.g.plate(P, 0, out * (1 if b.lod == 1 else .8), mat or WARM, F=w.F, sides=False, bevel=0)); return
    us = sorted({round(u, 3) for op, u, v in w.ops if abs(v - SM) < .01}); mids = [(a + c) / 2 for a, c in zip(us[:-1], us[1:])]
    def go():
        g = b.g; r = g.rng; u1_ = w.L if u1 is None else u1; ca, cc = u0 <= 0 and ends[0], u1_ >= w.L - 1e-6 and ends[1]
        for z0, z1 in zip(rows[:-1], rows[1:]):
            if z1 < min(w.gv) - .15: continue
            K = list(keep) + [(u - op.w / 2 - .2, u + op.w / 2 + .2, z0, z1) for op, u, v in w.ops if rock and any(abs(v + op.h - z0) < .02 for _ in (0,)) and z1 - z0 > .2]
            G = [(p, q, 0) for p, q in gaps(w, z0, z1, u0, u1_, K)] + [(max(u0, u - op.w / 2 - .2), min(u1_, u + op.w / 2 + .2), 1) for op, u, v in w.ops if rock and abs(v + op.h - z0) < .02 and z1 - z0 > .2 and u0 < u < u1_]
            for p, q, whole in G:
                X = [p, q] if whole else sorted({p, q, *[x for x in mids if p + .3 < x < q - .3]}) if bays else joints(r, p, q, L)
                for a, c in zip(X[:-1], X[1:]):
                    if c - a < .02: continue
                    v = 1 + r.uniform(-k, k); t = arr([v * (1 + r.uniform(-.03, .035)), v, v * (1 + r.uniform(-.05, .05))]) * (r.uniform(.72, .88) if r.random() < .09 else 1); A, C = ca and a <= 1e-6, cc and c >= w.L - 1e-6
                    rgh = ROCK
                    if rock: big = z1 - z0 > .45; pitched(g, w.F, a, c, z0, z1, out, amp * (.6 if big or whole else 1) * r.uniform(.75, 1.2), cell, t * rgb(rgh[1] if mat is None else mat[1]), rgh[0] if mat is None else mat[0], (A, C))
                    else: o = out + r.uniform(-.0012, .0012); g.plate(rect(a + (.0018 if not A else -out), z0 + .0018, c - (.0018 if not C else -out), z1 - .0018), -.004, o, mat or WARM, F=w.F, bevel=.004, tint=t, w=.36)
    b.extras.append(go)


def split(a, c, h): n = max(1, int(round((c - a) / h))); return list(np.linspace(a, c, n + 1))
def wob(b, R, k=.03): return [z + (b.g.rng.uniform(-k, k) if 0 < i < len(R) - 1 else 0) for i, z in enumerate(R)]


def rows_low(b, z0):
    if not hasattr(b, 'base_'): b.base_ = wob(b, split(-4.17, WT0, .31))
    return [z for z in b.base_ if z > z0 - .35]
LOW = [WT1, SG - .13, SG] + split(SG, HG, .28)[1:] + split(HG, SC0, .295)[1:]


def masonry(b, m):
    w = {k: m.at(*p) for k, p in dict(N=(0, YR), NE=(17, YN), NW=(-17, YN), E=(XE, 0), W=(XW, 0), SE=(17, YS), SW=(-17, YS), CE=(XI, -9), CW=(-XI, -9), CN1=(-8, YC), CN2=(8, YC), PS=(0, PY), PW=(PX0, -6), PE=(PX1, -6), IE=(XI, 12.3), IW=(-XI, 12.3)).items()}; b.w = w; c = w['N'].L / 2
    up = wob(b, split(SG, HG, .28)); above = wob(b, split(HG, SC0, .295)); back = wob(b, split(-4.17, 13.07, .3), .035)
    ring = lambda z0, z1: (c - 1.8, c + 1.8) if z0 < 3.1 else (c - math.sqrt(max(0, 1.82 ** 2 - (z0 - 3.1) ** 2)), c + math.sqrt(max(0, 1.82 ** 2 - (z0 - 3.1) ** 2))) if z0 < 4.9 else None
    for k in ('N', 'NE', 'NW', 'E', 'W', 'SE', 'SW', 'IE', 'IW'):
        q = w[k]; fr = k in ('N', 'NE', 'NW'); lo = min(b.ground(*q.xy(u, .4)) for u in np.linspace(0, q.L, 9)) - .3; con = {'N': (False, False), 'IE': (True, False), 'IW': (False, True)}.get(k, (True, True)); s = dict(ends=con, cell=.2 if k == 'N' else .25 if fr else .40, amp=.036, keep=(ring,) if k == 'N' else ())
        sill = [(u - op.w / 2 - .11, u + op.w / 2 + .11, SG - .13, SG) for op, u, v in q.ops if abs(v - SG) < .01]
        coursed(b, q, rows_low(b, lo), **s); s['keep'] = s['keep'] + tuple(sill); coursed(b, q, LOW[:2], L=1.1, **s)
        R = [WT1, SG - .13][1:] + up + above[1:]; coursed(b, q, R, L=1.35, **s)
        # attic and main floor in dressed stone
        d = dict(rock=False, ends=con, out=.012, k=.07); coursed(b, q, [SA, 11.98, 12.34, HA], L=1.5, **d); coursed(b, q, [HA, 13.07], L=1.7, **d); coursed(b, q, [13.07, 13.29], L=2.0, mat=PALE, **dict(d, out=.03, k=.04))
        if k == 'W':
            Rm = wob(b, split(SM, HM, .286))[:-1] + [HM] + split(HM, AR, .34)[1:]; e = 1.7; mid = (q.L / 2 - 3.95, q.L / 2 + 3.95)
            for a, z in ((e, mid[0]), (mid[1], q.L - e)): coursed(b, q, Rm, u0=a, u1=z, cell=.36, L=1.0)
            for a, z in ((0, e), mid, (q.L - e, q.L)): coursed(b, q, split(SM, HM, .41) + [9.71, AR], u0=a, u1=z, L=1.2, **d)
        elif k in ('IE', 'IW'): coursed(b, q, split(SM, AR, .41), L=1.2, **d)
        else: coursed(b, q, split(SM, HM, .41), L=1.4, **dict(d, k=.1)); coursed(b, q, [HM, 9.71, AR], bays=True, mat=PALE, **dict(d, out=.02, k=.06))
    for k in ('CE', 'CW', 'CN1', 'CN2', 'PS', 'PW', 'PE'):
        q = w[k]; lo = min(b.ground(*q.xy(u, .4)) for u in np.linspace(0, q.L, 9)) - .3; con = dict(CE=(False, True), CW=(True, False), PS=(True, True), PW=(False, True), PE=(True, False)).get(k, (False, False)); Z = [z for z in back if z > lo - .35]
        for zz in {v + op.h for op, u, v in q.ops}: Z[int(np.argmin(np.abs(arr(Z) - zz)))] = zz
        coursed(b, q, Z, ends=con, cell=.6, L=1.1, mat=(ROCK[0], (1.0, .98, .95))); coursed(b, q, [13.07, 13.29], rock=False, ends=con, L=2.0, mat=PALE, out=.05)


# ------------------------------------------------------------------ mouldings, pilasters
def outer(): return arr([(XI, -12.9), (XI, YS), (XE, YS), (XE, YN), (XI, YN), (XI, YR), (-XI, YR), (-XI, YN), (XW, YN), (XW, YS), (-XI, YS), (-XI, -12.9)])


def run(b, P, prof, mat, lod=1, simple=None, closed=False, **k):
    if b.lod > lod: return
    b.extras.append(lambda: b.g.sweep(P, prof if b.lod == 0 else simple or prof, mat, closed=closed, bevel=.004 if b.lod == 0 else 0, **k))


def orders(b, m):
    O = outer(); C = pf.curve
    wt = [(0, WT0 - .03), (.075, WT0 - .03), (.085, WT0 + .02), *C((.075, WT0 + .03), (.075, WT0 + .11), .9, 5), (.095, WT0 + .125), (.105, WT0 + .15), (.105, WT0 + .25), (0, WT1 + .005)]; ps = ('sandstone_buff_smooth', (.88, .95, 1.0))
    i = 5   # broken at the door
    for P in (np.concatenate([O[:i + 1], [(2.02, YR)]]), np.concatenate([[(-2.02, YR)], O[i + 1:]])): run(b, P, wt, ps, simple=[(0, WT0), (.1, WT0), (.1, WT1 - .05), (0, WT1)], w=.55)
    run(b, O, [(0, SC0), (.06, SC0), (.07, SC0 + .05), *C((.085, SC0 + .06), (.17, SC0 + .15), -.4, 4), (.175, SC0 + .17), (.24, SC0 + .18), (.25, SC0 + .2), (.25, SC0 + .32), (.23, SC0 + .345), (0, SM)], ps, 2, simple=[(0, SC0), (.24, SC0 + .18), (.24, SC0 + .34), (0, SM)], w=.5)
    run(b, O, [(0, AR), (.15, AR), (.15, AR + .10), (.165, AR + .105), (.165, AR + .24), *C((.175, AR + .25), (.22, AR + .32), .35, 3), (.245, AR + .33), (.245, AR + .375), (.15, AR + .40)], WARM, 1, simple=[(0, AR), (.16, AR), (.24, AR + .3), (.24, AR + .39), (.15, AR + .4)], w=.45)
    run(b, O, [(.15, 10.47), (.15, 10.87)], WARM, 1, w=.38)
    run(b, O, [(.15, 10.86), (.18, 10.86), (.18, 10.90), *C((.19, 10.905), (.27, 10.97), .4, 4), (.30, 10.975), (.30, 11.0), *C((.31, 11.005), (.42, 11.08), -.4, 4), (.46, 11.085), (.46, 11.12), (.1, 11.12)], ('sandstone_buff_smooth', (.62, .66, .70)), 1, simple=[(.15, 10.86), (.44, 11.1)], w=.7)
    run(b, O, [(.3, 11.10), (.55, 11.10), (.55, 11.13), (.565, 11.135), (.565, 11.17), *C((.57, 11.18), (.66, 11.31), -.38, 6), (.672, 11.315), (.672, 11.345)], BROWN, 2, simple=[(.0, 10.9), (.56, 11.1), (.67, 11.34)], w=.4)
    run(b, O, [(.672, 11.335), (.69, 11.33), (.695, 11.35), (.69, 11.37), (.012, SA + .005)], CU, 2, simple=[(.67, 11.33), (.69, 11.35), (0, SA)], w=.45)
    # under the gutter: brown moulding all round, copper box gutter with straps
    R = m.R; run(b, R, [(.02, 13.27), (.05, 13.27), (.055, 13.31), *C((.06, 13.315), (.14, 13.39), -.4, 4), (.15, 13.39), (.15, 13.43), (0, 13.44)], BROWN, 0, closed=True)
    run(b, R, [(.13, 13.38), (.235, 13.38), (.245, 13.39), (.262, 13.54), (.275, 13.55), (.275, 13.565), (.245, 13.565), (.24, 13.47), (.13, 13.46)], CU, 2, simple=[(0, 13.28), (.25, 13.38), (.27, 13.56), (.1, 13.52)], closed=True, w=.5)
    def straps():
        if b.lod: return
        p = b.part(); p.box(-.013, .013, 0, .19, 0, .012, CU, bevel=.002, skip='b'); p.box(-.013, .013, .178, .19, -.14, .01, CU, bevel=0)
        q = b.part(); q.box(-.028, .028, -.003, .188, -.002, .006, CU, bevel=.001, skip='b')
        for a, c in seg(R):
            L = np.linalg.norm(c - a); F = Frame.wall(a, c, 13.378)
            for i, u in enumerate(np.arange(.32, L - .1, .62)): b.g.merge(q if i % 5 == 4 else p, F.at(u, 0, .258))
    b.extras.append(straps)
    # pilasters
    W = b.w; at = lambda w, x=None, y=None: float((x - w.p0[0]) / w.d[0]) if x is not None else float((y - w.p0[1]) / w.d[1])
    P = [(W['N'], at(W['N'], x=BR * (k + .5)), .54) for k in range(-4, 4)]
    for w in ('NE', 'NW', 'SE', 'SW'):
        w = W[w]; s = 1 if 'E' in str(w)[-3:] else 1; cx = 17.5 * np.sign(w.xy(w.L / 2)[0]); P += [(w, at(w, x=cx + BE * k), .56) for k in (-1, 0, 1)] + [(w, u, .56) for u in (1.0, w.L - 1.0)] + [(w, u, .70) for u in (.35, w.L - .35)]
    e = W['E']; P += [(e, at(e, y=YM + BR * (k + .5)), .54) for k in range(-5, 5)] + [(e, u, .8) for u in (.40, e.L - .40)]; v = W['W']; P += [(v, at(v, y=YM + BR * k), .54) for k in (-.5, .5)] + [(v, at(v, y=YM + s * 3.6), .46) for s in (-1, 1)] + [(v, u, .7) for u in (.35, v.L - .35)] + [(v, u, .5) for u in (1.12, v.L - 1.12)]
    for w, u in ((W['CE'], W['CE'].L - .35), (W['CW'], .35)): P.append((w, u, .7))
    b.extras.append(lambda: [pil(b, w, u, d) for w, u, d in P])


def pil(b, w, u, wd):
    g = b.g; a = wd / 2; o = .13; F = w.F.at(u, 0, 0)
    if b.lod == 2: return
    c0, c1 = u - a <= .02, u + a >= w.L - .02; x0, x1 = (-a - (o if c0 else 0)), (a + (o if c1 else 0))
    if b.lod: g.box(x0, x1, SM, AR, 0, o, WARM, F=F, skip='bdu'); return
    zb, zc = SM + .27, AR - .27; r = g.rng; Z = [zb]
    while Z[-1] < zc - .5: Z.append(Z[-1] + r.uniform(.26, .5))
    Z.append(zc)
    for p, q in zip(Z[:-1], Z[1:]): v = 1 + r.uniform(-.15, .13); g.plate(rect(x0, p + .0018, x1, q - .0018), 0, o + r.uniform(-.0015, .0015), WARM, F=F, bevel=.006, tint=arr([v * r.uniform(.98, 1.07), v, v * r.uniform(.92, 1.06)]), w=.4)
    pl = w.plan(u); R = [(x0, .0), (x0, -o), (x1, -o), (x1, .0)]; R = R[1 if c0 else 0:4 if not c1 else 3]; C = pf.curve
    base = [(0, 0), (.075, 0), (.075, .10), *C((.065, .105), (.065, .165), 1., 5), (.045, .17), (.04, .185), *C((.035, .19), (.012, .235), -.5, 3), (.02, .24), (.02, .262), (0, .27)]; cap = [(0, 0), (.022, .004), (.022, .03), (.004, .036), (.004, .12), *C((.012, .125), (.075, .185), .4, 4), (.085, .19), (.085, .262), (0, .27)]
    if len(R) > 1:
        t = tone(g, .05); g.sweep(R, base, WARM, F=pl, z=SM, bevel=.003, tint=t, w=.5); g.sweep(R, cap, WARM, F=pl, z=zc, bevel=.003, tint=t)


# ------------------------------------------------------------------ the door
SP, RD, DEEP = 3.10, 1.40, 2.15
def door(b, m):
    w = b.w['N']; c = w.L / 2; f = lambda R, k: np.concatenate([[(-R, FLOOR), (R, FLOOR)], arch(2 * R, SP, 'round', n=k)]); n = [16, 5, 3][b.lod]
    w.hole(f(RD, n), .28, GREY, c, 0)
    def go():
        g = b.g; F = w.F.at(c, 0, 0); lod = b.lod
        if lod == 2: g.plate(f(1.4, 4), 0, .01, BOX, F=F, sides=False); g.plate(np.concatenate([arch(4.2, SP, 'round', n=4), arch(2.8, SP, 'round', n=4)[::-1]]), 0, .15, GREY, F=F); return
        A = np.concatenate([[(RD, .78)], arch(2 * RD, SP, 'round', n=n), [(-RD, .78)]])     # up the right side, over, down: right of travel is outwards
        prof = [(0, -.29), (0, .055), (.012, .075), (.03, .078), *pf.curve((.05, .075), (.20, .085), -.75, 6), (.215, .10), (.225, .10), *pf.curve((.235, .10), (.40, .118), -.75, 6), (.415, .135), (.43, .135), *pf.curve((.44, .13), (.545, .14), -.6, 4), (.56, .15), (.575, .15)]
        hood = [(.575, .10), (.575, .175), *pf.curve((.585, .18), (.64, .235), .3, 3), (.66, .24), (.70, .235), (.71, .20), (.71, .0)]
        if lod: g.sweep(A, [(.7, 0), (.7, .2), (.6, .14), (0, .08), (0, -.25)], GREY, F=F, turn=40)
        else:
            L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]); T = L[-1]; s1 = SP - .78; J = list(np.linspace(0, s1, 5)[1:]) + list(s1 + np.linspace(0, T - 2 * s1, 16)[1:]) + list(T - s1 + np.linspace(0, s1, 5)[1:-1]); fine.lay(g, A, arr(prof)[::-1], GREY, F=F, at=J, turn=40, bevel=.003, wear=.2, joint=.005, k=.05); fine.lay(g, A, arr(hood)[::-1], MOSS, F=F, at=J[1::2], turn=40, bevel=.004, wear=.2, joint=.005, k=.05, w=.7)
        # porch: jambs, brick vault, back wall with its moulded frame
        z = -DEEP; g.quads(*vault_(RD - .004, z - .09, -.27, n)[:6], ('brick_orange', (.95, .85, .85)), None, .3, F)
        rows = split(FLOOR, SP, .41); [g.box(*sorted((s * (RD + .012), s * (RD + .3))), FLOOR - .1, SP + .1, z, -.25, ('stucco', (.42, .38, .30)), F=F, bevel=0) for s in (-1, 1)]
        for s in (-1, 1):
            Fs = F * Frame((s * RD, 0, 0 if s < 0 else z), (0, 0, s * 1.), (0, 1, 0)); X = (.28, DEEP) if s < 0 else (0, DEEP - .28)
            for i, (p, q) in enumerate(zip(rows[:-1], rows[1:])):
                xs = [X[0], X[0] + (.62 if i % 2 else 1.15), X[1]]
                for a, d in zip(xs[:-1], xs[1:]): g.plate(rect(a + .002, p + .002, d - .002, q - .002), -.05, 0, GREY, F=Fs, bevel=.004 if lod == 0 else 0, tint=tone(g, .05), w=.2)
            if lod == 0: g.sweep([(X[0], 0), (X[1], 0)], [(0, -.10), (.02, -.10), (.03, -.05), (.05, -.04), (.05, 0), (0, .01)], GREY, F=Fs * Frame((0, SP, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), w=.2)
        g.box(-RD, RD, FLOOR - .12, FLOOR - .001, z, .05, PINKG, F=F, bevel=0); FL = np.concatenate([[(-1.17, SP + .03), (1.17, SP + .03)], arch(2.34, SP + .03, 'round', n=n)]); hd = 2.62; dw = 1.13
        back = poly(np.concatenate([[(-RD - .05, FLOOR - .05), (RD + .05, FLOOR - .05)], arch(2 * RD + .1, SP, 'round', n=n)])).difference(poly(FL)).difference(sbox(-dw, 0, dw, hd)); low, up = back.intersection(sbox(-9, 0, 9, SP + .03)), back.intersection(sbox(-9, SP + .03, 9, 9)); g.plate(low, z - .1, z, GREY, F=F, w=.2, bevel=.006); g.plate(up, z - .1, z - .02, ('brick_orange', (.9, .8, .8)), F=F, bevel=0, w=.2)
        K = [(dw, FLOOR), (dw, hd), (-dw, hd), (-dw, FLOOR)]
        if lod == 0:
            g.sweep(K, [(0, -.09), (0, .0), (.02, .018), (.06, .022), (.075, .035), (.13, .038), (.145, .055), (.18, .075), (.20, .075), (.20, 0)][::-1], GREY, F=F.at(0, 0, z), bevel=.003, w=.2); g.box(-RD, RD, SP - .07, SP + .03, z, z + .10, GREY, F=F, bevel=.012, w=.2)
        # leaves
        G = F.at(0, 0, z - .10); g.plate(sbox(-dw, FLOOR, dw, hd).difference(sbox(-dw + .06, 0, -.03, hd - .06)).difference(sbox(.03, 0, dw - .06, hd - .06)), -.06, .03, DOOR, F=G, bevel=.006 if lod == 0 else 0)
        for s in (-1, 1):
            x0, x1 = sorted((s * .034, s * (dw - .064))); y0, y1 = FLOOR + .012, hd - .064; gl = rect(x0 + .15, FLOOR + .52, x1 - .15, y1 - .18); g.plate(poly(rect(x0, y0, x1, y1)).difference(poly(gl)), -.05, 0, DOOR, F=G, bevel=.004 if lod == 0 else 0); g.panes += 1; g.glass(offset(gl, .01), -.022, (gl[1][0] - gl[0][0], gl[2][1] - gl[0][1]), F=G, org=tuple(gl[0]), blind=.01, lit=.8, room=g.panes)
            if lod: continue
            fine.core.inside(g, gl, 0, fine.core.OVOLO, DOOR, G); hx = s * .115; B = fine.BRASS; g.box(hx - .034, hx + .034, 1.02, 1.42, 0, .006, B, F=G, bevel=.002); fine.core.pipe(g, [(hx, 1.12, .004), (hx, 1.12, .055), (hx, 1.34, .055), (hx, 1.34, .004)], .011, B, G, n=8); g.lathe([(.017, 0), (.017, .012), (0, .014)], B, G.at(hx, 1.065, .006), seg_=10); g.box(gl[0][0], gl[1][0], 1.27, 1.31, -.004, .016, fine.STEEL, F=G, bevel=.002)
            fine.notices(g, 'push', (gl[0][0] + gl[1][0]) / 2 - s * .18, 1.33, .017, F=G); fine.notices(g, 'hours' if s < 0 else 'smoke', (gl[0][0] + gl[1][0]) / 2, 1.86, -.018, F=G); [fine.doors.butt(g, s * (dw - .064), y, 0, -s, DOOR, h=.12) if 0 else g.lathe([(.009, -.06), (.009, .06), (0, .062)], fine.BRASS, G * Frame((s * (dw - .06), y, .008), (1, 0, 0), (0, 0, -1), (0, 1, 0)), seg_=8) for y in (.55, 1.4, 2.3)]
        # fanlight: glass, wrought scrolls, rim, three globes
        H = F.at(0, SP + .03, z - .06); g.glass(poly(offset(ccw(FL), .01)), -.03, (2.34, 1.17), F=F.at(0, 0, z - .06), org=(-1.17, SP + .03), lights=(1, 1), blind=.01, lit=.95)
        if lod: return
        g.plate(poly(FL).difference(poly(np.concatenate([[(-1.11, SP + .075), (1.11, SP + .075)], arch(2.22, SP + .075, 'round', n=n)]))), z - .1, z + .0, BOX, F=F, bevel=.004); pipe = fine.core.pipe
        def scroll(p, d, r, turns=1.6, s=1, stem=None):
            """Spiral starting at p, heading d (degrees), radius r shrinking to its eye."""
            t = np.linspace(0, turns * TAU, int(14 * turns)); rr = r * np.exp(-t * .17); a = rad(d); o = arr(p) + r * arr([-math.sin(a), math.cos(a)]) * s; q = [o + k * arr([math.sin(a + s * u), -math.cos(a + s * u)]) * s for u, k in zip(t, rr)]; q = ([stem] if stem is not None else []) + q; pipe(g, [(x, y, .012) for x, y in q if math.hypot(x, y) < 1.12 and y > .045], .0085, IRON, H, n=5)
        pipe(g, [(0, .05, .012), (0, 1.12, .012)], .01, IRON, H, n=5)
        for s in (-1, 1):
            for i, (x, y, d, r) in enumerate(((.05, .12, 62, .13), (.05, .3, 75, .12), (.06, .55, 50, .11), (.28, .10, 20, .15), (.34, .36, 48, .14), (.30, .66, 70, .11), (.62, .10, 25, .13), (.62, .42, 80, .12), (.86, .12, 60, .10), (.5, .8, 30, .08), (.8, .5, 70, .08), (.12, .82, 60, .09))): scroll((s * x, y), d if s > 0 else 180 - d, r * 1.25, 1.9 + .25 * (i % 3), s, (s * .02, .06 + .03 * i)); scroll((s * (x + .06), y + .02), (d + 62) if s > 0 else 118 - d, r * .85, 1.6, -s, (s * x, y))
            for a in (22, 45, 68): e = (s * math.cos(rad(a)), math.sin(rad(a))); pipe(g, [(s * .03, .07, .01), (e[0] * .55, e[1] * .5 + .1, .01), (e[0] * 1.12, e[1] * 1.12, .01)], .007, IRON, H, n=4)
        for i in (-1, 0, 1): p = (i * .21, .47 + (.03 if not i else 0), .30); pipe(g, [(0, .3, .02), (i * .1, .3, .2), (p[0], p[1] - .12, p[2])], .009, IRON, H, n=6); g.lathe([(.02, -.13), (.04, -.1), (.035, -.085)], IRON, H * Frame(p, (1, 0, 0), (0, 0, -1), (0, 1, 0)), seg_=10); g.ball(p, .088, ('paint_smooth', '#f3efe2'), H, n=14)
        # tablet of names on the east jamb
        T = F * Frame((-RD + .003, 0, -.5), (0, 0, -1.), (0, 1, 0)); g.plate(rect(.0, .95, 1.1, 2.6), 0, .02, ('metal_dark', (1.3, 1.1, .8)), F=T, bevel=.004); [g.box(.12, .12 + g.rng.uniform(.5, .85), y, y + .028, .02, .0235, fine.BRASS, F=T, bevel=0) for y in np.arange(1.05, 2.45, .085)]
    b.extras.append(go)


def vault_(R, z0, z1, n):
    t = np.linspace(0, math.pi, 2 * n + 1); P = np.stack([R * np.cos(t), SP + R * np.sin(t)], 1); S = seg(P, False); N = -(S - [0, SP]) / R; f = lambda z: np.concatenate([S, np.full(S.shape[:2] + (1,), z)], 2); N = np.concatenate([N, 0 * N[..., :1]], 2); u = np.stack([t[:-1], t[1:]], 1) * R; uv = lambda z: np.stack([0 * u + z, u], 2); return f(z0), f(z1), N, N, uv(z0), uv(z1)


def front(b):
    """Porch step, landing, round steps, side walls, rails."""
    F = Frame((0, 0, 0), (-1, 0, 0), (0, -1, 0)); g = b.g; lod = b.lod; y0 = 12.95
    def go():
        for s in (-1, 1):   # green plinths under the ring, and the ledge that runs on from them
            x0, x1 = sorted((s * 1.41, s * 2.24)); g.box(x0, x1, YR - .2, YR + .36, -.6, .80, MOSS, bevel=.018, tint=tone(g), w=.7, skip='d'); x0, x1 = sorted((s * 2.24, s * 4.85)); g.box(x0, x1, YR - .1, YR + .62, -.6, .56, (MOSS[0], (.42, .56, .55)), bevel=.014, w=.7, skip='d')
        if lod == 2: return
        g.box(-1.41, 1.41, YR - .02, y0, -.7, FLOOR, PINKG, bevel=.01, skip='d'); g.box(-2.0, 2.0, y0 + .7, YF + .02, -.7, LAND, PINKG, bevel=.004, skip='d') if lod else None
        if lod == 0:
            for i in range(9): q = (YF - y0 - .64) / 9; [g.box(a + .003, c - .003, y0 + .62 + q * i + .003, y0 + .62 + q * (i + 1) - .003, -.5, LAND + g.rng.uniform(-.0015, .0015), PINKG, bevel=.004, skip='d', tint=tone(g, .05)) for a, c in ((-2.0, -.7 + .5 * (i % 2)), (-.7 + .5 * (i % 2), .75 + .4 * (i % 2)), (.75 + .4 * (i % 2), 2.0))]
        for i in range(3):
            z = FLOOR - .1233 * i; y = y0 + .33 * i
            if i: (fine.lay(g, [(2.0, y), (-2.0, y)], [(-.36, -.17), (0, -.17), (0, -.02), (-.015, -.002), (-.36, 0)], PINKG, z=z, wear=.5, length=1.4, k=.05) if lod == 0 else g.box(-2, 2, y - .35, y, z - .5, z, PINKG))
        for s in (-1, 1): g.box(*sorted((s * 1.41, s * 2.0)), YR + .36, y0, -.6, FLOOR - .002, PINKG, bevel=.008, skip='d')
        for i in range(4):   # three round steps on a landing slab
            r = 3.32 - .36 * (3 - i); z = LAND - .125 * i
            if i == 3: r += .28; z = -.515
            A = circle(0, YF, r, [40, 12][lod], 0, 180); pr = [(-.5, -.2), (0, -.2), (0, -.018), (-.015, -.002), (-.5, 0)]
            if lod == 0 and i < 3: fine.lay(g, A, pr, PINKG, z=z, wear=.5, length=1.35, turn=30, k=.06)
            else: g.prism(np.concatenate([A, [(-r, YF - .02), (r, YF - .02)]]), z - .2, z, PINKG if i < 3 else 'concrete_precast', smooth=20)
        g.prism(np.concatenate([circle(0, YF, 2.6 - .49, [30, 10][lod], 0, 180), [(-2.11, YF - .02)]]), LAND - .1, LAND - .0015, PINKG, smooth=20)
        for s in (-1, 1):   # rock-faced walls, almost black, with a coping of the same stone
            x0, x1 = sorted((s * 2.0, s * 4.9)); g.box(x0, x1, YF - .46, YF, -.9, .73, CRUST, bevel=.01, skip='d'); g.box(*sorted((s * 4.46, s * 4.9)), YR + .7, YF - .4, -.9, .60, CRUST, bevel=.01, skip='d')
            if lod: continue
            for a, c, L in (((x1, YF), (x0, YF), 2.9), ((x0, YF), (x0, YF - .46), .46), ((x1, YF - .46), (x1, YF), .46)):
                W = Frame.wall(a, c); Z = [-.75, -.3, .06, .4, .60]
                for j, (p, q) in enumerate(zip(Z[:-1], Z[1:])):
                    X = joints(g.rng, 0, L, .85) if L > 1 else [0, L]
                    for u, v in zip(X[:-1], X[1:]): pitched(g, W, u, v, p, q, .02, .024, .12, tone(g, .14) * rgb(CRUST[1]), CRUST[0], (u <= 0, v >= L - 1e-6))
            fine.lay(g, [(x1 + .04, YF + .045), (x0 - .04, YF + .045)], [(-.55, 0), (0, 0), (0, .11), (-.02, .13), (-.53, .13), (-.55, .11), (-.55, 0)], (CRUST[0], (.33, .35, .37)), z=.60, wear=.5, length=1.4)
        if lod: return
        pipe = fine.core.pipe
        for s in (-1, 1):
            x = s * 1.62; r = .021; P = [(x, 12.5, .22), (x, 12.5, 1.10), (x, 12.95, 1.10), (x, 13.75, .76), (x, 14.05, .76), (x, 14.05, .42), (x, 13.72, .42), (x, 13.72, LAND)]; pipe(g, bent(P, .07, 4), r, IRON, n=9); pipe(g, [(x, 12.9, FLOOR), (x, 12.9, 1.09)], r, IRON, n=8)
            x = s * 2.45; P = [(s * 2.2, YF + .5, LAND), (s * 2.2, YF + .5, .78), (s * 2.32, YF + .5, .84), (s * 3.42, YF + .75, .33), (s * 3.62, YF + .75, .33), (s * 3.62, YF + .75, .05), (s * 3.32, YF + .72, .05), (s * 3.32, YF + .72, -.5)]; pipe(g, bent(P, .07, 4), r, IRON, n=9)
            for q in ((s * 1.62, 13.72, LAND), (s * 2.2, YF + .5, LAND), (s * 3.32, YF + .72, -.51)): g.lathe([(.05, 0), (.05, .008), (.024, .02)], IRON, Frame(q), seg_=12, bevel=0)
    b.extras.append(go); b.walk(rect(-1.4, 9.8, 1.4, y0), FLOOR); b.walk(rect(-2, y0 + .6, 2, YF), LAND); b.walk(np.concatenate([circle(0, YF, 2.6, 12, 0, 180)]), LAND)
    for s in (-1, 1): x0, x1 = sorted((s * 2.0, s * 4.9)); b.solid(rect(x0, YF - .5, x1, YF + .05), -.9, .73)


# ------------------------------------------------------------------ roof
ZS = 16.1
def roof(b, m):
    e = .16; P = bk.plane; tn, ts, tw, th = 4.45 / (YR + e - 2.57), 4.45 / (2.57 - YC + e), 4.1 / 6.51, .675; X0, X1 = XW - e, XE + e
    main = ([P((0, YR + e), (0, 1), EV, tn), P((0, YC - e), (0, -1), EV, ts)], rect(-17.5, YC - e, 17.5, YR + e)); S = [main]
    for s in (-1, 1): a, c = sorted((s * (XI - e), s * (XE + e))); S.append(([P((a, 0), (-1, 0), EV, tw), P((c, 0), (1, 0), EV, tw), P((0, YN + e), (0, 1), EV, th), P((0, YS - e), (0, -1), EV, th)], rect(a, YS - e, c, YN + e)))
    S.append(([P((PX0 - e, 0), (-1, 0), EV, .84), P((PX1 + e, 0), (1, 0), EV, .84), P((0, PY - e), (0, -1), EV, .80)], rect(PX0 - e, PY - e, PX1 + e, 2.5)))
    E = bk.envelope(S); out = []
    for lift, mat, test in ((0, PURPLE, lambda p: bk.half(arr([-p['q'][0], -p['q'][1], ZS - p['q'][2]]))), (.055, GREENS, lambda p: bk.half(arr([p['q'][0], p['q'][1], p['q'][2] - ZS + .06])))):
        F = []
        for p, q in E:
            for c in polys(q.intersection(test(p))):
                if len(c[0]) > 2 and abs(area(c[0])) > .02: F.append(Face(Polygon(c[0], c[1:]), p['p'], p['p'] + arr([-p['n'][1], p['n'][0]]), p['z'] + lift, p['tan']))
        r = roofs.Roof(b, m, F, EV + lift, mat=mat, eave=None, overhang=0, verge=0, cap='metal' if b.lod < 2 else None, valley=True, join=False, rows=True, thick=.05); r.own, r.kid, r.ring = True, False, m.R; out.append(r)
    b.r0, b.r1 = out; z = lambda x, y: max(r.z(x, y) for r in out if any(f.full.distance(shapely.Point(x, y)) < .02 for f in r.faces)); R = type('R', (), dict(z=staticmethod(z)))
    def go():
        g = b.g; g.box(-16.4, 16.4, 2.57 - .3, 2.57 + .3, 17.55, 18.03, LEADC, bevel=.01, skip='d')
        if b.lod: return
        for x in np.arange(-16.2, 16.3, .305):
            if not any(abs(abs(x) - c) < 1.0 for c in ()): g.box(x - .012, x + .012, 2.57 - .315, 2.57 + .315, 17.6, 18.045, LEADC, bevel=0, skip='d', tint=arr([1, 1, 1]) * g.rng.uniform(.55, 1.0))
        for x, w in ((13.9, .6), (9.5, .55), (-6.8, 1.4), (-15.2, .6)):
            g.box(x - w / 2, x + w / 2, 2.57 - .28, 2.57 + .28, 18.0, 18.24, 'metal_dark', bevel=.01); g.lathe([(.6, 0), (.02, .16)], 'metal_dark', Frame((x, 2.57, 18.24), (1, 0, 0), (0, 1, 0)).turn(45), seg_=4, bevel=0) if w < 1 else g.plate([(-.42, 0), (.42, 0), (0, .15)], -w / 2 - .06, w / 2 + .06, 'metal_dark', F=Frame((x, 2.57, 18.24), (0, 1, 0), (0, 0, 1)), back=True, bevel=0)
        g.tube([(-4.5, 2.57, 18), (-4.5, 2.57, 18.95)], .03, IRON, n=6); g.tube([(-17.6, 2.3, 18.9), (-17.6, 2.3, 19.35)], .09, 'metal_dark', n=10); g.lathe([(.16, 0), (.02, .09)], 'metal_dark', Frame((-17.6, 2.3, 19.38)), seg_=10)
    b.extras.append(go); fw = {}
    for x, y, w, d, t in ((-17.3, 2.3, 1.95, 1.25, 18.95), (-10.4, 2.5, 1.75, 1.15, 18.95), (11.2, 2.5, 1.75, 1.15, 18.95), (17.6, 2.3, 1.95, 1.25, 18.95), (-12.1, -3.9, 1.6, 1.7, 19.0), (-4.25, -5.0, 1.3, 2.2, 19.05)):
        lo = min(z(x + a, y + c) for a in (-w / 2, w / 2) for c in (-d / 2, d / 2)) - .3 if abs(y) < 4.4 and x != -12.1 else 13.2; c = b.mass(rect(x - w / 2, y - d / 2, x + w / 2, y + d / 2), t - .24, bottom=lo, wall=FACE, name='chimney', rough=False); c.is_part = True; c.cap(mat='metal_dark')
        for q in c.walls: coursed(b, q, split(lo, t - .24, .27), L=.7, cell=.6, out=.02, amp=.022, mat=(ROCK[0], (.66, .71, .78)))
        def top(x=x, y=y, w=w, d=d, t=t):
            g = b.g; O = lambda o: rect(x - w / 2 - o, y - d / 2 - o, x + w / 2 + o, y + d / 2 + o); g.prism(O(.11), t - .24, t - .06, (ROCK[0], (.72, .75, .78)), bottom=True, bevel=.015); g.prism(O(.02), t - .06, t, (ROCK[0], (.66, .69, .72)), bevel=.012); [g.lathe([(.14, 0), (.14, .03), (.11, .03), (.10, -.1)], 'metal_dark', Frame((x + k * w * .24, y, t)), seg_=12, bevel=0) for k in (-1, 1) if b.lod == 0]
        b.extras.append(top)
    # stair head with a pyramid roof
    p = b.mass(rect(1.5, -6.1, 5.3, -2.7), 18.0, bottom=13.3, wall=('slate_mixed', (.9, .95, .95)), name='stair head', rough=False); p.is_part = True; b.extras.append(lambda: (b.g.sweep(rect(1.35, -6.25, 5.45, -2.55), [(-.15, 0), (0, 0), (.02, .1), (0, .12)], CU, z=17.95, closed=True), [b.g.face([(*a, 18.06), (*c, 18.06), (3.4, -4.4, 18.9)], ('copper_seamed', (.7, .75, .76))) for a, c in seg(rect(1.35, -6.25, 5.45, -2.55))]))
    q = b.mass(rect(-3.6, -6.4, -.7, -1.4), 16.55, bottom=13.3, wall=('slate_mixed', (.9, .95, .95)), name='roof box', rough=False); q.is_part = True; q.cap(mat='roof_membrane', tint=(.35, .35, .36)); b.extras.append(lambda: b.g.prism(rect(-3.5, -7.4, -1.5, -6.0), 15.2, 15.95, ('roof_tile_clay', (1.3, 1.2, 1.1))))
    # barrel dormer over the terrace, slab on brackets, iron railing
    dm = b.mass(rect(-1.15, -9.75, 1.45, -6.6), 15.55, bottom=13.4, wall=('paint_smooth', '#8d9a8f'), name='dormer', rough=False); dm.is_dormer = True; s = dm['S']; s.put(Light(1.9, 1.75, (3, 2), kind='fixed', recess=.06, reveal=CU), 1.3, 13.72)
    def barrel():
        g = b.g; n = [10, 5, 3][b.lod]; A = arch(2.6, 0, 'round', 1.25, n); F = Frame((.15, -9.75, 15.5), (1, 0, 0), (0, 0, 1)); O = arch(2.9, 0, 'round', 1.4, n); g.plate(np.concatenate([O, A[::-1]]), -3.2, .14, CU, F=F, back=True, smooth=40, bevel=.006); g.glass(poly(np.concatenate([[(-1.12, .04), (1.12, .04)], arch(2.24, .04, 'round', 1.08, n)])), .03, (2.24, 1.1), F=F, org=(-1.12, .04), lights=(4, 1), bar=.03, frame=.04, color=SASHC[1]); g.plate(A, -.05, .0, CU, F=F, sides=False)
        g.box(-3.45, 3.45, -11.15, PY - .02, 13.36, 13.56, ('concrete_precast', (.8, .75, .68)), bevel=.012); g.box(-3.38, 3.38, -11.08, PY - .02, 13.24, 13.36, BROWN, bevel=.008)
        if b.lod == 2: return
        for x in (-2.9, -1, 1, 2.9): g.plate([(0, 0), (1.35, 0), (1.3, -.14), (.5, -.3), (.1, -.75), (0, -.8)], -.09, .09, BROWN, F=Frame((x, PY, 13.24), (0, -1, 0), (0, 0, 1)), back=True, bevel=.008)
        b.railing([(-3.35, PY + .1, 13.56), (-3.35, -11.05, 13.56), (3.35, -11.05, 13.56), (3.35, PY + .1, 13.56)], h=1.0, step=.12, post=1.65, rails=(.1, .86))
    b.extras.append(barrel)
    if b.lod == 0: fine.snow_guards(b, b.r0, ['N'], 'pad', rows=1); fine.lightning(b, b.r1)


# ------------------------------------------------------------------ back and west side
def balusters(b, F, W, D, z):
    """Stone balcony: slab, turned balusters, rail. F: wall frame, middle of the slab's foot."""
    pl = Frame(F.p((0, 0, 0)), F.A[0], -F.A[2], F.A[1]); g = b.g; g.box(-W / 2, W / 2, -D, 0, 0, .17, GREY, F=pl, bevel=.015); g.box(-W / 2 + .06, W / 2 - .06, -D + .06, 0, -.09, 0, GREY, F=pl, bevel=.01)
    for s in (-1, 1): g.plate([(0, 0), (D * .92, 0), (D * .92, -.12), (D * .62, -.2), (D * .42, -.44), (D * .3, -.62), (0, -.7)], -.15, .15, GREY, F=Frame(F.p((s * (W / 2 - .32), -.09, 0)), F.A[2], F.A[1]), back=True, bevel=.012, smooth=50)
    b.balustrade([(-W / 2 + .12, 0), (-W / 2 + .12, -D + .12), (W / 2 - .12, -D + .12), (W / 2 - .12, 0)], .17, h=.72, mat=PALE, step=.2, pier=.2, every=9, F=pl)


def west(b, m):
    w = b.w['W']; b.extras.append(lambda: balusters(b, w.F.at(w.L / 2, .92, 0), 3.7, 1.25, 0))


def court(b, m):
    s = b.w['PS']; b.extras.append(lambda: balusters(b, s.F.at(float((.1 - PX0)), 4.12, 0), 2.7, 1.05, 0))
    # lean-to
    L = b.mass([(8.9, -5.4), (8.9, -10.7), (9.7, -11.9), (XI + .02, -11.9), (XI + .02, -5.4)], 4.55, name='lean-to', rough=False); L['E'].off(); E = [(8.9, -5.4), (8.9, -10.7), (9.7, -11.9), (XI, -11.9), (XI, -5.4)]
    for q in L.walls:
        if q.on: coursed(b, q, split(q.z0, 4.3, .3) + [4.5], cell=.6, L=.95, mat=(ROCK[0], (1.0, .98, .95)))
    def lid():
        g = b.g; o = .14; A = [(8.9 - o, -5.4 + .1), (8.9 - o, -10.7 - .05), (9.65, -11.9 - o), (XI, -11.9 - o)]; T = (XI, -10.6, 6.35); M = ('standing_seam', '#6f7a77'); g.face([(*A[0], 4.6), (*A[1], 4.6), T, (XI, -5.3, 6.35)], M, n=(-.6, 0, .8)); [g.face([(*A[i], 4.6), (*A[i + 1], 4.6), T], M, n=(-.4, -.5, .8)) for i in (1, 2)]; g.face([(*A[0], 4.6), (XI, -5.3, 4.6), (XI, -5.3, 6.35)], ROCK, n=(0, 1, 0))
        g.sweep(A, [(-.12, -.12), (0, -.12), (.03, .02), (0, .03)], BROWN, z=4.56)
        if b.lod: return
        for y in np.arange(-5.7, -10.6, -.45): g.tube([(8.9 - o, y, 4.62), (XI, y, 6.37)], .014, M, square=True)
        for i, k in ((1, 1), (1, .5), (2, .7), (2, .35), (1, .02)): p = lerp(arr(A[i]), arr(A[i + 1]), k); g.tube([(*p, 4.62), (T[0], T[1], 6.37)], .014, M, square=True)
    b.extras.append(lid)
    # terrace over the basement, its stone front, the little entrance
    t = b.mass([(-7, -14.3), (XI - .02, -14.3), (XI - .02, PY + .3), (-7, PY + .3)], .58, bottom=-3.2, name='terrace', rough=False); t.is_part = True; t.cap(mat='concrete_smooth')
    for q in t.walls[:1] + t.walls[3:]: coursed(b, q, split(-3.0, .58, .3), cell=.6, L=1.0, amp=.014, out=.02, mat=(ROCK[0], (.54, .57, .61)))
    p = b.mass(rect(-3.6, -14.27, XI - .05, -13.92), 1.35, bottom=.5, name='parapet', rough=False); p.is_part = True
    for q in (p['S'], p['N'], p['W']): coursed(b, q, [.58, .97, 1.35], cell=.6, L=1.0, amp=.012, out=.02, mat=(ROCK[0], (.54, .57, .61)))
    f = t['S']; f.put(ServiceDoor(1.0, 1.95, BOX), 1.5, -2.0); f.put(Light(.95, .75, (3, 1), kind='fixed', recess=.12, reveal=GREY, blind=.01), 3.0, -.85)
    def lids():
        g = b.g; g.box(-3.65, XI, -14.42, -13.86, 1.35, 1.47, (GREY[0], (.62, .66, .70)), bevel=.012); g.box(-7.25, -3.6, -14.65, -9.6, .60, .80, BROWN, bevel=.01); g.box(-7.3, -3.55, -14.7, -9.6, .80, .84, 'zinc', bevel=.005)
        if b.lod == 0:
            for x, z in ((-6.75, -.3), (-3.2, -.2), (4.6, .55), (7.2, .6)): F = Frame((x, -14.36, z), (1, 0, 0), (0, 0, 1)); g.plate(rect(-.15, -.23, .15, .23), 0, .006, ('paint_smooth', '#22252a'), F=F, bevel=.001); [g.box(-.11, .11, y - .012, y + .012, .006, .0075, ('paint_smooth', '#e9e6dd'), F=F, bevel=0) for y in (-.15, -.08, 0, .08, .15)]
    b.extras.append(lids)


def services(b, m):
    w = b.w; N = w['N']; E, W = w['E'], w['W']; at = lambda q, y: float((y - q.p0[1]) / q.d[1])
    def pipes():
        P = [(N, .13, 0), (N, N.L - .13, 0), (E, at(E, EAST[1] + BR / 2 + .38), 0), (E, at(E, EAST[8] + BR / 2 + .38), 0), (W, at(W, YN - 1.75), 0), (W, at(W, YS + 1.6), 0)]
        for q, u, _ in P:
            fine.downpipe(q, u, 13.40, v0=11.62, mat=CU, r=.058, inlet=.2, foot='ground', out=.04); fine.downpipe(q, u, 11.12, mat=CU, r=.058, foot='ground', out=.29 if q is not N else .26, step=2.4)
        for q, u in ((w['CE'], w['CE'].L - 2.2), (w['CW'], 2.2)): fine.downpipe(q, u, 13.3, mat='copper_brown', r=.055, inlet=.2, foot='boot', out=.07)
    if b.lod < 2: b.extras.append(pipes)
    if b.lod: return
    sv = fine.services; sv.vent(E, at(E, -9.9), 1.75, 'grille'); sv.tap(E, at(E, 3.7)); sv.camera(w['NE'], .55, 4.2, 'dome'); sv.lamp(w['PS'], 1.1, 3.2, 'pack'); sv.meter(w['CN1'], 3.2, -1.2); sv.fdc(w['SW'], 6.6); sv.bell(w['SW'], 6.6, .55)
    sv.plaque(E, E.L - 13.3 if 0 else .75, 1.75, ['STIMSON HALL', 'BIOLOGICAL SCIENCES'], kind='sign', size=.055, out=.045)      # the stones stand up to 3 cm proud
