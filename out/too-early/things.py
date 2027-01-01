"""The suspect of TOO EARLY: a toaster that answers before it is asked, its toast, the butter, and the lawyer (../good-cop/eps/bl.py says how to use this).   TEXD: the folder of paint.py"""
import math, os, sys, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D + '/../good-cop/eps', D + '/../good-cop']
import bl; from bl import mat, thing, put, front, plate, rrect, box, ball, ring, tube, lathe; import paint; import bpy; from mathutils import Matrix
X = os.environ['TEXD']; WHALE = os.environ['BLUE']; M4 = math.pi / 2
mat('chrome', (.86, .88, .92), rough=.07, coat=0, metal=1.); mat('enamel', (.012, .055, .96), rough=.16); mat('dark', (.018, .026, .11), rough=.34, coat=.35); mat('hole', (.004, .004, .008), rough=.9, coat=0, spec=.1); mat('hot', (1., .16, .02), rough=.9, coat=0, glow=2.2); mat('crust', (.46, .20, .060), rough=.80, coat=0, bump=.5, bs=14); mat('crumb', (.90, .66, .34), rough=.95, coat=0, bump=.9, bs=9)
for l in ('up', 'left', 'shut', 'smug', 'fear', 'down'): mat('face-' + l, tex=f'{X}/face-{l}.png', rough=.16)
for k in paint.WORDS: mat('toast-' + k, tex=f'{X}/toast-{k}.png', rough=.82, coat=0, bump=.35, bs=26)
mat('whale', tex=WHALE); mat('blue', (.010, .048, .95)); mat('clear', (.80, .86, 1.), rough=.22, tr=.25); mat('white', (.90, .92, .97), rough=.13, coat=.5); mat('red', (.70, .012, .020), rough=.55, coat=.1); mat('leather', (.20, .085, .035), rough=.38, coat=.3); mat('brass', (.90, .62, .22), rough=.22, coat=0, metal=1); mat('butter', (1., .76, .22), rough=.36, coat=.25, sss=.35)

# ---- the toaster: its foot on the table at the origin, its face to you
W, H, DP, B0 = 4.05, 2.62, 1.96, .26; thing('toaster')
for l in ('up', 'left', 'shut', 'smug', 'fear', 'down'):
    V = lambda o, m, **k: put(o, 'toaster', l, m, **k)
    V(plate(rrect(W, H - B0, (.96, .34)), DP, .30, (0, 0, B0), 8), 'chrome', wn=True)
    o = plate(rrect(paint.FW, paint.FH, (.72, .16)), .16, .05, (0, -DP / 2 + .0, B0 + .10), 5); bpy.context.view_layer.update(); o.data.transform(o.matrix_world); o.matrix_world = Matrix(); front(o, 'enamel', 'face-' + l, (-paint.FW / 2, B0 + .10, paint.FW / 2, B0 + .10 + paint.FH)); V(o, None, wn=True)
    V(box(W - .16, .20, DP - .10, .07, (0, 0, .20)), 'dark', wn=True); [V(ball(.13, (x, y, .09), (1, 1, .75), 24), 'dark') for x in (-1.5, 1.5) for y in (-.62, .62)]
    for y in (-.40, .40): V(box(2.92, .09, .60, .04, (0, y, H - .01)), 'chrome', wn=True); V(box(2.70, .02, .42, .008, (0, y, H + .035)), 'hole', wn=True)
    V(box(.03, 1.42, .17, .012, (W / 2 - .005, 0, 1.28)), 'hole', wn=True)                                                       # the way of the lever
thing('lever'); put(box(.30, .09, .10, .03, (W / 2 + .10, 0, 1.92)), 'lever', m='chrome', wn=True); put(box(.24, .26, .50, .09, (W / 2 + .33, 0, 1.92)), 'lever', m='enamel', wn=True)
# ---- the bread: what is written on it was burnt there before anybody asked
S = paint.slice_(); BX = (paint.TX[0], paint.TZ[0], paint.TX[1], paint.TZ[1]); thing('toast')
def loaf(P, name, var, m):
    o = plate(P, .34, .07, (0, 0, 0), 4); bpy.context.view_layer.update(); o.data.transform(o.matrix_world); o.matrix_world = Matrix(); front(o, 'crust', m, BX); return put(o, name, var, None, wn=True)
for k in paint.WORDS: loaf(S, 'toast', k, 'toast-' + k)
# the bite: four teeth went through the upper right corner
def bitten(P, C):
    Q = []; ins = lambda p: any((p[0] - x) ** 2 + (p[1] - z) ** 2 < r * r for x, z, r in C); n = len(P); i0 = next(i for i in range(n) if not ins(P[i]) and ins(P[(i + 1) % n])); i1 = next(i for i in range(i0 + 1, i0 + n) if not ins(P[i % n]))
    a, b = P[i0], P[i1 % n]; c = np.mean([(x, z) for x, z, _ in C], 0); E = []                                                    # from a to b along the edge of the circles, seen from the corner
    far = np.array([1.5, 2.7]); t0, t1 = (math.atan2(*(p - far)[::-1]) for p in (a, b)); t0, t1 = (t + 2 * math.pi if t < 0 else t for t in (t0, t1))
    for t in np.linspace(t0, t1, 90)[1:-1]:
        d = np.array([math.cos(t), math.sin(t)]); best = 0
        for x, z, r in C: q = np.array([x, z]) - far; p = q @ d; h = r * r - (q @ q - p * p); best = max(best, p + math.sqrt(h)) if h > 0 else best
        E.append(far + d * best)
    return np.array([P[i % n] for i in range(i1, i0 + n + 1)] + E)
CUT = [(1.02, 1.28, .36), (.62, 1.50, .38), (.34, 1.90, .38), (.22, 2.36, .34), (1.3, 1.5, .5), (.95, 2.0, .62), (.7, 2.5, .5)]; PB = bitten(S[::-1], CUT); o = loaf(PB, 'toast', 'bit', 'toast-me'); me = o.data; me.materials.append(bl.MATS['crumb'])
for p in me.polygons:
    c = p.center
    if p.material_index == 0 and any(abs(math.hypot(c.x - x, c.z - z) - r) < .09 for x, z, r in CUT[:4]) and abs(c.x) < 1.2 and c.z < 2.3: p.material_index = 2
# ---- crumbs, butter, the lawyer
r = np.random.default_rng(5); [thing(f'bits{i}') for i in range(6)]
for i in range(6):
    o = ball(.05 * r.uniform(.7, 1.5), (0, 0, 0), (1, r.uniform(.6, 1), r.uniform(.5, .9)), 10); [setattr(v, 'co', v.co * r.uniform(.8, 1.2)) for v in o.data.vertices]; put(o, f'bits{i}', str(i), 'crust' if i % 3 else 'crumb')
thing('crumbs')
for i in range(34): a, q = r.uniform(0, 6.28), r.uniform(.2, 1.); s = .045 * r.uniform(.5, 1.7); o = ball(s, (-2.1 + 1.5 * q * math.cos(a), -2.0 + .8 * q * math.sin(a), s * .6), (1, r.uniform(.6, 1), .7), 8); put(o, 'crumbs', '', 'crust' if i % 3 else 'crumb')
thing('butter'); P_ = [(0, .03), (.80, .03), (.98, .07), (1.12, .15), (1.15, .19), (1.12, .205), (.98, .13), (.80, .09), (0, .09)]; o = lathe(P_, 96); o.scale = (1., .66, 1); put(o, 'butter', m='white'); o = ring(1.135, .022, (0, 0, .198), n=96); o.scale = (1., .66, 1); put(o, 'butter', m='blue')
put(box(1.20, .50, .52, .07, (-.08, 0, .34)), 'butter', m='butter', wn=True); o = box(.10, .46, .50, .035, (.70, -.03, .27)); o.rotation_euler = (0, 1.05, .1); o.location = (.74, -.03, .22); put(o, 'butter', m='butter', wn=True)
bl.lawyer(); bl.case()
if __name__ == '__main__': bl.main()
