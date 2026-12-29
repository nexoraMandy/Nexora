"""The real cards of the site (cap.js), ready for the stage: rounded corners, the map without its buttons, each bubble of the map cut out by itself.   python3 assets.py FOLDER_OF_THE_CAPTURES"""
import json, os, sys, numpy as np, cv2
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__)); C = sys.argv[1]; O = D + '/img'; os.makedirs(O, exist_ok=True); info = {}
def round_(i, r, w):
    z = 4; m = Image.new('L', (i.width * z // 2, i.height * z // 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), r * z // 2, fill=255); i = i.convert('RGBA'); i.putalpha(m.resize(i.size, 3)); return i.resize((w, round(i.height * w / i.width)), 3) if w else i
def save(i, n): i.save(f'{O}/{n}.webp', quality=95, method=5); info[n] = [i.width, i.height]
for n in ('th1', 'th2', 'th3', 'dev2', 'dev2-0', 'call', 'call-0', 'flag'): save(round_(Image.open(f'{C}/c-{n}.png'), 18 * 4, 1250), n)
for n in ('thesis', 'dev', 'calls', 'flag'): save(round_(Image.open(f'{C}/h-{n}.png'), 12 * 4, 1250), 'tab-' + n)
M = json.load(open(C + '/map66.json')); f = M['f']; im = Image.open(C + '/map66.png').convert('RGB'); save(im.crop((0, 4 * 60, im.width, 4 * 636)), 'map'); info['map-top'] = 60
B = {}
for n, x, y, w in M['g']:
    g = ''.join(c for c in n if c.isalnum()); X, Y = (x - f[0]) * 4, (y - f[1]) * 4; B[n] = [round(X / 4, 1), round(Y / 4, 1)]
json.dump(dict(size=info, at=B), open(D + '/img/info.json', 'w')); print(info)
