#!/usr/bin/env python3
"""The numbers of the film, all read from the site itself. python3 data.py → data/film.json; the raw answers stay in $NXV_WORK/api (shots.js shows the site with exactly these).
What each token was worth when it entered the list: data/entries-*.json (entries.py). Price, value and change of the day: /api/market. The line of the price: /api/chart.
A signal of the day = how much a token of the list moved in the last 24 hours, counted only while it was on the list: from the price of 24 hours ago, or from the price of its
entry when it entered after that. The three that moved the most open the film. PnL of a token = its price against the one it had when it entered the list: now, and at the highest."""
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
for r in rows: late = r['ea'] > now - 86400; r['late'] = late; r['day'] = (r['px'] / r['ep'] - 1) * 100 if late else r['chg'] if r['chg'] is not None else 0
rows.sort(key=lambda r: -r['day'])
for r in rows: print(f"{r['s']:11} {r['net']:9} day {r['day']:+7.1f}%{' (since its entry)' if r['late'] else '':18} 24h {r['chg']}  PnL {100 * (r['x'] - 1):+.0f}%  in {time.strftime('%d %H:%M', time.gmtime(r['ea']))} ${r['ef']:,.0f} → ${r['fdv']:,.0f}  dev {r['dev']}")
ch = lambda r: (r, get(f"chart?t={r['a']}&r=d", f"chart-{r['a']}-d.json", keep))
def line(r, c):          # every 15 minutes: [when, price at the end of them]; it starts in the price of 24 hours ago (the one the change of the day is counted from) and ends in the quote of now
    t0 = now - 86400; o = [[p[0] + c['step'], p[1]] for p in c['o']]; o = [p for p in o if t0 + 60 < p[0] < now - 60]
    if r['late']: o = sorted([p for p in o if abs(p[0] - r['ea']) > 600] + [[r['ea'], r['ep']]])
    else: o.insert(0, [round(t0), r['px'] / (1 + r['chg'] / 100)])
    return o + [[round(now), r['px']]]
with ThreadPoolExecutor(3) as ex: S = [{**r, 'line': line(r, c), 'src': c['src']} for r, c in ex.map(ch, rows[:3])]
ny = ZoneInfo('America/New_York'); T = lambda s, f: datetime.fromtimestamp(s, ny).strftime(f)
for s in S:
    s['fa'], s['fp'] = (s['ea'], s['ep']) if s['late'] else (s['line'][0][0], s['line'][0][1]); s['ff'] = s['fdv'] * s['fp'] / s['px']          # from where the day is counted
    hi = max([p for p in s['line'] if p[0] >= s['fa']], key=lambda p: p[1]); s['hi'] = hi; s['hf'] = s['fdv'] * hi[1] / s['px']; s['ed'] = T(s['ea'], '%b %-d'); s['et'] = T(s['fa'], '%-I:%M %p')
    print(s['s'], s['src'], len(s['line']), 'from', round(s['ff']), 'high', T(hi[0], '%d %H:%M ET'), round(s['hf']), 'now', round(s['fdv']))
D = {'now': now, 'at': T(now, '%-I:%M %p ET'), 'day': T(now, '%B %-d, %Y'), 'n': len(rows), 'down': sum(r['day'] < 0 for r in rows), 'clean': sum(r['dev'] == 'CLEAN' for r in rows), 'signals': S, 'rows': rows}
json.dump(D, open(HERE + '/data/film.json', 'w'), indent=1); print(D['day'], D['at'], D['n'], 'tokens,', D['down'], 'fell in the day, dev clean in', D['clean'])
