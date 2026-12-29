"""python3 sheet.py FILME SAIDA.jpg [colunas]  → uma folha com os quadros de prev_FILME/ (para conferir)"""
import glob, os, sys
from PIL import Image, ImageDraw
F = sorted(glob.glob(f'prev_{sys.argv[1]}/*.jpg'), key=lambda f: float(os.path.basename(f)[:-4])); n = int(sys.argv[3]) if len(sys.argv) > 3 else 3; w, h = 1920 // n, 1080 // n
im = Image.new('RGB', (w * n, h * -(-len(F) // n)))
for i, f in enumerate(F):
    x = Image.open(f).convert('RGB').resize((w, h), Image.LANCZOS); ImageDraw.Draw(x).text((6, 4), os.path.basename(f)[:-4], fill=(255, 255, 0)); im.paste(x, (i % n * w, i // n * h))
im.save(sys.argv[2], quality=88)
