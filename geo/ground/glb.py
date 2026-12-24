"""Compact GLB writer: EXT_meshopt_compression, KHR_mesh_quantization, positions on a fixed lattice so that neighbouring tiles meet exactly.
write(path, [mesh...], origin=(x, y, z) data axes, unit=metres per step)   mesh = dict(name, pos (n,3) data axes, idx (m,3), nor (n,3) data axes, extra attributes)
Data axes (x east, y north, z up) are turned into glTF axes (x, z, -y) here. Triangles counter-clockwise seen from above in data axes stay so."""
import json, struct, ctypes, numpy as np, meshoptimizer as mo
from meshoptimizer._loader import lib
U = 125/16384   # 7.63 mm, exact in float32
def _filter(fn, a, count, stride, bits):
    out = np.zeros(count*stride, np.uint8); f = getattr(lib, fn); f.restype = None
    a = np.ascontiguousarray(a, np.float32)
    if fn == "meshopt_encodeFilterOct": f.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_int, ctypes.c_void_p]; f(out.ctypes.data, count, stride, bits, a.ctypes.data)
    else: f.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_int, ctypes.c_void_p, ctypes.c_int]; f(out.ctypes.data, count, stride, bits, a.ctypes.data, 1)
    return out
def _enc_v(b, count, stride):
    b = np.ascontiguousarray(b); lib.meshopt_encodeVertexBufferBound.restype = ctypes.c_size_t; lib.meshopt_encodeVertexBufferBound.argtypes = [ctypes.c_size_t]*2
    n = lib.meshopt_encodeVertexBufferBound(count, stride); o = np.zeros(n, np.uint8); f = lib.meshopt_encodeVertexBuffer; f.restype = ctypes.c_size_t; f.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_size_t]
    k = f(o.ctypes.data, n, b.ctypes.data, count, stride); assert k; return o[:k].tobytes()
def _enc_i(ix, nv):
    ix = np.ascontiguousarray(ix, np.uint32); lib.meshopt_encodeIndexBufferBound.restype = ctypes.c_size_t; lib.meshopt_encodeIndexBufferBound.argtypes = [ctypes.c_size_t]*2
    n = lib.meshopt_encodeIndexBufferBound(len(ix), nv); o = np.zeros(n, np.uint8); f = lib.meshopt_encodeIndexBuffer; f.restype = ctypes.c_size_t; f.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t]
    k = f(o.ctypes.data, n, ix.ctypes.data, len(ix)); assert k; return o[:k].tobytes()
lib.meshopt_encodeVertexVersion(0); lib.meshopt_encodeIndexVersion(1)
def _order(idx, nv):
    ix = np.ascontiguousarray(idx.ravel(), np.uint32); o = np.zeros_like(ix); f = lib.meshopt_optimizeVertexCache; f.restype = None; f.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_size_t]; f(o.ctypes.data, ix.ctypes.data, len(ix), nv)
    r = np.zeros(nv, np.uint32); g = lib.meshopt_optimizeVertexFetchRemap; g.restype = ctypes.c_size_t; g.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_size_t]; n = g(r.ctypes.data, o.ctypes.data, len(o), nv); return r[o], r, n
def write(path, meshes, origin, unit=U, extras=None):
    G = dict(asset=dict(version="2.0", generator="far-above ground"), extensionsUsed=["EXT_meshopt_compression", "KHR_mesh_quantization"], extensionsRequired=["EXT_meshopt_compression", "KHR_mesh_quantization"], scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[])
    if extras: G["scenes"][0]["extras"] = extras
    parts, ln, full = [], 0, 0
    def view(data, count, stride, mode, filt, target):
        nonlocal ln, full
        ext = dict(buffer=0, byteOffset=ln, byteLength=len(data), byteStride=stride, count=int(count), mode=mode)
        if filt: ext["filter"] = filt
        v = dict(buffer=1, byteOffset=full, byteLength=int(count*stride), target=target, extensions=dict(EXT_meshopt_compression=ext))
        if mode == "ATTRIBUTES": v["byteStride"] = stride
        G["bufferViews"].append(v); pad = -len(data) % 4; parts.append(data+b"\0"*pad); ln += len(data)+pad; full += int(count*stride)+(-int(count*stride) % 4); return len(G["bufferViews"])-1
    def acc(**k): G["accessors"].append(k); return len(G["accessors"])-1
    o = np.array([origin[0], origin[2], -origin[1]], np.float64)
    for m in meshes:
        p = np.asarray(m["pos"], np.float64); p = np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1); ix, rm, n = _order(np.asarray(m["idx"]), len(p)); used = rm != 0xffffffff; at = {}
        def rem(a): b = np.zeros((n,)+a.shape[1:], a.dtype); b[rm[used]] = a[used]; return b
        q = np.rint((p-o)/unit); assert np.abs(q).max() <= 32767, ("lattice overflow", np.abs(q).max()); q = rem(q.astype(np.int16)); b = np.zeros((n, 4), np.int16); b[:, :3] = q
        at["POSITION"] = acc(bufferView=view(_enc_v(b, n, 8), n, 8, "ATTRIBUTES", None, 34962), componentType=5122, count=int(n), type="VEC3", min=[int(v) for v in q.min(0)], max=[int(v) for v in q.max(0)])
        if "nor" in m:
            N = np.asarray(m["nor"], np.float32); N = np.stack([N[:, 0], N[:, 2], -N[:, 1], np.zeros(len(N))], 1).astype(np.float32)
            at["NORMAL"] = acc(bufferView=view(_enc_v(_filter("meshopt_encodeFilterOct", rem(N), n, 4, 8), n, 4), n, 4, "ATTRIBUTES", "OCTAHEDRAL", 34962), componentType=5120, normalized=True, count=int(n), type="VEC3")
        for k, a in m.items():
            if k in ("name", "pos", "idx", "nor", "scale"): continue
            a = np.asarray(a); a = a[:, None] if a.ndim == 1 else a; c = a.shape[1]; ty = "SCALAR" if c == 1 else "VEC%d" % c; a = rem(a)
            if a.dtype == np.uint8: b = np.zeros((n, 4), np.uint8); b[:, :c] = a; at[k] = acc(bufferView=view(_enc_v(b, n, 4), n, 4, "ATTRIBUTES", None, 34962), componentType=5121, count=int(n), type=ty, **({"normalized": True} if k.startswith("COLOR") else {}))
            else: a = a.astype(np.float32); at[k] = acc(bufferView=view(_enc_v(_filter("meshopt_encodeFilterExp", a, n, 4*c, 15), n, 4*c), n, 4*c, "ATTRIBUTES", "EXPONENTIAL", 34962), componentType=5126, count=int(n), type=ty)
        s = n < 65536; w = ix.astype(np.uint16 if s else np.uint32)
        i = acc(bufferView=view(_enc_i(ix, n), len(w), 2 if s else 4, "TRIANGLES", None, 34963), componentType=5123 if s else 5125, count=len(w), type="SCALAR")
        G["meshes"].append(dict(name=m["name"], primitives=[dict(attributes=at, indices=i, mode=4)])); G["nodes"].append(dict(name=m["name"], mesh=len(G["meshes"])-1, translation=[float(v) for v in o], scale=[unit]*3)); G["scenes"][0]["nodes"].append(len(G["nodes"])-1)
    G["buffers"] = [dict(byteLength=ln), dict(byteLength=full, extensions=dict(EXT_meshopt_compression=dict(fallback=True)))]
    js = json.dumps(G, separators=(",", ":")).encode(); js += b" "*(-len(js) % 4); bn = b"".join(parts); out = struct.pack("<III", 0x46546c67, 2, 28+len(js)+len(bn))+struct.pack("<II", len(js), 0x4e4f534a)+js+struct.pack("<II", len(bn), 0x004e4942)+bn
    open(path, "wb").write(out); return len(out)
