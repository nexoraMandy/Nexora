"""O filme da comparação (watch.js): cada leitura que a NEXORA fez no dia 28/12 (UTC) dos tokens que passaram pela lista, e as do $LOOP com o valor de cada uma → data/watch.json.
  python3 watch_data.py ESTADO   (ESTADO/hist.json sai do hist.py; aqui cada gravação do branch de estado é lida de novo, ~1 min)"""
import json, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone as tz
from pathlib import Path
S = Path(sys.argv[1]); ROOT = str(Path(__file__).resolve().parents[2]); REF = 'origin/nexora-radar-state'; CH = {'top10': 'robinhood', 'base': 'base', 'ink': 'ink'}; D0 = int(datetime(2026, 12, 28, tzinfo=tz.utc).timestamp()); D1 = D0 + 86400
git = lambda *a: subprocess.run(['git', '-C', ROOT, *a], capture_output=True, text=True).stdout      # noqa: E731
H = json.loads((S / 'hist.json').read_text()); OUT = {o[0]: o[3] for o in json.load(open('data/day.json'))['out']}; rows, loop = [], []


def robot(n):
    q = {}; C = [l.split() for l in git('log', '--reverse', '--format=%h %ct', REF, '--', f'radar/{n}.json').splitlines()]; C = [h for h, ct in C if D0 - 3600 <= int(ct) <= D1 + 3600]
    with ThreadPoolExecutor(4) as ex:
        for txt in ex.map(lambda h: git('show', f'{h}:radar/{n}.json'), C):
            try: d = json.loads(txt)
            except ValueError: continue
            for w in ('list', 'rejected'):
                for x in d[w]:
                    if x.get('rf') and D0 <= x['rf'] < D1: q.setdefault(x['token'], {}).setdefault(x['rf'], [int(w == 'list'), x.get('fdv')])
    return q


for n in CH:
    q = robot(n); L = [l for l in H[n]['lists'] if l[0] < D1]; day = [l for l in L if l[0] <= D0][-1:] + [l for l in L if l[0] > D0]; on = set().union(*[set(l[1]) for l in day]); end = set(day[-1][1])
    for t in on:
        s = H[n]['sym'][t]; first = next(l[0] for l in day if t in l[1]); last = max(l[0] for l in day if t in l[1]); R = sorted(q.get(t, {}).items())
        rows.append({'s': s, 'c': CH[n], 'in': round(max(0, first - D0) / 3600, 3), 'out': None if t in end else round((last - D0) / 3600, 3), 'g': None if t in end else OUT[s], 'r': [[round((a - D0) / 3600, 3), v[0]] for a, v in R]})
        if s == '$LOOP': loop = [[a - D0, v[1]] for a, v in R]
    print(n, len(on), 'na lista,', sum(len(r['r']) for r in rows if r['c'] == CH[n]), 'leituras')
p = json.load(urllib.request.urlopen(urllib.request.Request('https://api.dexscreener.com/tokens/v1/ink/0xd0e4b57ac60e211fcd0ed2d8a41a1fe9ef8d8078', headers={'user-agent': 'nexora-research/0.1'}), timeout=30))[0]
rows.sort(key=lambda r: (r['in'], r['c'])); json.dump({'rows': rows, 'loop': loop, 'now': [p['fdv'], time.strftime('%d %b %H:%M', time.gmtime())]}, open('data/watch.json', 'w'), separators=(',', ':'))
print(len(rows), 'tokens', sum(len(r['r']) for r in rows), 'leituras', sum(r['out'] is not None for r in rows), 'fora; $LOOP', len(loop), loop[0], loop[-1], 'agora', p['fdv'])
