"""How far a token is below its own top, with a price history that was checked (27/12/2026).

The case: GeckoTerminal told that $RATTLE was worth US$ 420 thousand, flat, for four days. On the chain (and on DEX Screener) it had fallen
from US$ 499 thousand to US$ 29 thousand. The fall rules read those candles, so they saw nothing, and the token entered the list already
88% below its top. Now:

1. the hourly candles are compared with what DEX Screener says the same pool was worth now, 1 h, 6 h and 24 h ago. Candles that tell
   another price are not used;
2. then (and when no candle came) the price is read where it is made: every swap of the pool, on the chain. The last swap is the price of
   now, the others are counted from it (the coin on the other side is taken at the value of today);
3. a token is out when it is far below the top of the last 72 h (policy max_drawdown_pct) or of its whole life (critical_drawdown_pct; the
   owner, 27/12/2026: "esse token caiu 94% ... isso nao pode ficar no site"). The tops are the second best hour, never one wick.
"""
import math
import time

import rpc

HOUR = 3600
SWAP_V4 = '0x40e9cecb9f5f1f1c5b9c97dec2917b7ee92e57ba5563708daca94dd84ad7112f'
SWAP_V3 = '0xc42079f94a6350d7e6235f29174924f928cc2ac818eb64fed8004e115fbcca67'
SYNC_V2 = '0x1c411e9a96e071241c2f21f7726b17ae89e3cab4c78be50e062b03a9fffbbad1'
SPAN = {'robinhood': 10_000_000, 'base': 50_000}      # blocks per query with one address and one value per topic
DAYS = {'robinhood': 41, 'base': 27}                  # as far back as the hourly candles go; the public node of Base keeps ~28 days
OFF = math.log(2)                                     # candles twice as high, or half, are of another price


def agrees(c, price, change, now):
    """The candles tell the same story as the quote? c = [[when, open, high, low, close, volume], ...] old to new."""
    if not c or not price:
        return False
    far = []
    for h, chg in [(0, 0)] + [(int(k[1:]), (change or {}).get(k)) for k in ('h1', 'h6', 'h24')]:
        if chg is None or chg <= -99.9 or c[0][0] > now - h * HOUR:
            continue
        then = [x for x in c if x[0] <= now - h * HOUR]
        far.append(abs(math.log(then[-1][4] * (1 + chg / 100) / price)))
    far.sort()
    return not far or (far[(len(far) - 1) // 2] + far[len(far) // 2]) / 2 <= OFF


def swaps(logs, first):
    """[(block, price in raw units of the other coin)] of the token; first = the token is the first coin of the pool."""
    out = []
    for lg in logs:
        d = lg['data'][2:]
        w = [int(d[i:i + 64], 16) for i in range(0, len(d) - 63, 64)]
        if lg['topics'][0] == SYNC_V2:
            p = w[1] / w[0] if w[0] and w[1] else 0
        else:
            p = (w[2] / 2 ** 96) ** 2
        if p > 0:
            out.append((int(lg['blockNumber'], 16), p if first else 1 / p))
    return out


def hours(chain, pool, token, quote, price, born, now, manager):
    """Hourly candles made from the swaps of the pool, in US$. The last swap is worth `price`."""
    head = rpc.head(chain)
    since = max(born or 0, now - DAYS[chain] * 86400)
    lo = max(1, head - int((now - since) / rpc.BLOCK_S[chain]) - 20_000)
    clock = rpc.block_times(chain, [lo, (lo + head) // 2, head])
    if len(pool) == 66:
        logs = rpc.logs(chain, lo, head, [SWAP_V4, pool], address=manager, span=SPAN[chain], workers=5)
    else:
        logs = rpc.logs(chain, lo, head, [SWAP_V3], address=pool, span=SPAN[chain], workers=5) or \
            rpc.logs(chain, lo, head, [SYNC_V2], address=pool, span=SPAN[chain], workers=5)
    rows = swaps(logs, token.lower() < quote.lower())
    if not rows:
        return []
    pts = sorted(clock.items())

    def when(b):
        for (b0, t0), (b1, t1) in zip(pts, pts[1:]):
            if b <= b1 or b1 == pts[-1][0]:
                return t0 + (t1 - t0) * (b - b0) / max(1, b1 - b0)
        return now
    k, out = price / rows[-1][1], {}
    for b, p in rows:
        t, v = int(when(b) // HOUR * HOUR), p * k
        x = out.get(t)
        if x is None:
            out[t] = [t, v, v, v, v, 0]
        else:
            x[2], x[3], x[4] = max(x[2], v), min(x[3], v), v
    return [out[t] for t in sorted(out)]


def second(values):
    v = sorted(values)
    return v[-2] if len(v) >= 2 else v[-1] if v else None


def measure(row, c, chain, manager, th, now=None):
    """Writes on the row: drawdownPct (72 h), lifeDropPct, high72h, floor (the price under which it is out) and pathFrom. False = not read."""
    now, price = now or time.time(), row.get('priceUsd')
    src = 'candles'
    if len(c or []) < 6 or not agrees(c, price, row.get('change'), now):
        wrong = bool(c) and not agrees(c, price, row.get('change'), now)
        try:
            got = hours(chain, row['pool'].lower(), row['token'], row['quote'], price, row.get('createdAt'), now, manager) if row.get('quote') and price else []
        except Exception:  # noqa: BLE001
            got = []
        if got:
            c, src = got, 'chain'
        elif wrong or not c:
            return False
    row['pathFrom'] = src
    if len(c) < 6:                                        # younger than six hours of trading: nothing to compare with yet
        row['drawdownPct'] = None
        return True
    recent = [x for x in c if x[0] >= now - 72 * HOUR] or c
    top3, top = second([x[2] for x in recent]), second([x[4] for x in c])
    row['high72h'] = top3
    row['drawdownPct'] = round(100 * (1 - price / top3), 1) if top3 and price else None
    row['lifeDropPct'] = round(100 * (1 - price / top), 1) if top and price else None
    row['floor'] = max((1 - th['max_drawdown_pct'] / 100) * (top3 or 0), (1 - th['critical_drawdown_pct'] / 100) * (top or 0))
    return True


def fell(row, th):
    return (row.get('drawdownPct') or 0) >= th['max_drawdown_pct'] or (row.get('lifeDropPct') or 0) >= th['critical_drawdown_pct']


# ---------------------------------------------------------------- floors for the build
def floors():
    """The tokens on the site now, measured from the chain: data/nexora_price_floor.json. The page uses it until the servers' lists bring
    their own `fp`, so a token that fell leaves with the publication and does not wait for the robots."""
    import concurrent.futures as cf
    import json
    import os
    import urllib.request
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    th = json.loads((root / 'risk-intelligence/policy.json').read_text())['thresholds']
    manager = {'robinhood': '0x8366a39cc670b4001a1121b8f6a443a643e40951', 'base': '0x498581ff718922c3f8e6a244956af099b2652b2b'}

    def get(url):
        req = urllib.request.Request(url, headers={'User-Agent': 'nexora-research/0.1', 'Accept': 'application/json'})
        return json.loads(urllib.request.urlopen(req, timeout=25).read())
    act, now, out, jobs = get(os.environ.get('NEXORA_SITE', 'https://nexorapons.app') + '/api/activity'), time.time(), {}, []
    for chain, key in (('robinhood', 'top'), ('base', 'base')):
        d = act.get(key) or {}
        pools = {t['pool'].lower(): t['token'].lower() for t in d.get('list') or [] if t.get('pool') and t.get('token')}
        toks = sorted(set(pools.values()))
        for i in range(0, len(toks), 30):
            for p in get(f'https://api.dexscreener.com/tokens/v1/{chain}/' + ','.join(toks[i:i + 30])):
                if p['pairAddress'].lower() in pools:
                    jobs.append((chain, p))

    def one(job):
        chain, p = job
        r = {'token': p['baseToken']['address'].lower(), 'symbol': p['baseToken'].get('symbol'), 'pool': p['pairAddress'].lower(),
             'quote': p['quoteToken']['address'].lower(), 'priceUsd': float(p['priceUsd']), 'change': p.get('priceChange') or {}, 'createdAt': (p.get('pairCreatedAt') or 0) / 1000}
        return r, measure(r, [], chain, manager[chain], th, now)
    with cf.ThreadPoolExecutor(3) as ex:
        for r, ok in ex.map(one, jobs):
            if ok and r.get('floor'):
                out[r['token']] = [float(f"{r['floor']:.6g}"), r['drawdownPct'], r['lifeDropPct']]
                if fell(r, th):
                    print(f"{r['symbol']:<12} 72h -{r['drawdownPct']}%  life -{r['lifeDropPct']}%  OUT")
            elif not ok:
                print(f"{r['symbol']:<12} not read")
    (root / 'data/nexora_price_floor.json').write_text(json.dumps({'at': int(now), 'floor': dict(sorted(out.items()))}).replace('], ', '],\n') + '\n')
    print(len(out), 'of', len(jobs), 'tokens measured')


if __name__ == '__main__':
    floors()
