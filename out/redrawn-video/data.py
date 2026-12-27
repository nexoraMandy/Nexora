#!/usr/bin/env python3
"""What the drawn scenes of the film need, from the answers kept by capture.js: NXV_WORK=… python3 data.py → data/film.json + $NXV_WORK/logo/ (the pictures of the tokens, already round on the site)."""
import glob, json, os, shutil
W = os.environ['NXV_WORK']; D = W + '/api/'; H = os.path.dirname(os.path.abspath(__file__)); J = lambda n: json.load(open(D + n + '.json')); os.makedirs(W + '/logo', exist_ok=True); a = J('activity'); L = []
for k in ('top', 'base'):
    for i, t in enumerate(a[k]['list']):
        g = glob.glob(D + 'logo_' + t['token'].lower() + '.*')
        if g: f = os.path.basename(g[0])[5:]; shutil.copy(g[0], W + '/logo/' + f); L.append([t['sym'], f, 1 if k == 'top' and i < 10 else 0])
p = next(t for t in a['top']['list'] if t['sym'] == '$PRISM'); c = J('chart_' + p['token'].lower() + '_a'); S = p['fdv'] / p['px']
json.dump(dict(logos=L, price=dict(at=p['in'], pts=[[o[0], round(o[1] * S)] for o in c['o']] + [[J('t0') // 1000, p['fdv']]])), open(H + '/data/film.json', 'w')); print(len(L), 'pictures', len(c['o']), 'points', 'supply', round(S))
