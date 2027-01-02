"""YOU DIDN'T SEE THAT: what is seen at the second t. Her face and her room: the engine of her series (common.py); the desk: film.js, already drawn (WORK/ins).
    python common.py THIS_FOLDER WORK still OUT.jpg t t …          python common.py THIS_FOLDER WORK part i n          python scene.py eyes WORK (first: where her irises are)"""
import json, os, sys, numpy as np, cv2
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); f32 = np.float32; C = sys.modules.get('common') or sys.modules.get('__main__'); import act
DUR = act.DUR; HER = {k: v for k, v in act.SHOTS.items()}; KEYS = [1.0, 1.5, 6.0, 6.25, 6.5, 6.75, 7.0]
CUT = dict(a=0., b=2.5, c=5.5, d=8.5, e=616 / 60, h=766 / 60, f=796 / 60, g=16.5, n=1126 / 60); CUTS = sorted([*CUT.values(), DUR]); shot = lambda t: max((k for k in CUT if CUT[k] <= t + 1e-6), key=lambda k: CUT[k]); INS = 'aceghn'
def ss(t, a, b): k = np.clip((t - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)


def light(t, k):
    """the screen under her face, the letters behind her, a little violet on one side. It blinks a little at every key she strikes"""
    q = 1 + .07 * sum(np.exp(-(t - x) * 11) for x in KEYS if t >= x) + .012 * np.sin(t * 31) * np.sin(t * 7.3); return dict(key=('adc0ff', k * q, (.08, .86, .50)), l=('4a66ff', 1.6), r=('a05cff', 1.3), amb=('1c2a70', .15), ev=1.)


# ---- the sign in her eyes
def eyes(WK):
    """where her two irises are in every picture of the shot d → WORK/eyes.json"""
    tr = json.load(open(f'{WK}/track.b07.json')); o = {}; a, n = act.first('d'), act.count('d')
    for f in range(a + a % 2, a + n, 2):
        p = f'{WK}/f/{f:04d}.png'
        if not os.path.exists(p): continue
        q = tr[str(f)]; s = q['s']; im = cv2.imread(p, -1); L = cv2.GaussianBlur(cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2GRAY).astype(f32), (0, 0), 1.2 * s); R = 18.5 * s; m = int(R * 1.5); yy, xx = np.mgrid[-m:m + 1, -m:m + 1]; d = np.hypot(xx, yy); T = np.where(d < R, -1., 0.) + 0.; w = np.where(d < R, 1. / (d < R).sum(), np.where(d < R * 1.35, -1. / ((d >= R) & (d < R * 1.35)).sum(), 0)).astype(f32); w *= 1.; r = []
        for ex, ey in ((601, 524), (812, 518)):
            x, y = q['face'][0] + (ex - 703) * s, q['face'][1] + (ey - 560) * s; h = int(26 * s); x0, y0 = int(x) - h - m, int(y) - h - m; c = L[y0:y0 + 2 * (h + m) + 1, x0:x0 + 2 * (h + m) + 1]; z = cv2.filter2D(c, -1, -w)[m:-m, m:-m]; _, _, _, (i, j) = cv2.minMaxLoc(z); r += [x0 + m + i, y0 + m + j]
        o[f] = [*r, R]
    F = np.array(sorted(o)); A = np.array([o[f] for f in F], float); u = (F - F[0]) / (F[-1] - F[0]); B_ = np.zeros_like(A)                                            # once her eyes are open after the blink they only follow the camera: a smooth curve through what was found
    for j in range(5):
        g = F / 60 > 8.86
        for _ in range(4): c = np.polyfit(u[g], A[g, j], 3); e = np.abs(np.polyval(c, u) - A[:, j]); g = (F / 60 > 8.86) & (e < max(2.5, 2.5 * np.median(e[F / 60 > 8.86])))
        B_[:, j] = np.polyval(c, u); print('ends at', round(B_[-1, j], 1), 'off by', round(float(np.median(e[F / 60 > 8.86])), 2), 'px, kept', int(g.sum()))
    json.dump({str(f): [round(float(x), 2) for x in a] for f, a in zip(F, B_)}, open(f'{WK}/eyes.json', 'w'))


def mirror(st, t, s):
    """the three bars on the wet of her eyes: round like the eye, cut where the lids are"""
    if not hasattr(st, 'eyes'): st.eyes = json.load(open(C.WK + '/eyes.json')); a = cv2.imread(D + '/sign.png', -1)[..., [2, 1, 0, 3]].astype(f32) / 255; st.sg = np.dstack([C.K.lin(a[..., :3]) * a[..., 3:], a[..., 3]])
    n = int(round(t * 60)); e = st.eyes.get(str(n)); k = ss(t, 8.92, 9.28) * (1 + .10 * np.sin(t * 41) * np.sin(t * 13))
    if not e or k <= 0: return s
    h = C.K.her(f'{C.WK}/f/{n:04d}.png'); L = C.lum(h[..., :3]); R = e[4]; s = s.copy(); H_, W_ = st.sg.shape[:2]; g = ss(t, 8.7, 10.3)
    for x, y in (e[:2], e[2:4]):
        x0, y0, m = int(x - R * 1.4), int(y - R * 1.4), int(R * 2.8); X, Y = np.meshgrid(np.arange(m) + x0 - x, np.arange(m) + y0 - y); u, v = X / R, (Y / R) - .10; r2 = u * u + v * v; z = 1 + .20 * r2; w = .66 + .10 * g; mx = ((u * z / w) * .5 + .5) * W_; my = ((v * z / w) * .5 * W_ / H_ + .5) * H_; im = cv2.remap(st.sg, mx.astype(f32), my.astype(f32), cv2.INTER_AREA if 0 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); im = cv2.GaussianBlur(im, (0, 0), max(.8, R * .018))
        q = L[y0:y0 + m, x0:x0 + m]; q = cv2.morphologyEx(q, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(R * .62) | 1,) * 2)); lid = cv2.GaussianBlur(np.clip((.40 - cv2.GaussianBlur(q, (0, 0), R * .06)) / .10, 0, 1), (0, 0), R * .03) * np.clip((1.02 - np.sqrt(X * X + Y * Y) / R) / .08, 0, 1); r = s[y0:y0 + m, x0:x0 + m]; r *= 1 - (.55 * k * im[..., 3] * lid)[..., None]; r += im[..., :3] * (2.3 * k * lid)[..., None]; r += (np.exp(-r2 * 2.2) * lid * .10 * k)[..., None] * f32([.10, .55, .45])
    return s


# ---- the desk, in the same film as her: its grain, its dark (and the dot of Ink as violet as it is: the glass was so bright that it had turned pink)
def desk(st, t):
    n = int(round(t * 60)); v = cv2.imread(f'{C.WK}/ins/{n:04d}.png')
    if v is None: raise SystemExit(f'the desk is not drawn: {n}')
    v = cv2.resize(v, (C.W, C.H), interpolation=cv2.INTER_CUBIC)[..., ::-1].astype(f32) / 255; r, g, b = [v[..., i] for i in range(3)]; m = ss(b - g, .16, .30) * ss(r - g, .08, .18) * ss(g, .30, .42); v = v * (1 - m[..., None] * f32([.44, .50, .02])); L = C.lum(v)[..., None]; v = v + (1 - L) ** 3 * f32([.002, .005, .024]) * min(1., ss(t, .1, .6)) + C.K.grain((C.H, C.W), n) * .015 * (.45 + 1.1 * np.sqrt(np.clip(L * (1 - L), 0, 1))); z = ss(t, 18.4, 18.74)
    if z > 0: v = v * (1 - z * (1 - np.exp(-((st.x - 540) / 90) ** 4 - ((st.y - 1196) / 42) ** 4)))[..., None]                     # at the end only the light in the gap is left: it is the cursor of name()
    return np.clip(v, 0, 1)


def grad(h, w): x = np.linspace(0, 1, w)[None, :, None]; return np.repeat(f32([0, 1, .64]) * (1 - x) + f32([.86, .12, 1]) * x, h, 0).astype(f32)


def name(t):
    """the light that was left in the gap of the lid is the cursor after which the name is written"""
    a = CUT['n']; im = np.zeros((C.H, C.W, 3), f32); F = C.font('bc300', 150); ls = 46; s = 'NEXORA'; w = [F.getlength(c) + ls for c in s]; tot = sum(w) + 50; x0 = (C.W - tot) / 2; n = int(np.clip((t - 19.0) / (.5 / 6) + 1e-6, 0, 6)); u = ss(t, a, a + .22); X = x0 + sum(w[:n]); mo = C.Image.new('L', (C.W, C.H)); d = C.ImageDraw.Draw(mo); x = x0
    for i in range(n): d.text((x, 960), s[i], font=F, fill=255, anchor='lm'); x += w[i]
    m = np.asarray(mo).astype(f32)[..., None] / 255; im += m * f32([.95, .96, 1.]); cw, ch = 104 + (48 - 104) * u, 10 + (104 - 10) * u; cx, cy = (540 - cw / 2) * (1 - u) + X * u, 1196 * (1 - u) + 960 * u; on = t < 19.62 or (t % .5) < .25
    if on: y0, y1, q0, q1 = int(round(cy - ch / 2)), int(round(cy + ch / 2)), int(round(cx)), int(round(cx + cw)); g = np.zeros_like(im); g[y0:y1, q0:q1] = grad(max(1, y1 - y0), q1 - q0); im = im + g + .55 * C.BB(g, 26) + .5 * C.BB(g, 60)
    im = im + .10 * C.BB(m * f32([.5, .6, 1.]), 30); im *= 1 - ss(t, 20.2, 20.44); return np.clip(im + C.K.grain((C.H, C.W), int(t * 60)) * .006, 0, 1)


def say(st, v, t):
    """what she says, word by word: white, with no box (it is dark and quiet here)"""
    for P in st.words:
        a = P[0][1] - .05; z = min([P[-1][2] + .55] + [c for c in CUTS if c > P[-1][2] + .02])
        if not a <= t < z: continue
        full = ' '.join(w[0] for w in P); sz = 84; F = C.font('bc600', sz)
        while F.getlength(full) > C.W - 130: sz -= 2; F = C.font('bc600', sz)
        L = [P] if F.getlength(full) <= C.W - 130 else [P]; x = (C.W - F.getlength(full)) / 2; m = C.Image.new('L', (C.W, 190)); d = C.ImageDraw.Draw(m)
        for w, p, q in P: d.text((x, 95), w, font=F, fill=int(255 * ss(t, p - .05, p + .06)), anchor='lm'); x += F.getlength(w + ' ')
        m = np.asarray(m).astype(f32)[..., None] / 255 * (1 - ss(t, z - .12, z) * (z not in CUTS)); v = v.copy(); y = 1480 if shot(t) != 'c' else 1262; r = v[y:y + 190]; sh = C.BB(m, 16); sh = sh if sh.ndim == 3 else sh[..., None]; r *= 1 - .80 * np.clip(sh * 1.7, 0, 1); v[y:y + 190] = r * (1 - m) + m * f32([.97, .98, 1.])
    return v


def picture(st, t):
    k = shot(t)
    if k == 'n': return name(t)
    if k in INS: return say(st, desk(st, t), t)
    if k == 'b': s = C.room(st, t, 1.10 + .03 * (t - 2.5), lamp=.012); S = light(t, .86)
    elif k == 'd': s = C.room(st, t, 2.1, lamp=.005); S = light(t, .80)
    else: s = C.room(st, t, 1.16 + .02 * (t - 13.3), lamp=.012); S = light(t, .92)
    o = C.her(st, t, s, S); o = mirror(st, t, o) if k == 'd' else o; d = np.hypot((st.x - 540) / 980, (st.y - 840) / 1250)[..., None]; o = o * (1 - .62 * np.clip(d - .38, 0, 1)) .astype(f32); return say(st, C.film(st, o, t), t)


if __name__ == '__main__': eyes(os.path.abspath(sys.argv[2]))
