"""Judges her hair, from drawings of the bench. It must stay black, but with its locks to be seen; the edge by the face must be soft, not a cut; nothing of her neck or her face may show through or behind it; the fringe must let the forehead show between its locks.
NXV_WORK=… BENCH=… python3 hairlook.py FOLDER [draw]   (about 30 s; without `draw`, only judges)"""
import cv2, json, os, subprocess, sys, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); H, W = 648, 1152; bad = 0
X = lambda x, w=6.4, c=0.: int(round((x - c) / w * H + W / 2)); Y = lambda y, w=6.4, c=-.2: int(round(H / 2 - (y - c) / w * H))          # a point of the plane of her face in a picture `w` units high


def main(O, draw):
    global bad; J = [dict(k='cold', v='face', l='flat', gr=0, vg=0, sp=0, n='flat'), dict(k='cold', v='face', gr=0, vg=0, sp=0, n='desk'), dict(k='cold', near=[2.6, 0, .9, 0, -.30], nohat=1, l='flat', gr=0, vg=0, sp=0, n='fringe'), *[dict(k='cold', eye=[x, .1, -1], to=[0, -.5, -1.2], fov=9, gr=0, vg=0, sp=0, n=f'back{i}') for i, x in enumerate((-.9, 0, .9))]]
    if draw:
        P = [subprocess.Popen(['node', D + '/shots.js', O, *map(json.dumps, J[i::3])], env={**os.environ, 'SC': '.6', 'N': '5', 'WAIT': '90000'}, stdout=subprocess.DEVNULL) for i in range(3)]
        if any([p.wait() for p in P]): sys.exit(1)
    I = {j['n']: cv2.resize(cv2.imread(f'{O}/{j["n"]}.jpg'), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) for j in J}; L = {k: v.mean(-1) for k, v in I.items()}; say = lambda t, ok: (print(f'{t:92s}{"OK" if ok else "NO"}'), ok)[1]
    # black, and its locks: the sides of the fall, under the light of the desk and under the flat one
    a = np.r_[*[L['desk'][Y(.6):Y(-1.9), X(s):X(s + .9)].ravel() for s in (-3.0, 2.1)]]; f = [L['flat'][Y(.2):Y(-1.6), X(s):X(s + .9)] for s in (-3.0, 2.1)]; g = [cv2.GaussianBlur(q, (0, 0), 1.5) for q in f]; lock = np.mean([(q - cv2.GaussianBlur(q, (0, 0), 14)).std(1).mean() / q.mean() for q in g]); low = np.mean([np.median(L['flat'][Y(-.4):Y(-1.4), X(s):X(s + .9)]) for s in (-3.0, 2.1)])
    bad += not say(f'black: middle {np.median(a):3.0f} of 255   locks {lock:.2f} of its light   half way down it still gives {low:3.0f}', np.median(a) < 42 and lock > .07 and low > 12)
    # the edge by the face: the steepest step from one pixel to the next, row by row. A cut takes half of the light away at once
    w = []
    for r in range(Y(.1), Y(-1.7), 3):
        for sd in (-1, 1): q = L['flat'][r, X(sd * .4):X(sd * 2.6):sd]; w.append(-np.diff(q).min() / np.median(q[:40]))
    bad += not say(f'the edge by the face: in one pixel the light falls by {np.median(w):.2f}, at the worst places by {np.percentile(w, 90):.2f}', np.percentile(w, 90) < .25)
    # from behind: only hair, hat and coat
    skin = []
    for i in range(3):
        n, _, st, _ = cv2.connectedComponentsWithStats(((L[f'back{i}'] > 100) & (I[f'back{i}'][..., 2] - I[f'back{i}'][..., 0] < 110)).astype(np.uint8)); skin.append(int(sum(q[4] for q in st[1:] if q[1] + q[3] < H - 2 and q[1] > H * .3 and q[4] > 14)))          # what goes down to the foot of the picture is the lit edge of the collar; some thirty points are the golden outline of the hair
    bad += not say(f'from behind, points of bare skin: {skin}', max(skin) < 40)
    # the fringe: how many times the forehead shows between the locks, a little above their ends
    b = cv2.GaussianBlur(L['fringe'], (0, 0), 1.5)[Y(1.32, 2.6, 1.0):Y(1.12, 2.6, 1.0), X(-1.3, 2.6):X(1.3, 2.6)] > 70; n = 0
    for q in b[::4]: d = np.diff(np.r_[0, q.astype(int), 0]); u, v = np.where(d > 0)[0], np.where(d < 0)[0]; n = max(n, int(((v - u) > 9).sum()))
    bad += not say(f'the fringe lets the forehead show in {n} places', n >= 2)


if __name__ == '__main__': main(sys.argv[1], 'draw' in sys.argv); sys.exit(bad > 0)
