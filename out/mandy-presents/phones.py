"""How her mouth says a line (29/12/2026; the owner: "aprimore a boca dela"). Until then only the jaw moved, by the letters as they are written, and every word was said with the same wide smile: "room" and "you" never rounded her lips.
Here the letters that were heard (align.py) are read as sounds (phones.json, out of the CMU dictionary), and each sound has a shape: how far the jaw goes down, how round or how wide the lips are, the lower lip at the teeth on F and V, shut on M, B and P. A shape begins before its sound and leans on the next one, as in people.
    python3 phones.py learn CMUDICT words …      puts words in phones.json
In act.py:   import phones; phones.teach(P)  (before play)      and   S = phones.lips(P.play(…), shot, VO)"""
import json, os, re, sys, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); PH = json.load(open(D + '/phones.json')) if os.path.exists(D + '/phones.json') else {}
# sound: jaw (in the units of the face model), round −1…1 (− = wide), seconds it leans on its neighbours
V = dict(AA=(.0300, 0., .085), AE=(.0300, -.25, .085), AH=(.0215, 0., .070), AO=(.0280, .45, .085), AW=(.0290, .25, .090), AY=(.0285, -.15, .085), EH=(.0250, -.20, .075), ER=(.0165, .40, .080), EY=(.0215, -.35, .080), IH=(.0180, -.20, .065), IY=(.0145, -.55, .080), OW=(.0235, .85, .090), OY=(.0250, .70, .090), UH=(.0165, .60, .070), UW=(.0125, 1.15, .090))
C = dict(W=(.0085, 1.20, .070), R=(.0120, .45, .055), SH=(.0100, .60, .060), ZH=(.0100, .60, .060), CH=(.0100, .60, .055), JH=(.0100, .55, .055), Y=(.0115, -.30, .050), L=(.0140, 0., .050), TH=(.0110, 0., .050), DH=(.0110, 0., .045), S=(.0085, -.25, .055), Z=(.0085, -.25, .050), T=(.0095, 0., .042), D=(.0095, 0., .042), N=(.0100, 0., .045), K=(.0130, 0., .045), G=(.0130, 0., .045), NG=(.0120, 0., .050), HH=(.0150, 0., .040))
SHUT = dict(M=(.020, .040), B=(-.020, .036), P=(-.020, .036)); TUCK = dict(F=(-.005, .048), V=(-.005, .042))
TWO = {'AW': 'UW', 'OW': 'UW', 'AY': 'IH', 'EY': 'IH', 'OY': 'IH'}                                             # sounds that end somewhere else
LIKE = dict(AA='OA', AE='A', AH='UAOEI', AO='OAU', AW='OU', AY='IY', EH='EA', ER='ERIOU', EY='AEI', IH='IEY', IY='EYI', OW='OW', OY='OI', UH='OU', UW='OUEW', W='WUO', R='R', SH='SHTC', ZH='SG', CH='CHT', JH='JGD', Y='YUI', L='L', TH='TH', DH='TH', S='SCXZ', Z='ZSX', T='TD', D='DT', N='N', K='KCQX', G='G', NG='NG', HH='H', M='M', B='B', P='P', F='FPG', V='VF')
sm = lambda t, a, b: (lambda k: k * k * (3 - 2 * k))(np.clip((t - a) / (b - a), 0, 1))
HZ = 240


def sounds(L):
    """[(second, second, letter)…, '|' between words] → [(sound, stress, second, how long)…] of each word"""
    W, c = [], []
    for a, b, x in [*L, (0, 0, '|')]:
        if x == '|': c and W.append(c); c = []
        else: c.append((a, b, x))
    out = []
    for w in W:
        s = ''.join(x for *_, x in w); p = PH.get(s) or PH.get(s.replace("'", ''))
        if not p: raise SystemExit(f'phones.json does not know {s}: python3 phones.py learn CMUDICT {s}')
        n, m = len(p), len(w); INF = 1e9; F = np.full((n + 1, m + 1), INF); F[0, 0] = 0; B = {}                    # each sound takes one letter that can write it; letters nobody says cost a little; two sounds may share a letter (X, U)
        for i in range(n + 1):
            for j in range(m + 1):
                for di, dj, cost in ((0, 1, .45), (1, 1, None), (1, 0, 1.1)):
                    if i < di or j < dj or not (di or dj): continue
                    k = cost if cost is not None else (0 if w[j - 1][2] in LIKE[p[i - 1].rstrip('012')] else 1.6)
                    if F[i - di, j - dj] + k < F[i, j] - 1e-9: F[i, j] = F[i - di, j - dj] + k; B[i, j] = (di, dj)
        i, j, at = n, m, [None] * n
        while i or j:
            di, dj = B[i, j]
            if di: at[i - 1] = j - 1 if dj else max(0, min(j, m - 1))
            i, j = i - di, j - dj
        T = [(w[k][0] + w[k][1]) / 2 for k in at]
        for k in range(1, n):
            if T[k] <= T[k - 1] + .012: T[k] = T[k - 1] + .035
        out += [(q.rstrip('012'), int(q[-1]) if q[-1].isdigit() else -1, t) for q, t in zip(p, T)]
    return out


def calm(x, s): n = int(3 * s * HZ) + 1; g = np.exp(-.5 * (np.arange(-n, n + 1) / (s * HZ)) ** 2); return np.convolve(np.pad(x, n, 'edge'), g / g.sum(), 'valid')


def shapes(t, L):
    """→ jaw, round (−1…1.2), tuck 0…1, shut 0…1 at the seconds t of the recording"""
    Q = sounds(L); up, ro, w = np.zeros(len(t)), np.zeros(len(t)), np.full(len(t), 1e-3); let, tuck, shut, floor = np.ones(len(t)), np.zeros(len(t)), np.zeros(len(t)), np.zeros(len(t))
    for i, (p, st, m) in enumerate(Q):
        if p in SHUT: d, s = SHUT[p]; g = np.exp(-((t - m - d) / s) ** 2); let *= 1 - .97 * g; shut = np.maximum(shut, np.exp(-((t - m - d) / .050) ** 4)); continue
        if p in TUCK: d, s = TUCK[p]; g = np.exp(-((t - m - d) / s) ** 2); let *= 1 - .62 * g; tuck = np.maximum(tuck, g); continue
        j, r, s = V.get(p) or C[p]; vow = p in V; j *= (1.08 if st == 1 else .74 if st == 0 else 1.) if vow else 1.; k = np.exp(-((t - m) / s) ** 2) * (1. if vow else .75); up += j * k; ro += r * np.exp(-((t - m + .035) / (s * 1.25)) ** 2) * (1. if vow else .8); w += k
        if p in TWO: nx = Q[i + 1][2] if i + 1 < len(Q) else m + .2; q = min(m + .12, (m + nx) / 2 + .02); k = .6 * np.exp(-((t - q) / .06) ** 2); up += V[TWO[p]][0] * k; ro += V[TWO[p]][1] * k; w += k
        if vow: floor = np.maximum(floor, .86 * j * np.exp(-((t - m) / .050) ** 2))
    jaw = np.maximum(calm(up / np.maximum(w, 1.), .016), floor); ro = np.clip(calm(ro, .022), -.7, 1.25); word = np.zeros(len(t)); W_ = [l for l in L if l[2] != '|']
    for a, b, c in W_: word = np.maximum(word, sm(t, a - .10, a - .02) * (1 - sm(t, b + .02, b + .12)))
    jaw = np.maximum(jaw, .0085 * calm(word, .015))
    for p, q in zip(W_, W_[1:]):
        if q[0] - p[1] > .24: let *= 1 - .92 * sm(t, p[1] + .05, p[1] + .16) * (1 - sm(t, q[0] - .16, q[0] - .05))
    if W_: z = W_[-1][1]; let *= 1 - .95 * sm(t, z + .05, z + .22); ro *= 1 - sm(t, z + .02, z + .24)
    return jaw * let, ro, tuck, shut


_L = {}
def teach(P):
    """the jaw of perform.py asks here"""
    P.flow = lambda t, L, y: shapes(t, L)[0]


def lips(S, shot, VO, P, smile=.62):
    """what perform.py worked out, with the lips of the sounds; and without the black line at the corners of the mouth: it came of pushing the corners back (17 z) when she smiles"""
    n = len(S['dp']); t = shot['a'] + np.arange(n * 4) / HZ; R, T = np.zeros(n * 4), np.zeros(n * 4)
    for name, *_ in shot.get('say', []):
        h, text, sh, (a, z) = VO[name]; L = [l for l in P.spoken(h, text) if a - .05 < l[0] < z + .05]; _, r, k, _ = shapes(t - sh, L); on = sm(t, a + sh - .25, a + sh - .10) * (1 - sm(t, z + sh + .10, z + sh + .30)); R = np.where(np.abs(r * on) > np.abs(R), r * on, R); T = np.maximum(T, k * on)
    r, k = R[::4], T[::4]; E = S['E'].astype(np.float64).copy(); talk = S['talk']; o, w = np.maximum(r, 0), np.maximum(-r, 0)
    S['smile'] = S['smile'] * (1 - (1 - smile) * np.clip(talk, 0, 1) * (.55 + .45 * np.clip(o, 0, 1)))                         # nobody smiles from ear to ear while she says "you"
    E[:, 14, 1] += .0150 * o; E[:, 3, 1] -= .0068 * o; E[:, 7, 1] -= .0068 * o; E[:, 17, 2] -= .0085 * o; E[:, 20, 1] += .0016 * o                                                 # round: the corners come in, the lips go forward
    E[:, 17, 1] += .0052 * w; E[:, 20, 2] -= .0025 * w                                                                                                                                        # wide
    E[:, 20, 2] -= .0095 * k; E[:, 19, 1] -= .0015 * k                                                                                                                                         # F, V: the lower lip goes to the teeth
    back = E[:, 17, 2] + .003 * S['smile']; E[:, 17, 2] -= np.maximum(back + .0010, 0) * .90; S['E'] = E.astype(np.float32); S['round'], S['tuck'] = r, k; return S


def player(P, SHOTS, VO):
    """act.play of a film that speaks by the sounds"""
    teach(P); return lambda k: (lambda q: lips(P.play(q, VO), q, VO, P, SHOTS[k].get('grin', .62)))({x: v for x, v in SHOTS[k].items() if x not in ('pic', 'grin', 'eyes')})


if __name__ == '__main__' and sys.argv[1:2] == ['learn']:
    Z = {}
    for l in open(sys.argv[2], encoding='latin-1'):
        if l[:1].isalpha() or l[:1] == "'": a, *b = l.split('#')[0].split(); Z.setdefault(a.upper(), b)
    for x in sys.argv[3:]:
        x = re.sub(r"[^A-Z']", '', x.upper())
        if x: PH[x] = Z.get(x) or Z.get(x.replace("'", '')) or print('unknown', x)
    json.dump({k: PH[k] for k in sorted(PH) if PH[k]}, open(D + '/phones.json', 'w')); print(len(PH), 'words')
