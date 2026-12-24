"""Clay pictures of a surface, to judge the sculpture alone. Blender, on the forge:
   blender -b --factory-startup -P art/monuments/clay.py -- in.npz out.jpg "az,el,dist,zlook[,fov]" ... [--size 900x1100] [--seen] [--bronze color.png,normal.png,orm.png]"""
import bpy, sys, math, numpy as np
A = sys.argv[sys.argv.index('--') + 1:]; src, out = A[0], A[1]; views = [a for a in A[2:] if not a.startswith('--') and a[0] in '-0123456789' and ',' in a]; size = next((A[i + 1] for i, a in enumerate(A) if a == '--size'), '900x1100'); W, H = map(int, size.split('x'))
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; d = np.load(src); V, F = d['V'].astype('f4'), d['F'].astype('i4')
me = bpy.data.meshes.new('m'); me.from_pydata(V, [], F, shade_flat=False); me.validate(); me.update()
ob = bpy.data.objects.new('m', me); S.collection.objects.link(ob); m = bpy.data.materials.new('c'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.42, .40, .37, 1); b.inputs['Roughness'].default_value = .55; me.materials.append(m)
if '--seen' in A and 'seen' in d:
    a = me.attributes.new('seen', 'FLOAT_COLOR', 'POINT'); s = np.clip(d['seen'] / .03, 0, 1); a.data.foreach_set('color', np.c_[.42 + .4 * s, .4 * (1 - s), .37 * (1 - s), np.ones(len(s))].astype('f4').ravel()); n = m.node_tree.nodes.new('ShaderNodeAttribute'); n.attribute_name = 'seen'; m.node_tree.links.new(n.outputs['Color'], b.inputs['Base Color'])
sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 3.2; sun.angle = .02; so = bpy.data.objects.new('s', sun); S.collection.objects.link(so)
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .65, .8, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
S.render.engine = 'CYCLES'; P = bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type = 'OPTIX'; P.get_devices(); [setattr(q, 'use', q.type == 'OPTIX') for q in P.devices]; S.cycles.device = 'GPU' if any(q.type == 'OPTIX' for q in P.devices) else 'CPU'; S.cycles.samples = 48 if S.cycles.device == 'GPU' else 12; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = W, H; S.view_settings.view_transform = 'AgX'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; from mathutils import Vector; T = []
for i, v in enumerate(views):
    q = [float(x) for x in v.split(',')]; az, el, dist, zl = q[:4]; fov = q[4] if len(q) > 4 else 34; x0, y0 = q[5:7] if len(q) > 6 else (0, 0); a, e = math.radians(az), math.radians(el); t = Vector((x0, y0, zl)); cam.location = t + Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * dist; cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(fov); cam.data.sensor_fit = 'VERTICAL'
    r = a + math.radians(-52); so.rotation_euler = Vector((-math.sin(r), -math.cos(r), -.85)).to_track_quat('-Z', 'Y').to_euler(); f = f'/tmp/clay_{i}.png' if False else out + f'.{i}.png'; S.render.filepath = f; S.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); T.append(f)
im = []
for f in T: k = bpy.data.images.load(f); a = np.empty(len(k.pixels), 'f4'); k.pixels.foreach_get(a); im.append(a.reshape(H, W, 4))
R = np.concatenate(im, 1); o = bpy.data.images.new('o', R.shape[1], R.shape[0]); o.pixels.foreach_set(R.ravel()); o.filepath_raw = out; o.file_format = 'JPEG'; o.save(); import os; [os.remove(f) for f in T]
