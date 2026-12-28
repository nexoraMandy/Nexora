#!/usr/bin/env python3
"""The numbers of the film, all read from the site itself. python3 data.py → data/film.json; the raw answers stay in $NXV_WORK/api (shots.js shows the site with exactly these).
What each token was worth when it entered the list: data/entries-*.json (entries.py). Price, value and change of the day: /api/market. The line of the price: /api/chart.
The three signals = the three tokens of the list of this moment worth the most against the price they had when they entered it."""
import json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.environ.get('NXV_WORK', '/tmp/work') + '/api'; os.makedirs(W, exist_ok=True); SITE = 'https://nexorapons.app/api/'
def get(p, f, keep=False):
    f = f'{W}/{f}'
    if not (keep and os.path.exists(f)):
        for k in range(5):
            try: d = urllib.request.urlopen(urllib.request.Request(SITE + p, headers={'User-Agent': 'nexora-research/0.1'}), timeout=40).read(); json.loads(d); open(f, 'wb').write(d); break
            except Exception as e:
                if k == 4: raise SystemExit(f'{p}: {e}')
                time.sleep(2 + 2 * k)
    return json.load(open(f))
keep = '--keep' in sys.argv          # the snapshot already saved, not a new one
A = get('activity', 'activity.json', keep); M = get('market', 'market.json', keep)
for p, f in (('scan?tv=1', 'tv.json'), ('scan', 'scan.json'), ('scan?passed=1', 'passed.json'), ('scan?wallets=1', 'wallets.json')): get(p, f, keep)
Q = dict(M['quotes']); at = json.load(open(W + '/market.json')); now = max(q['queriedAt'] for q in Q.values()) / 1000
E = {**json.load(open(HERE + '/data/entries-top10.json')), **{k: v for k, v in json.load(open(HERE + '/data/entries-base.json')).items()}}
L = [('robinhood', t) for t in A['top']['list']] + [('base', t) for t in A['base']['list']]; rows = []
for net, t in L:
    q = Q.get(f"{net}:{t['token']}"); e = E.get(t['token'])
    if not q or not e: print('no quote or entry', t['sym'], bool(q), bool(e)); continue
    rows.append({'s': t['sym'], 'a': t['token'], 'net': net, 'fdv': q['fdv'], 'px': q['priceUsd'], 'chg': q.get('change24h'), 'vol': q.get('volume24h'), 'liq': q.get('liquidityUsd'), 'dev': (t.get('g') or {}).get('dev'), 'ea': e['at'], 'ep': e['px'], 'ef': e['fdv'], 'x': q['priceUsd'] / e['px'], 'logo': q.get('logo')})
rows.sort(key=lambda r: -r['x'])
for r in rows: print(f"{r['s']:11} {r['net']:9} x{r['x']:.2f} in {time.strftime('%d %H:%M', time.gmtime(r['ea']))} ${r['ef']:,.0f} → ${r['fdv']:,.0f}  24h {r['chg']}  dev {r['dev']}")
ch = lambda r: (r, {k: get(f"chart?t={r['a']}&r={k}", f"chart-{r['a']}-{k}.json", keep) for k in 'wd'})
def line(r, c):          # hourly before the last 24 hours, every 15 minutes in them: [when, price at the end of that hour]; the price the robot wrote at the entry, and the quote of now
    d = [[o[0] + c['d']['step'], o[1]] for o in c['d']['o']]; w = [[o[0] + c['w']['step'], o[1]] for o in c['w']['o'] if o[0] + c['w']['step'] < d[0][0] - 900]; o = sorted([p for p in w + d if r['ea'] - 14 * 3600 <= p[0] < now - 60 and abs(p[0] - r['ea']) > 1500] + [[r['ea'], r['ep']]]); o.append([round(now), r['px']]); return o
with ThreadPoolExecutor(3) as ex: S = [{**r, 'line': line(r, c), 'src': [c['w']['src'], c['d']['src']]} for r, c in ex.map(ch, rows[:3])]
for s in S:
    af = [p for p in s['line'] if p[0] >= s['ea']]; hi = max(af, key=lambda p: p[1]); s['hi'] = hi; s['hf'] = s['fdv'] * hi[1] / s['px']; print(s['s'], s['src'], len(s['line']), 'high', time.strftime('%d %H:%M', time.gmtime(hi[0])), round(s['hf']), 'price at the entry on the line', [p for p in s['line'] if p[0] <= s['ea']][-1:], s['ep'])
ny = ZoneInfo('America/New_York'); T = lambda s, f: datetime.fromtimestamp(s, ny).strftime(f)
for s in S: s['ed'] = T(s['ea'], '%b %-d'); s['days'] = (now - s['ea']) / 86400
D = {'now': now, 'at': T(now, '%-I:%M %p ET'), 'day': T(now, '%B %-d, %Y'), 'n': len(rows), 'down': sum(r['x'] < 1 for r in rows), 'clean': sum(r['dev'] == 'CLEAN' for r in rows), 'signals': S, 'rows': rows}
json.dump(D, open(HERE + '/data/film.json', 'w'), indent=1); print(D['day'], D['at'], D['n'], 'tokens,', D['down'], 'below the price of their entry, dev clean in', D['clean'])
