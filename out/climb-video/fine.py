"""The climb of the first three, minute by minute (GeckoTerminal, 1 minute candles of the pool of the quote), into data.json: r['m'] = [when, close]. The 15 minute ones hide a climb that took five minutes."""
import json, pathlib, subprocess, time, concurrent.futures as cf
D = pathlib.Path(__file__).resolve().parent; d = json.loads((D / 'data.json').read_text())
def go(r):
    q = json.loads(subprocess.run(['curl', '-s', '-m', '20', f"https://api.dexscreener.com/tokens/v1/{r['net']}/{r['t']}"], capture_output=True).stdout); p = max(q, key=lambda x: (x.get('liquidity') or {}).get('usd', 0))['pairAddress']
    for k in range(6):
        x = subprocess.run(['curl', '-s', '-m', '20', f"https://api.geckoterminal.com/api/v2/networks/{r['net']}/pools/{p}/ohlcv/minute?aggregate=1&limit=1000&currency=usd&token={r['t']}"], capture_output=True).stdout
        try: o = json.loads(x)['data']['attributes']['ohlcv_list']; break
        except Exception: o = []; time.sleep(3 + 2 * k)
    r['m'] = sorted([c[0], c[4], c[2]] for c in o if c[0] <= d['at']); return r['sym'], len(r['m']), [((c[0] - r['born']) // 60, round((c[1] / (r['px'] / (1 + r['c24'] / 100)) - 1) * 100)) for c in r['m']][:40]
with cf.ThreadPoolExecutor(3) as ex:
    for x in ex.map(go, [r for r in d['climb'][:3] if not r.get('m')]): print(*x)
(D / 'data.json').write_text(json.dumps(d))
