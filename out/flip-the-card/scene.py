"""FLIP THE CARD: the place, Mandy in it, and what front.js drew put over her. Her room is the standard one of the series (branch claude/brave-wozniak-lb3za0: out/mandy-series, mandy-room); when the card waits the lights go off, and then the wall takes the colour of the network of each card.
    SERIES=…/out/mandy-series python scene.py WORK FRONT still OUT.jpg 1 4.5 …        python scene.py WORK FRONT part i n FOLDER
WORK: full/ and fonts/, out/f/*.png and out/track.b07.json (../mandy-presents/film.py), b07/move/*.letters.json (when each letter is heard); FRONT: 0000.c.jpg and 0000.a.jpg … (rec.js)"""
import json, os, sys, cv2, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); AV = sys.argv[1:]; WORK, FR = os.path.abspath(AV[0]), os.path.abspath(AV[1]); sys.argv = ['common.py', D, WORK]; sys.path.insert(0, os.environ['SERIES']); import common as C
W, H, f32, B, BB, hx, ss, out, lerp = C.W, C.H, np.float32, C.B, C.BB, C.hx, C.ss, C.out, C.lerp; FPS, N = 30, 1050; C.WK = WORK + '/out'; C.R.WK = WORK; cv2.setNumThreads(1)
src = open(D + '/act.py').read(); ns = {}; exec(src[src.index('IN, PA'):src.index('B7 = ')], ns); VO = ns['VO']
CUTS = [3., 13.4, 17., 23., 28.42, 31.5]; HER = [(0., 3.), (13.4, 17.1), (28.4, 35.)]; WORDY = [(0, 1078), (3., 1712), (13.4, 1104), (17., 1590), (28.4, 1268), (31.5, 1120)]



def said():
    """the words of each piece, with the second of the film in which each one is heard"""
    o = []
    for k, (h, text, sh, (a0, b0)) in VO.items():
        L, c = [], []
        for a, b, x in [*json.load(open(f'{WORK}/b07/move/{h}.letters.json')), (0, 0, '|')]:
            if x == '|': c and L.append((c[0][0], c[-1][1])); c = []
            else: c.append((a, b, x))
        T = text.split(); assert len(T) == len(L), (k, len(T), len(L)); p = [[w, a + sh, b + sh] for w, (a, b) in zip(T, L) if a >= a0 - .03 and b <= b0 + .06]; p[0][0] = p[0][0][0].upper() + p[0][0][1:]; q = []
        for w in p:
            q.append(w)
            if w[0][-1] in '.,!?' and w is not p[-1]: o.append(q); q = []
        o.append(q)
    return sorted(o, key=lambda p: p[0][1])


class Set(C.R.Set):
    def __init__(s):
        up = lambda p: cv2.resize(C.K.plate(f'{WORK}/full/{p}.exr'), (1188, 2112), interpolation=cv2.INTER_CUBIC).clip(0, 60)
        s.day, s.sign, s.key, s.ring = [up(p) for p in ('room-day', 'room-sign', 'st-key', 'st-ring')]; s.neon = np.clip(up('room-neon')[..., 1], 0, 1); s.y, s.x = np.mgrid[0:H, 0:W].astype(f32); s.y1 = s.y / H; s.txt, s.spr, s.st = {}, {}, {}
        p = WORK + '/out/track.b07.json'; s.tr = json.load(open(p)) if os.path.exists(p) else {}; s.words = [q for p in said() for q in C.halves(p)]


def place(st, t):
    """→ (linear light, is it day, the light on her)"""
    if t < 13.5 or t >= 28.42:
        off = ss(t, 34.30, 34.42); lamp = 1 - off if t > 20 else 1.; far = ss(t, 2.5, 3.) if t < 13.5 else 0; s = C.room(st, t, z=1.12 + .10 * far + (.02 * ss(t, 28.4, 35.) if t > 20 else .02 * ss(t, 0, 3)), lamp=lamp)
        if far > 0: s = s * (1 - far) + B(s, 9.) * far * .74 if far < 1 else B(s, 9.) * .74
        if t >= 28.42: s = s * (1 + 2.2 * float(np.exp(-(t - 28.42) / .07)))
        return s, lamp > .5, C.mix('sign', C.DAY, float(np.clip((lamp - .03) * 1.04, 0, 1)))
    if t < 17.:
        g = .25 + .75 * ss(t, 14., 16.9) + .25 * sum(float(np.exp(-(t - b) / .10)) for b in (15.5, 16., 16.5) if t >= b); u = ss(t, 13.5, 13.58); d = np.hypot((st.x - 540) / 760, (st.y - 1440) / 820); s = st.view(st.key, 0, 0, 1.10) * (hx('0a1444') * .20 + hx('2347ff') * .40 * g * np.exp(-d * d * 1.5)[..., None]); s += C.room(st, t, z=1.22, lamp=1.) * (1 - u) if u < 1 else 0
        card = dict(key=('a9bdff', .30 + .62 * g, (.0, .80, .52)), l=('3f63ff', .8 + .4 * g), r=('3f63ff', .8 + .4 * g), amb=('1c2fb0', .10 + .10 * g), ev=1.); return s, False, C.mix(C.DAY, card, u)
    W_ = [('blue', 17.12, 'BASE', 17.72, 22.9), ('green', 23.16, 'ROBINHOOD', 23.34, 24.5), ('ink', 24.66, 'INK', 24.84, 26.), ('blue', 26.16, 'BASE', 26.34, 27.5)]; i = max(j for j, w in enumerate(W_) if t >= w[1] - .02 or j == 0); c, at, word, a, e = W_[i]; was = 'night' if not i else W_[i - 1][0]
    s = C.studio(st, t, c, z=1.06 + .01 * (t - 17), was=was, at=at, word=word if t < 27.5 else None, a=a, e=e, size=(300, 196), gain=1.7, ring=.55); return s * (1 + 1.6 * float(np.exp(-max(0, t - 17.12) / .10)) * (t >= 17.1)), False, C.S_['blue']


def picture(st, t):
    n = int(round(t * FPS)); s, day, L = place(st, t); m = 2 * n; her = any(a <= t < b for a, b in HER) and os.path.exists(f'{C.WK}/f/{m:04d}.png'); o = C.her(st, t, s.astype(f32), L) if her else s * L['ev'] if not callable(L) else s
    p = f'{FR}/{n:04d}'; a = cv2.imread(p + '.a.jpg', 0)
    if a is not None: a = np.clip(a.astype(f32) / 255 * 1.012 - .006, 0, 1)[..., None]; o = o * (1 - a) + C.K.lin(cv2.imread(p + '.c.jpg')[..., ::-1].astype(f32) / 255) * 2
    v = C.film(st, o.astype(f32), t, day); C.Y0 = [y for a, y in WORDY if t >= a][-1]; v = C.words(st, v, t, CUTS); return v


if __name__ == '__main__':
    st = Set(); go = lambda t: (np.clip(picture(st, t), 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8)
    if AV[2] == 'still':
        k = int(os.environ.get('COLS', 6)); w = int(os.environ.get('TW', 300)); L = [cv2.resize(go(float(t)), (w, w * 16 // 9), interpolation=cv2.INTER_AREA) for t in AV[4:]]; cv2.imwrite(AV[3], np.vstack([np.hstack((L[i:i + k] + [np.zeros_like(L[0])] * k)[:k]) for i in range(0, len(L), k)]) if len(L) > 1 else go(float(AV[4])))
    else:
        i, n, o = int(AV[3]), int(AV[4]), AV[5]; os.makedirs(o, exist_ok=True)
        for f in range(i, N, n):
            p = f'{o}/{f:04d}.jpg'
            if not os.path.exists(p): cv2.imwrite(p + '.tmp.jpg', go(f / FPS), [cv2.IMWRITE_JPEG_QUALITY, 97]); os.rename(p + '.tmp.jpg', p)
