"""python3 sheet.py OUT  →  the previews side by side"""
import glob, sys
from PIL import Image
F = sorted(glob.glob('prev/*.png'), key=lambda f: float(f[5:-4])); n = (len(F) + 3) // 4; W = Image.new('RGB', (4 * 640, n * 360))
for i, f in enumerate(F): W.paste(Image.open(f).convert('RGB').resize((636, 358)), ((i % 4) * 640, (i // 4) * 360))
W.save(sys.argv[1])
