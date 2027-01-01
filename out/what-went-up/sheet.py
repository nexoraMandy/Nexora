"""python3 sheet.py DIR OUT.jpg [columns] [width]   the single pictures of rec.js preview on one sheet"""
import glob, sys; from PIL import Image
F = sorted(glob.glob(sys.argv[1] + '/*.jpg')); n = int(sys.argv[3]) if len(sys.argv) > 3 else 3; w = int(sys.argv[4]) if len(sys.argv) > 4 else 860; h = w * 9 // 16; o = Image.new('RGB', (n * w, -(-len(F) // n) * h))
for i, f in enumerate(F): o.paste(Image.open(f).resize((w, h), Image.LANCZOS), (i % n * w, i // n * h))
o.save(sys.argv[2], quality=90)
