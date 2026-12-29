"""Where her face ends (28/12/2026, the owner, about her chin on the page: "O queixo está todo bugado", "muito feio"). Her face used to be cut out by its relief, which is coarse there: a strip of the neck of
the photograph stayed on both sides and the bottom was closed with an arc, so that her chin came out wide and flat. Every picture already has its 203 points; the ones that run along the jaw are the cut.
    python3 jaw.py [take …] → jaw.bin, jaw.json (in BENCH, or here)   for every frame of a take, 32 points from one temple, under the chin, to the other (0…65535 of the picture, y up)"""
import glob, json, os, sys; [os.environ.setdefault(k, '1') for k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS')]
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.ndimage import gaussian_filter1d as calm
D = os.path.dirname(os.path.abspath(__file__)); W = os.environ['NXV_WORK']; B = os.environ.get('BENCH', D); LINE, N = np.arange(109, 144), 32
SLIM = float(os.environ.get('SLIM', .16))                       # her hair covers her cheeks but not her jaw, so the jaw of the photograph read as wide and flat: it is drawn in towards the chin
sm = lambda x, a, b: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))


def line(take):
    n = len(glob.glob(f'{W}/tex/{take}/*.jpg')); have = [i for i in range(n) if os.path.exists(f'{W}/raw/{take}/{i:04d}.npy')]; A = np.stack([np.load(f'{W}/raw/{take}/{i:04d}.npy').astype(np.float64) for i in have])
    A = np.stack([np.interp(np.arange(n), have, v) for v in A.reshape(len(have), -1).T], 1).reshape(n, -1, 2)
    if n > 8:                                                                       # the head keeps its pace, the line its calm: what the points tremble on their own is taken out, the way of the jaw stays
        still = np.r_[12:24, 36:48, 48:49, 66:67, 187:195, 199:203]; Z = np.c_[A[0][still], np.ones(len(still))]; T = np.stack([np.linalg.lstsq(Z, p[still], rcond=None)[0] for p in A]); Q = np.c_[A[0][LINE], np.ones(len(LINE))] @ T; P = np.c_[A[0][LINE], np.ones(len(LINE))] @ calm(T, 2.0, axis=0, mode='nearest') + calm(A[:, LINE] - Q, 2.6, axis=0, mode='nearest')
    else: P = A[:, LINE]
    P = calm(P, 1.1, axis=1, mode='nearest'); o = []; root = calm(A[:, 199], 2.6, axis=0, mode='nearest') if n > 8 else A[:, 199]
    for i, p in enumerate(P):                                                       # about the line from her chin to the root of her nose; the side that is turned away from us is an outline of her cheek, not the edge of her jaw: it is drawn in less, or not at all
        c = p[17]; u = root[i] - c; h = (p - c) @ u / (u @ u); d = p - c - h[:, None] * u; a = d @ np.array([-u[1], u[0]]) / np.hypot(*u); low = h < .6; w = np.array([max(1e-3, (-a[low]).max()), max(1e-3, a[low].max())]); k = sm(w / w.sum(), .22, .46); f = SLIM * (1 - sm(h, .25, .95)) * np.interp(a / w.sum(), [-.12, .12], k); P[i] = c + h[:, None] * u + d * (1 - f)[:, None]
    for p in P: s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; g = np.linspace(0, s[-1], N); o.append(np.c_[np.interp(g, s, p[:, 0]), np.interp(g, s, p[:, 1])] / 1024)
    o = np.array(o); o[..., 1] = 1 - o[..., 1]; return take, o


def main(takes):
    J = f'{B}/jaw.json'; old = json.load(open(J)) if os.path.exists(J) else {}; raw = np.fromfile(f'{B}/jaw.bin', np.uint16).reshape(-1, N * 2) if old else None
    with ProcessPoolExecutor(4) as ex: new = dict(ex.map(line, takes))
    out, idx, at = [], {}, 0
    for k in sorted({*old.get('q', {}), *new}): a = np.clip(new[k].reshape(len(new[k]), -1) * 65535 + .5, 0, 65535).astype(np.uint16) if k in new else raw[old['q'][k][0]:sum(old['q'][k])]; out.append(a); idx[k] = [at, len(a)]; at += len(a)
    np.vstack(out).tofile(f'{B}/jaw.bin'); json.dump(dict(n=N, q=idx), open(J, 'w')); print('takes', len(idx), 'frames', at, '%.1f MB' % (at * N * 4 / 1e6))


if __name__ == '__main__': main(sys.argv[1:] or [k for k in json.load(open(f'{B}/poses.json'))['q'] if os.path.isdir(f'{W}/raw/{k}')])
