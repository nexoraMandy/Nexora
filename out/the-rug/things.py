"""The suspect of THE RUG: a small Persian rug, rolled and lying; his lawyer, a bath mat; a sock; and the boots of the bad cop (../good-cop/eps/bl.py says how to use this).   TEXD: the folder of paint.py"""
import math, os, sys, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D + '/../good-cop/eps', D + '/../good-cop']
import bl; from bl import mat, thing, put, front, plate, rrect, box, ball, ring, tube, lathe, mesh; import paint; import bpy; from mathutils import Matrix, Vector
X = os.environ['TEXD']; RH, L_ = paint.RH, paint.L; LOOKS = ('sleep', 'shut', 'open', 'fear', 'dizzy', 'up', 'down'); WOOL = dict(rough=.92, coat=0, spec=.15, sheen=.35, bump=.55, bs=30)
for l in LOOKS: mat('roll-' + l, tex=f'{X}/roll-{l}.png', wrap='REPEAT', **WOOL)
for l in ('sleep', 'fear', 'up'): mat('flat-' + l, tex=f'{X}/flat-{l}.png', **WOOL); mat(f'flat-{l}-n', tex=f'{X}/flat-{l}-noir.png', **{**WOOL, 'sheen': .05})
mat('back', tex=X + '/back.png', wrap='REPEAT', **WOOL); mat('fringe', (.86, .88, .95), rough=.9, coat=0, sheen=.3); mat('fringe-n', (.50, .40, .26), rough=.9, coat=0)
for l in ('open', 'shut', 'left', 'fear'): mat('mat-' + l, tex=f'{X}/mat-{l}.png', rough=.95, coat=0, spec=.1, sheen=.8, bump=.8, bs=34)
mat('fluff', (1., .40, .58), rough=.95, coat=0, spec=.1, sheen=.8, bump=.8, bs=34); mat('sock', tex=X + '/sock.png', rough=.9, coat=0, spec=.15, sheen=.3, bump=.5, bs=40); mat('rib', (.90, .92, .98), rough=.9, coat=0, sheen=.3); mat('button', (.012, .055, .96), rough=.25); mat('red', (.70, .012, .020), rough=.55, coat=.1); mat('leather', (.20, .085, .035), rough=.38, coat=.3); mat('brass', (.90, .62, .22), rough=.22, coat=0, metal=1); mat('boot', (.012, .011, .010), rough=.24, coat=.6); mat('tread', (.004, .0035, .003), rough=.8, coat=0); mat('sole', (.006, .005, .004), rough=.6, coat=0); mat('cloth', (.010, .009, .008), rough=.95, coat=0, spec=.1, bump=.12, bs=22)
r_ = np.random.default_rng(3)

# ---- rolled: standing on its foot at the origin, its face to you; the free end at the right, with its fringe
R, T, PT, TE = paint.RW / math.tau, .135, .165, math.radians(72); th = np.linspace(TE - math.tau * 4.35, TE, 4 * 90 + 32); rad = R - T / 2 - PT * (TE - th) / math.tau; r0 = np.array([rad * np.sin(th), -rad * np.cos(th)]).T; tn = np.gradient(r0, axis=0); tn /= np.linalg.norm(tn, axis=1, keepdims=True); nr = np.c_[tn[:, 1], -tn[:, 0]]
def roll(look):
    Z = [(0., .34), (.02, .44), (.06, .50), *((z, .5) for z in np.linspace(.3, RH - .3, 9)), (RH - .06, .50), (RH - .02, .44), (RH, .34)]; n = len(th); V, UV, Q, M = [], [], [], []
    for side in (1, -1):
        for z, k in Z: w = .012 * np.sin(th * 3 + z * 2.1) + .008 * np.sin(th * 7 - z * 3.3); p = r0 + nr * (side * T * k + w)[:, None]; V += [(*q, z) for q in p]; UV += [(a * R / paint.RW + .5, z / RH) for a in th]
    m = len(Z); at = lambda s, j, i: (s * m + j) * n + i; out = TE - math.tau * 1.12
    for j in range(m - 1):
        for i in range(n - 1): Q.append((at(0, j, i), at(0, j, i + 1), at(0, j + 1, i + 1), at(0, j + 1, i))); M.append(0 if th[i] > out else 1); Q.append((at(1, j, i + 1), at(1, j, i), at(1, j + 1, i), at(1, j + 1, i + 1))); M.append(1)
        Q.append((at(0, j, n - 1), at(1, j, n - 1), at(1, j + 1, n - 1), at(0, j + 1, n - 1))); M.append(1)
    for i in range(n - 1): Q.append((at(0, m - 1, i), at(0, m - 1, i + 1), at(1, m - 1, i + 1), at(1, m - 1, i))); Q.append((at(1, 0, i), at(1, 0, i + 1), at(0, 0, i + 1), at(0, 0, i))); M += [1, 1]
    return put(mesh(V, Q, UV, M), 'rug', look, ['roll-' + look, 'back'])
def strands(name, var, m, S):
    """a fringe: one short soft thread for each (from, towards)"""
    for a, d in S: d = np.array(d, float); L = .34 * r_.uniform(.85, 1.1); w = r_.normal(0, .035, 3); P = [np.array(a) + d * L * t + w * math.sin(t * 2.6) + np.array([0, 0, -.10 * t * t]) for t in np.linspace(0, 1, 5)]; put(tube(P, [.034, .030, .030, .032, .020], 8), name, var, m=m)
thing('rug'); E = r0[-1]; d = np.array([*(tn[-1] * .75 + nr[-1] * .55), 0])
for l in LOOKS: roll(l); r_ = np.random.default_rng(3); strands('rug', l, 'fringe', [((*E, z), d) for z in np.linspace(.10, RH - .10, 23)])

# ---- lying on a floor: its near end is Mandy's
thing('flat'); nx, ny = 44, 96; gx, gy = np.meshgrid(np.linspace(-RH / 2, RH / 2, nx), np.linspace(-L_ / 2, L_ / 2, ny)); hz = .085 + .030 * np.sin(gy * 2.3 + .6 * np.sin(gx * 1.3)) * np.clip((L_ / 2 - np.abs(gy)) / 1., 0, 1) + .016 * np.sin(gx * 3.1 + gy * .9)
def flat(look, night):
    V = np.r_[np.c_[gx.ravel(), gy.ravel(), hz.ravel()], np.c_[gx.ravel() * 1.004, gy.ravel() * 1.002, hz.ravel() * 0 + .004]]; n = nx * ny; i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)).ravel(); Q = np.c_[i, i + 1, i + nx + 1, i + nx].tolist(); M = [0] * len(Q)
    b = [*range(nx), *(k * nx + nx - 1 for k in range(1, ny)), *(n - 1 - k for k in range(1, nx)), *(k * nx for k in range(ny - 2, 0, -1))]; Q += [(b[k] + n, b[(k + 1) % len(b)] + n, b[(k + 1) % len(b)], b[k]) for k in range(len(b))]; M += [1] * len(b); U = np.tile(np.c_[(gx.ravel() + RH / 2) / RH, (gy.ravel() + L_ / 2) / L_], (2, 1)); e = '-n' if night else ''; put(mesh(V, Q, U, M), 'flat', look + e, [f'flat-{look}{e}', 'fringe' + e])
    global r_; r_ = np.random.default_rng(3); strands('flat', look + e, 'fringe' + e, [((x, s * L_ / 2, .07), (r_.normal(0, .10), s * 1.25, .12)) for s in (1, -1) for x in np.linspace(-RH / 2 + .06, RH / 2 - .06, 27)])
for l in ('sleep', 'fear', 'up'): flat(l, 0); flat(l, 1)

# ---- his lawyer: the mat that goes round the foot of something in a bathroom. He stands on what is left of him
thing('mat'); W, H, N_, NH, RR = 2.35, 2.62, .82, .92, .52; O = []; c_ = lambda cx, cy, r, a0, a1, n=14: [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(a0, a1, n)]; P = math.pi; O += c_(W / 2 - .22, .22, .22, -P / 2, 0) + c_(W / 2 - RR, H - RR, RR, 0, P / 2) + c_(-W / 2 + RR, H - RR, RR, P / 2, P) + c_(-W / 2 + .22, .22, .22, P, 1.5 * P) + c_(-N_ / 2 - .16, .16, .16, 1.5 * P, 2 * P, 8) + c_(0, NH - N_ / 2, N_ / 2, P, 0, 20) + c_(N_ / 2 + .16, .16, .16, P, 1.5 * P, 8)
base = plate(O, .46, .16, (0, 0, 0), 5); bpy.context.view_layer.update(); base.data.transform(base.matrix_world); base.matrix_world = Matrix(); q = base.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = .034; q = base.modifiers.new('s', 'SMOOTH'); q.iterations = 6
for s, k, d in ((.30, 3, .070), (.085, 2, .055)): tx = bpy.data.textures.new('c', 'CLOUDS'); tx.noise_scale = s; tx.noise_depth = k; q = base.modifiers.new('d', 'DISPLACE'); q.texture = tx; q.strength = d; q.mid_level = .5
bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(base.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(base); k_ = len(me.polygons); ce, no = np.zeros(k_ * 3), np.zeros(k_ * 3); me.polygons.foreach_get('center', ce); me.polygons.foreach_get('normal', no)
if (ce.reshape(-1, 3)[:, 1] * no.reshape(-1, 3)[:, 1]).sum() < 0: me.flip_normals()                             # the new skin came inside out
for l in ('open', 'shut', 'left', 'fear'): o = bpy.data.objects.new('mat', me.copy()); bl.col.objects.link(o); front(o, 'fluff', 'mat-' + l, (-1.3, -.1, 1.3, 2.7), .02); put(o, 'mat', l); bl.bowtie('mat', l, Matrix.Translation((0, -.30, 1.02)) @ Matrix.Rotation(.10, 4, 'X') @ Matrix.Scale(1.15, 4))
bl.case()
# ---- what falls out of him. The sock stands on its own foot
thing('sock'); S_ = np.array([(.78, .0, .20), (.55, .0, .20), (.25, .0, .215), (-.02, .0, .26), (-.14, .0, .42), (-.13, .01, .66), (-.10, .02, .88), (-.15, .03, 1.08), (-.07, .0, 1.27)]); t = np.linspace(0, 8, 90); i = np.minimum(t.astype(int), 7); g = (t - i)[:, None]; a = lambda j: S_[np.clip(i + j, 0, 8)]; C = .5 * (2 * a(0) + (a(1) - a(-1)) * g + (2 * a(-1) - 5 * a(0) + 4 * a(1) - a(2)) * g ** 2 + (3 * a(0) - a(-1) - 3 * a(1) + a(2)) * g ** 3)
rw = np.interp(t, [0, .25, .6, 1.5, 3, 4, 5.2, 6.2, 7.2, 8], [.02, .13, .19, .205, .245, .235, .225, .25, .225, .25]); tg = np.gradient(C, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); n = 40; V, U = [], []
for k in range(90): y = np.array([0, 1., 0]); u = np.cross(y, tg[k]); u /= np.linalg.norm(u); V += [C[k] + rw[k] * (1 + .035 * math.sin(t[k] * 9 + math.cos(w) * 2) * (t[k] > 4)) * (math.cos(w) * u + .92 * math.sin(w) * y) for w in np.linspace(0, math.tau, n, endpoint=False)]; U += [(j / n, t[k] / 8) for j in range(n)]
V = np.array(V); V[:, 2] = np.maximum(V[:, 2], .012); put(mesh(V, [(k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j)[::-1] for k in range(89) for j in range(n)], U), 'sock', m='sock'); o = tube([C[-9], C[-6], C[-3], C[-1]], [.262, .272, .268, .262], 24); put(o, 'sock', m='rib'); o = ball(.20, C[-1] + np.array([.01, 0, .035]), (1, 1, .25), 24); put(o, 'sock', m='sole')
thing('button'); put(lathe([(0, .0), (.20, .0), (.23, .03), (.23, .06), (.20, .085), (.155, .06), (0, .06)], 48), 'button', m='button'); [put(ball(.028, (x, y, .062), (1, 1, .25), 14), 'button', m='sole') for x in (-.055, .055) for y in (-.055, .055)]
# ---- her boots, seen from above: toes to you
thing('boots')
for s in (1, -1):
    B = [(-1.28, .02, .02, .20), (-1.20, .24, .17, .20), (-1.0, .36, .27, .20), (-.65, .425, .36, .22), (-.25, .40, .46, .24), (.15, .36, .62, .26), (.55, .345, .78, .26), (.85, .33, .80, .26), (1.02, .22, .70, .26), (1.07, .02, .4, .26)]; n = 32; V = []
    for y, w, h, b in B: V += [(w * np.sign(math.cos(a)) * abs(math.cos(a)) ** .8, y, b + max(0., math.sin(a)) ** .85 * h - .03 * max(0., -math.sin(a))) for a in np.linspace(0, math.tau, n, endpoint=False)]
    o = mesh(V, [(k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j) for k in range(len(B) - 1) for j in range(n)]); q = lathe([(0, .5), (.36, .5), (.345, 1.0), (.36, 1.6), (.40, 2.3), (.0, 2.3)], 40, (0, .55, 0)); bpy.context.view_layer.update(); q.data.transform(q.matrix_world); q.matrix_world = Matrix(); bm = o; bm.data.update(); [x.select_set(False) for x in bl.sc.objects]; q.select_set(True); bm.select_set(True); bpy.context.view_layer.objects.active = bm; bpy.ops.object.join(); q = bm.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = .035; q = bm.modifiers.new('s', 'SMOOTH'); q.iterations = 14; q = bm.modifiers.new('u', 'SUBSURF'); q.levels = q.render_levels = 1
    M = Matrix.Translation((s * .56, 0, 0)) @ Matrix.Rotation(s * .12, 4, 'Z'); yy = np.array([b[0] for b in B]); wy = np.array([b[1] for b in B]); a_ = np.linspace(0, math.pi, 40); y_ = (yy[0] + yy[-1]) / 2 - np.cos(a_) * (yy[-1] - yy[0]) / 2; w_ = np.where(y_ < -.66, .425 * np.sqrt(np.clip(1 - ((y_ + .66) / .62) ** 2, 0, 1)), np.interp(y_, yy, wy)); so = [(w * 1.07, y) for w, y in zip(w_, y_)] + [(-w * 1.07, y) for w, y in zip(w_[::-1], y_[::-1])][1:-1]; o = plate(so, .10, .03, (0, 0, .07), 3, flat=True); o.matrix_world = M @ o.matrix_world; put(o, 'boots', m='sole', wn=True)
    for y, w in ((-1.06, .44), (-.90, .58), (-.74, .68), (-.58, .70), (-.42, .70), (-.26, .68), (-.10, .62)): o = box(w, .055, .03, .01, (0, 0, 0)); o.matrix_world = M @ Matrix.Translation((0, y, .012)); put(o, 'boots', m='tread', wn=True)
    o = box(.60, .22, .62, .05, (0, .74, .10)); o.matrix_world = M @ Matrix.Translation((0, .74, .10)); put(o, 'boots', m='sole', wn=True); bm.matrix_world = M; put(bm, 'boots', m='boot'); [put(o, 'boots', m='brass') for o in [ring(.045, .016, (M @ Vector((x * .11, -.42 + k * .16, .74 + k * .10))), (1.1, 0, 0), 16) for k in range(4) for x in (1, -1)]]
    for k in range(3): a, b = (M @ Vector((x, -.42 + (k + j) * .16, .775 + (k + j) * .10)) for x, j in ((-.11, 0), (.11, 1))); put(tube([a, (a + b) / 2 + Vector((0, 0, .03)), b], .022, 8), 'boots', m='cloth')
    q = lathe([(.46, 1.25), (.52, 1.3), (.56, 2.2), (.60, 4.), (.64, 7.), (.76, 11.), (.95, 16.), (1.05, 24.)], 36); q.matrix_world = M @ Matrix.Translation((0, .58, 0)); put(q, 'boots', m='cloth')
bl.SKIP = ('flat',)
if __name__ == '__main__': bl.main()
