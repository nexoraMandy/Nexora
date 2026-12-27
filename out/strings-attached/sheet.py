"""python3 sheet.py OUT.jpg [columns] t1 t2 … → the frames of $NXV_WORK/prev side by side"""
import os, sys
from PIL import Image
W = os.environ['NXV_WORK'] + '/prev/'; c = int(sys.argv[2]); T = sys.argv[3:]; w, h = (960, 540) if c < 3 else (640, 360); o = Image.new('RGB', (c * w, -(-len(T) // c) * h))
for i, t in enumerate(T): o.paste(Image.open(f'{W}{float(t):05.2f}.jpg').resize((w, h), Image.LANCZOS), ((i % c) * w, i // c * h))
o.save(sys.argv[1], quality=90)
