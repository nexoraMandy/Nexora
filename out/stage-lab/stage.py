"""python stage.py SCENE POSE OUT.png x0 x1 y0 y1 scale samples   (window in pixels of the figure's picture, 732x1100; sole of the front foot at y=1083)"""
import bpy, math, sys, numpy as np, cv2, random
from mathutils import Vector
SCENE, POSE, OUT = sys.argv[1:4]; X0, X1, Y0, Y1, SC = map(float, sys.argv[4:9]); SPP = int(sys.argv[9])
S = 1.70 / 1078; CX, SOLE = 330., 1083.; D, H = 5.7, 1.0
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; col = sc.collection

def mat(n, base, rough=.5, metal=0., emit=None, es=0., coat=0., spec=.5):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes.get('Principled BSDF')
    for k, v in (('Base Color', (*base, 1)), ('Roughness', rough), ('Metallic', metal), ('Coat Weight', coat), ('Coat Roughness', .05), ('Specular IOR Level', spec)): b.inputs[k].default_value = v
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    return m, t, b
def noise(t, scale, detail=8, rough=.55, sc3=None):
    n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
    c = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); t.links.new(c.outputs['Object'], mp.inputs['Vector']); t.links.new(mp.outputs['Vector'], n.inputs['Vector'])
    if sc3: mp.inputs['Scale'].default_value = sc3
    return n.outputs[0]
def ramp(t, src, a, b, lo, hi):
    r = t.nodes.new('ShaderNodeMapRange'); t.links.new(src, r.inputs['Value'])
    for k, v in zip(('From Min', 'From Max', 'To Min', 'To Max'), (a, b, lo, hi)): r.inputs[k].default_value = v
    return r.outputs[0]
def obj(n, V, F, m, smooth=False):
    e = bpy.data.meshes.new(n); e.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F]); e.update(); e.materials.append(m); o = bpy.data.objects.new(n, e); col.objects.link(o)
    if smooth: e.shade_smooth()
    return o
def box(n, x0, x1, y0, y1, z0, z1, m): return obj(n, [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
def lathe(n, prof, m, cx=0, cy=0, seg=256):
    V = [(cx + r * math.cos(2 * math.pi * i / seg), cy + r * math.sin(2 * math.pi * i / seg), z) for r, z in prof for i in range(seg)]; k = len(prof)
    return obj(n, V, [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(k - 1) for i in range(seg)], m, True)
def lamp(n, kind, loc, look, energy, color, **k):
    d = bpy.data.lights.new(n, kind); d.energy = energy; d.color = color; o = bpy.data.objects.new(n, d); col.objects.link(o); o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam = k.pop('cam', False); gl = k.pop('gloss', True); o.visible_volume_scatter = k.pop('air', True); o.visible_diffuse = k.pop('lit', True)
    for a, v in k.items(): setattr(d, a, v)
    o.visible_camera = cam; o.visible_glossy = gl
    return o

# ---- her: the site's own picture given volume, each shoe at its own depth; the lens never sees her, only her shadow and her reflection
def mandy(pose):
    im = cv2.imread(f'f/{pose}_rgba.png', cv2.IMREAD_UNCHANGED); a = im[..., 3].astype(np.float32) / 255; h, w = a.shape; m = a > .5; m[1086:] = False
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8)); m = lab == 1 + np.argmax(st[1:, 4])
    dt = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5) * S
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    n, lab = cv2.connectedComponents(m[1020:].astype(np.uint8)); feet = []
    for k in range(1, n):
        q = np.where(lab == k)
        if len(q[0]) > 400: feet.append((q[1].min(), q[1].max(), q[0].max() + 1020))
    feet.sort(); fl = lambda yb: D * max(0, SOLE - yb) * S / (H - max(0, SOLE - yb) * S)
    (a0, a1, ya), (b0, b1, yb) = feet[0], feet[-1]; da, db = fl(ya), fl(yb); mid = (a1 + b0) / 2; print('FEET', feet, 'depth', round(da, 3), round(db, 3))
    foot = np.where(xx < mid, da, db); avg = (da + db) / 2 + .12
    t = np.clip((yy - 560) / 380, 0, 1); t = t * t * (3 - 2 * t); base = avg * (1 - t) + (foot + .12) * t
    # the shoes: the sole's edge lies on the floor, the upper leans back to the ankle
    bot = np.where(m.any(0), h - 1 - np.argmax(m[::-1], 0), 0).astype(np.float32); u = np.clip((yy - 960) / 70, 0, 1); u = u * u * (3 - 2 * u)
    yb_ = np.where(xx < mid, ya, yb); cont = np.where((bot[None] > 1000) & (bot[None] > yb_ - 26), bot[None], yb_); cont = cv2.GaussianBlur(cont.astype(np.float32), (9, 1), 0); e = np.maximum(0, SOLE - cont) * S; sole = D * e / (H - e); front = base * (1 - u) + sole * u
    thick = np.minimum(np.sqrt(np.maximum(0, dt * (.36 - np.minimum(dt, .18)))) * 1.0, .17) * (1 - u) + .20 * u
    front = front - np.where(u > 0, 0, thick * .5) * (1 - u); st_ = 3
    ys, xs = np.arange(0, h, st_), np.arange(0, w, st_); M = m[np.ix_(ys, xs)]; ys2 = np.where(True, ys, ys); idx = -np.ones(M.shape, int); P = np.argwhere(M); idx[M] = np.arange(len(P))
    py, px = ys[P[:, 0]], xs[P[:, 1]]; d = front[py, px]; k = (D + d) / D; X = (px - CX) * S * k; Z = H + ((SOLE - py) * S - H) * k; T = thick[py, px]
    N = len(P); V = np.r_[np.c_[X, d, Z], np.c_[X, d + np.maximum(T, .004), Z]]; V[:, 2] = np.maximum(V[:, 2], .0005); F = []
    I = idx; q = (I[:-1, :-1] >= 0) & (I[1:, :-1] >= 0) & (I[:-1, 1:] >= 0) & (I[1:, 1:] >= 0); c = np.argwhere(q)
    A, B, C, E_ = I[c[:, 0], c[:, 1]], I[c[:, 0] + 1, c[:, 1]], I[c[:, 0] + 1, c[:, 1] + 1], I[c[:, 0], c[:, 1] + 1]; F = np.r_[np.c_[A, B, C, E_], np.c_[E_, C, B, A] + N]
    from collections import Counter
    ed = np.r_[np.c_[A, B], np.c_[B, C], np.c_[C, E_], np.c_[E_, A]]; key = {}; 
    for p_, q_ in ed.tolist(): key[(p_, q_)] = 1
    side = [(q_, p_, p_ + N, q_ + N) for (p_, q_) in key if (q_, p_) not in key]
    tex = bpy.data.images.new('tex', w, h, float_buffer=True); rgb = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    k2 = np.ones((5, 5), np.uint8); mm = (a > .9).astype(np.uint8); lin = np.where(rgb < .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
    tex.pixels = np.dstack([lin, np.ones((h, w))])[::-1].astype(np.float32).ravel().tolist(); tex.colorspace_settings.name = 'Non-Color'
    mt, t, b = mat('mandy', (.5, .5, .5), .8); ti = t.nodes.new('ShaderNodeTexImage'); ti.image = tex; t.links.new(ti.outputs[0], b.inputs['Base Color'])
    o = obj('mandy', V, F.tolist() + side, mt, True); uv = o.data.uv_layers.new(name='u'); vi = np.zeros(len(o.data.loops), int); o.data.loops.foreach_get('vertex_index', vi)
    U = np.c_[(px + .5) / w, 1 - (py + .5) / h]; U = np.r_[U, U]; uv.data.foreach_set('uv', U[vi].astype(np.float32).ravel()); o.visible_camera = False
    return o
if POSE != '-': mandy(POSE)

wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes.get('Background')
def world(c, s): bg.inputs[0].default_value = (*c, 1); bg.inputs[1].default_value = s
WARM, COB, ICE = (1, .80, .58), (.09, .16, 1.), (.55, .68, 1.)
def cyc(m, yb=3.2, r=1.6, top=9):                                                                   # a studio sweep: the floor becomes the wall, no line
    pr = [(-12, 0), (yb - r, 0)] + [(yb - r + r * math.sin(a), r - r * math.cos(a)) for a in np.linspace(0, math.pi / 2, 40)[1:]] + [(yb, top)]
    V = [(x, y, z) for y, z in pr for x in (-25, 25)]; return obj('cyc', V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pr) - 1)], m, True)

vol = 0; import os
KX, KY, KZ, KE = map(float, os.environ.get('KEY', '-1.0,2.3,3.8,1').split(','))                 # the light that draws her shadow: behind her, to the left, so the shadow falls on the floor in front
def key(e, soft=.07): lamp('key2', 'SPOT', (KX, KY, KZ), (.12, -.12, 0), e * KE, WARM, spot_size=.62, spot_blend=.8, shadow_soft_size=soft, gloss=False, air=False)
if SCENE == 'studio':
    m, t, b = mat('sweep', (.034, .046, .135), .22, spec=.7); n1 = noise(t, 1.1, 8); t.links.new(ramp(t, n1, .3, .7, .13, .26), b.inputs['Roughness']); cyc(m, 3.6, 2.0)
    world((.02, .035, .12), .05)
    lamp('halo', 'SPOT', (.15, .9, 3.9), (.12, 3.6, 1.05), 330, COB, spot_size=.92, spot_blend=1., shadow_soft_size=.5, gloss=False)
    lamp('core', 'SPOT', (.15, .9, 2.4), (.12, 3.6, 1.2), 60, ICE, spot_size=.62, spot_blend=1., shadow_soft_size=.4, gloss=False)
    lamp('key', 'SPOT', (-1.5, -1.7, 4.2), (.05, .15, 0), 160, WARM, spot_size=.42, spot_blend=.9, shadow_soft_size=.13, gloss=False); key(2300)
    lamp('rim', 'AREA', (2.4, 2.2, 2.6), (0, 0, .7), 60, COB, size=1.2, gloss=False)
elif SCENE == 'stage':
    fl, t, b = mat('floor', (.012, .016, .045), .22, spec=.5); n1 = noise(t, 1.4, 8); t.links.new(ramp(t, n1, .3, .7, .14, .34), b.inputs['Roughness'])
    Z = -.10; obj('floor', [(-25, -12, Z), (25, -12, Z), (25, 14, Z), (-25, 14, Z)], [(0, 1, 2, 3)], fl)
    top, t, b = mat('top', (.046, .058, .145), .20, spec=.6); n1 = noise(t, 2.2, 8); t.links.new(ramp(t, n1, .3, .7, .13, .27), b.inputs['Roughness'])
    led, *_ = mat('led', (1, 1, 1), .3, emit=(1, .78, .52), es=9.); ledb, *_ = mat('ledb', (1, 1, 1), .3, emit=(.16, .28, 1.), es=9.); stl, *_ = mat('steel', (.10, .12, .20), .28, .9)
    R = .92; CY = .13
    lathe('top', [(0, 0), (R - .012, 0), (R, -.012)], top, 0, CY); lathe('lip', [(R, -.012), (R, -.034)], stl, 0, CY); lathe('led', [(R - .014, -.034), (R - .014, -.050)], led, 0, CY); lathe('body', [(R, -.034), (R - .02, -.034), (R - .02, -.050), (R, -.050), (R, -.10)], stl, 0, CY)
    lathe('ring', [(.71, .0006), (.716, .0006)], ledb, 0, CY)
    # the back of the stage: tall slats that catch the light from below
    sl, t, b = mat('slat', (.028, .038, .13), .42, .0); 
    for i, x in enumerate(np.arange(-14, 14.1, .42)): box('s', x - .10, x + .10, 3.5, 3.78, Z, 9, sl)
    dk, *_ = mat('dark', (.006, .009, .03), .8); box('wall', -25, 25, 4.0, 4.1, Z, 9, dk)
    world((.02, .035, .12), .06)
    strip, *_ = mat('strip', (1, 1, 1), .3, emit=(.10, .19, 1.), es=.75); box('st', -14, 14, 3.30, 3.34, Z, Z + .02, strip)
    lamp('wash', 'AREA', (1.0, 3.0, Z + .05), (1.0, 3.9, 1.9), 60, COB, shape='RECTANGLE', size=4.4, size_y=.12, gloss=False)
    lamp('beam', 'SPOT', (-1.0, -1.0, 6.0), (.02, .14, 0), 4300, (1, .90, .78), spot_size=.27, spot_blend=.8, shadow_soft_size=.10, gloss=False, lit=False)      # the shaft: only the air shows it
    lamp('front', 'SPOT', (-1.0, -1.0, 6.0), (.02, .14, 0), 900, WARM, spot_size=.30, spot_blend=.8, shadow_soft_size=.16, gloss=False, air=False)
    lamp('rim', 'AREA', (2.3, 2.4, 2.8), (0, 0, .7), 70, COB, size=1., gloss=False, air=False); vol = .020; key(5200)
elif SCENE == 'city':
    fl, t, b = mat('floor', (.060, .068, .105), .16, spec=.6); n1 = noise(t, 1.2, 9, .6); t.links.new(ramp(t, n1, .40, .64, .05, .30), b.inputs['Roughness'])
    obj('floor', [(-25, -12, 0), (25, -12, 0), (25, 3.0, 0), (-25, 3.0, 0)], [(0, 1, 2, 3)], fl)
    fr, *_ = mat('frame', (.010, .012, .022), .35, .6)
    box('sill', -25, 25, 2.9, 3.05, 0, .10, fr); box('beamT', -25, 25, 2.9, 3.05, 3.55, 3.75, fr); box('ceil', -25, 25, -12, 3.05, 4.4, 4.5, fr)
    for x in np.arange(-15.1, 16, 1.55): box('mull', x - .028, x + .028, 2.92, 3.03, 0, 4.4, fr)
    rnd = random.Random(11); np.random.seed(3)
    cols = [((1., .52, .20), 1.5), ((1., .66, .34), 1.1), ((.26, .42, 1.), 1.1), ((.09, .18, 1.), 2.4), ((1., .80, .58), .9)]
    win = [mat(f'w{i}', (0, 0, 0), .5, emit=c, es=e * 2.6)[0] for i, (c, e) in enumerate(cols)]; bd, *_ = mat('bld', (.010, .014, .036), .6)
    QV = [[] for _ in cols]; 
    for lay, (y, nb, h0, h1) in enumerate(((26, 26, 5, 15), (44, 34, 12, 30), (75, 44, 18, 52))):
        span = y * 1.5
        for i in range(nb):
            w = rnd.uniform(.035, .075) * y; x = -span * .42 + (span * 1.5) * i / nb + rnd.uniform(-1, 1) * y * .02; hh = rnd.uniform(h0, h1) - 8; yy = y + rnd.uniform(0, y * .15); box('b', x - w / 2, x + w / 2, yy, yy + w, -30, hh, bd); ww, wh = .0050 * y * .55, .0050 * y * .55
            c0 = rnd.choice([0, 1, 2, 3, 3]); dens = rnd.uniform(.04, .12) * (.25 if x < -.10 * y else 1.)
            for zz in np.arange(-9, hh - wh, wh * 2.6):
                lit = False
                for xx in np.arange(x - w / 2 + ww * .5, x + w / 2 - ww, ww * 2.3):
                    if rnd.random() < (dens if not lit else .8): QV[c0 if rnd.random() < .8 else rnd.randrange(5)].append((xx, yy - .02, zz, ww, wh))
            if False: QV[3].append((x - w * .5, yy - .03, hh - .25, w, .08 * y / 26))
    for i, Q in enumerate(QV):
        V, F = [], []
        for x, y, z, w, h in Q: k = len(V); V += [(x, y, z), (x + w, y, z), (x + w, y, z + h), (x, y, z + h)]; F.append((k, k + 1, k + 2, k + 3))
        obj(f'win{i}', V, F, win[i])
    world((.004, .008, .040), 1.)
    gl, t, b = mat('glow', (0, 0, 0), 1., emit=(.05, .10, .62), es=1.); b.inputs['Specular IOR Level'].default_value = 0; c_ = t.nodes.new('ShaderNodeTexCoord'); sx = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(c_.outputs['Object'], sx.inputs[0]); t.links.new(ramp(t, sx.outputs[2], -14, 46, .42, .015), b.inputs['Emission Strength']); obj('glow', [(-400, 130, -60), (400, 130, -60), (400, 130, 260), (-400, 130, 260)], [(0, 1, 2, 3)], gl)
    lamp('key', 'SPOT', (-1.4, -1.6, 4.0), (.05, .15, 0), 160, WARM, spot_size=.44, spot_blend=.9, shadow_soft_size=.12, gloss=False); key(2700)
    lamp('night', 'AREA', (1.5, 2.7, 2.2), (0, -.5, .3), 60, (.20, .32, 1.), size=2.2, gloss=False)

if vol:
    m = bpy.data.materials.new('haze'); m.use_nodes = True; t = m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); v = t.nodes.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value = vol; v.inputs['Anisotropy'].default_value = .35; t.links.new(v.outputs[0], t.nodes['Material Output'].inputs['Volume'])
    box('haze', -6, 9, -3.5, 3.2, -.099, 7, m)

w, h = X1 - X0, Y1 - Y0; r = sc.render; r.resolution_x, r.resolution_y = round(w * SC), round(h * SC); big = max(w, h); c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); col.objects.link(co); sc.camera = co
co.location = (0, -D, H); co.rotation_euler = (math.pi / 2, 0, 0); c.sensor_width = 36; c.sensor_fit = 'AUTO'; c.lens = 36 * D / (big * S); c.shift_x = ((X0 + X1) / 2 - CX) / big; c.shift_y = ((SOLE - (Y0 + Y1) / 2) - H / S) / big; c.clip_end = 400
if SCENE == 'city': c.dof.use_dof = True; c.dof.focus_distance = D + .1; c.dof.aperture_fstop = c.lens / 1000 / .082
r.engine = 'CYCLES'; y = sc.cycles; y.samples = SPP; y.use_adaptive_sampling = True; y.adaptive_threshold = .015; y.max_bounces = 7; y.volume_bounces = 0; y.sample_clamp_indirect = 4; y.caustics_reflective = False; y.caustics_refractive = False
y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; r.threads_mode = 'FIXED'; r.threads = int(__import__('os').environ.get('TH', '4'))
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'; r.filepath = OUT; bpy.ops.render.render(write_still=True)
