"""Puts Mandy, the air and the words on the layers of scenes.py.  python post.py SCENE sq|wd  → out/SCENE-FMT.jpg"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter as gf, zoom
from relit import relit
name, fmt = sys.argv[1:3]; W, H = {'sq': (1600, 1600), 'wd': (1920, 1080)}[fmt]; Wd = fmt == 'wd'; u = H / 1600 if not Wd else H / 1080
Y, X = np.mgrid[0:H, 0:W].astype(np.float32); rng = np.random.default_rng(5); L = np.zeros((H, W, 3), np.float32)
lin = lambda h: np.array([((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5)], np.float32)
GREEN, BLUE, GOLD = lin('#22ff8c'), lin('#2b3cff'), lin('#ffb54a')
def blob(x, y, rx, ry, c, p=1.5, k=1.): global L; L += (np.exp(-(np.hypot((X - x) / rx, (Y - y) / ry)) ** p) * k)[..., None] * np.array(c, np.float32)
def base(a='#050824', b='#02030f'): L[:] = lin(a) * (1 - (Y / H)[..., None]) + lin(b) * (Y / H)[..., None]
def rays(x, y, R, c, k=.13, n=26, lo=-np.pi, hi=np.pi, w0=.010, w1=.05):
    global L; a = np.arctan2(Y - y, X - x); d = np.hypot(X - x, Y - y) / R; s = np.zeros_like(a)
    for _ in range(n): t, w, q = rng.uniform(lo, hi), rng.uniform(w0, w1), rng.uniform(.25, 1); s += q * np.exp(-(np.angle(np.exp(1j * (a - t))) / w) ** 2)
    L += (s * np.exp(-(d / 1.9) ** 2) * np.clip(d * 1.6, 0, 1) * k)[..., None] * np.array(c, np.float32)
def dust(n, c=(.7, .8, 1), big=3.):
    im = Image.new('F', (W, H)); g = ImageDraw.Draw(im)
    for _ in range(n): x, y, s = rng.uniform(0, W), rng.uniform(0, H), rng.choice([.9, 1.3, 2, big], p=[.55, .3, .12, .03]) * u; g.ellipse((x - s, y - s, x + s, y + s), fill=float(rng.uniform(.05, .8) ** 2))
    global L; a = np.asarray(im); L += (gf(a, .7) + gf(a, 4) * .8)[..., None] * np.array(c, np.float32)
def bokeh(L_, c):
    global L
    for x, y, r, o in L_: d = np.hypot(X - x * W, Y - y * H) / (r * H); L += (np.clip((1 - d) * 9, 0, 1) * (.55 + .45 * d ** 3) * o)[..., None] * np.array(c, np.float32)
def layer(l, k=1.):
    global L; p = f'r/{name}-{fmt}-{l}.npy'
    if not os.path.exists(p): return
    a = np.load(p).astype(np.float32)
    if a.shape[0] != H: a = zoom(a, (H / a.shape[0], W / a.shape[1], 1), order=1)
    L = a[..., :3] * k + L * (1 - np.clip(a[..., 3:], 0, 1))
def put(m, x, y, shade=0., sc=(0, 0, 0)):
    """her cut-out with its top left corner at x, y; shade: a soft dark behind her, so that she comes off the back"""
    global L; h, w = m.shape[:2]; x, y = round(x), round(y); x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H); q = m[y0 - y:y1 - y, x0 - x:x1 - x]; A = np.zeros((H, W), np.float32); A[y0:y1, x0:x1] = q[..., 3]
    if shade: L *= (1 - shade * np.clip(gf(A, 34 * u) * 1.15, 0, 1))[..., None]
    a = q[..., 3:]; L[y0:y1, x0:x1] = q[..., :3] * a + L[y0:y1, x0:x1] * (1 - a); return A
def foot(y0, y1, k=1., c='#02030f'): global L; a = (np.clip((Y - y0) / (y1 - y0), 0, 1) ** 1.3 * k)[..., None]; L = L * (1 - a) + lin(c) * a
def tone(bloom=.10, th=.75, grain=.006, vig=.35):
    global L; b = np.clip(L - th, 0, 6); s = sum(w * np.stack([gf(b[..., i], r * u) for i in range(3)], -1) for r, w in ((3, .5), (12, .35), (40, .25), (110, .16))); L = L + s * bloom * 4
    L *= (1 - vig * np.clip(np.hypot((X / W - .5) * 1.15, (Y / H - .48)) - .30, 0, 1) ** 1.3)[..., None]; c = np.where(L < .55, L, .55 + .45 * (1 - np.exp(-(L - .55) / .45))); s = np.clip(c, 0, 1) ** (1 / 2.2); s += rng.normal(0, grain, (H, W))[..., None]; return Image.fromarray((np.clip(s, 0, 1) * 255).astype('uint8'))
F = lambda f, s: ImageFont.truetype(f + '.ttf', round(s))
def words(im, t, x, y, f, s, c=('#ffffff', '#dfe6ff'), sp=0., al='l', glow=None, shadow=.0, halo=.0):
    """a line of letters, y = its baseline; c: colour on top, colour at the foot; sp: space between letters, in parts of the size"""
    q = 2; ft = F(f, s * q); ws = [ft.getlength(ch) + sp * s * q for ch in t]; w = sum(ws) - sp * s * q; x0 = {'l': x, 'c': x - w / q / 2, 'r': x - w / q}[al]; M = Image.new('L', (im.width * q, im.height * q)); g = ImageDraw.Draw(M); px = x0 * q
    for ch, a in zip(t, ws): g.text((px, y * q), ch, font=ft, fill=255, anchor='ls'); px += a
    M = M.resize(im.size, Image.LANCZOS); cap = s * .72; k = np.clip((np.arange(im.height) - (y - cap)) / cap, 0, 1)[:, None, None]; rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32); col = Image.fromarray(np.broadcast_to(rgb(c[0]) * (1 - k) + rgb(c[1]) * k, (im.height, im.width, 3)).astype('uint8'))
    if shadow: d = np.asarray(M, np.float32) / 255; d = np.clip(gf(d, s * .10) * 1.3, 0, 1) * shadow; im = Image.fromarray((np.asarray(im, np.float32) * (1 - d[..., None])).astype('uint8'))
    if halo: d = np.asarray(M, np.float32) / 255; d = gf(d, s * .05) * .5 + gf(d, s * .18) * .6; im = Image.fromarray(np.clip(np.asarray(im, np.float32) + d[..., None] * halo * rgb(glow or c[1]), 0, 255).astype('uint8'))
    im.paste(col, (0, 0), M); return im
NX = lambda im, x, y, s, al='c', c='#ffffff', f='bc400', **k: words(im, '$NEXORA', x, y, f, s, (c, c), .24, al, **k)
M = lambda p, h, **k: relit(f'up/{p}-clear.png', round(h), **k)
G2 = ('#8dffc4', '#12e577')


def hype():
    global L; base(); c = (W / 2, H * .42)
    blob(*c, H * .62, H * .56, lin('#2f41ee'), 1.5, .95); blob(*c, H * .30, H * .30, lin('#5a78ff'), 2, .5); rays(*c, H * .62, lin('#7f95ff'), .16); dust(420); layer('back')
    if Wd: m = M('b13', 1190, L=(.5, .7, 1.7), R=(.10, 1.5, .62), l=1.2, r=1.3); put(m, W / 2 - m.shape[1] * .5, 70, .4); foot(850, 1090, .9); layer('front'); im = tone(); return NX(im, W / 2, 1036, 62, shadow=.8)
    m = M('b13', 1560, L=(.5, .7, 1.7), R=(.10, 1.5, .62), l=1.2, r=1.3); put(m, W / 2 - m.shape[1] * .5, 176, .4); foot(1000, 1480, .93); layer('front'); im = tone(); return NX(im, W / 2, 122, 74, halo=.3, glow='#3c55ff')


def hand():
    global L; base(); c = (.85 * 135 + 960, 540 - 1.15 * 135) if Wd else (800 - 1.42 * 200, 800 - 1.35 * 200)
    blob(*c, H * .80, H * .66, lin('#1b22d8'), 1.5, .62); blob(*c, H * .25, H * .25, lin('#00ff6a'), 2.2, .22); rays(*c, H * .6, lin('#6f8aff'), .15); dust(380); layer('back')
    k = .405 if Wd else .5; m = M('b12', 3120 * k, L=(.10, 1.5, .62), R=(.4, .55, 1.7), l=1.5, r=1.1); px, py = c[0], c[1] + (1.6 * 135 + 62 if Wd else 1.42 * 200 + 66); put(m, px - 345 * k, py - 1045 * k, .35); blob(px, py - 8, 150 * u, 40 * u, GREEN, 2, .5); layer('front')
    if Wd: foot(880, 1085, .8); im = tone(); im = words(im, 'NEW', 104, 486, 'bc800', 345, sp=.01, shadow=.5); im = words(im, 'BUY', 104, 770, 'bc800', 345, G2, .01, shadow=.5, halo=.28); return NX(im, 110, 872, 58, 'l')
    foot(1010, 1400, .94); im = tone(); im = words(im, 'NEW', 92, 1500, 'bc800', 408, sp=.01, shadow=.5); im = words(im, 'BUY', 1508, 1500, 'bc800', 408, G2, .01, 'r', shadow=.5, halo=.28); return NX(im, 1504, 150, 70, 'r')


def node():
    global L; base('#04061c', '#010210'); c = (2.55 * 135 + 960, 540) if Wd else (800, 800 - 150)
    blob(*c, H * .85, H * .7, lin('#1418c8'), 1.4, .42); blob(*c, H * .33, H * .33, lin('#00ff6a'), 2.4, .055); dust(500); layer('back'); im0 = None
    if Wd: im = tone(.14); im = words(im, 'NEW', 104, 486, 'bc800', 345, sp=.01, shadow=.6); im = words(im, 'BUY', 104, 770, 'bc800', 345, G2, .01, shadow=.6, halo=.3); return NX(im, 110, 872, 58, 'l')
    foot(1180, 1560, .6); im = tone(.14); im = words(im, 'NEW BUY', 800, 1448, 'bc800', 330, sp=.015, al='c', shadow=.6); return NX(im, 800, 1542, 62)


def candle():
    global L; base('#03051c', '#010210'); x, hz = (960 + 1.25 * 135, 590) if Wd else (800 + 1.75 * 200, 900)
    blob(x, hz - H * .12, H * .30, H * .46, lin('#00ff6a'), 2, .085); blob(W * .45, hz, W * .66, H * .34, lin('#1c20e0'), 1.6, .55); dust(360); layer('back')
    h = 4.9 * H / 8; im = Image.open('up/p4-src.png'); m = relit(im, round(h), L=(.35, .5, 1.7), R=(.10, 1.5, .62), l=.7, r=1.5, side=-1, low=.22); mx = {'sq': -2.05, 'wd': -2.25}[fmt]; fx, fy = W / 2 + mx * H / 8, H / 2 + (2.75 + .2) * H / 8
    d = np.exp(-(np.hypot((X - fx) / (150 * H / 1080 * .8), (Y - fy + 8 * u) / (17 * u))) ** 2); L *= (1 - .75 * d)[..., None]; put(m, fx - m.shape[1] / 2, fy - m.shape[0] + 4 * u, .25)
    im = tone(.16)
    if Wd: im = words(im, 'NEW', 1296, 440, 'bc800', 316, sp=.01, shadow=.5); im = words(im, 'BUY', 1296, 702, 'bc800', 316, G2, .01, shadow=.5, halo=.3); return NX(im, 1302, 796, 54, 'l')
    im = words(im, 'NEW', 84, 322, 'bc800', 262, sp=.01, shadow=.5); im = words(im, 'BUY', 576, 322, 'bc800', 262, G2, .01, shadow=.5, halo=.3); return NX(im, 800, 1540, 62)


def moon():
    global L; L[:] = lin('#010208'); c = (3.15 * 135 + 960, 540) if Wd else (800, 800 - 180); R = (3 * 135 if Wd else 2.25 * 200)
    blob(c[0] + R * .5, c[1] - R * .45, R * 1.25, R * 1.2, lin('#00ff6a'), 1.7, .035); blob(c[0] - R * .8, c[1] + R * .4, R * 1.3, R * 1.1, BLUE, 1.8, .05); dust(70, big=1.6); layer('back'); im = tone(.12, .7, .005, .2)
    if Wd: im = words(im, 'New buy.', 128, 560, 'bc300', 250, ('#ffffff', '#ffffff'), .0); return NX(im, 138, 672, 46, 'l', '#9fb0e8')
    im = words(im, 'New buy.', 800, 1372, 'bc300', 236, ('#ffffff', '#ffffff'), .0, 'c'); return NX(im, 800, 1484, 50, c='#9fb0e8')


def neon():
    global L; layer('back'); K = dict(L=(.10, 1.6, .5), R=(.25, .4, 2.0), key=.92, low=.75, tint=(.72, .84, .92))
    if Wd: m = M('b04', 1230, l=2.2, r=1.5, **K); put(m, 1385 - m.shape[1] * .5, 120, .6); foot(820, 1085, .9); im = tone(.22, .6, .007); return NX(im, 1385, 1030, 58, shadow=.8)
    m = M('b04', 1430, l=2., r=1.8, **K); put(m, 800 - m.shape[1] * .5, 668, .6); foot(1240, 1600, .93); im = tone(.22, .6, .007); return NX(im, 800, 1552, 64, shadow=.8)


def psst():
    """the detective (the poster of out/mandy-3d/poster, light followed by Cycles), with a secret"""
    global L; a = Image.open('psst.jpg').convert('RGB'); C = ('#fff3d6', '#e9d3a2')
    if Wd:
        k = .74; q = a.resize((round(1600 * k), round(2000 * k)), Image.LANCZOS); q = (np.asarray(q).astype(np.float32) / 255) ** 2.2; y0 = 62; q = q[y0:y0 + H]; w = q.shape[1]; x0 = W - w + 70; e = gf(q[:, 6:60].mean(1), (160, 0)); t = np.clip(X[:, :, None] / (x0 + 260), 0, 1); L = e[:, None, :] * (.16 + .84 * t ** 1.6); m = np.clip((X[:, x0:] - x0) / 210, 0, 1)[..., None]; m = m * m * (3 - 2 * m); L[:, x0:] = q[:, :W - x0] * m + L[:, x0:] * (1 - m)
        foot(760, 1085, .75); im = tone(.06, .8, .010, .3); im = words(im, 'Psst\u2026', 116, 318, 'elite', 74, ('#e9cf9a', '#d8b878')); im = words(im, 'New', 104, 560, 'lime', 268, C, shadow=.4); im = words(im, 'Buy', 104, 800, 'lime', 268, C, shadow=.4); return words(im, '$NEXORA', 116, 910, 'elite', 52, ('#ff5a48', '#e5301f'), .14)
    L = (np.asarray(a.crop((0, 40, 1600, 1640))).astype(np.float32) / 255) ** 2.2; foot(960, 1400, .93, '#070304'); im = tone(.06, .8, .010, .3); im = words(im, 'Psst\u2026', 196, 1206, 'elite', 84, ('#e9cf9a', '#d8b878'), shadow=.6); im = words(im, 'New Buy', 800, 1452, 'lime', 292, C, al='c', shadow=.5); return words(im, '$NEXORA', 800, 1548, 'elite', 56, ('#ff5a48', '#e5301f'), .14, 'c')


def pop():
    """a sticker from a comic book"""
    q = 2; w, h = W * q, H * q; import random, math; R = random.Random(4); c = (w * .70, h * .46) if Wd else (w * .5, h * .40); a = np.arctan2(Y - c[1] / q, X - c[0] / q); d = np.hypot(X - c[0] / q, Y - c[1] / q) / H
    s = np.clip(np.sin(a * 15) * 60 * np.clip(d * 3, .1, 2) + .5, 0, 1)[..., None]; A, B = np.array([22, 34, 232.]), np.array([52, 82, 255.]); v = A * (1 - s) + B * s; v = v + (np.array([120, 160, 255.]) - v) * (np.exp(-(d / .34) ** 2) * .55)[..., None]
    g = 26; ca, sa = math.cos(.5), math.sin(.5); u_, v_ = (X * ca + Y * sa) / g, (-X * sa + Y * ca) / g; rr = np.hypot(u_ - np.round(u_), v_ - np.round(v_)); k = np.clip((np.clip(d * 1.05 - .36, 0, .62) - rr) * g * .9, 0, 1)[..., None]; v = v * (1 - k) + np.array([8, 12, 120.]) * k; im = Image.fromarray(np.clip(v, 0, 255).astype('uint8')).resize((w, h), Image.BICUBIC)
    def sticker(m, x, y, out=20, sh=(16, 20)):
        al = m.getchannel('A'); P = Image.new('L', (w, h)); P.paste(al, (round(x), round(y))); f = np.asarray(P.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255; from scipy.ndimage import distance_transform_edt as edt; o = np.clip(out - edt(f < .5) + .5, 0, 1); O = Image.fromarray((o * 255).astype('uint8')).resize((w, h), Image.BICUBIC); k_ = np.roll(np.roll(gf(o, 3), sh[0], 1), sh[1], 0); k_[:sh[1]] = 0; k_[:, :sh[0]] = 0; S = Image.fromarray((k_ * 255 * .62).astype('uint8')).resize((w, h)); im.paste((4, 6, 60), (0, 0), S); im.paste((255, 255, 255), (0, 0), O); im.paste(m.convert('RGB'), (round(x), round(y)), al)
    src = Image.open('up/b14-clear.png').convert('RGBA'); z = (1245 if Wd else 1660) * q / src.height; m = src.resize((round(src.width * z), round(src.height * z)), Image.LANCZOS); al = np.asarray(m.getchannel('A')).astype(np.float32) / 255; r = np.asarray(m.convert('RGB')).astype(np.float32) / 255; r = np.clip((r - .5) * 1.10 + .55, 0, 1); m = Image.fromarray((np.dstack([r, np.clip((al - .35) / .5, 0, 1)]) * 255).astype('uint8'), 'RGBA'); sticker(m, c[0] - m.width * (.5 if Wd else .52), h * (.055 if Wd else .045), 17)
    def burst(cx, cy, rx, ry, n, rot):
        pts = []
        for i in range(n * 2): t = math.pi * i / n + rot; f = (1 + R.uniform(-.05, .13)) if i % 2 == 0 else .80; pts.append((cx + rx * f * math.cos(t), cy + ry * f * math.sin(t)))
        return pts
    bx, by, rx, ry = (w * .262, h * .47, w * .235, h * .395) if Wd else (w * .5, h * .765, w * .435, h * .205); P = burst(bx, by, rx, ry, 17, .1); G = ImageDraw.Draw(im)
    gr = lambda f, dx=0, dy=0: [(bx + (x - bx) * f + dx, by + (y - by) * f + dy) for x, y in P]
    ov = Image.new('L', (w, h)); ImageDraw.Draw(ov).polygon(gr(1.07, 26, 34), fill=160); im.paste((4, 6, 60), (0, 0), ov.filter(ImageFilter.GaussianBlur(8))); G.polygon(gr(1.075), fill='white'); G.polygon(gr(1.0), fill='#060a3c'); G.polygon(gr(.955), fill='#16f57e')
    ms = Image.new('L', (w, h)); ImageDraw.Draw(ms).polygon(gr(.955), fill=255); dt = Image.new('RGBA', (w, h)); gd = ImageDraw.Draw(dt)
    for i in range(-60, 61):
        for j in range(-60, 61):
            x, y = bx + (i + (j % 2) * .5) * 30, by + j * 26; t = np.clip((y - by) / ry * .55 + .42 + (x - bx) / rx * .1, 0, 1) * 15
            if t > 1.5 and abs(y - by) < ry * 1.2: gd.ellipse((x - t, y - t, x + t, y + t), fill=(0, 200, 98, 255))
    im.paste(dt.convert('RGB'), (0, 0), Image.fromarray((np.asarray(ms).astype(np.float32) * np.asarray(dt.getchannel('A')) / 255).astype('uint8')))
    def big(t, size, dy, dx=0):
        f = F('bc800i', size * q); T = Image.new('RGBA', (w, h)); g = ImageDraw.Draw(T); x, y = bx + dx, by + dy
        g.text((x + 9 * q, y + 11 * q), t, font=f, anchor='mm', fill='#060a3c', stroke_width=round(size * .055 * q), stroke_fill='#060a3c'); g.text((x, y), t, font=f, anchor='mm', fill='white', stroke_width=round(size * .055 * q), stroke_fill='#060a3c'); g.text((x, y), t, font=f, anchor='mm', fill='white'); T = T.rotate(5, Image.BICUBIC, center=(bx, by)); im.paste(T, (0, 0), T)
    if Wd: big('NEW', 300, -150 * q); big('BUY!', 390, 148 * q)
    else: big('NEW BUY!', 348, 2 * q)
    f = F('bc700', 58 * q); t = '$NEXORA'; tw = f.getlength(t) + 60 * q; T = Image.new('RGBA', (w, h)); g = ImageDraw.Draw(T); tx, ty = (bx, h * .925) if Wd else (w * .5, h * .955); g.rounded_rectangle((tx - tw / 2, ty - 42 * q, tx + tw / 2, ty + 42 * q), 42 * q, fill='#060a3c', outline='white', width=6 * q); g.text((tx, ty + 1 * q), t, font=f, anchor='mm', fill='white'); im.paste(T, (0, 0), T)
    return im.resize((W, H), Image.LANCZOS)


if __name__ == '__main__':
    os.makedirs('out', exist_ok=True); im = globals()[name](); im.save(f'out/{name}-{fmt}.jpg', quality=93, subsampling=0, optimize=True)
