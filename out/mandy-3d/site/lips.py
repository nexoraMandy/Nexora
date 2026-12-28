"""Stage 10 (28/12/2026): lips.py of out/mandy-site, for the new Mandy and outside the site. Her mouth for any recording, in any language (25/12/2026, the owner: "voce tambem fara um trabalho de sincronizar as falas com a boca da mandy para nao ficar estranho"). Before, a line needed a clip of
its own: minutes of work each, only in English. Now there is one sheet with the shapes her mouth takes when she talks, taken from the same model and the same light as the clips, and for each recording only
the number of the shape at every thirtieth of a second. The page (scripts/mandy_files_act.js) lays the shape on her face, wherever her head is, by the clock of the sound. A new line costs a few seconds.
    python3 lips.py hear [n i]     every recording of the page that was not heard yet (move.py listens: the lips of somebody who says it) → $NXV_WORK/lips/*.npy
    python3 lips.py shapes [K]     the K shapes that say them all best → shapes.npy (then: acting.py gen/tex/poses mouths · loop.js mouths: the sheet, one shape a picture)
    python3 lips.py track [CLIP…]  where the mouth is in every picture of the clips, and how much light falls on it → $NXV_WORK/lips/track.json
    python3 lips.py write          noir/lips.*.webp + noir/mandy_lips.json
    python3 lips.py judge          every recording against its letters, English and Portuguese
    python3 lips.py words          NEW RECORDINGS (after scripts/mandy_tts.py en | pt): hears them and adds only their letters to data/mandy_lips.json; needs the models of Ditto, not the clips. Then the build."""
import glob, hashlib, io, json, os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(f'{D}/../../..'); sys.path[:0] = [D, f'{D}/..', f'{R}/scripts']
W = os.environ['NXV_WORK']; L = f'{W}/lips'; os.makedirs(L, exist_ok=True); SHAPES = f'{D}/shapes.npy'
import noir                                                # everything is written in the folder of noir.py, outside the site
LIP = [6, 12, 14, 17, 19, 20]; FPS = 30
# how much each handle shows on her face: what opens the mouth, what pulls the corners, what purses the lips
MOOD = 'neutral:.5,contempt:.5'


def said():
    """{name: words} of the recordings the page can play: 'd54c0ecc' in English, 'pt_…' in Portuguese"""
    import mandy_files as mf, dev_lines as dl; from mandy_tts import vk; man = json.load(open(f'{R}/data/voice_lines.json')); o = {}
    T = {l: [i[0] for v in g.values() for i in v] + list(dl.texts(l)) for l, g in mf.lines().items()}
    for l, x in T.items():
        f = {k: v for g in ('files', 'dv', 'mf') for k, v in man.get(l, {}).get(g, {}).items()}
        for w in x:
            p = f.get(vk(w))
            if p and os.path.exists(f'{R}/{p}'): o[('pt_' if l == 'pt' else '') + os.path.basename(p).split('.')[0]] = w
    return o


def letters(h, text=None):
    """when each letter of a recording is said (align.py), as the lips say it, kept once found"""
    p = f'{L}/{h}.letters.json'
    if not os.path.exists(p): from align import align; json.dump([[float(a), float(b), x] for a, b, x in align(h, text or said()[h])[0]], open(p, 'w'))
    return json.load(open(p))


def hear(h):
    """the handles of the lips, 30 times a second of the recording. As in the films (perform.play): what a voice does to a face, held back (a detective does not shout), and the letters have the last word: open on every vowel, shut on M, B and P, shut when nothing is said"""
    p = f'{L}/{h}.npy'
    if os.path.exists(p): return np.load(p)
    from move import hear as ear, play; from align import wav; from perform import cubic, mouth, rest, sm; x = wav(h); n = f'{L}/{h}.npz'
    if os.path.exists(n): e = np.load(n)['e'].astype(float)
    else: e = play(ear(x), MOOD, 1)[0][0].astype(float); np.savez(n, e=e.astype(np.float32))
    A = letters(h); a, b = A[0][0], A[-1][1]; t = np.arange(int(np.ceil(len(x) / 16000 * FPS)) + 1) / FPS; k = sm(t, a - .20, a - .02) * (1 - sm(t, b + .03, b + .26)); E = cubic(e - rest(h, e), (t + .03) * 25)[:, LIP] * 1.22 * k[:, None, None]
    jaw = lambda: E[:, 4, 1] - E[:, 5, 1]; q = np.maximum(jaw(), 1e-6); E[:, :, 1] *= (np.where(q < .025, q, .025 + .017 * np.tanh((q - .025) / .017)) / q)[:, None]
    x0 = jaw(); z = np.maximum(x0, 0); y = z + .011 * sm(z, .002, .011); lo, let = mouth(t, A); on = sm(t, a - .12, a - .02) * (1 - sm(t, b + .20, b + .32)); y = y * (1 - on) + np.maximum(y, lo) * let * on; E[:, 4, 1] += (y - x0) * k; np.save(p, E.astype(np.float32)); return E


SHUTS = 6                                                 # shapes 1 to 6 of the sheet: the lips together in the middle of a word, pressed (acting.score keeps them so)
def shuts(h):
    """the pictures in which the lips have to meet: M, B and P (an average of shapes never shuts them: 111 of 150 stayed ajar, 28/12/2026)"""
    from perform import SHUT; o = set()
    for a, b, c in letters(h):
        if c in 'MBP': f = ((a + b) / 2 + SHUT[c][0]) * FPS; o |= {int(round(f))} | ({int(round(f)) + 1} if c == 'M' and b - a > .03 else set())
    return sorted(o)


def path(E, S, shut=(), stay=.10):
    """the shape of every picture: the nearest one, but not a new one for nothing; and in the pictures of `shut` one of those with the lips together"""
    X, Y = E.reshape(len(E), -1), S.reshape(len(S), -1); c = np.linalg.norm(X[:, None] - Y[None], axis=2); c[[f for f in shut if f < len(c)], SHUTS + 1:] += 9; u = np.median(np.linalg.norm(np.diff(X, axis=0), axis=1)) + 1e-9; J = np.linalg.norm(Y[:, None] - Y[None], axis=2); A = stay * J + .15 * u * (J > 0); C = c[0].copy(); B = np.zeros(c.shape, int)
    for i in range(1, len(c)): z = C[:, None] + A; B[i] = z.argmin(0); C = z.min(0) + c[i]
    o = [int(C.argmin())]
    for i in range(len(c) - 1, 0, -1): o.append(int(B[i][o[-1]]))
    return o[::-1]


# ---- where the mouth is in the pictures of the page (720 × 690: mandy_noir.frame)
BOX = (296, 306, 132, 104)                                # the piece of the sheet, in the picture of the pose they all share: left, top, width, height
def points(k):
    """the points of the face in every picture of a clip, where the page shows them. Until 28/12/2026 they were looked for in the finished picture, 260 pixels of a face in the dark: the mouth trembled. The faces she was made of know them four times finer, and the camera never moves"""
    from acting import LEN; q = np.stack([np.load(f'{W}/raw/{k}/{2 * i + 1:04d}.npy') for i in range(int(round(LEN[k] * 30)))]).astype(float) / 1024; u = 690 / 17.8; return np.stack([360 + (q[..., 0] - .5) * 9 * u, 345 - ((.5 - q[..., 1]) * 9 + .144 + 1.75) * u], -1)


MASK = (.50, .436, .39, .364)                            # the soft oval inside the piece: centre and radii (parts of its width and height). It ends above her chin (28/12/2026): the piece is of one pose, and with the edge of her face and her neck in it she had a second chin when she spoke. The chin of the clip itself goes down instead (drops, and jw in scripts/mandy_files_lips.js)
Q = (1 / 1000, 1 / 1000, 1 / 10, 1 / 1000, 1 / 1000, 1 / 10, 1 / 100, 1 / 100, 1 / 100, 1 / 100, 1 / 100); STEP = 2     # the numbers of a picture are kept small and whole; one picture in two
COVER = ('hat', 'clap', 'coffee', 'whisper', 'chin', 'hush')          # the only clips where something passes before her mouth. Everywhere else the mouth of the sheet is always there: until 28/12/2026 a smile or a turn of the head was taken for a hand, and she spoke with her lips shut for half of talk1, talk3, talk5 and talk6
BUSY = {'doze': [[.2, 4.55]]}                              # asleep: nothing is said
def oval():
    y, x = np.mgrid[0:BOX[3], 0:BOX[2]] + .5; r = (np.abs((x / BOX[2] - MASK[0]) / MASK[2]) ** 2.4 + np.abs((y / BOX[3] - MASK[1]) / MASK[3]) ** 2.4) ** (1 / 2.4); k = np.clip((r - .78) / .22, 0, 1); return (1 - k * k * (3 - 2 * k)).astype(np.float32)


def lay(im, cell, A, g=(1, 1, 1, 0, 0), k=1.):
    """what the page does: a piece of the sheet laid on a picture. A: a b x c d y (from the middle of the piece) · g: the light: red, green, blue, more to the right, more below"""
    import cv2; X, Y, w, h = BOX; cx, cy = X + w / 2, Y + h / 2; a, b, x, c, d, y = A; T = np.array([[a, b, cx + x - a * w / 2 - b * h / 2], [c, d, cy + y - c * w / 2 - d * h / 2]], np.float32); f = lambda v: cv2.warpAffine(v, T, (im.shape[1], im.shape[0]), flags=cv2.INTER_LINEAR)
    m = f(oval())[..., None] * k; o = im.astype(np.float32).copy(); o[..., :3] = o[..., :3] * (1 - m) + np.minimum(f(cell.astype(np.float32) * slope(*g[3:])) * np.array(g[:3], np.float32), 255) * m; return o


def drops(K):
    """how far her chin goes down with each shape, in thousandths of the height of the piece (what the whole head does is taken out)"""
    q = (points('mouths')[:K] - BOX[:2]) / BOX[2:]; I = np.r_[12:24, 36:48, 145:197, 199:202]; Z = np.c_[q[0], np.ones(203)]; d = np.array([(p - Z @ np.linalg.lstsq(Z[I], p[I], rcond=None)[0])[123:130, 1].mean() for p in q]); return np.rint(np.maximum(d, 0) * 1000).astype(int).tolist()


def slope(p, q): y, x = np.mgrid[0:BOX[3], 0:BOX[2]]; return (1 + p * ((x + .5) / BOX[2] * 2 - 1) + q * ((y + .5) / BOX[3] * 2 - 1)).astype(np.float32)[..., None]


def covered(k, E):
    """the pictures of a clip where something is before her mouth: from where it surely is (.11), out to where it is clear again (.065)"""
    on = E > .11 if k in COVER else np.zeros(len(E), bool)
    for _ in range(len(E)):
        z = on | ((E > .065) & (np.r_[on[1:], False] | np.r_[False, on[:-1]]))
        if (z == on).all(): break
        on = z
    return on


def track(k, ref=None):
    """where the mouth is, and the light on it: read only round her mouth, and only in the pictures that are written (one in STEP). E: how far the piece of the sheet is from what is there"""
    import cv2, mandy_noir as N; cv2.setNumThreads(1); X, Y, w, h = BOX; r = N.frame(ref or N.frames('mouths')[0]); q0 = points('mouths')[0]; F = N.frames(k); P = points(k)[:len(F)]; T = sorted({*range(0, len(F), STEP), len(F) - 1}); ox, oy = X - 110, Y - 110; crop = lambda a: a[oy:Y + h + 110, ox:X + w + 110]; A = [crop(N.frame(F[i])) for i in T]; I = np.r_[48:108, 112:138, 186:197, 199:203]; wt = np.r_[np.ones(60), np.full(26, .6), np.ones(15)]; c = np.array([X + w / 2, Y + h / 2])
    B = np.c_[q0[I] - c, np.ones(len(I))] * wt[:, None]; M = np.stack([np.linalg.lstsq(B, (p[I] - c) * wt[:, None], rcond=None)[0].T.reshape(-1) for p in P]); g = np.exp(-.5 * (np.arange(-4, 5) / 1.1) ** 2); g /= g.sum(); M = np.stack([np.convolve(np.pad(v, 4, 'edge'), g, 'valid') for v in M.T], 1)
    cell = r[Y:Y + h, X:X + w, :3]; one = np.ones_like(cell) * 255; G, E = [], []; U = [np.repeat(((slope(*z) - 1) * 100 + 128).clip(0, 255), 3, 2) for z in ((1, 0), (0, 1))]
    for a, m in zip(A, M[T] - np.array([0, 0, ox, 0, 0, oy])):
        z = np.zeros_like(a); b = lambda i: cv2.GaussianBlur(i, (0, 0), 6); v = lay(z, one, m)[..., :1] / 255; s_ = lay(z, cell, m)[..., :3]; f = a[..., :3].astype(np.float32) * v; u = [(lay(z, q, m)[..., :1] / np.maximum(v, .01) - 128) / 100 for q in U]; at = v[..., 0] > .3
        S_, F_ = b(s_).mean(-1), b(f).mean(-1); D = np.stack([S_[at], (S_ * u[0][..., 0])[at], (S_ * u[1][..., 0])[at]], 1); q = np.linalg.lstsq(D.T @ D + np.diag([0, 1, 1]) * (S_[at] ** 2).sum() * .02, D.T @ F_[at], rcond=None)[0]; gx, gy = np.clip(q[1:] / max(q[0], .1), -.45, .45)
        s_ = s_ * (1 + gx * u[0] + gy * u[1]); ga = f.sum((0, 1)) / (s_.sum((0, 1)) + 1); ga = ga.mean() + .4 * (ga - ga.mean()); G.append([*ga, gx, gy]); e = np.abs(b(f) - b(s_ * ga)).mean(-1); E.append(float((e * v[..., 0]).sum() / (f.mean(-1).sum() + 1)))
    f = np.arange(len(F)); return k, M, np.stack([np.interp(f, T, v) for v in np.array(G).T], 1), np.interp(f, T, E)


def judge(say=print):
    """is every recording of the page, in both languages, said by a mouth in time with it? By the letters (align.py), like sync.py: open on A and O, a little open on E, I and U, shut on M, B and P, and shut before and after. The faces of the sheet say how open each shape really is"""
    from sync import gap, OPEN, WEAK, SHUT, STILL; import glob; S = np.load(SHAPES); T = said(); g = np.array([gap(np.load(f'{W}/raw/mouths/{2 * i + 1:04d}.npy')) for i in range(len(np.load(SHAPES)))]); tot = {}
    for h, text in sorted(T.items()):
        c = path(hear(h), S, shuts(h)); G = g[c]; at = lambda t: float(np.interp(t * FPS, np.arange(len(G)), G)); near = lambda t, f: f(at(t + d) for d in (-.05, -.025, 0, .025, .05)); A = [l for l in letters(h, text) if l[2] not in "|'"]; bad = []; k = tot.setdefault('pt' if h.startswith('pt_') else 'en', [0, 0, 0, []])
        for a, b, x in A:
            t = (a + b) / 2; ok = near(t, max) >= OPEN if x in 'AO' else near(t, max) >= WEAK if x in 'EIU' else near(t, min) <= SHUT if x in 'MBP' else None
            if ok is not None: k[0] += 1; k[1] += ok; ok or bad.append(f'{x} {t:.2f}')
        for t in (A[0][0] - .25, A[-1][1] + .35): at(t) > STILL and bad.append(f'open at {t:.2f}')
        # moved in time, both ways: right where it is must be the best place for it
        fit = lambda d: np.mean([near(a_ + d, max) if x in 'AO' else -near(a_ + d, max) for a_, x in [((a + b) / 2, x) for a, b, x in A if x in 'AOMBP']]); z = max(np.arange(-.2, .21, .04), key=fit); k[3].append(z); k[2] += len(bad) > len(A) * .2; len(bad) > len(A) * .2 and say(h, text[:60], '·', ' '.join(bad))
    # and is that mouth seen? The page hides it where something is before it (b): nowhere in the clips she speaks in, and only for a hand, a cup or the hat
    t = json.load(open(f'{noir.N.OUT}/mandy_lips.json'))['t']; clips = json.loads(noir.N.MAN.read_text())['c']; hid = {k: sum(y - x for x, y in v.get('b', [])) for k, v in t.items()}; wrong = [k for k in hid if hid[k] and k not in COVER and k not in BUSY] + [k for k in clips if k not in t]
    say('the mouth is hidden in', ', '.join(f'{k} {v:.1f} s' for k, v in hid.items() if v), '·', 'WRONG: ' + ' '.join(wrong) if wrong else f'and seen the whole time in the other {sum(not v for v in hid.values())} clips   OK')
    for l, (n, y, b, z) in tot.items(): say(f'{l}: {len(z)} recordings, {y} of {n} letters as they should be ({100 * y / n:.0f}%), {b} recordings with more than one in five wrong; the best place for the mouth is {np.median(z) * 1000:+.0f} ms from where it is')


if __name__ == '__main__':
    cmd, *a = sys.argv[1:]
    if cmd == 'judge': judge()
    if cmd == 'hear':
        n, i = (int(a[0]), int(a[1])) if a else (1, 0); H = sorted(said())[i::n]
        for h in H: print(h, hear(h).shape, flush=True)
    ch = lambda i: chr(i + 35 + (i + 35 >= 92)); J_ = f'{noir.N.OUT}/mandy_lips.json'
    if cmd == 'words':          # the list of the page, not the one of the folder of noir.py
        J_ = f'{R}/data/mandy_lips.json'; assert json.load(open(J_)).get('by') == 'out/mandy-3d/site/lips.py', 'the mouth of the page is still the old one: out/mandy-3d/site/install.py'
        o = json.load(open(J_)); S = np.load(SHAPES); T = said(); o['s'] = {q.split('_')[-1]: o['s'].get(q.split('_')[-1]) or ''.join(ch(i) for i in path(hear(q), S, shuts(q))).rstrip('#') + '#' for q in sorted(T)}; json.dump(o, open(J_, 'w'), separators=(',', ':')); print(len(T), 'recordings')
    if cmd == 'shapes':
        K = int((a + ['90'])[0]) - SHUTS; H = sorted(said()); X = np.concatenate([hear(h) for h in H]); X = X[np.abs(X).max((1, 2)) > 1e-3].reshape(-1, 18); r = np.random.default_rng(4)
        Y = np.concatenate([(lambda E, f: E[[q for q in f if q < len(E)]])(hear(h), shuts(h)) for h in H]); Y[:, 4, 1] = Y[:, 5, 1]; Y = Y.reshape(-1, 18)
        def middles(X, K, C):
            d = np.linalg.norm(X, axis=1)
            for _ in range(K): p = X[r.choice(len(X), p=d ** 2 / (d ** 2).sum())]; C.append(p); d = np.minimum(d, np.linalg.norm(X - p, axis=1))
            C = np.array(C)
            for _ in range(40):
                g = np.linalg.norm(X[:, None] - C[None], axis=2).argmin(1)
                for j in range(1, len(C)):
                    if (g == j).any(): C[j] = X[g == j].mean(0)      # 0 stays the shut mouth
            return C
        B, C = middles(Y, SHUTS, [np.zeros(18)]), middles(X, K - 1, [np.zeros(18)]); C = C[np.argsort(np.where(np.arange(K) == 0, -9, C[:, 13] - C[:, 16]))]; e = np.linalg.norm(X[:, None] - C[None], axis=2).min(1); print('pictures', len(X), 'error', e.mean().round(4), 'of', np.linalg.norm(X, axis=1).mean().round(4), '  shut', len(Y)); np.save(SHAPES, np.concatenate([C[:1], B[1:], C[1:]]).reshape(K + SHUTS, 6, 3).astype(np.float32))
    if cmd == 'track':
        import acting, mandy_noir as N; from multiprocessing import Pool; os.environ['TH'] = '1'; ks = a or [k for k in acting.SHOTS if k != 'mouths']; J = f'{L}/track.json'; o = json.load(open(J)) if os.path.exists(J) else {}
        with Pool(int(os.environ.get('NP', 4))) as p:
            for k, M, G, E in p.imap_unordered(track, ks):
                bad = covered(k, E); b = [list(x) for x in BUSY.get(k, [])]; f = 0
                while f < len(bad):
                    if bad[f]:
                        e = f
                        while e < len(bad) and bad[e]: e += 1
                        b.append([round(max(0, f - 2) / 30, 2), round((e + 2) / 30, 2)]); f = e
                    f += 1
                b.sort(); j = []
                for x in b:
                    if j and x[0] - j[-1][1] < .25: j[-1][1] = max(j[-1][1], x[1])
                    else: j.append(x)
                ok = ~bad; t = np.arange(len(G)); G = np.clip(np.stack([np.interp(t, t[ok], v[ok]) for v in G.T], 1) if ok.any() else G * 0 + [1, 1, 1, 0, 0], -.45, 1.8); o[k] = dict(M=M.round(5).tolist(), G=G.round(4).tolist(), E=E.round(3).tolist(), b=j); print(k, len(E), 'worst', E.max().round(3), 'middle', np.median(E).round(3), 'light', G.min().round(2), G.max().round(2), 'busy', j, flush=True)
        json.dump(o, open(J, 'w'))
    if cmd == 'write':
        import acting, mandy_noir as N; from PIL import Image; S = np.load(SHAPES); K = len(S); assert K <= 90, 'one letter each'; C = 10; X, Y, w, h = BOX; F = N.frames('mouths')[:K]; assert len(F) == K, (len(F), K)
        im = Image.new('RGB', (C * w, -(-K // C) * h)); [im.paste(Image.fromarray(N.frame(p)[Y:Y + h, X:X + w, :3]), (i % C * w, i // C * h)) for i, p in enumerate(F)]; b = io.BytesIO(); im.save(b, 'WEBP', quality=88, method=6); u = N.save(b.getvalue(), 'lips', 'webp')
        s = {q.split('_')[-1]: ''.join(ch(i) for i in path(hear(q), S, shuts(q))).rstrip('#') + '#' for q in sorted(said())}
        T = json.load(open(f'{L}/track.json')); I = np.array([1, 0, 0, 0, 1, 0]); m = {k: dict(m=np.rint(np.c_[np.array(t['M']) - I, np.array(t['G'])][np.r_[0:len(t['M']) - 1:STEP, len(t['M']) - 1]] / np.array(Q)).astype(int).reshape(-1).tolist(), **({'b': t['b']} if t['b'] else {})) for k, t in T.items() if k in acting.SHOTS}
        any_ = ''.join(v for k, v in sorted(s.items()) if 40 < len(v) < 130)[:900]
        json.dump(dict(by='out/mandy-3d/site/lips.py', u=u, n=K, c=C, b=BOX, m=MASK, d=drops(K), k=STEP, q=Q, any=any_, s=s, t=m), open(J_, 'w'), separators=(',', ':')); print(u, os.path.getsize(noir.N.ROOT / u) // 1024, 'KB', len(s), 'recordings', len(m), 'clips', os.path.getsize(J_) // 1024, 'KB')
