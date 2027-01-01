# the same six images in PNG, each under 1 MB (the noisy poster of C goes at 1000 x 1000), and one zip
import os, zipfile
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)) + '/'; os.makedirs(H + 'PNG', exist_ok=True); out = []
for k, n in (('A', 'Alpha-Hunter'), ('B', 'Leave-Tracks'), ('C', 'Detective')):
    for s, t in ((1, 'Square-1x1'), (2, 'Banner-14x1')):
        im = Image.open(H + f'w/{k}{s}.png').convert('RGB'); f = H + f'PNG/NEXORA-{k}-{n}-{t}.png'
        if (k, s) == ('C', 1): im = im.resize((1000, 1000), Image.LANCZOS)
        im.save(f, optimize=True); b = os.path.getsize(f); assert b < 1_000_000, (f, b); print(os.path.basename(f), im.size, b // 1000, 'KB'); out.append(f)
with zipfile.ZipFile(H + 'NEXORA-Paparazzi-Ad-PNG.zip', 'w', zipfile.ZIP_STORED) as z:
    for f in out + [H + 'FORM.txt']:
        d = open(f).read().replace('.jpg', '.png') if f.endswith('.txt') else open(f, 'rb').read(); z.writestr('NEXORA-Paparazzi-Ad-PNG/' + os.path.basename(f), d)
print(os.path.getsize(H + 'NEXORA-Paparazzi-Ad-PNG.zip') // 1000, 'KB')
