"""data/run.json.gz: what the real site answered on 1 January 2027 while the analyses ran (capture.py), as the film uses it.
Left out: $PRIM. It was one of the addresses sent, and the filter refused it by mistake (its holders lock their own tokens); a mistake of ours is not shown as a red flag of theirs. Its screen stays with the robots of the site.
python3 data.py CAPTURE/run.json STATICS_FOLDER"""
import gzip, json, os, sys
D = json.load(open(sys.argv[1])); S = sys.argv[2]; OUT = os.path.dirname(os.path.abspath(__file__)) + '/data'; os.makedirs(OUT, exist_ok=True)
t0 = D['post'][0][0]; OFF = '0x7747667409567632a95a3b09f860966d0ed6b92e'; A, Z = t0 - 14000, t0 + 260000
bad = {i for i, L in D['live'].items() if L and L[0][1]['address'] == OFF}
def clean(d):
    for k in ('runs', 'recent', 'next', 'waiting'):
        if isinstance(d.get(k), list): d[k] = [j for j in d[k] if j['id'] not in bad]
    if (d.get('running') or {}).get('id') in bad: d['running'] = (d.get('runs') or [None])[0]
    return d
waits = [[t, {j['id'] for j in d['waiting']}] for t, d in D['scan'] if isinstance(d.get('waiting'), list)]
out = {'hold': 41546707, 'post': [p for p in D['post'] if p[2] != OFF], 'moves': {a: L[:1] + L[-1:] for a, L in D['moves'].items() if a != OFF}, 'full': {i: j for i, j in D['full'].items() if i not in bad and j}}
out['live'] = {i: [x for x in L if x[0] < Z] for i, L in D['live'].items() if i not in bad}
out['tv'] = [[t, clean(d)] for t, d in D['tv'] if A < t < Z]; out['scan'] = [[t, clean(d)] for t, d in D['scan'] if A < t < Z]
out['st'] = {k: json.load(open(f'{S}/{k}.json')) for k in ('activity', 'activity_x', 'market', 'passed', 'wallets', 'live')}
with gzip.GzipFile(OUT + '/run.json.gz', 'wb', mtime=0) as f: f.write(json.dumps(out, separators=(',', ':')).encode())
print(os.path.getsize(OUT + '/run.json.gz') // 1024, 'KB', len(out['tv']), 'copies of the TVs')
