"""The four places of the day (Blender, Cycles). No lens blur here: everything is sharp, and scene.py opens the lens (so the focus can go from her to the street and back).
    V/bin/python places.py PART OUT.exr [scale] [samples]          PART: room-day room-sun room-sign room-neon room-night roof mug(.png)
    V/bin/python places.py street FOLDER scale samples i n [step] [from to]     one picture of the walk in each `step` (30 a second), part i of n → FOLDER/0000.exr
She stands at the origin and looks at -y; the phone is at CAM, an arm away. The picture is wider and taller than the film (MX, MY): the hand that holds the phone moves."""
import math, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.environ['SETS']); import bpy, sets as M
from mathutils import Vector, Euler
from sets import mat, box, ball, ring, cyl, light, neon, screen, world, tube, hexc
M.LET['N'] = [[(0, 0), (0, 1)], [(0, 1), (.62, 0)], [(.62, 0), (.62, 1)]]
BLUE, NAVY, WHITE = '2b4bff', '0a1560', 'f3f5fa'; FOV, MX, MY = 50., 1.75, 1.25; CAM = (0, -.85, 1.56); R = M.R


def camera(s, scale, n, pitch=0.):
    """the film sees FOV degrees from top to bottom (9:16); the picture has MX times its width and MY times its height"""
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); s.camera = o; o.location = CAM; o.rotation_euler = (math.radians(90 + pitch), 0, 0); r = s.render; r.resolution_x, r.resolution_y = int(1080 * MX * scale), int(1920 * MY * scale); r.resolution_percentage = 100
    c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; c.lens = 12 / (math.tan(math.radians(FOV / 2)) * MY); c.clip_end = 600; y = s.cycles; y.samples = n; y.use_adaptive_sampling = True; y.adaptive_threshold = .03; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.max_bounces = 5; y.diffuse_bounces = 3; y.glossy_bounces = 2; y.transmission_bounces = 4; y.sample_clamp_indirect = 5; y.caustics_reflective = y.caustics_refractive = False
    r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '16'; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('TH', 4)); s.view_settings.view_transform = 'Standard'; return o


def ramp(name, stops, power, axis='Z'):
    """a sky painted on a wall far away"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; L = m.node_tree.links; n.clear(); g, q, r, e, o = [n.new('ShaderNode' + k) for k in ('TexCoord', 'SeparateXYZ', 'ValToRGB', 'Emission', 'OutputMaterial')]; L.new(g.outputs['Generated'], q.inputs[0]); L.new(q.outputs[axis], r.inputs[0]); L.new(r.outputs[0], e.inputs[0]); L.new(e.outputs[0], o.inputs[0]); e.inputs[1].default_value = power; C = r.color_ramp
    for i, (p, c) in enumerate(stops): z = C.elements[i] if i < 2 else C.elements.new(p); z.position = p; z.color = hexc(c)
    return m


def plant(x, y, z, h, pot, leaf, n=26, sp=.16, seed=1):
    import random; r = random.Random(seed); cyl(x, y, z + .07, .07, .14, pot)
    for i in range(n):
        a = r.uniform(0, 6.28); k = r.uniform(.25, 1); P = []
        for j in range(9): u = j / 8; P.append((x + math.cos(a) * sp * k * u ** 1.3, y + math.sin(a) * sp * k * u ** 1.3, z + .13 + h * (.5 + .5 * k) * (u - .55 * u * u * k)))
        c = bpy.data.curves.new('l', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .011; c.bevel_resolution = 1; q = c.splines.new('POLY'); q.points.add(8)
        for a_, (b, p) in enumerate(zip(q.points, P)): b.co = (*p, 1); b.radius = math.sin(math.pi * (a_ / 8) ** .7) * 1.5 + .08
        o = bpy.data.objects.new('l', c); bpy.context.collection.objects.link(o); c.materials.append(leaf)


# the same pieces, thousands of times: one mesh for all the boxes, one for the balls, one for the poles (bpy.ops looks at the whole scene for each new object)
_mesh = {}
def quick():
    """box, ball and cyl of the big places (roof, street) without bevel"""
    def shared(kind, make):
        def put_(loc, scale, m, rot=(0, 0, 0)):
            k = (kind, m.name)
            if k not in _mesh: make(); o = bpy.context.object; me = o.data; bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(m); _mesh[k] = me
            o = bpy.data.objects.new(kind, _mesh[k]); o.location = loc; o.scale = scale; o.rotation_euler = rot; bpy.context.scene.collection.objects.link(o); return o
        return put_
    def smooth(f):
        def g(): f(); bpy.ops.object.shade_smooth()
        return g
    b_ = shared('box', lambda: bpy.ops.mesh.primitive_cube_add(size=1)); s_ = shared('ball', smooth(lambda: bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=24, ring_count=12))); c_ = shared('cyl', smooth(lambda: bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=1, vertices=20)))
    return (lambda x, y, z, w, d, h, m, bev=0: b_((x, y, z), (w, d, h), m)), (lambda x, y, z, r, m, seg=0: s_((x, y, z), (r, r, r), m)), (lambda x, y, z, r, h, m, rot=(0, 0, 0), bev=0: c_((x, y, z), (r, r, h), m, rot))


# ------------------------------------------------------------------ her room: white and blue, bigger than in MY ROOM, because a phone sees more of it
def room(s, part):
    day, sun, sg, neon_, night = [part == k for k in ('day', 'sun', 'sign', 'neon', 'night')]; world(s, 'cfdaff', .34 if day else .0); Y = 2.7
    wall, wh, blue, steel = mat('wall', WHITE, .82, noise=.03, scale=70), mat('wh', 'fbfcff', .42, coat=.25), mat('blue', BLUE, .4, coat=.4), mat('st', 'd5dbea', .28, .9); wood = mat('wood', 'd9c3a5', .5, noise=.05, scale=30); cloth = mat('cloth', 'eef2ff', .95)
    X0, X1, Z0, Z1 = .56, 1.50, 1.12, 2.50                                                   # the window
    for a, b, c, d in ((-3.2, X0, 0, 3.4), (X1, 3.2, 0, 3.4), (X0, X1, 0, Z0), (X0, X1, Z1, 3.4)): box((a + b) / 2, Y + .05, (c + d) / 2, b - a, .1, d - c, wall, 0)
    box(-2.7, 0, 1.7, .1, 6, 3.4, wall, 0); box(2.7, 0, 1.7, .1, 6, 3.4, wall, 0); box(0, 0, 3.42, 6, 6, .04, mat('ceil', 'ffffff', .9), 0); box(0, 0, 0, 6, 6, .02, wood, 0); box(0, Y - .01, .06, 6, .02, .12, wh)
    for z in (Z0, Z1, (Z0 + Z1) / 2 + .2): box((X0 + X1) / 2, Y - .03, z, X1 - X0 + .07, .08, .035, wh)
    for x in (X0, (X0 + X1) / 2, X1): box(x, Y - .03, (Z0 + Z1) / 2, .035, .08, Z1 - Z0, wh)
    # outside
    if day or night:
        sky = ramp('sky', ((.30, 'fff0d8'), (.72, '6f9cff'), (.50, 'cfe0ff')) if day else ((.34, '27359a'), (.70, '060a26'), (.48, '121c5c')), 2.3 if day else .55); box(10, 60, 10, 120, .1, 60, sky, 0); R.seed(5); far = mat('far', 'aebfe6' if day else '0a1030', .9); win = [mat('w%d' % i, c, emit=p) for i, (c, p) in enumerate((('ffd9a0', 9), ('dfe8ff', 7), ('7fa2ff', 8)))]
        for i in range(34):
            x = R.uniform(2, 30); y = R.uniform(28, 50); h = R.uniform(4, 17); w = R.uniform(2, 4.4); box(x, y, h / 2 - 9, w, w, h + 4, far, 0)
            if night: [box(x + R.uniform(-.42, .42) * w, y - w / 2 - .03, h / 2 - 9 + R.uniform(-.45, .5) * (h + 4), .22, .02, .3, R.choice(win), 0) for _ in range(int(h * 1.5))]
    # a curtain, drawn to the side
    for k in range(9): cyl(X1 + .10 + k * .038, Y - .10 - .018 * (k % 2), 1.72, .024, 2.0, cloth, bev=0)
    cyl((X0 + X1) / 2 + .1, Y - .10, 2.74, .011, 1.5, steel, (0, math.pi / 2, 0))
    # the shelf on the left: glass bubbles, books, a plant. No token: a token only comes here in its own video
    for z in (.98, 1.42, 1.86, 2.26): box(-.98, Y - .15, z, 1.02, .27, .028, wh)
    for x in (-1.49, -.47): box(x, Y - .15, 1.62, .022, .25, 1.32, wh)
    if sg: st = mat('strip', BLUE, emit=13); [box(-.98, Y - .025, z - .022, .96, .01, .009, st, 0) for z in (1.42, 1.86, 2.26)]
    def bub(x, z, r, c, c2): ball(x, Y - .17, z + .014 + r, r, mat('g' + c, c, .14, coat=1)); ring(x, Y - .18, z + .014 + r, r * 1.05, r * .035, mat('r' + c, c2, .25, .7))
    bub(-.66, .98, .13, BLUE, 'e8edff'); bub(-1.24, .98, .10, 'eef2ff', '9fb2ff'); bub(-.70, 1.86, .105, '14248f', 'e8edff'); bub(-1.30, 1.42, .11, 'dfe6ff', '9fb2ff'); bub(-.92, 1.42, .075, BLUE, 'e8edff')
    for i, (c, h) in enumerate((('f7f9ff', .25), (BLUE, .28), ('f7f9ff', .24), (NAVY, .27), ('8fa6ff', .22))): box(-.76 + i * .050, Y - .15, 1.42 + .014 + h / 2, .042, .18, h, mat('b%d' % i, c, .55))
    plant(-1.16, Y - .15, 1.86 + .014, .30, wh, mat('leaf', '2f8f66', .5), 22, .17); cyl(-1.02, Y - .15, 2.26 + .10, .05, .2, blue); box(-.72, Y - .13, 2.26 + .13, .2, .02, .24, mat('fr', NAVY, .4)); box(-.72, Y - .142, 2.26 + .13, .165, .008, .205, mat('pic', '8fa6ff', .6))
    # the desk with the map, and the first coffee of the day
    box(1.02, Y - .36, .80, 1.35, .62, .035, wh); cyl(.86, Y - .30, .825, .10, .015, steel); box(.86, Y - .27, .95, .035, .02, .24, steel)
    if day or sun: screen(.86, Y - .30, 1.24, .60, .42, os.environ['SCREEN'], 1.1 if day else 0)
    elif night: screen(.86, Y - .30, 1.24, .60, .42, os.environ['SCREEN'], 2.4); light('AREA', .86, Y - .34, 1.24, (.4, 0, 1.3), '6f8fff', 7, .5)
    else: box(.86, Y - .28, 1.24, .63, .03, .45, mat('scoff', '05070f', .3))
    cyl(1.36, Y - .42, .865, .042, .095, blue); ring(1.41, Y - .42, .868, .026, .008, blue, (math.pi / 2, 0, 0)); cyl(1.5, Y - .25, .83, .07, .012, steel); cyl(1.5, Y - .25, 1.05, .007, .44, steel); cyl(1.45, Y - .28, 1.28, .07, .10, wh)
    lampm = mat('globe', 'fff3df' if night else 'ffffff', .4, emit=3.2 if night else 0); ball(-1.72, 1.9, 2.62, .17, lampm); cyl(-1.72, 1.9, 3.1, .004, .62, steel); plant(-2.1, 2.2, .0, 1.25, mat('pot', BLUE, .5), mat('leaf2', '2a7f5c', .5), 34, .42, 3)
    box(2.64, 1.2, 1.75, .02, .9, 1.2, mat('post', NAVY, .5)); box(2.62, 1.2, 1.75, .02, .74, 1.04, mat('post2', BLUE, .5))
    if neon_: [(o.data.materials.clear(), o.data.materials.append(mat('off', '000000', 1))) for o in list(bpy.data.objects) if o.type in ('MESH', 'CURVE')]; neon('NEXORA', 0, Y - .06, 2.78, .205, 'ffffff', 1, gap=.55, r=.0125)
    if sg: light('AREA', 0, Y - .3, 2.88, (0, Y + .3, 2.88), '3d5cff', 2.4, 1.4, .2)
    if day: light('AREA', -1.5, -1.6, 3.2, (0, 2.6, 1.6), 'ffffff', 46, 1.8); light('AREA', 1.9, -.4, 3.0, (.3, 2.7, 1.2), 'a9bcff', 20, 1.4); light('AREA', 1.03, Y + .25, 1.8, (.3, 0, 1.0), 'fff1dc', 26, .9, 1.3)
    if night: light('POINT', -1.72, 1.9, 2.62, (0, 0, 0), 'ffd9a8', 4.5, .17)
    if sun:                                                                                  # the sun comes in over the camera, through another window: its panes lie on the wall
        d = Vector((1.15, 1.9, -.78)).normalized(); l = light('SUN', 0, 0, 0, d, 'ffbe78', 7.5); l.data.angle = .012; c = Vector((-.30, Y, 1.98)) - d * 3.1; u = d.cross(Vector((0, 0, 1))).normalized(); v = u.cross(d); k = mat('k', '000000', 1)
        def bar(a, b, w, h): bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.scale = (w, h, 1); q = c + u * a + v * b; o.location = q; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o.data.materials.append(k)
        W_, H_ = 1.25, 1.35; bar(0, 5 + H_ / 2, 20, 10); bar(0, -5 - H_ / 2, 20, 10); bar(-5 - W_ / 2, 0, 10, 20); bar(5 + W_ / 2, 0, 10, 20); bar(0, 0, .055, H_); [bar(0, z, W_, .055) for z in (-.22, .24)]
        [setattr(o, 'visible_shadow', False) for o in bpy.data.objects if o.type == 'MESH' and (abs(o.location.z - 3.42) < .01 or abs(abs(o.location.x) - 2.7) < .01)]


def mug(s):
    """the first coffee of the day, close to the phone (on nothing: RGBA)"""
    world(s, 'dfe6ff', .55); s.render.film_transparent = True; g = mat('glaze', BLUE, .22, coat=.8); w = mat('in', 'fbfcff', .3, coat=.5); c = mat('cof', '2a1408', .12, coat=1)
    import bmesh; me = bpy.data.meshes.new('mug'); b = bmesh.new(); P = [(0, 0), (.036, 0), (.041, .004), (.0425, .012), (.0425, .096), (.0415, .0985), (.0395, .0985), (.0385, .096), (.0385, .010), (0, .008)]; N = 96
    R_ = [[b.verts.new((r * math.cos(2 * math.pi * i / N), r * math.sin(2 * math.pi * i / N), z)) for i in range(N)] for r, z in P[1:-1]]; [b.faces.new((A[i], A[(i + 1) % N], B[(i + 1) % N], B[i])) for A, B in zip(R_, R_[1:]) for i in range(N)]; b.faces.new(R_[0][::-1]); b.faces.new(R_[-1]); b.to_mesh(me); o = bpy.data.objects.new('mug', me); bpy.context.collection.objects.link(o); me.materials.append(g); me.materials.append(w)
    for f in me.polygons: f.use_smooth = True; f.material_index = int(math.hypot(f.center.x, f.center.y) < .0405 and f.center.z > .009)
    cyl(0, 0, .086, .0385, .002, c, bev=0); h = tube([[(.040 + .024 * math.sin(math.pi * k / 20), .022 + .052 * k / 20) for k in range(21)]], .0058, g); h.rotation_euler.z = math.radians(-28); N_ = bpy.data.curves.new('n', 'FONT'); N_.body = 'nexora'; N_.size = .0165; N_.align_x = 'CENTER'; N_.extrude = .0006; t = bpy.data.objects.new('n', N_); bpy.context.collection.objects.link(t); t.data.materials.append(w); t.location = (0, -.0428, .050); t.rotation_euler = (math.pi / 2, 0, 0)
    light('AREA', -.25, -.3, .35, (0, 0, .05), 'ffe2b8', 3.2, .18); light('AREA', .3, -.1, .2, (0, 0, .05), 'bcd0ff', 1.6, .2); light('AREA', 0, .3, .25, (0, 0, .08), 'ffffff', 1.4, .2)
    d = bpy.data.cameras.new('c'); q = bpy.data.objects.new('c', d); bpy.context.collection.objects.link(q); s.camera = q; q.location = (0, -.42, .185); q.rotation_euler = (Vector((0, 0, .050)) - q.location).to_track_quat('-Z', 'Y').to_euler(); d.lens = 85; r = s.render; r.resolution_x = r.resolution_y = 900; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'; s.cycles.samples = 64; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.view_settings.view_transform = 'Standard'; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('TH', 4))


# ------------------------------------------------------------------ the roof, when the sun is about to go
def roof(s):
    box, ball, cyl = quick()
    world(s, 'ff9f86', .42); sky = ramp('sky', ((.30, 'ffc46a'), (.80, '2f46d8'), (.345, 'ff9a62'), (.40, 'ff7d8e'), (.48, 'c77be6'), (.60, '6f7df2')), 1.25); box(0, 90, 12, 200, .1, 80, sky, 0); sunm = mat('sun', 'fff0c0', emit=34); ball(13.5, 80, 6.6, 3.0, sunm); R.seed(11); body = [mat('bd%d' % i, c, .85) for i, c in enumerate(('5a4a96', '6d5aa8', '4b4490', '7f66ac'))]; win = [mat('w%d' % i, c, emit=p) for i, (c, p) in enumerate((('ffd9a0', 4), ('ffb46a', 4), ('fff1d6', 3.4)))]
    for i in range(70):
        x = R.uniform(-32, 32); y = R.uniform(26, 62); h = R.uniform(3, 15) * (1 + (y - 26) / 60); w = R.uniform(2.2, 5); z = -12; box(x, y, z + h / 2, w, w, h, body[i % 4], 0)
        if R.random() < .4: cyl(x, y, z + h + .7, .06, 1.6, body[0], bev=0)
        for _ in range(int(h * 1.3)):
            if R.random() < .6: box(x + R.uniform(-.43, .43) * w, y - w / 2 - .03, z + R.uniform(.05, .97) * h, .24, .02, .32, R.choice(win), 0)
    bar = mat('bar', 'eef2ff', .35, .2); [box(i * .15, 2.9, .60, .016, .016, .86, bar, 0) for i in range(-24, 25)]; box(0, 2.9, 1.04, 8, .05, .035, bar); box(0, 2.9, .16, 8, .03, .025, bar); box(0, 1.5, 0, 10, 5, .02, mat('deck', 'b58a86', .6, noise=.1, scale=14), 0); bulb = mat('bulb', 'ffd28a', emit=34); wire = mat('wire', '2a2350', .6)
    for (x0, z0, y0), (x1, z1, y1), sag in (((-3, 2.95, 1.2), (3, 2.55, 2.9), .30), ((-3, 2.5, 2.9), (3, 3.05, 1.5), .26)):
        P = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4 * t * (1 - t)) for t in [i / 30 for i in range(31)]]; c = bpy.data.curves.new('w', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .004; p = c.splines.new('POLY'); p.points.add(30); [setattr(a, 'co', (*b, 1)) for a, b in zip(p.points, P)]; u = bpy.data.objects.new('w', c); bpy.context.collection.objects.link(u); c.materials.append(wire); [ball(a, b, d - .05, .030, bulb, 24) for a, b, d in P[1::3]]
    wood = mat('wd', 'e8d8c8', .6); box(-1.75, 2.35, .30, 1.1, .45, .6, mat('planter', BLUE, .5)); [plant(-2.15 + i * .28, 2.35, .45, .75, mat('pt', BLUE, .5), mat('lf', '3c8a62', .5), 20, .24, i + 4) for i in range(4)]; box(1.7, 2.3, .42, .9, .5, .05, wood)
    light('SUN', 0, 0, 0, (-.42, -1, -.16), 'ffb070', 2.6).data.angle = .05


# ------------------------------------------------------------------ the street at noon: she walks, the phone in front of her, and the street goes away behind. The people behind her are all the same man
SPEED, STEP = 1.15, .96                                   # metres a second; steps: one stride in STEP⁻¹ seconds
MEN = [(-1.02, 3.7), (.98, 4.3), (.42, 5.6), (1.58, 6.4), (-1.72, 6.9), (-.55, 7.2), (1.02, 8.2), (-1.15, 8.9), (1.78, 9.7), (.45, 10.5), (-1.95, 11.2), (.98, 12.6)]          # to the right, where the picture is free when she moves aside


def limb(name, r0, r1, L, m):
    """a limb that hangs from its joint"""
    bpy.ops.mesh.primitive_cone_add(radius1=r1, radius2=r0, depth=L, vertices=24, location=(0, 0, 0)); o = bpy.context.object; o.data.transform(__import__('mathutils').Matrix.Translation((0, 0, -L / 2))); bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.name = name; return o


_coat = []
def COAT():
    if not _coat: _coat.extend([mat('coat', '22357f', .8, noise=.05, scale=60), mat('skin', 'f2f4fa', .35, coat=.5), mat('dark', '0d1740', .55, coat=.2)])
    return _coat


def man(coat, skin, dark):
    """the same coat, the same hat, the same nobody"""
    root = bpy.data.objects.new('man', None); bpy.context.collection.objects.link(root); P = {}
    def add(k, o, at, par=root): o.parent = par; o.location = at; P[k] = o; return o
    bpy.ops.mesh.primitive_cone_add(radius1=.235, radius2=.165, depth=.92, vertices=48); b = bpy.context.object; bpy.ops.object.shade_smooth(); b.scale = (1, .68, 1); b.data.materials.append(coat); add('body', b, (0, 0, 1.06)); sh = ball(0, 0, 0, .185, coat, 32); sh.scale = (1.12, .66, .42); add('sh', sh, (0, 0, 1.49)); add('neck', cyl(0, 0, 0, .055, .14, skin, bev=0), (0, 0, 1.58)); hd = ball(0, 0, 0, .108, skin, 48); hd.scale = (.88, 1, 1.14); add('head', hd, (0, 0, 1.735))
    shirt = box(0, 0, 0, .085, .02, .20, skin, 0); add('shirt', shirt, (0, -.118, 1.46)); tie = box(0, 0, 0, .032, .012, .22, mat('tie', BLUE, .5), 0); add('tie', tie, (0, -.131, 1.44))
    br = cyl(0, 0, 0, .178, .012, dark, bev=0); br.scale = (.92, 1.05, 1); add('brim', br, (0, 0, 1.795)); cr = ball(0, 0, 0, .118, dark, 40); cr.scale = (.90, 1.02, 1.0); add('crown', cr, (0, 0, 1.815))
    for k, x in (('l', -1), ('r', 1)):
        t = add('th' + k, limb('th', .085, .065, .44, dark), (.085 * x, 0, .84)); c = add('ca' + k, limb('ca', .063, .046, .40, dark), (0, 0, -.43), t); f = box(0, 0, 0, .085, .24, .07, dark, .01); add('ft' + k, f, (0, -.05, -.41), c); a = add('ua' + k, limb('ua', .066, .052, .31, coat), (.222 * x, 0, 1.475)); e = add('fa' + k, limb('fa', .052, .040, .27, coat), (0, 0, -.30), a); h = ball(0, 0, 0, .042, skin, 20); add('ha' + k, h, (0, 0, -.30), e)
    bag = box(0, 0, 0, .09, .40, .28, dark, .015); add('bag', bag, (0, 0, -.49), P['far']); return root, P


def walk(P, root, x, y, ph):
    """one stride: both legs, both arms, the hips that rise twice"""
    root.location = (x, y, .028 * abs(math.sin(2 * math.pi * ph)) - .012); w = 2 * math.pi * ph
    for k, o in (('l', 0), ('r', math.pi)): a = math.sin(w + o); P['th' + k].rotation_euler.x = math.radians(-25 * a); P['ca' + k].rotation_euler.x = math.radians(8 + 40 * max(0, math.sin(w + o + 1.9)) ** 1.5); P['ua' + k].rotation_euler.x = math.radians(20 * a); P['fa' + k].rotation_euler.x = math.radians(-14 - 10 * max(0, -a))
    P['bag'].rotation_euler.x = math.radians(10 * math.sin(w)); root.rotation_euler.z = math.radians(2.2 * math.sin(w))


def street(s):
    """a white and blue town: shops with awnings on both sides, trees, lamps, a tram line of sun and shade on the floor"""
    men = [man(*COAT()) for _ in MEN]; box, ball, cyl = quick()
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; world(s, 'bcd3ff', .70); sky = ramp('sky', ((.187, 'eaf2ff'), (.467, '3f78ff'), (.28, 'a9c8ff')), 1.35); box(0, 190, 70, 400, .1, 240, sky, 0); light('SUN', 0, 0, 0, (.20, .90, -.72), 'ffeccf', 5.2).data.angle = .01; R.seed(21)
    pave = mat('pave', 'dfe3ec', .75, noise=.06, scale=22); box(0, 60, -.05, 9, 190, .1, pave, 0); gr = mat('gr', 'b9c1d4', .8); [box(0, y, .002, 9, .018, .004, gr, 0) for y in [-30 + i * 1.2 for i in range(140)]]; [box(x, 60, .002, .018, 190, .004, gr, 0) for x in (-2.4, -1.2, 0, 1.2, 2.4)]
    F = [mat('f%d' % i, c, .8, noise=.04, scale=18) for i, c in enumerate(('f4f6fc', 'dfe7fb', 'fbf4ea', 'c9d7fb', 'ffffff', 'e9ddd2'))]; G = mat('glass', '2a3c78', .08, coat=1); G2 = mat('glass2', '9fc0ff', .10, coat=1, emit=.12); tr = mat('trim', 'ffffff', .5); A = [mat('a%d' % i, c, .7) for i, c in enumerate((BLUE, 'f7f9ff', '7fa2ff', '0f2a9c'))]; warm = mat('warm', 'ffdca8', emit=2.4)
    for sd in (-1, 1):
        y = -34.; i = 0
        while y < 120:
            L = R.uniform(5, 8.5); h = R.uniform(7, 15); x = sd * (4.4 + R.uniform(0, .35)); f = R.choice(F); box(x + sd * 3, y + L / 2, h / 2, 6, L - .05, h, f, 0); q = x + sd * .0
            box(q - sd * .03, y + L / 2, 1.45, .08, L * .82, 2.3, G2 if i % 3 else G, 0); box(q - sd * .05, y + L / 2, 2.78, .12, L * .9, .36, R.choice(A), 0); [box(q - sd * .07, y + L * .09 + k * L * .82 / 3, 1.45, .08, .07, 2.3, tr, 0) for k in range(4)]; box(q - sd * .02, y + L * R.uniform(.3, .7), 1.6, .06, .9, .5, warm, 0)
            if R.random() < .75: a = box(q - sd * .62, y + L / 2, 2.52, 1.25, L * .84, .035, R.choice(A), 0); a.rotation_euler.y = math.radians(sd * 17)
            for z in [3.7 + 1.55 * k for k in range(int((h - 4) / 1.55) + 1)]: [(box(q - sd * .03, y + L * (k + .5) / 3, z, .07, L * .17, .98, G, 0), box(q - sd * .07, y + L * (k + .5) / 3, z - .53, .16, L * .21, .05, tr, 0)) for k in range(3)]
            y += L; i += 1
    tb, bench, bench2 = mat('tb', 'a9b2c8', .8), mat('bench', BLUE, .5), mat('bench2', BLUE, .5); bark, leaf = mat('bark', '7a6a62', .9), [mat('lf%d' % i, c, .7) for i, c in enumerate(('4f9f6e', '6fb87f', '3f8a63'))]; lamp = mat('lp', '24357e', .4, .6); gl = mat('gl', 'ffffff', .3, emit=.5)
    for k, y in enumerate(range(-30, 118, 7)):
        for sd in (-1, 1):
            x = sd * 2.75
            if (k + (sd > 0)) % 2: cyl(x, y, 1.5, .07, 3.0, bark, bev=0); box(x, y, .03, .9, .9, .05, tb); [ball(x + R.uniform(-.75, .75), y + R.uniform(-.75, .75), 3.5 + R.uniform(-.55, .95), R.uniform(.32, .62), R.choice(leaf), 14) for _ in range(20)]
            else: cyl(x, y, 1.75, .035, 3.5, lamp, bev=0); ball(x, y, 3.55, .15, gl, 24)
    for y, sd in ((-22, 1), (-9, -1), (4, 1), (17, -1), (31, 1), (47, -1)): box(sd * 3.25, y, .45, .5, 1.7, .06, bench); box(sd * 3.47, y, .74, .05, 1.7, .4, bench2); [box(sd * 3.25, y + k, .22, .4, .05, .44, lamp, 0) for k in (-.7, .7)]
    return men


if __name__ == '__main__':
    k, out = sys.argv[1:3]; scale = float(sys.argv[3]) if len(sys.argv) > 3 else .4; n = int(sys.argv[4]) if len(sys.argv) > 4 else 32; s = M.clear(); out = os.path.abspath(out)
    if k == 'street':
        i, m = int(sys.argv[5]), int(sys.argv[6]); st = int(sys.argv[7]) if len(sys.argv) > 7 else 2; a, z = (int(v) for v in sys.argv[8:10]) if len(sys.argv) > 9 else (380, 720); os.makedirs(out, exist_ok=True); C = street(s); c = camera(s, scale, n); s.render.use_persistent_data = True; y = s.cycles; y.max_bounces = 2; y.diffuse_bounces = y.glossy_bounces = 1; y.use_fast_gi = True; y.fast_gi_method = 'REPLACE'
        for f in list(range(a, z, st))[i::m]:
            p = f'{out}/{f:04d}.exr'
            if os.path.exists(p): continue
            t = f / 30; y0 = -SPEED * (t - 12); c.location = (CAM[0], CAM[1] + y0, CAM[2])
            for (P0, P), (x, d) in zip(C, MEN): walk(P, P0, x, y0 + d, t * STEP)
            s.render.filepath = p[:-4] + '.tmp.exr'; bpy.ops.render.render(write_still=True); os.rename(p[:-4] + '.tmp.exr', p)
    elif k == 'mug': mug(s); s.render.filepath = out; bpy.ops.render.render(write_still=True)
    else: a, *p = k.split('-'); room(s, p[0]) if a == 'room' else roof(s); camera(s, scale, n); s.render.filepath = out; bpy.ops.render.render(write_still=True)
