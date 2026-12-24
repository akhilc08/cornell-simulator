"""Bridges from OSM axes and lidar profiles -> gen/bridges/{bridges.glb,bridges.json}. Local frame: s along, t left, z up (NAVD88)."""
import json, os, sys, struct, math, numpy as np
H = os.path.expanduser("~"); ROOT = f"{H}/far-above"; sys.path.insert(0, f"{ROOT}/geo/props"); sys.path.insert(0, f"{ROOT}/geo")
from bridge_lidar import B
OUT = f"{ROOT}/web/public/gen/bridges"; os.makedirs(OUT, exist_ok=True)
MAT = {m["name"]: m for m in json.load(open(f"{ROOT}/art/materials.json"))["materials"]}
GREEN = (.05, .27, .19); GALV = (.42, .45, .45); V = lambda *a: np.array(a, float)
class Mesh:
    def __init__(s): s.P, s.N, s.U, s.C, s.M, s.I = [], [], [], [], [], []
    def quad(s, a, b, c, d, mat, col=(1, 1, 1), w=(.3, .3), uv=None, n=None):
        a, b, c, d = map(np.asarray, (a, b, c, d)); m = np.cross(c-a, d-b); l = np.linalg.norm(m)
        if l < 1e-9: return
        nn = [m/l]*4 if n is None else n; k = len(s.P); u, v = np.linalg.norm(b-a), np.linalg.norm(d-a)
        s.P += [a, b, c, d]; s.N += nn; s.U += uv or [(0, 0), (u, 0), (u, v), (0, v)]; s.C += [(*col, w[0]), (*col, w[0]), (*col, w[1]), (*col, w[1])]; s.M += [MAT[mat]["id"] if mat else 0]*4; s.I += [k, k+1, k+2, k, k+2, k+3]
    def beam(s, p, q, w, h, mat="paint_smooth", col=(1, 1, 1), caps=True, up=(0, 0, 1)):
        p, q = np.asarray(p, float), np.asarray(q, float); d = q-p; L = np.linalg.norm(d)
        if L < 1e-6: return
        d /= L; r = np.cross(d, up); r = V(0, 1, 0) if np.linalg.norm(r) < .05 else r/np.linalg.norm(r); u = np.cross(r, d); r, u = r*w/2, u*h/2
        for a, b in ((r-u, r+u), (r+u, -r+u), (-r+u, -r-u), (-r-u, r-u)): s.quad(p+a, q+a, q+b, p+b, mat, col) if False else s.quad(q+a, p+a, p+b, q+b, mat, col)
        if caps: s.quad(p+r-u, p-r-u, p-r+u, p+r+u, mat, col); s.quad(q-r-u, q+r-u, q+r+u, q-r+u, mat, col)
    def tube(s, pts, r, mat="paint_smooth", col=(1, 1, 1), n=8):
        pts = [np.asarray(p, float) for p in pts]; R = []
        for i, p in enumerate(pts):
            d = pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]; d /= np.linalg.norm(d); a = np.cross(d, (0, 0, 1)); a = V(0, 1, 0) if np.linalg.norm(a) < .05 else a/np.linalg.norm(a); b = np.cross(a, d)
            R.append([a*math.cos(t)+b*math.sin(t) for t in np.linspace(0, 2*math.pi, n, endpoint=False)])
        for i in range(len(pts)-1):
            for j in range(n): k = (j+1) % n; s.quad(pts[i+1]+R[i+1][j]*r, pts[i]+R[i][j]*r, pts[i]+R[i][k]*r, pts[i+1]+R[i+1][k]*r, mat, col, n=[R[i+1][j], R[i][j], R[i][k], R[i+1][k]])
    def ibeam(s, p, q, w, h, mat="paint_smooth", col=(1, 1, 1)):
        z = V(0, 0, h/2-.02); s.beam(p, q, .025, h, mat, col); s.beam(p+z, q+z, w, .04, mat, col); s.beam(p-z, q-z, w, .04, mat, col)
def profile(P, L, z0, z1):
    S, Z = [], []
    for s in np.arange(1, L, 2.5):
        q = P[(abs(P[:, 0]-s) < 1.6)&(abs(P[:, 2]-(z0+(z1-z0)*s/L)) < 1.3), 2]
        if len(q) > 6: h, e = np.histogram(q, np.arange(q.min()-.1, q.max()+.2, .12)); i = h.argmax(); S.append(s); Z.append(q[(q >= e[i]-.06)&(q <= e[i+1]+.06)].mean())
    c = np.polyfit(S, Z, 3); r = np.polyval(c, S)-Z; k = abs(r) < .3; return np.polyfit(np.array(S)[k], np.array(Z)[k], 3)
def slab(m, z, s0, s1, t0, t1, th, top, fascia="concrete_smooth", col=(1, 1, 1)):
    S = np.linspace(s0, s1, max(2, int((s1-s0)/1.5)+1))
    for a, b in zip(S, S[1:]):
        A, C = z(a), z(b); m.quad((a, t0, A), (b, t0, C), (b, t1, C), (a, t1, A), top, uv=[(a, t0), (b, t0), (b, t1), (a, t1)])
        m.quad((a, t1, A-th), (b, t1, C-th), (b, t0, C-th), (a, t0, A-th), fascia, col)
        m.quad((a, t0, A-th), (b, t0, C-th), (b, t0, C), (a, t0, A), fascia, col, (.6, .4)); m.quad((b, t1, C-th), (a, t1, A-th), (a, t1, A), (b, t1, C), fascia, col, (.6, .4))
def rail(m, z, s0, s1, t, out, h=1.1, pitch=.14, col=GREEN, curved=False, post=2.6, wire=None, mat="paint_smooth"):
    f = (lambda k: .22*math.sin(k*math.pi*.9)) if curved else (lambda k: 0.); K = (0, .35, .7, 1) if curved else (0, 1); pt = lambda s, k: V(s, t+out*f(k), z(s)+.06+k*(h-.06))
    S = np.linspace(s0, s1, max(2, int((s1-s0)/2)+1))
    for k, r in ((1, .035), (0, .022)): m.tube([pt(s, k) for s in S], r, mat, col, 6)
    for s in np.linspace(s0, s1, max(2, int(round((s1-s0)/post))+1)):
        for a, b in zip(K, K[1:]): m.beam(pt(s, a), pt(s, b), .06, .09, mat, col, up=(1, 0, 0))
    if wire is not None:
        for a, b in zip(S, S[1:]): wire.quad(pt(a, 0), pt(b, 0), pt(b, 1), pt(a, 1), None, uv=[(a, 0), (b, 0), (b, h), (a, h)])
    else:
        for s in np.arange(s0+pitch, s1, pitch):
            for a, b in zip(K, K[1:]): m.beam(pt(s, a), pt(s, b), .02, .02, mat, col, False, (1, 0, 0))
def road(m, z, s0, s1, t0, t1, th, walk=1.8, lift=.15):
    slab(m, z, s0, s1, t0+walk, t1-walk, th, "asphalt_road"); zz = lambda s: z(s)+lift
    for a, b in ((t0, t0+walk), (t1-walk, t1)): slab(m, zz, s0, s1, a, b, th+lift, "concrete_walk", "concrete_precast")
def truss(m, z, s0, s1, t, depth, panels, w=.3, col=GALV):
    S = np.linspace(s0, s1, panels+1); top = [V(s, t, z(s)-.25) for s in S]; bot = [p-(0, 0, depth) for p in top]
    for i in range(panels):
        m.ibeam(top[i], top[i+1], w, w, col=col); m.ibeam(bot[i], bot[i+1], w, w, col=col); m.beam(top[i], bot[i], w*.6, w*.6, col=col)
        m.beam(*((bot[i], top[i+1]) if i >= panels/2 else (top[i], bot[i+1])), w*.55, w*.55, col=col)
    m.beam(top[-1], bot[-1], w*.6, w*.6, col=col); return bot
def cross(m, z, s0, s1, t0, t1, drop, n, w=.25, h=.5, col=GALV):
    for s in np.linspace(s0, s1, n): m.ibeam(V(s, t0, z(s)-drop), V(s, t1, z(s)-drop), w, h, col=col)
def stone_arch(m, z, s0, s1, t0, t1, sa, sb, spring, crown, base, wall="llenroc_ashlar", ring="sandstone_buff_smooth", par=1.0):
    c = (sa+sb)/2; hs = (sb-sa)/2; soff = lambda s: spring+(crown-spring)*math.sqrt(max(0, 1-((s-c)/hs)**2)); low = lambda s: soff(s) if sa < s < sb else base
    S = np.unique(np.concatenate([np.arange(s0, s1, .5), [sa, sb, sa+1e-3, sb-1e-3, s1], c-hs*np.cos(np.linspace(0, math.pi, 41))]))
    for t, sg in ((t0, -1), (t1, 1)):
        for a, b in zip(S, S[1:]):
            q = [(a, t, low(a+1e-4)), (b, t, low(b-1e-4)), (b, t, z(b)), (a, t, z(a))]; uv = [(p[0], p[2]-base) for p in q]
            if sg > 0: q, uv = q[::-1], uv[::-1]
            m.quad(*q, wall, w=(.6, .35) if sg < 0 else (.35, .6), uv=uv)
        A = np.linspace(0, math.pi, 34)  # voussoirs
        for i in range(33):
            a, b = A[i]+.006, A[i+1]-.006; e = lambda x, k: V(c-(hs+k)*math.cos(x), t, spring+(crown-spring+k)*math.sin(x)); o = V(0, sg*.07, 0); p, q, r, u = e(a, 0)+o, e(b, 0)+o, e(b, .62)+o, e(a, .62)+o; tint = (.92+.16*((i*7919) % 13)/13,)*3
            F = [(p, q, r, u), (u, r, r-o, u-o), (q, p, p-o, q-o)]
            for f in F: m.quad(*(f if sg < 0 else f[::-1]), ring, tint)
        for a, b in zip(np.arange(s0, s1, 2.4), np.append(np.arange(s0+2.4, s1, 2.4), s1)):  # parapet and coping
            i = t-sg*.2; m.beam(V(a, i, z(a)+par/2), V(b, i, z(b)+par/2), .4, par, wall, caps=True); m.beam(V(a+.01, i, z(a)+par+.07), V(b-.01, i, z(b)+par+.07), .52, .14, "bluestone_smooth")
    X = c-hs*np.cos(np.linspace(0, math.pi, 41))
    for a, b in zip(X, X[1:]): m.quad((b, t0, soff(b)), (a, t0, soff(a)), (a, t1, soff(a)), (b, t1, soff(b)), wall, (.8, .8, .8), (.7, .7))
J, G = [], []
def make(slug, name, tc, hw, surf, build, z0, z1, ext=(1.5, 1.5), rails=None):
    d = np.load(f"{H}/scratch/props/bridge_{slug}.npz"); P, L = d["P"], float(d["L"]); a, b = map(np.array, B[slug][:2]); u = (b-a)/np.linalg.norm(b-a); c = profile(P[abs(P[:, 1]-tc) < hw*.8], L, z0, z1); z = lambda s: float(np.polyval(c, min(max(s, 0), L)))
    m, w = Mesh(), Mesh(); s0, s1 = -ext[0], L+ext[1]; build(m, w, z, L, s0, s1, tc, hw, P); O = np.array([*(a+u*L/2), z(L/2)])
    for g, tag in ((m, "opaque"), (w, "wire")):
        if g.P:
            p, n = np.array(g.P), np.array(g.N); W = lambda q: np.stack([q[:, 0]*u[0]-q[:, 1]*u[1], q[:, 0]*u[1]+q[:, 1]*u[0], q[:, 2]], 1); x = W(p)+[a[0]-O[0], a[1]-O[1], -O[2]]; y = W(n); yup = lambda q: np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1)
            G.append((f"{slug}|{tag}", yup(O[None])[0], yup(x), yup(y), np.array(g.U), np.array(g.C), np.array(g.M), np.array(g.I)))
    J.append(dict(slug=slug, name=name, a=a.tolist(), u=u.tolist(), s=[s0, s1], L=L, tc=tc, hw=hw, prof=[float(k) for k in c], surface=surf, tris=len(m.I)//3+len(w.I)//3)); print(f"{slug:15s} L {L:5.1f} deck {z(0):.2f} {z(L/2):.2f} {z(L):.2f} tris {J[-1]['tris']}")
def suspension(m, w, z, L, s0, s1, tc, hw, P):
    q = P[(P[:, 0] > 14)&(P[:, 0] < 70)&(abs(P[:, 1]-tc) < 2.4)]; dz = q[:, 2]-np.polyval([0], q[:, 0])-np.array([z(s) for s in q[:, 0]]); q = q[(dz > 1.75)&(dz < 6.5)]; k = np.polyfit(q[:, 0], q[:, 2], 2)
    for _ in range(4): q = q[abs(np.polyval(k, q[:, 0])-q[:, 2]) < .5]; k = np.polyfit(q[:, 0], q[:, 2], 2)
    cz = lambda s: float(np.polyval(k, s)); S0, S1 = 1., L-2.; print("  cable: low", round(min(cz(s) for s in np.arange(0, L)), 2), "at towers", round(cz(S0), 2), round(cz(S1), 2), "points", len(q))
    slab(m, z, s0, s1, tc-hw, tc+hw, .07, "metal_perforated", "aluminium"); cross(m, z, 0, L, tc-hw-.15, tc+hw+.15, .2, 45, .1, .2)
    for sg in (-1, 1):
        t = tc+sg*(hw+.12); m.ibeam(V(s0, t-sg*.2, z(s0)-.25), V(s1, t-sg*.2, z(s1)-.25), .12, .3, col=GALV) if False else [m.ibeam(V(a, t-sg*.2, z(a)-.25), V(b, t-sg*.2, z(b)-.25), .12, .3, col=GALV) for a, b in zip(np.linspace(0, L, 21), np.linspace(0, L, 21)[1:])]
        rail(m, z, 0, L, tc+sg*hw, sg, 1.35, col=GALV, post=1.9, wire=w); m.tube([V(s, t, cz(s)) for s in np.linspace(S0, S1, 49)], .028, "metal_dark", (4, 4, 4), 8)
        for s in np.arange(S0+1.9, S1-1, 1.9): m.tube([V(s, t, cz(s)), V(s, t, z(s)-.1)], .009, "metal_dark", (4, 4, 4), 5)
        for S, e in ((S0, -1), (S1, 1)): m.tube([V(S, t, cz(S)), V(S+e*15, t, z(S)-.5)], .028, "metal_dark", (4, 4, 4), 8); m.beam(V(S, t+sg*.25, z(S)-3), V(S, t, cz(S)+.25), .32, .32, col=GALV); m.beam(V(S+e*15, t, z(S)-.9), V(S+e*15, t, z(S)-.1), 1.2, 1.2, "concrete_smooth")
    for S in (S0, S1):
        top = cz(S); t = hw+.12; m.beam(V(S, tc-t, top-.1), V(S, tc+t, top-.1), .26, .3, col=GALV); lo = z(S)+2.7; m.beam(V(S, tc-t, lo), V(S, tc+t, lo), .2, .22, col=GALV); n = max(1, round((top-lo)/2.6))
        for i in range(n): a, b = lo+(top-lo)*i/n, lo+(top-lo)*(i+1)/n; m.beam(V(S, tc-t, a), V(S, tc+t, b), .08, .08, col=GALV); m.beam(V(S, tc+t, a), V(S, tc-t, b), .08, .08, col=GALV)
def thurston(m, w, z, L, s0, s1, tc, hw, P):
    q = P[(P[:, 0] > 14)&(P[:, 0] < 54)&(abs(P[:, 1]-tc) > hw-.6)]; q = q[q[:, 2]-np.array([z(s) for s in q[:, 0]]) > 1.7]; k = np.polyfit(q[:, 0], q[:, 2], 2)
    for _ in range(4): q = q[abs(np.polyval(k, q[:, 0])-q[:, 2]) < .7]; k = np.polyfit(q[:, 0], q[:, 2], 2)
    c = -k[1]/2/k[0]; top = np.polyval(k, c); A = lambda s: float(np.polyval(k, s))-.35; ta = [q[q[:, 1] > tc, 1].mean(), q[q[:, 1] < tc, 1].mean()]; half = math.sqrt((top-233.5)/-k[0]); print("  arch: crown", round(top, 2), "at s", round(c, 1), "ribs at t", np.round(ta, 2), "half span", round(half, 1), "points", len(q))
    road(m, z, s0, s1, tc-hw, tc+hw, .3); S = np.linspace(c-half, c+half, 49); D = np.linspace(4, L-3, 13)
    for t, sg in zip(ta, (1, -1)):
        for a, b in zip(S, S[1:]): m.beam(V(a, t, A(a)), V(b, t, A(b)), .55, .75, col=GREEN, caps=False)
        for s in D:
            if A(s) > z(s)+.5: m.ibeam(V(s, t, A(s)), V(s, t, z(s)-.8), .22, .22, col=GREEN)
            elif c-half < s < c+half: m.beam(V(s, t, z(s)-.8), V(s, t, A(s)), .3, .3, col=GREEN)
        for e in (-1, 1): m.beam(V(c+e*half, t, 230.5), V(c+e*half, t, 234), 2.2, 2.2, "concrete_smooth")
        rail(m, lambda s: z(s)+.15, s0, s1, tc+sg*(hw-.18), sg, 1.15, curved=True)
    cross(m, z, D[0], D[-1], min(ta)-.3, max(ta)+.3, .75, 13, .35, .8, GREEN); I = lambda s: z(c)-1.6-.0165*(s-c)**2; hi = 26.5; S = np.linspace(c-hi, c+hi, 41)
    for t in np.linspace(tc-hw+2.2, tc+hw-2.2, 4):  # the original deck arches
        for a, b in zip(S, S[1:]): m.beam(V(a, t, I(a)), V(b, t, I(b)), .5, .9, col=GREEN, caps=False)
        for s in D:
            if z(s)-1.1-I(s) > .8 and c-hi < s < c+hi: m.ibeam(V(s, t, z(s)-1.1), V(s, t, I(s)), .3, .3, col=GREEN)
    for s in D:
        if z(s)-I(s) > 3 and c-hi < s < c+hi: m.beam(V(s, tc-hw+2.2, I(s)+.3), V(s, tc+hw-2.2, z(s)-1.3), .14, .14, col=GREEN); m.beam(V(s, tc+hw-2.2, I(s)+.3), V(s, tc-hw+2.2, z(s)-1.3), .14, .14, col=GREEN)
def stewart(depth, panels):
    def f(m, w, z, L, s0, s1, tc, hw, P):
        road(m, z, s0, s1, tc-hw, tc+hw, .25, 1.6)
        for t in (tc-hw+1.3, tc, tc+hw-1.3): truss(m, z, 2, L-2, t, depth, panels, .32)
        cross(m, z, 2, L-2, tc-hw+.3, tc+hw-.3, .45, panels+1); cross(m, z, 2, L-2, tc-hw+1.3, tc+hw-1.3, depth+.2, panels+1, .15, .2)
        for e in (1, L-1): m.beam(V(e, tc, z(e)-.3), V(e, tc, z(e)-depth-2), 1.4, 2*hw-1, "concrete_board", up=(1, 0, 0)) if False else m.beam(V(e, tc-hw+.5, z(e)-depth/2-1.2), V(e, tc+hw-.5, z(e)-depth/2-1.2), 1.4, depth+1.8, "concrete_board")
        for sg in (-1, 1): rail(m, lambda s: z(s)+.15, s0, s1, tc+sg*(hw-.15), sg, 1.3, .13, GALV)
    return f
def foot(depth, top, col=GALV, wire=False, pitch=.12, h=1.2):
    def f(m, w, z, L, s0, s1, tc, hw, P):
        slab(m, z, s0, s1, tc-hw, tc+hw, .18, top)
        for t in (tc-hw+.3, tc+hw-.3): [m.ibeam(V(a, t, z(a)-.18-depth/2), V(b, t, z(b)-.18-depth/2), .32, depth, col=col) for a, b in zip(np.linspace(0, L, 13), np.linspace(0, L, 13)[1:])]
        cross(m, z, 1, L-1, tc-hw+.3, tc+hw-.3, .18+depth/2, max(3, int(L/4)), .15, depth*.6, col)
        for e in (.3, L-.3): m.beam(V(e, tc-hw-.2, z(e)-depth-.9), V(e, tc+hw+.2, z(e)-depth-.9), 1.2, 1.5, "concrete_board")
        for sg in (-1, 1): rail(m, z, s0, s1, tc+sg*(hw-.06), sg, h, pitch, col, wire=w if wire else None, post=2.)
    return f
def arch(sa, sb, spring, crown, base, is_road, par):
    def f(m, w, z, L, s0, s1, tc, hw, P):
        stone_arch(m, z, s0, s1, tc-hw, tc+hw, sa, sb, spring, crown, base, par=par)
        (road(m, z, s0, s1, tc-hw+.4, tc+hw-.4, .3, 1.7) if is_road else slab(m, lambda s: z(s)+.01, s0, s1, tc-hw+.4, tc+hw-.4, .2, "bluestone_paver"))
    return f
if __name__ == "__main__":
    make("suspension", "Suspension Bridge", 1.55, .95, "stone", suspension, 225.6, 225.3)
    make("thurston", "Thurston Avenue Bridge", -.55, 8.6, "road", thurston, 246.6, 244.0)
    make("stewart-fall", "Stewart Avenue Bridge", 0, 5.6, "road", stewart(7., 12), 203.1, 204.1)
    make("triphammer", "Triphammer Footbridge", .4, 1.75, "path", foot(.95, "concrete_walk"), 238.3, 238.7)
    make("sackett", "Sackett Footbridge", -.65, 1.75, "stone", arch(6.2, 20.6, 242.4, 245.7, 240.5, False, .8), 246.4, 246.5, (3, 3))
    make("college-ave", "College Avenue Bridge", .2, 6.6, "road", arch(3.5, 29., 211., 222.4, 206., True, 1.05), 225.0, 224.0, (4, 4))
    make("trolley", "Trolley Footbridge", -1., 1.9, "path", foot(1.3, "concrete_walk"), 228.0, 229.9)
    make("stewart-casc", "Stewart Avenue over Cascadilla", 0, 6.2, "road", stewart(3.4, 12), 184.3, 182.7)
    make("eddy-dam", "Eddy Dam Footbridge", 0, 1.4, "path", foot(.6, "wood_weathered"), 226.6, 227.2)
    make("mvr", "Footbridge", 0, 1.3, "path", foot(.6, "concrete_walk"), 260.1, 260.1)
    make("forest-home-low", "Forest Home Drive, lower bridge", 0, 3., "road", foot(.8, "asphalt_road", GREEN), 252.3, 252.1)
    make("forest-home-up", "Forest Home Drive, upper bridge", 0, 3., "road", foot(.8, "metal_perforated", GREEN), 255.2, 254.9)
    make("hoy", "Dwyer Dam Bridge", 0, 6.5, "road", foot(1., "asphalt_road"), 251.6, 251.6)
    buf, views, acc, meshes, nd = bytearray(), [], [], [], []
    def add(a, ct, ty, tgt, norm=False, mm=False):
        while len(buf) % 4: buf.append(0)
        o = len(buf); buf.extend(a.tobytes()); v = dict(buffer=0, byteOffset=o, byteLength=len(buf)-o, target=tgt); views.append(v)
        x = dict(bufferView=len(views)-1, componentType=ct, count=len(a), type=ty)
        if norm: x["normalized"] = True
        if mm: x["min"], x["max"] = a.min(0).tolist(), a.max(0).tolist()
        acc.append(x); return len(acc)-1
    for n, o, p, no, uv, c, mi, i in G:
        nn = np.zeros((len(p), 4), "i1"); nn[:, :3] = np.round(no/np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-9)*127); at = dict(POSITION=add(p.astype("f4"), 5126, "VEC3", 34962, mm=True), TEXCOORD_0=add(uv.astype("f4"), 5126, "VEC2", 34962))
        at["NORMAL"] = add(nn, 5120, "VEC3", 34962, True); views[-1]["byteStride"] = 4; cc = np.clip(c, 0, None); at["COLOR_0"] = add(cc.astype("f4"), 5126, "VEC4", 34962); at["_MATID"] = add(mi.astype("f4"), 5126, "SCALAR", 34962)
        meshes.append(dict(name=n, primitives=[dict(attributes=at, indices=add(i.astype("u4"), 5125, "SCALAR", 34963))])); nd.append(dict(name=n, mesh=len(meshes)-1, translation=[float(q) for q in o]))
    js = json.dumps(dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=list(range(len(nd))))], nodes=nd, meshes=meshes, accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(buf))])).encode(); js += b" "*(-len(js) % 4); buf += b"\0"*(-len(buf) % 4)
    open(f"{OUT}/bridges.glb", "wb").write(struct.pack("<4sIIII", b"glTF", 2, 28+len(js)+len(buf), len(js), 0x4e4f534a)+js+struct.pack("<II", len(buf), 0x004e4942)+buf)
    used = {str(k): MAT[n] for n in MAT for k in [MAT[n]["id"]]}; json.dump(dict(bridges=J, palette={k: dict(albedo=v["albedo"], rough=v["rough"], metal=v["metal"]) for k, v in used.items()}), open(f"{OUT}/bridges.json", "w"))
    print("glb MB", round(os.path.getsize(f"{OUT}/bridges.glb")/1e6, 1), "tris", sum(j["tris"] for j in J))
