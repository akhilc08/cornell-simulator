"""Contact sheet of avatars: body and head of each. blender -b -P sheet.py -- out_dir name name ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rb import *
out, *names = args(); os.makedirs(out, exist_ok=True)
for n in names:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = stage(360, 720, 32); arm, mesh = avatar(n); dress(n, mesh)
    f = bpy.data.objects.new('floor', bpy.data.meshes.new('floor')); f.data.from_pydata([(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [], [(0, 1, 2, 3)]); s.collection.objects.link(f)
    camera((-0.9, -5.2, 1.5), (0, 0, 0.93), 21); render(f'{out}/{n}_a.jpg')
    top = max(v.co.z for v in mesh.data.vertices); H = 1.7
    zs = [(mesh.matrix_world @ v.co).z for v in mesh.data.vertices]; H = max(zs)
    camera((-0.55, -1.5, H - 0.08), (0, -0.05, H - 0.17), 17); s.render.resolution_y = 360; render(f'{out}/{n}_b.jpg')
