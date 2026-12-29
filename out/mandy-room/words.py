"""When each word is heard, in its place in the video → words.json, for the captions (KIT3, NXV_WORK, NXV_VO as for act.py)"""
import json, os, act
o = []
for k, (h, text, sh, (a, z)) in act.VO.items():
    w = []; c = None
    for p, q, ch in [*act.P.spoken(h, text), (0, 0, '|')]:
        if ch == '|': c and w.append(c); c = None
        else: c = [c[0], q] if c else [p, q]
    T = text.split(); assert len(w) == len(T), (k, len(w), T); ph = [[]]
    for t, (p, q) in zip(T, w):
        if q < a or p > z: continue
        t_ = t.replace('...', '').rstrip(','); ph[-1].append([t_[0].upper() + t_[1:] if not ph[-1] else t_, round(p + sh, 3), round(q + sh, 3)])
        if t[-1] in '.,': ph.append([])
    o += [p for p in ph if p]
o.sort(key=lambda p: p[0][1]); json.dump(o, open(os.path.dirname(os.path.abspath(__file__)) + '/words.json', 'w')); print(*[' '.join(x[0] for x in p) + f'  {p[0][1]}–{p[-1][2]}' for p in o], sep='\n')
