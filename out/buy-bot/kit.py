"""The 3D pieces of the buy pictures, for Blender's Cycles (`pip install bpy`): the $NEXORA coin, glass bubbles, wires of light, puffy letters, lamps.
Every scene is drawn in layers (behind Mandy, in front of her) and saved as linear light in .npy; post.py puts her in and adds the words."""
import math, os, sys, json
import bpy, numpy as np
from mathutils import Vector, Matrix, Euler
H = os.path.dirname(os.path.abspath(__file__)); D = bpy.data


def lin(h):                     # '#rrggbb' → linear
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple(((v + .055) / 1.055) ** 2.4 if v > .04 else v / 12.92 for v in c)


BLUE, DEEP, GREEN, GOLD, SILVER = lin('#2b3cff'), lin('#0a0f5c'), lin('#22ff8c'), lin('#ffb54a'), (.86, .88, .93)


def start(w, h, spp=64, cam=(0, -12, 0), look=(0, 0, 0), lens=70, fstop=None, focus=None, world=(0, 0, 0)):
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
    S.render.engine = 'CYCLES'; c = S.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 10; c.transmission_bounces = 10; c.transparent_max_bounces = 24; c.glossy_bounces = 5; c.diffuse_bounces = 3
    c.sample_clamp_indirect = 6; c.caustics_reflective = False; c.caustics_refractive = False; c.blur_glossy = .6
    S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = w, h, 100; S.render.film_transparent = True
    S.render.threads_mode = 'FIXED'; S.render.threads = int(os.environ.get('TH', 4)); S.render.use_persistent_data = True
    W = D.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (*world, 1); W.node_tree.nodes['Background'].inputs[1].default_value = 1
    k = D.cameras.new('c'); o = D.objects.new('c', k); S.collection.objects.link(o); S.camera = o; o.location = cam; o.rotation_euler = (Vector(look) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); k.lens = lens; k.sensor_width = 36; k.sensor_fit = 'HORIZONTAL'
    if fstop: k.dof.use_dof = True; k.dof.aperture_fstop = fstop; k.dof.focus_distance = focus or (Vector(look) - Vector(cam)).length; k.dof.aperture_blades = 0
    return S


def link(o, front=False): bpy.context.scene.collection.objects.link(o); o['front'] = front; return o


# --- materials
def mat(name, kind='ShaderNodeBsdfPrincipled', **kw):
    m = D.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); out = t.nodes.new('ShaderNodeOutputMaterial'); b = t.nodes.new(kind); t.links.new(b.outputs[0], out.inputs[0])
    for k, v in kw.items():
        s = b.inputs[k.replace('_', ' ')]; s.default_value = (*v, 1) if hasattr(v, '__len__') and len(v) == 3 and s.type == 'RGBA' else v
    return m


metal = lambda c, r=.16: mat('metal', Base_Color=c, Metallic=1., Roughness=r)
def enamel(c, r=.22, coat=1.): return mat('enamel', Base_Color=c, Metallic=.55, Roughness=r, Coat_Weight=coat, Coat_Roughness=.03)
glow = lambda c, s: mat('glow', 'ShaderNodeEmission', Color=c, Strength=s)


def glass(tint=(1, 1, 1), thin=.0, rim=None, rs=1., pw=4.2):
    """a soap bubble: clear in the middle, a mirror near the edge, and a little light of its own colour there"""
    m = D.materials.new('glass'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); n = t.nodes.new; L = t.links.new
    out = n('ShaderNodeOutputMaterial'); tr = n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*tint, 1); gl = n('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .07
    lw = n('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .32; cr = n('ShaderNodeMath'); cr.operation = 'MULTIPLY_ADD'; cr.inputs[1].default_value = .62; cr.inputs[2].default_value = .055 + thin; L(lw.outputs['Fresnel'], cr.inputs[0]); cc = n('ShaderNodeCombineColor'); [L(cr.outputs[0], cc.inputs[i]) for i in range(3)]; L(cc.outputs[0], gl.inputs['Color']); mx = n('ShaderNodeAddShader'); L(tr.outputs[0], mx.inputs[0]); L(gl.outputs[0], mx.inputs[1])       # light is only added: a bubble never darkens what is behind it
    if rim:
        e = n('ShaderNodeEmission'); e.inputs[0].default_value = (*rim, 1); p = n('ShaderNodeMath'); p.operation = 'POWER'; L(lw.outputs['Facing'], p.inputs[0]); p.inputs[1].default_value = pw; q = n('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.inputs[1].default_value = rs; L(p.outputs[0], q.inputs[0]); L(q.outputs[0], e.inputs[1]); a = n('ShaderNodeAddShader'); L(mx.outputs[0], a.inputs[0]); L(e.outputs[0], a.inputs[1]); L(a.outputs[0], out.inputs[0])
    else: L(mx.outputs[0], out.inputs[0])
    return m


# --- lamps: big soft ones, like in a studio; they show in every reflection
def lamp(at, to=(0, 0, 0), size=4., size_y=None, c=(1, 1, 1), p=400., see=False):
    l = D.lights.new('a', 'AREA'); l.shape = 'ELLIPSE'; l.size = size; l.size_y = size_y or size; l.color = c; l.energy = p; o = link(D.objects.new('a', l)); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = see; return o


# --- the coin
def ring_profile(pts, n=256):
    """(radius, height) turned around Z"""
    v, f = [], []
    for i in range(n):
        a = 2 * math.pi * i / n; v += [(r * math.cos(a), r * math.sin(a), z) for r, z in pts]
    m = len(pts)
    for i in range(n):
        j = (i + 1) % n
        for k in range(m - 1): f.append((i * m + k, j * m + k, j * m + k + 1, i * m + k + 1))
    me = D.meshes.new('r'); me.from_pydata(v, [], f); me.update(); me.shade_smooth(); return me


def flat(polys, depth, bevel, z=0., mt=None):
    """thick flat shape from outlines (the first is the outside, the others are holes)"""
    cu = D.curves.new('p', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = depth; cu.bevel_depth = bevel; cu.bevel_resolution = 4; cu.offset = -bevel
    for p in polys:
        s = cu.splines.new('POLY'); s.points.add(len(p) - 1); [setattr(s.points[i], 'co', (x, y, 0, 1)) for i, (x, y) in enumerate(p)]; s.use_cyclic_u = True
    o = D.objects.new('p', cu); o.location.z = z; mt and cu.materials.append(mt); return o


MT = {}
def coin_parts():
    """blue enamel between a golden edge and the silver mark of NEXORA (the hexagon with the N of the site's icon)"""
    if MT.get('me') and MT['me'][0].name in D.meshes: return MT['me'], MT['ob']
    gold, silver, blue = metal(lin('#ffc061'), .17), metal(SILVER, .13), enamel(lin('#1626e0'), .25); reed = metal(lin('#f0a840'), .24)
    R, T = 1., .085
    rim = ring_profile([(.865, 0), (.865, T * .86), (.878, T), (.965, T), (.992, T * .8), (1., T * .55), (1., -T * .55), (.992, -T * .8), (.965, -T), (.878, -T), (.865, -T * .86), (.865, 0)]); rim.materials.append(gold)
    face = ring_profile([(0, T * .52), (.87, T * .52), (.87, -T * .52), (0, -T * .52)]); face.materials.append(blue)
    teeth = D.meshes.new('t'); v, f = [], []; n = 132
    for i in range(n):
        for s, a0 in ((1.012, .18), (1.012, .5), (.99, .6), (.99, .98)):
            a = 2 * math.pi * (i + a0) / n; v += [(s * math.cos(a), s * math.sin(a), T * .5), (s * math.cos(a), s * math.sin(a), -T * .5)]
    m = len(v) // 2
    for i in range(m): j = (i + 1) % m; f.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    teeth.from_pydata(v, [], f); teeth.update(); teeth.materials.append(reed)
    hx = lambda r: [(r * math.sin(k * math.pi / 3), r * math.cos(k * math.pi / 3)) for k in range(6)]
    obs = []
    for side in (1, -1):
        h = flat([hx(.70), hx(.625)], .018, .012, T * .62 * side, silver)
        w, a, b = .085, .245, .30            # the N: two posts and the diagonal, one outline
        d = w * 1.28
        N = [(-a - w, -b - w), (-a - w, b + w), (-a + w * .35, b + w), (a - w, -b + d * 1.0), (a - w, b + w), (a + w, b + w), (a + w, -b - w), (a - w * .35, -b - w), (-a + w, b - d * 1.0), (-a + w, -b - w)]
        q = flat([[(x * side, y) for x, y in N][::side]], .022, .014, T * .66 * side, silver); obs += [h, q]
    dots = [D.meshes.new('d')]; import bmesh; bm = bmesh.new()
    for i in range(72):
        a = 2 * math.pi * i / 72
        for side in (1, -1): bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.0135, matrix=Matrix.Translation((.805 * math.cos(a), .805 * math.sin(a), T * .55 * side)))
    bm.to_mesh(dots[0]); dots[0].materials.append(gold); dots[0].shade_smooth()
    MT['me'] = [rim, face, teeth, dots[0]]; MT['ob'] = [(o.data, o.location.copy()) for o in obs]; return MT['me'], MT['ob']


def coin(at, r=1., rot=(0, 0, 0), front=False):
    """rot: turn to the side, nod, roll — in degrees; zero looks at the camera (which looks along +Y)"""
    me, ob = coin_parts(); e = link(D.objects.new('coin', None), front); M = Matrix.Translation(at) @ Euler([math.radians(v) for v in (rot[1], rot[2], rot[0])], 'XYZ').to_matrix().to_4x4() @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Scale(r, 4); out = []
    for m in me: o = link(D.objects.new('c', m), front); o.matrix_world = M; out.append(o)
    for c, l in ob: o = link(D.objects.new('c', c), front); o.matrix_world = M @ Matrix.Translation(l); out.append(o)
    return out


# --- spheres, wires
_sph = {}
def ball(at, r, mt, front=False, seg=160):
    me = D.meshes.get('sph')
    if not me:
        import bmesh; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1); me = D.meshes.new('sph'); bm.to_mesh(me); me.shade_smooth(); me.materials.append(None)
    o = link(D.objects.new('b', me), front); o.location = at; o.scale = (r, r, r); o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mt; return o


def wire(pts, w, mt, front=False):
    cu = D.curves.new('w', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = w; cu.bevel_resolution = 3; cu.resolution_u = 32; s = cu.splines.new('BEZIER'); s.bezier_points.add(len(pts) - 1)
    for b, p in zip(s.bezier_points, pts): b.co = p[:3]; b.handle_left_type = b.handle_right_type = 'AUTO'; b.radius = p[3] if len(p) > 3 else 1
    cu.materials.append(mt); return link(D.objects.new('w', cu), front)


def arc(a, m, b, w, mt, r0=1, r1=1, front=False):
    """one clean bend from a to b, pulled towards m"""
    cu = D.curves.new('w', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = w; cu.bevel_resolution = 3; cu.resolution_u = 48; s = cu.splines.new('BEZIER'); s.bezier_points.add(1); p, q = s.bezier_points
    for k, c, r in ((p, a, r0), (q, b, r1)): k.co = c; k.handle_left_type = k.handle_right_type = 'FREE'; k.handle_left = k.handle_right = c; k.radius = r
    p.handle_right = a.lerp(m, .66); q.handle_left = b.lerp(m, .66); cu.materials.append(mt); return link(D.objects.new('w', cu), front)


def text(s, size, mt, at=(0, 0, 0), depth=.1, bevel=.03, off=0., font='bc600.ttf', align='CENTER', space=1., rot=0., res=8, front=False, bevmt=None):
    cu = D.curves.new('t', 'FONT'); cu.body = s; cu.font = D.fonts.load(os.path.join(H, font), check_existing=True); cu.size = size; cu.extrude = depth; cu.bevel_depth = bevel; cu.bevel_resolution = res; cu.offset = off; cu.align_x = align; cu.align_y = 'CENTER'; cu.space_character = space; cu.resolution_u = 16
    cu.materials.append(mt); o = link(D.objects.new('t', cu), front); o.location = at; o.rotation_euler = (math.pi / 2, 0, math.radians(rot)); return o


def box(at, size, mt, bevel=.05, front=False, seg=6):
    import bmesh; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, 'co', Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))) for v in bm.verts]
    bevel and bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=seg, affect='EDGES', profile=.5); me = D.meshes.new('x'); bm.to_mesh(me); me.shade_smooth(); me.materials.append(mt); o = link(D.objects.new('x', me), front); o.location = at; return o


def picture(path, at, height, front=False, camera=False, power=1.):
    """a cut-out standing in the scene, lit by itself; by default only mirrors see it"""
    im = D.images.load(path); m = D.materials.new('pic'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); n = t.nodes.new; L = t.links.new; q = n('ShaderNodeTexImage'); q.image = im; e = n('ShaderNodeEmission'); e.inputs[1].default_value = power; L(q.outputs[0], e.inputs[0]); tr = n('ShaderNodeBsdfTransparent'); mx = n('ShaderNodeMixShader'); L(q.outputs[1], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); o_ = n('ShaderNodeOutputMaterial'); L(mx.outputs[0], o_.inputs[0])
    w = height * im.size[0] / im.size[1]; me = D.meshes.new('pic'); me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, height), (-w / 2, 0, height)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(); [setattr(u.data[i], 'uv', c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m); o = link(D.objects.new('pic', me), front); o.location = at; o.visible_camera = camera; o.visible_shadow = False; return o


# --- drawing
def shoot(out, layers=('back', 'front')):
    """back: everything but what stands in front of her; front: only that, on nothing"""
    S = bpy.context.scene; S.render.image_settings.file_format = 'OPEN_EXR'; S.render.image_settings.color_mode = 'RGBA'; S.render.image_settings.color_depth = '16'
    see = {o.name: o.visible_camera for o in S.objects}; W, h = S.render.resolution_x, S.render.resolution_y
    for l in layers:
        fr = [o for o in S.objects if o.get('front')]
        if l == 'front' and not fr: continue
        for o in S.objects: o.visible_camera = see[o.name] and ((o.get('front', False)) == (l == 'front'))
        S.render.filepath = f'{out}-{l}.exr'; bpy.ops.render.render(write_still=True); im = D.images.load(S.render.filepath); a = np.empty(W * h * 4, np.float32); im.pixels.foreach_get(a); np.save(f'{out}-{l}.npy', a.reshape(h, W, 4)[::-1].astype(np.float16)); D.images.remove(im); os.remove(S.render.filepath)
    for o in S.objects: o.visible_camera = see[o.name]
    json.dump({'cam': [list(r) for r in S.camera.matrix_world]}, open(out + '.json', 'w'))
