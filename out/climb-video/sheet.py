"""python3 sheet.py 0,1,2 → prev/sheet.jpg (the frames of rec.js preview, three per row)"""
import sys, os
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prev'); T = [f'{float(x):.2f}' for x in sys.argv[1].split(',')]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 3; w = 1920 // n; h = w * 9 // 16
o = Image.new('RGB', (w * n, h * -(-len(T) // n)))
for i, t in enumerate(T): o.paste(Image.open(f'{D}/{t}.jpg').resize((w, h), Image.LANCZOS), (i % n * w, i // n * h))
o.save(f'{D}/sheet.jpg', quality=88)
