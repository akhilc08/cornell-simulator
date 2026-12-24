"""Small mesh builder for built ground: collects quads and strips in the architecture vertex format (data axes: x east, y north, z up)."""
import json, os, numpy as np
MAT = {m["name"]: m["id"] for m in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../art/materials.json")))["materials"]}
class MB:
    def __init__(s): s.p, s.n, s.uv, s.c, s.m, s.i, s.k = [], [], [], [], [], [], 0
    def add(s, p, n, uv, mat, idx, col=(1, 1, 1), a=.3):
        p = np.asarray(p, float).reshape(-1, 3); k = len(p); n = np.broadcast_to(np.asarray(n, float), (k, 3)); c = np.empty((k, 4)); c[:, :3] = col; c[:, 3] = a
        s.p.append(p); s.n.append(n); s.uv.append(np.asarray(uv, float).reshape(-1, 2)); s.c.append(c); s.m.append(np.full(k, MAT[mat] if isinstance(mat, str) else mat, np.uint8)); s.i.append(np.asarray(idx, np.int64).reshape(-1, 3)+s.k); s.k += k
    def quad(s, a, b, c, d, mat, uv=None, n=None, col=(1, 1, 1), al=.3):
        """counter-clockwise seen from outside. uv default: metres along a-b and a-d"""
        a, b, c, d = (np.asarray(v, float) for v in (a, b, c, d))
        if n is None: n = np.cross(b-a, d-a); l = np.linalg.norm(n); n = n/l if l > 1e-12 else np.array([0, 0, 1.])
        if uv is None: w, h = np.linalg.norm(b-a), np.linalg.norm(d-a); w2 = np.linalg.norm(c-d); uv = [(0, 0), (w, 0), (w2, h), (0, h)]
        s.add([a, b, c, d], n, uv, mat, [(0, 1, 2), (0, 2, 3)], col, al)
    def sweep(s, path, prof, mat, up=None, col=(1, 1, 1), al=.3, u0=0., smooth=False, v0=0., side=None):
        """profile [(offset to the left, height)...] carried along path (n,3); faces look to the left of the profile's own direction. al may be one value per profile point"""
        P = np.asarray(path, float); Q = np.asarray(prof, float); m, k = len(P), len(Q); d = np.gradient(P[:, :2], axis=0) if m > 2 else np.repeat((P[1:, :2]-P[:1, :2]), 2, 0); d /= np.linalg.norm(d, axis=1)[:, None]+1e-12
        if m > 2:  # mitre: keep the width true at bends
            e = np.diff(P[:, :2], axis=0); e /= np.linalg.norm(e, axis=1)[:, None]+1e-12; t = np.vstack([e[:1], e[:-1]+e[1:], e[-1:]]); t /= np.linalg.norm(t, axis=1)[:, None]+1e-12; ms = np.r_[1, 1/np.clip((t[1:-1]*e[1:]).sum(1), .35, 1), 1]; d = t
        else: ms = np.ones(m)
        L = np.stack([-d[:, 1], d[:, 0]], 1); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]+u0; g = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]+v0
        pt = lambda j: np.column_stack([P[:, 0]+L[:, 0]*Q[j, 0]*ms, P[:, 1]+L[:, 1]*Q[j, 0]*ms, P[:, 2]+Q[j, 1]]); A = np.broadcast_to(np.asarray(al, float), (k,)); fn = []
        for j in range(k-1): dq = Q[j+1]-Q[j]; dq = dq/(np.linalg.norm(dq)+1e-12); fn.append(np.column_stack([-L[:, 0]*dq[1], -L[:, 1]*dq[1], np.full(m, dq[0])]) if side is None else side*np.column_stack([-L[:, 0]*dq[1], -L[:, 1]*dq[1], np.full(m, dq[0])]))
        for j in range(k-1):
            na, nb = fn[j], fn[j]
            if smooth: na = fn[j]+(fn[j-1] if j else fn[j]); nb = fn[j]+(fn[j+1] if j < k-2 else fn[j]); na = na/np.linalg.norm(na, axis=1)[:, None]; nb = nb/np.linalg.norm(nb, axis=1)[:, None]
            a, b = pt(j), pt(j+1); i = np.arange(m-1); q = np.concatenate([np.stack([i, i+1, i+m+1], 1), np.stack([i, i+m+1, i+m], 1)]); q = q if side is None or side > 0 else q[:, ::-1]
            # orientation: make it agree with the normal
            t = q[0]; pp = np.vstack([a, b]); cr = np.cross(pp[t[1]]-pp[t[0]], pp[t[2]]-pp[t[0]]); q = q if cr@na[0] >= 0 else q[:, ::-1]
            c = np.empty((2*m, 4)); c[:, :3] = col; c[:m, 3] = A[j]; c[m:, 3] = A[j+1]; s.p.append(pp); s.n.append(np.vstack([na, nb])); s.uv.append(np.vstack([np.column_stack([s_, np.full(m, g[j])]), np.column_stack([s_, np.full(m, g[j+1])])])); s.c.append(c); s.m.append(np.full(2*m, MAT[mat], np.uint8)); s.i.append(q+s.k); s.k += 2*m
    def tube(s, path, r, mat, n=8, col=(1, 1, 1), al=.25, cap=True):
        P = np.asarray(path, float); m = len(P); d = np.gradient(P, axis=0) if m > 2 else np.repeat(P[1:]-P[:1], 2, 0); d /= np.linalg.norm(d, axis=1)[:, None]+1e-12; up = np.where(np.abs(d[:, 2:3]) > .9, [[1., 0, 0]], [[0, 0, 1.]]); x = np.cross(up, d); x /= np.linalg.norm(x, axis=1)[:, None]; y = np.cross(d, x); a = np.linspace(0, 2*np.pi, n+1); N = x[:, None]*np.cos(a)[None, :, None]+y[:, None]*np.sin(a)[None, :, None]; V = P[:, None]+N*r; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        uv = np.stack(np.broadcast_arrays(l[:, None], (a*r)[None]), -1); i, j = np.meshgrid(np.arange(m-1), np.arange(n), indexing="ij"); q = (i*(n+1)+j).ravel(); idx = np.concatenate([np.stack([q, q+1, q+n+2], 1), np.stack([q, q+n+2, q+n+1], 1)]); s.add(V.reshape(-1, 3), N.reshape(-1, 3), uv.reshape(-1, 2), mat, idx, col, al)
        if cap:
            for e, sg in ((0, -1), (m-1, 1)): s.add(np.vstack([P[e], V[e]]), d[e]*sg, np.zeros((n+2, 2)), mat, [(0, k+1, k+2) if sg > 0 else (0, k+2, k+1) for k in range(n)], col, al)
    def box(s, c, ux, uy, h, mat, bev=.012, col=(1, 1, 1), al=.3, bottom=False, uv0=(0, 0), top_mat=None):
        """block on base centre c, half axes ux, uy (3-vectors, level), height h, small chamfer on the upper edges"""
        c, ux, uy = np.asarray(c, float), np.asarray(ux, float), np.asarray(uy, float); lx, ly = np.linalg.norm(ux), np.linalg.norm(uy); ex, ey, z = ux/lx, uy/ly, np.array([0, 0, 1.]); b = min(bev, lx*.4, ly*.4, h*.4); B = [c-ux-uy, c+ux-uy, c+ux+uy, c-ux+uy]; M = [p+z*(h-b) for p in B]; T = [c-ex*(lx-b)-ey*(ly-b)+z*h, c+ex*(lx-b)-ey*(ly-b)+z*h, c+ex*(lx-b)+ey*(ly-b)+z*h, c-ex*(lx-b)+ey*(ly-b)+z*h]; N = [-ey, ex, ey, -ex]; W = [2*lx, 2*ly, 2*lx, 2*ly]; u, v = uv0
        for k in range(4):
            j = (k+1) % 4; w = W[k]; s.add([B[k], B[j], M[j], M[k]], N[k], [(u, v), (u+w, v), (u+w, v+h-b), (u, v+h-b)], mat, [(0, 1, 2), (0, 2, 3)], col, al)
            if b > 0: s.add([M[k], M[j], T[j], T[k]], [N[k]*.92+z*.38]*2+[N[k]*.38+z*.92]*2, [(u, v+h-b), (u+w, v+h-b), (u+w-b, v+h), (u+b, v+h)], mat, [(0, 1, 2), (0, 2, 3)], col, al)
        s.add(T, z, [(u, v), (u+2*lx, v), (u+2*lx, v+2*ly), (u, v+2*ly)], top_mat or mat, [(0, 1, 2), (0, 2, 3)], col, al)
        if bottom: s.add(B[::-1], -z, [(0, 0), (2*lx, 0), (2*lx, 2*ly), (0, 2*ly)], mat, [(0, 1, 2), (0, 2, 3)], col, al)
    def mesh(s, name="opaque"):
        if not s.k: return None
        p, n = np.concatenate(s.p), np.concatenate(s.n); n = n/(np.linalg.norm(n, axis=1)[:, None]+1e-12); return dict(name=name, pos=p, nor=n, idx=np.concatenate(s.i), TEXCOORD_0=np.concatenate(s.uv).astype(np.float32), COLOR_0=np.clip(np.rint(np.concatenate(s.c)*255.), 0, 255).astype(np.uint8), _MATID=np.concatenate(s.m))
