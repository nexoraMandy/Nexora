"""Is her skin in the tone of the old Mandy (28/12/2026, the owner: "A Mandy ficou muito branca, deixe o tom de pele dela igual a da antiga")? The clips of the page of today are the scale: the same places of the face, the same gestures, at the same moments.
python3 skintone.py FOLDER   (FOLDER: the clips of noir.py, c-NAME.avc.*.mp4; without it, site/pronto) → for every light, the colour of the old skin and of the new; how the light is shared out over the face. Fails when a colour strays by more than 10 of 255, or the middle light by more than 15"""
import glob, os, sys, cv2, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); OLD = D + '/../../assets/noir'; Y = np.array([.2126, .7152, .0722]); BOX = (300, 262, 418, 388); AT = [(k, f) for k in ('idle1', 'talk1', 'talk2', 'talk3', 'point_l', 'read') for f in (6, 40, 90)]


def skin(d):
    o = []
    for k, f in AT:
        p = glob.glob(f'{d}/c-{k}.avc.*.mp4')
        if not p: continue
        c = cv2.VideoCapture(p[0]); c.set(1, min(f, int(c.get(7)) - 1)); ok, a = c.read()
        if ok: a = a[BOX[1]:BOX[3], BOX[0]:BOX[2], ::-1].astype(np.float32).reshape(-1, 3); r, g, b = a.T; o.append(a[(r < 1.75 * g + 4) & (a.max(1) > 40)])          # not her lips, not her hair
    return np.concatenate(o)


if __name__ == '__main__':
    a, b = skin(OLD), skin(sys.argv[1] if len(sys.argv) > 1 else D + '/site/pronto'); la, lb = a @ Y, b @ Y; bad = 0; q = [5, 15, 30, 50, 70, 85, 95]; pa, pb = np.percentile(la, q), np.percentile(lb, q); print('light, darkest to lightest:  old', pa.round().astype(int).tolist(), '  new', pb.round().astype(int).tolist()); bad += abs(pa[3] - pb[3]) > 15
    for t in range(60, 240, 20):
        u, v = np.median(a[np.abs(la - t) < 8], 0), np.median(b[np.abs(lb - t) < 8], 0); e = np.abs(u - v).max(); bad += e > 10; print(f'light {t:3d}   old {u.astype(int).tolist()}   new {v.astype(int).tolist()}   {e:4.1f}   {"OK" if e <= 10 else "NO"}')
    sys.exit(int(bad > 0))
