"""The table of the good cop: white, glossy, in daylight, with the whale on it (Blender, Cycles). Everything stands where it stands in cop.js, seen by the same lens (the numbers are those of three.js: x right, y up, z to you), so that the cut from one world to the other is a match.
    V/bin/python table.py OUT_FOLDER STATES.json i n      STATES: {name: {"cam": [h, x, y, dx, dy], "w": [x, z, s, yaw, air, press, lean, sweat], "c": the same for the lawyer, "case": 1, "box": [x, z, yaw], "plug": height or null, "fly": [x, y, z, rx, ry, rz, s, air], "table": 0/1}} → name.exr, light and how much of each point is taken (premultiplied)"""
import json, math, os, sys, numpy as np, bpy
from mathutils import Vector, Matrix, Euler
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); import whale as Wh
OUT, ST, I, N = sys.argv[1], (lambda j: j.get('states', j))(json.load(open(sys.argv[2]))), int(sys.argv[3]), int(sys.argv[4]); SCALE = float(os.environ.get('SCALE', .8)); TY = -8.15; TEX = os.environ['BLUE']; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; col = sc.collection; b3 = lambda x, y, z: Vector((x, -z, y))


def mat(n, c=None, tex=None, rough=.16, coat=.7, tr=0., metal=0., sss=0., bump=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; T = m.node_tree; b = T.nodes['Principled BSDF']; g = lambda k, v: b.inputs[k].__setattr__('default_value', v); g('Roughness', rough); g('Coat Weight', coat); g('Coat Roughness', .05); g('Transmission Weight', tr); g('Metallic', metal)
    if tex: t = T.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(tex); t.extension = 'REPEAT'; T.links.new(t.outputs['Color'], b.inputs['Base Color'])
    else: g('Base Color', (*c, 1))
    if sss: g('Subsurface Weight', sss); g('Subsurface Radius', (.25, .25, .5)); g('Subsurface Scale', .3)
    return m


BODY, BLUE, CLEAR, WHITE = mat('body', tex=TEX), mat('blue', (.010, .048, .95)), mat('clear', (.80, .86, 1.), rough=.22, tr=.25), mat('white', (.90, .92, .97), rough=.13, coat=.5); RED, LEA, BRASS = mat('red', (.70, .012, .020), rough=.55, coat=.1), mat('lea', (.20, .085, .035), rough=.38, coat=.3), mat('brass', (.90, .62, .22), rough=.22, coat=0, metal=1)


def mesh(n, V, Q, mats, UV=None, M=None, flat=False):
    m = bpy.data.meshes.new(n); m.from_pydata(np.asarray(V).tolist(), [], [list(map(int, q)) for q in Q]); m.update()
    if UV is not None:
        l = m.uv_layers.new(name='uv'); vi = np.zeros(len(m.loops), np.int32); m.loops.foreach_get('vertex_index', vi); uv = UV[vi].copy(); ls = np.zeros(len(m.polygons), np.int32); m.polygons.foreach_get('loop_start', ls); lt = np.zeros(len(m.polygons), np.int32); m.polygons.foreach_get('loop_total', lt)
        four = lt == 4; i4 = ls[four][:, None] + np.arange(4); a = uv[i4, 1]; w = (a.max(1) - a.min(1)) > .5; b = a[w]; a[w] = np.where(b < .5, b + 1, b); uv[i4, 1] = a; l.data.foreach_set('uv', uv.ravel())
    for x in mats: m.materials.append(x)
    if M is not None: m.polygons.foreach_set('material_index', np.asarray(M, np.int32))
    m.polygons.foreach_set('use_smooth', np.full(len(m.polygons), not flat)); m.update(); o = bpy.data.objects.new(n, m); col.objects.link(o); return o


def box(n, w, h, d, x, y, z, m, r=.03, par=None):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = n; o.scale = (w, d, h); o.location = b3(x, y, z); bpy.ops.object.transform_apply(location=False, scale=True); b = o.modifiers.new('b', 'BEVEL'); b.width = r; b.segments = 4; o.data.materials.append(m); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    if par: o.parent = par
    return o


# the whale, as an empty that carries it: nose to −y here (to you), its left to your right
AIRS = {}
def body(k):
    k = round(k, 3)
    if k not in AIRS: V, Q, U, M, top = Wh.whale(k); AIRS[k] = (np.c_[V[:, 1], -V[:, 0], V[:, 2]], Q, U, M, np.array([top[1], -top[0], top[2]]), V[:, 2].min())
    return AIRS[k]


class Whale:
    def __init__(s, n): s.n = n; s.e = bpy.data.objects.new(n, None); col.objects.link(s.e); s.k = None; s.o = s.p = None; s.x = []
    def air(s, k):
        k = round(k, 3)
        if k == s.k: return
        for o in (s.o, s.p):
            if o: bpy.data.objects.remove(o)
        V, Q, U, M, top, s.low = body(k); s.o = mesh(s.n + 'b', V, Q, [BODY, BLUE, CLEAR, WHITE], U, M); pv, pq = Wh.plug(np.zeros(3)); s.p = mesh(s.n + 'p', pv + top, pq, [CLEAR]); s.o.parent = s.p.parent = s.e; s.k = k; s.top = top
    def show(s, on): s.o.hide_render = s.p.hide_render = not on; [setattr(o, 'hide_render', not on) for o in s.x]
    def sit(s, x, z, sz, yaw, air, q=0, lean=0, lift=0): s.air(air); s.e.location = b3(x, TY - s.low * sz * (1 - .15 * q) - .02 + lift, z); s.e.rotation_euler = (0, lean, yaw); s.e.scale = (sz * (1 + .075 * q), sz * (1 + .075 * q), sz * (1 - .15 * q))


Wa, Co = Whale('w'), Whale('c'); Wa.air(1.); Co.air(1.)
tie = bpy.data.objects.new('tie', None); col.objects.link(tie); tie.parent = Co.e; tie.location = (0, -1.06, -.50); tie.rotation_euler = (.42, 0, 0)
for s in (1, -1):
    n, m = 40, 28; th, ph = np.meshgrid(np.linspace(0, 2 * math.pi, n, endpoint=False), np.linspace(.001, math.pi - .001, m)); X, Y, Z = np.cos(ph), np.sin(ph) * np.cos(th), np.sin(ph) * np.sin(th); u = (X + 1) / 2; P = np.stack([s * (u * .46 + .05), -Z * .10 * (.5 + u) - .012 * np.sin(Y * 14) * u, Y * (.07 + .24 * u ** .8) * (1 + .06 * np.sin(Y * 9) * u)], -1).reshape(-1, 3); Q = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]; o = mesh('t', P, Q, [RED]); o.parent = tie; Co.x.append(o)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.105, segments=32, ring_count=24); k = bpy.context.object; k.scale = (.95, .9, 1.1); k.location = (0, -.05, 0); k.parent = tie; k.data.materials.append(RED); [setattr(p, 'use_smooth', True) for p in k.data.polygons]; Co.x.append(k)
CA = bpy.data.objects.new('case', None); col.objects.link(CA); CS = [box('ca', 1.5, 1., .4, 0, .5, 0, LEA, .08, CA), box('ca', 1.52, .05, .42, 0, .70, 0, BRASS, .01, CA), *(box('ca', .16, .14, .06, x, .66, .22, BRASS, .02, CA) for x in (-.42, .42))]; bpy.ops.mesh.primitive_torus_add(major_radius=.20, minor_radius=.038, location=b3(0, 1., 0), rotation=(math.pi / 2, 0, 0)); h = bpy.context.object; h.parent = CA; h.data.materials.append(LEA); CS.append(h)


# the juice: a little box, blue and white, with a straw
def label(p):
    from PIL import Image, ImageDraw, ImageFont; F = lambda s: ImageFont.truetype(os.environ['FONT'], s); im = Image.new('RGB', (512, 768), (248, 250, 255)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 512, 210], fill=(22, 58, 250)); d.ellipse([-120, 120, 632, 300], fill=(22, 58, 250)); d.text((256, 128), 'JUICE', font=F(190), fill=(255, 255, 255), anchor='mm')
    d.ellipse([146, 372, 366, 592], fill=(255, 150, 26)); d.ellipse([160, 386, 352, 578], fill=(255, 176, 60)); [d.pieslice([172, 398, 340, 566], a + 5, a + 55, fill=(255, 208, 120)) for a in range(0, 360, 60)]; d.text((256, 676), 'for whales', font=F(74), fill=(22, 58, 250), anchor='mm'); im.save(p)
label(OUT + '/juice.png'); JB = bpy.data.objects.new('jb', None); col.objects.link(JB); jm = mat('juice', tex=OUT + '/juice.png', rough=.35, coat=.35); w, h, d_ = .52, .78, .36; V = [(-w, -d_, 0), (w, -d_, 0), (w, d_, 0), (-w, d_, 0), (-w, -d_, 2 * h), (w, -d_, 2 * h), (w, d_, 2 * h), (-w, d_, 2 * h)]; o = mesh('jb', V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], [jm, mat('jt', (.90, .92, .97), rough=.35, coat=.3)], flat=True); l = o.data.uv_layers.new(name='uv')
for f in range(6):
    for j, uv in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): l.data[f * 4 + j].uv = uv if f < 4 else (.5, .2)
o.data.polygons[4].material_index = 1; b = o.modifiers.new('b', 'BEVEL'); b.width = .035; b.segments = 3; o.parent = JB; JS = [o]; c = bpy.data.curves.new('s', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .055; q = c.splines.new('BEZIER'); q.bezier_points.add(2)
for p, co in zip(q.bezier_points, ((.22, .05, 2 * h - .1), (.28, .0, 2 * h + .72), (-.10, -.22, 2 * h + 1.02))): p.co = co; p.handle_left_type = p.handle_right_type = 'AUTO'
o = bpy.data.objects.new('s', c); col.objects.link(o); o.parent = JB; c.materials.append(BLUE); JS.append(o)

# money
bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=.16, vertices=96); CN = bpy.context.object; CN.name = 'coin'; bm_ = CN.modifiers.new('b', 'BEVEL'); bm_.width = .035; bm_.segments = 3; gold = mat('gold', (.95, .58, .13), rough=.20, coat=0, metal=1); CN.data.materials.append(gold); [setattr(p, 'use_smooth', True) for p in CN.data.polygons]; CC = [CN]
for s in (1, -1):
    bpy.ops.mesh.primitive_torus_add(major_radius=.86, minor_radius=.05, major_segments=96, minor_segments=14, location=(0, 0, .08 * s)); q = bpy.context.object; q.parent = CN; q.data.materials.append(gold); [setattr(p, 'use_smooth', True) for p in q.data.polygons]; CC.append(q)
    cu = bpy.data.curves.new('dl', 'FONT'); cu.body = '$'; cu.font = bpy.data.fonts.load(os.environ['FONT']); cu.size = 1.5; cu.extrude = .035; cu.bevel_depth = .012; cu.align_x = cu.align_y = 'CENTER'; q = bpy.data.objects.new('dl', cu); col.objects.link(q); q.parent = CN; q.location = (0, 0, .08 * s); q.rotation_euler = (0 if s > 0 else math.pi, 0, 0); cu.materials.append(gold); CC.append(q)

# the table, and the daylight
tb = mesh('table', [(-30, 1.5, TY), (30, 1.5, TY), (30, -24.5, TY), (-30, -24.5, TY)], [(3, 2, 1, 0)], [WHITE], flat=True); ed = mesh('edge', [(-30, 1.5, TY), (30, 1.5, TY), (30, 1.5, TY - .5), (-30, 1.5, TY - .5)], [(0, 1, 2, 3)], [WHITE], flat=True)
def area(p, to, size, e, c): l = bpy.data.lights.new('a', 'AREA'); l.size = size; l.energy = e; l.color = c; o = bpy.data.objects.new('a', l); o.location = b3(*p); o.rotation_euler = (b3(*to) - b3(*p)).to_track_quat('-Z', 'Y').to_euler(); col.objects.link(o)
area((-11, 7, 19), (0, -7, 7), 7, 5200, (1., .95, .87)); area((12, 1, 3), (1, -7, 7), 6, 2300, (.48, .60, 1.)); area((0, 9, 2), (0, -8, 6), 8, 1500, (.80, .88, 1.))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; T = w.node_tree; bg = T.nodes['Background']; tc, sp, rp = (T.nodes.new('ShaderNode' + k) for k in ('TexCoord', 'SeparateXYZ', 'ValToRGB')); T.links.new(tc.outputs['Generated'], sp.inputs[0]); T.links.new(sp.outputs['Z'], rp.inputs[0]); T.links.new(rp.outputs[0], bg.inputs[0]); rp.color_ramp.elements[0].color = (.30, .38, .80, 1); rp.color_ramp.elements[1].color = (.93, .95, 1., 1); rp.color_ramp.elements[1].position = .55; bg.inputs[1].default_value = .80
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); col.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = 'VERTICAL'; cam.data.angle_y = math.radians(24); cam.data.clip_end = 400; r = sc.render; r.engine = 'CYCLES'; r.film_transparent = True; r.resolution_x, r.resolution_y = int(1080 * SCALE), int(1920 * SCALE); y = sc.cycles; y.samples = int(os.environ.get('SPP', 28)); y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.max_bounces = 6; y.diffuse_bounces = 2; y.glossy_bounces = 3; y.transmission_bounces = 3; y.caustics_reflective = y.caustics_refractive = False; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('TH', 4)); sc.view_settings.view_transform = 'Standard'
for name in list(ST)[I::N]:
    p = f'{OUT}/{name}.exr'
    if os.path.exists(p): continue
    s = ST[name]; h, x, yy, dx, dy = s.get('cam', [15, .1, -3.5, 0, -.02]); d = h * 2.352; P = (x + dx * d, yy + dy * d, d * math.sqrt(1 - dx * dx - dy * dy)); cam.location = b3(*P); cam.rotation_euler = (b3(x, yy, 0) - b3(*P)).to_track_quat('-Z', 'Y').to_euler(); cam.data.dof.use_dof = True; cam.data.dof.focus_distance = d - 7.2; cam.data.dof.aperture_fstop = .9 * 1.; cam.data.dof.use_dof = False
    tb.hide_render = ed.hide_render = not s.get('table', 1); Wa.show(1); Co.show('c' in s)
    if 'fly' in s: X, Y, Z, a, b, c, sz, k = s['fly']; Wa.air(k); Wa.show(1); Wa.e.location = b3(X, Y, Z); Wa.e.rotation_euler = (a, b, c); Wa.e.scale = (sz,) * 3; Wa.p.hide_render = True
    elif 'w' in s: x_, z_, sz, yaw, k, q, lean, lift = s['w']; Wa.sit(x_, z_, sz, yaw, k, q, lean, lift); Wa.show(1); Wa.p.hide_render = s.get('plug', 0) is None; Wa.p.location = (0, 0, s.get('plug') or 0)
    else: Wa.show(0)
    if 'c' in s: x_, z_, sz, yaw, k, q, lean, lift = s['c']; Co.sit(x_, z_, sz, yaw, k, q, lean, lift); Co.show(1)
    [setattr(o, 'hide_render', 'coin' not in s) for o in CC]; r.resolution_x, r.resolution_y = (240, 240) if 'coin' in s else (int(1080 * SCALE), int(1920 * SCALE))
    if 'coin' in s: a, b = s['coin']; CN.location = b3(0, -5, 6); CN.rotation_mode = 'XYZ'; CN.rotation_euler = (a, .35, b); cam.location = b3(0, -5, 12); cam.rotation_euler = (math.pi / 2, 0, 0)
    [setattr(o, 'hide_render', 'case' not in s) for o in CS]; [setattr(o, 'hide_render', 'box' not in s) for o in JS]
    if 'case' in s: a, b, c, e = s['case']; CA.location = b3(a, TY, b); CA.rotation_euler = (0, 0, c); CA.scale = (e,) * 3
    if 'box' in s: a, b, c = s['box']; JB.location = b3(a, TY, b); JB.rotation_euler = (0, 0, c); JB.scale = (1.06,) * 3
    yc = s.get('crop', [0, 1]); r.use_border = r.use_crop_to_border = False; r.use_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0, 1, yc[0], yc[1]; r.filepath = p[:-4] + '.part.exr'; bpy.ops.render.render(write_still=True); os.rename(p[:-4] + '.part.exr', p); print('done', name, flush=True)
