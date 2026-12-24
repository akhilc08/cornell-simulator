"""Compact tile format, version 2. Everything is a stream of variable length integers (zigzag for signed), deflated. Lengths in centimetres.
Read by web/src/world/buildings/format.ts: keep the two in step.

tile      = version, count, building...
building  = bytes to skip, id type (0 way 1 relation), osm number, part, flags, x, y (cm from the tile's south-west corner), turn (1e-4 rad), z (cm NAVD88),
            mats: n, (material id, r, g, b 0..255 linear, weathering 0..100)...   order = roles, see ROLES
            styles: n, (n, ints...)...       window, door, cornice ... recipes, meaning by position, see build.ts
            blocks: n, block...
            elements: n, (type, n, ints...)...
block     = flags (1 flat), eave, ridge (cm above z), roof role,
            vertices n, (u, v, z)...   faces n, (role, slope along u, v x 10000, n triangles, vertex indices)...
            edges n, (ua, va, za, ub, vb, zb, inner ua, va, ub, vb, kind | nb << 2, face, overhang)...
            walls n, (ua, va, ub, vb, kind | nb << 2, role, n top, (s, z)..., ground a, ground b, block it stands on + 1)...
            steps n, (ua, va, ub, vb, low a, low b, high a, high b)..."""
import zlib, numpy as np, math
import mapbox_earcut as ec
ROLES = ["wall", "gable", "base", "trim", "sash", "roof", "roof2", "door", "accent", "chimney", "soffit", "metal", "deck", "stone", "flat", "rail"]
KIND = dict(eave=0, rake=1, top=2, flat=3); NB = {None: 0, "low": 1, "high": 2}

class W:
    def __init__(s): s.b = bytearray()
    def u(s, x):
        x = int(x); assert x >= 0, x
        while x > 127: s.b.append(x & 127 | 128); x >>= 7
        s.b.append(x)
    def s(s, x): x = int(x); s.u(x << 1 if x >= 0 else (-x << 1)-1)
    def cm(s, *q): [s.s(round(float(x)*100)) for x in q]
    def ints(s, q): s.u(len(q)); [s.s(x) for x in q]

def tri(poly):
    R = [np.array(r.coords[:-1]) for r in [poly.exterior, *poly.interiors]]; A = np.concatenate(R); t = ec.triangulate_float64(A, np.cumsum([len(r) for r in R]).astype("u4")).reshape(-1, 3); return A, t

def block(w, B, z0, roles):
    w.u((1 if B.flat else 0) | (2 if B.tag == 'open' else 0)); w.cm(B.eave-z0, B.ridge-z0); w.u(roles.get("roof", 5)); V = {}; L = []; F = []
    for k, (g, P) in enumerate(B.faces):
        try: A, t = tri(g)
        except Exception: continue
        ix = []
        for p in A:
            z = P[0]*p[0]+P[1]*p[1]+P[2]; q = (round(p[0]*100), round(p[1]*100)); c = [i for i in V.get(q, []) if abs(L[i][2]/L[i][3]-z) < .06]
            if c: L[c[0]][2] += z; L[c[0]][3] += 1; ix.append(c[0])
            else: V.setdefault(q, []).append(len(L)); ix.append(len(L)); L.append([q[0], q[1], z, 1])
        T = []
        for a, b, c in t:
            a, b, c = ix[a], ix[b], ix[c]
            if len({a, b, c}) < 3: continue
            ar = (L[b][0]-L[a][0])*(L[c][1]-L[a][1])-(L[c][0]-L[a][0])*(L[b][1]-L[a][1])
            if abs(ar) < 4: continue
            T += [a, b, c] if ar > 0 else [a, c, b]
        F.append((roles.get(("face", k), roles.get("roof", 5)), P, T))
    w.u(len(L)); [(w.s(u), w.s(v), w.cm(z/n-z0)) for u, v, z, n in L]; w.u(len(F))
    for r, P, T in F: w.u(r); w.s(round(P[0]*1e4)); w.s(round(P[1]*1e4)); w.u(len(T)//3); [w.u(i) for i in T]
    w.u(len(B.edges))
    for e in B.edges: ia, ib = e.data; w.cm(*e.a, e.za-z0, *e.b, e.zb-z0, *ia, *ib); w.u(KIND[e.kind] | NB[e.nb] << 2); w.u(e.face); w.cm(e.o)
    w.u(len(B.walls))
    for a in B.walls:
        w.cm(*a.a, *a.b); w.u(KIND[a.kind] | NB[a.nb] << 2); w.u(roles.get(("wall", a.i), 0)); w.u(len(a.top)); [w.cm(s, z-z0) for s, z in a.top]; w.cm(a.g[0]-z0, a.g[1]-z0); w.u(a.on+1 if a.on is not None else 0)
    w.u(len(B.steps or [])); [w.cm(*a, *b, *(z-z0 for z in q)) for a, b, *q in B.steps or []]

def building(b):
    """b: id, x, y (from tile corner), rot, z, mats [(id, rgb linear, weather)], styles, blocks, roles per block, elements [(type, ints)], flags"""
    w = W(); i = b["id"]; w.u(0 if i[0] == "w" else 1); n, _, p = i[1:].partition("."); w.u(int(n)); w.u(int(p or 0)); w.u(b.get("flags", 0)); w.cm(b["x"], b["y"]); w.s(round(b["rot"]*1e4)); w.cm(b["z"])
    w.u(len(b["mats"])); [(w.u(m), [w.u(min(255, max(0, round(c*255)))) for c in rgb], w.u(round(k*100))) for m, rgb, k in b["mats"]]; w.u(len(b["styles"])); [w.ints(s) for s in b["styles"]]; w.u(len(b["blocks"]))
    for B, r in zip(b["blocks"], b["roles"]): block(w, B, b["z"], r)
    w.u(len(b["elements"])); [(w.u(t), w.ints(q)) for t, q in b["elements"]]; h = W(); h.u(len(w.b)); return bytes(h.b+w.b)

def tile(recs): h = W(); h.u(2); h.u(len(recs)); return zlib.compress(bytes(h.b)+b"".join(recs), 9)
