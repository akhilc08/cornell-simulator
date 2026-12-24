"""The things a facade is made of, as numbers for web/src/world/buildings/build.ts (same type numbers, same order). Metres here, centimetres there."""
import math, numpy as np
from write import ROLES
RO = {n: i for i, n in enumerate(ROLES)}
T = dict(window=1, door=2, shop=3, louvre=5, bands=9, band=10, panel=11, bay=12, balcony=13, escape=14, awning=15, sign=16, downpipe=17, aircon=19, chimney=20, dormer=21, plant=22, vent=23, fit=24, porch=30, stoop=31)
def hexlin(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]; return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c)
def lin(c): return hexlin(c) if isinstance(c, str) else tuple(c)
C = lambda x: int(round(float(x)*100))
MM = lambda x: int(round(float(x)*1000))

class Dress:
    def __init__(s, m, B, rng):
        s.m, s.B, s.rng, s.z = m, B, rng, m["origin"][2]; s.walls = [w for b in B for w in b.walls]; s.el = []; s.mats = [(41, (.8, .8, .78), .3)]*len(ROLES); s.styles = [[0]*11]; s.key = {}; s.roles = [dict() for _ in B]; s.kind = "?"
        for i, w in enumerate(s.walls): w.gi = i
        s.look()
    # materials
    def mat(s, role, name, col=(1, 1, 1), w=.3): s.mats[RO[role]] = (MAT[name]["id"], tint(name, lin(col)) if MAT[name]["tint"] and isinstance(col, str) else lin(col), w)
    def paint(s, role, name, albedo, w=.3):
        """material tinted so that it comes out with this albedo (linear rgb)"""
        a = MAT[name]["albedo"]; s.mats[RO[role]] = (MAT[name]["id"], tuple(float(np.clip(c/k, 0, 1)) for c, k in zip(lin(albedo), a)), w)
    def look(s, corner=0, frieze=0, fascia=.18, gutter=0, edge=0, parapet=0, base=0, coping="metal", boxed=0, table=0, flags=0): s.styles[0] = [C(corner), C(frieze), C(fascia), gutter, edge, C(parapet), C(base-s.z) if base else 0, RO[coping], boxed, table, flags]; s.basez = base
    def st(s, *v):
        v = tuple(int(x) for x in v)
        if v not in s.key: s.key[v] = len(s.styles); s.styles.append(list(v))
        return s.key[v]
    def add(s, t, *v): s.el.append((T[t], [int(x) for x in v]))
    # openings
    def fits(s, w, a, b, z0, z1, m=.1, drop=.3, head=None):
        if a < m or b > w.L-m or z1 > min(w.ztop(a), w.ztop(b))-drop or not w.clear(a, b, z0, z1): return False
        return not any(a < q[1]+m and b > q[0]-m and z0 < q[3]+m and z1 > q[2]-m for q in w.op)
    def window(s, w, st, c, z, W, H, m=.12, drop=.3):
        """c middle, z sill"""
        if not s.fits(w, c-W/2, c+W/2, z, z+H, m, drop): return False
        w.op.append((c-W/2, c+W/2, z, z+H, "w")); s.add("window", w.gi, st, C(c-W/2), C(z-s.z), C(W), C(H)); return True
    def door(s, w, st, c, z, W, H, m=.12, drop=.2, force=False):
        if not force and not s.fits(w, c-W/2, c+W/2, z+.15, z+H, m, drop): return False
        w.op.append((c-W/2, c+W/2, z, z+H, "d")); s.add("door", w.gi, st, C(c-W/2), C(z-s.z), C(W), C(H)); return True
    def bays(s, L, n, m=0.): return [m+(L-2*m)*(i+.5)/n for i in range(n)]
    def out(s): return dict(mats=s.mats, styles=s.styles, blocks=s.B, roles=s.roles, elements=s.el, kind=s.kind)

import json, os
MAT = {q["name"]: q for q in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../art/materials.json")))["materials"]}
def tint(name, c): a = MAT[name]["albedo"]; return tuple(min(1., x/k) for x, k in zip(c, a))

# window recipes: kind, lights up, lights down, depth, frame, bar, casing, projection (mm), head, sill, shutters, shape, lit %, blinds %, group, mullion, transom %
def sash(ux=1, uy=1, lx=1, ly=1, depth=45, frame=45, bar=20, cas=110, proj=22, head=1, sill=1, shut=0, shape=0, lit=34, blind=45, group=1, mul=110): return (0, ux, uy, lx, ly, depth, frame, bar, cas, proj, head, sill, shut, shape, lit, blind, group, mul, 0)
def grid(nx=1, ny=1, depth=90, frame=50, bar=40, cas=0, proj=0, head=0, sill=2, shut=0, shape=0, lit=40, blind=30, group=1, mul=60, tr=0, kind=1, lx=1, ly=1): return (kind, nx, ny, lx, ly, depth, frame, bar, cas, proj, head, sill, shut, shape, lit, blind, group, mul, tr)
# door recipes: kind (0 panels 1 half glass 2 glass 3 flush 4 sectional garage 5 carriage garage), leaves, transom, sidelight (cm), casing, depth (mm), surround, hood, lit %
def dr(kind=1, leaves=1, tr=0, side=0, cas=115, depth=60, sur=0, hood=0, lit=40): return (kind, leaves, tr, side, cas, depth, sur, hood, lit)
