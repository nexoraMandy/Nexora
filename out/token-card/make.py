"""As peças da carta de cada token (28/12/2026): o fundo de cada rede e a Mandy na luz dela. python3 out/token-card/make.py  -> api/_card/
O texto, os números, a foto do token e a linha do preço são desenhados na hora por api/_card.cjs."""
import glob
import os
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')
OUT = os.path.join(ROOT, 'api/_card')
# bright, mid, deep: the light of each network
NET = {'robinhood': ((86, 240, 160), (22, 140, 92), (2, 20, 18)), 'base': ((110, 146, 255), (34, 66, 230), (4, 7, 36)), 'ink': ((184, 138, 255), (113, 50, 245), (12, 4, 40)),
       'solana': ((95, 240, 196), (107, 61, 240), (5, 8, 31))}
rng = np.random.default_rng(7)


def blur(im, r):
    return im.filter(ImageFilter.GaussianBlur(r))


def scene(net, W, H, cx, cy, R, name):
    """The light behind the hand, rings, dust and a floor of light. (cx, cy) = where the coin floats."""
    hi, mid, deep = [np.array(c, np.float32) / 255 for c in NET[net]]
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot(x - cx, (y - cy) * .92) / R
    c = deep[None, None] * (1.25 - .6 * (y / H))[..., None]
    c = c + mid * np.exp(-(d / 1.55) ** 1.5)[..., None] * .95 + hi * np.exp(-(d / .55) ** 2)[..., None] * .34
    # beams that leave the coin
    a = np.arctan2(y - cy, x - cx)
    rays = np.zeros_like(a)
    for _ in range(26):
        t, w, s = rng.uniform(-np.pi, np.pi), rng.uniform(.010, .05), rng.uniform(.25, 1)
        rays += s * np.exp(-((np.angle(np.exp(1j * (a - t)))) / w) ** 2)
    c = c + hi * (rays * np.exp(-(d / 1.9) ** 2) * np.clip(d * 1.6, 0, 1))[..., None] * .13
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('uint8'))
    big = Image.new('RGBA', (W * 2, H * 2))
    g = ImageDraw.Draw(big)
    ln = tuple(NET[net][0])
    for k, (rx, ry, al) in enumerate(((1.0, .36, 105), (1.38, .5, 70), (1.85, .7, 44), (2.4, .92, 26))):
        g.ellipse([2 * (cx - R * rx * .62), 2 * (cy - R * ry * .62), 2 * (cx + R * rx * .62), 2 * (cy + R * ry * .62)], outline=ln + (al,), width=3)
    for _ in range(int(W * H / 5200)):
        px, py, s = rng.uniform(0, W * 2), rng.uniform(0, H * 2), rng.choice([1.2, 1.6, 2.4, 3.4], p=[.5, .3, .15, .05])
        g.ellipse([px - s, py - s, px + s, py + s], fill=tuple(int(v + (255 - v) * .6) for v in ln) + (int(rng.uniform(40, 190)),))
    big = big.resize((W, H), Image.LANCZOS)
    im.paste(big, (0, 0), big)
    # soft spheres out of focus, near the edges
    b = Image.new('RGBA', (W, H))
    g = ImageDraw.Draw(b)
    for px, py, r, al in ((.97, .12, .10, 150), (.05, .60, .07, 120), (.90, .52, .05, 110)):
        r *= min(W, H)
        g.ellipse([px * W - r, py * H - r, px * W + r, py * H + r], fill=tuple(NET[net][1]) + (al,))
        g.ellipse([px * W - r * .62, py * H - r * .72, px * W + r * .08, py * H - r * .05], fill=ln + (al,))
    im.paste(blur(b, min(W, H) * .016), (0, 0), blur(b, min(W, H) * .016))
    v = np.asarray(im).astype(np.float32) / 255
    v *= (1 - .55 * np.clip(np.hypot((x / W - .5) * 1.1, (y / H - .45)) - .28, 0, 1) ** 1.2)[..., None]
    v += rng.normal(0, .006, v.shape[:2])[..., None]                       # a little grain, so the dark does not break in bands
    Image.fromarray((np.clip(v, 0, 1) * 255).astype('uint8')).save(os.path.join(OUT, f'{name}-{net}.jpg'), quality=84, optimize=True, progressive=True)


def mandy(job):
    """Mandy of the site, lit by the network: key from up and left (the coin), rim in its colour, fading into the panel."""
    pose, net, name = job
    im = Image.open(glob.glob(os.path.join(ROOT, f'assets/mt/{pose}.*.webp'))[0]).convert('RGBA')
    box = im.getchannel('A').getbbox()
    im = im.crop((max(0, box[0] - 12), max(0, box[1] - 12), min(im.width, box[2] + 12), min(im.height, int(im.height * .86))))
    s = 1.25
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    A = np.asarray(im)[..., 3].astype(np.float32) / 255
    c = (np.asarray(im.convert('RGB').filter(ImageFilter.UnsharpMask(1.6, 60, 2))).astype(np.float32) / 255) ** 2.2
    h, w = A.shape
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    mx = (A * x).sum() / A.sum()
    c *= (np.clip(1.12 - .42 * np.clip((x - mx) / 420, -1, 1), .55, 1.5) * np.clip(1.14 - .8 * np.clip((y - h * .34) / (h * .6), 0, 1), .22, 1.2))[..., None]
    soft = lambda a, r: np.asarray(blur(Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')), r)).astype(np.float32) / 255
    rim = lambda dx, dy, r, p: np.clip(A - np.roll(np.roll(soft(A, r), dx, 1), dy, 0), 0, 1) ** p
    l = c.mean(-1) ** .45
    hi, mid = [(np.array(v, np.float32) / 255) ** 2.2 for v in NET[net][:2]]
    c += (rim(13, 8, 7, 1.25) * (.35 + l))[..., None] * (hi * .75 + mid * .5) * 1.5
    c += (rim(-10, 6, 7, 1.35) * (.35 + l))[..., None] * hi * .8
    c = np.clip(c, 0, None)
    c = (c * (1 + c / 2.2)) / (1 + c)
    c = np.clip(c, 0, 1) ** (1 / 2.2)
    c = np.where(A[..., None] > .02, c, 0)
    fill = np.asarray(blur(Image.fromarray((c * A[..., None] * 255).astype('uint8')), 3)).astype(np.float32) / 255 / np.clip(soft(A, 3), .05, 1)[..., None]
    c = np.where(A[..., None] > .5, c, np.clip(fill, 0, 1))               # colour past the edge, so the JPEG does not bleed dark into it
    Image.fromarray((np.clip(c, 0, 1) * 255).astype('uint8')).save(os.path.join(OUT, f'{name}-{net}.jpg'), quality=86, optimize=True)
    if net == 'ink':
        Image.fromarray((A * 255).astype('uint8')).save(os.path.join(OUT, f'{name}-mask.png'), optimize=True)
        print(name, w, h)


if __name__ == '__main__':
    for net in NET:
        scene(net, 1080, 1350, 292, 372, 430, 'front')
        scene(net, 1200, 630, 668, 214, 330, 'wide')
        scene(net, 1080, 1350, 540, -60, 620, 'back')
    with Pool(4) as p:
        p.map(mandy, [(pose, net, name) for net in NET for pose, name in (('b12', 'hold'), ('b16', 'stop'))])
