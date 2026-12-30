"""Stills of a folder in one picture.   python3 sheet.py DIR OUT.jpg [columns] [width]"""
import sys, pathlib
from PIL import Image
f = sorted(pathlib.Path(sys.argv[1]).glob('*.jpg')); n = int(sys.argv[3]) if len(sys.argv) > 3 else 3; w = int(sys.argv[4]) if len(sys.argv) > 4 else 640; h = w * 9 // 16; o = Image.new('RGB', (n * w, -(-len(f) // n) * h))
for i, p in enumerate(f): o.paste(Image.open(p).resize((w, h), Image.LANCZOS), (i % n * w, i // n * h))
o.save(sys.argv[2], quality=88)
