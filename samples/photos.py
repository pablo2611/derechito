import bpy, math, json, os, sys; from mathutils import Vector; from bpy_extras.object_utils import world_to_camera_view as proj
D = sys.argv[sys.argv.index('--') + 1]; truth = {}
#      doc, w, h, rot, table, cam(x,y,z), look, shadow, light, curl
S = dict(f1=('letter', 8.5, 11, 12, 'wood', (2, -7, 15), (.2, .2, 0), 1, 3.2, .10), f2=('letter', 8.5, 11, -7, 'white', (-1, -5, 17), (0, 0, 0), 0, 3.0, .05), f3=('receipt', 3.2, 8, 20, 'cloth', (1, -5, 11), (0, 0, 0), 1, 2.6, .12), f4=('front', 3.37, 2.125, -11, 'wood', (.6, -2.6, 5.4), (0, 0, 0), 0, 2.8, 0), f5=('back', 3.37, 2.125, 8, 'grey', (-.5, -2, 5.6), (0, 0, 0), 1, 2.4, 0), f6=('letter', 8.5, 11, 28, 'grey', (4, -12, 12), (.3, .6, 0), 1, 1.7, .08))
NEW = dict(g1=('letter', 8.5, 11, -18, 'white', (3, -6, 14), (0, .3, 0), 1, 2.6, .1), g2=('front', 3.37, 2.125, 24, 'white', (.3, -1.5, 5), (0, 0, 0), 0, 3, 0), g3=('receipt', 3.2, 8, -35, 'grey', (-1, -3, 12), (0, 0, 0), 1, 2.2, .1), g4=('letter', 8.5, 11, 3, 'cloth', (0, -3, 13.5), (0, 0, 0), 1, 3, .14), g5=('back', 3.37, 2.125, -30, 'cloth', (1, -3, 5), (0, 0, 0), 0, 3, 0), g6=('letter', 8.5, 11, 88, 'wood', (-2, -6, 15), (0, 0, 0), 1, 2, .06))
if sys.argv[-1] == 'new': S = NEW
for name, (doc, w, h, rot, table, cam, look, sh, en, curl) in S.items():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = 'Standard'; s.render.resolution_x, s.render.resolution_y = (1800, 2400) if h > w else (2400, 1800)
    def mat(n): m = bpy.data.materials.new(n); m.use_nodes = True; return m, m.node_tree.nodes, m.node_tree.links, next(i for i in m.node_tree.nodes if i.type == 'BSDF_PRINCIPLED')
    bpy.ops.mesh.primitive_plane_add(size=90); t = bpy.context.object; m, N, L, b = mat('t'); b.inputs['Roughness'].default_value = .5; c = N.new('ShaderNodeTexCoord'); r = N.new('ShaderNodeValToRGB'); col = dict(wood=((.10, .045, .02, 1), (.27, .13, .06, 1)), white=((.56, .54, .5, 1), (.62, .6, .56, 1)), cloth=((.03, .09, .2, 1), (.35, .42, .5, 1)), grey=((.17, .18, .19, 1), (.26, .27, .28, 1)))[table]; r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = col
    if table == 'cloth': x = N.new('ShaderNodeTexChecker'); x.inputs['Scale'].default_value = 60
    elif table == 'wood': x = N.new('ShaderNodeTexWave'); x.inputs['Scale'].default_value = 2.5; x.inputs['Distortion'].default_value = 7
    else: x = N.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = 20
    L.new(c.outputs['UV' if table == 'cloth' else 'Object'], x.inputs['Vector']); L.new(x.outputs[1 if table == 'cloth' else 0], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color']); t.data.materials.append(m)
    n = 24; vs = []; uv = []; fs = []; a = math.radians(rot)
    for j in range(n + 1):
        for i in range(n + 1): u, v = i / n, j / n; X, Y = (u - .5) * w, (v - .5) * h; vs.append((X * math.cos(a) - Y * math.sin(a), X * math.sin(a) + Y * math.cos(a), .02 + curl * (math.sin(u * 2.6) * .8 + math.sin(v * 3.3 + 1) * .6 + .6))); uv.append((u, v))
    for j in range(n):
        for i in range(n): k = j * (n + 1) + i; fs.append((k, k + 1, k + n + 2, k + n + 1))
    me = bpy.data.meshes.new('d'); me.from_pydata(vs, [], fs); ul = me.uv_layers.new()
    for l in me.loops: ul.data[l.index].uv = uv[l.vertex_index]
    me.shade_smooth(); o = bpy.data.objects.new('d', me); s.collection.objects.link(o); m, N, L, b = mat('d'); im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(D, doc + '.png')); L.new(im.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .6; me.materials.append(m)
    l = bpy.data.lights.new('s', 'AREA'); l.energy = en * 260; l.size = 2.5; l.color = (1, .87, .7); lo = bpy.data.objects.new('s', l); lo.location = (-7, 6, 13); lo.rotation_euler = (-Vector(lo.location)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(lo)
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; bg = next((i for i in s.world.node_tree.nodes if i.type == 'BACKGROUND'), None); bg.inputs[0].default_value = (.8, .9, 1, 1); bg.inputs[1].default_value = .28
    if sh: bpy.ops.mesh.primitive_cylinder_add(radius=max(w, h) * .13, depth=max(w, h) * .9, location=(-w * .62, h * .5, 5), rotation=(.5, .9, .3))
    if sh: bpy.context.object.visible_camera = False
    cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); co.location = cam; co.rotation_euler = (Vector(look) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); cd.angle = 1.12; s.collection.objects.link(co); s.camera = co; bpy.context.view_layer.update()
    W, H = s.render.resolution_x, s.render.resolution_y; truth[name] = dict(doc=doc, ratio=w / h, quad=[[p.x * W, (1 - p.y) * H] for p in (proj(s, co, Vector(vs[k])) for k in (n * (n + 1), (n + 1) ** 2 - 1, n, 0))])
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 88; s.render.filepath = os.path.join(D, name + '.jpg'); bpy.ops.render.render(write_still=True)
json.dump(truth, open(os.path.join(D, 'truth-new.json' if S is NEW else 'truth.json'), 'w')); print('PHOTOS', len(truth))
