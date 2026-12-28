"""Stage 11: the still of dump.js in a renderer that follows the light from the lamp to the lens (Blender's Cycles, `pip install bpy`): real shadows, light that goes a little way into the skin, every hair a hair.
    python3 poster/pathlight.py NAME.json OUT.npy '{"w":1280,"h":720,"spp":96, …}'        → linear colour, for finish.py
    key, red, gold, fill, haze: how strong the lamp, the light behind her, the one at her left, what comes from everywhere, the smoke; slat: the blind between the lamp and her (0: none); lamp: where it stands; soft: how big it is"""
import json, math, sys; import bpy, numpy as np
from mathutils import Matrix, Vector
J = json.load(open(sys.argv[1])); BIN = np.memmap(sys.argv[1][:-4] + 'bin', np.uint8, 'r'); O = {'w': 1280, 'h': 720, 'spp': 96, 'key': 1, 'red': 1, 'gold': 1, 'fill': 1, 'haze': 0, 'slat': 0, 'soft': .55, 'lamp': J['lamp'], 'to': [0, -.2, 0], 'sss': .22, 'cone': 34, 'wall': 0, **json.loads(sys.argv[3] if len(sys.argv) > 3 else '{}')}
f32 = lambda r: np.frombuffer(BIN[r[0]:r[0] + r[1] * 4].tobytes(), np.float32); u32 = lambda r: np.frombuffer(BIN[r[0]:r[0] + r[1] * 4].tobytes(), np.uint32).astype(np.int32)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; D = bpy.data


def picture(name, r, w, h):
    a = np.frombuffer(BIN[r[0]:r[0] + r[1] * 2].tobytes(), np.float16).astype(np.float32); im = D.images.new(name, w, h, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(np.nan_to_num(a)); im.pack(); return im


G = [picture(f'g{k}', r, *J['size']) for k, r in enumerate(J['g'])]; F = [picture(f'f{k}', r, J['face'], J['face']) for k, r in enumerate(J['f'])]


class Mat:
    """a material, one line for every wire"""
    def __init__(s, name):
        s.m = D.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s.n('ShaderNodeOutputMaterial')
    def n(s, kind, **kw):
        q = s.t.nodes.new(kind)
        for k, v in kw.items(): setattr(q, k, v)
        return q
    def put(s, sock, v):
        if v is None: return
        if hasattr(v, 'node') and hasattr(v, 'is_output'): s.t.links.new(v, sock)
        else: sock.default_value = (*v, 1.) if hasattr(v, '__len__') and len(v) == 3 and sock.type == 'RGBA' else v
    def img(s, im, uv, near=False):
        q = s.n('ShaderNodeTexImage', image=im, interpolation='Closest' if near else 'Linear', extension='EXTEND'); s.put(q.inputs[0], uv); return q.outputs
    def math(s, op, a, b=None, c=None, clamp=False):
        q = s.n('ShaderNodeMath', operation=op, use_clamp=clamp); [s.put(q.inputs[i], v) for i, v in enumerate((a, b, c))]; return q.outputs[0]
    def mix(s, f, a, b):
        q = s.n('ShaderNodeMix', data_type='RGBA'); s.put(q.inputs['Factor'], f); s.put(q.inputs[6], a); s.put(q.inputs[7], b); return q.outputs[2]
    def normal(s, col, strength=1.):
        """a direction kept as a colour → a direction (the scene stands in the coordinates of the engine)"""
        a = s.n('ShaderNodeVectorMath', operation='MULTIPLY_ADD'); s.put(a.inputs[0], col); a.inputs[1].default_value = (2, 2, 2); a.inputs[2].default_value = (-1, -1, -1); b = s.n('ShaderNodeVectorMath', operation='NORMALIZE'); s.put(b.inputs[0], a.outputs[0]); return b.outputs[0]
    def bsdf(s, **kw):
        q = s.n('ShaderNodeBsdfPrincipled')
        for k, v in kw.items(): s.put(q.inputs[k.replace('_', ' ')], v)
        return q
    def end(s, q): s.t.links.new(q.outputs[0], s.out.inputs[0]); return s.m


def seen(m):
    """what the camera sees directly takes the picture without light; a ray that has bounced takes the plain colour of the part"""
    return m.n('ShaderNodeLightPath').outputs['Is Camera Ray'], m.n('ShaderNodeTexCoord').outputs['Window']


def cloth(p):
    m = Mat(p['n']); q = p['mat']
    if q.get('black'): return m.end(m.bsdf(Base_Color=(.002, .002, .002), Roughness=1.))
    cam, win = seen(m); c, g = (np.array(q['c']) if len(q['c']) == 3 else np.array([.02] * 3)), m.n('ShaderNodeNewGeometry').outputs['Normal']; red = q['c'][0] > .2; wool = p['n'].startswith('coat:') and len(p['n']) > 5; felt = p['n'] == 'hat' and not red
    N = m.mix(cam, g, m.normal(m.img(G[1], win)[0])); col = m.mix(cam, tuple(c), m.img(G[0], win)[0])
    if O.get('clay'): return m.end(m.bsdf(Base_Color=(.5, .5, .5), Roughness=1., Specular_IOR_Level=0., Normal=N if O['clay'] > 1 else None))
    if wool: return m.end(m.bsdf(Base_Color=col, Roughness=.75, Normal=N, Specular_IOR_Level=.25, Sheen_Weight=.05, Sheen_Roughness=.35, Sheen_Tint=(1, .95, .88)))
    if felt: return m.end(m.bsdf(Base_Color=col, Roughness=.85, Normal=N, Specular_IOR_Level=.15, Sheen_Weight=.10, Sheen_Roughness=.45, Sheen_Tint=(1, .93, .84)))
    if red: return m.end(m.bsdf(Base_Color=col, Roughness=.55, Normal=N, Specular_IOR_Level=.35, Sheen_Weight=.05, Sheen_Tint=(1, .5, .45), Anisotropic=.5))
    return m.end(m.bsdf(Base_Color=col, Roughness=q['ro'], Metallic=q['me'], Normal=N, Specular_IOR_Level=.5))


def face():
    m = Mat('face'); uv = m.n('ShaderNodeTexCoord').outputs['UV']; a, n, k, w = [m.img(F[i], uv) for i in range(4)]; sp = m.n('ShaderNodeSeparateColor'); m.put(sp.inputs[0], k[0]); lip, eye, skin = sp.outputs[:3]
    col = a[0]; rough = m.math('ADD', m.math('MULTIPLY', lip, -.12), .50); wet = m.math('MAXIMUM', m.math('MULTIPLY', lip, .75), eye); cr = m.math('SUBTRACT', .20, m.math('MULTIPLY', eye, .175)); sss = m.math('MULTIPLY', m.math('SUBTRACT', skin, m.math('MAXIMUM', eye, m.math('MULTIPLY', lip, .6)), clamp=True), O['sss'])
    b = m.bsdf(Base_Color=col, Roughness=rough, Normal=m.normal(n[0]), Subsurface_Weight=sss, Subsurface_Radius=Vector((1., 1., 1.)), Subsurface_Scale=.075, Subsurface_Anisotropy=.6, Specular_IOR_Level=m.math('SUBTRACT', .42, m.math('MULTIPLY', eye, .42)), Coat_Weight=wet, Coat_Roughness=cr, Coat_IOR=1.45, Coat_Normal=m.normal(w[0]), Alpha=m.math('GREATER_THAN', a[1], .5))
    return m.end(b)


def neck():
    m = Mat('neck'); cam, win = seen(m); g = m.n('ShaderNodeNewGeometry').outputs['Normal']; return m.end(m.bsdf(Base_Color=m.mix(cam, (.38, .38, .38), m.mix(.42, m.img(G[0], win)[0], (0, 0, 0))), Roughness=.52, Normal=m.mix(cam, g, m.normal(m.img(G[1], win)[0])), Subsurface_Weight=O['sss'], Subsurface_Radius=Vector((1., 1., 1.)), Subsurface_Scale=.075))


def mesh(name, p, i, m, uv=None):
    q = D.meshes.new(name); n = len(i) // 3; q.vertices.add(len(p)); q.vertices.foreach_set('co', p.astype(np.float32).ravel()); q.loops.add(n * 3); q.loops.foreach_set('vertex_index', i); q.polygons.add(n); q.polygons.foreach_set('loop_start', np.arange(n, dtype=np.int32) * 3); q.polygons.foreach_set('use_smooth', np.ones(n, bool))
    if uv is not None: l = q.uv_layers.new(name='uv'); l.data.foreach_set('uv', uv[i].astype(np.float32).ravel())
    q.update(); q.validate(); q.materials.append(m); o = D.objects.new(name, q); S.collection.objects.link(o); return o


def strands(name, pts, rad, sizes, m):
    c = D.hair_curves.new(name); c.add_curves(sizes.tolist()); c.attributes['position'].data.foreach_set('vector', pts.astype(np.float32).ravel()); (c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT')).data.foreach_set('value', rad.astype(np.float32)); c.materials.append(m); o = D.objects.new(name, c); S.collection.objects.link(o); return o


def hairs(mel, rough, name='hair'):
    m = Mat(name); q = m.n('ShaderNodeBsdfHairPrincipled'); q.model = 'CHIANG'; q.parametrization = 'MELANIN'
    for k, v in {'Melanin': mel, 'Melanin Redness': .35, 'Roughness': rough, 'Radial Roughness': .42, 'Coat': 0., 'IOR': 1.38, 'Random Roughness': .25, 'Random Color': .1}.items():
        if k in q.inputs: q.inputs[k].default_value = v
    return m.end(q)


HM = np.array(J['hat']).reshape(4, 4).T; under = lambda p: (lambda h: h[:, 1] <= -.02 - 1.15 * (np.maximum(0, h[:, 2]) / 6.6) ** 2)(np.c_[p, np.ones(len(p))] @ HM.T)
for p in J['parts']:
    if p.get('skip'): continue
    if p['kind'] == 'hair':
        P, K, Q, I = f32(p['p']).reshape(-1, 3), f32(p['kb']).reshape(-1, 3), f32(p['q']).reshape(-1, 3), u32(p['i']).reshape(-1, 3); st = K[:, 0] < .5; a = np.where(st)[0][::2]; pts, w, v = P[a], np.abs(K[a, 1]), Q[a, 0]; cut = np.where(v == 0)[0]; ok = under(pts); ids = np.zeros(len(a), int); ids[cut] = 1; ids = np.cumsum(ids) - 1; ok &= np.isfinite(pts).all(1); n = np.bincount(ids[ok], minlength=len(cut)); good = n >= 3; ok &= good[ids]; strands('hair', pts[ok], w[ok] * 1.05, np.bincount(ids[ok], minlength=len(cut))[good], hairs(1.0, .28)); print('hairs', int(good.sum()))
        fall = I[(~st)[I].all(1) & under(P)[I].all(1) & (Q[I, 0] < np.where(K[I, 1] < 0, .80, .955)).all(1)]; b = Mat('fall'); mesh('fall', P, fall.ravel(), b.end(b.bsdf(Base_Color=(.004, .004, .004), Roughness=.55, Specular_IOR_Level=.2)))
    elif p['n'] == 'hair':          # the dark lining of the bob, cut off where the hat begins
        P, I = f32(p['p']).reshape(-1, 3), u32(p['i']).reshape(-1, 3); b = Mat('lining'); mesh('lining', P, I[under(P)[I].all(1)].ravel(), b.end(b.bsdf(Base_Color=(.003, .003, .003), Roughness=1.)))
    elif p['kind'] == 'lashes':
        P, A, B = f32(p['p']).reshape(-1, 4)[::2], f32(p['a']).reshape(-1, 4)[::2], f32(p['b']).reshape(-1, 4)[::2]; n = 10; brow = A[:, 1] > 1.5; strands('lashes', P[:, :3], P[:, 3] * np.where(brow, .55, .8), np.full(len(P) // n, n, np.int32), hairs(1.0, .35, 'lashes'))
    else:
        P, I = f32(p['p']).reshape(-1, 3), u32(p['i'])
        if p['n'] == 'neck': I = I.reshape(-1, 3); I = I[(P[I][:, :, 1] > -5.35).all(1)].ravel()          # what is under the roll neck pierced the jersey
        mesh(p['n'], P, I, face() if p['n'] == 'face' else neck() if p['n'] == 'neck' else cloth(p), f32(p['uv']).reshape(-1, 2) if 'uv' in p else None)

# the lights. What the engine asks of them is what reaches a surface that faces them; here they are things that stand somewhere and have a size
SMOKE = {'SPOT'}                                                                    # only the lamp is seen in the smoke
look = lambda p, to: (Vector(p) - Vector(to)).to_track_quat('Z', 'Y')
def light(kind, p, to, col, E, **kw):
    l = D.lights.new(kind, kind); d = (Vector(p) - Vector(to)).length; mx = max(col); l.color = [c / mx for c in col]; [setattr(l, k, v) for k, v in kw.items()]
    l.energy = E * mx * math.pi * (4 * math.pi * d * d if kind in ('SPOT', 'POINT') else l.size * (l.size_y if l.shape in ('RECTANGLE', 'ELLIPSE') else l.size) * math.pi * 0 + 4 * d * d) ; o = D.objects.new(kind, l); S.collection.objects.link(o); o.location = p; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = look(p, to); o.visible_volume_scatter = kind in SMOKE; return o
LP, TO = O['lamp'], O['to']; light('SPOT', LP, TO, (1.70, 1.34, .88), O['key'], shadow_soft_size=O['soft'], spot_size=math.radians(2 * O['cone']), spot_blend=.35)
far = lambda d, r=22: [d[0] * r + TO[0], d[1] * r + TO[1], d[2] * r + TO[2]]
light('AREA', far((.79, .23, -.58)), TO, (2.3, .127, .081), O['red'], shape='RECTANGLE', size=5., size_y=9.); light('AREA', far((-.88, .27, -.38)), TO, (.35, .28, .182), O['gold'], shape='RECTANGLE', size=3., size_y=9.); light('AREA', (3, -7, 10), TO, (.33, .26, .17), O['fill'] * .30, shape='RECTANGLE', size=5., size_y=3.)
if O.get('pane', 1):
    q = look(O.get('pane_at', (-6.5, 4.2, 13)), TO).to_matrix().to_4x4(); b = Mat('pane'); e = b.n('ShaderNodeEmission'); e.inputs[0].default_value = (1., .80, .52, 1); e.inputs[1].default_value = 9. * O.get('pane', 1); pm = b.end(e); f = np.array([0, 1, 2, 0, 2, 3], np.int32)
    for i in range(6):
        o = mesh('pane', np.array([[-1.35, -.16, 0], [1.35, -.16, 0], [1.35, .16, 0], [-1.35, .16, 0]]), f, pm); o.matrix_world = Matrix.Translation(O.get('pane_at', (-6.5, 4.2, 13))) @ q @ Matrix.Translation((0, (i - 2.5) * .56, 0)); o.visible_camera = o.visible_diffuse = False
W = D.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.024 * O['fill'], .019 * O['fill'], .015 * O['fill'], 1)
if O['slat']:                                                                     # a real blind: strips of card between the lamp and her
    q = look(LP, TO).to_matrix().to_4x4(); a = Vector(LP) + (Vector(TO) - Vector(LP)) * .42; b = Mat('blind'); bm = b.end(b.bsdf(Base_Color=(.05, .04, .03), Roughness=.6)); s = O['slat']
    for i in range(-14, 15): o = mesh('slat', np.array([[-9, -.5 * s * O.get('shut', .46), 0], [9, -.5 * s * O.get('shut', .46), 0], [9, .5 * s * O.get('shut', .46), 0], [-9, .5 * s * O.get('shut', .46), 0]]), np.array([0, 1, 2, 0, 2, 3], np.int32), bm); o.matrix_world = Matrix.Translation(a) @ q @ Matrix.Rotation(math.radians(O.get('lean', 0)), 4, 'Z') @ Matrix.Translation((0, (i + O.get('up', 0)) * s, 0)); o.visible_camera = False
if O['wall']:
    b = Mat('wall'); mesh('wall', np.array([[-60, -40, -O['wall']], [60, -40, -O['wall']], [60, 40, -O['wall']], [-60, 40, -O['wall']]], float), np.array([0, 1, 2, 0, 2, 3], np.int32), b.end(b.bsdf(Base_Color=(.10, .075, .055), Roughness=.8)))
if O['haze']:
    b = Mat('haze'); v = b.n('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value = O['haze']; v.inputs['Anisotropy'].default_value = .35; v.inputs['Color'].default_value = (1, .95, .88, 1); b.t.links.new(v.outputs[0], b.out.inputs['Volume']); X = np.array([[x, y, z] for x in (-30, 30) for y in (-20, 20) for z in (-16, 16)], float); o = mesh('haze', X, np.array([0, 1, 3, 0, 3, 2, 4, 6, 7, 4, 7, 5, 0, 4, 5, 0, 5, 1, 2, 3, 7, 2, 7, 6, 0, 2, 6, 0, 6, 4, 1, 5, 7, 1, 7, 3], np.int32), b.m)

c = D.cameras.new('cam'); c.sensor_fit = 'VERTICAL'; c.angle_y = math.radians(J['cam']['fov']); c.clip_end = 500; cam = D.objects.new('cam', c); S.collection.objects.link(cam); cam.matrix_world = Matrix(np.array(J['cam']['m']).reshape(4, 4).T.tolist()); S.camera = cam
R = S.render; R.engine = 'CYCLES'; R.resolution_x, R.resolution_y = O['w'], O['h']; R.resolution_percentage = 100; R.film_transparent = False; C = S.cycles; C.samples = O['spp']; C.use_adaptive_sampling = True; C.adaptive_threshold = O.get('noise', .02); C.max_bounces = 8; C.diffuse_bounces = 3; C.glossy_bounces = 3; C.transmission_bounces = 6; C.volume_bounces = 1; C.transparent_max_bounces = 12; C.sample_clamp_indirect = 4; C.use_denoising = O.get('clean', 1) > 0; C.denoiser = 'OPENIMAGEDENOISE'; C.seed = O.get('seed', 1); S.cycles_curves.shape = 'RIBBONS' if hasattr(S, 'cycles_curves') else None
S.view_settings.view_transform = 'Raw' if 'Raw' in [x.identifier for x in S.view_settings.bl_rna.properties['view_transform'].enum_items] else S.view_settings.view_transform; R.image_settings.file_format = 'OPEN_EXR'; R.image_settings.color_depth = '32'; R.filepath = sys.argv[2][:-4] + '.exr'
if len(D.lights): bpy.ops.render.render(write_still=True)
def read(): im = D.images.load(R.filepath, check_existing=False); im.colorspace_settings.name = 'Non-Color'; a = np.empty(O['w'] * O['h'] * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(O['h'], O['w'], 4)[::-1].copy()
a = read()
# how much of every point is skin that nothing hides (finish.py gives it its tone): the same scene again, her skin white and everything else black
for q in D.materials:
    t = q.node_tree; o = next(x for x in t.nodes if x.type == 'OUTPUT_MATERIAL'); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (0, 0, 0, 1)
    if q.name == 'neck': e.inputs[0].default_value = (1, 1, 1, 1)
    if q.name == 'face':
        m = Mat.__new__(Mat); m.m, m.t, m.out = q, t, o; sp = m.n('ShaderNodeSeparateColor'); uv = m.n('ShaderNodeTexCoord').outputs['UV']; m.put(sp.inputs[0], m.img(F[2], uv)[0]); lip, eye, skin = sp.outputs[:3]; k = m.math('MULTIPLY', skin, m.math('MULTIPLY', m.math('SUBTRACT', 1., lip, clamp=True), m.math('SUBTRACT', 1., eye, clamp=True))); c_ = m.n('ShaderNodeCombineColor'); [t.links.new(k, x) for x in c_.inputs[:3]]; t.links.new(c_.outputs[0], e.inputs[0]); tr = m.n('ShaderNodeBsdfTransparent'); mx = m.n('ShaderNodeMixShader'); m.put(mx.inputs[0], m.math('GREATER_THAN', m.img(F[0], uv)[1], .5)); t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(e.outputs[0], mx.inputs[2]); e = mx
    t.links.new(e.outputs[0], o.inputs['Surface'])
for o in list(D.objects):
    if o.type == 'LIGHT' or o.name.startswith(('haze', 'slat', 'pane')): D.objects.remove(o)
W.node_tree.nodes['Background'].inputs[1].default_value = 0; C.samples = 24; C.use_denoising = False; C.max_bounces = 0; R.filepath = sys.argv[2][:-4] + '.skin.exr'; bpy.ops.render.render(write_still=True); a[..., 3] = np.clip(read()[..., 0], 0, 1); np.save(sys.argv[2], a)
