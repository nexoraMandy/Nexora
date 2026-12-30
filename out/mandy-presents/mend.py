"""Her mouth, picture by picture, after faces.py and before film.py (29/12/2026; the owner: "aprimore a boca dela"). The picture model paints a mouth anew in every picture: other teeth, another middle, a hole here and there, a black line running past the corners, a shine that flickers. The shape stays the one it made; what is painted in it is put right:
  - the teeth are always the same ones (teeth.png, cut from her own picture), fixed to her skull: they never move against the nose; the lower row goes down with the jaw;
  - the line of the lips does not tremble (read from all the pictures of a shot together: ../mandy-3d/mouth.py);
  - where the lips meet at the corners there is a fold, not a black slit;
  - the creases of the lips are one picture that moves with them, and the shine is wide and soft.
    (faces.py does not have to make them all: `gen i n 2` every second one, or KEYS=… only the ones keys.py chose; the others are made here, in between)
    PIC=b07 python3 mend.py base                 once (cut: makes teeth.png again)
    PIC=b07 python3 mend.py part i n [step]      $NXV_WORK/raw → $NXV_WORK/fix (film.py reads fix when it is there)
    PIC=b07 python3 mend.py judge                how much the teeth change from one picture to the next, before and after"""
import importlib.util, json, os, sys
import cv2, numpy as np
KD = os.environ.get('MOUTH', os.path.dirname(os.path.abspath(__file__)) + '/../mandy-3d'); W = os.environ['NXV_WORK']; D = os.path.dirname(os.path.abspath(__file__)); f32 = np.float32
sys.path[:0] = [os.environ.get('ACT', D), os.environ['KIT3'], KD]; import act; SHOTS, VO = act.SHOTS, act.VO                       # mouth.py looks for them here
_s = importlib.util.spec_from_file_location('mend3', KD + '/mend.py'); M3 = importlib.util.module_from_spec(_s); _s.loader.exec_module(M3); mo, G, sm = M3.mo, M3.G, M3.sm; cv2.setNumThreads(1)


def basis(_=None):
    """mouth.py learns the ways her lips move from every folder of raw; here `rest` is a file among them"""
    p = f'{W}/lips.basis.npz'
    if not os.path.exists(p):
        A = np.array([mo.lines(np.load(q).astype(float))[3].ravel() for k in sorted(os.listdir(f'{W}/raw')) if os.path.isdir(f'{W}/raw/{k}') for q in sorted(f'{W}/raw/{k}/{x}' for x in os.listdir(f'{W}/raw/{k}') if x.endswith('.npy'))[::3] if os.path.getsize(q)]); m = A.mean(0); u, v, V = np.linalg.svd(A - m, full_matrices=False); np.savez(p, m=m, V=V[:mo.COMP])
    z = np.load(p); return z['m'], z['V']
mo.basis = basis


def turn():
    p = W + '/turn.N.json'
    if not os.path.exists(p): import faces; L = faces.N('N'); json.dump(dict(p=float(L.p), y=float(L.y), r=float(L.r)), open(p, 'w'))
    return json.load(open(p))


ZT, XW, YT, YB = 8, 48, 11, 13                                                          # teeth.png: 8 dots a millimetre, 48 wide, from 11 above the meeting of the lips to 13 under it; the upper row, and under it in the same picture the lower one


class Lips(M3.Mend):
    def __init__(s, k, S=None):
        if S is None: P = act.play(k); S = dict(rig='N', t0=SHOTS[k]['a'], f=np.stack([P[q] for q in ('dp', 'dy', 'dr')], 1).tolist())
        super().__init__(k, S, turn()); p = D + '/teeth.png'
        if os.path.exists(p): t = cv2.cvtColor(cv2.imread(p, cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(f32) / 255; h = t.shape[0] // 2; s.upt, s.lot = [np.dstack([q[..., :3] * q[..., 3:], q[..., 3]]) for q in (t[:h], t[h:])]

    def mouth(s, i, F):
        """what is seen between her lips, in colour"""
        x, y = s.row(i, F); at = lambda t, dy=0.: cv2.remap(t, ((x + XW / 2) * ZT - .5).astype(f32), ((YT - (y + dy)) * ZT - .5).astype(f32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT).clip(0, 1); g, jaw = s.gap[i], s.jaw[i]
        c = f32([.150, .050, .048]) * (.55 + .9 * np.exp(-((x / 12) ** 2 + ((y + jaw + 6.5) / (2.4 + .25 * jaw)) ** 2)) * sm(g, 3, 8))[..., None]                                         # the dark, and the tongue when she is wide open
        lit = .62 + .38 * sm(g, .5, 3.2); up = .50 + .50 * (1 - np.exp(-np.maximum(0, F['under']) / 1.0)); dn = .62 + .38 * (1 - np.exp(-np.maximum(0, F['over']) / .9))
        for t, dy, k in ((s.lot, jaw - s.JAW, .86), (s.upt, 0., 1.)): q = at(t, dy); e = (lit * up * dn * k)[..., None]; c = c * (1 - q[..., 3:]) + q[..., :3] * e * (1 + (1 - e) * f32([.10, -.03, -.05]))                       # in the shade they are warm, not grey
        return c
    JAW = 6.4                                                                          # how far her jaw was down in the picture teeth.png was cut from (cut() prints it)

    def __call__(s, a, p, f):
        i = s.at[f]; a, _ = s.still(a, p, i); F = s.field(i); x0, y0, x1, y1 = F['box']; R = a[y0:y1, x0:x1].astype(f32); u, k, lo = F['u'], F['k'], F['lo']; op = F['under'] + F['over']; h = s.crease.shape[0] // 2; O, I = F['O'], F['I']; end = np.minimum(k, 1 - k); far = 1 - sm(end, .03, .17)                     # far: 1 at the corners
        q = lambda c, sx, sy: cv2.GaussianBlur(c, (0, 0), sigmaX=sx, sigmaY=sy); L = lambda c: c.mean(-1, keepdims=True); E = lambda a, n: cv2.dilate(a, np.ones((n, n), np.uint8))
        # the lips: their own colour, without the grain that changes; the creases on it
        m = np.clip(O - 1.15 * np.clip(E(I, 3), 0, 1), 0, 1) * sm(L(R)[..., 0], .16, .26); n = q(m, 5.5, 1.5)[..., None] + 1e-3; low = q(R * m[..., None], 5.5, 1.5) / n; wide = q(R * m[..., None], 9., 5.) / (q(m, 9., 5.)[..., None] + 1e-3); have = sm(n[..., 0], .02, .10)[..., None]; low = low * have + wide * (1 - have)
        X = (np.clip(k, 0, 1) * (s.crease.shape[1] - 1)).astype(f32); V = (np.clip(u, 0, 1) * (h - 1)).astype(f32); d = cv2.remap(s.crease, X, V, cv2.INTER_LINEAR) * (1 - lo) + cv2.remap(s.crease, X, V + h, cv2.INTER_LINEAR) * lo
        fade = (np.clip(O, 0, 1) * sm(F['deep'], .10, .85) * .92)[..., None]; o = R * (1 - fade) + low * (1 + 1.25 * (d - 1))[..., None] * fade
        # where they meet: a fold of their own colour, not a slit; it goes out before the corner
        seam = (np.exp(-(F['rim'] / .50) ** 2) * O * (1 - .75 * far))[..., None]; o = o * (1 - .60 * seam) + low * f32([.50, .37, .37]) * .60 * seam
        z = np.clip(I * 1.12 - .06, 0, 1) * sm(op, .10, .65) * (1 - .85 * far); o = o * (1 - z[..., None]) + s.mouth(i, F) * z[..., None]
        ok = np.clip(E(O, 5) * 1.0, 0, 1) * (1 - z) * np.maximum(far, .45 * (1 - sm(op, .3, 1.2))); fl = wide * (.66 - .10 * np.exp(-(F['rim'] / .35) ** 2)[..., None]); o = o + np.maximum(L(fl) - L(o), 0) / (L(fl) + 1e-3) * (fl - o) * ok[..., None]                          # nothing in a shut mouth is black
        # past the corners: the smudge the model leaves there goes back to skin
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(f32); w = np.zeros(O.shape, f32)
        for e in (-1, 1): cx = s.c[i, 0] + e * s.hw[i] * np.cos(s.an[i]); cy = -(s.c[i, 1] + e * s.hw[i] * np.sin(s.an[i])); w = np.maximum(w, np.exp(-(((xx - cx - e * 3.0) / 8.5) ** 2 + ((yy - cy) / 6.5) ** 2)))
        out = 1 - np.clip(E(O, 3), 0, 1); sk = q(o * out[..., None], 7., 7.) / (q(out, 7., 7.)[..., None] + 1e-3); less = np.clip((L(sk) - L(o)) / (L(sk) + 1e-3), 0, 1); o = o + (sk - o) * (w * (.20 + .80 * out))[..., None] * np.clip(less * 2.4, 0, 1) * .70
        r = a.copy(); r[y0:y1, x0:x1] = np.clip(o, 0, 1); return r


def cut():
    """teeth.png, out of $NXV_WORK/teeth/0000.png: a picture made for it, her jaw down, her lips drawn back, her head straight (E: 19 y +.030, 20 y −.032, 17 y +.012), where the whole upper row is seen, from the gum to the edge, on the dark"""
    rd0 = mo.read; mo.read = lambda k, n: ([0], np.load(W + '/teeth/0000.npy').astype(float)[None]); m = Lips('teeth', dict(rig='N', t0=0., f=[[0., 0., 0.]])); mo.read = rd0; im = cv2.imread(W + '/teeth/0000.png')[..., ::-1].astype(f32) / 255; im, _ = m.still(im, np.load(W + '/teeth/0000.npy'), 0); F = m.field(0); x0, y0, _, _ = F['box']
    X, Y = np.meshgrid((np.arange(XW * ZT) + .5) / ZT - XW / 2, YT - (np.arange((YT + YB) * ZT) + .5) / ZT); R, A = m.R[0], m.A[0]; z = M3.arch(X); q = A + np.stack([R[0, 0] * X + R[0, 1] * Y + R[0, 2] * z, R[1, 0] * X + R[1, 1] * Y + R[1, 2] * z], -1) * m.mm
    at = lambda a, ox=0, oy=0: cv2.remap(a.astype(f32), (q[..., 0] - ox).astype(f32), (-q[..., 1] - oy).astype(f32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); T, I = at(im).clip(0, 1), at(F['I'], x0, y0); L = T.mean(-1); bright = sm(L, .22, .40) * (I > .5); n = X.shape[1]; up, lo = np.zeros((*X.shape, 4), f32), np.zeros((*X.shape, 4), f32); rows = np.arange(len(X))
    top = np.array([np.argmax(I[:, c] > .9) if (I[:, c] > .9).any() else -1 for c in range(n)]); bot = np.array([len(X) - 1 - np.argmax(I[::-1, c] > .9) if (I[:, c] > .9).any() else -1 for c in range(n)]); gap = []
    for c in range(n):                                                                    # the dark between the rows: the darkest place between the lips, away from them
        if top[c] < 0 or bot[c] - top[c] < 10: gap.append(-1); continue
        a, b = top[c], bot[c]; l = G(L[:, c:c + 1], 2.)[:, 0]; e = a + 6 + np.argmin(l[a + 6:b - 1]); gap.append(e)
    gap = np.array(gap); on = np.where(gap >= 0)[0]; g = G(np.interp(np.arange(n), on, gap[on]).astype(f32)[None], 5)[0]; t = G(np.interp(np.arange(n), on, top[on]).astype(f32)[None], 5)[0]; e_ = G(np.interp(np.arange(n), on, bot[on]).astype(f32)[None], 5)[0]
    for c in range(n):
        if not on[0] <= c <= on[-1]: continue
        s0, s1 = int(t[c]) + 5, int(g[c]); r = np.maximum(rows, s0); up[:, c, :3] = T[np.minimum(r, len(X) - 1), c]; half = s0 + (s1 - s0) * .55; up[:, c, 3] = np.where(rows < half, 1., bright[:, c] * (rows <= s1 + 2)); r = np.minimum(rows, int(e_[c]) - 4); lo[:, c, :3] = T[r, c]; lo[:, c, 3] = np.where(rows < s1, 0, np.where(rows > e_[c] - 4, bright[min(int(e_[c]) - 5, len(X) - 1), c], bright[:, c]))
    for q_ in (up, lo): a = q_[..., 3]; a[:] = G(cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((3, 7), np.uint8)), 1.2); w = G((a > .8).astype(f32), 2.5)[..., None] + 1e-3; q_[..., :3] = np.where((a > .8)[..., None], q_[..., :3], G(q_[..., :3] * (a > .8)[..., None], 2.5) / w); x_ = np.abs(X); a *= 1 - sm(x_, 19.5, 22.)
    o = np.vstack([up, lo]).clip(0, 1); cv2.imwrite(D + '/teeth.png', cv2.cvtColor((o * 255 + .5).astype(np.uint8), cv2.COLOR_RGBA2BGRA)); k = np.vstack([up, lo]); v = k[..., :3] * k[..., 3:] + f32([.1, .35, .2]) * (1 - k[..., 3:]); cv2.imwrite(W + '/teeth.jpg', (np.hstack([v, np.vstack([T, T])])[..., ::-1] * 255).clip(0, 255).astype(np.uint8)); print('jaw %.1f mm, lips apart %.1f mm' % (m.jaw[0], m.gap[0]))


_dis = None
def between(A, B, u=.5):
    """the picture between two that are a little apart, u of the way from A to B: faces.py does not make every face, this makes the others"""
    global _dis
    if _dis is None: _dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); _dis.setFinestScale(0)
    g = lambda a: cv2.cvtColor(cv2.resize(a, (512, 512), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY); g = (lambda h: lambda a: (h(a) * 255).astype(np.uint8))(g); a, b = g(A), g(B); y, x = np.mgrid[0:1024, 0:1024].astype(f32); up = lambda f: cv2.resize(G(f, 1.2), (1024, 1024), interpolation=cv2.INTER_CUBIC) * 2; F, H = up(_dis.calc(a, b, None)), up(_dis.calc(b, a, None))
    w = lambda I, f, v: cv2.remap(I, x - v * f[..., 0], y - v * f[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); return w(A, F, f32(u)) * (1 - u) + w(B, H, f32(1 - u)) * u


def near(k, f):
    """the two made faces around the picture f, and how far it is from the first to the second"""
    d = f'{W}/raw/{k}/'; n = act.count(k); on = lambda i: os.path.exists(d + f'{i:04d}.png'); a = next(i for i in range(f, -1, -1) if on(i)); b = next((i for i in range(f, n) if on(i)), a); return a, b, (f - a) / max(1, b - a)


def fill(k):
    """the points of the faces that were not made (a small file of its own, so that every program that reads raw/ finds one for each picture)"""
    d = f'{W}/raw/{k}/'; n = act.count(k)
    for f in range(n):
        p = d + f'{f:04d}.npy'
        if not os.path.exists(p): a, b, u = near(k, f); np.save(p, np.load(d + f'{a:04d}.npy') * (1 - u) + np.load(d + f'{b:04d}.npy') * u)


def face(k, f):
    rd = lambda i: cv2.imread(f'{W}/raw/{k}/{i:04d}.png')[..., ::-1].astype(f32) / 255; a, b, u = near(k, f); return rd(a) if u == 0 else between(rd(a), rd(b), u)


def teeth(im, m, i):
    """the light of what is between the lips, laid flat on her skull: a strip 40 × 9 mm at 4 dots a millimetre"""
    X, Y = np.meshgrid((np.arange(160) + .5) / 4 - 20, .5 - (np.arange(36) + .5) / 4); R, A = m.R[i], m.A[i]; z = M3.arch(X); q = A + np.stack([R[0, 0] * X + R[0, 1] * Y + R[0, 2] * z, R[1, 0] * X + R[1, 1] * Y + R[1, 2] * z], -1) * m.mm; F = m.field(i); x0, y0, _, _ = F['box']; at = lambda a, ox=0, oy=0: cv2.remap(a.astype(f32), (q[..., 0] - ox).astype(f32), (-q[..., 1] - oy).astype(f32), cv2.INTER_LINEAR); return at(im.mean(-1)), at(F['I'], x0, y0) > .9


if __name__ == '__main__':
    ks = [k for k in SHOTS if SHOTS[k]['pic'] == os.environ['PIC'] and k in os.environ.get('ONLY', ' '.join(SHOTS)).split() and os.path.isdir(f'{W}/raw/{k}')]; rd = lambda p: cv2.imread(p)[..., ::-1].astype(f32) / 255
    if sys.argv[1] == 'base': [fill(k) for k in ks]; basis(); turn(); Lips(ks[0])                                              # what is worked out once, before the parts
    if sys.argv[1] == 'cut': cut()
    if sys.argv[1] == 'part':
        i, n = int(sys.argv[2]), int(sys.argv[3]); st = int(sys.argv[4]) if len(sys.argv) > 4 else 1; J = [(k, f) for k in ks for f in range(0, act.count(k), st) if os.path.exists(f'{W}/raw/{k}/{f:04d}.npy') and (not os.environ.get('EVEN') or (act.first(k) + f) % 2 == 0)][i::n]; Z = {}
        for k, f in J:
            p = f'{W}/fix/{k}/{f:04d}.png'
            if os.path.exists(p): continue
            os.makedirs(os.path.dirname(p), exist_ok=True); m = Z.get(k) or Z.setdefault(k, Lips(k)); o = m(face(k, f), np.load(f'{W}/raw/{k}/{f:04d}.npy'), f); cv2.imwrite(p + '.tmp.png', (o[..., ::-1] * 255 + .5).astype(np.uint8)); os.rename(p + '.tmp.png', p)
    if sys.argv[1] == 'judge':
        for k in ks:
            m = Lips(k); o = {}
            for w in ('raw', 'fix'):
                v = []; q = None
                for f in m.fr:
                    if not os.path.exists(f'{W}/{w}/{k}/{f:04d}.png'): continue
                    l, on = teeth(rd(f'{W}/{w}/{k}/{f:04d}.png'), m, m.at[f])
                    if q is not None and (on & q[1]).sum() > 120: b = on & q[1]; v.append(np.abs(l[b] / l[b].mean() - q[0][b] / q[0][b].mean()).mean() * 100)
                    q = l, on
                o[w] = round(float(np.mean(v)), 1) if v else None
            print(k, 'teeth change from one picture to the next (%):', o, '| lips apart, most: %.1f mm' % m.gap.max())
