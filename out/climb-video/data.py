"""The numbers of "One went up the most": reads the live list of the site, the price of every token on it (DEX Screener) and the price line of the winner.
Uso: python3 data.py  → data.json and img/<SYM>.jpg. The rule is the one of the site's card: from the price of the moment NEXORA found the token (ACHADO AQUI) to now."""
import concurrent.futures as C, io, json, os, subprocess, time
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); SITE = 'https://nexorapons.app'
get = lambda u, raw=False: (lambda b: b if raw else json.loads(b))(subprocess.run(['curl', '-sS', '--fail', '-m', '40', '--retry', '2', u], capture_output=True, check=True).stdout)      # noqa: E731
act, FOUND = get(SITE + '/api/activity'), json.load(open(os.path.join(D, '../../api/_found.json')))
rows = []
for net, key in (('robinhood', 'top'), ('base', 'base'), ('ink', 'ink')):
    for t in act[key]['list']:
        a = t['token'].lower(); f = FOUND.get(a) or []; at, ip, mp, ma = t.get('in'), t.get('ip'), t.get('mp'), t.get('ma')
        if not ip and len(f) >= 2: at, ip, mp, ma = f[0], f[1], f[2] if len(f) > 2 else f[1], f[3] if len(f) > 3 else f[0]
        rows.append({'net': net, 'a': a, 'sym': t['sym'].lstrip('$'), 'at': at, 'ip': ip, 'mp': mp, 'ma': ma, 'pool': t.get('pool'), 'g': t.get('g') or {}})
jobs = [(n, [r['a'] for r in rows if r['net'] == n][i:i + 15]) for n in ('robinhood', 'base', 'ink') for i in range(0, sum(r['net'] == n for r in rows), 15)]
P = {}
with C.ThreadPoolExecutor(6) as ex:
    for res in ex.map(lambda j: get(f'https://api.dexscreener.com/tokens/v1/{j[0]}/' + ','.join(j[1])), jobs):
        for p in res: P.setdefault(p['baseToken']['address'].lower(), []).append(p)
now = int(time.time())
for r in rows:
    ps = P.get(r['a'], []); p = next((p for p in ps if p['pairAddress'].lower() == (r['pool'] or '').lower()), None) or max(ps, key=lambda p: (p.get('liquidity') or {}).get('usd', 0), default=None)
    if not p or not r['ip']: raise SystemExit(f"no price or no found price: {r['sym']}")
    r.update(px=float(p['priceUsd']), fdv=p['fdv'], liq=p['liquidity']['usd'], img=(p.get('info') or {}).get('imageUrl'))
    r['gain'] = (r['px'] / r['ip'] - 1) * 100
rows.sort(key=lambda r: -r['gain']); top = rows[:5]; w = top[0]
line = get(f"{SITE}/api/chart?t={w['a']}&r=a"); S = w['fdv'] / w['px']                 # supply: value of the token = price × S
pts = [[c[0] + line['step'], c[1] * S] for c in line['o'] if c[0] + line['step'] < now]
v0, peak, ta = w['ip'] * S, max(w['mp'] or 0, w['px']) * S, w['ma']
pts = [p for p in pts if abs(p[0] - w['at']) > 1500 and abs(p[0] - ta) > 1500] + [[w['at'], v0], [ta, peak], [now, w['fdv']]]
pts.sort()
over = [p for p in pts if p[0] > w['at'] and p[1] > peak + 1]
if over: print('candles above the kept peak:', over)
for r in top:
    im = Image.open(io.BytesIO(get(r['img'].split('?')[0] + '?width=800&height=800&quality=95&format=png', True))).convert('RGB'); im.resize((800, 800), Image.LANCZOS).save(os.path.join(D, 'img', r['sym'] + '.jpg'), quality=94)
json.dump({'read': now, 'listed': len(rows), 'up': sum(r['gain'] > 0 for r in rows), 'top': [{k: r[k] for k in ('sym', 'net', 'a', 'gain', 'fdv')} for r in top],
           'win': {'sym': w['sym'], 'a': w['a'], 'at': w['at'], 'v0': v0, 'peak': peak, 'peakAt': ta, 'now': w['fdv'], 'liq': w['liq'], 'gain': w['gain'], 'max': (peak / v0 - 1) * 100, 'sellers': w['g'].get('sl'), 'dev': w['g'].get('dev')},
           'line': [[int(a), round(b, 1)] for a, b in pts if a >= w['at'] - 40 * 3600]}, open(os.path.join(D, 'data.json'), 'w'), indent=1)
print(len(rows), 'listed', [(r['sym'], round(r['gain'], 1)) for r in top], {k: v for k, v in json.load(open(os.path.join(D, 'data.json')))['win'].items()})
