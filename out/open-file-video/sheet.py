"""python3 sheet.py OUT.jpg COLS WIDTH CLIP… → a contact sheet of $NXV_WORK/look/CLIP_*.jpg"""
import glob, os, re, sys
from PIL import Image
W = os.environ['NXV_WORK']; o, c, w, *N = sys.argv[1:]; c, w = int(c), int(w)
F = [f for n in N for f in sorted(glob.glob(f'{W}/look/{n}_*.jpg'), key=lambda f: float(re.findall(r'_([\d.]+)\.jpg', f)[0]))]; I = [Image.open(f) for f in F]; I = [i.resize((w, i.height * w // i.width)) for i in I]; h = max(i.height for i in I)
a = Image.new('RGB', (w * c, h * -(-len(I) // c)))
for k, i in enumerate(I): a.paste(i, (k % c * w, k // c * h))
a.save(o, quality=82); print([os.path.basename(f)[:-4] for f in F])
