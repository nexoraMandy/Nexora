"""O dia 28/12/2026 no branch de estado, gravação por gravação (antes: git fetch --shallow-since=2026-12-27T22:00:00Z origin nexora-radar-state:refs/remotes/origin/nexora-radar-state).
  python3 hist.py PASTA   → PASTA/hist.json (eventos e listas dos três robôs), PASTA/tokens.json (a lista à meia-noite UTC e o que a DEX Screener diz de cada token) e PASTA/state/*.json (a última gravação)"""
import json, subprocess, sys, urllib.request
from datetime import datetime, timezone as tz
from pathlib import Path
S = Path(sys.argv[1]); (S / 'state').mkdir(parents=True, exist_ok=True); REF = 'origin/nexora-radar-state'; CH = {'top10': 'robinhood', 'base': 'base', 'ink': 'ink'}
git = lambda *a: subprocess.run(['git', '-C', str(Path(__file__).resolve().parents[2]), *a], capture_output=True, text=True).stdout      # noqa: E731


def show(h, n):
    try: return json.loads(git('show', f'{h}:radar/{n}.json'))
    except ValueError: return None


for f in git('ls-tree', '--name-only', REF, 'radar/').split():
    if f.endswith('.json'): (S / 'state' / Path(f).name).write_text(git('show', f'{REF}:{f}'))
out = {}
for n in CH:
    ev, seen, lists = {}, {}, []
    for l in git('log', '--reverse', '--format=%h %ct', REF, '--', f'radar/{n}.json').splitlines():
        h, ct = l.split(); d = show(h, n)
        if not d: continue
        for e in d['events']: ev[(e.get('at') or e.get('t'), e['k'], e['token'], tuple(e.get('why') or []))] = e
        for x in d['list'] + d['rejected']: seen[x['token']] = x['sym']
        lists.append((int(ct), sorted(x['token'] for x in d['list']), {x['token']: (x['rk'], x['why'], x['rj']) for x in d['rejected']}))
    out[n] = {'ev': [{**e, 'at': k[0]} for k, e in sorted(ev.items(), key=lambda q: q[0][0] or 0)], 'sym': seen, 'lists': lists}; print(n, len(ev), 'events', len(lists), 'lists')
(S / 'hist.json').write_text(json.dumps(out)); D1 = int(datetime(2026, 12, 29, tzinfo=tz.utc).timestamp())
L = [(CH[n], t, x['sym'][t]) for n, x in out.items() for t in [l for l in x['lists'] if l[0] < D1][-1][1]]; every = [(CH[n], t, s) for n, x in out.items() for t, s in x['sym'].items()]; info = {}
for c in CH.values():
    A = [t for q, t, _ in every if q == c]
    for i in range(0, len(A), 30):
        for p in json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.dexscreener.com/tokens/v1/{c}/' + ','.join(A[i:i + 30]), headers={'user-agent': 'nexora-research/0.1'}), timeout=30)):
            t = p['baseToken']['address'].lower(); q = info.get(t); liq = (p.get('liquidity') or {}).get('usd') or 0
            if not q or liq > q['liq']: info[t] = {'c': c, 'sym': p['baseToken']['symbol'], 'fdv': p.get('fdv'), 'liq': liq, 'img': (p.get('info') or {}).get('imageUrl')}
(S / 'tokens.json').write_text(json.dumps({'list': L, 'info': info, 'all': every})); print(len(L), 'on the list at midnight')
