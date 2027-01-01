"""THE RUG: the pictures of the good cop, the black cards (../good-cop/eps/day.py), and the floor under both of them: one rug, the night on its far end and the morning on the near one. The pictures of the bad cop come finished from cop.js."""
import sys; sys.path.insert(0, __file__.rsplit('/', 2)[0] + '/good-cop/eps'); import act, plan, day as D, cv2; from day import C, W, H, ss, np, BB, f32
CARDS = dict(c1=(6.5, 9.), c2=(17.5, 19.), fl1=(25., 26.5), fl2=(28., 28.5), c3=(32., 33.5), end=(35.5, 38.)); DUR, HER, SPAN, CUTS, shot = D.setup(act, CARDS); VIEW = dict(u1=(0., 1.), u2=(1.2, 1.), u3=(-1.2, 1.05), u4=(.4, 1.)); w_ = D.WHITE


def smear(a, L): L = int(round(L)); return a if L < 3 else cv2.blur(a, (1, L), borderType=cv2.BORDER_CONSTANT)
def half(key, top=False):
    """a picture of the floor: it holds only its own half"""
    n = D.AT.get(key); c = D.OpenEXR.File(f'{D.TAB}/{n}.exr').channels(); a = (c['RGBA'].pixels if 'RGBA' in c else np.dstack([c[k].pixels for k in 'RGBA'])).astype(f32).clip(0, 30); a = cv2.resize(a, (W, round(a.shape[0] * W / a.shape[1])), interpolation=cv2.INTER_CUBIC).clip(0, 30); a[..., 3:] = a[..., 3:].clip(0, 1); o = np.zeros((H, W, 4), f32); h = min(H, a.shape[0])
    if top: o[:h] = a[:h]
    else: o[H - h:] = a[-h:]
    return o
_e = {}
def floor(st, n, t):
    u = t - plan.YANK; E = {}
    for w, e, top in (('day', 'f', 0), ('night', 'n', 1)):
        if t < plan.YANK - .001: E[w] = half(f'{e}{n}', top)[..., :3]; continue
        if w not in _e: _e[w] = half('e' + w, top)
        v = _e[w][..., :3]; up = max(.0, u + 1 / 60)
        if f'{e}{n}' in D.AT: v = D.over(v, smear(half(f'{e}{n}', top), 700 * up))
        if w == 'night': v = D.over(v, smear(half(f'b{n}', 1), 150 * max(0, up - .05)))
        E[w] = v
    y, x = np.mgrid[0:H, 0:W].astype(f32); vg = lambda k: 1 - k * np.clip(((x / W - .5) / .75) ** 2 + ((y / H - .5) / .8) ** 2, 0, 1)[..., None]; d = E['day'] * 1.04; lo = C.K.srgb(np.clip(C.K.curve(d * vg(.16), 1.05), 0, 1)); m = E['night'] * 2.1; m = m + BB(np.maximum(m - .35, 0), 16) * .5; hi = C.K.srgb(np.clip(C.K.curve(m * vg(.55) * f32([1.06, .98, .86]), 1.2), 0, 1)); g = np.random.default_rng(n).standard_normal((H, W, 1)).astype(f32); hi = np.clip(hi + g * .020 * (1 - hi) + f32([.014, .010, .009]), 0, 1); lo = np.clip(lo + g * .006, 0, 1)
    sh = 0. if u < 0 else 9 * np.exp(-u * 9) * np.sin(u * 60); o = np.where(y[..., None] < H / 2, hi, lo); o = np.roll(o, int(sh), 1); k = H // 2; o[k - 4:k + 4] = f32([.035, .035, .045]); return o.astype(f32)


def picture(st, t):
    k = shot(t); n = int(round(t * 30))
    if k == 'noir': return np.zeros((H, W, 3), np.float32)
    if k == 'c1': return C.card([(6.5, 'he says he was lying.', 880, w_, 86), (8., 'on the floor.', 990, w_, 86)], t)
    if k == 'c2': return C.card([(17.5, 'he wants his lawyer.', 940, w_, 86)], t)
    if k == 'c3': return C.card([(32., 'this is called', 880, w_, 86), (32.5, 'a rug pull.', 990, w_, 86)], t)
    if k == 'end': return C.card([(35.5, 'always check', 880, w_, 86), (36.5, "what's under you.", 990, w_, 86)], t)
    if k in ('fl1', 'fl2'): return floor(st, n, t)
    a, b = SPAN[k]; u = (t - a) / (b - a); z = 1 + .035 * u; yaw, q = VIEW[k]; s = D.room(yaw, -3.9, 1.14 * z * q); v = C.her(st, t, s, D.ROOM); v = D.stand(v, D.drawn(n), z); v = C.film(st, v, t, day=True)
    if k == 'u1': v = D.name(st, v, t, .30, 2.45)
    return C.words(st, v, t, CUTS)
