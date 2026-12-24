"""The finishing pass. Last line of build(b):  fine.finish(b)
Reads what is there (walls, openings, bands, roofs, everything drawn so far) and adds what a building always has: joints in every long stone run, hardware on the doors,
putty and variety in the windows, downpipes, snow guards, flashings, rods, vents, taps, meters, bells, lamps, cameras. Nothing is put over an opening, a band or a thing you drew yourself."""
import copy, types, zlib
from .core import *
from .core import relay
from .windows import FineWindow, better
from .doors import FineDoor, STACK
from . import roof as rf, services as sv
from kit.openings import Curtain, Door, Louvre, Stone, Window
from kit.building import Building

PITCHED_CLADDING = ('slate', 'roof_tile', 'copper_seamed', 'standing_seam', 'asphalt', 'shingle')


def better_door(op, **k):
    """A kit door as a fine one: same opening, trim and colours, real leaves and hardware."""
    if type(op) is not Door: return op
    st = {'panel': 'panel', 'glazed': 'glazed', 'metal': 'steel' if op.leaves == 1 or op.w < 1.6 else 'storefront', 'flush': 'steel', 'plank': 'plank'}[op.style]; n = op.rows or 1
    d = FineDoor(op.w, op.h, op.head, style=st, leaves=op.leaves, lights=(1, n), stack=('4' if n in (1, 3) else '6') if st == 'panel' else 'half', lite='half' if op.style == 'metal' else 'none', **k); keep = {q: v for q, v in d.__dict__.items() if q in ('style', 'vary')}; own = {q: v for q, v in op.__dict__.items() if q not in ('style', 'vary')}
    d.__dict__.update(own); d.__dict__.update(keep); d.gl = (1, n); return d


# ------------------------------------------------------------------ what is where on a wall
class Busy:
    """Taken places on every wall."""
    def __init__(s, b):
        s.b = b; s.R = {}; T = []
        for P, _, _, _, _, I in b.g.op:
            if len(I): T.append(P[I])
        s.T = np.concatenate(T) if T else np.zeros((0, 3, 3)); s.lo, s.hi = (s.T.min(1), s.T.max(1)) if len(s.T) else (np.zeros((0, 3)),) * 2
        for m in b.masses:
            for w in m.walls: s.R[id(w)] = s.read(w)

    def read(s, w):
        b = s.b; R = []
        for op, u, v in w.ops:
            q = op.w / 2 + max(getattr(op, 'margin', .02), .1) + (.08 if getattr(op, 'sur', ()) else 0); R.append((u - q, v - .22, u + q, v + op.h + (.42 if getattr(op, 'sur', ()) else .06), 'open'))
        for c, u, v in w.holes: a = bbox(c.ring); R.append((u + a[0] - .2, v + a[1] - .1, u + a[2] + .2, v + a[3] + .35, 'open'))
        for B in w.m.bands:
            if w.i in B['W']: P = B['P']; R.append((-9, B['v'] + P[:, 1].min() - .02, w.L + 9, B['v'] + P[:, 1].max() + .02, 'band', float(P[:, 0].max())))
        U = np.arange(0, w.L + .2, .2)
        for m in b.masses:
            if m is w.m: continue
            q = np.array([m.poly.contains(Point(w.xy(min(u, w.L), .22))) for u in U]) if m.poly.distance(LineString([w.p0, w.p1])) < .4 else np.zeros(len(U), bool)
            for i in np.nonzero(q)[0]: R.append((U[i] - .15, m.z0, U[i] + .15, m.top + .3, 'mass'))
        if len(s.T):
            c0, c1 = np.minimum(w.p0, w.p1) - 1.2, np.maximum(w.p0, w.p1) + 1.2; k = (s.hi[:, 0] > c0[0]) & (s.lo[:, 0] < c1[0]) & (s.hi[:, 1] > c0[1]) & (s.lo[:, 1] < c1[1]) & (s.hi[:, 2] > w.z0) & (s.lo[:, 2] < w.z1 + 1)
            if k.any():
                L = (s.T[k] - w.F.o) @ w.F.A.T; a, e = L.min(1), L.max(1); h = (e[:, 2] > .012) & (a[:, 2] < .9) & (e[:, 0] > 0) & (a[:, 0] < w.L); q = np.c_[a[h, :2], e[h, :2]]
                if len(q): q = np.unique(np.round(q, 1), axis=0); R += [(x0 - .06, y0 - .06, x1 + .06, y1 + .06, 'thing') for x0, y0, x1, y1 in q[:4000]]
        return R

    def free(s, w, u, v, W, H, bands=False):
        """Is the rectangle W x H centred on (u, v) clear?"""
        if u - W / 2 < .05 or u + W / 2 > w.L - .05 or v + H / 2 > w.z1 or v - H / 2 < w.z0 + .02 or (w.top and v + H / 2 > np.interp(u, *arr(w.top).T)): return False
        return not any(r[0] < u + W / 2 and r[2] > u - W / 2 and r[1] < v + H / 2 and r[3] > v - H / 2 for r in s.R[id(w)] if bands is False or r[4] != 'band')

    def take(s, w, u, v, W, H): s.R[id(w)].append((u - W / 2, v - H / 2, u + W / 2, v + H / 2, 'part'))

    def find(s, w, W, H, v, want, bands=False, step=.15, reach=99):
        """The free position nearest to `want`; v above the ground there. None if there is no room."""
        U = np.arange(.05 + W / 2, w.L - W / 2 - .04, step)
        for u in sorted(U, key=lambda q: abs(q - want)):
            if abs(u - want) > reach: return None
            if s.free(w, u, s.b.ground(*w.xy(u, .3)) + v, W, H, bands): return float(u)
        return None

    def open_(s, w):
        """Share of the wall that stands in the open."""
        if not w.on or w.L < .8: return 0.
        t = [r for r in s.R[id(w)] if r[4] == 'mass' and r[3] > s.b.ground(*w.xy(w.L / 2, .3)) + 2.5]; U = np.linspace(.1, w.L - .1, max(3, int(w.L / .5))); return float(np.mean([not any(r[0] <= u <= r[2] for r in t) for u in U]))


def kinds(b):
    m = b.sty['wall']; n = mname(m); rf_ = mname(b.sty['roof']); return dict(old=b.old, slate=rf_.startswith('slate'), brick=n.startswith('brick'), rough=MATBY[n]['relief'] >= 20)


# ------------------------------------------------------------------ the pass
def finish(b, front=None, stones=True, doors=True, windows=True, rain=True, roof=True, services=True, wear=.35, length=1.15, storm=0., ac=.03, open_=.05, screen=0., lamps=True, name=None, guards=None, keep=(), tell=False):
    """front: side with the main door ('S', a wall, or None = found by itself): no meters and downpipes there. wear 0..1: chips and worn edges near the ground. length: usual stone length.
    storm, ac, open_, screen: share of windows with one. guards: snow guards 'pad', 'loop', 'rail' or False (None = pads on old slate). name: text for a small sign beside the main door.
    keep: words in the source line report ('my-hall.py:118') whose runs stay in one piece. Any part can be switched off: stones doors windows rain roof services lamps. tell=True lists what was put where."""
    if getattr(b, 'fine_done', False): b.warn('fine.finish was called twice'); return b
    b.fine_done = True; rng = np.random.default_rng(zlib.crc32(b.slug.encode()) + 7); K = kinds(b); lod = b.lod; walls = [w for m in b.masses if not getattr(m, 'is_dormer', 0) and not getattr(m, 'is_part', 0) for w in m.walls if w.on]
    # doors first: they decide where the front is
    D = [(w, i) for w in walls for i, (op, u, v) in enumerate(w.ops) if isinstance(op, Door)]
    if front is None and D: F = max(D, key=lambda q: q[0].ops[q[1]][0].w * q[0].ops[q[1]][0].h * (1 + .15 * sum(1 for d in D if d[0] is q[0])))[0]
    else: F = front if hasattr(front, 'F') else max((w for w in walls), key=lambda w: w.L * (w.n @ side(front or 'S') > .7), default=None)
    fn = F.n if F is not None else arr([0, -1]); b.fine_front = F
    if doors:
        first = min((q for q in D if q[0] is F), key=lambda q: abs(q[0].ops[q[1]][1] - F.L / 2) - q[0].ops[q[1]][0].w, default=None)
        for w, i in D:
            op, u, v = w.ops[i]; front_ = w is F and op.w > 1.2; w.ops[i] = (better_door(op, notice=(['hours', 'smoke'] if (w, i) == first else 'smoke' if front_ and rng.random() < .25 else None if front_ else 'exit' if rng.random() < .3 else None)), u, v)
        cache = {}
        for w, i in D:   # equal doors stay one drawing
            op, u, v = w.ops[i]; o = cache.setdefault((type(op).__name__, op.w, op.h, op.head, str(getattr(op, 'fine', op.style)), str(op.leaf_mat), str(op.sur), str(op.notice) if hasattr(op, 'notice') else ''), op); w.ops[i] = (o, u, v)
    if windows and lod == 0: vary_windows(b, walls, rng, storm, ac, open_, screen, K)
    if lod == 2: return b
    B = Busy(b); O = {id(w): B.open_(w) for w in walls}; log = [] if tell else None
    if tell:
        for nm in ('lamp', 'reader', 'fdc', 'bell', 'meter', 'tap', 'vent', 'camera', 'plaque', 'louvre'): spy(nm, log)
    if rain: downpipes(b, B, walls, O, fn, rng, K)
    if lod == 0:
        if roof: roofscape(b, rng, K, guards)
        if services: hang(b, B, walls, O, F, fn, D, rng, K, lamps, name)
        elif lamps: hang(b, B, walls, O, F, fn, D, rng, K, lamps, name, only='lamps')
    if tell: [print('  fine:', q) for q in log]; [setattr(sv, k, f) for k, f in SPIED.items()]; SPIED.clear()
    if stones and lod == 0:
        done = b.finish
        def fin():
            done(); n = lay_all(b, wear, length, keep); b.stats['stones'] = n; return b
        b.finish = fin
    return b


SPIED = {}
def spy(nm, log):
    f = getattr(sv, nm); SPIED[nm] = f
    def g(w, u, v=None, *a, **k): p = w.xy(u); log.append(f"{nm} {a[0] if a and isinstance(a[0], str) else k.get('kind', '')} on {w} u={u:.2f} v={v if v is None else round(v, 2)} at ({p[0]:.1f}, {p[1]:.1f})"); return f(w, u, v, *a, **k)
    setattr(sv, nm, g)


def side(k): a = rad({'E': 0, 'NE': 45, 'N': 90, 'NW': 135, 'W': 180, 'SW': 225, 'S': 270, 'SE': 315}[k.rstrip('0123456789')]); return arr([math.cos(a), math.sin(a)])


def lay_all(b, wear=.35, length=1.15, keep=()):
    """Lay every recorded stone run of the building again in single stones. Chips and wear only within reach of the ground."""
    g = b.g; R = list(g.__dict__.get('runs_', [])); g.mute_ = True; n = 0
    for r in R:
        if any(k in r[5] for k in keep): continue
        P = [g.op[i][0] for i in range(r[3], r[4]) if len(g.op[i][5])]
        if not P: continue
        P = np.concatenate(P); c = P.mean(0); low = P[:, 2].min() - b.ground(c[0], c[1]); near = low < 2.6; tall = np.ptp(P[:, 2])
        was, end = g.op[r[3]:r[4]], len(g.op)
        try: n += relay(g, r, length=length * (1 if near else 1.15), wear=wear if near else 0, joint=.006 if near else .007)
        except Exception as e: b.warn(f'fine: could not lay {r[0]} at {r[5]} in stones ({type(e).__name__}: {e})')
        if g.mid: g.op[r[3]:r[4]] = was; del g.op[end:]      # middle level: the run stays in one piece, but the random numbers were drawn as for the finest
    g.mute_ = False; return n


def vary_windows(b, walls, rng, storm, ac, open_, screen, K):
    """Every kit sash becomes a fine one; a few are open, have a machine in them, or a storm window. Up to seven drawings per window type."""
    pool = {}
    for w in walls:
        for i, (op, u, v) in enumerate(w.ops):
            if type(op) is not Window or op.blind or op.kind not in ('sash', 'fixed', 'casement'): continue
            h = v - b.ground(*w.xy(u, .3)); far = h > 9.5; r = rng.random(); k = 'plain'
            if op.kind == 'sash' and op.w > .6 and op.head != 'circle':
                if r < storm: k = 'storm'
                elif r < storm + ac and h > 1.2 and .75 < op.w < 1.7: k = 'ac'
                elif r < storm + ac + open_ * .6: k = 'open1'
                elif r < storm + ac + open_: k = 'open2'
                elif r < storm + ac + open_ + screen: k = 'screen'
            q = (id(op), k, far)
            if q not in pool:
                o = {'plain': {}, 'storm': dict(storm=True), 'ac': dict(ac=1., open=.42), 'open1': dict(open=.22), 'open2': dict(open=.6), 'screen': dict(screen=True)}[k]; pool[q] = better(op, **o); pool[q].light_detail = far
            w.ops[i] = (pool[q], u, v)


def downpipes(b, B, walls, O, fn, rng, K):
    """Rainwater pipes near the ends of walls under an eave or a parapet, at most about 14 m apart, never on the front."""
    done = []
    for w in walls:
        m = w.m; H = w.z1 - b.ground(*w.xy(w.L / 2, .3))
        if O[id(w)] < .6 or w.L < 5 or H < 3.2 or w.n @ fn > .7 or w.i in {i for r in b.roofs if getattr(r, 'mass', None) is m for i in getattr(r, 'gables', ())}: continue
        r = next((r for r in b.roofs if getattr(r, 'mass', None) is m), None)
        if r is None: continue
        pitched = bool(getattr(r, 'faces', ())); lip = max(m.lip, getattr(r, 'overhang', 0) if pitched else 0); jogs = []
        for q in B.R[id(w)]:
            if q[4] == 'band' and .02 < q[5] and q[3] < w.z1 - .3 and q[1] > b.ground(*w.xy(w.L / 2, .3)) + .25: jogs.append(((q[1] + q[3]) / 2, q[5]))
        n = max(1, int(round(w.L / 14))) + (1 if w.L > 9 else 0); want = [.45, w.L - .45] if n >= 2 else [.45 if rng.random() < .5 else w.L - .45]; want += [w.L * (i + 1) / (n - 1) for i in range(n - 2)]
        for t in want:
            gz = b.ground(*w.xy(clamp(t, 0, w.L), .3)); hh = w.z1 - gz - .3; u = B.find(w, .24, hh - .2, hh / 2, t, bands=True, reach=3.5)
            if u is None or any(np.linalg.norm(w.xy(u) - p) < 2.0 for p in done): continue
            c = [q for q in w.m.bands if w.i in q['W'] and q['v'] + q['P'][:, 1].max() > w.z1 - .15]; top = w.z1 - (max((float(np.ptp(q['P'][:, 1])) for q in c), default=.0) + .02) if c else w.z1 - .06
            if not pitched and hasattr(r, 'zd') and gz + 2.5 < r.zd < w.z1 - .1:
                top = r.zd + .0; cl = [q for q in B.R[id(w)] if q[4] == 'band' and q[1] < top + .12 and q[3] > top - .34 and q[5] > .04]
                if cl: top = min(q[1] for q in cl) - .08 if max(q[3] - q[1] for q in cl) < 1.2 else top
                else: rf.scupper(w, u, r.zd + .02)
            rf.downpipe(w, u, top, hopper=not pitched or (K['old'] and rng.random() < .35), inlet=None, foot='boot' if K['old'] and rng.random() < .6 else 'shoe', kind='round' if K['old'] else 'square', r=.05 if H > 8 else .04, jogs=[j for j in jogs if j[0] < top - .5]); done.append(w.xy(u)); B.take(w, u, gz + hh / 2, .3, hh)


def roofscape(b, rng, K, guards):
    """Snow guards, flashings, rods on the ridges, soil pipes and small fans."""
    ch = [m for m in b.masses if m.name == 'chimney']; H = max((r.top() for r in b.roofs if hasattr(r, 'top')), default=0)
    for r in b.roofs:
        fs = getattr(r, 'faces', ())
        if fs and not getattr(r, 'kid', False):
            mt = mname(r.mat); area_ = sum(f.full.area for f in fs)
            if area_ < 12: continue
            if guards is not False and mt.startswith(('slate', 'roof_tile', 'copper_seamed', 'standing_seam')) and (guards or K['old']): rf.snow_guards(b, r, kind=guards or 'pad', rows=2 if area_ > 700 else 3)
            if K['old'] and area_ > 60: rf.lightning(b, r)
            for m in ch:
                c = m.poly.centroid
                if any(f.full.contains(c) for f in fs) and r.z(c.x, c.y) < m.top: rf.flashing(b, r, m.R)
            back = [f for f in fs if f.full.area > 25 and .25 < f.tan < 1.8 and mt.startswith(PITCHED_CLADDING)]
            for _ in range(min(3, int(area_ / 140) + 1) if back else 0): soil(b, r, back[int(rng.integers(len(back)))], rng)
        elif type(r).__name__ == 'Flat' and r.par > .15 and r.mass.poly.area > 60: flat_things(b, r, rng, ch)


def soil(b, r, f, rng):
    def draw():
        x0, y0, x1, y1 = f.poly.bounds
        for _ in range(30):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if rf.free_at(b, f, x, y, .9): z = f.z(x, y); rf.fan(b, x, y, z - .02, kind='stack'); return
    rf.later(b, draw)


def flat_things(b, r, rng, ch):
    """A few soil pipes and one or two mushroom fans on a flat roof, kept low and away from the edge."""
    I = r.mass.poly.buffer(-2.2)
    if I.is_empty: return
    T = [m.poly for m in b.masses if m is not r.mass and m.top > r.zd + .1 and m.z0 < r.zd + .5]
    def draw():
        Q = [p for p, *_ in [(c[0], 0) for c in b.g.op if len(c[5])]]; V = np.concatenate(Q) if Q else np.zeros((0, 3)); V = V[(V[:, 2] > r.zd + .15) & (V[:, 2] < r.zd + 6)]; x0, y0, x1, y1 = I.bounds; n = 0; want = ['stack'] * min(4, int(I.area / 120) + 1) + ['mushroom'] * min(3, int(I.area / 220) + 1); put = []
        for k in want:
            for _ in range(40):
                p = arr([rng.uniform(x0, x1), rng.uniform(y0, y1)]); q = Point(p)
                if not I.contains(q) or any(t.distance(q) < .8 for t in T) or any(np.linalg.norm(p - o) < 1.6 for o in put) or (len(V) and (np.abs(V[:, :2] - p).max(1) < .7).any()): continue
                rf.fan(b, *p, r.zd - .005, d=float(rng.choice([.6, .7, .85])), kind=k); put.append(p); break
    rf.later(b, draw)


def hang(b, B, walls, O, F, fn, D, rng, K, lamps, name, only=None):
    """Services on the walls."""
    gnd = lambda w, u: b.ground(*w.xy(u, .3)); open_ = [w for w in walls if O[id(w)] > .5 and w.L > 1.5]; back = [w for w in open_ if w.n @ fn < .7 and w.L > 4]; near = lambda w, u, v: v - gnd(w, u) < 3.2
    # at the doors
    many = {}
    for w, i in D: many[id(w.ops[i][0])] = many.get(id(w.ops[i][0]), 0) + 1
    for w, i in D:
        op, u, v = w.ops[i]; main = w.n @ fn > .7
        if O[id(w)] < .3 or not near(w, u, v) or (many[id(op)] > 2 and not main): continue     # a row of French doors is no entrance
        big = op.w > 1.25; e = op.w / 2 + max(op.margin, .1) + .12; hd = v + min(op.h, 2.6)
        if lamps:
            if main and big:
                k = 'lantern' if K['old'] else 'cylinder'; U = [u - e - .22, u + e + .22]
                if all(B.free(w, q, v + 2.15, .34, .6) for q in U): [(sv.lamp(w, q, v + 2.2, k), B.take(w, q, v + 2.15, .34, .7)) for q in U]
            elif B.free(w, u, v + op.h + .62, .44, .3): sv.lamp(w, u, v + op.h + .62, 'jar' if K['old'] and rng.random() < .4 else 'pack'); B.take(w, u, v + op.h + .62, .5, .4)
        if only: continue
        for s in (1, -1):
            q = u + s * (e + .1)
            if B.free(w, q, v + 1.08, .12, .2): sv.reader(w, q, v + 1.08); B.take(w, q, v + 1.08, .14, .22); break
        if main and big and b.fine_front is w and w.ops[i][1] == min((o[1] for o in w.ops if isinstance(o[0], Door)), key=lambda t: abs(t - u)):
            q = B.find(w, .16, .16, v + .95 - gnd(w, u), u + e + .5, reach=1.6)
            if q is not None and not hasattr(b, 'fine_push'): sv.reader(w, q, v + .95, button=True); B.take(w, q, v + .95, .18, .18); b.fine_push = 1
    if name and F is not None:
        d = next((o for o in F.ops if isinstance(o[0], Door)), None)
        if d: q = B.find(F, 1.1, .4, d[2] + 1.6 - gnd(F, d[1]), d[1] - d[0].w / 2 - 1.1, reach=4)
        if d and q is not None: sv.plaque(F, q, d[2] + 1.6, name, kind='sign'); B.take(F, q, d[2] + 1.6, 1.1, .4)
    if only or not open_: return
    # fire: connection near the front corner, bell above it
    cand = sorted([w for w in open_ if w.L > 3], key=lambda w: -(w.n @ fn) * 5 - w.L * .05); w = next((w for w in cand if w.n @ fn < .95), cand[0] if cand else None)
    if w is not None:
        u = B.find(w, .4, .7, 1.05, w.L * .12)
        if u is not None:
            sv.fdc(w, u, gnd(w, u) + .95); B.take(w, u, gnd(w, u) + 1.05, .45, .75)
            if B.free(w, u, gnd(w, u) + 2.7, .3, .65): sv.bell(w, u, gnd(w, u) + 2.78); B.take(w, u, gnd(w, u) + 2.7, .3, .65)
    # power and gas at the back
    if back:
        w = max(back, key=lambda w: -(w.n @ fn) * 4 + min(w.L, 20) * .1); u = B.find(w, .5, 2.6, 1.5, w.L * .85, bands=True)
        if u is not None: sv.meter(w, u, gnd(w, u) + 1.5, riser=min(2.2, w.z1 - gnd(w, u) - 2.1)); B.take(w, u, gnd(w, u) + 1.6, .5, 3.6)
        u = B.find(w, 1.0, 1.1, .55, w.L * .7)
        if u is not None and w.L > 8: sv.meter(w, u, gnd(w, u), 'gas'); B.take(w, u, gnd(w, u) + .55, 1.0, 1.1)
    # taps, vents, cameras all round
    for w in open_:
        g0 = gnd(w, w.L / 2)
        if w.L > 6 and rng.random() < .75:
            u = B.find(w, .16, .3, .5, w.L * rng.uniform(.2, .8), reach=6)
            if u is not None: sv.tap(w, u, gnd(w, u) + .5, box=not K['old'] or rng.random() < .3); B.take(w, u, gnd(w, u) + .5, .2, .3)
        for _ in range(int(w.L / 9) + (rng.random() < .5)):
            low = rng.random() < .55; v = rng.uniform(.35, .7) if low else rng.uniform(3., max(3.1, min(8., w.z1 - g0 - .8))); u = B.find(w, .3, .25, v, w.L * rng.uniform(.05, .95), reach=4)
            if u is None: continue
            k = 'brick' if K['old'] and low else str(rng.choice(['grille', 'hood', 'round'])) ; sv.vent(w, u, gnd(w, u) + v, k); B.take(w, u, gnd(w, u) + v, .5, .4)
    for w in back[:]:
        if w.L > 7 and w.z1 - gnd(w, .5) > 4.2 and rng.random() < .5:
            u = B.find(w, .3, .4, 3.7, rng.choice([.5, w.L - .5]), reach=2)
            if u is not None: sv.camera(w, u, gnd(w, u) + 3.7, 'dome' if rng.random() < .7 else 'bullet'); B.take(w, u, gnd(w, u) + 3.7, .3, .4); sv.conduit(w, [(u, gnd(w, u) + 3.8), (u, min(w.z1 - .35, gnd(w, u) + 5.2))], box=False) if B.free(w, u, gnd(w, u) + 4.6, .1, 1.2) else None
