"""Roofs. Every pitched roof is a set of planes over a plan (straight skeleton), so crossing roofs cut each other cleanly and gables, valleys and dormers fit by themselves."""
import math
import numpy as np
import shapely
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box as sbox
from .core import *
from .core import seg, seg_normals
from . import profiles as pf, skeleton


class Face:
    __slots__ = ('poly', 'pl', 'p0', 'p1', 'z0', 'tan', 'full', 'side', 'free')
    def __init__(s, poly, p0, p1, z0, tan):
        d = unit(arr(p1) - arr(p0)); n = arr([-d[1], d[0]]); s.poly = s.full = poly; s.p0, s.p1, s.z0, s.tan = arr(p0), arr(p1), z0, tan; s.pl = (n[0] * tan, n[1] * tan, z0 - tan * (n @ s.p0)); s.side = math.degrees(math.atan2(-n[1], -n[0])) % 360; s.free = []
    def z(s, x, y): return s.pl[0] * x + s.pl[1] * y + s.pl[2]
    def frame(s):
        """x along the eave (left to right from outside), y up the slope, z off the surface."""
        d = unit(s.p1 - s.p0); n = arr([-d[1], d[0]]); c = 1 / math.hypot(1, s.tan); return Frame((*s.p0, s.z0), (*d, 0), (n[0] * c, n[1] * c, s.tan * c))


def shift_ring(R, D):
    """Move every edge outwards by its own distance."""
    R = arr(R); n = len(R); _, N = seg_normals(R, True, 0); out = []
    for i in range(n):
        a, b = i - 1, i; M = np.stack([N[a], N[b]]); c = [N[a] @ R[i] + D[a], N[b] @ R[i] + D[b]]; out.append(np.linalg.solve(M, c) if abs(np.linalg.det(M)) > 1e-3 else R[i] + N[b] * D[b])
    return arr(out)


class Roof:
    """r.z(x, y) is the surface height. r.dormers(...), r.skylight(...), b.chimney(..., on=r)."""

    def __init__(s, b, mass, faces, z, mat=None, eave='box', overhang=.4, verge=.25, cap='metal', valley=True, thick=.05, soffit=None, gables=(), parapet=0, tint=None, join=True, rows=True, cope=None, kneeler=True, apex=None, wall_t=.45, gutter=False, cope_h=.14):
        s.b, s.mass, s.faces, s.ze = b, mass, faces, z; s.mat = mat or b.sty['roof']; s.eave, s.overhang, s.verge, s.cap, s.valley, s.t, s.soffit, s.gables, s.parapet, s.tint, s.join, s.rows = eave, overhang, verge, cap, valley, thick, soffit, set(gables), parapet, tint, join, rows
        s.cope, s.kneeler, s.apex, s.wall_t, s.gutter, s.cope_h = cope, kneeler, apex, wall_t, gutter, cope_h; s.valleys = []; s.extra = []; s.kids = []; b.roofs.append(s)

    def z(s, x, y):
        q = [f.z(x, y) for f in s.faces if f.full.distance(Point(x, y)) < .02]; return max(q) if q else s.ze
    def face(s, side):
        a = {'E': 0, 'NE': 45, 'N': 90, 'NW': 135, 'W': 180, 'SW': 225, 'S': 270, 'SE': 315}[side]; return max((f for f in s.faces if abs((f.side - a + 180) % 360 - 180) < 30), key=lambda f: f.full.area, default=None) or (_ for _ in ()).throw(KeyError(f"roof has no slope facing {side}"))
    def top(s): return max(f.z(*p) for f in s.faces for p in f.full.exterior.coords)

    def profile(s, p0, p1):
        """Surface height along a wall: [(u, z)]"""
        p0, p1 = arr(p0), arr(p1); L = np.linalg.norm(p1 - p0); d = (p1 - p0) / L; U = {0., float(L)}; ln = LineString([p0 - d * .001, p1 + d * .001]); nrm = arr([-d[1], d[0]]) * .02
        for f in s.faces:
            for c in (arr(f.full.exterior.coords)):
                u = (c - p0) @ d
                if .01 < u < L - .01 and abs((c - p0) @ arr([-d[1], d[0]])) < 1.2: U.add(float(u))
            for g in s.faces:
                if g is f: continue
                q = f.full.intersection(g.full).intersection(LineString([p0 + nrm, p1 + nrm]))
                if not q.is_empty: U.add(float((arr(q.centroid.coords[0]) - p0) @ d))
        P = [(u, s.z(*(p0 + d * clamp(u, .005, L - .005) + nrm))) for u in sorted(U)]; out = [P[0]]
        for i in range(1, len(P) - 1):
            a, b, c = out[-1], P[i], P[i + 1]
            if abs((b[1] - a[1]) * (c[0] - a[0]) - (c[1] - a[1]) * (b[0] - a[0])) > .004 * (c[0] - a[0]): out.append(P[i])
        return out + [P[-1]]

    # ---- things standing on it
    def dormers(s, side, win, n=None, at=None, w=None, h=None, up=.6, kind='gable', pitch=45, left=0, right=0, wall=None, cheek=None, overhang=.18, front=None, setup=None, **k):
        """Row of dormers on a slope. at: distances along the eave from its left end, or n evenly spaced. up: height of the front wall's foot above the eave.
        kind: gable, hip, shed, flat, round, wall (front flush with the wall below). setup(mass): add your own trim. Returns the masses."""
        f = s.face(side); L = np.linalg.norm(f.p1 - f.p0); d = unit(f.p1 - f.p0); inn = arr([-d[1], d[0]]); w = w or win.w + .5; h = h or win.h + .45; us = arr(at) if at is not None else left + (np.arange(n) + .5) * (L - left - right) / n; out = []
        for u in us:
            o = 0 if kind == 'wall' else up / f.tan if front is None else front; p = f.p0 + d * u + inn * o; zb = f.z(*p); back = min(h / f.tan, 30) + .05; a, c = p - d * w / 2, p + d * w / 2; ring = arr([a, c, c + inn * back, a + inn * back])
            m = s.b.mass(ring, zb + h, bottom=zb - .35, wall=wall or s.b.sty.get('dormer', s.b.sty['frame']), name='dormer', rough=False); m.is_dormer = True; m.walls[2].off(); fr = m.walls[0]; fr.put(win, w / 2, zb + (h - win.h) * .45)
            if cheek: m.walls[1].mat = m.walls[3].mat = cheek
            kw = dict(dict(overhang=overhang, eave='box', mat=s.mat, rows=False, cap=s.cap), **k); dp = back + (w / 2 * math.tan(rad(pitch)) / f.tan if kind in ('gable', 'round') else 0) + .3
            big = arr([a, c, c + inn * dp, a + inn * dp])
            if kind in ('gable', 'wall'): r = make(s.b, m, 'gable', pitch, ring=big, gables=[0, 2], **dict(dict(verge=overhang), **kw))
            elif kind == 'hip': r = make(s.b, m, 'hip', pitch, ring=big, gables=[2], **kw)
            elif kind == 'shed': r = make(s.b, m, 'shed', min(pitch, 15), ring=big, up=2, **kw)
            elif kind == 'flat': r = make(s.b, m, 'shed', 2, ring=big, up=2, **kw)
            elif kind == 'round': r = Barrel(s.b, m, p, d, inn, w, dp, zb + h, overhang, s.mat if k.get('mat') is None else k['mat'])
            r.kid = True; s.kids.append(m)
            if setup: setup(m)
            out.append(m)
        return out

    def skylight(s, side, u, v, w=1.0, h=1.4):
        """Flat roof light on a slope: u along the eave, v up the slope to its lower edge."""
        F = s.face(side).frame().at(u, v); s.extra.append(lambda g: (g.box(-w / 2, w / 2, 0, h, 0, .09, 'metal_dark', F=F, skip='d'), g.glass(rect(-w / 2 + .06, .06, w / 2 - .06, h - .06), .095, (w, h), F=F, lit=.3))); return s

    # ---- building
    def build(s):
        b, g, lod = s.b, s.b.g, s.b.lod; metal = b.sty['metal'] if s.cap == 'metal' else s.cap
        for f in s.faces:
            if f.poly.is_empty: continue
            F = f.frame(); inv = lambda p: ((arr([p[0], p[1], f.z(*p)]) - F.o) @ F.A.T)[:2]
            for R in polys(f.poly):
                Q = [arr([inv(p) for p in r]) for r in R]; ok = lambda m: s.free(f, F, m)
                g.plate(Polygon(Q[0], Q[1:]), -s.t, 0, s.mat, F=F, bevel=0, side=metal if lod == 0 else None, hide=(lambda m: not ok(m)) if lod == 0 else (lambda m: True), tint=s.tint, w=.4)
                if lod == 0 and s.rows and MATBY[s.mat if isinstance(s.mat, str) else s.mat[0]]['name'].startswith(('slate', 'shingle', 'asphalt')): s.slate_edge(f, F, Q[0])
        if lod < 2: s.ridges(metal)
        s.eaves(metal)
        for e in s.extra: e(g) if lod < 2 else None

    def free(s, f, F, m):
        """Is this edge (midpoint in face coordinates) a real edge, or does another surface go on from here?"""
        P = F.p((*m, 0)); q = P[:2]
        if s.parapet and any(i < len(s.mass.walls) and abs((q - s.mass.walls[i].p0) @ s.mass.walls[i].n) < .06 for i in s.gables): return False
        for r in s.b.roofs:
            for o in r.faces:
                if o is f or o.poly.is_empty: continue
                if o.full.distance(Point(q)) < .03 and abs(o.z(*q) - P[2]) < .06: return False
        return True

    def slate_edge(s, f, F, Q):
        """The last course at the eave, slate by slate: real thickness, never quite straight."""
        g = s.b.g; r = g.rng; S = seg(Q); e = S[(abs(S[:, :, 1]).max(1) < .02)]
        for a, b in e:
            L = b[0] - a[0]
            if L < .4: continue
            n = int(round(L / .27)); x = a[0] + np.linspace(0, L, n + 1); lo = -.025 - r.uniform(0, .014, n); hz = .012 + r.uniform(0, .005, n); g0 = .0015; X = np.stack([x[:-1] + g0, x[1:] - g0], 1); z = lambda v, h: np.stack([X, np.broadcast_to(np.reshape(v, (-1, 1)), X.shape), np.broadcast_to(np.reshape(h, (-1, 1)), X.shape)], 2); uv = lambda v: np.stack([X, np.broadcast_to(np.reshape(v, (-1, 1)), X.shape)], 2)
            nn = unit(arr([0, -.05, 1])); g.quads(z(.24, .001 + 0 * hz), z(lo, hz), nn, nn, uv(.24), uv(lo), s.mat, s.tint, .4, F); g.quads(z(lo, hz), z(lo, hz - .011), (0, -1, 0), (0, -1, 0), uv(lo), uv(lo - .011), s.mat, arr([.75] * 3), .3, F)

    def ridges(s, metal):
        g = s.b.g; lod = s.b.lod; F = [f for f in s.faces if not f.poly.is_empty]; L = []
        for i, a in enumerate(F):
            for o in F[i + 1:]:
                q = a.poly.buffer(2e-4).intersection(o.poly.buffer(2e-4))
                for p in shapely.get_parts(q):
                    if p.is_empty or p.geom_type != 'Polygon': continue
                    x = arr(p.minimum_rotated_rectangle.exterior.coords) if p.minimum_rotated_rectangle.geom_type == 'Polygon' else None
                    if x is None: continue
                    e = [(x[k] + x[k + 1]) / 2 for k in range(4)]; k = 0 if np.linalg.norm(e[0] - e[2]) > np.linalg.norm(e[1] - e[3]) else 1; p0, p1 = e[k], e[k + 2]
                    if np.linalg.norm(p1 - p0) > .15: L.append((a, o, p0, p1))
        L += [(a, o, p0, p1) for a, o, p0, p1 in s.valleys]
        for k_, (a, o, p0, p1) in enumerate(L):
            P0, P1 = arr([*p0, (a.z(*p0) + o.z(*p0)) / 2]), arr([*p1, (a.z(*p1) + o.z(*p1)) / 2]); e = unit(P1 - P0); na, no = [unit(arr([-f.pl[0], -f.pl[1], 1])) for f in (a, o)]; da, do = np.cross(na, e), np.cross(no, e); m2 = (arr(p0) + arr(p1)) / 2
            tst = lambda f, d: f.full.distance(Point(m2 + unit(d[:2]) * .05)) if np.linalg.norm(d[:2]) > 1e-6 else 1
            if tst(a, da) > tst(a, -da): da = -da
            if tst(o, do) > tst(o, -do): do = -do
            up = unit(na + no); ridge = up @ (da + do) < 0; X = unit(do - da); fr = Frame(P0, X, np.cross(e, X)) if np.dot(np.cross(X, up), e) > 0 else Frame(P0, -X, np.cross(e, -X))
            to = lambda v: arr([v @ fr.A[0], v @ fr.A[1]]); w = .15 if ridge else .2
            if ridge and s.cap:
                pts = [da * w, da * w + na * .014, da * .035 + na * .014, da * .03 + up * .03, up * .062, do * .03 + up * .03, do * .035 + no * .014, do * w + no * .014, do * w] if lod == 0 else [da * w, da * w * .9 + up * .03, up * .05, do * w * .9 + up * .03, do * w]
            elif not ridge and s.valley: pts = [da * w, da * w + na * .006, up * .008, do * w + no * .006, do * w]
            else: continue
            up = up * .0012 * (k_ % 5); g.plate(ccw(arr([to(p + up) for p in pts])), 0, np.linalg.norm(P1 - P0), metal, F=fr, bevel=0, back=True, smooth=50, w=.45)   # rolls that meet at an apex sit a hair above each other

    def eaves(s, metal):
        """Boxed eaves, bargeboards or a hanging gutter along the free edges."""
        g, b, lod = s.b.g, s.b, s.b.lod
        if lod == 2 or s.eave in (None, 'none'): return
        so = s.soffit or b.sty['frame']; ov = s.overhang; hh = .16 if s.eave != 'thin' else .09; runs = []
        for f in s.faces:
            if f.poly.is_empty or ov < .03: continue
            F = f.frame(); d = unit(f.p1 - f.p0); out = arr([d[1], -d[0]])
            for R in polys(f.poly):
                for a, c in seg(R[0]):
                    if abs((a - f.p0) @ out) > .02 or abs((c - f.p0) @ out) > .02: continue
                    if s.free(f, F, ((arr([*((a + c) / 2), f.z(*((a + c) / 2))]) - F.o) @ F.A.T)[:2]): runs.append(([a, c], f))
        joined = True
        while joined:   # chain neighbouring eaves so that they mitre
            joined = False
            for i in range(len(runs)):
                for j in range(len(runs)):
                    if i != j and np.linalg.norm(runs[i][0][-1] - runs[j][0][0]) < 2e-3: runs[i] = (runs[i][0] + runs[j][0][1:], runs[i][1]); runs.pop(j); joined = True; break
                if joined: break
        for P, f in runs:
            closed = len(P) > 3 and np.linalg.norm(P[0] - P[-1]) < 2e-3; P = arr(P[:-1] if closed else P); z = f.z0 - s.t; rise = ov * f.tan
            if s.eave == 'open':
                g.sweep(P, [(-.03, -hh * .8), (-.004, -hh * .8), (-.004, .015), (-.03, .015)], so, z=z, closed=closed)
                for a, c in seg(P, closed) if lod == 0 else ():
                    L = np.linalg.norm(c - a); n = max(2, int(L / .6)); W = Frame.wall(a, c, z)
                    for u in (np.arange(n) + .5) * L / n: g.box(-.04, .04, -.13, -.005, -ov * 1.6 - .1, -.03, so, F=W.at(u, 0, 0).turn(-math.degrees(math.atan(f.tan)), 'x'), bevel=.004)
            else: g.sweep(P, [(-ov - .02, -hh), (-.004, -hh), (-.004, .015), (-.03, .015), (-ov - .02, rise - .005)], so, z=z, closed=closed, bevel=.004)
            if s.eave == 'gutter' or s.gutter: g.sweep(P, pf.gutter(.13, .14), b.sty['gutter'], z=z - .11, closed=closed)
        if s.eave != 'none' and not s.parapet and lod == 0:   # bargeboards on open gables
            for i in s.gables:
                w = s.mass.walls[i] if i < len(s.mass.walls) else None
                if w is None or not w.on or s.verge < .05: continue
                p0, p1 = w.xy(0, s.verge), w.xy(w.L, s.verge); e = s.overhang; T = arr(s.profile(p0 - w.d * (e - .01) - w.n * .03, p1 + w.d * (e - .01) - w.n * .03)) - [e, s.t]; F = w.F.at(0, 0, s.verge - .035)
                g.plate(np.concatenate([T[::-1], T - [0, .2]]), 0, .03, so, F=F, back=True, bevel=.004)


class Barrel:
    """Round-headed dormer roof."""
    kid = True; faces = (); join = False
    def __init__(s, b, m, p, d, inn, w, dp, z, ov, mat): s.__dict__.update({k: v for k, v in locals().items() if k != 's'}); s.mass = m; b.roofs.append(s); m.walls[0].top = [(0, z)] + [(w / 2 - w / 2 * math.cos(t), z + w / 2 * math.sin(t)) for t in np.linspace(0, math.pi, 11)[1:-1]] + [(w, z)]
    def build(s):
        P = arch(s.w + .2, 0, 'round', s.w / 2 + .08, [8, 4, 2][s.b.lod]); F = Frame((*(s.p - s.inn * s.ov), s.z), (*s.d, 0), (0, 0, 1)); Q = offset(P, -.05, closed=False); s.b.g.plate(np.concatenate([P, Q[::-1]]), -s.dp - s.ov, 0, s.mat, F=F, smooth=40)


# ------------------------------------------------------------------ making them
def make(b, mass, kind='hip', pitch=45, ring=None, gables=None, ridge=None, overhang=None, verge=None, z=None, up=None, parapet=0, **k):
    """kind: gable, hip, shed, flat, mansard, gambrel, cone, spire, dome. gables: sides ('N', 'S2') or edge numbers left upright. pitch: degrees or {side: degrees}."""
    R = ccw(tidy(arr(ring))) if ring is not None else mass.R; n = len(R); z = mass.top if z is None else z; lip = mass.lip if ring is None and overhang is None else 0; overhang = (lip - .015 if lip else .4) if overhang is None else overhang
    if lip: k.setdefault('eave', None)
    if kind == 'flat': return Flat(b, mass, z, parapet, **k)
    if kind in ('mansard', 'gambrel'): return mansard(b, mass, R, z, pitch=pitch if isinstance(pitch, (int, float)) and pitch != 45 else 12, overhang=overhang, **k)
    if kind in ('cone', 'spire', 'bell'): return Spire(b, mass, R, z, overhang=overhang, pitch=pitch, bell=k.pop('bell', kind == 'bell'), **k)
    if kind == 'dome': return Dome(b, mass, z, **k)
    idx = lambda q: q if isinstance(q, (int, np.integer)) else mass[q].i if ring is None else q
    _, N = seg_normals(R, True, 0); G = {idx(q) for q in gables} if gables is not None else set()
    if kind == 'gable' and gables is None:
        x0, y0, x1, y1 = bbox(R); ax = ridge or ('x' if x1 - x0 >= y1 - y0 else 'y'); G = {i for i in range(n) if abs(N[i][0 if ax == 'x' else 1]) > .8}
    if kind == 'shed': hi = idx(up) if up is not None else int(np.argmax(N[:, 1])); G = {i for i in range(n) if N[i] @ N[hi] > -.8}
    P = [None if i in G else pitch if not isinstance(pitch, dict) else next((v for q, v in pitch.items() if idx(q) == i), pitch.get('else', 45)) for i in range(n)]; main = next(p for p in P if p is not None); drop = 0 if lip else overhang * math.tan(rad(main)); vg = (-.03 if parapet else overhang if verge is None else verge)
    D = [vg if p is None else overhang if lip else drop / math.tan(rad(p)) for p in P]; R2 = shift_ring(R, D); ze = z - drop
    if kind == 'shed':
        i = next(i for i in range(n) if P[i] is not None); F = [Face(Polygon(R2), R2[i], R2[(i + 1) % n], ze, math.tan(rad(P[i])))]
    else:
        _, Q = skeleton.faces(R2, P); F = [Face(q, R2[i], R2[(i + 1) % n], ze, math.tan(rad(P[i]))) for i, q in Q]
        if len(Q) != sum(p is not None for p in P): b.warn(f"{mass.name}: roof found {len(Q)} of {sum(p is not None for p in P)} slopes; check the outline")
    r = Roof(b, mass, F, ze, overhang=overhang, verge=vg, gables=G, parapet=parapet, **k); r.ring = R; r.own = ring is None; r.kid = False
    return r


def settle(b):
    """Let roofs cut each other, then fit gable walls to them."""
    B = [r for r in b.roofs if getattr(r, 'faces', ()) and r.join]; big = 500; seen = set()
    solid = {id(r): r.mass.poly.buffer(.02, join_style='mitre') if r.own else Polygon(r.ring).buffer(.02, join_style='mitre') for r in B}
    for r in B:
        for f in r.faces:
            for q in B:
                if q is r: continue
                if (r.kid and q.kid): continue
                S = solid[id(q)]
                if not S.intersects(f.poly): continue
                for o in q.faces:
                    a, c, e = o.pl[0] - f.pl[0], o.pl[1] - f.pl[1], o.pl[2] - f.pl[2]; h = math.hypot(a, c); X = o.full.intersection(S)
                    if X.is_empty: continue
                    if h < 1e-6:
                        if e > .001: f.poly = f.poly.difference(X)
                        continue
                    nx, ny = a / h, c / h; p = arr([-e * nx / h, -e * ny / h]); t = arr([-ny, nx]); H = Polygon([p + t * big, p - t * big, p - t * big + arr([nx, ny]) * big, p + t * big + arr([nx, ny]) * big]); hit = f.poly.intersection(H).intersection(X)
                    if hit.area < 1e-5: continue
                    f.poly = f.poly.difference(H.intersection(X))
                    for g in shapely.get_parts(LineString([p + t * big, p - t * big]).intersection(f.full).intersection(o.full)):   # the valley between them, once
                        if g.geom_type != 'LineString' or g.length < .2: continue
                        c0, c1 = arr(g.coords[0]), arr(g.coords[-1]); key = tuple(sorted((tuple(np.round(c0, 2)), tuple(np.round(c1, 2)))))
                        if key not in seen: seen.add(key); r.valleys.append((f, o, c0, c1))
    for r in b.roofs:
        if not getattr(r, 'faces', ()): continue
        r.valleys = [v for v in r.valleys if max(q.z(*((v[2] + v[3]) / 2)) for q in B) < v[0].z(*((v[2] + v[3]) / 2)) + .05]
        for i in r.gables:
            if not r.own and i != 0: continue
            if i >= len(r.mass.walls): continue
            w = r.mass.walls[i]; T = r.profile(w.p0, w.p1); w.top = [(u, v + r.parapet - (r.t if not r.parapet else 0)) for u, v in T]
            if r.parapet: r.extra.append(lambda g, w=w, r=r: gable_coping(b, w, r))


def gable_coping(b, w, r):
    """Raised gable: coping stones up the rakes, kneelers at the foot, the wall's back face behind."""
    g, lod = b.g, b.lod; T = arr(w.top); m = r.cope or b.sty['trim']; t = r.wall_t; h = r.cope_h; pr = arr([(0, -t - .05), (h * .8, -t - .05), (h, -t / 2), (h * .8, .065), (.0, .065), (0, 0)]) if lod == 0 else arr([(0, -t - .05), (h, -t - .05), (h, .06), (0, .06)])
    g.sweep(T[::-1], pr, m, F=w.F, turn=5, w=.6); B = np.concatenate([T, (T - [0, r.parapet + .35])[::-1]])
    for R in polys(B): V, I = tri2d(R); g.add(np.c_[V, np.full(len(V), -t)], (0, 0, -1), V, I, w.mat, w.m.tint, .5, w.F)
    if r.kneeler:
        for sg, (u, v) in ((-1, T[0]), (1, T[-1])): q = .42; a, c = (u - .07, u + q) if sg < 0 else (u - q, u + .07); g.box(a, c, v - .38, v + h * 1.35, -t - .06, .08, m, F=w.F, bevel=.012, w=.55)
    ap = T[np.argmax(T[:, 1])]; F = Frame((*w.xy(ap[0], -t / 2), ap[1] + h), (*w.d, 0), (*(-w.n), 0))
    if r.apex: from . import parts; parts.finial(b, r.apex, F, m)
    elif r.apex is None and lod < 2: g.box(-.24, .24, -t / 2 - .07, t / 2 + .07, -.3, .07, m, F=F, bevel=.02, w=.6)


class Flat:
    """Deck behind a parapet."""
    kid = False; join = False; faces = ()
    def __init__(s, b, mass, z, parapet=.9, mat='roof_gravel', t=.32, cope=None, cope_h=.09, cope_out=.05, tint=None, inner=None, **_):
        s.b, s.mass, s.top_, s.par, s.mat, s.t, s.cope, s.ch, s.co, s.tint, s.inner = b, mass, z, parapet, mat, t, cope, cope_h, cope_out, tint, inner; s.zd = z - parapet; b.roofs.append(s)
    def z(s, x=0, y=0): return s.zd
    def top(s): return s.top_
    def build(s):
        g, m, lod = s.b.g, s.mass, s.b.lod; R = m.R; c = s.cope or s.b.sty['trim']
        if s.par <= .02: g.prism(R, s.zd - .05, s.zd, s.mat, sides=False, corner=0, bevel=0, tint=s.tint); return
        g.prism(offset(R, -s.t), s.zd - .05, s.zd, s.mat, sides=False, corner=0, bevel=0, tint=s.tint, w=.5); g.sweep(R, [(-s.t, 0), (-s.t, -s.par)], s.inner or s.b.sty['wall'], z=s.top_, closed=True, v0=20); o, h = s.co, s.ch
        g.sweep(R, [(0, 0), (o, 0), (o, h * .8), (-s.t / 2, h), (-s.t - o, h * .8), (-s.t - o, 0), (-s.t, 0)] if lod == 0 else [(0, 0), (o, 0), (o, h), (-s.t - o, h), (-s.t - o, 0)], c, z=s.top_, closed=True, w=.55)


class Curved:
    """Roof skin that follows a profile round the outline: mansards, spires, bell roofs."""
    kid = False; join = False
    def __init__(s, b, mass, R, prof, mat, cap=None, closed=True, smooth=25, turn=20, tint=None): s.b, s.mass, s.R, s.P, s.mat, s.closed, s.sm, s.turn, s.tint = b, mass, arr(R), arr(prof), mat or b.sty['roof'], closed, smooth, turn, tint; s.more = []; s.faces = []; s.kids = []; s.valleys = []; s.extra = []; s.gables = (); s.cap = cap; b.roofs.append(s)
    def z(s, x, y): d = Polygon(s.R).exterior.distance(Point(x, y)) if Polygon(s.R).contains(Point(x, y)) else 0; return float(np.interp(d, -s.P[:, 0], s.P[:, 1]))
    def top(s): return s.P[:, 1].max()
    def face(s, side): return Roof.face(s, side)
    dormers = Roof.dormers; overhang = 0
    def build(s):
        g, lod = s.b.g, s.b.lod; P = s.P if lod == 0 else s.P[np.unique(np.linspace(0, len(s.P) - 1, 4 if lod == 1 and len(s.P) > 3 else 2).astype(int))] if len(s.P) > 2 else s.P
        g.sweep(s.R, P, s.mat, closed=s.closed, bevel=0, smooth=s.sm, turn=s.turn, tint=s.tint, w=.42, caps=False)
        if s.cap and lod < 2:   # hip rolls
            M = offset(s.R, 1) - s.R
            for i in range(len(s.R)): g.tube([(*(s.R[i] + M[i] * a), z + .01) for a, z in P], .035, s.cap, n=6)
        for f in s.more: f(g, lod)


def mansard(b, mass, R, z, pitch=12, rise=3.5, run=1.2, shape='straight', overhang=.25, mat=None, top_mat=None, curb=True, deck=False, tint=None, **k):
    """Steep lower slope (straight, concave, convex or bell) to a curb, then a low hip or a flat deck."""
    E = offset(R, overhang); t = np.linspace(0, 1, 2 if shape == 'straight' else 9); a = {'straight': t, 'concave': 1 - (1 - t) ** 2, 'convex': t ** 2, 'bell': 1 - (1 - t) ** 3}[shape] * (run + overhang); low = Curved(b, mass, E, np.stack([-a, z - .02 + t * rise], 1), mat or b.sty['roof'], cap=b.sty['metal'], tint=tint); low.own = True; low.overhang = overhang
    for i in range(len(E)): p0, p1 = E[i], E[(i + 1) % len(E)]; I = offset(E, -(run + overhang)); low.faces.append(Face(Polygon([p0, p1, I[(i + 1) % len(E)], I[i]]), p0, p1, z, rise / (run + overhang)))
    I = offset(E, -(run + overhang)); zt = z + rise
    if curb: low.more.append(lambda g, lod: g.sweep(I, pf.bold(.26, .16) if lod == 0 else pf.flat(.24, .14), k.get('curb_mat') or b.sty['metal'], z=zt - .12, closed=True))
    if deck: low.more.append(lambda g, lod: g.prism(I, zt + .02, zt + .1, top_mat or 'lead', sides=False, corner=0, bevel=0)); low.up = None
    else:
        _, Q = skeleton.faces(I, [pitch] * len(I)); low.up = up = Roof(b, mass, [Face(q, I[i], I[(i + 1) % len(I)], zt + .1, math.tan(rad(pitch))) for i, q in Q], zt + .1, mat=top_mat or b.sty['metal'], eave=None, overhang=0, verge=0, join=False, rows=False); up.kid = False; up.own = True; up.ring = I
    return low


def Spire(b, mass, R, z, h=None, pitch=60, overhang=.3, mat=None, bell=False, flare=.0, tip=.0, cap=None, fin=None, tint=None, turn=None, **k):
    """Pyramid, cone or octagonal spire over the outline. bell or flare: the eaves kick outwards. h: height, else from pitch."""
    E = offset(R, overhang); P = Polygon(E); c = arr(P.centroid.coords[0]); a = P.exterior.distance(P.centroid); h = h or a * math.tan(rad(pitch)); t = np.linspace(0, 1, 11 if bell or flare else 2); run = a - tip
    prof = np.stack([-run * t, z + h * t], 1) if not (bell or flare) else np.stack([-run * (1 - (1 - t) ** (1 + (flare or .25) * 2)), z + h * t], 1)
    r = Curved(b, mass, E, prof, mat, cap=cap if cap is not None else (b.sty['metal'] if len(R) <= 8 else None), turn=turn or (50 if len(R) > 8 else 20), tint=tint); r.own = True; r.centre = c
    if fin: from . import parts; r.more.append(lambda g, lod: parts.finial(b, fin, Frame((*c, z + h - .05)), b.sty['metal']))
    return r


def Dome(b, mass, z, r=None, h=None, mat='copper_patina', ribs=0, base=0, lantern=None, n=None, c=None, tint=None, fin=None, **_):
    """Dome over the centre of the mass, optional ribs and drum."""
    c = arr(c) if c is not None else arr(mass.poly.centroid.coords[0]); r = r or mass.poly.exterior.distance(mass.poly.centroid); h = h or r
    class D:
        kid = False; join = False; faces = (); own = False
        def z(s, x, y): return z + base + h * math.sqrt(max(0, 1 - ((x - c[0]) ** 2 + (y - c[1]) ** 2) / r ** 2))
        def top(s): return z + base + h
        def build(s):
            g = b.g; t = np.linspace(0, math.pi / 2, [14, 7, 4][b.lod]); P = np.stack([r * np.cos(t), base + h * np.sin(t)], 1); P[-1, 0] = 0; F = Frame((*c, z)); g.lathe(np.concatenate([[(r, 0)], P]) if base else P, mat, F, seg_=n or [48, 20, 10][b.lod], bevel=0, smooth=40, tint=tint)
            if ribs and b.lod < 2:
                for i in range(ribs): a = TAU * i / ribs; g.tube([(math.cos(a) * p[0], math.sin(a) * p[0], p[1]) for p in P[::1 if b.lod == 0 else 2]], .06, mat, F=F, n=6)
            if fin: from . import parts; parts.finial(b, fin, F.at(0, 0, base + h - .05), b.sty['metal'])
    d = D(); b.roofs.append(d); return d
