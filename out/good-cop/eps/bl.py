"""The things on the table, for the two worlds at once (Blender, bpy). An episode's things.py builds them here, once; the room of the good cop is drawn by Blender, the office of the bad cop by three.js from the same points (export).
Everything is where the numbers of three.js say (x right, y up, z to you): plan.py gives each thing a matrix, and the cut from one world to the other is a match.
    V/bin/python things.py export FOLDER            things.json, things.bin: every part of every thing, with its materials' names
    V/bin/python things.py draw OUT STATES i n      STATES: {name: {"do": {thing: [variant, 16 numbers]}, "cam": …, "crop": [0, 1], "table": 1}} → name.exr, light and how much of each point is taken (premultiplied)"""
import json, math, os, sys, numpy as np, bpy
from mathutils import Vector, Matrix
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D + '/..']; TY = -8.15; TAU = 2 * math.pi
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; col = sc.collection; b3 = lambda x, y, z: Vector((x, -z, y)); C3 = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
THINGS, MATS, TEX, SKIP = {}, {}, {}, ()                                                    # thing → (empty, {variant: [objects]}); texture name → file (day); things.py paints the noir ones too


def mat(n, c=None, tex=None, rough=.16, coat=.7, tr=0., metal=0., sss=0., spec=.5, sheen=0., bump=0., bs=60., glow=0., wrap='EXTEND'):
    """a material of the day; cop.js has one of the same name for the night"""
    m = bpy.data.materials.new(n); m.use_nodes = True; T = m.node_tree; b = T.nodes['Principled BSDF']; g = lambda k, v: b.inputs[k].__setattr__('default_value', v); g('Roughness', rough); g('Coat Weight', coat); g('Coat Roughness', .05); g('Transmission Weight', tr); g('Metallic', metal); g('Specular IOR Level', spec); g('Sheen Weight', sheen)
    if tex: t = T.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(tex); t.extension = wrap; T.links.new(t.outputs['Color'], b.inputs['Base Color']); TEX[n] = tex
    else: g('Base Color', (*c, 1))
    if sss: g('Subsurface Weight', sss); g('Subsurface Radius', (.5, .3, .15)); g('Subsurface Scale', .2)
    if glow: g('Emission Color', (*c, 1)); g('Emission Strength', glow)
    if bump: q, k = T.nodes.new('ShaderNodeTexNoise'), T.nodes.new('ShaderNodeBump'); q.inputs['Scale'].default_value = bs; q.inputs['Detail'].default_value = 5; k.inputs['Strength'].default_value = bump; k.inputs['Distance'].default_value = .03; co = T.nodes.new('ShaderNodeTexCoord'); T.links.new(co.outputs['Object'], q.inputs['Vector']); T.links.new(q.outputs[0], k.inputs['Height']); T.links.new(k.outputs[0], b.inputs['Normal'])
    MATS[n] = m; return m


def thing(name):
    e = bpy.data.objects.new(name, None); col.objects.link(e); THINGS[name] = (e, {}); return name


def put(o, name, variant='', m=None, shade=True, wn=False):
    """o belongs to the thing; its own place is baked into its points"""
    bpy.context.view_layer.update(); me = o.data; me.transform(o.matrix_world); o.matrix_world = Matrix(); e, V = THINGS[name]; o.parent = e; V.setdefault(variant, []).append(o)
    if m is not None: me.materials.clear(); [me.materials.append(MATS[x]) for x in ([m] if isinstance(m, str) else m)]
    if shade: me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    if wn: w = o.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 100
    return o


def front(o, a, b, uv=None, lim=.9):
    """the faces that look at you get the second material, and the picture is laid flat on them. uv: x0, z0, x1, z1"""
    me = o.data; me.materials.clear(); me.materials.append(MATS[a]); me.materials.append(MATS[b]); nr = np.zeros(len(me.polygons) * 3); me.polygons.foreach_get('normal', nr); f = nr.reshape(-1, 3)[:, 1] < -lim; me.polygons.foreach_set('material_index', f.astype(np.int32)); v = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); x0, z0, x1, z1 = uv or (v[:, 0].min(), v[:, 2].min(), v[:, 0].max(), v[:, 2].max())
    l = me.uv_layers.new(name='uv') if not me.uv_layers else me.uv_layers[0]; vi = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); u = np.c_[(v[vi, 0] - x0) / (x1 - x0), (v[vi, 2] - z0) / (z1 - z0)]; l.data.foreach_set('uv', u.astype(np.float32).ravel()); l.active_render = True; return o


def plate(P, depth, bevel, at=(0, 0, 0), seg=5, flat=False, hole=None):
    """an outline (x, z), as thick as depth, with round edges; it looks at you (flat: it lies, and the outline is x and depth)"""
    c = bpy.data.curves.new('p', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = max(1e-4, depth / 2 - bevel); c.bevel_depth = bevel; c.bevel_resolution = seg; c.offset = -bevel
    for q in [P] + ([hole] if hole is not None else []): s = c.splines.new('POLY'); s.points.add(len(q) - 1); [setattr(a, 'co', (x, y, 0, 1)) for a, (x, y) in zip(s.points, q)]; s.use_cyclic_u = True
    o = bpy.data.objects.new('p', c); col.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); o = bpy.data.objects.new('p', me); col.objects.link(o); o.matrix_world = Matrix.Translation(at) @ (Matrix() if flat else Matrix.Rotation(math.pi / 2, 4, 'X')); return o


def rrect(w, h, r, x=0., y=0., n=14):
    """a rectangle with round corners (r: one number, or top and bottom), from its bottom middle"""
    rt, rb = r if isinstance(r, tuple) else (r, r); o = []
    for cx, cy, q, a in ((w / 2 - rb, rb, rb, -math.pi / 2), (w / 2 - rt, h - rt, rt, 0), (-w / 2 + rt, h - rt, rt, math.pi / 2), (-w / 2 + rb, rb, rb, math.pi)): o += [(x + cx + q * math.cos(a + i / n * math.pi / 2), y + cy + q * math.sin(a + i / n * math.pi / 2)) for i in range(n + 1)]
    return o


def box(w, h, d, r, at): bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = (w, d, h); bpy.ops.object.transform_apply(location=False, scale=True); b = o.modifiers.new('b', 'BEVEL'); b.width = r; b.segments = 5; bpy.ops.object.modifier_apply(modifier='b'); o.location = at; return o
def ball(r, at, s=(1, 1, 1), n=40): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=n, ring_count=n * 2 // 3); o = bpy.context.object; o.scale = s; o.location = at; return o
def ring(R, r, at, rot=(0, 0, 0), n=72): bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=n, minor_segments=18); o = bpy.context.object; o.rotation_euler = rot; o.location = at; return o


def lathe(P, n=72, at=(0, 0, 0)):
    """(radius, height) turned round z"""
    V = [(r * math.cos(i / n * TAU), r * math.sin(i / n * TAU), z) for r, z in P for i in range(n)]; Q = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(P) - 1) for i in range(n)]; return mesh(V, Q, at=at)


def mesh(V, Q, UV=None, M=None, at=(0, 0, 0)):
    m = bpy.data.meshes.new('m'); m.from_pydata(np.asarray(V, float).tolist(), [], [list(map(int, q)) for q in Q]); m.update()
    if M is not None: m.polygons.foreach_set('material_index', np.asarray(M, np.int32))
    if UV is not None: l = m.uv_layers.new(name='uv'); vi = np.zeros(len(m.loops), np.int32); m.loops.foreach_get('vertex_index', vi); l.data.foreach_set('uv', np.asarray(UV)[vi].astype(np.float32).ravel())
    o = bpy.data.objects.new('m', m); col.objects.link(o); o.location = at; return o


def tube(P, r, n=18, closed=False):
    """a line through points; r: one radius, or one for each point"""
    c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1.; c.bevel_resolution = n // 4; c.use_fill_caps = True; s = c.splines.new('POLY'); s.points.add(len(P) - 1); R = r if hasattr(r, '__len__') else [r] * len(P); [(setattr(a, 'co', (*p, 1)), setattr(a, 'radius', q)) for a, p, q in zip(s.points, P, R)]; s.use_cyclic_u = closed
    o = bpy.data.objects.new('t', c); col.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); o = bpy.data.objects.new('t', me); col.objects.link(o); return o


def lawyer(name='lawyer'):
    """the little whale of the first film, with his bow tie (../whale.py): his weight is at the origin"""
    import whale as Wh; V, Q, U, M, top = Wh.whale(1.); P = np.c_[V[:, 1], -V[:, 0], V[:, 2]]; low = P[:, 2].min(); me = mesh(P - [0, 0, low], Q, M=M, at=(0, 0, 0)); m = me.data; l = m.uv_layers.new(name='uv'); vi = np.zeros(len(m.loops), np.int32); m.loops.foreach_get('vertex_index', vi); uv = U[vi].copy()
    for p in m.polygons:                                                             # where the picture closes on itself
        i = list(p.loop_indices); a = uv[i, 1]
        if a.max() - a.min() > .5: uv[i, 1] = np.where(a < .5, a + 1, a)
    l.data.foreach_set('uv', uv.astype(np.float32).ravel()); thing(name); put(me, name, m=['whale', 'blue', 'clear', 'white']); pv, pq = Wh.plug(np.zeros(3)); put(mesh(pv + np.array([top[1], -top[0], top[2] - low]), pq), name, m='clear'); bowtie(name, '', Matrix.Translation((0, -1.06, -.50 - low)) @ Matrix.Rotation(.42, 4, 'X'))


def bowtie(name, var, T):
    """red; T: where its knot is"""
    for s in (1, -1): n, k = 40, 28; th, ph = np.meshgrid(np.linspace(0, TAU, n, endpoint=False), np.linspace(.001, math.pi - .001, k)); X, Y, Z = np.cos(ph), np.sin(ph) * np.cos(th), np.sin(ph) * np.sin(th); u = (X + 1) / 2; p = np.stack([s * (u * .46 + .05), -Z * .10 * (.5 + u) - .012 * np.sin(Y * 14) * u, Y * (.07 + .24 * u ** .8) * (1 + .06 * np.sin(Y * 9) * u)], -1).reshape(-1, 3); q = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)[::s] for i in range(k - 1) for j in range(n)]; o = mesh(p, q); o.matrix_world = T; put(o, name, var, m='red')
    o = ball(.105, (0, 0, 0), n=32); o.matrix_world = T @ Matrix.Translation((0, -.05, 0)) @ Matrix.Diagonal((.95, .9, 1.1, 1)); put(o, name, var, m='red')


def case(name='case'):
    thing(name); put(box(1.5, 1., .4, .08, (0, 0, .5)), name, m='leather', wn=True); put(box(1.52, .05, .42, .01, (0, 0, .70)), name, m='brass', wn=True); [put(box(.16, .14, .06, .02, (x, -.22, .66)), name, m='brass', wn=True) for x in (-.42, .42)]; put(ring(.20, .038, (0, 0, 1.), (math.pi / 2, 0, 0)), name, m='leather')


def export(out):
    dg = bpy.context.evaluated_depsgraph_get(); J, B, at = {}, [], 0
    for name, (_, V) in THINGS.items():
        if name in SKIP: continue                                                  # what only Blender draws
        J[name] = {}
        for var, L in V.items():
            G = {}
            for o in L:
                e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); nt = len(m.loop_triangles); tl, mi = np.zeros(nt * 3, np.int32), np.zeros(nt, np.int32); m.loop_triangles.foreach_get('loops', tl); m.loop_triangles.foreach_get('material_index', mi); vi = np.zeros(len(m.loops), np.int32); m.loops.foreach_get('vertex_index', vi); co = np.zeros(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', co); nr = np.zeros(len(m.loops) * 3, np.float32); m.corner_normals.foreach_get('vector', nr); uv = np.zeros(len(m.loops) * 2, np.float32)
                if m.uv_layers: m.uv_layers[0].data.foreach_get('uv', uv)
                A = np.c_[co.reshape(-1, 3)[vi], nr.reshape(-1, 3), uv.reshape(-1, 2)]; tl = tl.reshape(-1, 3); A = A[:, [0, 2, 1, 3, 5, 4, 6, 7]] * np.float32([1, 1, -1, 1, 1, -1, 1, 1])
                for k in set(mi.tolist()): G.setdefault(m.materials[k].name, []).append(A[tl[mi == k].ravel()])
                e.to_mesh_clear()
            P = []
            for mn, X in G.items(): X = np.concatenate(X).astype(np.float32); U, ix = np.unique(np.round(X, 4), axis=0, return_inverse=True); U = U.astype(np.float32); ix = ix.astype(np.uint32).ravel(); B += [U.tobytes(), ix.tobytes()]; P.append([mn, at, len(U), at + U.nbytes, len(ix)]); at += U.nbytes + ix.nbytes
            J[name][var] = P
    open(out + '/things.bin', 'wb').write(b''.join(B)); json.dump(J, open(out + '/things.json', 'w')); print({k: {v: sum(p[4] for p in P) // 3 for v, P in x.items()} for k, x in J.items()}, at // 1024, 'KB')


def daylight():
    """the white table, and the morning of her room (../table.py)"""
    W_ = mat('white_', (.90, .92, .97), rough=.13, coat=.5); tb = [mesh(V, Q) for V, Q in (([(-30, 1.5, TY), (30, 1.5, TY), (30, -24.5, TY), (-30, -24.5, TY)], [(3, 2, 1, 0)]), ([(-30, 1.5, TY), (30, 1.5, TY), (30, 1.5, TY - .5), (-30, 1.5, TY - .5)], [(0, 1, 2, 3)]))]; [o.data.materials.append(W_) for o in tb]
    def area(p, to, size, e, c): l = bpy.data.lights.new('a', 'AREA'); l.size = size; l.energy = e; l.color = c; o = bpy.data.objects.new('a', l); o.location = b3(*p); o.rotation_euler = (b3(*to) - b3(*p)).to_track_quat('-Z', 'Y').to_euler(); col.objects.link(o)
    area((-11, 7, 19), (0, -7, 7), 7, 5200, (1., .95, .87)); area((12, 1, 3), (1, -7, 7), 6, 2300, (.48, .60, 1.)); area((0, 9, 2), (0, -8, 6), 8, 1500, (.80, .88, 1.))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; T = w.node_tree; bg = T.nodes['Background']; tc, sp, rp = (T.nodes.new('ShaderNode' + k) for k in ('TexCoord', 'SeparateXYZ', 'ValToRGB')); T.links.new(tc.outputs['Generated'], sp.inputs[0]); T.links.new(sp.outputs['Z'], rp.inputs[0]); T.links.new(rp.outputs[0], bg.inputs[0]); rp.color_ramp.elements[0].color = (.30, .38, .80, 1); rp.color_ramp.elements[1].color = (.93, .95, 1., 1); rp.color_ramp.elements[1].position = .55; bg.inputs[1].default_value = .80; return tb


def floors():
    """the floor of the two rooms, for what is seen from above ("view": {"p": from, "to": at, "fov": degrees}, "floor": "day" | "night"): pale boards in the morning, black ones under a lamp and a red light"""
    o = {}
    for k, a, b, ro, co in (('day', (.70, .78, .95), (.86, .90, .99), .24, .45), ('night', (.006, .0035, .0025), (.030, .013, .007), .30, .5)):
        m = bpy.data.materials.new('floor-' + k); m.use_nodes = True; T = m.node_tree; B = T.nodes['Principled BSDF']; B.inputs['Roughness'].default_value = ro; B.inputs['Coat Weight'].default_value = co; br, nz, mx, tc, mp, cr = (T.nodes.new('ShaderNode' + n) for n in ('TexBrick', 'TexNoise', 'MixRGB', 'TexCoord', 'Mapping', 'ValToRGB')); T.links.new(tc.outputs['Object'], mp.inputs[0]); mp.inputs['Rotation'].default_value = (0, 0, math.pi / 2); T.links.new(mp.outputs[0], br.inputs['Vector']); br.inputs['Scale'].default_value = 1.; br.inputs['Brick Width'].default_value = 7.; br.inputs['Row Height'].default_value = 1.15; br.inputs['Mortar Size'].default_value = .018; br.inputs['Color1'].default_value = (*a, 1); br.inputs['Color2'].default_value = (*b, 1); br.inputs['Mortar'].default_value = (*(x * .35 for x in a), 1)
        sc_ = T.nodes.new('ShaderNodeMapping'); sc_.inputs['Scale'].default_value = (7., .5, 1); T.links.new(tc.outputs['Object'], sc_.inputs[0]); T.links.new(sc_.outputs[0], nz.inputs['Vector']); nz.inputs['Scale'].default_value = 1.4; nz.inputs['Detail'].default_value = 8; T.links.new(nz.outputs[0], cr.inputs[0]); cr.color_ramp.elements[0].position = .3; cr.color_ramp.elements[0].color = (.62, .62, .62, 1); cr.color_ramp.elements[1].position = .7; cr.color_ramp.elements[1].color = (1.15, 1.15, 1.15, 1); mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .8; T.links.new(br.outputs[0], mx.inputs[1]); T.links.new(cr.outputs[0], mx.inputs[2]); T.links.new(mx.outputs[0], B.inputs['Base Color']); q = mesh([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [(0, 1, 2, 3)]); q.data.materials.append(m); o[k] = [q]
    def area(w, p, to, size, e, c): l = bpy.data.lights.new('f', 'AREA'); l.size = size; l.energy = e; l.color = c; a = bpy.data.objects.new('f', l); a.location = p; a.rotation_euler = (Vector(to) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); col.objects.link(a); o[w].append(a)
    area('day', (-10, -4, 13), (0, 0, 0), 4., 2600, (1., .95, .86)); area('day', (9, 4, 10), (0, 0, 0), 7, 900, (.55, .68, 1.)); area('night', (-6, 1.5, 11), (0, 1.5, 0), 1.2, 900, (1., .80, .52)); area('night', (9, 6, 3.), (0, 2, 0), 3, 620, (1., .05, .03)); return o



_co = {}
def bend(L, W):
    """waves across a thing that lies on the floor: [where along it, how high, how wide]"""
    for o in L:
        if o.name not in _co and not W: continue
        m = o.data; c = _co.get(o.name)
        if c is None: c = np.zeros(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', c); c = _co[o.name] = c.reshape(-1, 3)
        q = c.copy(); q[:, 2] += sum(a * np.exp(-((c[:, 1] - y) / w) ** 2) for y, a, w in W) if W else 0; m.vertices.foreach_set('co', q.ravel()); m.update()


def moving(S):
    """what is fast is smeared by the camera itself: {thing: [where it was a picture ago, where it will be in a picture]}"""
    r = sc.render; r.use_motion_blur = bool(S); r.motion_blur_shutter = .55; r.motion_blur_position = 'CENTER'
    for k, (e, V) in THINGS.items():
        if e.animation_data: now = e.matrix_world.copy(); e.animation_data_clear(); e.matrix_world = now
        if k not in S: continue
        now = e.matrix_world.copy(); e.rotation_mode = 'QUATERNION'; q0 = None
        for f, m in ((0, S[k][0]), (1, None), (2, S[k][1])):
            e.matrix_world = now if m is None else C3 @ Matrix([m[j * 4:j * 4 + 4] for j in range(4)]) @ C3.inverted(); q = e.rotation_quaternion.copy()
            if q0 and q.dot(q0) < 0: q = -q; e.rotation_quaternion = q
            q0 = q; [e.keyframe_insert(p, frame=f) for p in ('location', 'rotation_quaternion', 'scale')]
    sc.frame_set(1)


def draw(out, states, i, n):
    ST = (lambda j: j.get('states', j))(json.load(open(states))); SCALE = float(os.environ.get('SCALE', .8)); os.makedirs(out, exist_ok=True); tb = daylight(); day = [o for o in col.objects if o.type == 'LIGHT']; fl = floors() if any('floor' in s for s in ST.values()) else {}; cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); col.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = 'VERTICAL'; cam.data.angle_y = math.radians(24); cam.data.clip_end = 400; r = sc.render; r.engine = 'CYCLES'; r.film_transparent = True; r.resolution_x, r.resolution_y = int(1080 * SCALE), int(1920 * SCALE); y = sc.cycles; y.samples = int(os.environ.get('SPP', 28)); y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.max_bounces = 6; y.diffuse_bounces = 2; y.glossy_bounces = 3; y.transmission_bounces = 3; y.caustics_reflective = y.caustics_refractive = False
    r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('TH', 4)); sc.view_settings.view_transform = 'Standard'
    for name in list(ST)[i::n]:
        p = f'{out}/{name}.exr'
        if os.path.exists(p): continue
        s = ST[name]; h, x, yy, dx, dy = s.get('cam') or [15, .1, -3.5, 0, -.02]; d = h * 2.352; P = (x + dx * d, yy + dy * d, d * math.sqrt(1 - dx * dx - dy * dy)); cam.location = b3(*P); cam.rotation_euler = (b3(x, yy, 0) - b3(*P)).to_track_quat('-Z', 'Y').to_euler(); k_ = s.get('floor'); [setattr(o, 'hide_render', not s.get('table', 1) or bool(k_)) for o in tb]; [setattr(o, 'hide_render', bool(k_)) for o in day]; [setattr(o, 'hide_render', w != k_) for w, L in fl.items() for o in L]; [setattr(o, 'visible_camera', not s.get('ghost')) for L in fl.values() for o in L if o.type == 'MESH']; sc.world.node_tree.nodes['Background'].inputs[1].default_value = .012 if k_ == 'night' else .80; cam.data.sensor_fit = 'VERTICAL'; cam.data.angle_y = math.radians(24)
        if 'view' in s: q = s['view']; cam.location = q['p']; cam.rotation_euler = (Vector(q['to']) - Vector(q['p'])).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle_y = math.radians(q['fov'])
        for k, (e, V) in THINGS.items():
            q = s['do'].get(k)
            for v, L in V.items(): [setattr(o, 'hide_render', q is None or v != q[0]) for o in L]
            if q: M = Matrix([q[1][j * 4:j * 4 + 4] for j in range(4)]); e.matrix_world = C3 @ M @ C3.inverted()
            if q: bend(V[q[0]], (s.get('bend') or {}).get(k) or [])
        moving(s.get('move') or {})
        yc = s.get('crop') or [0, 1]; r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0, 1, yc[0], yc[1]; r.filepath = p[:-4] + '.part.exr'; bpy.ops.render.render(write_still=True); os.rename(p[:-4] + '.part.exr', p); print('done', name, flush=True)


def main():
    a = sys.argv[1:]
    if a[0] == 'export': export(a[1])
    if a[0] == 'draw': draw(a[1], a[2], int(a[3]), int(a[4]))
