# The desk scene. blender -b -P samples/room.py -- <art dir> <out dir> <look|desk|props> [quality 0..1]
# Units: 1 = 10 inches. Blender (x, y, z) is three.js (x, z, -y).
import bpy, math, os, sys
from mathutils import Vector, Matrix
ART, OUT, STEP = sys.argv[sys.argv.index('--') + 1:][:3]
Q = float(sys.argv[-1]) if len(sys.argv[sys.argv.index('--') + 1:]) > 3 else 1
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.render.engine = 'CYCLES'; C = S.cycles; C.device = 'CPU'; C.use_denoising = True; C.max_bounces = 6; C.caustics_reflective = C.caustics_refractive = False; C.sample_clamp_indirect = 3
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
W, D, PW, PD, PY = 7.6, 6.6, 1.36, .88, -.02

def mat(name, color=(.5, .5, .5), rough=.5, metal=0, **k):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    for key, v in k.items(): b.inputs[key.replace('_', ' ')].default_value = v
    return m, m.node_tree.nodes, m.node_tree.links, b

def put(me, name, m, smooth=True):
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); me.materials.append(m)
    if smooth: me.shade_smooth()
    return o

def lathe(name, prof, m, n=64, at=(0, 0, 0), rot=None):
    vs, fs = [], []; k = len(prof)
    for i in range(n):
        a = 2 * math.pi * i / n; vs += [(r * math.cos(a), r * math.sin(a), z) for r, z in prof]
    for i in range(n):
        for j in range(k - 1): a, b = i * k + j, (i + 1) % n * k + j; fs.append((a, b, b + 1, a + 1))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.validate(); o = put(me, name, m); e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = math.radians(38); o.location = at
    if rot: o.rotation_euler = rot
    return o

def tube(name, pts, r, m, closed=False, res=10):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 5; c.resolution_u = res; s = c.splines.new('BEZIER'); s.bezier_points.add(len(pts) - 1); s.use_cyclic_u = closed
    for p, v in zip(s.bezier_points, pts): p.co = v; p.handle_left_type = p.handle_right_type = 'AUTO'
    c.use_fill_caps = True; o = bpy.data.objects.new(name, c); S.collection.objects.link(o); c.materials.append(m); return o

def box(name, size, at, m, bev=.02, rot=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at, rotation=(0, 0, rot)); o = bpy.context.object; o.name = name; o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m); o.data.shade_smooth(); b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 4; b.limit_method = 'NONE'; n = o.modifiers.new('n', 'WEIGHTED_NORMAL'); return o

# --- Desk: photographed walnut and a stitched leather pad
m, N, L, b = mat('wood', rough=.36); im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(ART, 'walnut.png')); im.interpolation = 'Cubic'
g = N.new('ShaderNodeHueSaturation'); g.inputs['Saturation'].default_value = .92; g.inputs['Value'].default_value = .85; L.new(im.outputs[0], g.inputs['Color']); L.new(g.outputs[0], b.inputs['Base Color'])
bw = N.new('ShaderNodeRGBToBW'); L.new(im.outputs[0], bw.inputs[0]); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .16; bp.inputs['Distance'].default_value = .01; L.new(bw.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
me = bpy.data.meshes.new('desk'); me.from_pydata([(-W / 2, -D / 2, 0), (W / 2, -D / 2, 0), (W / 2, D / 2, 0), (-W / 2, D / 2, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
for i, p in enumerate(((0, 0), (1, 0), (1, 1.55), (0, 1.55))): uv.data[i].uv = p
desk = put(me, 'desk', m, False)
m, N, L, b = mat('leather', (.017, .019, .021), .52); tc = N.new('ShaderNodeTexCoord'); v = N.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 120; L.new(tc.outputs['Object'], v.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.inputs['From Max'].default_value = .12; L.new(v.outputs['Distance'], r.inputs['Value'])
no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 5; no.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], no.inputs['Vector']); ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .7; L.new(no.outputs[0], ad.inputs[0]); L.new(r.outputs[0], ad.inputs[2]); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .3; bp.inputs['Distance'].default_value = .0035; L.new(ad.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
pad = box('pad', (PW * 2, PD * 2, .022), (0, -PY, .0), m, .01)
th = mat('thread', (.42, .3, .17), .7)[0]
st, sf = [], []
def stitch(x, y, ang):
    k = len(st); c, s = math.cos(ang), math.sin(ang)
    for dx, dy, dz in ((-.012, -.0028, 0), (.012, -.0028, 0), (.012, .0028, 0), (-.012, .0028, 0), (-.008, 0, .003), (.008, 0, .003)): st.append((x + dx * c - dy * s, y + dx * s + dy * c, .0115 + dz))
    sf.extend([(k, k + 1, k + 5, k + 4), (k + 2, k + 3, k + 4, k + 5), (k + 1, k + 2, k + 5), (k + 3, k, k + 4)])
ix, iy = PW - .035, PD - .035
for i in range(int(ix * 2 / .034)): [stitch(-ix + .017 + i * .034, -PY + s * iy, 0) for s in (-1, 1)]
for i in range(int(iy * 2 / .034)): [stitch(s * ix, -PY - iy + .017 + i * .034, math.pi / 2) for s in (-1, 1)]
me = bpy.data.meshes.new('st'); me.from_pydata(st, [], sf); stitches = put(me, 'stitches', th, False)
base = [desk, pad, stitches]

# --- Things on it
black = mat('black', (.012, .013, .014), .28, Coat_Weight=.6, Coat_Roughness=.1)[0]; satin = mat('satin', (.02, .022, .024), .42, .3)[0]; steel = mat('steel', (.62, .6, .57), .2, 1)[0]; brass = mat('brass', (.72, .47, .2), .24, 1)[0]; clay = mat('clay', (.86, .84, .79), .3, Coat_Weight=.35)[0]; coffee = mat('coffee', (.022, .008, .003), .08)[0]; cloth = mat('cloth', (.025, .05, .045), .8)[0]; page = mat('page', (.78, .74, .65), .8)[0]; glow = mat('glow', (1, .8, .55), .5)[0]
gb = next(n for n in glow.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); gb.inputs['Emission Color'].default_value = (1, .72, .42, 1); gb.inputs['Emission Strength'].default_value = 14
things = []
# Cup and saucer
cx, cy = -.62, 1.3
things += [lathe('saucer', [(0, .012), (.12, .012), (.13, .004), (.15, .004), (.27, .038), (.276, .045), (.27, .05), (.15, .02), (.13, .018), (0, .018)], clay, 96, (cx, cy, 0)), lathe('cup', [(0, .03), (.085, .03), (.1, .02), (.115, .03), (.15, .09), (.172, .17), (.178, .255), (.174, .262), (.167, .255), (.16, .17), (.138, .095), (.1, .05), (0, .045)], clay, 96, (cx, cy, 0)), lathe('brew', [(0, .215), (.15, .215), (.1635, .217)], coffee, 64, (cx, cy, 0))]
a = math.radians(-28); hx, hy = math.cos(a), math.sin(a); things.append(tube('ear', [(cx + hx * q, cy + hy * q, z) for q, z in ((.165, .215), (.235, .215), (.262, .165), (.225, .11), (.15, .1))], .0155, clay))
# Fountain pen, lying on the wood above the pad
def pen(at, ang):
    R = Matrix.Translation(Vector(at)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    parts = [([(0, 0), (.014, .002), (.021, .02), (.0235, .09), (.0245, .27)], black), ([(.0245, .27), (.0268, .271), (.0268, .283), (.0245, .284)], brass), ([(.0262, .284), (.0272, .3), (.0272, .5), (.0255, .528), (.0235, .536)], black), ([(.0235, .536), (.0245, .537), (.0235, .548), (.012, .553), (0, .554)], brass)]
    for i, (p, mm) in enumerate(parts): o = lathe(f'pen{i}', p, mm, 40); o.matrix_world = R; things.append(o)
    o = tube('clip', [(-.0275, 0, .525), (-.0345, 0, .5), (-.0315, 0, .4), (-.029, 0, .345)], .0036, brass); o.matrix_world = R; things.append(o)
pen((.2, 1.06, .028), math.radians(9))
# Reading glasses
gx, gy, ga = .72, 1.42, math.radians(-16); G = Matrix.Translation((gx, gy, 0)) @ Matrix.Rotation(ga, 4, 'Z'); glass = mat('lens', (1, 1, 1), .02, Transmission_Weight=1, IOR=1.08, Alpha=.25)[0]
for s in (-1, 1):
    ring = [(s * .135 + .1 * math.cos(t) * (1.02 if s * math.cos(t) > 0 else .96), -.02 * math.sin(t) * .2, .105 + .088 * math.sin(t)) for t in [2 * math.pi * i / 12 for i in range(12)]]
    o = tube('rim', ring, .0072, black, True); o.matrix_world = G; things.append(o)
    o = tube('arm', [(s * .238, .004, .15), (s * .25, .03, .15), (s * .246, .25, .13), (s * .22, .42, .085), (s * .2, .5, .03)], .0062, black); o.matrix_world = G; things.append(o)
o = tube('bridge', [(-.04, 0, .135), (0, -.008, .147), (.04, 0, .135)], .0062, black); o.matrix_world = G; things.append(o)
# Notebooks
for i, (w, d, h, x, y, rot, mm) in enumerate(((.62, .86, .085, 2.15, .62, .1, cloth), (.5, .72, .06, 2.13, .6, -.12, mat('tan', (.25, .1, .04), .6)[0]))):
    z = (.0, .087)[i]; things += [box(f'pg{i}', (w - .03, d - .03, h - .022), (x - .006, y, z + h / 2), page, .003, rot), box(f'c1{i}', (w, d, .011), (x, y, z + h - .005), mm, .005, rot), box(f'c0{i}', (w, d, .011), (x, y, z + .0055), mm, .005, rot)]
    sx, sy = x - math.cos(rot) * (w / 2 - .006), y - math.sin(rot) * (w / 2 - .006); things.append(box(f'sp{i}', (.014, d, h), (sx, sy, z + h / 2), mm, .005, rot))
# Lamp: base on the right, head over the back of the desk
bx, by = 1.72, 1.95; hd = Vector((.98, 1.62, 1.2)); el = Vector((1.95, 2.12, 1.25))
things += [lathe('foot', [(0, .05), (.2, .05), (.235, .043), (.25, .025), (.25, 0), (0, 0)], satin, 96, (bx, by, 0)), lathe('stem', [(0, .2), (.03, .2), (.034, .19), (.034, .05)], brass, 40, (bx, by, 0)), tube('a1', [(bx, by, .18), tuple(el)], .013, satin), tube('a2', [tuple(el), tuple(hd + Vector((.03, .03, .13)))], .013, satin)]
bpy.ops.mesh.primitive_uv_sphere_add(radius=.034, location=el, segments=32, ring_count=16); k = bpy.context.object; k.data.materials.append(brass); k.data.shade_smooth(); things.append(k)
aim = Vector((.12, .25, 0)); q = (hd - aim).to_track_quat('Z', 'Y'); sh = lathe('shade', [(.03, .19), (.05, .185), (.062, .15), (.1, .1), (.21, -.06), (.218, -.065), (.212, -.058), (.1, .09), (.06, .135), (0, .14)], satin, 96, hd); sh.rotation_mode = 'QUATERNION'; sh.rotation_quaternion = q
bulb = lathe('bulb', [(0, -.005), (.05, .012), (.07, .05), (.05, .09), (.03, .12)], glow, 40, hd); bulb.rotation_mode = 'QUATERNION'; bulb.rotation_quaternion = q; things += [sh, bulb]; bulb.visible_shadow = False

# --- Light: a warm lamp, a cold window on the left with its blind, a dim room
def light(kind, e, col, at, to, size=.2, **k):
    l = bpy.data.lights.new('l', kind); l.energy = e; l.color = col
    if kind == 'AREA': l.size = size
    else: l.shadow_soft_size = size
    for a, v in k.items(): setattr(l, a, v)
    o = bpy.data.objects.new('l', l); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
light('SPOT', 210, (1, .72, .45), tuple(hd - (hd - aim).normalized() * .07), aim, .1, spot_size=math.radians(112), spot_blend=.75)
light('AREA', 210, (.5, .68, 1), (-4.6, 1.2, 3.2), (.2, 0, 0), 1.5)
sl = mat('slat')[0]
for i in range(9): o = box('slat', (.02, 3.4, .085), (-3.05 + i * .07, 1.0, .95 + i * .21), sl, .002); o.visible_camera = False
S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; bg = next(n for n in S.world.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.3, .38, .5, 1); bg.inputs[1].default_value = .22

def cam(at, to, fov, aspect_w, aspect_h, px):
    cd = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', cd); S.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); cd.sensor_fit = 'VERTICAL'; cd.angle = math.radians(fov); S.camera = o; S.render.resolution_x = int(px * aspect_w / aspect_h); S.render.resolution_y = int(px); return o

def shoot(name, samples): C.samples = max(4, int(samples * Q)); S.render.filepath = os.path.join(OUT, name); S.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)

if STEP == 'look':
    cam((0, -3.1, 3.4), (0, .25, 0), 30, 16, 10, 620); shoot('look.png', 48)
elif STEP in ('end', 'og'):
    # Film stills, with a sheet on the pad and real focus
    m, N, L, b = mat('sheet', rough=.7); im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(ART, '../public/demo/f1-ok.jpg')); L.new(im.outputs[0], b.inputs['Base Color']); vs, fs = [], []; n = 24
    for j in range(n + 1):
        for i in range(n + 1): u, w = i / n - .5, j / n - .5; x, y = u * .85, w * 1.1; a = -.1; vs.append((x * math.cos(a) - y * math.sin(a) + .05, x * math.sin(a) + y * math.cos(a) - .02, .016 + .05 * max(0, u + w - .55) ** 2 * 6))
    for j in range(n):
        for i in range(n): k = j * (n + 1) + i; fs.append((k, k + 1, k + n + 2, k + n + 1))
    me = bpy.data.meshes.new('sheet'); me.from_pydata(vs, [], fs); q = me.uv_layers.new()
    for l in me.loops: q.data[l.index].uv = (l.vertex_index % (n + 1) / n, l.vertex_index // (n + 1) / n)
    put(me, 'sheet', m); c = cam((-.75, -1.75, 1.25), (.02, .62, .05), 40, 4, 5, 1350) if STEP == 'end' else cam((-1.15, -2.1, 1.7), (-.42, .5, 0), 30, 1200, 628, 942); c.data.dof.use_dof = True; c.data.dof.focus_distance = 2.05 if STEP == 'end' else 2.8; c.data.dof.aperture_fstop = .09; c.data.lens_unit = 'FOV'; c.data.dof.aperture_fstop = 1.1; shoot(STEP + '.png', 40)
elif STEP == 'desk':
    c = cam((0, 0, 9), (0, 0, 0), 30, W, D, 2900 * Q ** .5); c.rotation_euler = (0, 0, 0); c.data.type = 'ORTHO'; c.data.sensor_fit = 'HORIZONTAL'; c.data.ortho_scale = W
    for o in things: o.visible_camera = False
    shoot('desk.png', 36)
else:
    # One mesh, one picture with all its light in it, seen from where the visitor looks
    cam((0, -3.1, 3.4), (0, .25, 0), 30, 16, 10, 620); bpy.ops.object.select_all(action='DESELECT'); dg = bpy.context.evaluated_depsgraph_get(); new = []
    for o in things:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); n = bpy.data.objects.new(o.name, me); n.matrix_world = o.matrix_world; S.collection.objects.link(n); new.append(n)
    for o in things: bpy.data.objects.remove(o)
    for n in new: n.select_set(True)
    bpy.context.view_layer.objects.active = new[0]; bpy.ops.object.join(); o = bpy.context.object; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
    o.data.uv_layers.new(name='UVMap'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.003); bpy.ops.object.mode_set(mode='OBJECT')
    im = bpy.data.images.new('bake', 2048, 2048, float_buffer=True)
    for s in o.material_slots: n = s.material.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; s.material.node_tree.nodes.active = n
    C.samples = max(4, int(56 * Q)); S.render.bake.view_from = 'ACTIVE_CAMERA'; S.render.bake.margin = 6; bpy.ops.object.bake(type='COMBINED')
    im.save_render(os.path.join(OUT, 'props.png'), scene=S); o.data.materials.clear(); m = mat('things')[0]; o.data.materials.append(m); d = o.modifiers.new('t', 'TRIANGULATE')
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'props.glb'), use_selection=True, export_apply=True, export_materials='NONE', export_draco_mesh_compression_enable=False); print('TRIS', len(o.data.polygons))
print('ROOM', STEP)
