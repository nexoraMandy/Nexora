"""As versões finais com nome e número, e a folha para escolher.  python sheet.py PASTA_out DESTINO"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
src, dst = sys.argv[1:3]; N = [('hype', 'Hype'), ('hand', 'In-Her-Hand'), ('neon', 'Neon'), ('candle', 'Green-Candle'), ('node', 'New-Node'), ('psst', 'Psst'), ('pop', 'Pop'), ('moon', 'Minimal')]
F = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(src)), 'bc700.ttf'), 44)
for fmt, word, c, w, h in (('sq', 'Square', 4, 600, 600), ('wd', 'Wide', 2, 960, 540)):
    P = 24; W = Image.new('RGB', (c * (w + P) + P, -(-len(N) // c) * (h + P + 62) + P), '#0b0d16'); d = ImageDraw.Draw(W)
    for i, (k, t) in enumerate(N):
        im = Image.open(f'{src}/{k}-{fmt}.jpg').convert('RGB'); im.save(f'{dst}/NEXORA-Buy-{i + 1}-{t}-{word}.jpg', quality=91, subsampling=0, optimize=True, progressive=True)
        x, y = P + i % c * (w + P), P + i // c * (h + P + 62); d.text((x + 2, y + 2), f'{i + 1}', font=F, fill='white'); d.text((x + 42, y + 2), t.replace('-', ' '), font=F, fill='#7f8bb5'); W.paste(im.resize((w, h), Image.LANCZOS), (x, y + 58))
    W.save(f'{dst}/Choose-{word}.jpg', quality=88, optimize=True)
