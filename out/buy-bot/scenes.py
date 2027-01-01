"""TH=2 python scenes.py SCENE sq|wd [SCALE] [SPP]  → r/SCENE-FMT-back.npy, -front.npy.  The picture is always 8 units tall at y = 0."""
from kit import *
import random, time
name, fmt = sys.argv[1:3]; K = float(sys.argv[3]) if len(sys.argv) > 3 else 1; spp = int(sys.argv[4]) if len(sys.argv) > 4 else 64
w, h = {'sq': (1600, 1600), 'wd': (1920, 1080)}[fmt]; Wd = fmt == 'wd'; VW = 8 * w / h; t0 = time.time()
def go(fstop=None, focus=None, cam=(0, -12, 0), look=(0, 0, 0), world=(.003, .005, .02)):
    d = -cam[1]; return start(int(w * K), int(h * K), spp, cam, look, 36 * d / VW, fstop, focus, world)
def studio(f=1., rim=GREEN, rp=900):
    lamp((-7, -6, 7), size=5, p=900 * f); lamp((8, -4, 3), size=2.5, size_y=9, p=520 * f, c=lin('#8fa2ff')); lamp((-3, -17, 5), size=12, size_y=5, p=900 * f, c=(.9, .94, 1)); lamp((4, -16, -5), size=10, size_y=3, p=260 * f, c=lin('#5a6cff')); rp and lamp((5, 6, 6), size=5, p=rp * f, c=rim); rp and lamp((-6, 6, -3), size=5, p=rp * .6 * f, c=BLUE)
R = random.Random(7)


def catch(c, rot, off=(0, 0), k=1.):
    """two soft cards where the flat parts of a coin look, so that the silver is silver and not black"""
    c = Vector(c); n = Euler([math.radians(v) for v in (rot[1], rot[2], rot[0])], 'XYZ').to_matrix() @ Vector((0, -1, 0)); d = (c - Vector((0, -12, 0))).normalized(); r = d - 2 * d.dot(n) * n; q = c + r * 13; sx = r.cross(Vector((0, 0, 1))).normalized(); up = sx.cross(r)
    for s, p, o in ((7.5, 330, 1.), (4, 300, 1.5)): l = lamp(q + sx * off[0] * o + up * off[1] * o, c, size=s, size_y=s * .8, p=p * k, c=(.86, .9, 1)); l.visible_diffuse = False


def candy(c, em, me):
    m = mat('candy', Base_Color=c, Metallic=me, Roughness=.2, Coat_Weight=1., Coat_Roughness=.03, Emission_Color=c, Emission_Strength=em); return m


def hype():
    """letters of coloured chrome and coins in the air around her"""
    go(3.2 if not Wd else 2.6, 12); studio(1.05)
    g, s = candy(lin('#00f06c'), .17, .5), candy((.93, .95, 1.), .20, .45)
    if Wd:
        text('NEW', 3.05, s, (-4.95, .5, .1), .2, .07, -.032, 'bc700.ttf', rot=9, space=1.07); text('BUY', 3.05, g, (4.9, .5, .1), .2, .07, -.032, 'bc700.ttf', rot=-9, space=1.07)
        B = [(-6.2, 2, 3.1, .5), (-2.9, 2.5, 2.9, .42), (2.7, 2.2, 3.1, .45), (6.3, 1.5, 2.9, .5), (-3.3, 3, -2.9, .5), (3.6, 2.6, -2.9, .5), (-6.4, 2, -2.5, .45), (6.3, 2, -2.3, .42), (-4.7, 4, 3.3, .35), (4.6, 4, 3.4, .32)]; Fr = [(-6.1, -5.2, -1.9, .55), (5.9, -5.4, 1.75, .5), (1.9, -3.4, -3.2, .62), (-2.0, -3.2, -2.75, .5), (3.9, -6, -2.0, .42), (-3.6, -6.3, 2.0, .36)]
    else:
        text('NEW', 2.36, s, (-1.66, -1.5, -2.2), .2, .06, -.028, 'bc700.ttf', space=1.07, front=True); text('BUY', 2.36, g, (1.72, -1.5, -2.2), .2, .06, -.028, 'bc700.ttf', space=1.07, front=True); lamp((0, -14, 4), (0, -1.5, -2.2), size=9, size_y=2.5, p=700)
        B = [(-3.1, 2, 2.9, .62), (3.0, 2.4, 3.1, .58), (-3.3, 2.5, .5, .5), (3.5, 2, .7, .55), (-1.9, 4, 3.7, .36), (1.8, 4, 3.9, .36), (-2.7, 3, -1.0, .42), (2.8, 3.4, -.9, .4), (-4.4, 3, 1.9, .4), (4.5, 3, 2.0, .36)]; Fr = [(-2.35, -5.4, -.35, .42), (2.3, -5.6, 1.9, .40), (-1.95, -6.4, 1.75, .30), (2.35, -5, -.6, .34)]
    for L, f in ((B, False), (Fr, True)):
        for x, y, z, r in L: coin((x, y, z), r, (R.uniform(-55, 55), R.uniform(-35, 35), R.uniform(-40, 40)), f)


def hand():
    """one big coin above her palm, with rings of light and bubbles going around it"""
    go(4, 12); studio(1.1); c = (-1.42, 0, 1.35) if not Wd else (.85, 0, 1.15); r = 1.42 if not Wd else 1.6
    coin(c, r, (-20, 9, -9)); catch(c, (-20, 9, -9), (1.3, 1.9), .42); gl, bl, go_ = glow(GREEN, 9), glow(lin('#5d74ff'), 7), glow(GOLD, 10)
    def orbit(a, b, tilt, mt, wd, fr):       # the far half behind, the near half in front
        for s, f in ((1, False), (-1, fr)):
            P = []
            for i in range(25):
                q = math.pi * i / 24; x, y, z = a * math.cos(q), s * b * math.sin(q), 0; ct, st = math.cos(tilt), math.sin(tilt); P.append((c[0] + x * ct - z * st, c[1] + y, c[2] + x * st + z * ct - .28 * y * .55, .35 + .65 * math.sin(q) if s > 0 else 1))
            wire(P, wd, mt, f)
    orbit(r * 1.42, r * 1.42, -.30, gl, .012, False); orbit(r * 1.72, r * 1.72, .34, bl, .009, False)
    for a, d, z, q, m in ((.2, 1.42, -.30, .17, glass(rim=GREEN, rs=3.5)), (2.5, 1.42, -.30, .11, glass(rim=GREEN, rs=3.5)), (-.9, 1.72, .34, .2, glass(rim=BLUE, rs=4)), (3.6, 1.72, .34, .13, go_)):
        x, y = r * d * math.cos(a), r * d * math.sin(a); ball((c[0] + x * math.cos(z), y, c[2] + x * math.sin(z) - .155 * y), q * (.35 if m is go_ else 1), m)
    for i in range(16 if Wd else 11): ball((R.uniform(-VW / 2, VW / 2), R.uniform(1.5, 6), R.uniform(-3.6, 4)), R.uniform(.06, .3), glass(rim=R.choice([BLUE, BLUE, GREEN]), rs=2.5))


def node():
    """the map of the wallets, and the new one: everything runs to it"""
    go(1.5, 12.0); studio(1.0, GOLD, 500); c = Vector((0, 0, .75) if not Wd else (2.55, 0, 0)); Rr = 1.95 if not Wd else 2.2
    catch(c, (-16, 7, -6), (1.2, 1.9), .34); ball(c, Rr, glass(rim=lin('#10ff80'), rs=3.2, thin=.0, pw=7.)); coin(c, Rr * .6, (-16, 7, -6)); l = D.lights.new('p', 'POINT'); l.energy = 150; l.color = GREEN; l.shadow_soft_size = .5; o = link(D.objects.new('p', l)); o.location = c + Vector((-1.0, -1.1, -1.35))
    P = [(-3.0, 1.5, 2.95, .52, 0), (2.95, 1.8, 3.05, .46, 1), (-3.25, .6, -.65, .44, 1), (3.3, 1.2, .15, .36, 0), (-1.75, 3, 3.6, .24, 2), (1.3, 3, 3.75, .2, 0), (-3.7, 3, 1.3, .22, 0), (2.75, .4, -1.35, .3, 2), (-2.45, -1.2, -1.35, .2, 0), (3.75, 3, 1.75, .2, 1)] if not Wd else \
        [(-.75, 1.5, 2.85, .55, 0), (5.9, 1.8, 2.75, .5, 1), (-.95, .6, -2.5, .46, 1), (6.3, 1.2, -.6, .4, 0), (1.6, 3, 3.75, .24, 2), (4.3, 3, 3.6, .22, 0), (-1.25, 3, 1.35, .26, 0), (5.3, .4, -2.95, .36, 2), (2.3, -1.5, -3.35, .22, 0), (-1.75, 2.6, -.75, .24, 1), (6.9, 3, 1.2, .2, 2)]
    M = [glass(rim=BLUE, rs=4.5), glass(rim=lin('#aab6ff'), rs=1.5), glass(rim=GOLD, rs=4)]; W = [glow((.06, .13, 1.), 6), glow((.22, .32, 1.), 3), glow((1., .45, .08), 5)]
    for i, (x, y, z, r, k) in enumerate(P):
        p = Vector((x, y, z)); ball(p, r, M[k]); r > .28 and ball(p, r * .34, [glow(lin('#3550ff'), 5), metal(SILVER, .15), glow(GOLD, 7)][k])
        d = (c - p).normalized(); s = d.cross(Vector((0, 1, 0))) * (.5 if i % 2 else -.5); a, b = p + d * r, c - d * Rr; m = (a + b) / 2 + s * 1.5; arc(a, m, b, .014, W[k], .7, 2.1)
        q = a * .16 + m * .48 + b * .36; ball(q, .045, glow((1, 1, 1), 26))
    for i, j in ((0, 4), (4, 5), (1, 5), (0, 6), (2, 6), (1, 9), (3, 9), (3, 7), (2, 8)):
        a, b = Vector(P[i][:3]), Vector(P[j][:3]); d = (b - a).normalized(); arc(a + d * P[i][3], (a + b) / 2 + d.cross(Vector((0, 1, 0))) * .45, b - d * P[j][3], .007, W[1])
    for i in range(26): ball((R.uniform(-VW * .7, VW * .7), R.uniform(5, 13), R.uniform(-6, 6)), R.uniform(.05, .25), glass(rim=R.choice([BLUE, BLUE, GREEN, GOLD]), rs=5))
    for x, z, r in (((-3.9, -3.2, .5), (3.7, 3.9, .42)) if not Wd else ((6.3, -3.0, .5),)): ball((x * .55, -5.6, z * .55), r, glass(rim=BLUE, rs=3))


def fade(m, a, b):
    t = m.node_tree; n = t.nodes.new; L = t.links.new; g = n('ShaderNodeNewGeometry'); s = n('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], s.inputs[0]); r = n('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; L(s.outputs[1], r.inputs[0]); r.inputs[1].default_value = a; r.inputs[2].default_value = b; tr = n('ShaderNodeBsdfTransparent'); mx = n('ShaderNodeMixShader'); L(r.outputs[0], mx.inputs[0]); L(t.nodes['Principled BSDF'].outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(mx.outputs[0], t.nodes['Material Output'].inputs[0])


def candle():
    """one green candle, much taller than her, on a wet floor; the others are blue and small"""
    S = go(5, 12, cam=(0, -12, .2), look=(0, 0, .2)); fl = mat('floor', Base_Color=(.004, .006, .02), Roughness=.16, Specular_IOR_Level=.9); Z = -2.75
    bpy.ops.mesh.primitive_plane_add(size=90, location=(0, 10, Z)); f = bpy.context.object; f.data.materials.append(fl); f['front'] = False; fade(fl, 3, 17)
    lamp((-7, -8, 8), size=3, size_y=9, p=420).visible_glossy = False; lamp((-9, -3, 1), size=1.6, size_y=12, p=300).visible_glossy = not Wd; lamp((2, -15, 7), size=12, size_y=4, p=900, c=lin('#c4ceff')).visible_glossy = False; lamp((0, 11, 9), to=(0, 3, 0), size=14, size_y=4, p=1400, c=BLUE)
    def body(x, y, z0, z1, wd, col, em, wick):
        m = D.materials.new('cd'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; n = t.nodes.new; L = t.links.new
        b.inputs['Base Color'].default_value = (*[v * .5 for v in col], 1); b.inputs['Roughness'].default_value = .07; b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .02; b.inputs['Emission Color'].default_value = (*col, 1)
        tc = n('ShaderNodeTexCoord'); sp = n('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sp.inputs[0]); rp = n('ShaderNodeValToRGB'); L(sp.outputs[2], rp.inputs[0]); E = rp.color_ramp.elements; E[0].position = 0; E[0].color = (.16,) * 3 + (1,); E[1].position = 1; E[1].color = (1, 1, 1, 1)
        ax = n('ShaderNodeMath'); ax.operation = 'MULTIPLY_ADD'; L(sp.outputs[0], ax.inputs[0]); ax.inputs[1].default_value = 2; ax.inputs[2].default_value = -1; pw = n('ShaderNodeMath'); pw.operation = 'POWER'; ab = n('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L(ax.outputs[0], ab.inputs[0]); L(ab.outputs[0], pw.inputs[0]); pw.inputs[1].default_value = 5; ad = n('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; L(pw.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = .9; ad.inputs[2].default_value = .34; mu = n('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L(rp.outputs[0], mu.inputs[0]); L(ad.outputs[0], mu.inputs[1]); m2 = n('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L(mu.outputs[0], m2.inputs[0]); m2.inputs[1].default_value = em * 1.5; L(m2.outputs[0], b.inputs['Emission Strength'])
        box((x, y, (z0 + z1) / 2), (wd, wd, z1 - z0), m, .07); k = glow(col, em * 2.6); box((x, y, (wick[0] + wick[1]) / 2), (.05, .05, wick[1] - wick[0]), k, .01)
    X = 1.75 if not Wd else 1.25
    body(X, .6, Z + .5, 3.0, 1.18, lin('#08f07a'), 1.15, (Z + .02, 3.75))
    small = [(-1.35, 1.1, .2, 1.3), (-2.65, 1.7, -.1, 1.15), (-3.95, 2.3, .35, 1.5), (-5.25, 2.9, .1, .9), (-6.6, 3.5, .5, 1.7), (-7.9, 4.1, .2, 1.1)] + [(-9.2 - 1.3 * i, 4.7 + .6 * i, R.uniform(0, .5), R.uniform(1, 1.8)) for i in range(4)]
    for dx, y, a, b in small: body(X + dx, y + .9, Z + .35 + a, Z + .35 + b, .72, lin('#2338e8'), .32, (Z + .1 + a * .6, Z + .6 + b))
    for i in range(3): body(X + 1.55 + 1.35 * i, 2.2 + i, Z + .4, Z + 1.2 + .2 * i, .72, lin('#2338e8'), .0 + .22, (Z + .1, Z + 1.5 + .2 * i)) if Wd and i < 0 else None
    Q = [(X + 1.15, .4, 2.75, .2), (X + 1.75, 1.0, 1.9, .26), (X + 1.2, .2, .95, .17), (X + 1.8, .6, .1, .3), (X + 1.25, 1.2, -.75, .2)] if not Wd else [(X - 1.15, .6, 3.0, .2), (X - 1.9, 1.2, 2.3, .27), (X - 1.0, .2, 1.95, .15), (X - 2.75, 1.5, 3.05, .17)]
    col = D.collections.new('coins'); S.collection.children.link(col)
    for x, y, z, r in Q: [col.objects.link(o) for o in coin((x, y, z), r, (R.uniform(-38, 38), R.uniform(-25, 25), R.uniform(-40, 40)))]
    fr = lamp((-3, -14, 4), size=13, size_y=9, p=1500); fr.light_linking.receiver_collection = col
    full = os.path.join(H, 'up/p4-relit.png')
    if os.path.exists(full): picture(full, (MX, -.05, Z), 4.9, power=.8)
MX = -2.05 if fmt == 'sq' else -2.25


def moon():
    """a coin like a planet, lit from behind"""
    go(None); coin((0, 0, .9) if not Wd else (3.15, 0, 0), 2.25 if not Wd else 3.0, (-27, 7, -10))
    lamp((7, 5.5, 5), size=6, p=2600, c=GREEN); lamp((-6.5, -2, 6.5), size=3, size_y=8, p=420, c=(.92, .95, 1)); lamp((-8, 3, -3), size=3, size_y=8, p=500, c=BLUE); catch((0, 0, .9) if not Wd else (3.15, 0, 0), (-27, 7, -10), (1.7, 2.3), .5); lamp((-5, -15, -3), size=2, size_y=8, p=90, c=(.8, .86, 1))


def neon():
    """a neon sign on a brick wall"""
    go(None, cam=(0, -12, 0)); b = mat('brick', Base_Color=(.05, .05, .07), Roughness=.48); t = b.node_tree; n = t.nodes.new; L = t.links.new; P = t.nodes['Principled BSDF']
    co = n('ShaderNodeTexCoord'); mp = n('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (math.pi / 2, 0, 0); L(co.outputs['Object'], mp.inputs[0]); br = n('ShaderNodeTexBrick'); L(mp.outputs[0], br.inputs[0]); br.inputs['Scale'].default_value = 1.25; br.inputs['Mortar Size'].default_value = .018; br.inputs['Mortar Smooth'].default_value = .35; br.inputs['Color1'].default_value = (.095, .085, .13, 1); br.inputs['Color2'].default_value = (.05, .046, .085, 1); br.inputs['Mortar'].default_value = (.018, .018, .03, 1); ns = n('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 9; ns.inputs['Detail'].default_value = 9; L(mp.outputs[0], ns.inputs[0]); mx = n('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = .75; L(br.outputs[0], mx.inputs[6]); L(ns.outputs[1], mx.inputs[7]); L(mx.outputs[2], P.inputs['Base Color'])
    am = n('ShaderNodeMath'); am.operation = 'MULTIPLY_ADD'; L(br.outputs[1], am.inputs[0]); am.inputs[1].default_value = -1.; L(ns.outputs[0], am.inputs[2]); bp = n('ShaderNodeBump'); bp.inputs['Strength'].default_value = .8; bp.inputs['Distance'].default_value = .07; L(am.outputs[0], bp.inputs['Height']); L(bp.outputs[0], P.inputs['Normal'])
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, .55, 0), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.data.materials.append(b); o['front'] = False; mp.inputs['Rotation'].default_value = (0, 0, 0)
    A = {'N': ([[(0, 0), (0, 1), (.62, 0), (.62, 1)]], .62), 'E': ([[(.5, 1), (0, 1), (0, 0), (.5, 0)], [(0, .5), (.42, .5)]], .5), 'W': ([[(0, 1), (.2, 0), (.41, .72), (.62, 0), (.82, 1)]], .82), 'B': ([[(0, 0), (0, 1), (.3, 1), (.46, .94), (.52, .77), (.46, .6), (.3, .54), (0, .54)], [(.3, .54), (.5, .47), (.57, .28), (.5, .07), (.3, 0), (0, 0)]], .57), 'U': ([[(0, 1), (0, .24), (.09, .05), (.29, 0), (.49, .05), (.58, .24), (.58, 1)]], .58), 'Y': ([[(0, 1), (.3, .48), (.6, 1)], [(.3, .48), (.3, 0)]], .6), ' ': ([], .22)}
    clip = metal((.3, .3, .34), .3)
    def tube(pts, mt, w, rnd=.07):
        cu = D.curves.new('n', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = w; cu.bevel_resolution = 4; cu.use_fill_caps = True; s = cu.splines.new('BEZIER'); Q = []
        for i, p in enumerate(pts):       # round corners
            if 0 < i < len(pts) - 1:
                a, c = Vector(pts[i - 1]), Vector(pts[i + 1]); p = Vector(p); ra = min(rnd, (a - p).length * .45); rc = min(rnd, (c - p).length * .45); Q += [(p + (a - p).normalized() * ra, p), (p + (c - p).normalized() * rc, p)]
            else: Q.append((Vector(p), None))
        s.bezier_points.add(len(Q) - 1)
        for i, (b_, (q, k)) in enumerate(zip(s.bezier_points, Q)):
            b_.co = q; b_.handle_left_type = b_.handle_right_type = 'FREE'; b_.handle_left = b_.handle_right = q
            if k is not None: (setattr(b_, 'handle_right', q.lerp(k, .6)) if (i % 2 == 1) else setattr(b_, 'handle_left', q.lerp(k, .6)))
        cu.materials.append(mt); link(D.objects.new('n', cu))
    def word(s, x, z, ht, mt, gap=.2, w=.05):
        tot = sum(A[c][1] for c in s) * ht + gap * ht * (len(s) - 1); x -= tot / 2
        for c in s:
            for st in A[c][0]: tube([(x + a * ht, 0, z + b_ * ht) for a, b_ in st], mt, w, .09 * ht)
            if not A[c][0]: x += (A[c][1] + gap) * ht; continue
            a, b_ = A[c][0][0][1]; box((x + a * ht, .28, z + b_ * ht * .8 + .1), (.05, .5, .05), clip, .01); x += (A[c][1] + gap) * ht
    g, b2, go_ = glow((.02, 1., .10), 4.6), glow((.05, .12, 1.), 6.5), glow((1., .42, .06), 4)
    if Wd: cx, cz, ht = -2.9, .5, 1.95; word('NEW', cx, cz, ht, g, .21); word('BUY', cx, cz - ht - .42, ht, g, .25); W2, e, q = 2.85, cz + ht + .8, cz - ht - .95
    else: cx, cz, ht = 0, 1.35, 1.26; word('NEW BUY', cx, cz, ht, g, .205); W2, e, q = 3.72, cz + ht + .72, cz - .52
    a, c = cx - W2, cx + W2; tube([(cx - .62, .1, e), (a, .1, e), (a, .1, q), (c, .1, q), (c, .1, e), (cx + .62, .1, e)], b2, .038, .5)
    hx = [(cx + .42 * math.sin(k * math.pi / 3), .05, e + .42 * math.cos(k * math.pi / 3)) for k in range(6)]; tube(hx + [hx[0]], b2, .028, .02); tube([(cx - .15, .05, e - .19), (cx - .15, .05, e + .19), (cx + .15, .05, e - .19), (cx + .15, .05, e + .19)], go_, .028, .02)
    lamp((-6, -8, 7), size=4, p=120, c=lin('#6070ff')); lamp((9, -3, 5), to=(3, 0, 0), size=3, p=150, c=lin('#4050ff'))


os.makedirs('r', exist_ok=True); globals()[name](); shoot(f'r/{name}-{fmt}'); print(name, fmt, round(time.time() - t0, 1), 's')
