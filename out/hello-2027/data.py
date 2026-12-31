"""The numbers of the two films, read once and dated.   python3 data.py → data/films.json   (then: node ../last-24-hours/line.cjs through line.py)
fly  = the tokens on the list now whose all time high is 50% or more above the value NEXORA found them at, the highest first (what the card of each one on the site says)
The three first are the three highest of 2026 that are still on the list. Higher than the 2nd or the 3rd and out for good because the dev sold: $BOHM and $STAFFA (gone.py)."""
import json, time, urllib.request, pathlib, concurrent.futures as cf
D = pathlib.Path(__file__).resolve().parent; UA = {'User-Agent': 'nexora-research/0.1'}; NET = {'top': 'robinhood', 'base': 'base', 'ink': 'ink'}
def get(u, raw=False):
    for k in range(5):
        try: b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=25).read(); return b if raw else json.loads(b)
        except Exception as e: err = e; time.sleep(1.5 + k)
    raise err
A = get('https://nexorapons.app/api/activity'); F = {k.lower(): (list(v) + [None] * 4)[:4] for k, v in json.load(open(D / '../../api/_found.json')).items()}
T = [dict(x, net=NET[k]) for k in NET for x in A[k]['list']]; U = []
for n in NET.values():
    a = [t['token'] for t in T if t['net'] == n]; U += [f'https://api.dexscreener.com/tokens/v1/{n}/' + ','.join(a[i:i + 30]) for i in range(0, len(a), 30)]
with cf.ThreadPoolExecutor(4) as ex: Q = {p['pairAddress'].lower(): p for r in ex.map(get, U) for p in r}
at = int(time.time()); R = []
for t in T:
    k = t['token'].lower(); f = F.get(k) or [None] * 4; ip = t.get('ip') or f[1]; mp, ma = max(((t.get('mp') or 0, t.get('ma')), (f[2] or 0, f[3])), key=lambda x: x[0]); p = Q.get((t.get('pool') or '').lower())
    if not p or not ip: print('not read', t['sym']); continue
    px = float(p['priceUsd']); fdv = p.get('fdv') or 0
    if px > mp: mp, ma = px, at
    R.append(dict(t=k, net=t['net'], sym=t['sym'], pool=p['pairAddress'].lower(), quote=p['quoteToken'], found=t.get('in') or f[0], ip=ip, px=px, mult=fdv / px, peak=(mp / ip - 1) * 100, peakAt=ma, since=(px / ip - 1) * 100, dev=(t.get('g') or {}).get('dev'), holders=(t.get('g') or {}).get('hc'), alert=bool((t.get('hd') or {}).get('lv')), liq=(p.get('liquidity') or {}).get('usd'), vol=(p.get('volume') or {}).get('h24')))
R.sort(key=lambda r: -r['peak']); fly = [r for r in R if r['peak'] >= 50 and not r['alert']]
def one(r):
    p = D / 'img' / (r['sym'][1:].lower() + '.img'); q = D / '../last-24-hours/img' / p.name
    try:
        if not p.exists() and not q.exists(): p.write_bytes(get(f"https://nexorapons.app/api/logo?t={r['t']}", True))
    except Exception as e: print('picture', r['sym'], e)
    try: r['card'] = get(f"https://nexorapons.app/api/card?k=t&a={r['t']}&s=info")
    except Exception as e: print('card', r['sym'], e)
with cf.ThreadPoolExecutor(3) as ex: list(ex.map(one, fly))
(D / 'data/films.json').write_text(json.dumps(dict(at=at, n=len(R), up=sum(r['since'] > 0 for r in R), fly=fly), indent=1, ensure_ascii=False)); print(time.strftime('%d %b %H:%M UTC', time.gmtime(at)), len(R), 'on the list,', len(fly), 'flew; above the find now', sum(r['since'] > 0 for r in R))
for r in fly: c = r.get('card') or {}; print(f"{r['sym']:10}{r['net'][:5]:6}{r['peak']:+7.0f}% now {r['since']:+6.0f}% found ${r['ip'] * r['mult']:,.0f} · card {c.get('v')} {c.get('found')} {c.get('ath')} {c.get('now')} {c.get('state')}")
for r in R:
    if r['peak'] >= 50 and r['alert']: print('open alert, not shown', r['sym'], round(r['peak']))
