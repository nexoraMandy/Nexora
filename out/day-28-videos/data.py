"""Os dados dos dois vídeos de 28/12/2026, todos lidos de verdade.
  python3 data.py ESTADO   ESTADO = pasta com hist.json e tokens.json (hist.py: o branch nexora-radar-state de 28/12, gravação por gravação) e state/*.json (a última gravação)
Grava data/data.json e as fotos dos tokens que estavam na lista à meia-noite (img/coin/)."""
import io, json, re, sys, time, urllib.request
from datetime import datetime, timezone as tz
from pathlib import Path
from PIL import Image
D = Path(__file__).parent; ROOT = D.parents[1]; S = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / 'scripts/radar'))
import price_path  # noqa: E402
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'user-agent': 'Mozilla/5.0 nexora-research/0.1'}), timeout=40).read()      # noqa: E731
T = json.loads((S / 'tokens.json').read_text()); H = json.loads((S / 'hist.json').read_text()); st = lambda n: json.loads((S / f'state/{n}.json').read_text())      # noqa: E731
out = {}

# the list at midnight, with the photo each project gave (the site shows the same)
(D / 'img/coin').mkdir(parents=True, exist_ok=True); out['list'] = []
for c, t, s in T['list']:
    x = T['info'].get(t) or {}; f = D / f'img/coin/{t[2:10]}.webp'
    if t.startswith('0xb2000000'): f = D / f'img/coin/{t[-10:]}.webp'
    if x.get('img') and not f.exists():
        try: Image.open(io.BytesIO(get(x['img'].split('?')[0] + '?width=256&height=256&quality=90&format=auto'))).convert('RGB').resize((192, 192), Image.LANCZOS).save(f, quality=86)
        except Exception as e: print(s, str(e)[:80])
    out['list'].append({'c': c, 's': s, 'fdv': x.get('fdv') or 0, 'img': f.name if f.exists() else ''})

# the wallets with a score that the site already remembered: network and score
h = (ROOT / 'index.html').read_text(encoding='utf-8'); out['good'] = []
for m in re.finditer(r'\{id:"w\d+",a:"0x[^{]*?s:([\d.]+),.*?net:"(\w+)"', h): out['good'].append([m[2], float(m[1])])

# the memory: every wallet behind a refused token, and who was in the first minute of more than one of them
back = {'$INKAT', '$EQUI', '$QWO', '$BV'}      # refused by a wrong count that day and back on the list: their devs are not counted
book = {}
for b in ('top10', 'base', 'ink'):
    for t, x in st('behind_' + b)['tokens'].items():
        if x['s'] not in back: book[t] = {'c': {'top10': 'robinhood'}.get(b, b), 's': x['s'], 'w': [a[1:] for a in x['w']], 'why': x['why']}
out['book'] = list(book.values()); out['bad'] = len({a[0] for b in ('top10', 'base', 'ink') for x in st('behind_' + b)['tokens'].values() if x['s'] not in back for a in x['w']})
early = {}
for b in ('top10', 'base', 'ink'):
    for t, x in st('cross_' + b)['tokens'].items():
        for a, s in x['w']: early.setdefault(a, []).append([x['s'], {'top10': 'robinhood'}.get(b, b), s])
two = {a: v for a, v in early.items() if len(v) > 1}; a = max(two, key=lambda q: (len(two[q]), -sum(z[2] for z in two[q])))
out['early'] = {'all': len(early), 'two': len(two), 'top': a, 'in': sorted(two[a], key=lambda z: z[2]), 'web': sorted(([k, [z[0] for z in v]] for k, v in two.items()), key=lambda q: -len(q[1]))[:60]}

# $RATTLE: what the pool really did, hour by hour, against the candles
p = json.loads(get('https://api.dexscreener.com/tokens/v1/base/0xe103f172387c19f515e605d4fb64da1dbe0dcccc'))[0]; now = time.time()
R = price_path.hours('base', p['pairAddress'], p['baseToken']['address'], p['quoteToken']['address'], float(p['priceUsd']), (p.get('pairCreatedAt') or 0) / 1000, now, '0x498581ff718922c3f8e6a244956af099b2652b2b')
sup = p['fdv'] / float(p['priceUsd']); out['rattle'] = [[int(r[0]), round(r[4] * sup)] for r in R]; print('RATTLE', len(R), max(x[1] for x in out['rattle']), out['rattle'][-1])
out['read'] = datetime.fromtimestamp(st('top10')['at'], tz.utc).strftime('%Y-%m-%d %H:%M'); (D / 'data').mkdir(exist_ok=True)
(D / 'data/data.json').write_text(json.dumps(out, separators=(',', ':')))
print(len(out['list']), 'on the list,', sum(1 for x in out['list'] if x['img']), 'photos ·', len(out['good']), 'good wallets ·', out['bad'], 'behind', len(book), 'refused tokens ·', out['early']['all'], 'early,', out['early']['two'], 'in two or more ·', a, len(two[a]))
