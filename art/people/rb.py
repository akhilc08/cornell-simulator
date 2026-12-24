"""Shared helpers for Rocketbox avatars in Blender: find files, import, make materials."""
import bpy, os, glob, math, sys, io, contextlib
from mathutils import Vector, Matrix
RB = os.path.expanduser('~/data/rocketbox/Assets')

def folder(name):
    r = glob.glob(f'{RB}/Avatars/*/{name}'); assert r, name; return r[0]
def tex(name, part, kind):
    """part body|head|opacity, kind color|normal|specular"""
    r = [f for f in glob.glob(f'{folder(name)}/Textures/*_{part}_{kind}.tga')]
    return sorted(r)[0] if r else None
@contextlib.contextmanager
def quiet():
    fd = os.dup(1); fe = os.dup(2); n = os.open(os.devnull, os.O_WRONLY); os.dup2(n, 1); os.dup2(n, 2)
    try: yield
    finally: os.dup2(fd, 1); os.dup2(fe, 2); os.close(fd); os.close(fe); os.close(n)
def import_fbx(path):
    before = set(bpy.data.objects)
    with quiet(): bpy.ops.wm.fbx_import(filepath=path)
    return [o for o in bpy.data.objects if o not in before]
def avatar(name):
    """Imports one avatar: (armature, mesh). Blender axes, metres, faces -Y."""
    new = import_fbx(glob.glob(f'{folder(name)}/Export/{name}.fbx')[0])
    arm = [o for o in new if o.type == 'ARMATURE'][0]; mesh = [o for o in new if o.type == 'MESH'][0]
    return arm, mesh
def material(name, part, rough=0.6):
    m = bpy.data.materials.new(f'{name}_{part}'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    def img(kind, nc):
        f = tex(name, part, kind)
        if not f: return None
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f, check_existing=True)
        if nc: n.image.colorspace_settings.name = 'Non-Color'
        return n
    c = img('color', False)
    if c: nt.links.new(c.outputs['Color'], b.inputs['Base Color'])
    if part == 'opacity' and c: nt.links.new(c.outputs['Alpha'], b.inputs['Alpha'])
    n = img('normal', True)
    if n:
        nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(n.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = rough
    return m
def dress(name, mesh):
    for i, s in enumerate(mesh.material_slots):
        part = 'body' if 'body' in s.material.name else 'head' if 'head' in s.material.name else 'opacity'
        s.material = material(name, part, 0.75 if part == 'body' else 0.5)
def stage(w, h, samples=48, sun=3.0, sky=(0.55, 0.65, 0.85), sky_strength=0.6):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.use_denoising = True
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    s.cycles.device = 'GPU'; s.render.resolution_x = w; s.render.resolution_y = h; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 92
    s.view_settings.view_transform = 'AgX'
    if not s.world: s.world = bpy.data.worlds.new('w')
    s.world.use_nodes = True; bg = s.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (*sky, 1); bg.inputs[1].default_value = sky_strength
    l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); l.data.energy = sun; l.data.angle = 0.01; l.rotation_euler = (math.radians(50), 0, math.radians(-35)); s.collection.objects.link(l)
    return s
def camera(pos, look, fov=30, ortho=None):
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.scene.collection.objects.link(c); c.location = pos
    c.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); c.data.angle = math.radians(fov); c.data.sensor_fit = 'VERTICAL'
    if ortho: c.data.type = 'ORTHO'; c.data.ortho_scale = ortho
    bpy.context.scene.camera = c; return c
def render(path):
    bpy.context.scene.render.filepath = path
    with quiet(): bpy.ops.render.render(write_still=True)
def args(): return sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
