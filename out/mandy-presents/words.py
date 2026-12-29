"""When each word is heard (the letters align.py found, moved to their place in the video) → words.json, for the captions of stage.js"""
import json, os, act
W = os.environ['NXV_WORK']; o = []
for k, (h, text, sh, (a, z)) in act.VO.items():
    L = act.P.spoken(h, text); w = []; c = None
    for p, q, ch in [*L, (0, 0, '|')]:
        if ch == '|': c and w.append(c); c = None
        else: c = [c[0], q] if c else [p, q]
    T = text.split(); assert len(w) == len(T), (k, len(w), T); ph = [[]]
    for t, (p, q) in zip(T, w):
        if p > z: break
        ph[-1].append([t, round(p + sh, 3), round(q + sh, 3)])
        if t[-1] in '.,': ph.append([])
    o += [p for p in ph if p]
json.dump(o, open(os.path.dirname(os.path.abspath(__file__)) + '/words.json', 'w')); print(*[' '.join(x[0] for x in p) + f'  {p[0][1]}–{p[-1][2]}' for p in o], sep='\n')
