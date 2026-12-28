"""Stage 10: from the pictures of loop.js to the small clips of the page, OUTSIDE THE SITE: everything goes to a folder of its own (NOIR, by default $NXV_WORK/noir) until the owner says it may go to the page.
    NXV_WORK=… python3 site/noir.py [idle1 no …]      the same finish as scripts/mandy_noir.py (same size, same three kinds of file, every clip tied to one and the same picture), without the two repairs the old model needed:
the middle tones are not lifted (her eyes can be read now, and it turned the coat brown), and the corner of the collar is not painted over. Over the warm wall of the page the wool still read as grey: its dark tones go down (cloth()), and the coat is black again, told by its edges"""
import json, os, sys
import cv2, numpy as np
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / 'scripts'), str(R / 'out/mandy-3d/site')]
import mandy_noir as N
N.OUT = Path(os.environ.get('NOIR') or os.environ['NXV_WORK'] + '/noir'); N.OUT.mkdir(parents=True, exist_ok=True); N.MAN = N.OUT / 'mandy_noir.json'; N.SITE = R / 'out/mandy-3d/site'
N.lift = lambda c: 1.


def cloth(c):
    """the black of the overcoat (the owner's rule): only what is below her chin, dark and without colour of its own. Gloves, props, the red and the gold on her edges stay as they are"""
    h, w = c.shape[:2]; y = N.sm(np.arange(h, dtype=np.float32) / h, .50, .57)[:, None]; v = c[..., :3].max(-1); q = c[..., 0] / np.maximum(c[..., 1], .004); k = y * (1 - N.sm(q, 1.55, 1.95)) * (1 - N.sm(v, .26, .46)); return c * (1 - DARK * cv2.GaussianBlur(k.astype(np.float32), (0, 0), 1.6))[..., None]


DARK = .58; N.wool = cloth


class Root(type(R)):
    """mandy_noir.clip() reads the size of what it has just written from the site: here it is in the folder"""
    def __truediv__(s, o): return N.OUT / o[len('assets/noir/'):] if str(o).startswith('assets/noir/') else R / o


N.ROOT = Root(R)
def one(k):
    import acting; n, want = len(N.frames(k)), int(round(acting.LEN[k] * 30)); assert abs(n - want) < 2, (k, n, want); return k, N.clip(k, N.frame(N.frames('idle1')[0]))


def main(names):
    """as mandy_noir.main(), several clips at a time"""
    import acting; from multiprocessing import Pool; ks = names or [k for k in acting.SHOTS if k != 'mouths']; man = json.loads(N.MAN.read_text()) if N.MAN.exists() else {'c': {}, 'm': {}}; base = N.frame(N.frames('idle1')[0])
    with Pool(int(os.environ.get('NP', 3))) as p:
        for k, r in p.imap_unordered(one, [k for k in ks if not (os.environ.get('KEEP') and k in man['c'])]): man['c'][k] = r; N.MAN.write_text(json.dumps(man))          # KEEP=1: go on from where it stopped
    for i, (q, t) in N.STILL.items():
        if q in ks: man['m'][str(i)] = N.save(N.still(base if t == 0 else N.frame(N.frames(q)[int(t * 30)])), f'm{i}', 'webp')
    N.write(man, acting)


if __name__ == '__main__': main(sys.argv[1:])
