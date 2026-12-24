"""Prints what is inside a Rocketbox FBX: meshes, bones, materials, animation range. blender -b -P inspect_fbx.py -- file.fbx ..."""
import bpy, sys
from mathutils import Vector
for f in sys.argv[sys.argv.index('--') + 1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.wm.fbx_import(filepath=f)
    except Exception as e:
        print('new importer failed', e); bpy.ops.import_scene.fbx(filepath=f)
    print('=====', f, 'unit', bpy.context.scene.unit_settings.scale_length, 'fps', bpy.context.scene.render.fps)
    for o in bpy.data.objects:
        print(o.type, o.name, 'parent', o.parent and o.parent.name, 'loc', [round(v, 3) for v in o.location], 'rot', [round(v, 3) for v in o.rotation_euler], 'scale', [round(v, 4) for v in o.scale])
        if o.type == 'MESH':
            m = o.data; bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            print('  verts', len(m.vertices), 'tris', sum(len(p.vertices) - 2 for p in m.polygons), 'uv', [u.name for u in m.uv_layers], 'mats', [s.material and s.material.name for s in o.material_slots], 'shapekeys', m.shape_keys and len(m.shape_keys.key_blocks))
            print('  bbox', [round(min(b[i] for b in bb), 3) for i in range(3)], [round(max(b[i] for b in bb), 3) for i in range(3)])
            for i, s in enumerate(o.material_slots): print('   mat', i, s.material.name, 'faces', sum(1 for p in m.polygons if p.material_index == i))
        if o.type == 'ARMATURE':
            print('  bones', len(o.data.bones))
            for b in o.data.bones: print('   ', b.name, '<', b.parent.name if b.parent else None, [round(v, 3) for v in (o.matrix_world @ b.head_local)], [round(v, 3) for v in (o.matrix_world @ b.tail_local)])
    for a in bpy.data.actions: print('action', a.name, a.frame_range[:], 'slots', len(a.slots) if hasattr(a, 'slots') else '')
