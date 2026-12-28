"""python3 sheet.py SAIDA.jpg [colunas]  → uma folha com os quadros de prev/ (para conferir)"""
import glob, sys
from PIL import Image, ImageDraw
F = sorted(glob.glob('prev/*.png'), key=lambda f: float(f[5:-4])); n = int(sys.argv[2]) if len(sys.argv) > 2 else 3; w, h = 1920 // n, 1080 // n
im = Image.new('RGB', (w * n, h * -(-len(F) // n)))
for i, f in enumerate(F):
    x = Image.open(f).convert('RGB').resize((w, h), Image.LANCZOS); ImageDraw.Draw(x).text((6, 4), f[5:-4], fill=(255, 255, 0)); im.paste(x, (i % n * w, i // n * h))
im.save(sys.argv[1], quality=88)
