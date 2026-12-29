"""DOES ANYBODY ELSE HEAR JAZZ? picture by picture. Three places, and nothing but dead cuts between them: her room (white, blue, pills for the words), the MANDY FILES (gold, blinds, a gate that is never quite still, words without a box), and a black card with small white words.
   python stage.py WORK still OUT.jpg t t …          python stage.py WORK part i n          The lamps, the names and the film look are ../mandy-room/stage.py"""
import importlib.util, json, os, sys, cv2, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); WK = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else '.'
_s = importlib.util.spec_from_file_location('room_stage', D + '/../mandy-room/stage.py'); R = importlib.util.module_from_spec(_s); _s.loader.exec_module(R); from PIL import Image, ImageDraw
K, W, H, FPS, N, f32, B, BB, lum, hx, ss, out, lerp, k01, pop, font = (getattr(R, n) for n in 'K W H FPS N f32 B BB lum hx ss out lerp k01 pop font'.split())
SHOT = dict(ra=(0., 1.5), fa=(1.5, 3.), rb=(3., 5.5), fb=(5.5, 7.), rc=(7., 9.), c1=(9., 11.5), rd=(11.5, 14.), fc=(14., 15.), re=(15., 16.5), sax=(16.5, 18.), rf=(18., 19.), end=(19., 20.)); FLIP = (15.78, 15.94, 16.09)
R.CUT = {k: a for k, (a, _) in SHOT.items()}; shot = lambda t: next(k for k, (a, z) in SHOT.items() if a - 1e-6 <= t < z - 1e-6)
gold = lambda t, k: k in ('fa', 'fb', 'fc') or (k == 're' and (FLIP[0] <= t < FLIP[1] or t >= FLIP[2]))
DAY = dict(R.S_['day'], key=('fffaf2', 1.06, (-.62, -.50, .66))); FILES = R.S_['files']


class Set(R.Set):
    def __init__(s):
        super().__init__(); s.words = json.load(open(D + '/words.json')); up = lambda p: cv2.resize(K.plate(p), (1188, 2112), interpolation=cv2.INTER_CUBIC).clip(0, 40); s.sax = {k: up(f'{WK}/sax/{k}.exr') for k in ('bell', 'keys', 'whole') if os.path.exists(f'{WK}/sax/{k}.exr')}
        p = f'{WK}/sax/room.png'
        if os.path.exists(p): a = cv2.cvtColor(cv2.imread(p, cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(f32) / 65535; s.spr['sax'] = np.dstack([K.lin(a[..., :3]) * a[..., 3:], a[..., 3]])
        s.y1 = s.y / H


def room(st, t, k, q):
    """the white room, nearer than before and more out of focus: the sign over her head"""
    z = {'ra': 1.10, 'rb': 1.15, 'rc': 1.17, 'rd': 1.18 + .10 * k01(t, 11.5, 14.), 're': 1.22, 'rf': 1.08}[k]; dx = (q['face'][0] - 540) * -.05 * (k != 'rf') + 5 * np.sin(t * .7) + (26 if k == 'rf' else 0); dy = (960 - 252) * (1 - 1 / z) * -1 + (0 if z < 1.2 else 8)
    s = st.view(st.day, dx, dy, z) + st.view(st.sign, dx, dy, z) * 1.5; m = np.clip(st.view(st.neon, dx, dy, z)[..., None] * 1.5, 0, 1); far = (st.y1[..., None] > .22); s = np.where(far, B(s, 5.5), B(s, 1.2)); s = s * (1 - m) + m * hx('1230ff') * 1.25; return s


def files(st, t, k):
    """gold, a ring of light, the lamp of the street through the blinds"""
    z = dict(fa=1.0 + .012 * (t - 1.5), fb=1.22, fc=1.75, re=1.22)[k]; oy = dict(fa=-28, fb=0, fc=18, re=0)[k]; dy = -oy + (800 - 960) * (1 - 1 / z) * -1 * -1; key, rg = st.view(st.key, 0, dy, z), st.view(st.ring, 0, dy, z); s = key * hx('1c1007') * .42 + rg * hx('ffc184') * .34
    a = np.radians(-9); v = (st.y * np.cos(a) + st.x * np.sin(a)) / z; b = np.clip(np.sin(v / 34 + 1.1 + .10 * np.sin(t * .8)) * 2.4 + .3, 0, 1); el = np.clip(1.25 - np.hypot((st.x - 560) / 640, (st.y - 660) / 720), 0, 1); s = s + key * (hx('ffa84e') * .30) * (B(b, 5 * z) * el * el)[..., None]
    return R.name(st, s, 'MANDY FILES', t, 1.46, 3.05, hx('ffc878') * 1.5) if k == 'fa' else s


def words(st, v, t, au):
    """in the room: the pill of the series. In the files: no box, gold, only the words already said"""
    A = [p[0][1] - .12 for p in st.words]; Z = [a for a, _ in SHOT.values()]; i = next((i for i, p in enumerate(st.words) if A[i] <= t < min(p[-1][2] + .60, next((z for z in Z if z > p[-1][2] - .02), 99), *(A[i + 1:i + 2] or [99]))), None)
    if i is None: return v
    if not au: return R.caption(st, v, t)
    P = [w for w in st.words[i] if t >= w[1] - .04]
    if not P: return v
    F = font('bc600', 76); T = ' '.join(w[0] for w in P); full = ' '.join(w[0] for w in st.words[i]); m = Image.new('L', (W, 170)); ImageDraw.Draw(m).text(((W - F.getlength(full)) / 2, 85), T, font=F, fill=255, anchor='lm'); m = np.asarray(m).astype(f32) / 255; v = v.copy(); y = 1562; r = v[y:y + 170]; sh = BB(m, 14)[..., None]; r *= 1 - .75 * np.clip(sh * 1.6, 0, 1); v[y:y + 170] = r * (1 - m[..., None]) + m[..., None] * f32([1., .84, .56]) + .10 * sh * f32([1., .6, .2]); return v


def card(L, t, n, sign=True):
    """black, small white letters, nothing else. L: (second, words, y, colour)"""
    im = Image.new('RGB', (W, H), (4, 4, 6)); d = ImageDraw.Draw(im)
    for a, s, y, c in L:
        if t >= a - 1e-6: d.text((W / 2, y), s, font=font('bc600', 82), fill=c, anchor='mm')
    if sign: d.ellipse([842, 1741, 856, 1755], fill=(70, 104, 255)); d.text((874, 1747), 'nexora', font=font('bc600', 46), fill=(225, 229, 240), anchor='lm')
    v = np.asarray(im).astype(f32) / 255; return np.clip(v + K.grain((H, W), n) * .008, 0, 1)


def film(st, o, t, n, day):
    """from light to picture"""
    hi = np.maximum(o - .75, 0); hi = hi / (1 + hi * .12); L = lum(o); o = o + .20 * B(hi, 7) + .16 * BB(hi, 26) + .10 * BB(hi, 80)
    if not day: hl = np.maximum(L - .62, 0); o += (B(hl, 10) + .5 * BB(hl, 26))[..., None] * hx('ff4a20') * .25
    v = K.srgb(K.curve(o * 1.12, 1.16)); d = np.hypot((st.x - W / 2) / (W * .80), (st.y - H * .44) / (H * .66)); v *= (1 - (.14 if day else .52) * np.clip(d - (.55 if day else .42), 0, 1) ** 1.5)[..., None]; L = lum(v)[..., None]; v = v + (1 - L) ** 3 * f32([.002, .005, .030]) * day + L ** 2 * f32([.012, .004, -.012]) * (not day)
    v += K.grain((H, W), n) * (.015 if day else .030) * (.45 + 1.1 * np.sqrt(np.clip(L * (1 - L), 0, 1))); return v + .35 * (v - B(v, 1.3))


def weave(v, t):
    """the gate of an old projector: it holds each picture for two of ours, and never in quite the same place"""
    i = int(t * 30); r = np.random.default_rng(i * 7 + 1); x, y = r.normal(0, 1.1), r.normal(0, 1.5); g = 1 + r.normal(0, .012); return cv2.warpAffine(v, f32([[1.006, 0, x - 3.2], [0, 1.006, y - 5.8]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * g


def picture(st, t):
    k = shot(t); n = int(round(t * FPS))
    if k == 'c1': return card([(9., "it's four people.", 900, (255, 255, 255)), (10., 'three of them are the dev.', 1012, (255, 255, 255))], t, n)
    if k == 'end': return card([(19., 'we also check tokens.', 900, (255, 255, 255)), (19.5, 'nexora', 1012, (92, 124, 255))], t, n, False)
    if k == 'sax':
        i = int((t - 16.5) / .5 + 1e-6); u = (t - 16.5) / .5 - i; p = ('bell', 'keys', 'whole')[min(i, 2)]; o = st.view(st.sax[p], (-14 + 20 * u, 10 - 18 * u, 50)[i], (0, 26 - 60 * u, 0)[i], (1.02 + .05 * u, 1.04, 1.0 + .06 * out(u, 0, 1))[i]) * (.62, .55, 1.0)[i]; v = film(st, o, t, n, False)
        if i == 2: v = weave(v, t); F = font('bc600', 82); m = Image.new('L', (W, 170)); ImageDraw.Draw(m).text((W / 2, 85), 'a saxophone.', font=F, fill=255, anchor='mm'); m = (np.asarray(m).astype(f32) / 255)[..., None]; v[1600:1770] = v[1600:1770] * (1 - m) + m; return np.clip(v, 0, 1)
        return np.clip(weave(v, t), 0, 1)
    au = gold(t, k); q = st.tr.get(str(n)) or {'face': [540, 780], 's': .75}; her = K.her(f'{WK}/f/{n:04d}.png'); S = FILES if au else DAY; s = files(st, t, k) if au else room(st, t, k, q); a, c = her[..., 3], her[..., :3]
    if k == 'rf': u = pop(t, 18.53, 3.2, .34); s = R.lay(s, st.spr['sax'], 712, 930 - 16 * u, 800, roll=-8 + 11 * u + 1.2 * np.sin(t * 9), soft=.6, gain=.66)
    sk = K.skin(c) * a; r = np.random.default_rng(5); pore = B(r.normal(0, 1, (H, W)).astype(f32), 1.1) * 2.6; p = K.light(c, a, S, 1., None); p *= (1 + .035 * pore * sk)[..., None]; p *= (1 + np.stack([sk * .05, sk * -.012, sk * .02], -1))
    if au: an = np.radians(-9); v = st.y * np.cos(an) + st.x * np.sin(an); bl = B(np.clip(np.sin(v / 40 + 2.3 + .10 * np.sin(t * .8)) * 2.4 + .3, 0, 1).astype(f32), 7); p *= (.62 + .58 * bl)[..., None]
    y0, y1 = q['face'][1] + 330 * q['s'] / .75, q['face'][1] + 1010 * q['s'] / .75; g = np.clip((st.y - y0) / (y1 - y0), 0, 1); g = g * g * (3 - 2 * g); p *= (1 - (.86 if au else .60) * g)[..., None]                # the light is for the face: it lets go of her on the way down
    s = s * S['ev']; al = np.clip((B(a, .8) - .12) / .80, 0, 1)[..., None]; wrap = BB(np.minimum(s, 3) * (1 - a[..., None]), 26); o = p * al + s * (1 - al); o += wrap * al * np.clip(1 - B(a, 9), 0, 1)[..., None] * (1.3 if au else .70); o *= (1 - .20 * BB(a, 60) * (1 - al[..., 0]))[..., None]; v = film(st, o, t, n, not au)
    return np.clip(words(st, weave(v, t) if au else v, t, au), 0, 1)


if __name__ == '__main__':
    st = Set(); cmd = sys.argv[2]
    if cmd == 'still':
        I = []
        for t in map(float, sys.argv[4:]):
            n = int(round(t * FPS)); k = shot(t)
            if k not in ('c1', 'end', 'sax') and not os.path.exists(f'{WK}/f/{n:04d}.png'): n = min((int(f[:4]) for f in os.listdir(WK + '/f') if f.endswith('.png') and 'tmp' not in f and shot(int(f[:4]) / FPS) == k), key=lambda m: abs(m - n)); print(t, 'the nearest ready is', round(n / FPS, 2))
            I.append((picture(st, n / FPS) * 255 + .5).astype(np.uint8))
        w = int(os.environ.get('TW', 360)); c = min(len(I), int(os.environ.get('COLS', 6))); h = int(w * H / W); o = Image.new('RGB', (w * c, h * -(-len(I) // c))); [o.paste(Image.fromarray(i).resize((w, h), 3), (j % c * w, j // c * h)) for j, i in enumerate(I)]; o.save(sys.argv[3], quality=93)
    if cmd == 'part':
        os.makedirs(WK + '/v', exist_ok=True)
        for n in range(int(sys.argv[3]), N, int(sys.argv[4])):
            p = f'{WK}/v/{n:04d}.jpg'
            if os.path.exists(p): continue
            Image.fromarray((picture(st, n / FPS) * 255 + .5).astype(np.uint8)).save(p + '.tmp', 'JPEG', quality=96, subsampling=0); os.rename(p + '.tmp', p)
