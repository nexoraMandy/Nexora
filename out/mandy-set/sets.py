"""The sets of the videos of Mandy, in real light (Blender, Cycles).   python sets.py NAME OUT.exr [scale] [samples] [variant]      NAME: room shelf roof color
She stands at y = 0 and is put in later (look.py), so the camera is focused on her and the set is out of focus as in a real room. The picture is 10% wider than the film, for the camera to move a little."""
import bpy, math, os, sys, random
from mathutils import Vector
D = os.path.dirname(os.path.abspath(__file__)); LG = D + '/../mandy-presents/img/lg/'; R = random.Random(7)
hexc = lambda h: tuple((lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1,)


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; return s


def mat(name, color, rough=.6, metal=0, emit=0, coat=0, trans=0, noise=0, scale=8, ior=1.45):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; p = n.get('Principled BSDF'); c = hexc(color) if isinstance(color, str) else color
    p.inputs['Base Color'].default_value = c; p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal; p.inputs['Coat Weight'].default_value = coat; p.inputs['Transmission Weight'].default_value = trans; p.inputs['IOR'].default_value = ior
    if emit: p.inputs['Emission Color'].default_value = c; p.inputs['Emission Strength'].default_value = emit
    if noise:
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 8; b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = noise; b.inputs['Distance'].default_value = .02
        m.node_tree.links.new(t.outputs['Fac'], b.inputs['Height']); m.node_tree.links.new(b.outputs['Normal'], p.inputs['Normal'])
    return m


def put(o, m): o.data.materials.clear(); o.data.materials.append(m); return o


def box(x, y, z, w, d, h, m, bev=.006):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (w, d, h); bpy.ops.object.transform_apply(scale=True, location=False)
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 3
    return put(o, m)


def ball(x, y, z, r, m, seg=64):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, y, z), segments=seg, ring_count=seg // 2); o = bpy.context.object; bpy.ops.object.shade_smooth(); return put(o, m)


def ring(x, y, z, r, t, m, rot=(math.pi / 2, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=t, location=(x, y, z), rotation=rot, major_segments=128, minor_segments=24); o = bpy.context.object; bpy.ops.object.shade_smooth(); return put(o, m)


def cyl(x, y, z, r, h, m, rot=(0, 0, 0), bev=.004):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=(x, y, z), rotation=rot, vertices=96); o = bpy.context.object; bpy.ops.object.shade_auto_smooth()
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 3
    return put(o, m)


def light(kind, x, y, z, at, color, power, size=.5, sy=None):
    l = bpy.data.lights.new('l', kind); l.color = hexc(color)[:3]; l.energy = power
    if kind == 'AREA': l.size = size; l.shape = 'RECTANGLE' if sy else 'DISK'; l.size_y = sy or size
    elif kind != 'SUN': l.shadow_soft_size = size
    o = bpy.data.objects.new('l', l); bpy.context.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (Vector(at) - Vector((x, y, z))).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o


def tube(points, r, m, loc=(0, 0, 0), s=1, closed=False):
    c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 6
    for P in points:
        p = c.splines.new('POLY'); p.points.add(len(P) - 1); p.use_cyclic_u = closed
        for q, (a, b) in zip(p.points, P): q.co = (loc[0] + a * s, loc[1], loc[2] + b * s, 1)
    o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o); c.materials.append(m); return o


arc = lambda cx, cy, rx, ry, a, b, n=40: [(cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
LET = {'N': [[(0, 0), (0, 1), (.62, 0), (.62, 1)]], 'E': [[(.55, 0), (0, 0), (0, 1), (.55, 1)], [(0, .52), (.46, .52)]], 'X': [[(0, 0), (.62, 1)], [(0, 1), (.62, 0)]], 'O': [arc(.36, .5, .36, .5, 90, 450)],
       'R': [[(0, 0), (0, 1), (.32, 1)] + arc(.32, .74, .26, .26, 90, -90) + [(0, .48)], [(.3, .48), (.6, 0)]], 'A': [[(0, 0), (.34, 1), (.68, 0)], [(.12, .34), (.56, .34)]]}
WID = {'N': .62, 'E': .55, 'X': .62, 'O': .72, 'R': .6, 'A': .68}


def neon(word, x, y, z, h, color, power, gap=.42, r=.0085):
    m = mat('neon', color, emit=power); w = sum(WID[c] for c in word) + gap * (len(word) - 1); q = x - w * h / 2; ho = mat('hold', 'c9ccd8', .4, .8)
    for c in word: tube(LET[c], r, m, (q, y, z), h); tube(LET[c], r * .5, ho, (q, y + .035, z), h) if 0 else None; q += (WID[c] + gap) * h


def token(x, y, z, r, name, glow=.55, rim='ffd591', back=False):
    """a bubble of the map: the picture of the token on a sphere, a clear coat, a ring"""
    m = bpy.data.materials.new('tk'); m.use_nodes = True; n = m.node_tree.nodes; L = m.node_tree.links; p = n.get('Principled BSDF'); t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(LG + name, check_existing=True); t.extension = 'EXTEND'
    g = n.new('ShaderNodeTexCoord'); k = n.new('ShaderNodeMapping'); k.inputs['Scale'].default_value = (.5 / r, .5 / r, .5 / r); k.inputs['Location'].default_value = (.5, .5, .5); s = n.new('ShaderNodeSeparateXYZ'); j = n.new('ShaderNodeCombineXYZ')
    L.new(g.outputs['Object'], k.inputs['Vector']); L.new(k.outputs['Vector'], s.inputs[0]); L.new(s.outputs['X'], j.inputs['X']); L.new(s.outputs['Z'], j.inputs['Y']); L.new(j.outputs[0], t.inputs['Vector'])
    L.new(t.outputs['Color'], p.inputs['Base Color']); L.new(t.outputs['Color'], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = glow; p.inputs['Roughness'].default_value = .35; p.inputs['Coat Weight'].default_value = 1; p.inputs['Coat Roughness'].default_value = .04
    ball(x, y, z, r, m); ring(x, y - r * .05, z, r * 1.03, r * .035, mat('rim', rim, .25, 1, emit=.25)); return m


def screen(x, y, z, w, h, img, power=1.6, rz=0):
    fr = mat('bez', '0a0b12', .35); o = box(x, y + .02, z, w + .03, .03, h + .03, fr); o.rotation_euler[2] = rz; m = bpy.data.materials.new('sc'); m.use_nodes = True; n = m.node_tree.nodes; n.clear(); e = n.new('ShaderNodeEmission'); u = n.new('ShaderNodeOutputMaterial'); t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img)
    m.node_tree.links.new(t.outputs[0], e.inputs[0]); m.node_tree.links.new(e.outputs[0], u.inputs[0]); e.inputs[1].default_value = power; bpy.ops.mesh.primitive_plane_add(size=1, location=(x - math.sin(rz) * 0, y, z), rotation=(math.pi / 2, 0, rz)); q = bpy.context.object; q.scale = (w, h, 1); q.location = (x + math.sin(rz) * .0, y - .001, z); put(q, m); return q


def camera(s, scale, samples, lens=62, fstop=2.0, x=0, z=1.46, y=-2.25, at=(0, 0, 1.32), focus=2.25):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); s.camera = o; o.location = (x, y, z); o.rotation_euler = (Vector(at) - Vector((x, y, z))).to_track_quat('-Z', 'Y').to_euler(); c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.lens = lens
    c.dof.use_dof = True; c.dof.focus_distance = focus; c.dof.aperture_fstop = fstop; c.dof.aperture_blades = 0
    r = s.render; r.resolution_x, r.resolution_y = 1188, 1486; r.resolution_percentage = int(100 * scale); s.cycles.samples = samples; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .02; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.max_bounces = 6; s.cycles.diffuse_bounces = 3; s.cycles.glossy_bounces = 3; s.cycles.transmission_bounces = 6; s.cycles.sample_clamp_indirect = 6; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGB'; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('TH', 4))


def world(s, color, power):
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value = hexc(color); b.inputs[1].default_value = power
    if not w.node_tree.nodes.get('World Output'): u = w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(b.outputs[0], u.inputs[0])


T = [f for f in ('qyron siphon sardines hydra arc inkat sumi stax darwin router ooze vvet'.split())]
def pic(i):
    F = sorted(f for f in os.listdir(LG) if f.split('.')[-1] in ('png', 'webp', 'jpg')); return F[i % len(F)]


def city(y0, x0, x1, z0, n=60, power=14, cols=('ffb46a', 'ffd9a0', 'ff7ac0', '7fb4ff', 'fff1d6'), body='0b0d1e'):
    dark = mat('bld', body, .8, emit=0 if body == '0b0d1e' else .5); M = [mat('w' + c, c, emit=power) for c in cols]
    for i in range(n):
        x = R.uniform(x0, x1); y = y0 + R.uniform(0, 30); w = R.uniform(1.4, 3.6); h = R.uniform(3, 13) * (1 + (y - y0) / 40); box(x, y, z0 + h / 2, w, w, h, dark, 0)
        for _ in range(int(h * 2.2)):
            if R.random() < .75: box(x + R.uniform(-w / 2, w / 2) * .85, y - w / 2 - .02, z0 + R.uniform(.03, .97) * h, .16, .02, .2, R.choice(M), 0)


def room(s):
    """HER ROOM: night, a warm lamp, a pink neon, the shelf that fills up with one bubble in each video"""
    world(s, '1a1540', .25); wall = mat('wall', '33267e', .85, noise=.12, scale=60); wood = mat('wood', '8a4b2a', .45, coat=.3); dark = mat('dark', '1a1636', .5); white = mat('white', 'f1ecff', .5)
    # the wall, with an opening for the window on the right
    box(-1.3325, 2.7, 1.4, 3.575, .1, 3.2, wall, 0); box(2.005, 2.7, 1.4, 1.2, .1, 3.2, wall, 0); box(.93, 2.7, 2.44, .95, .1, 1.1, wall, 0); box(.93, 2.7, .3, .95, .1, 1.1, wall, 0)
    for z in (.86, 1.88): box(.93, 2.63, z, .99, .05, .035, white)
    for x in (.48, .92, 1.38): box(x, 2.63, 1.37, .03, .05, 1.0, white)
    city(24, -4, 16, -11, 46, 8, body='241c66')
    box(8, 60, 6, 70, .1, 30, mat('sky', '5a37d8', emit=.85), 0)
    # the shelf
    for z in (.42, .82, 1.22, 1.62): box(-.66, 2.45, z, .82, .32, .03, wood)
    for x in (-1.07, -.25): box(x, 2.45, 1.0, .03, .32, 1.27, wood)
    box(-.66, 2.45, .2, .85, .33, .41, mat('cab', '4a2f96', .5, coat=.2)); [box(x, 2.275, .2, .39, .02, .36, mat('door%d' % i, '5a3bb0', .45, coat=.2)) for i, x in enumerate((-.865, -.455))]
    strip = mat('strip', 'ff5fb0', emit=9)
    for z in (.82, 1.22, 1.62): box(-.66, 2.58, z - .024, .76, .012, .008, strip, 0)
    k = 0
    for z in (.42, .82, 1.22):
        for x in (-.92, -.66, -.4):
            if (z, x) == (.42, -.4) or (z, x) == (1.22, -.4): continue
            token(x, 2.42, z + .13, .108, pic(k), .28); k += 1
    cyl(-.4, 2.42, 1.3, .07, .13, white); [ball(-.4 + R.uniform(-.1, .1), 2.42 + R.uniform(-.08, .08), 1.42 + R.uniform(0, .13), .055, mat('leaf', '2fae6a', .5)) for _ in range(16)]
    for i, c in enumerate(('ff7a59', 'ffd166', '5ad1ff', 'f25fa8', 'f4f0ff')): box(-.52 + i * .055, 2.45, 1.62 + .12, .045, .18, .21 + .02 * (i % 3), mat('bk' + c, c, .6))
    token(-.88, 2.42, 1.62 + .15, .13, pic(13), .4)
    neon('NEXORA', 0, 2.6, 2.04, .17, 'ff4fa3', 20, gap=.52, r=.0075)
    # the desk with the map on a screen, the lamp
    box(.95, 2.1, .74, 1.1, .6, .04, wood); screen(.7, 2.2, 1.06, .4, .5, D + '/../mandy-presents/img/map.webp', 2.2)
    cyl(1.12, 2.0, .9, .05, .28, mat('brass', 'd9a441', .3, 1)); ball(1.12, 2.0, 1.16, .13, mat('lamp', 'ffb765', emit=7)); box(0, 1, 0, 8, 8, .02, mat('floor', '2a1e4e', .35, coat=.4), 0)
    light('AREA', -1.7, .2, 2.5, (-.5, 2.6, 1.3), 'ff5fb0', 34, .9); light('AREA', 1.6, 0, 2.6, (.6, 2.6, 1.2), '5b7bff', 40, 1); light('POINT', 1.1, 1.75, 1.3, (0, 0, 0), 'ffa850', 11, .12)
    return dict(lens=62, fstop=2.6)


def shelf(s):
    """THE SHOWCASE: a wall in coral with lit round niches; the one of the day is the brightest"""
    world(s, 'ff9a78', .35); wall = mat('wall', 'ff5548', .55, noise=.05, scale=90); inside = mat('in', 'ffb199', .6); gold = mat('gold', 'ffd08a', .22, 1); lit = mat('lit', 'ffdcae', emit=3.2)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 2.6, 1.4)); w = bpy.context.object; w.scale = (5, .5, 3.4); bpy.ops.object.transform_apply(scale=True); put(w, wall); k = 0
    for j, z in enumerate((.55, 1.05, 1.55, 2.05, 2.55)):
        for i in range(-2, 3):
            x = i * .5 + (.25 if j % 2 else 0) - .02; bpy.ops.mesh.primitive_cylinder_add(radius=.195, depth=.44, location=(x, 2.4, z), rotation=(math.pi / 2, 0, 0), vertices=128); c = bpy.context.object; put(c, inside); b = w.modifiers.new('h', 'BOOLEAN'); b.object = c; b.operation = 'DIFFERENCE'; b.solver = 'EXACT'; c.hide_render = True; c.display_type = 'WIRE'
            ring(x, 2.345, z, .2, .009, gold); ring(x, 2.6, z, .185, .006, lit)
            if (i, j) in ((-1, 0), (1, 3), (2, 1), (0, 4), (-2, 4)): continue          # empty: they wait for the next video
            token(x, 2.47, z, .125, pic(k), .8 if (i, j) == (-1, 2) else .3); k += 1
    box(0, 1, 0, 8, 8, .02, mat('floor', 'ff8a6a', .3, coat=.5), 0)
    light('AREA', -1.6, -.4, 3, (-.3, 2.4, 1.4), 'fff0dc', 95, 1.2); light('AREA', 2, .2, 2.4, (.4, 2.4, 1.2), 'ff7bb8', 45, 1)
    return dict(lens=62, fstop=2.8)


def roof(s):
    """THE ROOFTOP: the sky after the sun, the lamps on a string, the bubbles that go up like balloons"""
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; world(s, 'ff9a7a', .5)
    m = bpy.data.materials.new('sky'); m.use_nodes = True; n = m.node_tree.nodes; L = m.node_tree.links; n.clear(); g = n.new('ShaderNodeTexCoord'); q = n.new('ShaderNodeSeparateXYZ'); r = n.new('ShaderNodeValToRGB'); e = n.new('ShaderNodeEmission'); o = n.new('ShaderNodeOutputMaterial'); L.new(g.outputs['Generated'], q.inputs[0]); L.new(q.outputs['Z'], r.inputs[0]); L.new(r.outputs[0], e.inputs[0]); L.new(e.outputs[0], o.inputs[0]); e.inputs[1].default_value = 1.15
    C = r.color_ramp; C.elements[0].position = .335; C.elements[0].color = hexc('ffb45e'); C.elements[1].position = .62; C.elements[1].color = hexc('3a3fc4')
    for p, c in ((.385, 'ff7d5c'), (.43, 'ff5f93'), (.50, 'a35ae0')): z = C.elements.new(p); z.color = hexc(c)
    box(0, 70, 8, 120, .1, 60, m, 0); random.seed(3); city(34, -20, 20, -16, 60, 3.2, ('ffd9a0', 'ffb46a', 'fff1d6'), '3a2468')
    for x in [i * .17 for i in range(-14, 15)]: box(x, 2.6, .62, .018, .018, .62, mat('bar', '2a2350', .4, .6), 0)
    box(0, 2.6, .95, 6, .06, .035, mat('rail', '3a2f6e', .35, .5)); box(0, 1.5, 0, 9, 5, .02, mat('deck', '6a4a63', .5), 0); bulb = mat('bulb', 'ffc36a', emit=30); wire = mat('wire', '1b1838', .6)
    for (x0, z0, y0), (x1, z1, y1), sag in (((-2.4, 2.75, 1.4), (2.4, 2.35, 2.6), .35), ((-2.4, 2.25, 2.8), (2.4, 2.8, 1.8), .3)):
        P = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4 * t * (1 - t)) for t in [i / 22 for i in range(23)]]; c = bpy.data.curves.new('w', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .004; p = c.splines.new('POLY'); p.points.add(22); [setattr(a, 'co', (*b, 1)) for a, b in zip(p.points, P)]; u = bpy.data.objects.new('w', c); bpy.context.collection.objects.link(u); c.materials.append(wire)
        for a, b, d in P[1::2]: ball(a, b, d - .045, .028, bulb, 24)
    for i, (x, y, z, r) in enumerate(((-1.0, 3.4, 1.5, .2), (-.62, 4.6, 2.35, .2), (1.15, 3.6, 1.75, .21), (.85, 5.4, 2.7, .2), (-1.7, 6, 2.0, .22), (-.35, 7.5, 3.1, .22), (1.9, 7, 2.6, .24), (.15, 9, 3.5, .24), (-1.2, 9, 3.2, .24))): token(x, y, z, r, pic(i), .3); tube([[(0, 0), (.01, -.5)]], .002, wire, (x, y, z - r))
    light('AREA', 1.5, 5, 2.2, (0, 1, 1.2), 'ff9a5c', 160, 2); light('AREA', -2, 0, 3, (0, 3, 1), '8a6bff', 60, 1.5)
    return dict(lens=62, fstop=2.8)


def color(s, v='ink'):
    """THE COLOUR STUDIO: one colour for the wall, the floor and the air, the ring of light behind her; the colour is the network's"""
    A, B, G = {'ink': ('6a2bff', '9b6bff', 'ff8bd8'), 'base': ('0a4dff', '3f8cff', '7ff0ff'), 'robinhood': ('00794a', '1fb87a', 'b9ffd9'), 'warm': ('ff4d2e', 'ff8a4a', 'ffd84a')}[v]
    world(s, B, .3); m = mat('cyc', A, .6); me = bpy.data.meshes.new('c'); P = [(y, 0) for y in (-3, 0, 1.6)] + [(1.6 + math.sin(math.radians(a)) * 1.1, 1.1 - math.cos(math.radians(a)) * 1.1) for a in range(5, 91, 5)] + [(2.7, 5)]; V = [(x, y, z) for x in (-6, 6) for y, z in P]; N = len(P); me.from_pydata(V, [], [(i, i + 1, N + i + 1, N + i) for i in range(N - 1)]); o = bpy.data.objects.new('c', me); bpy.context.collection.objects.link(o); me.materials.append(m); [setattr(f, 'use_smooth', True) for f in me.polygons]
    ring(0, 2.3, 1.50, .72, .022, mat('halo', G, emit=8)); cyl(0, 2.45, 1.50, .70, .05, mat('disc', B, .35, coat=.6, emit=.35), (math.pi / 2, 0, 0))
    glass = mat('gl', B, .08, coat=1)
    for i, (x, y, z, r) in enumerate(((-.86, 1.9, .95, .17), (.9, 2.0, 1.2, .15), (-.72, 2.2, 2.32, .11), (.78, 1.7, 2.42, .13), (-1.02, 2.3, 1.65, .1), (1.02, 2.2, 1.82, .09))): token(x, y, z, r, pic(i), .35) if i % 2 == 0 or i == 3 else ball(x, y, z, r, glass)
    cyl(-.86, 1.9, .39, .2, .78, mat('pl', A, .4, coat=.4)); cyl(.9, 2.0, .52, .18, 1.04, mat('pl2', A, .4, coat=.4))
    light('AREA', -1.8, -.3, 3, (-.2, 2.5, 1.3), 'ffffff', 70, 1.2); light('AREA', 1.9, .4, 1.6, (.3, 2.6, 1.4), G, 45, .8)
    return dict(lens=62, fstop=2.2)


if __name__ == '__main__':
    k, out = sys.argv[1:3]; scale = float(sys.argv[3]) if len(sys.argv) > 3 else 1; n = int(sys.argv[4]) if len(sys.argv) > 4 else 128; s = clear(); q = color(s, sys.argv[5]) if len(sys.argv) > 5 else globals()[k](s); camera(s, scale, n, **q); s.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)
