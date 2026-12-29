"""Judges her eyes. The spark must be the lamp: carried from one side of her to the other, it crosses the iris, in both eyes alike. The white must be a ball: darker under the lid than in its middle. The iris must be dark and brown, never red.
And in the takes the iris must stay where it looks while the lids move over it, both eyes together.
NXV_WORK=… BENCH=… python3 eyelook.py FOLDER draw [pose …]   (about 40 s; without `draw`, only judges)   ·   python3 eyelook.py takes   (iris.json against the lids, at once)"""
import cv2, json, os, subprocess, sys, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); B = os.environ.get('BENCH') or D; bad = 0


def curves(b, k, n=1): J = json.load(open(b + '/lash.json')); return np.fromfile(b + '/lash.bin', '<u2').reshape(-1, 92, 2)[J[k][0]:J[k][0] + n] / 65535.


def asked(k, n):
    """how far up or down the score told her to look, picture by picture: when she looks up her lids open too, and that is not the iris being dragged by them"""
    import acting; from perform import play; from acting import SHOTS, VO; o = play(SHOTS[k], VO); return np.asarray(o['ay'])[:n, None]


def takes(b=D):
    """how much each iris goes up and down with its lids (1: as if it were glued to them), and how far apart the two eyes look"""
    global bad; I, P = json.load(open(os.environ.get('IRIS', b + '/iris.json'))), json.load(open(b + '/poses.json'))['q']
    for k in P:
        n = len(P[k]['f']); q = curves(b, k, n); a, c = [], []
        for e, s in enumerate(('', 'b')):
            i = np.array(I[k + s])[:, :2] - (q[:, e * 46] + q[:, e * 46 + 12]) / 2; o = np.linalg.norm(q[:, e * 46 + 6] - q[:, e * 46 + 19], axis=1) / np.linalg.norm(q[:, e * 46] - q[:, e * 46 + 12], axis=1); i = i * 1024 / 37.6; see = o > .20; a.append(i); w = asked(k, n); z = np.c_[np.ones(n), w][see]; h = i[see, 1] - z @ np.linalg.lstsq(z, i[see, 1], rcond=None)[0]; m = ((q[:, e * 46 + 6] + q[:, e * 46 + 19]) / 2 - (q[:, e * 46] + q[:, e * 46 + 12]) / 2)[see, 1] * 1024 / 37.6; m = m - z @ np.linalg.lstsq(z, m, rcond=None)[0]; c.append((h @ m) / (m @ m))
        d = a[0] - a[1]; t = np.mean([np.abs(x[2:] - 2 * x[1:-1] + x[:-2]).mean() for x in a]); ok = max(c) < .5 and d.std(0).max() < .06; bad += not ok; print(f'{k:8s} goes with the lid {c[0]:+.2f} {c[1]:+.2f}   the two eyes apart {d[:, 0].std():.3f} {d[:, 1].std():.3f} of an iris   tremble {t:.4f}   {"OK" if ok else "NO"}')


def main(O, names, draw):
    global bad; LAMP = {'l': [-8, 5, 13], 'r': [8, 5, 13]}
    if draw:
        J = [dict(k=k, near=[1.0, s * .85, .44], lp=LAMP[p], gr=0, vg=0, sp=0, nohat=1, n=f'{k}_{e}{p}') for k in names for e, s in (('L', -1), ('R', 1)) for p in 'lr']; P = [subprocess.Popen(['node', D + '/shots.js', O, *map(json.dumps, J[i::4])], env={**os.environ, 'SC': '.6', 'N': '4', 'WAIT': '90000'}, stdout=subprocess.DEVNULL) for i in range(4)]
        if any([p.wait() for p in P]): sys.exit(1)
    I = json.load(open(B + '/iris.json'))
    for k in names:
        out = []
        for e, (s, x) in enumerate((('', -.85), ('b', .85))):
            q, r = curves(B, k)[0][e * 46:e * 46 + 26], I[k + s][0]; px = lambda u: np.stack([((np.asarray(u)[..., 0] - .5) * 5.6 - x) * 1080 + 960, 540 - ((np.asarray(u)[..., 1] - .5) * 5.6 - .331 - .44) * 1080], -1); c, R = px(r[:2]), .0367 * 5.6 * 1080
            for p in 'lr':
                im = cv2.GaussianBlur(cv2.imread(f'{O}/{k}_{"LR"[e]}{p}.jpg').astype(np.float32), (0, 0), 2); m = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(np.r_[px(q[:13]), px(q[13:26])[::-1]])], 1); Y, X = np.mgrid[:im.shape[0], :im.shape[1]]; d = np.hypot(X - c[0], Y - c[1]) / R; lum = im.mean(-1); h = (m > 0) & (d < 1.05) & (lum > 200); sp = np.array([(X[h].mean() - c[0]) / R, (c[1] - Y[h].mean()) / R]) if h.sum() > 40 else np.array([np.nan] * 2)
                ring = (m > 0) & (d > .5) & (d < .9) & (Y > c[1]) & (lum < 170); wh = (m > 0) & (d > 1.15) & (np.abs(X - c[0]) < 1.9 * R); up = np.interp(X[0], *np.array(sorted(px(q[:13]).tolist())).T)[None]; lo = np.interp(X[0], *np.array(sorted(px(q[13:26]).tolist())).T)[None]; v = (Y - up) / (lo - up + 1e-6); top, mid = np.median(lum[wh & (v > .18) & (v < .34)]), np.median(lum[wh & (v > .5) & (v < .75)]); out.append((sp, im[ring].mean(0), top / mid, im[ring].mean()))
        (a, *_), (b, *_), (c_, *_), (d_, *_) = out; go = [b[0] - a[0], d_[0] - c_[0]]; col = np.mean([o[1] for o in out], 0); hue = col[2] / max(1, col[1]); sh = np.nanmean([o[2] for o in out]); lv = np.mean([o[3] for o in out]); alike = abs(go[0] - go[1]); ok = min(go) > .3 and alike < .25 and sh < .75 and hue < 2.2 and lv < 80; bad += not ok
        print(f'{k:8s} spark goes across {go[0]:+.2f} {go[1]:+.2f} of an iris   white under the lid {sh:.2f} of its middle   iris {lv:.0f} of 255, red/green {hue:.2f}   {"OK" if ok else "NO"}')


if __name__ == '__main__': takes() if sys.argv[1] == 'takes' else main(sys.argv[1], [a for a in sys.argv[2:] if a != 'draw'] or ['cold', 'm_scan', 'm_brow'], 'draw' in sys.argv); sys.exit(bad > 0)
