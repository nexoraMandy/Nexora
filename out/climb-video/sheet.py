"""python3 sheet.py DIR OUT.jpg [columns]   the stills of DIR on one sheet, in the order of the time"""
import sys, pathlib
from PIL import Image, ImageDraw
P = sorted(pathlib.Path(sys.argv[1]).glob('*.jpg'), key=lambda p: float(p.stem.lstrip('b'))); C = int(sys.argv[3]) if len(sys.argv) > 3 else 4; w, h = 1920 // C, 1080 // C; S = Image.new('RGB', (w * C, h * ((len(P) + C - 1) // C)))
for i, p in enumerate(P): m = Image.open(p).resize((w - 4, h - 4), Image.LANCZOS); ImageDraw.Draw(m).text((6, 4), p.stem, fill='#f0f'); S.paste(m, (i % C * w, i // C * h))
S.save(sys.argv[2], quality=88)
