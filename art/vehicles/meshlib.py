"""Small numpy mesh kit for the vehicles. A part is dict(pos (n,3), nrm (n,3), uv (n,2), tri (m,3), mat name, node name, joint name or None per vertex).
Vehicle frame everywhere in here: x forward, y left, z up, metres. glTF (x, y up, z) maps to (x, -z, y)."""
import json, struct, numpy as np
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
def y2z(a): return np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1)
def quat(q): x, y, z, w = q; return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def read_glb(path, world=True):
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; g = json.loads(b[20:20+n]); bin_ = b[20+n+8:]
    def acc(i):
        a = g["accessors"][i]; bv = g["bufferViews"][a["bufferView"]]; t = CT[a["componentType"]]; k = NC[a["type"]]; o = bv.get("byteOffset", 0) + a.get("byteOffset", 0); st = bv.get("byteStride", 0); sz = np.dtype(t).itemsize * k
        if st and st != sz: r = np.stack([np.frombuffer(bin_, t, a["count"], o + j * np.dtype(t).itemsize) if False else np.ndarray((a["count"],), t, bin_, o + j * np.dtype(t).itemsize, (st,)) for j in range(k)], 1)
        else: r = np.frombuffer(bin_, t, a["count"] * k, o).reshape(-1, k)
        r = r.copy()
        if a.get("normalized"): r = r.astype(np.float32) / np.iinfo(t).max
        return r
    N = g["nodes"]; par = {c: i for i, q in enumerate(N) for c in q.get("children", [])}
    def loc(q):
        if "matrix" in q: return np.array(q["matrix"], float).reshape(4, 4).T
        m = np.eye(4); m[:3, :3] = quat(q.get("rotation", [0, 0, 0, 1])) * np.array(q.get("scale", [1, 1, 1])); m[:3, 3] = q.get("translation", [0, 0, 0]); return m
    W = {}
    def wm(i):
        if i not in W: W[i] = (wm(par[i]) if i in par else np.eye(4)) @ loc(N[i])
        return W[i]
    parts = []
    for i, q in enumerate(N):
        if "mesh" not in q: continue
        M = np.eye(4) if ("skin" in q or not world) else wm(i); R = np.linalg.inv(M[:3, :3]).T
        jn = [N[j].get("name") for j in g["skins"][q["skin"]]["joints"]] if "skin" in q else None
        for p in g["meshes"][q["mesh"]]["primitives"]:
            A = p["attributes"]; P = acc(A["POSITION"]).astype(np.float64) @ M[:3, :3].T + M[:3, 3]; T = acc(p["indices"]).reshape(-1, 3).astype(np.int64) if "indices" in p else np.arange(len(P)).reshape(-1, 3)
            Q = acc(A["NORMAL"]).astype(np.float64) @ R.T if "NORMAL" in A else np.zeros_like(P); Q /= np.maximum(np.linalg.norm(Q, axis=1, keepdims=True), 1e-9)
            if np.linalg.det(M[:3, :3]) < 0: T = T[:, ::-1]
            d = dict(pos=y2z(P), nrm=y2z(Q), tri=T, uv=acc(A["TEXCOORD_0"]).astype(np.float64)[:, :2] if "TEXCOORD_0" in A else np.zeros((len(P), 2)), mat=g["materials"][p["material"]].get("name", "?") if "material" in p else "?", node=q.get("name", "?"))
            if jn and "JOINTS_0" in A: J = acc(A["JOINTS_0"]); w = acc(A["WEIGHTS_0"]); k = J[np.arange(len(J)), w.argmax(1)]; d["joint"] = np.array(jn, dtype=object)[k]
            if "COLOR_0" in A: d["col"] = acc(A["COLOR_0"])
            parts.append(d)
    bones = {}
    for s in g.get("skins", []):
        for j in s["joints"]: bones[N[j].get("name")] = y2z(wm(j)[:3, 3][None])[0]
    return parts, bones, g
def sub(p, keep):
    """keep only some triangles"""
    t = p["tri"][keep]; u, inv = np.unique(t, return_inverse=True); q = {k: (v[u] if isinstance(v, np.ndarray) and k not in ("tri",) and len(v) == len(p["pos"]) else v) for k, v in p.items()}; q["tri"] = inv.reshape(-1, 3); return q
def shift(p, v): p["pos"] = p["pos"] + np.asarray(v, float); return p
def bounds(ps): a = np.concatenate([p["pos"] for p in ps]); return a.min(0), a.max(0)
def merge(ps):
    o = 0; out = {k: [] for k in ("pos", "nrm", "uv", "tri")}
    for p in ps: out["pos"].append(p["pos"]); out["nrm"].append(p["nrm"]); out["uv"].append(p["uv"]); out["tri"].append(p["tri"] + o); o += len(p["pos"])
    return {k: np.concatenate(v) for k, v in out.items()}
def islands(p, tol=1e-4):
    """connected pieces, welded by position: label per triangle"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    key = np.round(p["pos"] / tol).astype(np.int64); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); t = inv[p["tri"]]; n = inv.max() + 1
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]]]); _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False); return lab[t[:, 0]]
def area(p): a, b, c = (p["pos"][p["tri"][:, i]] for i in range(3)); return np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
def smooth_normals(p, crease=40.0):
    """new normals from the geometry, split where faces meet at more than `crease` degrees"""
    P, T = p["pos"], p["tri"]; key = np.round(P / 1e-5).astype(np.int64); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel()
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; fn = np.cross(b - a, c - a); ar = np.linalg.norm(fn, axis=1, keepdims=True); fn = fn / np.maximum(ar, 1e-12)
    from collections import defaultdict
    inc = defaultdict(list)
    for f, t in enumerate(T):
        for k in range(3): inc[inv[t[k]]].append(f)
    cs = np.cos(np.radians(crease)); newP, newN, newU, newT = [], [], [], np.zeros_like(T); memo = {}
    for f, t in enumerate(T):
        for k in range(3):
            fs = [q for q in inc[inv[t[k]]] if fn[q] @ fn[f] > cs]; n = (fn[fs] * ar[fs]).sum(0); n /= max(np.linalg.norm(n), 1e-12); q = (t[k], tuple(np.round(n, 3)))
            if q not in memo: memo[q] = len(newP); newP.append(P[t[k]]); newN.append(n); newU.append(p["uv"][t[k]])
            newT[f, k] = memo[q]
    r = dict(p); r.update(pos=np.array(newP), nrm=np.array(newN), uv=np.array(newU), tri=newT); r.pop("joint", None); r.pop("col", None); return r
