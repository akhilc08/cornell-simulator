"""Footprint + survey points -> a building model: parts (rectangles with a concave roof), their upper envelope as a clean planar partition,
dormers, chimneys, roof units and porches. Everything in the building's own axes (u, v), z absolute (NAVD88)."""
import math, numpy as np
from shapely.geometry import Polygon, box, Point, LineString, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import set_precision, contains_xy
from shapely.affinity import affine_transform
import prim
from prim import NAMES

def main_dir(ring):
    p = np.asarray(ring); d = np.roll(p, -1, 0) - p; L = np.hypot(d[:, 0], d[:, 1]); a = np.arctan2(d[:, 1], d[:, 0]); w = L ** 1.5
    t = math.atan2((w * np.sin(4 * a)).sum(), (w * np.cos(4 * a)).sum()) / 4; dev = np.abs((a - t + math.pi / 4) % (math.pi / 2) - math.pi / 4)
    k = dev < math.radians(9)
    if k.any(): t += float((w[k] * (((a[k] - t + math.pi / 4) % (math.pi / 2)) - math.pi / 4)).sum() / w[k].sum())
    return t, float(L[dev < math.radians(6)].sum() / L.sum())
def frame(poly, th=None):
    c = poly.centroid; t, reg = main_dir(poly.exterior.coords[:-1]); t = t if th is None else th
    r = poly.minimum_rotated_rectangle.exterior.coords; C, S = math.cos(t), math.sin(t)
    # u is the long axis
    q = affine_transform(poly, [C, S, -S, C, -c.x*C-c.y*S, c.x*S-c.y*C]); b = q.bounds
    if b[3]-b[1] > b[2]-b[0]: t += math.pi/2; C, S = math.cos(t), math.sin(t); q = affine_transform(poly, [C, S, -S, C, -c.x*C-c.y*S, c.x*S-c.y*C])
    return (c.x, c.y, t), q, reg
def to_local(X, f): x, y = X[:, 0]-f[0], X[:, 1]-f[1]; C, S = math.cos(f[2]), math.sin(f[2]); return C*x+S*y, -S*x+C*y
def to_world(P, f): P = np.asarray(P, float); C, S = math.cos(f[2]), math.sin(f[2]); return np.stack([f[0]+C*P[..., 0]-S*P[..., 1], f[1]+S*P[..., 0]+C*P[..., 1]], -1)
def polys(g):
    if g.is_empty: return []
    if g.geom_type == "Polygon": return [g]
    return [q for p in getattr(g, "geoms", []) for q in polys(p)]

class Part:
    def __init__(s, r, t, P, k, L, n): s.r, s.t, s.P, s.k, s.L, s.n = tuple(r), int(t), np.array(P[:k]), int(k), float(L), int(n); s.dom = tuple(r); s.nodata = False
    def z(s, u, v): u, v = np.atleast_1d(np.asarray(u, float)), np.atleast_1d(np.asarray(v, float)); return prim.evalp(s.P, s.k, u, v)
    def ridge_axis(s):
        """0 = ridge along u, 1 = along v, None = no ridge"""
        if s.t in (2, 6): return 0 if abs(s.P[0, 1]) > abs(s.P[0, 0]) else 1
        if s.t == 4: su = np.ptp(np.sign(s.P[:, 0])); return 0 if su < 2 else 1
        if s.t in (3, 5): return 0 if s.r[1]-s.r[0] >= s.r[3]-s.r[2] else 1
        return None

def split(F, U, V, Z, rect, wt, lines, depth, step, out, big):
    C = F.intersection(box(rect[0], rect[2], rect[1], rect[3]))
    if C.area < 1.5: return
    b = C.bounds; r = (b[0], b[2], b[1], b[3]); k = (U >= r[0]) & (U <= r[1]) & (V >= r[2]) & (V <= r[3]); u, v, z = U[k], V[k], Z[k]; n = len(z); A = (r[1]-r[0])*(r[3]-r[2]); fill = C.area/max(A, .1)
    def pen(f): return 30*max(0, .97-f)
    if n < 6:
        p = Part(r, 0, np.array([[0, 0, np.median(z) if n else np.nan]]), 1, .09, n); p.nodata = n < 3; out.append(p); return
    j = np.random.default_rng(3).permutation(n)[:1200] if n > 1200 else np.arange(n); w = wt*n/len(j)
    t, P, kk, L, s = prim.fit(u[j], v[j], z[j], *r, 160, True, w); s += pen(fill); best = (s - 7, None)
    if depth > 0 and not (L < .004 and fill > .95) and min(r[1]-r[0], r[3]-r[2]) > 1.8 or (depth > 0 and max(r[1]-r[0], r[3]-r[2]) > 3.6 and L > .004):
        js = np.random.default_rng(4).permutation(n)[:260] if n > 260 else np.arange(n); us, vs, zs = u[js], v[js], z[js]; ws = wt*n/len(js)
        for ax in (0, 1):
            lo, hi = r[2*ax], r[2*ax+1]; q = us if ax == 0 else vs
            cand = [(x, 0) for x in lines[ax] if lo+.9 < x < hi-.9] + [(x, 5) for x in np.arange(lo+1.5, hi-1.4, step) if not any(abs(x-y) < .35 for y in lines[ax])]
            for x, extra in cand:
                m = q < x; tot = 6 + extra
                for side in (m, ~m):
                    ra = list(r)
                    if side is m: ra[2*ax+1] = x
                    else: ra[2*ax] = x
                    if extra == 0 or fill < .97:
                        D = C.intersection(box(ra[0], ra[2], ra[1], ra[3]))
                        if D.is_empty: continue
                        bb = D.bounds; ra = [bb[0], bb[2], bb[1], bb[3]]; tot += pen(D.area/max((ra[1]-ra[0])*(ra[3]-ra[2]), .1))
                    if side.sum() < 5: tot += 3; continue
                    tot += prim.fit(us[side], vs[side], zs[side], *ra, 26, False, ws)[4]
                    if tot > best[0]: break
                if tot < best[0]: best = (tot, (ax, x))
    if best[1]:
        ax, x = best[1]; ra, rb = list(r), list(r); ra[2*ax+1] = x; rb[2*ax] = x
        split(F, U, V, Z, ra, wt, lines, depth-1, step, out, big); split(F, U, V, Z, rb, wt, lines, depth-1, step, out, big); return
    p = Part(r, t, P, kk, L, n)
    if t == 2:
        ax = 1 if p.ridge_axis() == 0 else 0; W = v if ax else u; q, ok = prim.refine_gable(W, z, p.P, ax, (r[2*ax]+r[2*ax+1])/2)
        if ok:
            old = np.minimum((z-prim.evalp(p.P, 2, u, v))**2, .09).mean(); new = np.minimum((z-prim.evalp(q, 2, u, v))**2, .09).mean()
            if new < old*1.05+.0004: p.P = q; p.L = float(new)
    out.append(p)

def merge(F, U, V, Z, parts, wt):
    """undo splits that a single roof explains as well"""
    ch = True
    while ch:
        ch = False
        for i in range(len(parts)):
            for j in range(i+1, len(parts)):
                a, b = parts[i], parts[j]
                for ax in (0, 1):
                    o = 1-ax
                    if abs(a.r[2*o]-b.r[2*o]) > .5 or abs(a.r[2*o+1]-b.r[2*o+1]) > .5 or min(abs(a.r[2*ax+1]-b.r[2*ax]), abs(b.r[2*ax+1]-a.r[2*ax])) > .2: continue
                    r = (min(a.r[0], b.r[0]), max(a.r[1], b.r[1]), min(a.r[2], b.r[2]), max(a.r[3], b.r[3])); k = (U >= r[0]) & (U <= r[1]) & (V >= r[2]) & (V <= r[3])
                    if k.sum() < 8: continue
                    def sc(p): return p.n*wt*math.log((p.L+.002)/.002)+7*prim.PEN[p.t]
                    t, P, kk, L, s = prim.fit(U[k], V[k], Z[k], *r, 160, True, wt)
                    if s < sc(a)+sc(b)+4:
                        parts[i] = Part(r, t, P, kk, L, int(k.sum())); parts.pop(j); ch = True; break
                if ch: break
            if ch: break
    return parts

def pair_sheds(parts):
    """two slopes leaning on each other along a shared line are one gable"""
    ch = True
    while ch:
        ch = False
        for i in range(len(parts)):
            for j in range(len(parts)):
                a, b = parts[i], parts[j]
                if i == j or a.t != 1 or b.t != 1: continue
                ax = 1 if abs(a.P[0, 1]) > abs(a.P[0, 0]) else 0; o = 1-ax                      # a below b along ax, both rising to the shared line
                if abs(a.r[2*ax+1]-b.r[2*ax]) > .2 or a.P[0, ax] < .1 or b.P[0, ax] > -.1 or abs(b.P[0, o]) > 1e-6: continue
                la, lb = a.r[2*o+1]-a.r[2*o], b.r[2*o+1]-b.r[2*o]; ov = min(a.r[2*o+1], b.r[2*o+1])-max(a.r[2*o], b.r[2*o])
                if ov < .72*max(la, lb): continue
                x = a.r[2*ax+1]; za, zb = a.P[0, ax]*x+a.P[0, 2], b.P[0, ax]*x+b.P[0, 2]
                if abs(za-zb) > .7 or abs(a.P[0, ax]+b.P[0, ax]) > .45*max(abs(a.P[0, ax]), abs(b.P[0, ax])): continue
                r = (min(a.r[0], b.r[0]), max(a.r[1], b.r[1]), min(a.r[2], b.r[2]), max(a.r[3], b.r[3])); P = np.stack([a.P[0], b.P[0]]); g1, g2 = P[0, ax], -P[1, ax]; xr = (P[1, 2]-P[0, 2])/(g1+g2)
                if abs(g1-g2) < .1*max(g1, g2)+.03:
                    zr = g1*xr+P[0, 2]; g = (g1*a.n+g2*b.n)/(a.n+b.n); mid = (r[2*ax]+r[2*ax+1])/2; xr = mid if abs(xr-mid) < .35 else xr; P[0, ax] = g; P[1, ax] = -g; P[0, 2] = zr-g*xr; P[1, 2] = zr+g*xr
                q = Part(r, 2, P, 2, (a.L*a.n+b.L*b.n)/(a.n+b.n), a.n+b.n); parts[i] = q; parts.pop(j); ch = True; break
            if ch: break
    return parts

def snap_levels(parts):
    """eaves, flats and ridges that nearly agree are made to agree"""
    fl = [p for p in parts if p.t == 0 and not p.nodata]
    fl.sort(key=lambda p: p.P[0, 2]); g = []
    for p in fl:
        if g and p.P[0, 2]-g[-1][-1].P[0, 2] < .22: g[-1].append(p)
        else: g.append([p])
    for q in g:
        z = sum(p.P[0, 2]*p.n for p in q)/max(1, sum(p.n for p in q))
        for p in q: p.P[0, 2] = z

def extend(parts, U=None, V=None, Z=None):
    """a gable that runs into a neighbour's slope carries on until it meets that slope"""
    for b in parts:
        ax = b.ridge_axis()
        if ax is None or b.t not in (2, 4, 6): continue
        o = 1-ax; mid = (b.r[2*o]+b.r[2*o+1])/2; dom = list(b.r)
        for end in (0, 1):
            x = b.r[2*ax+end]; uv = [0, 0]; uv[ax] = x-(.05 if end else -.05); uv[o] = mid; zr = float(b.z(*uv)[0])
            if b.t == 4:                                  # hipped at this end: not a junction
                inn = list(uv); inn[ax] += -1.5 if end else 1.5
                if float(b.z(*inn)[0])-zr > .5: continue
            for a in parts:
                if a is b or a.t in (0, 1) and abs(a.P[0, ax]) < .12: continue
                if abs(a.r[2*ax+(0 if end else 1)]-x) > .4: continue
                ov = min(a.r[2*o+1], b.r[2*o+1])-max(a.r[2*o], b.r[2*o])
                if ov < .55*(b.r[2*o+1]-b.r[2*o]): continue
                lim = (a.r[2*ax]+a.r[2*ax+1])/2; q = [0, 0]; q[o] = mid; s = np.linspace(x, lim, 24); h = [float(a.z(*( (t, mid) if ax == 0 else (mid, t) ))[0]) for t in s]
                if h[0] > zr-.25 or h[-1] < h[0]+.3: continue
                m = next((t for t, z in zip(s, h) if z >= zr), lim); m += (.3 if end else -.3)
                if U is not None:                          # only where the survey agrees
                    X, Y = (U, V) if ax == 0 else (V, U); lo, hi = min(x, m), max(x, m); k = (X > lo) & (X < hi) & (Y > b.r[2*o]) & (Y < b.r[2*o+1]); za, zb = a.z(U[k], V[k]), b.z(U[k], V[k]); q = zb > za+.15
                    if q.sum() >= 3:
                        t2 = prim.TAU**2; la, lb = np.minimum((Z[k][q]-za[q])**2, t2).mean(), np.minimum((Z[k][q]-zb[q])**2, t2).mean()
                        if lb > la*.9: continue
                    elif h[-1] < zr: continue
                if end: dom[2*ax+1] = max(dom[2*ax+1], m)
                else: dom[2*ax] = min(dom[2*ax], m)
        b.dom = tuple(dom)

def half(poly, a, b, c):
    """part of a polygon where a u + b v + c > 0"""
    if poly.is_empty: return poly
    n = math.hypot(a, b)
    if n < 1e-9: return poly if c > 0 else Polygon()
    R = 400.0; nx, ny = a/n, b/n; d = -c/n; px, py = nx*d, ny*d; t = (-ny, nx)
    H = Polygon([(px+t[0]*R, py+t[1]*R), (px-t[0]*R, py-t[1]*R), (px-t[0]*R+nx*R, py-t[1]*R+ny*R), (px+t[0]*R+nx*R, py+t[1]*R+ny*R)]); return poly.intersection(H)

def envelope(F, parts):
    """upper envelope of all parts as non-overlapping faces [(polygon, plane, part index)]"""
    L = []
    for i, p in enumerate(parts):
        if p.nodata: continue
        D = F.intersection(p.poly if getattr(p, "poly", None) is not None else box(p.dom[0], p.dom[2], p.dom[1], p.dom[3]))
        for k in range(p.k):
            q = D
            for m in range(p.k):
                if m == k: continue
                d = p.P[m]-p.P[k]
                if abs(d).max() < 1e-9:
                    if m < k: q = Polygon()
                    continue
                q = half(q, *d)
            if q.area > .02: L.append([q, p.P[k], i])
    out = []
    for a in range(len(L)):
        q = L[a][0]
        for b in range(len(L)):
            if L[b][2] == L[a][2] or q.is_empty: continue
            pa, pb = parts[L[a][2]], parts[L[b][2]]
            if min(pa.dom[1], pb.dom[1])-max(pa.dom[0], pb.dom[0]) < .02 or min(pa.dom[3], pb.dom[3])-max(pa.dom[2], pb.dom[2]) < .02: continue
            d = L[b][1]-L[a][1]; h = half(q.intersection(L[b][0]), d[0], d[1], d[2]+(0 if b > a else 1e-4))
            if h.area > 1e-4: q = q.difference(h)
        for g in polys(q):
            if g.area > .02: out.append([g, L[a][1], L[a][2]])
    return out

class Graph:
    """noded planar partition: cells with a face id, and edges knowing the face on either side"""
    def __init__(s, F, faces, grid=.01, sliver=.35):
        s.F = F; s.faces = [f[1] for f in faces]; s.part = [f[2] for f in faces]; s.span = []
        for g, P, _ in faces: c = np.array(g.exterior.coords); h = c@np.asarray(P[:2])+P[2]; s.span.append((float(h.min()), float(h.max())))
        G = [set_precision(f[0], grid) for f in faces]; H = [f[0].buffer(.012) for f in faces]; B = F.buffer(.02); L = [g.boundary for g in G if not g.is_empty]+[set_precision(F, grid).boundary]
        cells = [c for c in polygonize(unary_union(L)) if c.area > 1e-4]; cid = []; keep = []
        for c in cells:
            q = c.representative_point()
            if not B.contains(q): continue
            best = None
            for i, g in enumerate(H):
                if g.is_empty or not g.contains(q): continue
                z = s.faces[i][0]*q.x+s.faces[i][1]*q.y+s.faces[i][2]
                if best is None or z > best[0]: best = (z, i)
            keep.append(c); cid.append(best[1] if best else -1)
        s.cells, s.cid = keep, cid; s.link(); s.heal(sliver)
    def link(s):
        s.E = {}
        for i, c in enumerate(s.cells):
            for r in [c.exterior, *c.interiors]:
                p = [(round(x, 4), round(y, 4)) for x, y in r.coords]
                ccw = r.is_ccw == (r is c.exterior or r.equals(c.exterior))
                if not ccw: p = p[::-1]
                for a, b in zip(p, p[1:]):
                    if a == b: continue
                    k = (a, b) if a < b else (b, a); s.E.setdefault(k, [None, None])[0 if k == (a, b) else 1] = i      # [0]: cell on the left of k
    def heal(s, sliver):
        """cells nobody claims, and splinters, join the neighbour they share most wall with"""
        for _ in range(4):
            A = {}
            for c, f in zip(s.cells, s.cid): A[f] = A.get(f, 0)+c.area
            nb = {}
            for (a, b), (l, r) in s.E.items():
                if l is None or r is None or s.cid[l] == s.cid[r]: continue
                d = math.dist(a, b); nb.setdefault(l, {}).setdefault(s.cid[r], [0])[0] += d; nb.setdefault(r, {}).setdefault(s.cid[l], [0])[0] += d
            ch = 0
            for i, c in enumerate(s.cells):
                f = s.cid[i]
                if f >= 0 and A[f] > sliver and not (c.area < 6 and c.buffer(-.2, join_style=2).is_empty): continue
                o = []; e = np.array(c.exterior.coords)
                for g, v in nb.get(i, {}).items():
                    if g < 0 or A[g] <= sliver: continue
                    h = e@np.asarray(s.faces[g][:2])+s.faces[g][2]; over = max(0., h.max()-s.span[g][1])+max(0., s.span[g][0]-h.min()); o.append((v[0]/(1+6*over*over), g))      # a steep neighbour carried on would shoot into the sky
                if o: s.cid[i] = max(o)[1]; ch += 1
            if not ch: break
        s.cells, s.cid = map(list, zip(*[(c, f) for c, f in zip(s.cells, s.cid) if f >= 0])) if any(f >= 0 for f in s.cid) else ([], []); s.link()
    def merged(s):
        """[(polygon, plane, part)] with one entry per connected face"""
        out = []
        for f in sorted(set(s.cid)):
            for g in polys(unary_union([c for c, k in zip(s.cells, s.cid) if k == f])): out.append((g, s.faces[f], s.part[f]))
        return out

def height(faces, u, v):
    z = np.full(len(u), np.nan)
    for g, P, _ in faces:
        k = contains_xy(g, u, v); z[k] = P[0]*u[k]+P[1]*v[k]+P[2]
    return z

def clusters(u, v, k, cell=.6):
    from scipy import ndimage as ndi
    if k.sum() == 0: return []
    i = ((u-u.min())/cell).astype(int); j = ((v-v.min())/cell).astype(int); m = np.zeros((i.max()+3, j.max()+3), bool); m[i[k]+1, j[k]+1] = True; L, n = ndi.label(m, np.ones((3, 3))); lab = np.where(k, L[i+1, j+1], 0); return [np.flatnonzero(lab == a) for a in range(1, n+1)]
