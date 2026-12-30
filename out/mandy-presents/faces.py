"""Her face, picture by picture, with the engine of the films (../mandy-3d/face.py) and nothing of the detective: no lipstick, no greys, no cold.
    PIC=b12 python3 faces.py gen i n [step]        the pictures of the shots of this photo → $NXV_WORK/raw/<shot>/0000.png   (step: one in each so many, to look at first)
    KEYS=FILE … gen i n                            only the faces keys.py chose
    python3 faces.py lab OUT.jpg 'dict(smile=1.)' …"""
import os, sys, numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.environ['KIT3']); W = os.environ['NXV_WORK']; av = sys.argv; sys.argv = av[:1]
import importlib.util
_s = importlib.util.spec_from_file_location('kitface', os.environ['KIT3'] + '/face.py'); K = importlib.util.module_from_spec(_s); _s.loader.exec_module(K); sys.argv = av
RG = (705, 600, 1060); K.f18.RIG['N'] = RG; K.RIG['N'] = RG


class N(K.Face):
    def paint(s, im, p): return im
    def hairs(s, im, p): return im


if __name__ == '__main__':
    if av[1] == 'lab':
        L = N('N'); P = [eval(x) for x in av[3:]]; n = min(4, len(P)); o = Image.new('RGB', (560 * n, 560 * -(-len(P) // n)))
        for i, m in enumerate(P): o.paste(Image.fromarray((L.frame(m) * 255).astype(np.uint8)).crop((200, 170, 824, 794)).resize((560, 560), 3), (i % n * 560, i // n * 560))
        o.save(av[2], quality=93)
    if av[1] == 'gen':
        sys.path.insert(0, os.environ.get('ACT', os.path.dirname(os.path.abspath(__file__)))); import act; i, n = int(av[2]), int(av[3]); st = int(av[4]) if len(av) > 4 else 1; L = N('N'); S = {}; os.makedirs(W + '/raw', exist_ok=True)
        J = ([('rest', 0)] if i == 0 else []) + [(k, f) for k in act.SHOTS if act.SHOTS[k]['pic'] == os.environ['PIC'] and k in os.environ.get('ONLY', ' '.join(act.SHOTS)).split() for f in range(0, act.count(k), st)][i::n]
        if os.environ.get('LIST'): J = [(q.split()[0], int(q.split()[1])) for q in open(os.environ['LIST'])][i::n]             # only these, again, into $NXV_WORK/again
        if os.environ.get('KEYS'): J = ([('rest', 0)] if i == 0 else []) + [(q.split()[0], int(q.split()[1])) for q in open(os.environ['KEYS']) if q.split()[2] == os.environ['PIC']][i::n]                                # the ones keys.py chose, into raw/
        for k, f in J:
            p = f'{W}/raw/rest' if k == 'rest' else f"{W}/{'again' if os.environ.get('LIST') else 'raw'}/{k}/{f:04d}"
            if os.path.exists(p + '.npy'): continue
            os.makedirs(os.path.dirname(p), exist_ok=True)
            if k != 'rest' and k not in S: S[k] = act.play(k)
            im = L.frame({} if k == 'rest' else act.frame(S[k], f)); cv2.imwrite(p + '.png', (im[..., ::-1] * 255 + .5).clip(0, 255).astype(np.uint8)); np.save(p + '.npy', L.pts)
