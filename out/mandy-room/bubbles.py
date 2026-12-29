"""The bubbles of the tokens, cut out, in white light, and the card of a wallet.   python bubbles.py OUT_FOLDER FONTS NAME …      NAME: a picture of ../mandy-presents/img/lg, glassb, card"""
import os, sys; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../mandy-set'); O, FT = sys.argv[1:3]
for n in sys.argv[3:]:
    if n == 'card':
        from PIL import Image, ImageDraw, ImageFont, ImageFilter
        import numpy as np
        w, h = 1120, 700; y, x = np.mgrid[0:h, 0:w]; u = (x / w * .55 + y / h * .45)[..., None]; c = np.array([58, 96, 255]) * (1 - u) + np.array([14, 28, 150]) * u; g = np.exp(-((x / w - y / h * .6 - .32) / .10) ** 2)[..., None] * 34; im = Image.fromarray((c + g).clip(0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im); F = lambda k, s: ImageFont.truetype(f'{FT}/{k}.ttf', s)
        X = 76
        for ch in 'NEXORA': d.text((X, 70), ch, font=F('bc400', 74), fill='white'); X += F('bc400', 74).getlength(ch) + 26
        d.text((76, 330), '0xaa28…a757', font=F('bc600', 168), fill='white'); d.text((78, 566), 'WALLET', font=F('bc600', 58), fill=(196, 210, 255)); d.ellipse([w - 336, 590, w - 312, 614], fill=(88, 226, 160)); d.text((w - 296, 566), 'Robinhood', font=F('bc600', 58), fill=(196, 210, 255))
        m = Image.new('L', (w * 2, h * 2)); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * 2 - 1, h * 2 - 1], 124, fill=255); m = m.resize((w, h), 3); im.putalpha(m); e = Image.new('RGBA', (w * 2, h * 2)); ImageDraw.Draw(e).rounded_rectangle([3, 3, w * 2 - 4, h * 2 - 4], 122, outline=(255, 255, 255, 150), width=6); im.alpha_composite(e.resize((w, h), 3)); im.save(f'{O}/card.png'); continue
    import bpy, sets as M
    s = M.clear(); M.world(s, 'e8eeff', .75)
    if n == 'glassb': m = M.mat('g', '1d4dff', .12, coat=1); M.ball(0, 0, 1.32, .2, m); M.ring(0, -.01, 1.32, .206, .007, M.mat('r', 'e8edff', .25, .7))
    else: M.token(0, 0, 1.32, .2, n + '.webp', .34, rim='eef2ff')
    M.light('AREA', -1.2, -1.4, 2.6, (0, 0, 1.32), 'ffffff', 46, .8); M.light('AREA', -1.2, .5, 1.3, (0, 0, 1.32), 'dfe8ff', 40, .5, 1.4); M.light('AREA', 1.2, .5, 1.3, (0, 0, 1.32), 'ffffff', 36, .4, 1.2)
    M.camera(s, 1, 64, lens=140, fstop=22); s.render.resolution_x = s.render.resolution_y = 560; c = s.camera.data; c.lens = 168; s.render.film_transparent = True; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '8'; s.view_settings.view_transform = 'Standard'; s.render.filepath = f'{O}/{n}.png'; bpy.ops.render.render(write_still=True)
