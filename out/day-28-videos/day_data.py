"""O dia 28/12 (UTC), hora a hora: quem entrou na lista, quem terminou o dia fora e por quê. python3 day_data.py ESTADO → data/day.json e as fotos que faltam."""
import io, json, sys, urllib.request
from collections import Counter
from datetime import datetime, timezone as tz
from pathlib import Path
from PIL import Image
S = Path(sys.argv[1]); H = json.loads((S / 'hist.json').read_text()); T = json.loads((S / 'tokens.json').read_text())['info']; W = {r: json.loads((S / f'state/{r}_work.json').read_text())['tokens'] for r in ('top10', 'base', 'ink')}
D0 = int(datetime(2026, 12, 28, tzinfo=tz.utc).timestamp()); D1 = D0 + 86400; CH = {'top10': 'robinhood', 'base': 'base', 'ink': 'ink'}; IN, OUT, back = [], [], {}
G = {'sold': {'DEV_SOLD', 'DEV_SIDE_WALLET_SOLD'}, 'hands': {'DEV_HOLDS_SUPPLY', 'GROUP_HOLDS_SUPPLY', 'ONE_PAYER_HOLDS_SUPPLY'}, 'pool': {'DEV_REMOVED_LIQUIDITY', 'POOL_MONEY_LOW'}, 'fell': {'PRICE_COLLAPSE', 'DRAWDOWN_ABOVE_MAX'}}
for n, x in H.items():
    start = set(); L = [l for l in x['lists'] if l[0] < D1]
    for ct, now, _ in L:
        if ct <= D0: start = set(now)
    cur, first, last, why = set(start), {}, {}, {}
    for ct, now, rj in L:
        if ct <= D0: continue
        for t in set(now) - cur: first.setdefault(t, ct); back.setdefault(x['sym'][t], []).append(ct)
        for t in cur - set(now): last[t] = ct; why[t] = (rj.get(t) or ['', []])[1]
        cur = set(now)
    IN += [[x['sym'][t], CH[n], (ct - D0) / 3600] for t, ct in first.items() if t not in start]
    for t, ct in last.items():
        if t in cur: continue
        w = set(why[t]) | (set(W[n][t].get('why') or []) if set(W[n][t].get('why') or []) & (G['sold'] | G['pool'] | G['hands']) and W[n][t].get('st') == 'REJECTED' else set())
        g = next((k for k in ('sold', 'hands', 'pool', 'fell') if w & G[k]), 'other'); g = 'pool' if 'DEV_REMOVED_LIQUIDITY' in w else g; OUT.append([x['sym'][t], CH[n], (ct - D0) / 3600, g])
print(len(IN), 'in', len(OUT), 'out', Counter(o[3] for o in OUT)); print([(o[0], o[3], round(o[2], 2)) for o in OUT])
hh = lambda h: f'{int(h):02d}:{int(h * 60) % 60:02d}'      # noqa: E731
print({s: [hh((c - D0) / 3600) for c in back.get(s, [])] for s in ('$KELD', '$MOTH', '$ATTESTA', '$SUMI', '$KUTTLE', '$INKAT', '$EQUI', '$QWO', '$BV')})
PH = {}; by = {('$' + v['sym'].strip('$')).upper(): v for v in T.values()}
for s in ['$ONLYFOMO', '$LOOP', '$ORIME', '$SIPHON', '$HOP']:
    v = by.get(s) or {}; print(s, v.get('fdv'), bool(v.get('img')))
    if v.get('img'):
        f = Path('img/coin') / f'{s[1:].lower()}.webp'; Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(v['img'].split('?')[0] + '?width=256&height=256&quality=90&format=auto', headers={'user-agent': 'Mozilla/5.0'}), timeout=30).read())).convert('RGB').resize((256, 256), Image.LANCZOS).save(f, quality=88); PH[s] = f.name
json.dump({'in': IN, 'out': OUT, 'ph': PH}, open('data/day.json', 'w'))
