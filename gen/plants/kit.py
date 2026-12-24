"""Plant kit from CC0 scans (Poly Haven): each plant simplified to a near and a middle level, all textures in one array. Runs on the forge inside Blender:
  blender -b -P gen/plants/kit.py -- [names...]
Writes ~/scratch/grass/kit/<name>.npz (raw levels). Then `$GEO gen/plants/kit_pack.py` packs gen/plants/kit.{json,bin} and the texture array."""
import bpy, sys, os, json, numpy as np
H = os.path.expanduser("~"); SRC = H+"/scratch/grass/ph"; OUT = H+"/scratch/grass/kit"; os.makedirs(OUT, exist_ok=True)
#        source, objects to use (None = all), triangles near, triangles middle, height in metres it should stand (None = as scanned)
KIT = dict(fern=("fern_02", None, 900, 170, None), dandelion=("dandelion_01", None, 420, 60, None), periwinkle=("periwinkle_plant", None, 520, 90, None), celandine=("celandine_01", None, 420, 70, None), nettle=("nettle_plant", [0, 4, 5], 700, 110, .62),
  snakeroot=("shrub_01", None, 700, 120, None), sapling=("shrub_04", None, 700, 120, None), weed=("shrub_03", None, 520, 90, None), plantain=("weed_plant_02", None, 260, 50, None), sorrel=("shrub_sorrel_01", None, 200, 40, None),
  sticks=("dry_branches_medium_01", None, 420, 60, None), log=("dead_tree_trunk", None, 900, 160, None), log2=("dead_tree_trunk_02", None, 1400, 220, None), firlet=("fir_sapling", None, 2600, 420, None), tuft=("grass_medium_01", None, 420, 70, None), tuft2=("grass_medium_02", None, 420, 70, None))
arg = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
def levels(ob, n):
    me = ob.data; out = []
    for target in n:
        o = ob.copy(); o.data = me.copy(); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; tri = o.modifiers.new("t", "TRIANGULATE"); bpy.ops.object.modifier_apply(modifier="t")
        k = len(o.data.polygons)
        if k > target*1.05: d = o.modifiers.new("d", "DECIMATE"); d.ratio = target/k; d.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier="d")
        m = o.data; m.calc_loop_triangles(); uvl = m.uv_layers.active.data; lt = m.loop_triangles; L = np.array([t.loops for t in lt]).ravel(); V = np.array([t.vertices for t in lt]).ravel(); mi = np.array([t.material_index for t in lt])
        co = np.empty(len(m.vertices)*3, "f4"); m.vertices.foreach_get("co", co); co = co.reshape(-1, 3); uv = np.empty(len(uvl)*2, "f4"); uvl.foreach_get("uv", uv); uv = uv.reshape(-1, 2); no = np.empty(len(m.loops)*3, "f4"); m.corner_normals.foreach_get("vector", no); no = no.reshape(-1, 3)
        P, N, U = co[V], no[L], uv[L]; key = np.round(np.concatenate([P*1e4, N*50, U*4096], 1)).astype("i8"); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); out.append((P[first], N[first], U[first], inv.reshape(-1, 3).astype("u4"), mi)); bpy.data.objects.remove(o)
    return out
for name, (src, pick, a, b, hh) in KIT.items():
    if arg and name not in arg: continue
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f"{SRC}/{src}/{src}.gltf"); obs = [o for o in bpy.data.objects if o.type == "MESH"]; obs.sort(key=lambda o: -len(o.data.polygons)); D = {}; n = 0
    for i, o in enumerate(obs):
        if pick is not None and i not in pick: continue
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM"); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        # loose pieces of one scan sheet are separate plants
        parts = [o]
        if src in ("shrub_01", "shrub_04", "dry_branches_medium_01") and len(obs) == 1:
            bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.separate(type="LOOSE"); bpy.ops.object.mode_set(mode="OBJECT"); L = list(bpy.context.selected_objects); X = np.array([[np.mean([v.co.x for v in q.data.vertices]), np.min([v.co.x for v in q.data.vertices]), np.max([v.co.x for v in q.data.vertices])] for q in L])
            order = np.argsort(X[:, 1]); groups = []; end = -1e9          # pieces that overlap along x belong together
            for k in order:
                if X[k, 1] > end+.004: groups.append([])
                groups[-1].append(k); end = max(end, X[k, 2])
            parts = []
            for g in groups:
                bpy.ops.object.select_all(action="DESELECT"); [L[k].select_set(True) for k in g]; bpy.context.view_layer.objects.active = L[g[0]]
                if len(g) > 1: bpy.ops.object.join()
                parts.append(bpy.context.view_layer.objects.active)
        for q in parts:
            if len(q.data.polygons) < 20: continue
            co = np.array([v.co[:] for v in q.data.vertices]); lo = co.min(0); hi = co.max(0); f = co[co[:, 2] < lo[2]+.12*(hi[2]-lo[2])]; c = np.array([f[:, 0].mean(), f[:, 1].mean(), max(lo[2], 0) if lo[2] > -.05 else 0]) if name not in ("log", "log2", "sticks") else np.array([(lo[0]+hi[0])/2, (lo[1]+hi[1])/2, lo[2]]); s = 1. if hh is None else hh/(hi[2]-c[2])
            for k, (P, N, U, I, mi) in enumerate(levels(q, (a, b))): D[f"{n}_{k}_p"] = ((P-c)*s).astype("f4"); D[f"{n}_{k}_n"] = N; D[f"{n}_{k}_u"] = U; D[f"{n}_{k}_i"] = I; D[f"{n}_{k}_m"] = mi
            print("KIT", name, n, "size", np.round((hi-lo)*s, 3), "tris", len(D[f"{n}_0_i"]), len(D[f"{n}_1_i"]), "from", len(q.data.polygons), flush=True); n += 1
    np.savez(f"{OUT}/{name}.npz", count=n, src=src, **D)
