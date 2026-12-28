"""The drawn pictures of the openings (shot.js) → the pictures the stage of the films uses (out/mandy-intro/stage.js: her()). The same finish as the clips of the page (site/noir.py): the overcoat is black again (cloth), and the grain of the render, different in every picture, goes (each point is averaged with the pictures next to it where they say the same), and black is black: the curve of the film lifts it a little (2 of 255 on her, 6 on the picture of the flame, which is added to the room and showed its straight edge on a telephone).
    NXV_WORK=<where shot.js wrote> TO=<folder of the films> python3 opening/finish.py open match match-flame      → $TO/clips/<scene>/0000.webp …
A scene that begins later than the film (the match is dark until the first beat) gets empty pictures before it."""
import glob, os, sys
import cv2, numpy as np
from multiprocessing import Pool
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../site')
import noir
S, T = os.environ['NXV_WORK'] + '/clips', os.environ['TO'] + '/clips'


def read(p):
    """premultiplied, 0…1"""
    a = np.asarray(Image.open(p).convert('RGBA')).astype(np.float32) / 255; a[..., :3] *= a[..., 3:]; return a


black = lambda c, p: np.maximum(c - p, 0) / (1 - p)


def one(q):
    k, i, P = q; a = read(P[i]); s, w = a.copy(), np.ones((*a.shape[:2], 1), np.float32)
    if k != 'match-flame':                                                              # a flame is never the same twice
        for j in (i - 2, i - 1, i + 1, i + 2):
            if j in P: b = read(P[j]); m = np.clip(1.6 - cv2.GaussianBlur(np.abs(b - a).max(-1), (5, 5), 0) * 255 / 5, 0, 1)[..., None] * (.9 if abs(i - j) == 1 else .6); s += b * m; w += m
    s /= w; s[..., :3] = black(s[..., :3], a[0, 0, :3] if k == 'match-flame' else 2 / 255 * s[..., 3:]); c = s[..., :3] / np.maximum(s[..., 3:], 1e-3) * (s[..., 3:] > 0); c = noir.cloth(c.astype(np.float32)) if k != 'match-flame' else c
    Image.fromarray((np.clip(np.dstack([c, s[..., 3:]]), 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(f'{T}/{k}/{i:04d}.webp', quality=95, method=2); return i


if __name__ == '__main__':
    cv2.setNumThreads(1)
    for k in sys.argv[1:]:
        P = {int(os.path.basename(f)[:4]): f for f in glob.glob(f'{S}/{k}/[0-9]*.webp')}; os.makedirs(f'{T}/{k}', exist_ok=True); [os.remove(f) for f in glob.glob(f'{T}/{k}/*.webp')]; a, z = min(P), max(P); gone = [i for i in range(a, z + 1) if i not in P]
        if gone: print(k, 'missing', gone[:12])
        size = Image.open(P[a]).size; [Image.new('RGBA', size).save(f'{T}/{k}/{i:04d}.webp', lossless=True) for i in range(a)]
        with Pool(int(os.environ.get('NP', 4))) as p: n = sum(1 for _ in p.imap_unordered(one, [(k, i, P) for i in P], chunksize=4))
        print(k, n, 'pictures,', a, 'empty before them, to', z, size, flush=True)
