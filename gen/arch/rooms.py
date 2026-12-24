"""The rooms behind the windows, built and path-traced in Blender. Seen from outside through the open front: x to the right, y into the room, z up.
The camera stands one room depth in front of the glass line, so the front frame fills the picture and the back wall its middle half: core/arch/room.ts undoes exactly this.
  blender -b --factory-startup -P gen/arch/rooms.py -- [--only a,b] [--res 768] [--spp 256] [--out DIR]
Two pictures per room: daylight through its window (radiance for 1 unit of light on the outside of the pane) and its own lamps. Furniture: Poly Haven (CC0), the rest is made here."""
import bpy, sys, os, math, random, json
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; opt = lambda k, d: type(d)(A[A.index('--'+k)+1]) if '--'+k in A else d
RES, SPP, ONLY, OUT = opt('res', 768), opt('spp', 256), opt('only', ''), os.path.expanduser(opt('out', '~/scratch/archshader/rooms')); os.makedirs(OUT, exist_ok=True)
PH, TEX = os.path.expanduser('~/data/models/ph'), os.path.expanduser('~/data/tex/ph'); sc = bpy.context.scene; R = random.Random(1); LAMPS = []; MATS = {}; LIB = {}

# ---------- materials
def srgb(h): h = h.lstrip('#'); return [((c/12.92) if c <= .04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2], 16)/255 for i in (0, 2, 4))]
def mat(col, rough=.7, metal=0, tex=None, scale=1., bump=0, k=1.):
    key = (str(col), rough, metal, tex, scale); 
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('m'); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; c = srgb(col) if isinstance(col, str) else col; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if tex:
        t = n.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{TEX}/{tex}/col.jpg', check_existing=True); t.projection = 'BOX'; t.projection_blend = .2; g = n.nodes.new('ShaderNodeNewGeometry'); s = n.nodes.new('ShaderNodeVectorMath'); s.operation = 'SCALE'; s.inputs[3].default_value = 1/scale
        x = n.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*[v*k for v in c], 1); n.links.new(g.outputs['Position'], s.inputs[0]); n.links.new(s.outputs[0], t.inputs[0]); n.links.new(t.outputs[0], x.inputs[6]); n.links.new(x.outputs[2], b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = (*c, 1)
    MATS[key] = m; return m
def glow(col=(1, 1, 1), power=10., base=.8):
    m = bpy.data.materials.new('glow'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (base, base, base*.95, 1); b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = 0; LAMPS.append((b.inputs['Emission Strength'], power)); return m
WHITE, CREAM = mat('#e9e6de', .9), mat('#e4dcc6', .9); OAK = lambda: mat((1, .95, .85), .45, tex='oak_veneer_01', scale=1.6); FLOORW = lambda: mat((.8, .62, .45), .35, tex='wood_planks_grey', scale=2.2); WOODD = mat('#4a2f1f', .45); WOODM = mat('#7a5232', .45); BLACK = mat('#1b1b1c', .4); STEEL = mat('#9a9c9e', .35, .8); GREY = mat('#77797b', .6); CONC = lambda: mat((1, 1, 1), .6, tex='granular_concrete', scale=2.5)

# ---------- shapes
def link(o): sc.collection.objects.link(o); return o
def box(x0, y0, z0, x1, y1, z1, m, bevel=0.):
    me = bpy.data.meshes.new('b'); v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(m); o = link(bpy.data.objects.new('b', me))
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3
    return o
def cyl(x, y, z0, z1, r0, m, r1=None, n=24):
    r1 = r0 if r1 is None else r1; me = bpy.data.meshes.new('c'); v = [(x+r*math.cos(a), y+r*math.sin(a), z) for r, z in ((r0, z0), (r1, z1)) for a in [2*math.pi*i/n for i in range(n)]]; me.from_pydata(v, [], [(i, (i+1) % n, (i+1) % n+n, i+n) for i in range(n)]+[tuple(range(n))[::-1], tuple(range(n, 2*n))]); me.materials.append(m)
    for p in me.polygons[:n]: p.use_smooth = True
    return link(bpy.data.objects.new('c', me))
def ball(x, y, z, r, m, n=20, q=10):
    me = bpy.data.meshes.new('s'); v = [(x+r*math.cos(2*math.pi*i/n)*math.sin(math.pi*j/q), y+r*math.sin(2*math.pi*i/n)*math.sin(math.pi*j/q), z+r*math.cos(math.pi*j/q)) for j in range(q+1) for i in range(n)]; me.from_pydata(v, [], [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(q) for i in range(n)]); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return link(bpy.data.objects.new('s', me))
def rod(a, b, r, m): a, b = Vector(a), Vector(b); o = cyl(0, 0, 0, (b-a).length, r, m, n=10); o.matrix_world = Matrix.Translation(a) @ (b-a).to_track_quat('Z', 'Y').to_matrix().to_4x4(); return o
def ph(name, x, y, z=0, rot=0, s=1., pick=None):
    """a Poly Haven model with its origin at x, y, z; rot in degrees; fronts face the window at 0"""
    if name not in LIB:
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{PH}/{name}/{name}.gltf'); new = [o for o in bpy.data.objects if o not in before]; bpy.context.view_layer.update(); LIB[name] = [(o.data, o.matrix_world.copy(), o.name) for o in new if o.type == 'MESH']; [setattr(d, 'use_fake_user', True) for d, *_ in LIB[name]]
        for o in new: bpy.data.objects.remove(o)
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Scale(s, 4)
    for d, m, n in LIB[name]:
        if pick is None or pick in n: o = link(bpy.data.objects.new(name, d)); o.matrix_world = M @ m
BOOK = [mat(c, .6) for c in ('#6b1f1f', '#23364f', '#2f4a35', '#7a6a4a', '#3b2a22', '#8a8478', '#511d2f', '#26454a', '#a08a5a', '#1f1f24', '#6e4a2a', '#c9c2b0', '#4c5a2f', '#9c3b24')]
HEAP = {}                                                                   # many small boxes, one mesh per material
def heap(m, v, f): q = HEAP.setdefault(m.name, (m, [], [])); k = len(q[1]); q[1].extend(v); q[2].extend(tuple(i+k for i in g) for g in f)
def flush():
    for m, v, f in HEAP.values(): me = bpy.data.meshes.new('heap'); me.from_pydata(v, [], f); me.materials.append(m); link(bpy.data.objects.new('heap', me))
    HEAP.clear()
def books(p0, p1, z, h, d, side=1, fill=.93):
    """a row of books from p0 to p1 (x, y), h = clear height, d = depth to the back, side = which way the spines face (+1 left of the direction)"""
    p0, p1 = Vector(p0), Vector(p1); L = (p1-p0).length; u = (p1-p0)/L; n = Vector((-u.y, u.x))*side; t = 0.
    while t < L*fill:
        w = R.uniform(.018, .055); hh = h*R.uniform(.62, .92); dd = d*R.uniform(.7, .95)
        if R.random() < .05: t += R.uniform(.05, .2); continue
        a = p0+u*t; q = [a, a+u*(w*.94), a+u*(w*.94)-n*dd, a-n*dd]; heap(R.choice(BOOK), [(*c, z) for c in q]+[(*c, z+hh) for c in q], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]); t += w
def bookcase(x, y, w, h, d, face, m=None, rows=6, fill=.93):
    """standing on the floor; (x, y) = lower left corner of its plan; face: S (towards the window), E, W"""
    m = m or WOODM; along = w if face == 'S' else w; X1, Y1 = (x+w, y+d) if face == 'S' else (x+d, y+w); t = .025
    if face == 'S': box(x, y+d-.015, 0, X1, Y1, h, m); [box(a, y, 0, a+t, Y1, h, m) for a in (x, X1-t)]
    else: bx = X1-.015 if face == 'W' else x; box(bx, y, 0, bx+.015, Y1, h, m); [box(x, a, 0, X1, a+t, h, m) for a in (y, Y1-t)]
    for i in range(rows+1):
        z = .06+(h-.09)*i/rows; box(x, y, z, X1, Y1, z+.025, m)
        if i < rows:
            c = (h-.09)/rows-.03
            if face == 'S': books((X1-t-.01, y+.03), (x+t, y+.03), z+.025, c, d*.8, 1, fill)
            elif face == 'E': books((X1-.03, Y1-t-.01), (X1-.03, y+t), z+.025, c, d*.8, 1, fill)
            else: books((x+.03, y+t), (x+.03, Y1-t-.01), z+.025, c, d*.8, 1, fill)
def monitor(x, y, z, rot=0, w=.56, on=None): 
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, 'Z')
    for o in (box(-w/2, 0, .12, w/2, .03, .12+w*.6, BLACK, .004), box(-w/2+.012, -.002, .135, w/2-.012, .001, .105+w*.6, on or mat('#0c0e12', .15)), box(-.03, .02, 0, .03, .05, .2, BLACK), box(-.12, -.07, 0, .12, .1, .012, BLACK)): o.matrix_world = M
def paper(x, y, z, n=6):
    for i in range(n): o = box(-.105, -.15, 0, .105, .15, R.uniform(.002, .05), mat('#ece9df', .9)); o.location = (x+R.uniform(-.35, .35), y+R.uniform(-.18, .18), z); o.rotation_euler[2] = R.uniform(-.4, .4)
def table(x0, y0, x1, y1, h=.74, top=None, legs=None, t=.035):
    top = top or OAK(); legs = legs or BLACK; box(x0, y0, h-t, x1, y1, h, top, .004)
    for a in (x0+.06, x1-.06):
        for b in (y0+.06, y1-.06): box(a-.02, b-.02, 0, a+.02, b+.02, h-t, legs)
def door(x, y, face='S', w=.92, h=2.1, m=None, glass=True):
    m = m or WOODM; fr = mat('#d9d4c6', .6)
    if face == 'S':
        box(x-.09, y-.03, 0, x, y+.02, h+.09, fr); box(x+w, y-.03, 0, x+w+.09, y+.02, h+.09, fr); box(x-.09, y-.03, h, x+w+.09, y+.02, h+.09, fr); box(x, y-.015, 0, x+w, y+.02, h, m); box(x+w-.12, y-.06, 1.0, x+w-.05, y-.02, 1.03, STEEL)
        if glass: box(x+w-.3, y-.018, 1.1, x+w-.17, y-.012, 1.75, mat('#20262b', .1))
    else:
        s = -1 if face == 'W' else 1; X = lambda a, b: (min(x+s*a, x+s*b), max(x+s*a, x+s*b))
        for a, b, z0, z1 in ((y-.09, y, 0, h+.09), (y+w, y+w+.09, 0, h+.09), (y-.09, y+w+.09, h, h+.09)): q = X(-.02, .03); box(q[0], a, z0, q[1], b, z1, fr)
        q = X(-.02, .015); box(q[0], y, 0, q[1], y+w, h, m)
def picture(x, y, z, w, h, face='S', col=None, frame=None):
    c = col or R.choice(['#6d7f8c', '#b08a5a', '#41586b', '#8c4f3c', '#c7bda5', '#4b6348']); frame = frame or BLACK
    if face == 'S': box(x-w/2, y-.03, z-h/2, x+w/2, y-.002, z+h/2, frame); box(x-w/2+.025, y-.033, z-h/2+.025, x+w/2-.025, y-.028, z+h/2-.025, mat(c, .5))
    else: s = -1 if face == 'W' else 1; a, b = sorted((x+s*.002, x+s*.03)); box(a, y-w/2, z-h/2, b, y+w/2, z+h/2, frame); a, b = sorted((x+s*.028, x+s*.033)); box(a, y-w/2+.025, z-h/2+.025, b, y+w/2-.025, z+h/2-.025, mat(c, .5))
def posters(x, y0, y1, face, n):
    for i in range(n): y = y0+(y1-y0)*(i+.5)/n; picture(x, y, 1.6+R.uniform(-.15, .2), R.uniform(.35, .6), R.uniform(.45, .85), face, R.choice(['#b5412f', '#2c5d8f', '#e0c23a', '#2f7f63', '#d8d3c5', '#3a2f55', '#d9803a']), mat('#e8e6e0', .6))
def globe(x, y, z, H, r=.14, p=14): ball(x, y, z, r, glow(power=p)); rod((x, y, z+r), (x, y, H), .008, mat('#7a6a45', .4, .7))
def troffers(W, D, H, nx, ny, w=.58, l=1.18, p=16, grid=True):
    if grid:
        g = mat('#d2d0ca', .8)
        for i in range(int(W/.6)+1): box(i*.6-.012, 0, H-.006, i*.6+.012, D, H+.01, g)
        for j in range(int(D/.6)+1): box(0, j*.6-.012, H-.006, W, j*.6+.012, H+.01, g)
    for i in range(nx):
        for j in range(ny): x, y = W*(i+.5)/nx, D*(j+.5)/ny; box(x-w/2, y-l/2, H-.02, x+w/2, y+l/2, H+.02, glow(power=p), .002)
def linear(x0, y0, x1, y1, z, H, p=18): 
    box(min(x0, x1)-.05, min(y0, y1)-.05, z, max(x0, x1)+.05, max(y0, y1)+.05, z+.03, glow(power=p)); box(min(x0, x1)-.06, min(y0, y1)-.06, z+.03, max(x0, x1)+.06, max(y0, y1)+.06, z+.09, mat('#cfd0cf', .5))
    for t in (.15, .85): rod((x0+(x1-x0)*t, y0+(y1-y0)*t, z+.09), (x0+(x1-x0)*t, y0+(y1-y0)*t, H), .005, STEEL)
def floorlamp(x, y, p=22): cyl(x, y, 0, .03, .15, BLACK); rod((x, y, .03), (x, y, 1.45), .012, BLACK); cyl(x, y, 1.42, 1.72, .2, glow((1, .86, .66), p), .14)
def tablelamp(x, y, z, p=22, c='#7b4a34'): cyl(x, y, z, z+.26, .07, mat(c, .4), .035); cyl(x, y, z+.26, z+.48, .15, glow((1, .86, .66), p), .1)
def chairs(name, pts): 
    for x, y, r in pts: ph(name, x+R.uniform(-.05, .05), y+R.uniform(-.05, .05), 0, r+R.uniform(-9, 9))
def radiator(W): 
    for i in range(int((W-1.2)/.07)): box(.6+i*.07, .08, .12, .6+i*.07+.05, .2, .62, mat('#d8d5cb', .5), .01)
def bed(x0, y0, x1, y1, z=.42, c='#5a6b83'):
    box(x0, y0, z-.2, x1, y1, z, WHITE, .05); box(x0-.02, y0+.55 if y1-y0 > 1.6 else y0, z-.12, x1+.02, y1+.01, z+.06, mat(c, .95), .06)
    lx = x1-x0 < y1-y0
    for i in range(2 if (x1-x0 if lx else y1-y0) > 1.2 else 1): (box(x0+.08+i*.7, y0+.06, z, x0+.7+i*.7, y0+.46, z+.14, WHITE, .06) if lx else box(x0+.06, y0+.08+i*.7, z, x0+.46, y0+.7+i*.7, z+.14, WHITE, .06))

# ---------- shell
def shell(W, H, D, wall, floor, ceil=None, left=None, right=None, back=None, win=None, skirt=True):
    t = .1; box(-t, -.02, -t, W+t, D+t, 0, floor); box(-t, -.02, H, W+t, D+t, H+t, ceil or WHITE); box(-t, 0, 0, 0, D, H, left or wall); box(W, 0, 0, W+t, D, H, right or wall); box(-t, D, 0, W+t, D+t, H, back or wall)
    if skirt: s = mat('#cfc9b8', .6); box(0, 0, 0, .015, D, .12, s); box(W-.015, 0, 0, W, D, .12, s); box(0, D-.015, 0, W, D, .12, s)
    x0, x1, z0, z1 = win                                                    # the wall with the window: light sees it, the camera does not
    for q in ((-t, -.1, -t, x0, 0, H+t), (x1, -.1, -t, W+t, 0, H+t), (x0, -.1, -t, x1, 0, z0), (x0, -.1, z1, x1, 0, H+t)): o = box(*q, wall); o.visible_camera = False
    return W, H, D

def home_living():
    W, H, D = shell(4.6, 2.6, 4.8, mat('#d9cfb9', .9), FLOORW(), win=(1.2, 3.4, .75, 2.2)); box(1.0, 1.2, 0, 3.7, 3.4, .015, mat('#7d3b32', .98)); box(1.15, 1.35, .004, 3.55, 3.25, .018, mat('#b59a78', .98)); ph('sofa_03', 2.2, D-.6); ph('CoffeeTable_01', 2.3, 2.5); ph('mid_century_lounge_chair', 1.0, 1.7, 0, 60); bookcase(W-.34, 1.4, 1.4, 1.9, .32, 'W'); floorlamp(3.95, D-.45); tablelamp(.45, D-.5, .56); ph('side_table_01', .45, D-.45)
    ph('fancy_picture_frame_01', 2.2, D-.01, 1.65, s=1.5); ph('hanging_picture_frame_03', 3.1, D-.01, 1.7); ph('potted_plant_01', .5, .7); picture(0, 2.6, 1.6, .7, .5, 'E'); paper(2.3, 2.5, .53, 3); ph('modern_wooden_cabinet', 0.32, 3.0, 0, 90, .8); ph('television_02', .34, 3.0, .54, 90, 1.5)
def home_bed():
    W, H, D = shell(3.8, 2.5, 4.0, mat('#b9c3c4', .9), FLOORW(), win=(1.1, 2.7, .8, 2.1)); bed(1.55, 1.7, 3.1, 3.75, .5, '#c9b9a0'); 
    box(1.5, D-.12, 0, 3.15, D-.04, 1.15, WOODD, .02); ph('ClassicNightstand_01', 1.15, D-.3); tablelamp(1.15, D-.3, .7, 26, '#d0c8b8'); box(.05, 2.2, 0, .65, D-.1, 2.1, mat('#e5e1d6', .5), .01); box(.66, 3.0, .3, .67, 3.02, 1.9, BLACK); ph('hanging_picture_frame_02', 2.3, D-.01, 1.7, s=1.3); box(.9, .8, 0, 2.6, 2.0, .015, mat('#d7cdbb', .98)); ph('ArmChair_01', 3.2, .95, 0, -120, .9); ph('potted_plant_02', .4, .6); globe(1.9, 2.0, H-.2, H, .17, 5)
def home_kitchen():
    W, H, D = shell(4.2, 2.6, 4.2, mat('#e2dbc4', .85), mat((1, .9, .8), .4, tex='slate_floor_02', scale=2), win=(1.2, 2.8, 1.0, 2.1)); cab = mat('#e9e7df', .45); top = mat('#3a3733', .25)
    for i in range(6): 
        x = .02+i*.6
        if i != 3: box(x+.004, D-.6, .1, x+.592, D-.02, .88, cab, .004); box(x+.27, D-.615, .78, x+.33, D-.6, .8, STEEL)
        if i != 3: box(x+.004, D-.36, 1.42, x+.592, D-.02, 2.15, cab, .004)
    box(0, D-.63, .88, 1.82, D, .92, top); box(2.42, D-.63, .88, 3.62, D, .92, top); ph('electric_stove', 2.12, D-.32, 0, 0, 1.08); box(1.85, D-.4, 1.55, 2.4, D, 1.75, STEEL); box(3.62, D-.72, 0, W-.02, D-.02, 1.85, mat('#d8dadb', .3, .3), .02); box(0, D-.012, .92, W, D, 1.42, mat('#c9d3cc', .25)); ph('vintage_microwave', .5, D-.35, .92, 0, .8); ph('ceramic_vase_01', 3.1, D-.3, .92); ph('wooden_bookshelf_worn', .3, 2.2, 0, 90, .75)
    ph('round_wooden_table_01', 2.2, 1.7, 0, 0, .8); chairs('painted_wooden_chair_01', [(2.2, 2.55, 0), (1.35, 1.7, 90), (3.05, 1.7, -90)]); cyl(2.2, 1.7, 1.62, 1.84, .24, glow((1, .9, .74), 26), .05); rod((2.2, 1.7, 1.84), (2.2, 1.7, H), .006, BLACK); picture(W, 2.3, 1.6, .5, .6, 'W'); ph('ceramic_vase_02', 2.25, 1.72, .8, s=.7)
def dorm_room():
    W, H, D = shell(3.6, 2.7, 4.8, mat('#e3dfd2', .9), mat('#4a5260', .98), win=(1.0, 2.6, .85, 2.3)); w = OAK()
    for a in (.06, .98): 
        for b in (1.3, 3.35): box(a-.03, b-.03, 0, a+.03, b+.03, 2.0, w)
    box(.03, 1.27, 1.42, 1.01, 3.38, 1.52, w); bed(.06, 1.32, .98, 3.34, 1.72, '#8d2f34'); box(.95, 1.3, 1.62, .99, 3.36, 1.72, w); table(.05, 1.5, .75, 3.0, .75, w); ph('SchoolChair_01', 1.05, 2.3, 0, 90); monitor(.3, 2.2, .75, 90); tablelamp(.25, 1.75, .75, 16); books((.62, 2.95), (.12, 2.95), .75, .3, .2)
    table(W-.72, .5, W-.04, 1.9, .75, w); ph('SchoolChair_01', W-1.05, 1.2, 0, -90); ph('desk_lamp_arm_01', W-.3, .75, .84, 200); ball(W-.38, .95, 1.4, .05, glow((1, .85, .65), 60)); paper(W-.4, 1.4, .75, 5); posters(W, 1.6, 3.6, 'W', 4); posters(0, 1.4, 3.2, 'E', 3); box(W-.62, 3.6, 0, W-.02, D-.05, 1.95, w, .01); door(1.5, D, m=OAK()); box(2.6, D-.5, 0, 3.0, D-.1, .5, GREY)
    for i in range(26): t = i/25; ball(W-.05, .4+3.2*t, 2.35-.14*math.sin(t*math.pi*4)**2, .012, glow((1, .8, .5), 60))
    box(W/2-.3, 2.2, H-.05, W/2+.3, 2.8, H, glow(power=7)); ph('potted_plant_04', W-.25, 1.75, .75); ph('cardboard_box_01', 1.2, 4.3)
def dorm_lounge():
    W, H, D = shell(6.5, 3.0, 6.0, mat('#cfc6b0', .9), mat('#59483c', .98), win=(1.0, 5.5, .5, 2.6), back=mat('#7d2f2b', .9)); ph('sofa_02', 2.0, D-.75, 0, 0, 1.15); ph('sofa_02', .75, 3.4, 0, 90, 1.15); ph('ArmChair_01', 3.7, 3.4, 0, -80); ph('modern_coffee_table_01', 2.2, 3.7, 0, 90, 1.2); table(4.4, 1.4, 5.9, 2.4, .74); chairs('dining_chair_02', [(4.7, 2.75, 0), (5.5, 2.75, 0), (4.7, 1.1, 180), (5.6, 1.05, 180)])
    box(4.3, D-.05, 1.2, 5.7, D-.01, 2.0, mat('#0b0c0f', .1)); ph('modern_wooden_cabinet', 5.0, D-.3, 0, 0, .8); door(W, 3.6, 'W'); picture(2.0, D, 1.8, 1.4, .7, col='#cbb893'); ph('potted_plant_01', 6.1, .7, 0, 0, 1.1); picture(0, 2.0, 1.6, 1.2, .9, 'E', '#a98d5c'); ph('throw_pillows_01', 2.4, D-.8, .42, 0, .6); [cyl(x, y, H-.02, H, .11, glow(power=26)) for x in (1.1, 2.7, 4.3, 5.6) for y in (1.3, 3.1, 4.9)]
def office_prof():
    W, H, D = shell(3.6, 3.2, 5.0, mat('#d8d2bd', .9), FLOORW(), win=(1.0, 2.6, .8, 2.7)); bookcase(.02, 1.2, 1.3, 2.4, .32, 'E'); bookcase(.02, 2.52, 1.3, 2.4, .32, 'E'); bookcase(.1, D-.36, 1.15, 2.4, .34, 'S'); bookcase(1.27, D-.36, 1.15, 2.4, .34, 'S'); door(2.6, D, w=.85, m=OAK()); box(1.3, 1.9, 0, 3.0, 3.6, .015, mat('#5c2a26', .98))
    table(1.5, 1.2, 3.1, 2.05, .76, WOODD, WOODD); box(1.55, 1.25, .1, 1.95, 2.0, .72, WOODD); box(2.65, 1.25, .1, 3.05, 2.0, .72, WOODD); paper(2.0, 1.6, .76, 9); paper(2.6, 1.7, .76, 9); monitor(2.75, 1.45, .76, 160, .5); tablelamp(1.7, 1.45, .76, 18, '#2c4634'); ph('GreenChair_01', 2.3, 2.6, 0, 0); ph('dining_chair_02', 3.1, 3.6, 0, -70); ph('fancy_picture_frame_01', W-.01, 2.6, 1.8, 90+180, 1.2); picture(W, 3.6, 1.8, .5, .7, 'W', '#b9ad8f'); ph('potted_plant_02', .5, .55, 0, 0, .9); globe(1.8, 1.7, 2.5, H, .16, 17); globe(1.8, 3.5, 2.5, H, .16, 17); ph('marble_bust_01', .7, D-.3, 2.42, s=.9)
    for i in range(5): books((1.2-i*.02, 4.0), (1.2-i*.02, 4.4), i*.2, .2, .3)
def office_modern():
    W, H, D = shell(3.6, 2.8, 4.6, mat('#dfe0dc', .85), mat('#63676b', .98), win=(.4, 3.2, .8, 2.5)); troffers(W, D, H, 1, 2); ph('metal_office_desk', 1.15, 2.7, 0, 0, .95); ph('modern_arm_chair_01', 1.2, 3.35, 0, 0); monitor(.75, 2.75, .75, 170); monitor(1.4, 2.78, .75, 190); paper(1.75, 2.6, .75, 5); chairs('SchoolChair_01', [(2.6, 1.9, 200), (3.0, 2.7, -100)])
    [box(W-.5, 3.2+i*.45, 0, W-.03, 3.62+i*.45, 1.32, mat('#8b8f92', .45, .3), .006) for i in range(2)]; [box(W-.51, 3.2+i*.45, z, W-.5, 3.62+i*.45, z+.01, BLACK) for i in range(2) for z in (.33, .66, .99)]; box(.9, D-.03, 1.0, 2.5, D-.005, 2.0, mat('#eef0f0', .15)); [rod((R.uniform(1, 2.4), D-.034, R.uniform(1.1, 1.9)),)*1 if 0 else rod((x, D-.034, z), (x+R.uniform(.05, .3), D-.034, z+R.uniform(-.06, .06)), .004, mat(R.choice(['#1d3a8a', '#a02020', '#202020']), .5)) for x in [1.0+.28*i for i in range(5)] for z in (1.25, 1.45, 1.62, 1.8)]
    door(2.65, D, w=.88); picture(0, 2.2, 1.6, .8, .6, 'E'); ph('potted_plant_04', 1.95, 2.45, .75); ph('Shelf_01', .3, 1.2, 0, 90, .85); ph('boombox', W-.27, 3.6, 1.32, -90, .6)
def open_office():
    W, H, D = shell(8, 3.0, 9, mat('#dcdcd6', .85), mat('#54595f', .98), win=(.1, 7.9, .1, 2.9), left=mat('#3f6a78', .85)); troffers(W, D, H, 4, 4, p=15); sc_ = mat('#7f8a90', .95)
    for j, y in enumerate((1.6, 3.9, 6.2)):
        for i, x in enumerate((.9, 2.5, 4.7, 6.3)):
            table(x-.75, y, x+.75, y+.7, .74, mat('#d9d4c8', .4)); box(x-.75, y+.7, .3, x+.75, y+.74, 1.25, sc_); monitor(x+R.uniform(-.15, .15), y+.45, .74, R.uniform(-15, 15), .6, glow((.55, .7, 1), 4) if R.random() < .5 else None); ph('SchoolChair_01', x+R.uniform(-.2, .2), y-.35, 0, 180+R.uniform(-30, 30)); paper(x+.4, y+.3, .74, 2)
            if R.random() < .4: ph('potted_plant_04', x-.6, y+.55, .74)
    for x in (3.6,): box(x-.2, 4.6, 0, x+.2, 5.0, H, WHITE)
    door(5.5, D); box(1.0, D-.03, 1.0, 3.6, D-.005, 2.1, mat('#eef0f0', .15)); ph('potted_plant_01', 7.5, .6, 0, 0, 1.2); ph('potted_plant_02', .5, 5.6)
def classroom():
    W, H, D = shell(8, 3.3, 7, mat('#d9d6c4', .9), mat((.9, .8, .65), .35, tex='slate_floor_03', scale=2.4), win=(.8, 7.2, .9, 2.9), right=mat('#c9c5b0', .9)); box(W-.03, 1.3, .95, W, 5.7, 2.2, mat('#26382f', .6)); box(W-.05, 1.25, .9, W, 5.75, .95, OAK())
    for j in range(5):
        for i in range(6): x, y = 1.0+i*.92, 1.1+j*1.12; ph('SchoolDesk_01', x+.35, y, 0, 90+R.uniform(-5, 5), .88); ph('SchoolChair_01', x-.18, y+R.uniform(-.05, .05), 0, 90+R.uniform(-12, 12), .9)
    [linear(x, .8, x, D-.8, 2.75, H, 20) for x in (1.6, 4.0, 6.4)]; table(W-1.4, 5.0, W-.7, 6.3, .8, WOODM); door(1.0, D); picture(4.6, D, 1.7, 2.2, 1.1, col='#b98f58', frame=OAK()); [picture(3.8+i*.42, D-.03, 1.7+R.uniform(-.2, .2), .28, .36, col=R.choice(['#e9e6de', '#e2d27a', '#a8c4d8']), frame=WHITE) for i in range(5)]; ph('wall_clock', 6.5, D-.01, 2.5, s=1.3); picture(0, 3.5, 1.8, 1.6, 1.0, 'E', '#7fa0a8')
def seminar():
    W, H, D = shell(6, 3.1, 5.5, mat('#d4cfc0', .9), mat('#6a5d52', .98), win=(.7, 5.3, .8, 2.7), back=mat('#8a9a94', .9)); table(1.3, 1.9, 4.7, 3.5, .75, OAK(), BLACK, .05); chairs('modern_arm_chair_01', [(1.8+i*.8, 3.95, 0) for i in range(4)]+[(1.8+i*.8, 1.45, 180) for i in range(4)]+[(.8, 2.7, 90), (5.2, 2.7, -90)])
    box(1.6, D-.03, .95, 4.4, D-.005, 2.15, mat('#eef0f0', .15)); [rod((x, D-.034, z), (x+R.uniform(.05, .4), D-.034, z+R.uniform(-.1, .1)), .005, mat(R.choice(['#1d3a8a', '#a02020', '#202020']), .5)) for x in [1.75+.4*i for i in range(6)] for z in (1.2, 1.45, 1.75, 1.95)]; door(5.0, D, w=.85); [linear(1.4, y, 4.6, y, 2.45, H, 20) for y in (2.2, 3.3)]; paper(2.6, 2.6, .75, 4); paper(3.7, 2.8, .75, 4); ph('classic_laptop', 3.0, 2.3, .75, 180, .7); picture(0, 2.7, 1.7, 1.1, .8, 'E'); picture(W, 2.7, 1.7, 1.1, .8, 'W'); ph('potted_plant_01', .5, D-.5)
def lab():
    W, H, D = shell(7, 3.3, 8, mat('#e4e5df', .7), mat('#9a9d98', .3), win=(.6, 6.4, .9, 3.0)); troffers(W, D, H, 2, 3, p=19); top, cab = mat('#1f2123', .2), mat('#d8cfb8', .5); bott = [mat(c, .12) for c in ('#6b3a14', '#e6ecec', '#2c5aa0', '#d9e4e0', '#8f1f1f', '#e8e2c8', '#30803f')]
    for x in (1.7, 4.9):
        box(x-.7, 1.4, .1, x+.7, 6.0, .88, cab); box(x-.75, 1.35, .88, x+.75, 6.05, .92, top); [box(x-.71, 1.4+i*.58, .12, x+.71, 1.41+i*.58, .86, GREY) for i in range(8)]
        for z in (1.35, 1.72): box(x-.17, 1.7, z, x+.17, 5.7, z+.02, mat('#cfd3d3', .3)); [cyl(x+R.uniform(-.1, .1), 1.8+k*.11+R.uniform(-.02, .02), z+.02, z+.02+R.uniform(.1, .26), R.uniform(.025, .05), R.choice(bott), n=12) for k in range(34) if R.random() < .8]
        for y in (1.7, 3.7, 5.7): box(x-.02, y-.02, .92, x+.02, y+.02, 2.1, STEEL)
        [cyl(x+R.choice((-1, 1))*R.uniform(.3, .6), 1.6+k*.4, .92, .92+R.uniform(.12, .32), R.uniform(.04, .08), R.choice(bott), n=14) for k in range(11)]; ph('industrial_microscope', x-.45, 2.3, .92, 200); box(x+.25, 4.3, .92, x+.65, 4.8, 1.35, mat('#dfe3e4', .4), .02); monitor(x+.4, 3.2, .92, 60, .45, glow((.5, .8, .9), 3)); [ph('metal_stool_01', x+s*1.0, y) for s in (-1, 1) for y in (2.2, 4.6) if R.random() < .8]
    for i in range(3): x = .8+i*1.9; box(x, D-.85, 0, x+1.7, D-.02, .9, cab); box(x, D-.85, 2.2, x+1.7, D-.02, 2.6, mat('#dcdfe0', .4)); box(x, D-.85, .9, x+.12, D-.02, 2.2, mat('#dcdfe0', .4)); box(x+1.58, D-.85, .9, x+1.7, D-.02, 2.2, mat('#dcdfe0', .4)); box(x+.1, D-.1, .9, x+1.6, D-.02, 2.2, mat('#b9c0c2', .4)); box(x+.2, D-.6, 2.17, x+1.5, D-.3, 2.2, glow(power=9)); cyl(x+.85, D-.45, 2.6, H, .15, STEEL)
    rod((0, 4.0, 3.05), (W, 4.0, 3.05), .16, STEEL); door(W, 6.5, 'W')
def stacks():
    W, H, D = shell(6, 2.7, 9, mat('#d5d0be', .9), mat('#6d6a60', .6), win=(.6, 5.4, .8, 2.4)); st = mat('#a9a491', .5)
    for i in range(5):
        x = .1+i*1.38
        for y in (1.2, 2.25, 3.3, 4.35, 5.4, 6.45): bookcase(x, y, 1.0, 2.1, .24, 'W', st, 6, .9); bookcase(x+.25, y, 1.0, 2.1, .24, 'E', st, 6, .9)
        if i < 4: linear(x+.93, 1.0, x+.93, 7.6, 2.45, H, 13)
    door(4.6, D); table(.4, .25, 1.9, .85, .74); ph('SchoolChair_01', 1.1, 1.0, 0, 0, .9); picture(2.6, D, 1.6, 1.0, .7)
def reading_room():
    W, H, D = shell(9, 5.5, 12, mat('#c9bb98', .9), mat((.75, .5, .33), .3, tex='oak_veneer_01', scale=2.0), win=(1.0, 8.0, 1.0, 5.0), ceil=WOODD); [bookcase(.02, .8+i*1.6, 1.55, 2.5, .36, 'E', WOODD, 6) for i in range(7)]; [bookcase(W-.38, .8+i*1.6, 1.55, 2.5, .36, 'W', WOODD, 6) for i in range(7)]; [bookcase(.5+i*1.35, D-.38, 1.3, 2.5, .36, 'S', WOODD, 6) for i in range(2)]; [bookcase(5.8+i*1.35, D-.38, 1.3, 2.5, .36, 'S', WOODD, 6) for i in range(2)]; door(3.6, D, w=1.8, h=2.6, m=WOODD, glass=False); [box(0, y-.15, H-.45, W, y+.15, H, WOODD) for y in (1.5, 4.5, 7.5, 10.5)]
    for y in (2.6, 4.9, 7.2, 9.5):
        table(1.4, y-.5, 7.6, y+.5, .77, WOODM, WOODD, .05); chairs('dining_chair_02', [(1.9+i*.95, y+.85, 0) for i in range(6)]+[(1.9+i*.95, y-.85, 180) for i in range(6)])
        for x in (2.4, 4.5, 6.6): cyl(x, y, .77, 1.12, .03, mat('#8a6a2f', .3, .9)); box(x-.17, y-.07, 1.12, x+.17, y+.07, 1.2, glow((1, .9, .7), 24), .02)
    [ph('Chandelier_01', 4.5, y, 4.4, 0, 2.2) for y in (3.0, 6.0, 9.0)]; [ball(4.5+.75*math.cos(a), y+.75*math.sin(a), 3.55, .09, glow((1, .88, .68), 60)) for y in (3.0, 6.0, 9.0) for a in [i*math.pi/3 for i in range(6)]]; ph('fancy_picture_frame_01', 4.5, D-.01, 3.7, s=3); picture(0, 3.5, 3.6, 1.2, 1.5, 'E', '#4a3a2a', mat('#a8843c', .3, .8)); picture(0, 7.5, 3.6, 1.2, 1.5, 'E', '#3a4046', mat('#a8843c', .3, .8)); picture(W, 5.5, 3.6, 1.2, 1.5, 'W', '#54402c', mat('#a8843c', .3, .8))
def cafe():
    W, H, D = shell(7, 3.6, 8, mat('#cdbfa4', .85), CONC(), win=(.2, 6.8, .1, 3.2), back=mat('#8c4a35', .85, tex='red_brick_03', scale=2.2, k=2.6), ceil=mat('#39393b', .9)); box(1.2, 5.4, 0, 6.0, 6.0, 1.05, mat('#5b3b26', .5)); box(1.15, 5.35, 1.05, 6.05, 6.1, 1.1, mat('#d9d3c7', .2)); box(1.4, 5.45, 1.1, 3.0, 5.95, 1.45, mat('#cfe0e4', .05)); ph('CashRegister_01', 4.4, 5.75, 1.1, 0, .6); [box(1.0+i*1.7, D-.05, 2.2, 2.5+i*1.7, D-.01, 3.1, mat('#17191a', .5)) for i in range(3)]; [rod((1.1+i*1.7, D-.055, z), (1.1+i*1.7+R.uniform(.5, 1.2), D-.055, z), .012, mat('#e7e2d2', .8)) for i in range(3) for z in (2.35, 2.5, 2.65, 2.8, 2.95)]; box(1.0, D-.4, 1.2, 6.0, D-.05, 1.24, WOODM); box(1.0, D-.4, 1.65, 6.0, D-.05, 1.69, WOODM)
    [cyl(1.1+k*.13, D-.22, z, z+R.uniform(.1, .3), .045, R.choice(BOOK), n=12) for k in range(37) for z in (1.24, 1.69) if R.random() < .8]
    for x, y in ((1.3, 1.3), (3.4, 1.1), (5.6, 1.4), (1.6, 3.3), (4.4, 3.4)): cyl(x, y, .72, .75, .38, OAK()); cyl(x, y, 0, .72, .03, BLACK); chairs('SchoolChair_01' if x > 5 else 'dining_chair_02', [(x-.62, y, 90), (x+.62, y, -90)]); ph('ceramic_vase_03', x, y, .75, s=.5)
    for x in (1.4, 2.9, 4.4, 5.9): cyl(x, 5.7, 2.05, 2.25, .17, mat('#23262a', .4, .3), .05); ball(x, 5.7, 2.06, .06, glow((1, .84, .6), 130)); rod((x, 5.7, 2.25), (x, 5.7, H), .005, BLACK)
    for x, y in ((1.3, 1.3), (3.4, 1.1), (5.6, 1.4), (1.6, 3.3), (4.4, 3.4)): ball(x, y, 2.2, .1, glow((1, .84, .6), 60)); rod((x, y, 2.3), (x, y, H), .005, BLACK)
    ph('potted_plant_01', 6.5, 3.0, 0, 0, 1.2); picture(0, 3, 1.9, 1.4, 1.0, 'E'); picture(W, 4.5, 1.9, .9, 1.2, 'W')
def lobby():
    W, H, D = shell(9, 4.2, 10, mat('#dcd8cc', .8), mat((1, .98, .94), .18, tex='granite_tile', scale=2.4), win=(.1, 8.9, .1, 4.1), left=mat('#6b4a30', .5, tex='oak_veneer_01', scale=2, k=1.6)); [cyl(x, y, 0, H, .28, mat('#cfcabd', .5)) for x in (2.2, 6.8) for y in (3.0, 7.0)]; box(3.0, 7.4, 0, 6.0, 8.1, 1.1, mat('#4a3524', .4)); box(2.9, 7.3, 1.1, 6.1, 8.2, 1.15, mat('#e8e4da', .15)); monitor(4.0, 7.8, 1.15, 180); box(3.2, D-.06, 1.6, 5.8, D-.02, 3.2, mat('#a83a2a', .8)); box(3.6, D-.08, 2.0, 5.0, D-.03, 2.9, mat('#d9b24a', .8)); box(4.5, D-.1, 1.8, 5.5, D-.03, 2.5, mat('#2d4f66', .8))
    [box(x, D-.05, 0, x+1.1, D-.01, 2.2, STEEL) for x in (6.6, 7.9)]; ph('sofa_02', 1.5, 5.0, 0, 90, 1.15); ph('mid_century_lounge_chair', 3.3, 4.3, 0, -60); ph('mid_century_lounge_chair', 3.2, 5.6, 0, -110); ph('modern_coffee_table_01', 2.4, 5.0, 0, 0, 1.2); [ph('potted_plant_01', x, y, 0, a, 1.5) for x, y, a in ((.7, 1.2, 0), (8.3, 1.0, 90), (8.4, 6.0, 40))]; box(1.0, 3.7, 0, 3.9, 6.3, .012, mat('#5a6a70', .98)); [cyl(x, y, H-.01, H, .1, glow(power=60)) for x in (1.2, 3.2, 5.2, 7.2) for y in (1.4, 3.4, 5.4, 7.4, 9.2)]; [cyl(4.5+dx, 5.4+dy, 2.9, 3.0, .35, glow(power=14)) for dx, dy in ((-.5, 0), (.5, .3), (0, -.7))]
def stair():
    W, H, D = shell(3.4, 3.6, 6, mat('#d3cdb9', .9), mat((.8, .8, .8), .4, tex='granite_tile', scale=2.4), win=(.7, 2.7, .7, 3.0)); st = mat('#55585a', .7); br = mat('#7a5a2a', .4, .7)
    for i in range(12): box(1.75, 1.6+i*.29, 0, W, 1.6+i*.29+.32, .17*(i+1), st)
    for i in range(12): box(0, 4.8-i*.29-.32, 1.9+.17*i, 1.6, 4.8-i*.29, 1.9+.17*(i+1), st)
    [rod((1.72, 1.7+i*.29, .17*(i+1)), (1.72, 1.7+i*.29, .17*(i+1)+.92), .009, BLACK) for i in range(12)]; rod((1.72, 1.6, 1.0), (1.72, 5.1, 3.05), .025, br); door(.3, D); globe(1.7, 1.0, 3.2, H, .17, 22); globe(1.0, 5.3, 3.2, H, .15, 12); box(W-.05, 1.0, 1.2, W-.01, 1.35, 1.75, mat('#a01c18', .4)); picture(0, 1.8, 1.6, .9, 1.1, 'E', '#c7bda5')

ROOMS = [home_living, home_bed, home_kitchen, dorm_room, dorm_lounge, office_prof, office_modern, open_office, classroom, seminar, lab, stacks, reading_room, cafe, lobby, stair]
def setup():
    sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in p.devices]; c = sc.cycles; c.device = 'GPU'; c.samples = SPP; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 10; c.diffuse_bounces = 7; c.sample_clamp_indirect = 8; c.caustics_reflective = c.caustics_refractive = False
    v = sc.view_layers[0]; v.use_pass_z = v.use_pass_diffuse_color = v.use_pass_glossy_color = True; sc.render.image_settings.media_type = 'MULTI_LAYER_IMAGE' if hasattr(sc.render.image_settings, 'media_type') else sc.render.image_settings.file_format; sc.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; sc.render.image_settings.color_depth = '32'; sc.render.image_settings.use_exr_interleave = True; sc.render.film_transparent = False
def world(sky):
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; n = w.node_tree; n.nodes.clear(); o = n.nodes.new('ShaderNodeOutputWorld'); b = n.nodes.new('ShaderNodeBackground'); n.links.new(b.outputs[0], o.inputs[0])
    if not sky: b.inputs[1].default_value = 0; return
    g = n.nodes.new('ShaderNodeTexCoord'); s = n.nodes.new('ShaderNodeSeparateXYZ'); r = n.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = -.04; r.inputs[2].default_value = .04; r.inputs[3].default_value = .3; r.inputs[4].default_value = 1.0   # ground 0.3 of the sky
    n.links.new(g.outputs['Generated'], s.inputs[0]); n.links.new(s.outputs[2], r.inputs[0]); n.links.new(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = 1/(math.pi/2*1.3)                                                             # irradiance 1 on a wall
def render(f):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for m in list(bpy.data.meshes): 
        if not m.users: bpy.data.meshes.remove(m)
    LAMPS.clear(); R.seed(f.__name__); f(); flush(); lo = [o for o in bpy.data.objects if not o.visible_camera]; W, H, D = SIZE[f.__name__]
    cam = bpy.data.cameras.new('c'); co = link(bpy.data.objects.new('c', cam)); co.location = (W/2, -D, H/2); co.rotation_euler = (math.pi/2, 0, 0); cam.sensor_fit = 'HORIZONTAL'; cam.angle = 2*math.atan(W/2/D); cam.clip_start = D*.98; cam.clip_end = 100; sc.camera = co; sc.render.resolution_x = RES; sc.render.resolution_y = round(RES*H/W)
    for kind in ('day', 'night'):
        world(kind == 'day')
        for s, p in LAMPS: s.default_value = p if kind == 'night' else 0
        sc.render.filepath = f'{OUT}/{f.__name__}.{kind}.exr'; bpy.ops.render.render(write_still=True)
SIZE = {}; _shell = shell
def shell(W, H, D, *a, **k): SIZE[sys._getframe(1).f_code.co_name] = (W, H, D); return _shell(W, H, D, *a, **k)
setup()
for f in ROOMS:
    if not ONLY or f.__name__ in ONLY.split(','): render(f); print('ROOM', f.__name__, SIZE[f.__name__], flush=True)
old = json.load(open(f'{OUT}/rooms.json')) if os.path.exists(f'{OUT}/rooms.json') else {}; old.update(SIZE); json.dump(old, open(f'{OUT}/rooms.json', 'w'))
