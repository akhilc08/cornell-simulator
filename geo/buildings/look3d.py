"""Quick path-traced look at triangle soup in the campus frame (z up), on the GPU.
  from look3d import shoot; shoot(tris (n,3,3), rgb (n,3), [(name, pos, look, fov), ...], outdir, bounds=(x0,y0,x1,y1))
pos/look z may be '+1.7' for height above ground."""
import os, sys, numpy as np, rasterio, cv2
import mitsuba as mi
mi.set_variant("cuda_ad_rgb")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from frame import CORE
_D = None
def dtm():
    global _D
    if _D is None:
        with rasterio.open(os.path.expanduser("~/data/world/dtm.tif")) as s: _D = s.read(1)
    return _D
def ground(x, y):
    D = dtm(); u = (np.asarray(x, float)-CORE[0])/.5-.5; v = (CORE[3]-np.asarray(y, float))/.5-.5; i = np.clip(u.astype(int), 0, D.shape[1]-2); j = np.clip(v.astype(int), 0, D.shape[0]-2); a = np.clip(u-i, 0, 1); b = np.clip(v-j, 0, 1)
    return (D[j, i]*(1-a)+D[j, i+1]*a)*(1-b)+(D[j+1, i]*(1-a)+D[j+1, i+1]*a)*b
def mesh(name, V, F, C=None, col=(.3, .3, .3), smooth=False):
    m = mi.Mesh(name, len(V), len(F), has_vertex_normals=smooth, props=(lambda p: (p.__setitem__("b", mi.load_dict({"type": "twosided", "bsdf": {"type": "diffuse", "reflectance": {"type": "mesh_attribute", "name": "vertex_color"} if C is not None else {"type": "rgb", "value": list(col)}}})), p)[1])(mi.Properties()))
    if C is not None: m.add_attribute("vertex_color", 3, C.astype("f4").ravel())
    p = mi.traverse(m); p["vertex_positions"] = np.ascontiguousarray(V, "f4").ravel(); p["faces"] = np.ascontiguousarray(F, "u4").ravel(); p.update(); return m
def terrain(b, step=1.0):
    x = np.arange(b[0], b[2]+step, step); y = np.arange(b[1], b[3]+step, step); X, Y = np.meshgrid(x, y); Z = ground(X, Y); n = len(x); m = len(y); i = (np.arange(m-1)[:, None]*n+np.arange(n-1)).ravel()
    return np.stack([X, Y, Z], -1).reshape(-1, 3), np.concatenate([np.stack([i, i+1, i+n], 1), np.stack([i+1, i+n+1, i+n], 1)])
def shoot(T, C, views, out, bounds, size=(1500, 950), spp=48, sun=(-.55, -.45, .62), ground_col=(.13, .16, .09)):
    T = np.asarray(T, "f4"); os.makedirs(out, exist_ok=True); V, F = terrain(bounds)
    sc = {"type": "scene", "integrator": {"type": "path", "max_depth": 4}, "sky": {"type": "constant", "radiance": {"type": "rgb", "value": [.42, .52, .68]}},
          "sun": {"type": "directional", "direction": [-s for s in sun], "irradiance": {"type": "rgb", "value": [3.4, 3.1, 2.6]}},
          "b": mesh("b", T.reshape(-1, 3), np.arange(len(T)*3).reshape(-1, 3), np.repeat(np.asarray(C), 3, 0)), "g": mesh("g", V, F, None, ground_col)}
    S = mi.load_dict(sc)
    for name, pos, look, fov in views:
        pos, look = [[p[0], p[1], float(ground(p[0], p[1]))+float(p[2]) if isinstance(p[2], str) else p[2]] for p in (pos, look)]
        cam = mi.load_dict({"type": "perspective", "fov": fov, "fov_axis": "x", "near_clip": .1, "far_clip": 20000, "to_world": mi.ScalarTransform4f().look_at(pos, look, [0, 0, 1]), "film": {"type": "hdrfilm", "width": size[0], "height": size[1], "rfilter": {"type": "gaussian"}}, "sampler": {"type": "multijitter", "sample_count": spp}})
        im = np.array(mi.render(S, sensor=cam, spp=spp))[..., :3]; im = np.clip(im*.9, 0, None); im = im*(2.51*im+.03)/(im*(2.43*im+.59)+.14); im = np.clip(im, 0, 1)**(1/2.2)
        cv2.imwrite(f"{out}/{name}.jpg", (im[..., ::-1]*255).astype("u1"), [1, 90]); print("shot", name, flush=True)
