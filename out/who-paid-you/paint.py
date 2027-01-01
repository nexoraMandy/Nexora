"""What is printed in WHO PAID YOU?: the box of crackers and the crackers, for the day and for the night: python3 paint.py FOLDER     FONT: Barlow Condensed Bold"""
import os, sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = lambda s: ImageFont.truetype(os.environ['FONT'], s); f32 = np.float32; BW, BH = 2.1, 2.9


def box(noir):
    """his fee, by the box. And whose it is"""
    q = 420; w, h = int(BW * q), int(BH * q); red, cream, ink, gold, tag, tagink = ((74, 12, 9), (226, 205, 166), (12, 9, 7), (176, 130, 58), (222, 204, 170), (120, 16, 12)) if noir else ((18, 48, 255), (248, 249, 255), (8, 14, 80), (255, 196, 40), (255, 255, 255), (18, 48, 255)); im = Image.new('RGB', (w, h), red); d = ImageDraw.Draw(im)
    for i in range(36): a = i * np.pi / 18; d.polygon([(w / 2, h * .33)] + [(w / 2 + 1600 * np.cos(a + k), h * .33 + 1600 * np.sin(a + k)) for k in (0, np.pi / 36)], fill=tuple(int(c + (e - c) * .16) for c, e in zip(red, cream)))
    d.rectangle([0, h * .585, w, h], fill=cream); d.rectangle([0, h * .585, w, h * .585 + 16], fill=gold)
    def txt(s, x, y, size, c, width): f = F(size); size = min(size, int(size * width / f.getlength(s))); f = F(size); d.text((x - f.getlength(s) / 2, y), s, font=f, fill=c); return size
    txt('CRACKERS', w / 2, h * .035, 300, cream, w * .88); c = np.asarray(cracker(noir, 300).resize((400, 400), Image.LANCZOS)); m = Image.fromarray(((c.sum(-1) > 3) * 255).astype(np.uint8)).rotate(14, Image.BICUBIC); im.paste(Image.fromarray(c).rotate(14, Image.BICUBIC), (w // 2 - 200, int(h * .245)), m)
    s = Image.new('RGBA', (760, 380), (0, 0, 0, 0)); e = ImageDraw.Draw(s); e.rounded_rectangle([10, 10, 750, 370], 34, fill=tag + (255,)); e.rounded_rectangle([10, 10, 750, 142], 34, fill=tagink + (255,)); e.rectangle([10, 100, 750, 142], fill=tagink + (255,)); f = F(84); t = 'PROPERTY OF'; e.text((380 - f.getlength(t) / 2, 26), t, font=f, fill=tag + (255,)); f = F(200); t = 'good cop'; e.text((380 - f.getlength(t) / 2, 130), t, font=f, fill=tagink + (255,)); s = s.rotate(4, Image.BICUBIC, expand=True); sh = Image.new('RGBA', s.size, (0, 0, 0, 0)); sh.putalpha(s.getchannel('A').filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .4))); im.paste(sh, (w // 2 - s.width // 2, int(h * .635) + 8), sh); im.paste(s, (w // 2 - s.width // 2, int(h * .635)), s)
    a = np.asarray(im).astype(f32); g = np.random.default_rng(4).standard_normal((h, w)); g = cv2.GaussianBlur(g, (0, 0), 3) * 3; return (a * (1 + (.06 if noir else .012) * g[..., None])).clip(0, 255)


def cracker(noir, q=330):
    """square, salted, with thirteen holes"""
    w = int(1.0 * q); y, x = np.mgrid[0:w, 0:w].astype(f32) / w - .5; e = np.maximum(np.abs(x), np.abs(y)); wave = .462 + .014 * np.cos(x * 2 * np.pi * 9) * (np.abs(y) > np.abs(x)) + .014 * np.cos(y * 2 * np.pi * 9) * (np.abs(x) >= np.abs(y)); r = np.random.default_rng(9); n = cv2.GaussianBlur(r.standard_normal((w, w)).astype(f32), (0, 0), q * .03); n /= n.std(); A, B = (f32((226, 196, 142)), f32((150, 100, 52))) if noir else (f32((255, 224, 160)), f32((226, 148, 62))); k = np.clip((e - .30) / .17 + .16 * n, 0, 1)[..., None]; c = A + (B - A) * k
    for i in (-.28, 0, .28):
        for j in (-.28, 0, .28): h = np.hypot(x - i, y - j); c = c * (1 - .75 * np.clip((.026 - h) * q * .8 + .5, 0, 1)[..., None])
    for i in (-.14, .14):
        for j in (-.14, .14): h = np.hypot(x - i, y - j); c = c * (1 - .75 * np.clip((.026 - h) * q * .8 + .5, 0, 1)[..., None])
    for _ in range(40): i, j = r.uniform(-.4, .4, 2); h = np.maximum(np.abs(x - i), np.abs(y - j)); c = c + (255 - c) * (.85 * np.clip((.009 - h) * q + .5, 0, 1))[..., None]
    c = np.where((e < wave)[..., None], np.maximum(c, 4), 0); return Image.fromarray(c.clip(0, 255).astype(np.uint8))


if __name__ == '__main__':
    O = sys.argv[1]; os.makedirs(O, exist_ok=True)
    for z in (0, 1): e = '-noir' if z else ''; cv2.imwrite(f'{O}/box{e}.png', box(z)[..., ::-1]); c = np.asarray(cracker(z, 512)).copy(); m = c.sum(-1) == 0; c[m] = c[~m].mean(0) * .8; cv2.imwrite(f'{O}/cracker{e}.png', c[..., ::-1])
