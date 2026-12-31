"""Is her mouth in time with the voice?  NXV_WORK=… NXV_MODELS=… python3 sync.py [take …]        (every take that has a line, when none is named; needs the faces of `acting.py gen`)

The rule of the owner (27/12/2026): "Importante que a boca fique sincronizada". No take with a line goes on before this says OK. And where nothing is said the lips stay together
("so ela deve mexer a boca quando tiver linhas de dialogo", 25/12/2026). It reads the drawn faces, not the plan:
how far apart the lips are (by the distance between the eyes) at the time of every letter of the recording."""
import os, sys, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
OPEN, WEAK, SHUT, STILL = .070, .030, .012, .030      # a vowel, a weak vowel (E, I), M B P, and a mouth that has nothing to say


def gap(p):
    e = np.linalg.norm(p[0:24].mean(0) - p[24:48].mean(0)); a, b = p[84:96], p[96:108]; line = lambda q, v: np.interp(v, *q[np.argsort(q[:, 0])].T); x = np.linspace(*np.percentile(p[84:108, 0], [30, 70]), 7); return float(np.abs(line(b, x) - line(a, x)).mean() / e)


def check(name, say=print):
    from acting import SHOTS, VO; from perform import mute, spoken; from face import W; S = SHOTS[name]; F = f'{W}/raw/{name}/'; bad = []
    if not os.path.isdir(F): say(f'{name}: no faces yet'); return False
    fr = sorted(int(f[:4]) for f in os.listdir(F) if f.endswith('.npy')); G = np.interp(np.arange(fr[-1] + 1), fr, [gap(np.load(F + f'{f:04d}.npy')) for f in fr]); at = lambda t: G[int(np.clip(round((t - S['a']) * 60), 0, len(G) - 1))]; near = lambda t, f: f(at(t + d) for d in (-.04, -.02, 0, .02, .04))
    T = S['a'] + np.arange(len(G)) / 60; quiet = np.ones(len(G), bool); laugh = any('open' in k[1] for k in S.get('feel', []))
    for v, *_ in [] if S.get('mime') else S.get('say', []):
        h, text, sh, (a, b) = VO[v]; L = [l for l in spoken(h, text) if a - .05 < l[0] < b + .05]; row = []
        for i, (p, q, c) in enumerate(L):
            t = (p + q) / 2 + sh
            if c in 'AO': g = near(t, max); ok = g >= OPEN * (.75 if i + 1 < len(L) and L[i + 1][2] in 'MBPFV' and L[i + 1][0] - q < .10 else 1)                  # the weak a of "about", the o of "move": a tenth of a second before the lips meet
            elif c in 'EIU' and not mute(L, i): g = near(t, max); ok = g >= WEAK
            elif c in 'MBP': g = near(t, min); ok = g <= SHUT
            else: continue
            row.append(f"{c}{'' if ok else '!'} {g:.2f}"); ok or bad.append(f'{c} at {t:.2f} s: {g:.3f}')
        g = max(at(b + sh + d) for d in np.arange(.20, .50, .02)); g > STILL and bad.append(f'after "{text}": {g:.3f}'); g = at(a + sh - .25); g > STILL and bad.append(f'before "{text}": {g:.3f}')
        quiet &= (T < a + sh - .25) | (T > b + sh + .30); say(f'{name} "{text}"  ' + '  '.join(row))
    if not laugh and quiet.any() and G[quiet].max() > STILL: i = np.argmax(G * quiet); bad.append(f'nothing said, and the lips part at {T[i]:.2f} s: {G[i]:.3f}')
    say(f"{name}: {'OK' if not bad else 'NOT IN TIME · ' + ' · '.join(bad)}"); return not bad


if __name__ == '__main__': from acting import SHOTS; sys.exit(not all([check(n) for n in sys.argv[1:] or SHOTS]))
