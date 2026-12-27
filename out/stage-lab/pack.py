"""python pack.py PASTA_COM_EXR   (rodar na pasta do laboratório, com f/ das poses): faz assets/stage/ e data/stage3d.json, o que o site usa (scripts/stage3d.py).
D.exr = o cenário sem ela, W.exr = o cenário largo, <pose>.exr = o pedaço do chão com a sombra de cada pose. Janelas em pixels da foto dela (732 x 1100)."""
import sys, os, glob, json, hashlib, cv2, numpy as np
from io import BytesIO
from PIL import Image
from dev import exr, tone, contact
G = sys.argv[1]; ROOT = os.environ.get('NXROOT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); OUT = ROOT + '/assets/stage/'
os.makedirs(OUT, exist_ok=True); [os.remove(f) for f in glob.glob(OUT + '*.*')]
rng = np.random.default_rng(3); POSES = ['wave', 'present', 'count', 'point', 'arms_crossed', 'finger_up', 'invite', 'idle']


def edge(h, w, n):                                                                       # soft edges: l, r, t, b in pixels
    a = np.ones((h, w), np.float32); ss = lambda k: (lambda t: t * t * (3 - 2 * t))(np.linspace(0, 1, k)); l, r, t, b = n
    if l: a[:, :l] *= ss(l)[None]
    if r: a[:, -r:] *= ss(r)[None, ::-1]
    if t: a[:t] *= ss(t)[:, None]
    if b: a[-b:] *= ss(b)[::-1, None]
    return a
def save(name, im, a, box, q):
    im = np.clip(im + rng.normal(0, .0042, im.shape[:2])[..., None], 0, 1); px = np.dstack([im[..., ::-1], a]) if a is not None else im[..., ::-1]; I = Image.fromarray((px * 255 + .5).astype(np.uint8)); o = {'b': [round(v, 1) for v in box]}
    for ext, kw in (('avif', dict(format='AVIF', quality=q, subsampling='4:4:4', speed=3)), ('webp', dict(format='WEBP', quality=min(96, q + 8), method=6))):
        b = BytesIO(); I.save(b, **kw); f = f'{name}.{hashlib.sha1(b.getvalue()).hexdigest()[:8]}.{ext}'; open(OUT + f, 'wb').write(b.getvalue()); o['av' if ext == 'avif' else 'webp'] = '/assets/stage/' + f
        print(name, ext, I.size, len(b.getvalue()) // 1024, 'KB')
    return o


D = tone(exr(G + '/D.exr')); W = tone(exr(G + '/W.exr')); k = .7; X, Y = -620, -900
o = {'w': save('w', W, None, (-900, -1500, 5500, 3900), 84), 'd': save('d', D, edge(*D.shape[:2], (60, 90, 60, 60)), (X, Y, D.shape[1] / k, D.shape[0] / k), 84), 'p': {}}
px, py = -200, 940
for p in POSES:
    if not os.path.exists(f'{G}/{p}.exr'): print('falta', p); continue
    F = tone(exr(f'{G}/{p}.exr')); a = cv2.imread(f'f/{p}_rgba.png', -1)[..., 3].astype(np.float32) / 255; F = contact(F, a, px, py, k); h, w = F.shape[:2]; x0, y0 = round((px - X) * k), round((py - Y) * k); B = D[y0:y0 + h, x0:x0 + w]
    d = cv2.GaussianBlur(np.abs(F - B).max(-1), (0, 0), 5) > .012; ys, xs = np.where(d); m = 26; l, r, t, b = max(0, xs.min() - m), min(w, xs.max() + m), max(0, ys.min() - m), min(h, ys.max() + m); C = F[t:b, l:r]
    o['p'][p] = save(p, C, edge(*C.shape[:2], (22, 22, 14, 22)), (px + l / k, py + t / k, (r - l) / k, (b - t) / k), 84)
# the left edge of her figure, every 25 lines, over all the poses: the menu's words stay clear of it
A = np.max([cv2.imread(f'f/{p}_rgba.png', -1)[:, :731, 3] for p in POSES], 0) > 90; o['l'] = [[y, int(np.where(A[y:y + 25].any(0))[0].min())] for y in range(0, 700, 25)]
json.dump(o, open(ROOT + '/data/stage3d.json', 'w'), separators=(',', ':')); print('total avif', sum(os.path.getsize(f) for f in glob.glob(OUT + '*.avif')) // 1024, 'KB')
