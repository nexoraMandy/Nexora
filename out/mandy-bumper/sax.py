"""The saxophone (Blender, Cycles): body, neck, bell, keys, rods, guards, mouthpiece, and its dark glasses.   python sax.py NAME OUT [scale] [samples]
    bell  keys  whole     three close pictures in the dark, one lamp (gold)          room     cut out, in the light of the white room          OUT.blend keeps the model
1 unit = 10 cm; the body stands on z, the bell is on the right (+x), the keys look at the camera (−y)."""
import math, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../mandy-set'); import bpy, sets as M, numpy as np
from mathutils import Vector as Vec
from sets import mat, light, world
smooth = lambda o: [setattr(p, 'use_smooth', True) for p in o.data.polygons]


def mesh(V, F, m, name='m'):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.update(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.data.materials.append(m); smooth(o); return o


def catmull(P, n=14):
    P = [np.array(p, float) for p in P]; Q = [2 * P[0] - P[1], *P, 2 * P[-1] - P[-2]]; o = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for i in range(n): t = i / n; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o + [P[-1]])


def tube(P, m, n=64, wall=0., name='tube'):
    """P: (x, y, z, radius)…, in a plane y = const: swept, with an inside if wall > 0"""
    C = catmull(P); X, R = C[:, :3], C[:, 3]; T = np.gradient(X, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; Y = np.array([0., 1., 0.]); V = []; F = []
    N = np.cross(T, Y); N /= np.linalg.norm(N, axis=1)[:, None]; layers = [(X, R)] + ([(X[::-1], R[::-1] - wall)] if wall else []); NN = [N] + ([N[::-1]] if wall else [])
    for (Xq, Rq), Nq in zip(layers, NN):
        for x, r, k in zip(Xq, Rq, Nq): V += [x + r * (math.cos(a) * k + math.sin(a) * Y) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    K = sum(len(q[0]) for q in layers); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(K - 1) for j in range(n)]; return mesh(V, F, m, name)


def rod(a, b, r, m, n=20):
    a, b = Vec(a), Vec(b); bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=(b - a).length, location=(a + b) / 2, vertices=n); o = bpy.context.object; o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(m); smooth(o); return o


def lathe(P, at, d, m, n=48):
    """a profile (radius, height) turned round the direction d at the point at"""
    q = Vec(d).normalized().to_track_quat('Z', 'Y'); V = [Vec(at) + q @ Vec((r * math.cos(a), r * math.sin(a), h)) for r, h in P for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]; k = len(P)
    return mesh(V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)] + [tuple(range((k - 1) * n, k * n))], m)


def torus(at, d, R, r, m): bpy.ops.mesh.primitive_torus_add(location=at, major_radius=R, minor_radius=r, major_segments=64, minor_segments=14); o = bpy.context.object; o.rotation_euler = Vec(d).normalized().to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(m); smooth(o); return o
def ball(at, r, m): bpy.ops.mesh.primitive_uv_sphere_add(location=at, radius=r, segments=32, ring_count=18); o = bpy.context.object; o.data.materials.append(m); smooth(o); return o


def sax():
    gold, pale, dark, pearl, cork, skin = mat('gold', 'e8a63a', .16, 1., coat=.6), mat('pale', 'f6d58a', .20, 1., coat=.5), mat('ebon', '0b0b0d', .16, coat=.8), mat('pearl', 'f4f1ea', .22, coat=1), mat('cork', 'b98a5a', .8), mat('pad', '6b4a2c', .7)
    body = [(0, 0, 5.75, .185), (0, 0, 5.0, .20), (0, 0, 3.6, .265), (0, 0, 2.2, .335), (0, 0, .7, .415), (0, 0, .05, .45), (.12, 0, -.46, .475), (.48, 0, -.80, .50), (.90, 0, -.80, .525), (1.26, 0, -.46, .55), (1.40, 0, .06, .58), (1.44, 0, .8, .60), (1.52, 0, 1.6, .68), (1.68, 0, 2.25, .84), (1.90, 0, 2.74, 1.10), (2.04, 0, 2.97, 1.34), (2.10, 0, 3.06, 1.47)]
    tube(body, gold, 96, .035, 'body'); C = catmull(body); e = C[-1]; tn = C[-1, :3] - C[-3, :3]; torus(e[:3], tn, e[3], .045, pale)
    at = lambda z: float(np.interp(z, [.05, .7, 2.2, 3.6, 5., 5.75], [.45, .415, .335, .265, .20, .185]))
    for z in (5.72, 5.55, .02, -.10): torus((0, 0, z), (0, 0, 1), at(max(z, .05)) + .012, .035, pale)
    torus((1.405, 0, .10), (0, 0, 1), .59, .04, pale)
    # the neck, the cork and the mouthpiece
    tube([(0, 0, 5.70, .165), (0, 0, 6.05, .160), (-.10, 0, 6.42, .152), (-.42, 0, 6.70, .142), (-.90, 0, 6.72, .130), (-1.38, 0, 6.50, .118), (-1.72, 0, 6.26, .108)], gold, 48); torus((0, 0, 5.86), (0, 0, 1), .185, .04, pale); rod((-.30, 0, 6.78), (-.86, 0, 6.90), .035, pale); torus((-.55, -.02, 6.92), (0, 1, 0), .13, .026, pale)
    tube([(-1.52, 0, 6.41, .124), (-1.80, 0, 6.21, .122)], cork, 32); tube([(-1.66, 0, 6.315, .165), (-1.80, 0, 6.21, .182), (-2.10, 0, 5.99, .180), (-2.40, 0, 5.77, .135), (-2.62, 0, 5.61, .055)], dark, 48); [torus((-1.97 - .13 * i, 0, 6.088 - .095 * i), (-.8, 0, -.59), .188, .022, pale) for i in range(2)]
    # the holes and their cups, on the front; the pearls on the small ones; the rods they turn on
    def cup(p, d, r, pr=False, guard=False):
        p, d = Vec(p), Vec(d).normalized(); lathe([(r * .86, 0), (r * .86, .10)], p - d * .02, d, pale, 40); lathe([(r * .98, .10), (r * 1.0, .13)], p, d, skin, 40); lathe([(r * 1.02, .13), (r * 1.05, .16), (r * 1.02, .20), (r * .86, .225), (r * .80, .215), (r * .45, .235), (.001, .24)], p, d, gold, 48)
        if pr: lathe([(.105, .22), (.115, .27), (.105, .30)], p, d, pale, 32); lathe([(.092, .30), (.085, .325), (.05, .34), (.001, .343)], p, d, pearl, 32)
        if guard: torus(p + d * .42, d, r * .74, .026, pale); [rod(p + d * .42 + q * r * .74, p + q * r * 1.35 - d * .02, .028, pale) for q in [Vec((math.cos(a), 0, math.sin(a))) for a in (.6, 2.6, 4.7)]]
    F = (0, -1, 0)
    for z, r, pr in ((5.05, .13, 1), (4.70, .15, 1), (4.33, .17, 0), (3.93, .185, 1), (3.50, .20, 1), (2.92, .235, 1), (2.42, .25, 1), (1.88, .27, 1), (1.27, .30, 0), (.60, .335, 0)): cup((0, -at(z) + .01, z), F, r, pr, z < .7)
    cup((1.45, -.62, .75), (0, -1, 0), .36, 0, True); cup((1.58, -.76, 1.62), (0, -1, .12), .40, 0, True)
    for x, a, b, r in ((.36, .25, 5.3, .032), (.45, .9, 4.2, .028), (-.36, 1.0, 5.2, .032), (-.44, 2.2, 5.0, .026)):
        y = -.26; rod((x * 1.0, y, a), (x * .72, y + .06, b), r, pale); [ball((x + (x * .72 - x) * u, y + .06 * u, a + (b - a) * u), .055, gold) for u in np.linspace(0, 1, 6)]; [rod((x + (x * .72 - x) * u, y + .06 * u, a + (b - a) * u), ((x * .72) * .4, -.10, a + (b - a) * u), .022, pale) for u in np.linspace(0, 1, 6)]
    for z, r, sx in ((4.70, .15, 1), (3.93, .185, 1), (3.50, .20, -1), (2.92, .235, 1), (2.42, .25, -1), (1.88, .27, 1), (1.27, .30, 1), (.60, .335, 1)): rod((sx * .36, -.27, z), (sx * r * .8, -at(z) - .20, z), .03, gold)
    for i, z in enumerate((4.85, 4.45, 4.05)): rod((-.30, -.20, z), (-.78, -.36, z - .10), .035, pale); lathe([(.12, 0), (.13, .03), (.10, .06), (.001, .07)], (-.80, -.40, z - .10), (-.3, -1, .1), pearl, 32)
    for x, z in ((-.62, 2.05), (-.80, 1.78), (-.56, 1.55)): o = ball((x, -.36, z), .15, pale); o.scale = (1.1, .30, .72); rod((x, -.30, z), (-.36, -.24, z + .1), .028, pale)
    rod((.40, 0, 1.05), (.86, 0, 1.05), .045, pale); torus((.62, 0, 1.05), (0, 1, 0), .20, .035, pale)
    rod((.33, 0, .2), (.95, 0, .1), .03, pale)


def glasses(c=(1.78, -1.22, 2.30), tilt=(math.radians(82), math.radians(17), 0)):
    """two dark round lenses on the rim of the bell"""
    lens, rim = mat('lens', '050508', .05, coat=1), mat('rim', '17171c', .22, .6); e = bpy.data.objects.new('gl', None); bpy.context.collection.objects.link(e); o = []
    for x in (-.62, .62): o += [lathe([(.52, 0), (.52, .02), (.44, .07), (.001, .10)], (x, 0, 0), (0, 0, 1), lens, 64), torus((x, 0, .01), (0, 0, 1), .53, .055, rim)]
    o += [rod((-.14, .10, .03), (.14, .10, .03), .045, rim), rod((-1.12, .10, .0), (-1.42, .12, -.9), .04, rim), rod((1.12, .10, .0), (1.42, .12, -.9), .04, rim)]
    for q in o: q.parent = e
    e.location = c; e.rotation_euler = tilt; e.scale = (.86,) * 3; return e


def cam(s, at, dist, lens, px, py, scale, n, side=0., up=0., f=8.):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; p = Vec(at) + Vec((side, -dist, up)); o.location = p; o.rotation_euler = (Vec(at) - p).to_track_quat('-Z', 'Y').to_euler(); c.lens = lens; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.dof.use_dof = f < 20; c.dof.focus_distance = (Vec(at) - p).length - .3; c.dof.aperture_fstop = f
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = px, py, int(scale * 100); s.cycles.samples = n; s.cycles.use_denoising = True


if __name__ == '__main__':
    k, out = sys.argv[1:3]; scale = float(sys.argv[3]) if len(sys.argv) > 3 else 1; n = int(sys.argv[4]) if len(sys.argv) > 4 else 64; s = M.clear(); sax(); o = os.path.abspath(out)
    if k in ('whole', 'room'): glasses()
    if out.endswith('.blend'): glasses(); bpy.ops.wm.save_as_mainfile(filepath=o, compress=True); sys.exit()
    L = lambda x, y, z, to, c, p, size, sy=None: light('AREA', x, y, z, to, c, p, size, *([sy] if sy else []))
    if k == 'room':
        world(s, 'dfe6ff', .55); L(-5, -9, 4, (0, 0, 2.5), 'ffffff', 2600, 3.2, 9); L(5.5, -10, 2, (1, 0, 2), 'ffffff', 700, .5, 8); L(8, -5, 4, (1, 0, 2), 'c9d8ff', 1100, 1.2, 7); L(-6, 4, 3, (0, 0, 3), 'dfe8ff', 900, 3); L(3, -3, 12, (1, 0, 2), 'ffffff', 900, 4); cam(s, (.2, 0, 2.95), 30, 100, 900, 1500, scale, n, 2.5, 1.2, 40); s.render.film_transparent = True; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '16'; s.view_settings.view_transform = 'Standard'
    else:
        world(s, '1a0e04', .25); fl = mat('floor', '0a0705', .55); bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 14, 0), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(fl)
        L(-5, -5, 9, (.6, 0, 2.6), 'ffd9a0', 1500, 1.6); L(6, 3, 5, (1, 0, 2), 'ff8a2a', 1300, .6, 5.) ; L(-6, 3, 4, (0, 0, 3), 'ffb35a', 900, .5, 5.); L(1.5, -8, 1, (1.2, 0, 2), 'fff1d8', 160, .3, 5.); L(-1.5, -7, -5, (.6, 0, .2), 'ffb060', 420, 1.2, 3.)
        dict(bell=lambda: cam(s, (1.95, 0, 2.55), 9, 62, 1188, 2112, scale, n, 1.0, 3.2, .7), keys=lambda: cam(s, (.25, 0, 3.4), 8, 62, 1188, 2112, scale, n, -2.4, .5, .7), whole=lambda: cam(s, (.02, 0, 2.05), 26, 71, 1188, 2112, scale, n, 3.2, 1.6, 3.))[k](); s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_mode = 'RGB'; s.render.image_settings.color_depth = '16'
    s.render.filepath = o; bpy.ops.render.render(write_still=True)
