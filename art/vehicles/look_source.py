"""blender -b -P look_source.py -- <outdir> <car,car,...> [view,view]   textured look at the donor cars, outdoor sky, for choosing and for finding badges"""
import bpy, sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import source
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; cars = a[1].split(","); views = a[2].split(",") if len(a) > 2 else ["fq", "rq"]; os.makedirs(out, exist_ok=True)
D = {"fq": (1, -0.8, 0.22), "rq": (-1, 0.8, 0.22), "side": (0.02, -1, 0.05), "front": (1, 0, 0.08), "rear": (-1, 0, 0.08), "top": (0.01, 0, 1), "in": (0.35, -1, 0.35), "fq2": (0.7, -1, 0.1)}
def img(node_tree, name, cs):
    p = source.TEX + name + ".png"
    if not os.path.exists(p): return None
    n = node_tree.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(p, check_existing=True); n.image.colorspace_settings.name = cs; return n
def tex_mat(m):
    d = source.material(m); t = {k.lower(): v.split("'")[1].split("/")[-1].split(".")[0] for k, v in (d.get("tex") or {}).items() if "'" in v}
    nm = m.name.lower(); m.use_nodes = True; nt = m.node_tree; b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None: nt.nodes.clear(); b = nt.nodes.new("ShaderNodeBsdfPrincipled"); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(b.outputs[0], o.inputs[0])
    for l in list(nt.links):
        if l.to_node == b: nt.links.remove(l)
    b.inputs["Alpha"].default_value = 1; b.inputs["Metallic"].default_value = 0; b.inputs["Roughness"].default_value = 0.5; b.inputs["Base Color"].default_value = (0.2, 0.2, 0.2, 1)
    if "glass" in nm:
        b.inputs["Base Color"].default_value = (0.35, 0.4, 0.4, 1); b.inputs["Transmission Weight"].default_value = 1; b.inputs["Roughness"].default_value = 0.0; b.inputs["IOR"].default_value = 1.02; b.inputs["Coat Weight"].default_value = 1; b.inputs["Coat Roughness"].default_value = 0.02; return
    if "light" in nm and "vehicle" in nm or "_lights" in nm: b.inputs["Base Color"].default_value = (0.8, 0.5, 0.5, 1); b.inputs["Alpha"].default_value = 0.25; return
    if "bodyw" in nm or "carexterior" in nm or "paint" in nm:
        b.inputs["Base Color"].default_value = PAINT; b.inputs["Coat Weight"].default_value = 1; b.inputs["Coat Roughness"].default_value = 0.03; b.inputs["Roughness"].default_value = 0.35; b.inputs["Metallic"].default_value = 0.35; return
    dn = t.get("diffuse") or t.get("basecolor") or t.get("base color") or t.get("texturediffuse") or next((v for k, v in t.items() if "diff" in k or "color" in k or v.lower().endswith("_d")), None)
    if dn:
        i = img(nt, dn, "sRGB")
        if i: nt.links.new(i.outputs["Color"], b.inputs["Base Color"])
    on = t.get("orm") or next((v for v in t.values() if "orm" in v.lower()), None)
    if on:
        i = img(nt, on, "Non-Color")
        if i: s = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(i.outputs["Color"], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs["Roughness"]); nt.links.new(s.outputs[2], b.inputs["Metallic"])
    nn = t.get("normal") or next((v for v in t.values() if v.lower().endswith("_n")), None)
    if nn:
        i = img(nt, nn, "Non-Color")
        if i:
            g = nt.nodes.new("ShaderNodeSeparateColor"); c = nt.nodes.new("ShaderNodeCombineColor"); iv = nt.nodes.new("ShaderNodeInvert"); nt.links.new(i.outputs["Color"], g.inputs[0]); nt.links.new(g.outputs[0], c.inputs[0]); nt.links.new(g.outputs[1], iv.inputs["Color"]); nt.links.new(iv.outputs[0], c.inputs[1]); nt.links.new(g.outputs[2], c.inputs[2])
            k = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(c.outputs[0], k.inputs["Color"]); nt.links.new(k.outputs[0], b.inputs["Normal"])
for q, car in enumerate(cars):
    bpy.ops.wm.read_factory_settings(use_empty=True); PAINT = [(0.35, 0.02, 0.02, 1), (0.55, 0.56, 0.58, 1), (0.03, 0.06, 0.2, 1), (0.7, 0.7, 0.68, 1)][q % 4]
    P = source.load(car); mn, mx = Vector((1e9,) * 3), Vector((-1e9,) * 3); info = {}
    for n, o in P.items():
        o.data.calc_loop_triangles(); info[n] = (len(o.data.loop_triangles), [m.name for m in o.data.materials])
        for v in o.data.vertices: mn = Vector(map(min, mn, v.co)); mx = Vector(map(max, mx, v.co))
    print("CAR", car, "size", [round(v, 2) for v in mx - mn], "min", [round(v, 2) for v in mn], {k: v[0] for k, v in info.items()}, "wheels", {k: [round(c, 2) for c in (sum((Vector(b) for b in o.bound_box), Vector()) / 8)] for k, o in P.items() if k.startswith("wheel")}); print("   mats", sorted({m for v in info.values() for m in v[1]}))
    for m in bpy.data.materials: tex_mat(m)
    sc = bpy.context.scene; bpy.ops.mesh.primitive_plane_add(size=80); g = bpy.context.object; gm = bpy.data.materials.new("g"); gm.use_nodes = True; gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.09, 0.09, 0.09, 1); gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9; g.data.materials.append(gm)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; s = nt.nodes.new("ShaderNodeTexSky"); s.sun_elevation = math.radians(35); s.sun_rotation = math.radians(140); s.sun_intensity = 0.6; nt.links.new(s.outputs[0], nt.nodes["Background"].inputs[0]); nt.nodes["Background"].inputs[1].default_value = 0.12
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50
    sc.render.engine = "CYCLES"; sc.cycles.samples = 40; sc.cycles.use_denoising = True
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
    for dv in p.devices: dv.use = dv.type != "CPU"
    sc.cycles.device = "GPU"; sc.render.resolution_x, sc.render.resolution_y = 900, 560; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 90; sc.view_settings.view_transform = "AgX"
    c = (mn + mx) / 2; r = (mx - mn).length / 2
    for v in views: d = Vector(D[v]).normalized(); cam.location = c + d * r * 3.0; cam.location.z = max(cam.location.z, 0.5); cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = f"{out}/{car}-{v}.jpg"; bpy.ops.render.render(write_still=True)
