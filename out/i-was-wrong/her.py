"""I WAS WRONG: Mandy, always there, in front of the place that film.js draws, with her words written as they are heard. Her pictures come from the engine of the series (branch claude/brave-wozniak-lb3za0: out/mandy-series, mandy-room, mandy-presents), with ACT = this folder.
    SERIES=…/out/mandy-series python her.py WORK BG still OUT.jpg 1 4.5 …        python her.py WORK BG part i n FOLDER
WORK: full/ and fonts/ (../ooze-video/README.md), out/f/*.png and out/track.b07.json (../mandy-presents/film.py), b07/move/*.letters.json (when each letter is heard); BG: 0000.jpg … (rec.js)"""
import json, os, sys, cv2, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); AV = sys.argv[1:]; WORK, BG = os.path.abspath(AV[0]), os.path.abspath(AV[1]); sys.argv = ['common.py', D, WORK]; sys.path.insert(0, os.environ['SERIES']); import common as C
from PIL import Image, ImageDraw
W, H, FPS, f32, B, BB, hx, ss, out, lerp = C.W, C.H, 30, np.float32, C.B, C.BB, C.hx, C.ss, C.out, C.lerp; C.WK = WORK + '/out'; C.R.WK = WORK
sys.path.insert(0, D); src = open(D + '/act.py').read(); ns = {}; exec(src[src.index('MY, FR'):src.index('B7 = ')].replace('VO = dict', 'VO = dict'), ns); VO = ns['VO']
GOLD, WHITE, LILA, AMBER, RED = 'ffdf9e', 'ffffff', 'cdd4ff', 'ffc08a', 'ff8a94'
# the light on her is the light of the place: purple of Ink, the ember of the crowd, the red of the fall
L0 = dict(key=('fff1e6', .95, (-.55, -.5, .7)), l=('8f9cff', 1.5), r=('b98cff', 1.6), amb=('4a45ff', .30), ev=1.); LIGHT = [(-1, 'b98cff', '8f9cff'), (8.6, 'b98cff', '8f9cff'), (9.2, 'ff9a5c', 'ffb98a'), (10.6, 'ff9a5c', 'ffb98a'), (11.0, 'b98cff', '8f9cff'), (18.4, 'b98cff', '8f9cff'), (19.2, 'ffc766', 'b9a2ff'), (20.45, 'ffc766', 'b9a2ff'), (20.5, 'a99cff', '8f9cff'), (22.2, 'a99cff', '8f9cff'), (22.7, 'ff4c60', 'c08cff'), (24.45, 'ff4c60', 'c08cff'), (24.5, 'b98cff', '8f9cff'), (99, 'b98cff', '8f9cff')]
def light(t):
    i = max(j for j in range(len(LIGHT)) if LIGHT[j][0] <= t); a, b = LIGHT[i], LIGHT[min(i + 1, len(LIGHT) - 1)]; u = ss(t, a[0], b[0]) if b[0] > a[0] else 0; m = lambda p, q: ''.join('%02x' % int(round(lerp(int(p[k:k + 2], 16), int(q[k:k + 2], 16), u))) for k in (0, 2, 4)); return dict(L0, r=(m(a[1], b[1]), 1.6), l=(m(a[2], b[2]), 1.5))


class Set(C.R.Set):
    def __init__(s): s.y, s.x = np.mgrid[0:H, 0:W].astype(f32); s.y1 = s.y / H; s.tr = json.load(open(WORK + '/out/track.b07.json')); s.st = {}


def heard(k):
    """the words of a recording and the second of the film at which each one begins"""
    h, text, sh, _ = VO[k]; o, c = [], []
    for a, b, x in [*json.load(open(f'{WORK}/b07/move/{h}.letters.json')), (0, 0, '|')]:
        if x == '|': c and o.append((''.join(q[2] for q in c), c[0][0] + sh)); c = []
        else: c.append((a, b, x))
    return o


# her words: (recording, lines, until, size).  *word* = in gold
SAY = [('wrong', ['I was *wrong.*'], 2.44, 168), ('table', ['Look at who was', 'already at the *table.*'], 5.62, 104), ('same', ['Same name, same day,', '*different* owners.'], 8.62, 104), ('free', ['A name is *free.*', 'Anybody can use it.'], 10.94, 104), ('swear', ['They all swear they', 'are the *real* one.'], 13.40, 104), ('swear', ["Don't look at the name,", 'look at the *address.*'], 16.44, 104), ('dev', ['Let me check', "this dev's *wallet.*"], 18.75, 104),
       ('real', ['Being the real one is', '*not* a certificate.'], 23.12, 104), ('check', ['Always check a token', '*yourself* before anything.'], 27.44, 100), ('learn', ['I learned, and I changed', 'my *filters.*'], 30.44, 100), ('names', ['Names can be faked.', "*Addresses* can't."], 33.0, 112)]
# what was read on the chain: (from, to, line, second line, size, colour)
FACT = [(1.02, 2.44, 'I SHOWED YOU $OOZE.', 'I NEVER CHECKED ITS NAME.', 74, WHITE, 1700), (3.4, 5.62, '13 SMART WALLETS OF MY MAP TRADED IT', '', 42, LILA, 1796), (15.1, 16.44, 'THE ONE ON OUR SITE: NUMBER 35 OF 44', '', 42, LILA, 1796), (19.0, 20.44, 'IT IS THE ORIGINAL.', "LAUNCHED BY THE PROJECT'S OWN WALLET", 128, GOLD, 1640), (23.2, 24.44, 'THE ORIGINAL. AND STILL', '84% BELOW ITS TOP', 100, RED, 1640), (33.02, 99, 'NEXORA', 'SEE YOU IN 2027', 150, WHITE, 1640)]
CL = lambda s: ''.join(ch for ch in s.upper() if ch.isalnum() or ch == "'")


def pages():
    o, used = [], {}
    for k, lines, z, size in SAY:
        h = heard(k); a0, b0 = VO[k][3]; sh = VO[k][2]; h = [q for q in h if a0 + sh - .06 <= q[1] <= b0 + sh]; i = used.get(k, 0); L = []
        for l in lines:
            R = []
            for w in l.split(' '):
                assert CL(w.replace('*', '')) == CL(h[i][0]), (w, h[i]); R.append((w.replace('*', ''), h[i][1], '*' in w)); i += 1
            L.append(R)
        used[k] = i; o.append((L, L[0][0][1] - .08, z, size))
    return o


def ink(v, m, x0, y0, c, glow=0.):
    """letters (a mask) on the finished picture: a soft dark round them, so that they are read over anything"""
    h, w = m.shape; q = 40; m = np.pad(m, q); y0 -= q; x0 -= q; a, b = max(0, y0), min(H, y0 + m.shape[0]); p, r = max(0, x0), min(W, x0 + m.shape[1])
    if a >= b or p >= r: return
    m = m[a - y0:b - y0, p - x0:r - x0]; R = v[a:b, p:r]; sh = cv2.GaussianBlur(m, (0, 0), 13); R *= (1 - .60 * np.clip(sh * 1.6, 0, 1))[..., None]
    if glow: R += cv2.GaussianBlur(m, (0, 0), 20)[..., None] * c * glow
    R[:] = R * (1 - m[..., None]) + c * m[..., None]


rgb = lambda c: np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)], f32)
def word(v, s, x, y, F, size, u, col, al, glow=0.):
    if u <= 0 or al <= 0: return
    w = int(F.getlength(s)) + 12; h = int(size * 1.34); im = Image.new('L', (w, h)); b = int(size * 1.02); ImageDraw.Draw(im).text((6, b + (1 - u) * size * .55), s, font=F, fill=int(255 * min(1, u * 1.6) * al), anchor='ls'); ink(v, np.asarray(im).astype(f32) / 255, int(x) - 6, int(y - b), rgb(col), glow * u * al)


def line(v, R, y, fn, size, t, z, tight=False):
    F = C.font(fn, size); sp = F.getlength(' ') * 1.02; ws = [F.getlength(w) for w, *_ in R]; tot = sum(ws) + sp * (len(ws) - 1)
    if tot > W - 84: return line(v, R, y, fn, int(size * (W - 84) / tot), t, z)
    x = (W - tot) / 2; al = 1 - ss(t, z - .10, z)
    for (w, a, g), l in zip(R, ws): word(v, w, x, y, F, size, out(t, a - .08, a + .20), GOLD if g else WHITE, al, .30 if g else .10); x += l + sp


def picture(st, PG, t):
    n = int(round(t * FPS)); im = cv2.imread(f'{BG}/{n:04d}.jpg')[..., ::-1]; tight = t < 2.5 or 24.5 <= t < 27.5; s = C.K.lin(im.astype(f32) / 255)
    if tight: s = B(s, 5. if t < 2.5 else 3.)
    s = s * .92; v = C.film(st, C.her(st, t, s, light(t)), t); y0, y1 = (1180, 1700) if tight else (1330, 1700); g = np.clip((st.y[:, :1] - y0) / (y1 - y0), 0, 1); g = (g * g * (3 - 2 * g) * .78)[..., None]; v = np.ascontiguousarray(v * (1 - g) + np.array([.030, .026, .115], f32) * g)
    for L, a, z, size in PG:
        if not a <= t < z: continue
        y = 1560 if len(L) == 1 else 1590
        for i, R in enumerate(L): line(v, R, y + i * size * 1.06, 'bc700', size, t, z)
    for a, z, l1, l2, size, col, y in FACT:
        if not a <= t < z: continue
        small = size < 60; big = lambda q, fn, sz, yy, c, d, tr=0.: C_line(v, q, fn, sz, yy, c, t, a + d, z)
        big(l1, 'pm400' if small else ('bc300' if l1 == 'NEXORA' else 'bc700'), 32 if small else size, y, col, 0)
        if l2: two = 'WALLET' in l2 or '2027' in l2; big(l2, 'pm400' if two else 'bc700', 34 if two else size, y + (76 if two else size * 1.06), LILA if two else (RED if '%' in l2 else WHITE), .14)
    frame(v); F = C.font('pm400', 22)
    for q, x, an in (('READ ON THE CHAIN, DEC 31, 2026', 62, 0), ('NOT A BUY SIGNAL', W - 62 - F.getlength('NOT A BUY SIGNAL'), 1)): word(v, q, x, 1870, F, 22, 1., '9aa6e6', .85)
    if t >= 33.3: q = '@nexora_Pons'; F = C.font('pm400', 34); word(v, q, (W - F.getlength(q)) / 2, 1790, F, 34, out(t, 33.3, 33.6), WHITE, 1.)
    if t > 33.70: v = v * (1 - ss(t, 33.76, 33.99))
    return v


def frame(v):
    """the top of the site: its name, the gold rule, the network"""
    if 'top' not in FRAME:
        m = Image.new('L', (W, 170)); d = ImageDraw.Draw(m); F = C.font('bc300', 62); x = 62.
        for c in 'NEXORA': d.text((x, 118), c, font=F, fill=255, anchor='ls'); x += F.getlength(c) + 62 * .36
        g = Image.new('L', (W, 170)); ImageDraw.Draw(g).rectangle([64, 142, 138, 143], fill=255); k = 2; b = Image.new('L', (W * k, 170 * k)); d = ImageDraw.Draw(b); F = C.font('pm400', 28 * k); s = 'INK NETWORK'; w = sum(F.getlength(c) + 5 * k for c in s) - 5 * k; x1 = (W - 62) * k; x0 = x1 - w - 56 * k; d.rounded_rectangle([x0, 67 * k, x1, 125 * k], 6 * k, outline=255, width=2 * k); X = x0 + 28 * k
        for c in s: d.text((X, 97 * k), c, font=F, fill=255, anchor='lm'); X += F.getlength(c) + 5 * k
        n = lambda q: np.asarray(q).astype(f32) / 255; f = Image.new('L', (W, 170)); ImageDraw.Draw(f).rounded_rectangle([x0 / k, 67, x1 / k, 125], 6, fill=255); FRAME['top'] = (n(m), n(g), n(b.resize((W, 170), Image.LANCZOS)), n(f))
    m, g, b, f = FRAME['top']; R = v[:170]; R[:] = R * (1 - .45 * f[..., None]) + rgb('3c198c') * .45 * f[..., None]
    for a, c in ((m, 'ffffff'), (g, 'f3cd8d'), (b, 'b79bff')): ink(v, a, 0, 0, rgb(c))
FRAME = {}


def C_line(v, s, fn, size, y, col, t, a, z):
    F = C.font(fn, size); tr = size * (.34 if s == 'NEXORA' else .02); w = sum(F.getlength(c) + tr for c in s) - tr
    if w > W - 84: return C_line(v, s, fn, int(size * (W - 84) / w), y, col, t, a, z)
    u = out(t, a, a + .32); al = 1 - ss(t, z - .10, z)
    if u <= 0: return
    h = int(size * 1.34); b = int(size * 1.02); im = Image.new('L', (int(w) + 12, h)); d = ImageDraw.Draw(im); x = 6.
    for c in s: d.text((x, b + (1 - u) * size * .5), c, font=F, fill=int(255 * min(1, u * 1.6) * al), anchor='ls'); x += F.getlength(c) + tr
    ink(v, np.asarray(im).astype(f32) / 255, int((W - w) / 2) - 6, int(y - b), rgb(col), .22 * u * al if size > 60 else 0.)


if __name__ == '__main__':
    st = Set(); PG = pages(); go = lambda t: (np.clip(picture(st, PG, t), 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8)
    if AV[2] == 'still':
        L = [cv2.resize(go(float(t)), (540, 960), interpolation=cv2.INTER_AREA) for t in AV[4:]]; cv2.imwrite(AV[3], np.vstack([np.hstack((L[i:i + 5] + [np.zeros_like(L[0])] * 4)[:5]) for i in range(0, len(L), 5)]) if len(L) > 1 else go(float(AV[4])))
    else:
        i, n, o = int(AV[3]), int(AV[4]), AV[5]; os.makedirs(o, exist_ok=True)
        for f in range(i, 1020, n):
            p = f'{o}/{f:04d}.jpg'
            if not os.path.exists(p): cv2.imwrite(p + '.tmp.jpg', go(f / FPS), [cv2.IMWRITE_JPEG_QUALITY, 97]); os.rename(p + '.tmp.jpg', p)
