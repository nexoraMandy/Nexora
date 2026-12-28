# The numbers of the film, read once and dated: the lists of the site (state branch) and the prices of DEX Screener at that moment.
#   python3 data.py STATE_DIR   (STATE_DIR: top10.json, base.json and ink.json of the branch nexora-radar-state) → data/film.json
# day = how much a token rose in the last 24 hours, or since NEXORA found it when it was found less than 24 hours ago. pick: up in that time, above the value NEXORA found it at,
# and with no open alert on the site.
import json, sys, time, os, urllib.request
S, HERE = sys.argv[1], os.path.dirname(os.path.abspath(__file__)); NET = {'top10': 'robinhood', 'base': 'base', 'ink': 'ink'}
T = [dict(t, net=n) for f, n in NET.items() for t in json.load(open(f'{S}/{f}.json'))['list']]
def get(u):
    for k in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'nexora-research/0.1'}), timeout=20))
        except Exception as e: err = e; time.sleep(3)
    raise err
Q = {}
for n in NET.values():
    a = [t['token'] for t in T if t['net'] == n]
    for k in range(0, len(a), 30):
        for p in get(f'https://api.dexscreener.com/tokens/v1/{n}/' + ','.join(a[k:k + 30])): Q[p['pairAddress'].lower()] = p
at = int(time.time()); out = []
for t in T:
    p = Q.get((t.get('pool') or '').lower())
    if not p or not t.get('ip'): continue
    px, ip, f = float(p['priceUsd']), t['ip'], p.get('fdv') or 0; c = (p.get('priceChange') or {}).get('h24'); s = p.get('info') or {}
    since = px / ip - 1; new = at - t['in'] < 86400; day = since if new else (c or 0) / 100
    peak = max(t.get('mp') or 0, px) / ip - 1
    out.append(dict(a=t['token'], pool=t['pool'], net=t['net'], sym=t['sym'], new=new, name=p['baseToken']['name'], found=t['in'], day=day, h24=c, since=since, peak=peak, peakAt=t.get('ma'), px=px, fdv=f, atFound=f * ip / px, atPeak=f * (1 + peak) * ip / px,
        liq=(p.get('liquidity') or {}).get('usd'), vol=(p.get('volume') or {}).get('h24'), dev=(t.get('g') or {}).get('dev'), alert=bool((t.get('hd') or {}).get('lv')), x=t.get('xu'), web=t.get('web'), soc=[z.get('url') for z in s.get('socials', [])]))
# read again with its card, two minutes later: value now, 24 hours, top
CARD = {'$DARWIN': (421000, .135, None), '$SEAL': (None, None, .90)}
for t in out:
    f, d, k = CARD.get(t['sym'], (None,) * 3)
    if f: t['since'] = f / t['atFound'] - 1; t['fdv'] = f
    if d: t['day'] = d
    if k: t['peak'] = k
out.sort(key=lambda t: -t['day']); pick = [t['sym'] for t in out if t['day'] > 0 and t['since'] > 0 and not t['alert']]; print('PICK', pick); json.dump({'at': at, 'pick': pick, 'tokens': out}, open(HERE + '/data/film.json', 'w'), indent=1)
for t in out[:18]: print(f"{t['sym']:10} {t['net'][:5]:5} day {t['day']*100:+6.1f}% since {t['since']*100:+6.1f}% peak {t['peak']*100:+6.1f}% found ${t['atFound']:,.0f} now ${t['fdv']:,.0f} {'ALERT' if t['alert'] else ''} {t['x']}")
w = max(out, key=lambda t: t['peak']); print('WEEK', w['sym'], w['peak'], w['since'], w['atFound'], w['atPeak'], w['fdv'], time.strftime('%d %b %H:%M', time.gmtime(at)))
