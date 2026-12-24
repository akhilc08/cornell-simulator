"""Blender side: draw a built landmark with the project's materials. blender -b -P render.py -- job.json"""
import bpy, json, math, os, sys
import numpy as np
from mathutils import Matrix, Vector
J = json.load(open(sys.argv[sys.argv.index('--') + 1])); D = np.load(J['npz']); MAT = {m['id']: m for m in json.load(open(J['materials']))['materials']}; TEX = J.get('tex')
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
S.render.engine = 'CYCLES'; P = bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type = 'OPTIX'; P.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in P.devices]; C = S.cycles; C.device = 'GPU'; C.samples = J.get('spp', 64); C.use_adaptive_sampling = True; C.adaptive_threshold = .03; C.use_denoising = True; C.denoiser = 'OPENIMAGEDENOISE'; C.max_bounces = 5; C.diffuse_bounces = 3; C.glossy_bounces = 3; C.transmission_bounces = 2; C.sample_clamp_indirect = 4; S.render.use_persistent_data = True
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast' if 'AgX - Medium High Contrast' in [i.identifier for i in type(S.view_settings).bl_rna.properties['look'].enum_items] else 'None'; S.view_settings.exposure = J.get('ev', 0); S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 90


def N(t, k, **a):
    n = t.nodes.new(k)
    for q, v in a.items(): setattr(n, q, v)
    return n


def mesh(name, P, Nn, I, uv, cols):
    me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype('f4').ravel()); me.loops.add(I.size); me.loops.foreach_set('vertex_index', I.astype('i4').ravel()); me.polygons.add(len(I)); me.polygons.foreach_set('loop_start', np.arange(0, I.size, 3, dtype='i4')); me.polygons.foreach_set('use_smooth', np.ones(len(I), bool)); me.update(calc_edges=True)
    for k, v in uv.items(): me.uv_layers.new(name=k).data.foreach_set('uv', v[I.ravel()].astype('f4').ravel())
    for k, v in cols.items(): me.color_attributes.new(name=k, type='FLOAT_COLOR', domain='POINT').data.foreach_set('color', v.astype('f4').ravel())
    me.validate(); me.normals_split_custom_set_from_vertices(Nn.astype('f4')); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o


def img(path, data):
    i = bpy.data.images.load(path, check_existing=True); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return i


def material(m):
    """The project's texture set for this material if it exists, else a stand-in with the right colour, joints and relief."""
    t = bpy.data.materials.new(m['name']); t.use_nodes = True; n = t.node_tree; n.nodes.clear(); L = n.links.new; out = N(n, 'ShaderNodeOutputMaterial'); b = N(n, 'ShaderNodeBsdfPrincipled'); L(b.outputs[0], out.inputs[0]); uv = N(n, 'ShaderNodeUVMap', uv_map='uv'); vc = N(n, 'ShaderNodeVertexColor', layer_name='col'); mul = N(n, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mul.inputs[0].default_value = 1; b.inputs['Metallic'].default_value = m['metal']; b.inputs['Roughness'].default_value = m['rough']; b.inputs['Specular IOR Level'].default_value = .35
    f = {k: next((p for p in (f"{TEX}/{m['name']}/{k}.{e}" for e in ('png', 'jpg', 'webp')) if os.path.exists(p)), None) for k in ('color', 'normal', 'height', 'orh')} if TEX else {}
    mp = N(n, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / m['tile'][0], 1 / m['tile'][1], 1); L(uv.outputs[0], mp.inputs[0])
    if f.get('color'):
        c = N(n, 'ShaderNodeTexImage', image=img(f['color'], False)); L(mp.outputs[0], c.inputs[0]); L(c.outputs[0], mul.inputs[6])
        if f.get('normal'): x = N(n, 'ShaderNodeTexImage', image=img(f['normal'], True)); L(mp.outputs[0], x.inputs[0]); y = N(n, 'ShaderNodeNormalMap', uv_map='uv'); L(x.outputs[0], y.inputs[1]); L(y.outputs[0], b.inputs['Normal'])
        if f.get('orh'): x = N(n, 'ShaderNodeTexImage', image=img(f['orh'], True)); L(mp.outputs[0], x.inputs[0]); y = N(n, 'ShaderNodeSeparateColor'); L(x.outputs[0], y.inputs[0]); L(y.outputs[1], b.inputs['Roughness'])
    else:
        a = m['albedo']; no = N(n, 'ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 3; no.inputs['Detail'].default_value = 8; L(uv.outputs[0], no.inputs[0]); rp = N(n, 'ShaderNodeMapRange'); rp.inputs[3].default_value = .72; rp.inputs[4].default_value = 1.28; L(no.outputs[0], rp.inputs[0]); base = N(n, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); base.inputs[0].default_value = 1; base.inputs[6].default_value = (*a, 1); L(rp.outputs[0], base.inputs[7]); src = base.outputs[2]; hgt = no.outputs[0]; rel = max(.4, m['relief']) * .001
        if m['joints']:
            co = m.get('course') or (.3 if m['kind'] == 'wall' else .5); mo = m.get('module') or co * 2.1; br = N(n, 'ShaderNodeTexBrick', offset=.5, squash=1); br.inputs['Color1'].default_value = (.78, .8, .84, 1); br.inputs['Color2'].default_value = (1.2, 1.15, 1.05, 1); br.inputs['Mortar'].default_value = (.7, .68, .64, 1); br.inputs['Scale'].default_value = 1; br.inputs['Mortar Size'].default_value = .012 if co > .15 else .005; br.inputs['Mortar Smooth'].default_value = .4; br.inputs['Bias'].default_value = 0; br.inputs['Brick Width'].default_value = mo; br.inputs['Row Height'].default_value = co; L(uv.outputs[0], br.inputs[0]); q = N(n, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); q.inputs[0].default_value = 1; L(src, q.inputs[6]); L(br.outputs[0], q.inputs[7]); src = q.outputs[2]; h = N(n, 'ShaderNodeMath', operation='MULTIPLY_ADD'); L(br.outputs[1], h.inputs[0]); h.inputs[1].default_value = -1; L(no.outputs[0], h.inputs[2]); hgt = h.outputs[0]
        bp = N(n, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .8; bp.inputs['Distance'].default_value = min(.03, rel); L(hgt, bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal']); L(src, mul.inputs[6])
    # weathering: darker, streaky where the vertex value is high
    L(vc.outputs[0], mul.inputs[7]); dk = N(n, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); ge = N(n, 'ShaderNodeTexCoord'); st = N(n, 'ShaderNodeTexNoise'); mm = N(n, 'ShaderNodeMapping'); mm.inputs['Scale'].default_value = (5, 5, .6); L(ge.outputs['Object'], mm.inputs[0]); L(mm.outputs[0], st.inputs[0]); w = N(n, 'ShaderNodeMath', operation='MULTIPLY'); w0 = N(n, 'ShaderNodeMapRange'); w0.inputs[1].default_value = .35; w0.inputs[2].default_value = .9; L(vc.outputs[1], w0.inputs[0]); L(w0.outputs[0], w.inputs[0]); L(st.outputs[0], w.inputs[1]); L(w.outputs[0], dk.inputs[0]); L(mul.outputs[2], dk.inputs[6]); dk.inputs[7].default_value = (.36, .35, .32, 1); L(dk.outputs[2], b.inputs['Base Color']); return t


def glass():
    t = bpy.data.materials.new('glass'); t.use_nodes = True; n = t.node_tree; n.nodes.clear(); L = n.links.new; out = N(n, 'ShaderNodeOutputMaterial'); b = N(n, 'ShaderNodeBsdfPrincipled'); L(b.outputs[0], out.inputs[0]); b.inputs['Roughness'].default_value = .04; b.inputs['Specular IOR Level'].default_value = .9; g = N(n, 'ShaderNodeVertexColor', layer_name='g'); s = N(n, 'ShaderNodeSeparateColor'); L(g.outputs[0], s.inputs[0]); uv = N(n, 'ShaderNodeUVMap', uv_map='uv'); q = N(n, 'ShaderNodeUVMap', uv_map='size'); a = N(n, 'ShaderNodeSeparateXYZ'); c = N(n, 'ShaderNodeSeparateXYZ'); L(uv.outputs[0], a.inputs[0]); L(q.outputs[0], c.inputs[0])
    d = N(n, 'ShaderNodeMath', operation='DIVIDE'); L(a.outputs[1], d.inputs[0]); L(c.outputs[1], d.inputs[1]); e = N(n, 'ShaderNodeMath', operation='ADD'); L(d.outputs[0], e.inputs[0]); L(s.outputs[2], e.inputs[1]); h = N(n, 'ShaderNodeMath', operation='GREATER_THAN'); L(e.outputs[0], h.inputs[0]); h.inputs[1].default_value = 1; m = N(n, 'ShaderNodeMix', data_type='RGBA'); L(h.outputs[0], m.inputs[0]); m.inputs[6].default_value = (.018, .02, .022, 1); m.inputs[7].default_value = (.3, .28, .24, 1); L(m.outputs[2], b.inputs['Base Color']); return t


ids = sorted(set(D['M'].tolist())); o = mesh('opaque', D['P'], D['N'], D['I'], dict(uv=D['T']), dict(col=D['C']))
for i in ids: o.data.materials.append(material(MAT[i]))
o.data.polygons.foreach_set('material_index', np.searchsorted(ids, D['M'][D['I'][:, 0]]).astype('i4'))
if len(D['gI']): g = mesh('glass', D['gP'], D['gN'], D['gI'], dict(uv=D['gT'], size=D['gS']), dict(g=D['gC'])); g.data.materials.append(glass())
if J.get('ground'):
    G = np.load(J['ground']); e = mesh('ground', G['P'], G['N'], G['I'], dict(uv=G['P'][:, :2]), dict(col=np.ones((len(G['P']), 4)))); e.data.materials.append(material(dict(MAT[53], relief=3)))
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; n = W.node_tree; sky = N(n, 'ShaderNodeTexSky'); kinds = [i.identifier for i in sky.bl_rna.properties['sky_type'].enum_items]; sky.sky_type = next(k for k in ('MULTIPLE_SCATTERING', 'NISHITA', 'SINGLE_SCATTERING') if k in kinds); az, al = J.get('sun', [235, 32]); sky.sun_elevation = math.radians(al); sky.sun_rotation = math.radians(az); sky.sun_size = math.radians(.6); sky.sun_intensity = .9; bg = n.nodes.get('Background') or N(n, 'ShaderNodeBackground'); n.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = J.get('sky', .115); wo = n.nodes.get('World Output') or N(n, 'ShaderNodeOutputWorld'); n.links.new(bg.outputs[0], wo.inputs[0])
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam; cam.data.clip_start = .1; cam.data.clip_end = 5000
for v in J['views']:
    S.render.resolution_x, S.render.resolution_y = v['size']; p, q = Vector(v['pos']), Vector(v['look']); cam.location = p; cam.rotation_euler = (q - p).to_track_quat('-Z', 'Y').to_euler()
    if v.get('ortho'): cam.data.type = 'ORTHO'; cam.data.ortho_scale = v['ortho']
    else: cam.data.type = 'PERSP'; cam.data.sensor_fit = 'VERTICAL'; cam.data.angle = math.radians(v.get('fov', 45))
    S.render.filepath = v['out']; bpy.ops.render.render(write_still=True)
