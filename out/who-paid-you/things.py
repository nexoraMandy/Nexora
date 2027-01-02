"""The suspect of WHO PAID YOU?: a parrot, in pieces that move (body, head, the lower half of the beak, two wings); his perch, his hat, his crackers and the box they come from (../good-cop/eps/bl.py says how to use this).   TEXD: the folder of paint.py"""
import math, os, sys, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D + '/../good-cop/eps', D + '/../good-cop']
import bl; from bl import mat, thing, put, front, plate, rrect, box, ball, ring, tube, lathe, mesh; import paint; import bpy; from mathutils import Matrix, Vector
X = os.environ['TEXD']; P = math.pi; V3 = Vector
SOFT = dict(rough=.42, coat=.18, spec=.4)
mat('plume', (.010, .060, .98), **SOFT); mat('sky', (.16, .46, 1.), **SOFT); mat('navy', (.010, .020, .24), **SOFT); mat('gold', (1., .50, .020), **SOFT); mat('mask', (.93, .95, 1.), **SOFT); mat('eye', (.96, .97, 1.), rough=.08, coat=1.); mat('pupil', (.004, .006, .03), rough=.05, coat=1.); mat('glint', (1, 1, 1), rough=.2, glow=1.6); mat('beak', (.030, .034, .060), rough=.16, coat=.9); mat('claw', (.10, .11, .17), rough=.4, coat=.2); mat('tongue', (.95, .16, .26), rough=.3); mat('cheek', (1., .34, .50), rough=.7, coat=0)
mat('wood', (.52, .25, .09), rough=.45, coat=.35); mat('white', (.90, .92, .98), rough=.12, coat=.9); mat('brass', (.90, .62, .22), rough=.2, coat=0, metal=1); mat('felt', (.016, .015, .020), rough=.9, coat=0); mat('band', (.62, .010, .016), rough=.6, coat=0); mat('crack', tex=X + '/cracker.png', rough=.8, coat=0, bump=.25, bs=18); mat('crumb', (.90, .56, .22), rough=.85, coat=0); mat('print', tex=X + '/box.png', rough=.35, coat=.3); mat('carton', (.012, .040, .80), rough=.4, coat=.3); r_ = np.random.default_rng(5)


def smooth(o, k=1): q = o.modifiers.new('u', 'SUBSURF'); q.levels = q.render_levels = k; return o
def body_(A, n=48):
    """a soft body through (y, z, half width, half depth)"""
    A = np.array(A, float); t = np.linspace(0, len(A) - 1, 60); i = np.minimum(t.astype(int), len(A) - 2); g = (t - i)[:, None]; a = lambda j: A[np.clip(i + j, 0, len(A) - 1)]; C = .5 * (2 * a(0) + (a(1) - a(-1)) * g + (2 * a(-1) - 5 * a(0) + 4 * a(1) - a(2)) * g ** 2 + (3 * a(0) - a(-1) - 3 * a(1) + a(2)) * g ** 3); th = np.linspace(0, 2 * P, n, endpoint=False); V = [(max(w, .002) * math.cos(h), y + max(d, .002) * math.sin(h), z) for y, z, w, d in C for h in th]; m = len(C); return mesh(V, [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(m - 1) for k in range(n)])
def feather(L, w, M, name, var, m, th=.045, bend=.0):
    """one feather, hanging from the origin down −z; its face looks at −y"""
    nu, nv = 14, 9; V = []; prof = lambda u: w * math.sin(min(1, u / .62) * P / 2) ** .7 * (1 if u < .72 else math.sqrt(max(0, 1 - ((u - .72) / .28) ** 2)))
    for s in (-1, 1):
        for i in range(nu): u = i / (nu - 1); [V.append((prof(u) * v, s * th * (1 - v * v) ** .5 * (1 - u * .55) + .10 * w * v * v + bend * u * u - .03 * (1 - abs(v)) * (s < 0), -L * u)) for v in np.linspace(-1, 1, nv)]
    a = lambda s, i, j: (s * nu + i) * nv + j; Q = [(a(0, i, j), a(0, i, j + 1), a(0, i + 1, j + 1), a(0, i + 1, j))[::-1] for i in range(nu - 1) for j in range(nv - 1)] + [(a(1, i, j), a(1, i, j + 1), a(1, i + 1, j + 1), a(1, i + 1, j)) for i in range(nu - 1) for j in range(nv - 1)]; o = mesh(V, Q); q = o.modifiers.new('w', 'WELD'); q.merge_threshold = .004; o.matrix_world = M; return put(o, name, var, m=m)


# ---- what he sits on: the bar is at 1.55
thing('perch'); BAR = 1.55; put(lathe([(0, 0), (.95, 0), (1.0, .05), (.98, .13), (.60, .20), (.22, .25), (.13, .40), (.10, 1.0), (.10, BAR), (0, BAR)], 64), 'perch', m='white'); o = tube([(x, 0, BAR + .03 * math.cos(x * 1.5)) for x in np.linspace(-1.35, 1.35, 30)], .125, 20); put(o, 'perch', m='wood'); [put(ball(.19, (s * 1.38, 0, BAR), (1, 1, 1), 28), 'perch', m='brass') for s in (1, -1)]
put(tube([(-1.12, -.0, BAR - .1), (-1.12, -.06, BAR - .40)], .022, 10), 'perch', m='brass'); put(lathe([(0, .0), (.05, .0), (.10, -.05), (.14, -.16), (.20, -.26), (.215, -.29), (.19, -.285), (0, -.20)], 36, (-1.12, -.06, BAR - .36)), 'perch', m='brass'); put(ball(.055, (-1.12, -.06, BAR - .66), n=18), 'perch', m='brass')

# ---- him. His feet are on the bar; his tail goes down behind it
thing('body'); B = [(.30, -.16, .05, .05), (.22, -.02, .34, .28), (.10, .30, .60, .50), (.0, .78, .75, .62), (.02, 1.25, .73, .60), (.08, 1.66, .58, .50), (.10, 1.98, .44, .40), (.10, 2.18, .20, .20), (.10, 2.24, .02, .02)]; put(body_(B), 'body', m='plume')
o = body_([(y - .075, z, w * .86, d * .94) for y, z, w, d in B[:-1]] + [(.10 - .07, 2.20, .02, .02)]); put(o, 'body', m='gold')                                     # the yellow front
for row in range(7):                                                              # …with its feathers
    z = 1.78 - row * .215; n = [4, 5, 6, 6, 6, 5, 4][row]
    for k in range(n):
        a = (k - (n - 1) / 2) * .30 + (0); i = np.interp(z, [b[1] for b in B], range(len(B))); y0, _, w, d = [np.interp(i, range(len(B)), [b[c] for b in B]) for c in range(4)]; x = w * .90 * math.sin(a * 1.15); y = y0 - .07 - d * .97 * math.cos(a * 1.15); M = Matrix.Translation((x, y + .035, z + .12)) @ Matrix.Rotation(a * 1.1, 4, 'Z') @ Matrix.Rotation(-.16 + .05 * row, 4, 'X'); feather(.34, .155, M, 'body', '', 'gold', .03)
for k, (x, c, L) in enumerate(((0, 'plume', 2.35), (-.13, 'sky', 2.1), (.13, 'sky', 2.1), (-.25, 'navy', 1.8), (.25, 'navy', 1.8))): feather(L, .17, Matrix.Translation((x, .36 + .035 * k, .16)) @ Matrix.Rotation(.10, 4, 'X') @ Matrix.Rotation(-x * .35, 4, 'Y'), 'body', '', c, .05)
for s in (1, -1):
    put(ball(.20, (s * .30, -.10, .10), (1, 1, 1.1), 24), 'body', m='gold')
    for a in (-.34, 0, .34): put(tube([(s * .30, -.02, .10), (s * .30 + a * .22, -.16, .07), (s * .30 + a * .42, -.235, -.05), (s * .30 + a * .46, -.20, -.19)], [.07, .075, .065, .03], 14), 'body', m='claw')

# ---- his head turns on his neck; the lower beak on its hinge (HINGE), both from the same point
LOOKS = ('open', 'shut', 'left', 'half', 'wide'); thing('head'); o = ball(.80, (0, 0, .46), (1, .96, .93), 56); head0 = o.data.copy(); bpy.data.objects.remove(o)
def eyes(l):
    for s in (1, -1):
        C = V3((s * .41, -.60, .56)); A = Matrix.Translation(C) @ Matrix.Rotation(s * .50, 4, 'Z') @ Matrix.Rotation(-.08, 4, 'X')
        def add(o, M, m): o.matrix_world = A @ M @ o.matrix_world; bpy.context.view_layer.update(); return put(o, 'head', l, m=m)
        bl_ = lambda r, at, s_, n=32: (lambda o: (bpy.context.view_layer.update(), o)[1])(ball(r, at, s_, n))
        add(bl_(.40, (0, .06, -.06), (.92, .30, 1.02), 40), Matrix(), 'mask')
        if l == 'shut': add(tube([(-.19, -.10, .0), (-.10, -.125, -.065), (0, -.13, -.085), (.10, -.125, -.065), (.19, -.10, .0)], [.016, .030, .034, .030, .016], 12), Matrix(), 'pupil')
        else:
            R = .245 if l == 'wide' else .225; add(bl_(R, (0, -.015, 0), (1, .52, 1), 40), Matrix(), 'eye'); dx, dz, pr = dict(left=(-.105, .0, .115), half=(-.02 * s, -.02, .115), wide=(0, .0, .085)).get(l, (-.03 * s, .01, .135)); add(bl_(pr, (dx, -.126 if l == 'wide' else -.100, dz), (1, .42, 1), 32), Matrix(), 'pupil'); add(bl_(pr * .30, (dx + .05 * pr / .135, -.160 if l == 'wide' else -.150, dz + .055 * pr / .135), (1, .5, 1), 16), Matrix(), 'glint')
            if l == 'half': o = bl_(.262, (0, -.01, 0), (1, .56, 1), 40); me = o.data; v = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); v[:, 2] = np.maximum(v[:, 2], .03 - .05 * s * v[:, 0] / .262 * 0); me.vertices.foreach_set('co', v.ravel()); me.update(); add(o, Matrix(), 'sky')
        by, tl = dict(half=(.275, -.10), wide=(.40, .09), left=(.34, .0), shut=(.30, .06)).get(l, (.335, .05)); hug = lambda p: (lambda w: A.inverted() @ (HC + (w - HC) * (1.035 / math.sqrt(sum(((w - HC)[i] / q) ** 2 for i, q in enumerate((.80, .768, .744)))))))(A @ V3(p)); HC = V3((0, 0, .46)); k_ = np.linspace(-1, 1, 9); add(tube([tuple(hug((.19 * u, -.105 + .035 * u * u, by + .055 * (1 - abs(u)) - tl * s * u))) for u in k_], [.022 + .016 * (1 - abs(u)) for u in k_], 12), Matrix(), 'navy')          # the eyebrows lie on his head: they used to hang in the air beside it
        add(bl_(.11, (s * .20, .02, -.30), (1.2, .32, .8), 20), Matrix(), 'cheek')
def beak(l):
    """the upper half: it comes out, and hooks down"""
    C = [(-.55, .44, .31, .27), (-.78, .42, .29, .27), (-1.00, .33, .225, .22), (-1.15, .17, .145, .15), (-1.20, -.02, .065, .075), (-1.17, -.13, .006, .008)]; A = np.array(C); t = np.linspace(0, 5, 44); i = np.minimum(t.astype(int), 4); g = (t - i)[:, None]; a = lambda j: A[np.clip(i + j, 0, 5)]; Q = .5 * (2 * a(0) + (a(1) - a(-1)) * g + (2 * a(-1) - 5 * a(0) + 4 * a(1) - a(2)) * g ** 2 + (3 * a(0) - a(-1) - 3 * a(1) + a(2)) * g ** 3); n = 32; tg = np.gradient(Q[:, :2], axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); V = []
    for (y, z, w, h), (ty, tz) in zip(Q, tg): V += [(w * math.cos(u), y + h * math.sin(u) * -tz, z + h * math.sin(u) * ty * -1) for u in np.linspace(0, 2 * P, n, endpoint=False)]
    m = len(Q); o = mesh(V, [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(m - 1) for k in range(n)]); bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); put(o, 'head', l, m='beak'); [put(ball(.030, (s * .13, -.70, .655), n=14), 'head', l, m='pupil') for s in (1, -1)]
def crest(v):
    up = .38 if v else 0
    for k, (x, a, L, c) in enumerate(((0, -.95, .62, 'sky'), (-.13, -.80, .55, 'plume'), (.13, -.80, .55, 'plume'), (-.24, -.62, .44, 'sky'), (.24, -.62, .44, 'sky'))): feather(L, .12, Matrix.Translation((x, .10, 1.12)) @ Matrix.Rotation(-x * 1.5, 4, 'Y') @ Matrix.Rotation(P + a * (1 - up) * -1, 4, 'X'), 'crest', v, c, .035, .12)
thing('crest'); crest(''); crest('up')
for l in LOOKS: o = bpy.data.objects.new('h', head0.copy()); bl.col.objects.link(o); o.scale = (1, .96, .93); o.location = (0, 0, .46); put(o, 'head', l, m='plume'); eyes(l); beak(l)
thing('jaw'); o = ball(.25, (0, -.66, .105), (.86, 1.22, .50), 36); put(o, 'jaw', m='beak'); o = ball(.15, (0, -.70, .175), (.8, 1.5, .5), 24); put(o, 'jaw', m='tongue')

# ---- a wing hangs from his shoulder, and opens from there
for name, s in (('wingr', 1), ('wingl', -1)):
    thing(name); W_ = .82; T_ = V3((s * math.cos(W_), math.sin(W_), 0)); N_ = V3((s * math.sin(W_), -math.cos(W_), 0))                          # along the wing (back and out), and out of it
    for row, (c, z, L, w, n) in enumerate((('navy', -.58, 1.05, .185, 5), ('sky', -.30, .80, .195, 5), ('plume', -.02, .66, .22, 4))):
        for k in range(n): u = k / (n - 1) - .5; at = T_ * (u * .80) + N_ * (.03 + .05 * row) + V3((0, 0, z + .08 * math.cos(u * 3))); feather(L * (1 - .25 * max(0, -u)), w, Matrix.Translation(at) @ Matrix.Rotation(s * (P / 2 - W_ + .0) * 1., 4, 'Z') @ Matrix.Rotation(-u * .42 * s, 4, 'Y'), name, '', c, .05)
    o = ball(.36, (0, 0, -.02), (1.18, .58, .92), 36); o.rotation_euler = (0, 0, s * (P / 2 - W_)); put(o, name, m='plume')

# ---- somebody has been watching the detective
thing('hat'); put(lathe([(0, .0), (.80, .0), (.93, .035), (1.0, .10), (.985, .125), (.90, .075), (.60, .06), (.585, .10), (.56, .42), (.50, .58), (.38, .63), (.20, .57), (0, .54)], 72), 'hat', m='felt'); put(lathe([(.592, .07), (.612, .08), (.600, .20), (.585, .21)], 72), 'hat', m='band')
# ---- his fee
def crk(name, var, P_): o = plate(P_, .13, .035, (0, 0, 0), 3); bpy.context.view_layer.update(); o.data.transform(o.matrix_world); o.matrix_world = Matrix(); front(o, 'crumb', 'crack', (-.5, -.5, .5, .5), .6); put(o, name, var)
t = np.linspace(-.5, .5, 60, endpoint=False); e = [(x, -.46 + .014 * math.cos(x * 2 * P * 9)) for x in t * .92]; S_ = e + [(-y, x) for x, y in e] + [(-x, -y) for x, y in e] + [(y, -x) for x, y in e]; thing('cracker'); crk('cracker', '', S_)
S2 = [p for p in S_ if (p[0] + .30) ** 2 + (p[1] - .42) ** 2 > .36 ** 2 or True]; a_ = np.linspace(-.35, -1.65, 26); cut = [(-.28 + (.40 + .03 * math.sin(k * 2.4)) * math.cos(a * 1.0), .36 + (.40 + .03 * math.sin(k * 2.4)) * math.sin(a)) for k, a in enumerate(a_)]; In = lambda p: (p[0] + .28) ** 2 + (p[1] - .36) ** 2 > .40 ** 2; k0 = next(i for i in range(len(S_)) if In(S_[i - 1]) and not In(S_[i])); O = S_[k0:] + S_[:k0]; O = [p for p in O if In(p)]; d2 = lambda p, q: (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2; C_ = [p for p in ((-.28 + (.40 + .022 * math.sin(a * 13)) * math.cos(a), .36 + (.40 + .022 * math.sin(a * 13)) * math.sin(a)) for a in np.linspace(.6, -3.7, 90)) if abs(p[0]) < .452 and abs(p[1]) < .452]; C_ = C_ if d2(C_[0], O[-1]) < d2(C_[-1], O[-1]) else C_[::-1]; crk('cracker', 'bit', O + C_)
def crumb(at, r, name, var=''): o = ball(r, (0, 0, 0), (1, r_.uniform(.7, 1.1), r_.uniform(.5, .8)), 10); v = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); v *= np.repeat(r_.uniform(.72, 1.2, len(v) // 3), 3); o.data.vertices.foreach_set('co', v); o.data.update(); o.rotation_euler = r_.uniform(0, 6, 3); o.location = at; put(o, name, var, m='crumb', shade=False)
for i in range(8): thing(f'bit{i}'); crumb((0, 0, 0), .040 + .012 * (i % 3), f'bit{i}')
thing('trail')                                                                     # from his perch to the box, on the table: x to the left, y to you
for k in range(64): u = (k + .5) / 64; c = V3((mixx := -3.55 * u, .15 * math.sin(u * 7) - .25 - .9 * u, 0)); crumb((c.x + r_.normal(0, .09), c.y + r_.normal(0, .10), .035), r_.uniform(.030, .075), 'trail')
thing('box'); BW, BH = paint.BW, paint.BH; o = box(BW, BH, .85, .025, (0, 0, BH / 2)); bpy.context.view_layer.update(); o.data.transform(o.matrix_world); o.matrix_world = Matrix(); front(o, 'carton', 'print', (-BW / 2, 0, BW / 2, BH)); put(o, 'box', wn=True)
for s in (1, -1): o = plate([(-BW / 2, 0), (BW / 2, 0), (BW / 2 - .06, .46), (-BW / 2 + .06, .46)], .03, .008, (0, 0, 0), 2); o.matrix_world = Matrix.Translation((0, s * .41, BH - .01)) @ Matrix.Rotation(s * -1.0, 4, 'X') @ o.matrix_world; put(o, 'box', m='carton')
o = plate(S_, .13, .03, (0, 0, 0), 3); o.matrix_world = Matrix.Translation((.28, .02, BH + .10)) @ Matrix.Rotation(.35, 4, 'Y') @ o.matrix_world; put(o, 'box', m='crumb'); o = plate(S_, .13, .03, (0, 0, 0), 3); o.matrix_world = Matrix.Translation((-.36, .12, BH + .02)) @ Matrix.Rotation(-.25, 4, 'Y') @ o.matrix_world; put(o, 'box', m='crumb')
if __name__ == '__main__': bl.main()
