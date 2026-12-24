"""Donor vehicles: CARLA simulator content (Computer Vision Center, CC BY 4.0), exported from the 0.9.16 package to GLB and PNG.
load(name) builds one whole car in the current Blender scene: x forward, y left, z up, metres, wheels touching z = 0.
Returns {part name: object}; parts: body (with doors), wheel_FL/FR/RL/RR, glass (outer panes), lights."""
import bpy, os, re, glob, json, math
from mathutils import Vector, Matrix
SRC = os.path.expanduser("~/scratch/vehicles/carla/out916/CarlaUE4/Content/Carla/Static/"); TEX = os.path.expanduser("~/scratch/vehicles/carla/out916/tex/"); MI = os.path.expanduser("~/scratch/vehicles/carla/out916/")
C = "Car/4Wheeled/"
CARS = {
    "mkz": dict(sk=C + "LincolnMKZ2020/SK_Lincoln_MKZ2020.glb", doors=C + "LincolnMKZ2020/SM_LincolnDoor_*.glb", glass=C + "LincolnMKZ2020/Glass/*Ext1.glb", lights=[C + "LincolnMKZ2020/SM_Lincolnv1_lights.glb"], parked=C + "LincolnMKZ2020/SM_Lincoln2020Parked.glb"),
    "charger": dict(sk=C + "DodgeCharger2020/SK_Charger2020.glb", doors=C + "DodgeCharger2020/Charger2020_door/*.glb", glass=C + "DodgeCharger2020/Charger2020_Glass/*Ext1*.glb", glass2=C + "DodgeCharger2020/Charger2020_Glass/SM_Charger2020_Glass1.glb", lights=[C + "DodgeCharger2020/SM_Lights_Charger2020.glb"]),
    "patrol": dict(sk=C + "NissanPatrol2021/SM_NissanPatrol2021.glb", doors=C + "NissanPatrol2021/SM_Door??_*.glb", glass=C + "NissanPatrol2021/Glasses/*Ext1*.glb", lights=[C + "NissanPatrol2021/Lights/SM_lights_Patrol2021.glb"], parked=C + "NissanPatrol2021/SM_Patrol2021Parked.glb"),
    "mini": dict(sk=C + "Mini2021/SK_Mini2021.glb", doors=C + "Mini2021/SM_Door?_*.glb", glass=C + "Mini2021/Glasses/*Ext*1*.glb", lights=[C + "Mini2021/SM_Lights_Mini2021.glb"]),
    "ccc": dict(sk=C + "MercedesCCC/SK_MercedesCCC.glb", doors=C + "MercedesCCC/SM_MercedesCCC_Door*.glb", glass=C + "MercedesCCC/Glass/*Ext1.glb", lights=[C + "MercedesCCC/SM_Light_MercedesCCC.glb"], parked=C + "MercedesCCC/SM_mercedescccParked.glb"),
    "crown": dict(sk=C + "Ford_Crown/SK_Ford_Crown.glb", doors=C + "Ford_Crown/SM_Ford_CrownDoor*.glb", glass=C + "Ford_Crown/Glasses/*xt1.glb", lights=[C + "Ford_Crown/SM_Lights_Ford_Crown.glb"]),
    "tesla": dict(sk=C + "Tesla/SM_TeslaM3_v2.glb", lights=[C + "Tesla/SM_TeslaM3_v2_Lights.glb"]),
    "prius": dict(sk=C + "Toyota_Prius/SK_Toyota_Prius.glb"),
    "etron": dict(sk=C + "AudiETron/SM_Etron.glb", glass=C + "AudiETron/SM_Audi_Etron_glasses/*Ext1*.glb", lights=[C + "AudiETron/SM_Etron_Lights.glb"]),
    "sprinter": dict(sk="Truck/Sprinter/SK_Sprinter.glb", doors="Truck/Sprinter/SM_Sprinter_Door?.glb", glass="Truck/Sprinter/*Ext1*.glb", lights=["Truck/Sprinter/SM_Sprinter_Lights.glb"]),
    "jeep": dict(sk=C + "Jeep/SK_Jeep_Wrangler_Rubicon.glb"),
    "tt": dict(sk=C + "AudiTT/SM_AudiTT.glb"),
    "ambulance": dict(sk="Truck/Ambulance/SK_Ambulance.glb", doors="Truck/Ambulance/SM_Ambulance_Door?.glb", glass="Truck/Ambulance/*Ext1.glb", lights=["Truck/Ambulance/SM_Ambulance_Lights.glb"]),
}
def imp(path):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path, bone_heuristic="TEMPERANCE"); new = [o for o in bpy.data.objects if o not in before]
    for o in [o for o in new if o.type == "MESH" and o.name.startswith("Icosphere")]: new.remove(o); bpy.data.objects.remove(o)
    return new
def join(obs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; return o
def bake_tf(o):
    m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); 
    for md in list(o.modifiers): o.modifiers.remove(md)
def load(name):
    c = CARS[name]; new = imp(SRC + c["sk"]); arm = next((o for o in new if o.type == "ARMATURE"), None); body = [o for o in new if o.type == "MESH"]; bones = {}
    if arm:
        for b in arm.data.bones: bones[b.name] = (arm.matrix_world @ b.matrix_local)
    # wheels: faces whose vertices hang on a wheel bone
    parts = {}
    for o in body:
        gi = {g.index: g.name for g in o.vertex_groups}; wh = {i for i, n in gi.items() if "wheel" in n.lower()}
        if wh:
            tag = [None] * len(o.data.vertices)
            for v in o.data.vertices:
                g = max(v.groups, key=lambda g: g.weight, default=None)
                if g and g.group in wh: tag[v.index] = gi[g.group]
            for wn in sorted(set(t for t in tag if t)):
                bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
                bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="DESELECT"); bpy.ops.object.mode_set(mode="OBJECT")
                me = o.data; g = o.vertex_groups[wn].index
                for v in me.vertices: v.select = any(q.group == g and q.weight > 0.5 for q in v.groups)
                bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.separate(type="SELECTED"); bpy.ops.object.mode_set(mode="OBJECT")
                s = next(q for q in bpy.context.selected_objects if q != o); parts.setdefault(wn, []).append(s)
    for o in body: bake_tf(o)
    wheels = {}
    for wn, obs in parts.items():
        for o in obs: bake_tf(o)
        wheels[wn] = join(obs, wn)
    def place(o, fn):
        """doors hang on their bone; panes are stored either on the bone or already in car space, told apart by where they lie"""
        f = os.path.splitext(os.path.basename(fn))[0].lower()
        left = bool(re.search(r"door_?(f|r|front_|back_|rear_)?l(?![a-z])|_l(_|$)|_(fl|rl|lf|lr)(_|$)|doorl", f)); rear = bool(re.search(r"rear|back|door_?r[lr](_|$)|_(rl|rr|lr|rr)(_|$)", f))
        lo = min(v.co.x for v in o.data.vertices); hi = max(v.co.x for v in o.data.vertices); y = sum(v.co.y for v in o.data.vertices) / max(1, len(o.data.vertices))
        if abs(y) > 0.45: return "car space"
        def side(n): n = n.lower(); return "left" in n or n.endswith("l")
        def back(n): n = n.lower(); return "rear" in n or "back" in n or n.endswith(("rl", "rr"))
        cand = [n for n in bones if "door" in n.lower() and side(n) == left]; cand = [n for n in cand if back(n) == rear] or cand
        if not cand: print("NO BONE for", f, [n for n in bones if "door" in n.lower()]); return None
        o.data.transform(Matrix.Translation(bones[cand[0]].to_translation())); return cand[0]
    if c.get("doors"):
        for f in sorted(glob.glob(SRC + c["doors"])):
            if re.search(r"glass|_ext|_int|light", os.path.basename(f).lower()): continue
            for o in [q for q in imp(f) if q.type == "MESH"]: bake_tf(o); place(o, f); body.append(o)
    glass = []
    for f in sorted(glob.glob(SRC + c["glass"])) if c.get("glass") else []:
        for o in [q for q in imp(f) if q.type == "MESH"]:
            bake_tf(o)
            if "door" in os.path.basename(f).lower(): place(o, f)
            glass.append(o)
    if c.get("glass2"):
        for o in [q for q in imp(SRC + c["glass2"]) if q.type == "MESH"]: bake_tf(o); glass.append(o)
    lights = []
    for f in c.get("lights", []):
        for o in [q for q in imp(SRC + f) if q.type == "MESH"]: bake_tf(o); lights.append(o)
    out = {"body": join(body, "body")}
    if glass: out["glass"] = join(glass, "glass")
    if lights: out["lights"] = join(lights, "lights")
    for wn, o in wheels.items():
        n = wn.lower(); out["wheel_" + ("F" if "front" in n or n.endswith(("fl", "fr")) else "R") + ("L" if "left" in n or n.endswith("l") else "R")] = o
    if arm: bpy.data.objects.remove(arm)
    for o in list(bpy.data.objects):
        if o.type == "EMPTY": bpy.data.objects.remove(o)
    # CARLA cars look along +x in the glTF export already turned to z up; stand the tyres on z = 0
    zmin = min((o.matrix_world @ Vector(v)).z for o in out.values() for v in o.bound_box)
    for o in out.values(): o.data.transform(Matrix.Translation((0, 0, -zmin)))
    return out
def material(m):
    """hook up the exported textures of one material from its parameter file; returns the parameter dict"""
    n = m.name.split(".")[0]; p = MI + n + ".mi.json"
    d = json.load(open(p)) if os.path.exists(p) else {}
    return d
