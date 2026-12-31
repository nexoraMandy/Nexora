"""The numbers of the film, read once and dated.   python3 data.py  → data/film.json   (then: node line.cjs)
A gain of the day counts from 24 hours ago, or from the moment NEXORA found the token when that is newer. Who enters: on the list now, up in that time, above the value it was found at, no open alert.
The one more thing: the highest top since it was found, among every token on the list."""
import json, time, urllib.request, pathlib, concurrent.futures as cf
D = pathlib.Path(__file__).resolve().parent; UA = {'User-Agent': 'nexora-research/0.1'}; NET = {'top': 'robinhood', 'base': 'base', 'ink': 'ink'}
def get(u, raw=False):
    for k in range(4):
        try: b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=25).read(); return b if raw else json.loads(b)
        except Exception as e: err = e; time.sleep(1.5)
    raise err
A = get('https://nexorapons.app/api/activity'); F = {k.lower(): v for k, v in json.load(open(D / '../../api/_found.json')).items()}
T = [dict(x, net=NET[k]) for k in NET for x in A[k]['list']]; U = []
for n in NET.values():
    a = [t['token'] for t in T if t['net'] == n]; U += [f'https://api.dexscreener.com/tokens/v1/{n}/' + ','.join(a[i:i + 30]) for i in range(0, len(a), 30)]
with cf.ThreadPoolExecutor(4) as ex: Q = {p['pairAddress'].lower(): p for r in ex.map(get, U) for p in r}
at = int(time.time()); R = []
for t in T:
    k = t['token'].lower(); f = F.get(k); ip, mp, ma = t.get('ip'), t.get('mp'), t.get('ma')
    if not ip and f: ip, mp, ma = f[1:4]
    p = Q.get((t.get('pool') or '').lower())
    if not p or not ip: print('not read', t['sym']); continue
    px = float(p['priceUsd']); fdv = p.get('fdv') or 0; c = (p.get('priceChange') or {}).get('h24') or 0; new = at - t['in'] < 86400
    R.append(dict(t=k, net=t['net'], sym=t['sym'], name=p['baseToken']['name'], pool=p['pairAddress'].lower(), quote=p['quoteToken'], found=t['in'], new=new, ip=ip, px=px, mult=fdv / px, start=max(at - 86400, t['in']), base=ip if new else px / (1 + c / 100),
        day=(px / ip - 1 if new else c / 100) * 100, since=(px / ip - 1) * 100, peak=(max(mp or 0, px) / ip - 1) * 100, peakAt=ma, vol=(p.get('volume') or {}).get('h24'), liq=(p.get('liquidity') or {}).get('usd'), dev=(t.get('g') or {}).get('dev'), alert=bool((t.get('hd') or {}).get('lv')), pic=(p.get('info') or {}).get('imageUrl')))
hero = max(R, key=lambda r: r['peak']); second = sorted(R, key=lambda r: -r['peak'])[1]
five = [r for r in sorted(R, key=lambda r: -r['day']) if r is not hero and r['day'] > 0 and r['since'] > 0 and not r['alert']][:5]
for r in five + [hero]:                                                   # the picture the site shows
    try: (D / 'img' / f"{r['sym'][1:].lower()}.img").write_bytes(get(f"https://nexorapons.app/api/logo?t={r['t']}", True))
    except Exception as e: print('picture', r['sym'], e)
out = dict(at=at, n=len(R), up=sum(r['day'] > 0 for r in R), down=sum(r['day'] < 0 for r in R), new=sum(r['new'] for r in R), five=five, hero=hero, second=[second['sym'], second['peak']]); (D / 'data/film.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(time.strftime('%d %b %H:%M UTC', time.gmtime(at)), {k: out[k] for k in ('n', 'up', 'down', 'new', 'second')})
for r in five + [hero]: print(f"{r['sym']:9}{r['net'][:5]:6}day {r['day']:+7.1f} since {r['since']:+7.1f} peak {r['peak']:+7.1f} found ${r['ip'] * r['mult']:,.0f} top ${r['ip'] * (1 + r['peak'] / 100) * r['mult']:,.0f} now ${r['px'] * r['mult']:,.0f} {r['quote']['symbol']} dev {r['dev']} {r['pic'] is not None}")
