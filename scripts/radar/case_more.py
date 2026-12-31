"""MANDY FILES, the three cases of 24/12/2026 (called by case_files.py). Read on the chain, nothing typed in.

  suitcase  BASE. The same ETH opens one token after another: a new wallet launches, puts the money in the pool, takes it out
            minutes later and hands it to the next new wallet. Every pool with no hook opened in ETH since `born` is counted.
  robot     a contract that buys Pons launches in the first seconds: every buy, every sale, what went in and what came out.
  twins     tokens that share one name: how many there are, who launched each, and what is left of them in the market.
  bread     24/12/2026, case 012: one wallet that launches a token about whatever people are talking about, buys a slice inside the
            launch and is out in seconds. Both factories of Pons are read (the new one has its own events and its own curve).

Launches of the last 48 h come from red_flags.py (its red_flags.json; pass the folder in NEXORA_FLAGS).
"""
import calendar
import collections
import concurrent.futures as cf
import json
import os
import re
import time
import urllib.request
from pathlib import Path

import rpc
import token_gate as tg
from pool_lp import INIT, MODIFY, NATIVE, modify

BASE, BASE_PM, BASE_USDC = 'base', '0x498581ff718922c3f8e6a244956af099b2652b2b', '0x833589fcd6edb6e08f4c7c32d4f71b54bda02913'
V4_SWAP = tg.topic('Swap(bytes32,address,int128,int128,uint160,uint128,int24,uint24)')


def _signed(h):
    v = int(h, 16)
    return v - (1 << 256) if v >> 255 else v


def _all(chain, keys, call, fast=False, workers=4):
    """key -> answer for every key; what the node leaves out is asked again."""
    got, left = {}, list(dict.fromkeys(keys))
    for _ in range(6):
        if not left:
            return got
        for k, r in zip(left, rpc.batch(chain, [call(k) for k in left], workers=workers, fast=fast)):
            if r is not None:
                got[k] = r
        left = [k for k in left if k not in got]
    raise SystemExit(f'{len(left)} answers missing on {chain}: run again')


def _text(r):
    from red_flags import text
    return text(r) if r and r != '0x' else '?'


def suitcase(c, head_, log=print):
    head = c.get('upto') or rpc.head(BASE) - 20                              # upto: the block of the reading that closed the file
    windows = [(a, min(a + 44_999, head)) for a in range(c['born'], head + 1, 45_000)]

    def opened(w):
        out = []
        for lg in rpc.logs(BASE, *w, [INIT, None, rpc.pad(NATIVE)], address=BASE_PM, span=45_000, workers=1):
            if int(lg['data'][2:][128:192], 16) == 0:                       # no hook: anybody can take the liquidity out
                out.append({'pool': lg['topics'][1].lower(), 't': rpc.unpad(lg['topics'][3]), 'b': int(lg['blockNumber'], 16), 'tx': lg['transactionHash']})
        return out
    with cf.ThreadPoolExecutor(6) as ex:
        pools = [p for r in ex.map(opened, windows) for p in r]
    tx = _all(BASE, [p['tx'] for p in pools], lambda h: ('eth_getTransactionByHash', [h]), workers=6)
    for p in pools:
        p.update({'dev': tx[p['tx']]['from'].lower(), 'eth': int(tx[p['tx']]['value'], 16) / 1e18})
    bags = []
    for size in c['sizes']:                                                  # the exact amount is the fingerprint of the suitcase
        s = [p for p in pools if abs(p['eth'] - size) < 1e-5]
        bags.append({'eth': size, 'n': len(s), 'devs': len({p['dev'] for p in s}), 'b0': s[0]['b'], 'b1': s[-1]['b'], 'rows': s})
        log(f"  bag {size} ETH: {len(s)} launches, {bags[-1]['devs']} wallets")
    main = bags[0]['rows']
    aside = sum(abs(p['eth'] - c['aside']) < 1e-5 for p in pools)            # an amount that goes through the contract only sometimes: told, not counted
    cut = head - 24 * 18_000                                                 # one day on Base (0.2 s a block)
    run = main[-c['show'] - 1:]
    ev = collections.defaultdict(list)
    day = [p for b in bags for p in b['rows'] if p['b'] >= cut]              # the last day of every bag, to time the suitcase
    ids = list(dict.fromkeys([p['pool'] for p in run + day]))
    lo = min(p['b'] for p in run + day)
    for i in range(0, len(ids), 300):
        for lg in rpc.logs(BASE, lo, head, [MODIFY, ids[i:i + 300]], address=BASE_PM, span=45_000, workers=6):
            e = modify(lg)
            ev[e['pool']].append(e)
    tm = rpc.block_times(BASE, sorted({e['block'] for v in ev.values() for e in v} | {p['b'] for p in run + day} | {head} | {b[k] for b in bags for k in ('b0', 'b1')}))

    def shut(p):
        """The removal that empties the pool, or None while the money is still in it."""
        v = sorted(ev[p['pool']], key=lambda e: e['block'])
        put = sum(e['delta'] for e in v if e['delta'] > 0)
        out = -sum(e['delta'] for e in v if e['delta'] < 0)
        return v[-1] if put and out >= .99 * put else None
    secs = {b['eth']: sorted(tm[shut(p)['block']] - tm[p['b']] for p in b['rows'] if p['b'] >= cut and shut(p)) for b in bags}
    one = [p for p in main if p['b'] >= cut]
    overlap = sum(1 for a, b in zip(one, one[1:]) if shut(a) and b['b'] < shut(a)['block'])
    # the hand-over: all the ETH of the wallet that just emptied the pool goes to the wallet that opens the next one
    nonce = _all(BASE, [p['dev'] for p in run], lambda a: ('eth_getTransactionCount', [a, 'latest']))
    sent = _all(BASE, [(p['dev'], i) for p in run for i in range(min(40, int(nonce[p['dev']], 16)))], lambda k: ('eth_getTransactionBySenderAndNonce', [k[0], hex(k[1])]))
    sym = _all(BASE, [p['t'] for p in run], lambda t: ('eth_call', [{'to': t, 'data': '0x95d89b41'}, 'latest']))
    devs, rows = {p['dev'] for p in main}, []
    for p, nx in zip(run, run[1:]):
        out = shut(p)
        mine = sorted((t for (a, _), t in sent.items() if a == p['dev']), key=lambda t: int(t['nonce'], 16))
        hop = next((t for t in mine if out and int(t['blockNumber'], 16) >= out['block'] and int(t['value'], 16) / 1e18 > p['eth'] * .9), None)
        to = hop and hop['to'].lower()
        rows.append({'t': p['t'], 's': _text(sym[p['t']]), 'dev': p['dev'], 'ts': tm[p['b']], 'tx': p['tx'], 'eth': round(p['eth'], 6), 'sold': 1 if out else 0,
                     'ss': tm[out['block']] - tm[p['b']] if out else None, 'stx': out['tx'] if out else None, 'n': int(nonce[p['dev']], 16),
                     'hop': [to, round(int(hop['value'], 16) / 1e18, 3), hop['hash'], int(to == nx['dev']), int(to in devs)] if hop else None})
    # who trades in the pool while the money is in: wallets that go through the farm's contract, and anybody else
    # (28/12/2026: the crowd began to buy through the common router too, so it is known by the list of who is paid at every launch, read by case_suitcase.py)
    farm, trades = set(json.loads((Path(__file__).resolve().parents[2] / 'data/research' / c['end']).read_text())['crowd']) if c.get('end') else set(), 0

    def swaps(p):
        o = shut(p)
        return rpc.logs(BASE, p['b'], o['block'] if o else head, [V4_SWAP, p['pool']], address=BASE_PM, span=45_000, workers=1)
    with cf.ThreadPoolExecutor(5) as ex:
        lgs = [lg for r in ex.map(swaps, run[:-1]) for lg in r]
    by = _all(BASE, [lg['transactionHash'] for lg in lgs], lambda h: ('eth_getTransactionByHash', [h]), workers=6)
    for lg in lgs:
        t = by[lg['transactionHash']]
        if (t['to'] or '').lower() == c['wallet']:
            farm.add(t['from'].lower())
    out_eth, out_who, vol, farm = 0, set(), 0, farm & {t['from'].lower() for t in by.values()}
    for lg in lgs:
        t, v = by[lg['transactionHash']], _signed(lg['data'][2:66]) / 1e18
        trades += 1
        vol += abs(v)
        if t['from'].lower() not in farm and t['from'].lower() not in devs and t['from'].lower() not in {p['dev'] for p in day} and v < 0:
            out_who.add(t['from'].lower())
            out_eth -= v
    # every amount, a sample along its whole life: is the token of that wallet made by the same contract
    via = []
    for b in bags:
        some = b['rows'][::max(1, len(b['rows']) // 20)][:20]
        cnt = _all(BASE, [p['dev'] for p in some], lambda a: ('eth_getTransactionCount', [a, 'latest']))
        first = _all(BASE, [(p['dev'], i) for p in some for i in range(min(8, int(cnt[p['dev']], 16)))], lambda k: ('eth_getTransactionBySenderAndNonce', [k[0], hex(k[1])]))
        via.append([sum(any(k[0] == p['dev'] and (t['to'] or '').lower() == c['wallet'] for k, t in first.items()) for p in some), len(some)])
    assert all(a == n for a, n in via), ('an amount that does not go through the contract', via)       # it would be another operation: leave it out
    days = collections.Counter()
    for b in bags:
        for p in b['rows']:
            days[(p['b'] - c['born']) // 432_000] += 1                       # 24 h slices counted from the birth of the contract
    n = sum(b['n'] for b in bags)
    return {'chain': BASE, 'wallet': c['wallet'], 'rows': rows, 'at': tm[head], 'born': c['bornTs'], 'pools': len(pools), 'n': n, 'devs': len({p['dev'] for b in bags for p in b['rows']}),
            'bags': [{'eth': b['eth'], 'n': b['n'], 'devs': b['devs'], 'first': tm[b['b0']], 'last': tm[b['b1']], 'day': len(secs[b['eth']]),
                      'sec': secs[b['eth']][len(secs[b['eth']]) // 2] if secs[b['eth']] else None, 'via': v} for b, v in zip(bags, via)],
            'aside': [c['aside'], aside], 'overlap': overlap, 'oneDay': len(one), 'days': [days[i] for i in range(max(days) + 1)], 'swaps': trades, 'vol': round(vol, 1), 'crew': len(farm),
            'others': len(out_who), 'othersEth': round(out_eth, 3)}


def _flags():
    f = Path(os.environ.get('NEXORA_FLAGS') or '.') / 'red_flags.json'
    d = json.loads(f.read_text())
    return d['head'], d['hours'], sorted(d['tokens'], key=lambda r: r['block'])


STATE = ['https://robinhood.api.pocket.network', 'https://rpc.nodeflare.app/robinhood/public']      # the nodes that keep old balances (api/_scan_sends.cjs)


def _balances(wallet, blocks):
    """ETH of a wallet at each of these blocks. The amounts of the swaps leave out the fees: only the balance tells what a trade cost."""
    def one(b):
        for i in range(8):
            req = urllib.request.Request(STATE[i % 2], data=json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'eth_getBalance', 'params': [wallet, hex(b)]}).encode(), headers=rpc.UA)
            try:
                return int(json.load(urllib.request.urlopen(req, timeout=20))['result'], 16) / 1e18
            except Exception:  # noqa: BLE001
                time.sleep(.4 * i)
        raise SystemExit(f'balance at block {b} missing: run again')
    blocks = sorted(set(blocks))
    with cf.ThreadPoolExecutor(12) as ex:
        return dict(zip(blocks, ex.map(one, blocks)))


def robot(c, head_, log=print):
    import case_files as F
    w, (head, hours, launches) = c['wallet'], _flags()
    L = {r['token']: r for r in launches}
    lo = launches[0]['block']
    with cf.ThreadPoolExecutor(2) as ex:
        inn, out = ex.map(lambda s: rpc.logs(F.C, lo, head, [rpc.TRANSFER, None, rpc.pad(w)] if s == 'in' else [rpc.TRANSFER, rpc.pad(w)], span=30_000, workers=1), ('in', 'out'))
    inn = [lg for lg in inn if lg['address'].lower() in L]
    mine = {lg['address'].lower() for lg in inn}
    out = [lg for lg in out if lg['address'].lower() in mine]
    rc = F.receipts([lg['transactionHash'] for lg in inn + out])
    who = F.txs([lg['transactionHash'] for lg in inn + out])
    tm = F.times([F.block(lg) for lg in inn + out] + [L[t]['block'] for t in mine] + [head])
    bal = _balances(w, [b + d for lg in inn + out for b in [F.block(lg)] for d in (-1, 0)])
    pool, rows = {}, []
    for t in sorted(mine, key=lambda t: L[t]['block']):
        a, b = [lg for lg in inn if lg['address'].lower() == t], [lg for lg in out if lg['address'].lower() == t]
        paid, back = (sum(bal[b] - bal[b - 1] for b in {F.block(lg) for lg in v}) for v in (a, b))
        paid = -paid
        pool[t] = next(lg['topics'][1] for lg in rc[a[0]['transactionHash']]['logs'] if lg['topics'][0] == V4_SWAP)
        b0, b1 = F.block(a[0]), F.block(b[0]) if b else None
        got, sold = sum(map(F.raw, a)), sum(map(F.raw, b))
        rows.append({'t': t, 's': L[t]['symbol'], 'dev': L[t]['dev'], 'ts': tm[L[t]['block']], 'tx': L[t]['launchTx'], 'late': b0 - L[t]['block'], 'hs': tm[b0] - tm[L[t]['block']], 'htx': a[0]['transactionHash'],
                     'pct': F.pct(got), 'paid': round(paid, 4), 'back': round(back, 4), 'net': round(back - paid, 4), 'sold': F.pct(sold),
                     'ss': tm[b1] - tm[b0] if b else None, 'stx': b[0]['transactionHash'] if b else None, 'b': [b0, b1], 'dsold': L[t]['sold']})
    # who bought while the robot held it: these buys are what its sale is paid with
    pos = {pool[r['t']]: r for r in rows if r['stx']}
    others = collections.defaultdict(lambda: [0, 0.0])
    ids = sorted(pos, key=lambda p: pos[p]['b'][0])
    for a in range(lo, head + 1, 100_000):
        z = a + 99_999
        near = [p for p in ids if pos[p]['b'][0] <= z and pos[p]['b'][1] >= a]
        if not near:
            continue
        for lg in rpc.logs(F.C, a, min(z, head), [V4_SWAP, near], address=tg.POOL_MANAGER, span=100_000, workers=1):
            r, b, v = pos[lg['topics'][1]], F.block(lg), _signed(lg['data'][2:66]) / 1e18
            if r['b'][0] < b < r['b'][1] and v < 0:                          # ETH went in: somebody bought after the robot
                others[r['t']][0] += 1
                others[r['t']][1] -= v
    for r in rows:
        r['after'] = [others[r['t']][0], round(others[r['t']][1], 4)]
        del r['b']
    hands = collections.Counter(who[lg['transactionHash']]['from'].lower() for lg in inn)
    sells = collections.Counter(who[lg['transactionHash']]['from'].lower() for lg in out)
    done = [r for r in rows if r['stx']]
    mid = lambda k: sorted(r[k] for r in done)[len(done) // 2]             # noqa: E731
    return {'wallet': w, 'rows': rows[-c['show']:], 'rest': rows[:-c['show']], 'at': tm[head], 'hours': hours, 'launches': len(launches), 'devs': len({r['dev'] for r in rows}), 'late': mid('late'), 'hold': mid('ss'),
            'paid': round(sum(r['paid'] for r in done), 3), 'back': round(sum(r['back'] for r in done), 3), 'net': round(sum(r['net'] for r in done), 3),
            'win': sum(r['net'] > 0 for r in done), 'loss': sum(r['net'] <= 0 for r in done), 'hands': len(hands), 'seller': sells.most_common(1)[0], 'sellers': len(sells),
            'bal': [round(bal[min(bal)], 4), round(bal[max(bal)], 4)], 'after': [sum(r['after'][0] for r in done), round(sum(r['after'][1] for r in done), 2)]}


def _pairs(tokens):
    """The biggest pair of each token on DEX Screener right now (public API, 30 tokens a call)."""
    out = {}
    for i in range(0, len(tokens), 30):
        req = urllib.request.Request('https://api.dexscreener.com/tokens/v1/robinhood/' + ','.join(tokens[i:i + 30]), headers=rpc.UA)
        for p in json.load(urllib.request.urlopen(req, timeout=30)):
            t, liq = p['baseToken']['address'].lower(), (p.get('liquidity') or {}).get('usd') or 0
            if t not in out or liq > out[t]['liq']:
                out[t] = {'liq': round(liq), 'fdv': round(p.get('fdv') or 0), 'v24': round((p.get('volume') or {}).get('h24') or 0), 'x24': sum(((p.get('txns') or {}).get('h24') or {}).values())}
    return out


def twins(c, head_, log=print):
    import case_files as F
    head, hours, launches = _flags()
    rows = [r for r in launches if r['symbol'].upper() in c['names']]
    tm = F.times([r['block'] for r in rows] + [head] + [r['block'] + int(r['first'] * 10) for r in rows if r['first'] is not None])
    now, at = _pairs([r['token'] for r in rows]), int(time.time())
    out = []
    for r in rows:
        s = next((m for m in r['moves'] if m['sold']), None)
        out.append({'g': r['symbol'].upper(), 't': r['token'], 's': r['symbol'], 'dev': r['dev'], 'ts': tm[r['block']], 'tx': r['launchTx'], 'got': round(r['got'], 2), 'sold': round(r['sold'], 2),
                    'ss': s and round(s['sec']), 'stx': s and s['tx'], 'mkt': now.get(r['token'])})
    groups = {}
    for g in c['names']:
        v = [r for r in out if r['g'] == g]
        groups[g] = {'n': len(v), 'devs': len({r['dev'] for r in v}), 'first': v[0]['ts'], 'last': v[-1]['ts'], 'sold': sum(r['sold'] > 0 for r in v), 'live': sum((r['mkt'] or {}).get('v24', 0) >= c['alive'] for r in v)}
        log(' ', g, groups[g])
    assert groups[c['names'][0]]['n'] and c['token'] in {r['t'] for r in out}
    real = next(r for r in out if r['t'] == c['token'])
    return {'token': c['token'], 'dev': real['dev'], 'rows': out, 'at': tm[head], 'mktAt': at, 'hours': hours, 'launches': len(launches), 'groups': groups, 'alive': c['alive']}


# ---- bread: the launches of one wallet, with the money of every sale
PONS2, PONS2_CREATED = '0x7ed598bcef8bd9edd8c97a195c6d13f40801ec7e', '0x8d4aad4953d0ca700d468f3753aa14432d1b35b43ec6409f051fb6aa43a89607'      # token, pool, creator in the topics
CURVE_SELL = '0x8113d738'                # the sale event of the curve of the new Pons (a curve paid in ETH leaves no other mark in the receipt)
ZERO = '0x' + '0' * 40
RUDE = ('nigg', 'penis', 'dickshit', 'pussy')      # names that are a slur or a dirty word: the launch counts, the word is not published


def _paid(receipt, token, wallet):
    """(is it a sale, ETH that came out, USDG that came out of the pool) of a transaction where the wallet let go of the token. On the new curve of
    Pons the pool has its own event and pays a router, not the wallet: a sale is the token reaching an address that, in the same
    transaction, pays out USDG or WETH (or a Uniswap v4 swap, as everywhere else)."""
    import case_files as F
    mv = [(lg['address'].lower(), rpc.unpad(lg['topics'][1]), rpc.unpad(lg['topics'][2]), int(lg['data'], 16)) for lg in receipt['logs'] if lg['topics'] and lg['topics'][0] == rpc.TRANSFER and len(lg['topics']) == 3]
    ends = {b for t, a, b, v in mv if t == token} - {wallet}
    usd = sum(v for t, a, b, v in mv if t == tg.USDG and a in ends and b not in ends | {tg.POOL_MANAGER}) / 1e6
    if not usd:
        usd = max([v for t, a, b, v in mv if t == tg.USDG and a in ends] or [0]) / 1e6
    eth = sum(v for t, a, b, v in mv if t == tg.WETH and b == ZERO) / 1e18 or max(0, F.swap_eth(receipt))
    curve = any(lg['topics'] and lg['topics'][0].startswith(CURVE_SELL) and lg['address'].lower() in ends for lg in receipt['logs'])
    return bool(usd or eth) or curve or tg._sold_in(receipt, wallet), eth, usd


def bread(c, head, log=print):
    import case_files as F
    w, t0 = c['wallet'], 1
    made = {}
    for f, tp in ((tg.PONS_FACTORY, [tg.PONS_CREATED, None, rpc.pad(w)]), (PONS2, [PONS2_CREATED, None, None, rpc.pad(w)])):
        for lg in rpc.logs(F.C, t0, head, tp, address=f, span=9_500_000, workers=3):
            made.setdefault(rpc.unpad(lg['topics'][1]), (F.block(lg), lg['transactionHash']))
    L = sorted((b, t, tx) for t, (b, tx) in made.items())
    with cf.ThreadPoolExecutor(5) as ex:
        out = dict(ex.map(lambda x: (x[1], F.transfers(w, x[0], min(head, x[0] + 9_000_000), token=x[1])), L))
        inn = dict(ex.map(lambda x: (x[1], F.transfers(w, x[0], min(head, x[0] + 9_000_000), token=x[1], side='in')), L))
    ltx, sym = F.txs([x[2] for x in L]), F.symbols([x[1] for x in L])
    rc = F.receipts([x[2] for x in L] + [lg['transactionHash'] for v in out.values() for lg in v])
    tm = F.times([x[0] for x in L] + [head] + [F.block(lg) for v in out.values() for lg in v])
    rows, sales = [], []
    for b, t, tx in L:
        go = [lg for lg in out[t] if lg['transactionHash'] != tx]
        pay = [(lg, *_paid(rc[lg['transactionHash']], t, w)) for lg in go]
        s = [x for x in pay if x[1]]
        spent = sum(int(lg['data'], 16) for lg in rc[tx]['logs'] if lg['address'].lower() == tg.USDG and lg['topics'][0] == rpc.TRANSFER and rpc.unpad(lg['topics'][1]) == w) / 1e6
        r = {'t': t, 's': sym[t], 'dev': w, 'ts': tm[b], 'tx': tx, 'eth': round(int(ltx[tx]['value'], 16) / 1e18, 4), 'usd': round(spent, 2), 'got': F.pct(sum(map(F.raw, inn[t]))),
             'sold': F.pct(sum(F.raw(x[0]) for x in s)), 'gone': F.pct(sum(map(F.raw, go))), 'ss': tm[F.block(s[0][0])] - tm[b] if s else None, 'se': tm[F.block(s[-1][0])] - tm[b] if s else None,
             'stx': s[0][0]['transactionHash'] if s else None, 'n': len(s), 'back': round(sum(x[2] for x in s), 4), 'backUsd': round(sum(x[3] for x in s), 2)}
        rows.append(r)
        if t == c['token']:
            usd = 0
            for lg, _, e, u in s:
                usd += u
                sales.append([tm[F.block(lg)] - tm[b], F.pct(F.raw(lg)), round(e, 4), round(u, 2), lg['transactionHash']])
        log(f"  {r['s']:<14} got {r['got']} sold {r['sold']} gone {r['gone']} in {r['ss']}-{r['se']} s, {r['n']} sales, paid {r['eth']} ETH + {r['usd']} USDG, back {r['back']} ETH / {r['backUsd']} USDG")
    b0 = next(b for b, t, _ in L if t == c['token'])
    bal = collections.Counter()
    for lg in rpc.logs(F.C, b0, head, [rpc.TRANSFER], address=c['token'], span=1500, workers=4):
        bal[rpc.unpad(lg['topics'][1])] -= F.raw(lg)
        bal[rpc.unpad(lg['topics'][2])] += F.raw(lg)
    assert bal[w] == 0, 'the dev has the token again: write it differently'
    req = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers=rpc.UA), timeout=30))      # noqa: E731
    pair = max(req('https://api.dexscreener.com/token-pairs/v1/robinhood/' + c['token']), key=lambda p: (p.get('volume') or {}).get('h24') or 0)
    supply = pair['fdv'] / float(pair['priceUsd'])
    px = sorted(req(f"https://api.geckoterminal.com/api/v2/networks/robinhood/pools/{pair['pairAddress']}/ohlcv/minute?aggregate=1&limit=1000&currency=usd")['data']['attributes']['ohlcv_list'])
    assert all(r['gone'] >= r['got'] - .01 for r in rows if r['n'] or r['gone']), 'a launch where something was left: write it differently'
    for r in rows:
        if any(k in r['s'].lower() for k in RUDE):
            r['s'] = '█████'
    known = [r for r in rows if r['usd'] > 10 and r['backUsd']]              # launches paid in dollars and sold for dollars: the only ones whose result can be read
    step = max(1, len(px) // 48)
    cut = lambda r: {k: v for k, v in r.items() if k not in ('dev', 'gone', 'back', 'eth')}      # noqa: E731
    return {'token': c['token'], 's': sym[c['token']], 'wallet': w, 'post': c['post'], 'rows': rows[-c['show']:], 'rest': [cut(r) for r in rows[:-c['show']]], 'money': {'n': len(known), 'in': round(sum(r['usd'] for r in known)), 'out': round(sum(r['backUsd'] for r in known)),
            'loss': sum(r['backUsd'] < r['usd'] for r in known)}, 'at': tm[head], 'sales': sales, 'spent': next(r['usd'] for r in rows if r['t'] == c['token']), 'made': round(usd, 2),
            'holders': sum(v > 0 for v in bal.values()), 'mkt': {'at': int(time.time()), 'fdv': round(pair['fdv']), 'liq': round((pair.get('liquidity') or {}).get('usd') or 0), 'v24': round(pair['volume']['h24']), 'pool': pair['pairAddress']},
            'peak': [max(px, key=lambda x: x[2])[0], round(max(x[2] for x in px) * supply)], 'px': [[x[0], round(x[4] * supply)] for x in px[::step]]}


def strings(c, head, log=print):
    """Case 013: everything comes from the reading in data/research/ (case_strings.py, on-chain, up to one block); here it is made small and checked again."""
    J = json.loads((Path(__file__).resolve().parents[2] / 'data/research' / c['study']).read_text())
    W, F = J['roles'], collections.defaultdict(list)
    for f in J['flows']:
        F[f['from'], f['to']].append(f)
    three = lambda d: [d.get(k, 0) for k in ('crowd', 'crew', 'out')]      # noqa: E731
    rows = [{'t': r['t'], 's': r['s'], 'dev': W['creator'], 'ts': r['ts'], 'tx': r['tx'], 'hts': r['payTs'], 'htx': r['pay'], 'eth': r['eth'], 'took': r['took'], 'tookN': r['took_n'], 'b': three(r['buys']), 'eb': three(r['eBuy']), 'es': three(r['eSell']), 'ow': r['outWallets'], 'sold': 0} for r in J['rows']]
    tot = {k: [round(sum(r[k][i] for r in rows), 4) for i in range(3)] for k in ('b', 'eb', 'es')}
    payers = ['payer1', 'payer2', 'payer3', 'payer4']
    side = lambda P: [sum(f['n'] for f in P), round(sum(f['eth'] for f in P), 4), min(f['first'] for f in P), max(f['last'] for f in P), max(P, key=lambda f: f['txEth'])['tx']]      # noqa: E731
    pool = lambda q: {'pool': q['pool'], 'tx': q['openTx'], 'ex': q['tx'], 'from': q['from'], 'to': q['to'], 'trades': q['trades'], 'out': [q['by'].get('out', 0), q['wallets'].get('out', 0), q['eth'].get('out', 0)], 'fed': q['wallets'].get('till2', 0) + q['wallets'].get('payer5', 0), 'fedBy': [q['wallets'].get('till2', 0), q['wallets'].get('payer5', 0)], 'eth': round(q['eth'].get('till2', 0) + q['eth'].get('payer5', 0), 1)}      # noqa: E731
    p1, p2 = map(pool, J['chonk']['pools'])
    day = max(e['ts'] for e in J['exits']) - 3600
    v = J['vault']
    out = {'wallet': W['till1'], 'at': J['at'], 'block': J['block'], 'roles': W, 'rows': rows, 'tot': tot, 'crowd': J['crowd'], 'crew': J['crew'], 'paid': min(J['crowdPaid'].values()), 'crowdPaid': J['crowdPaid'],
           'flow': {'out': side([f for p in payers for f in F['till1', p]]), 'back': side([f for p in payers for f in F[p, 'till1']]), 'by': [[p, *(round(sum(f['eth'] for f in F[k]), 4) for k in (('till1', p), (p, 'till1')))] for p in payers],
                    'next': side(F['till1', 'till2']), 'p5': side(F['till2', 'payer5']), 'exit': [[a, round(sum(e['eth'] for e in J['exits'] if e['to'] == a and e['ts'] > day), 4), next(e['ts'] for e in J['exits'] if e['to'] == a and e['ts'] > day), max((e for e in J['exits'] if e['to'] == a and e['ts'] > day), key=lambda e: e['eth'])['tx']] for a in dict.fromkeys(e['to'] for e in J['exits'] if e['ts'] > day)]},
           'chonk': {'t': J['chonk']['t'], 'dev': [side(F['chonkdev', 'till1']), side(F['chonkdev', 'till2'])], 'gas': [[g['n'], g['ts'], g['h']] for g in J['chonk']['gas']], 'p1': p1, 'p2': p2}, 'vault': v}
    assert len(rows) == 9 and len(J['crowd']) == 80 and tot['b'][0] > 50 * tot['b'][2] and all(r['ts'] - r['hts'] < 30 for r in rows), c['study']                  # what the page says
    assert out['flow']['back'][1] >= out['flow']['out'][1] and p2['fed'] == 0 and v['buys'] == v['signed'] and len(out['flow']['exit']) == 2, c['study']
    G, never = Path(__file__).resolve().parents[2] / 'data', set()                   # "I learned, I changed my filters": only while the filters really keep them out (wallet_life.py, wallet_rotation.coordinated)
    never = set(re.findall(r'0x[0-9a-f]{40}', (G / 'nexora_side_wallets.json').read_text()))
    life = json.loads((G / 'nexora_wallet_life.json').read_text())['life']['w']
    assert {W['opener'], W['creator'], *J['crowd'], *(W[k] for k in ('till1', 'till2', *payers, 'payer5'))} <= never and life[W['opener']]['k'] == 'side', 'case 013: a wallet of the case is not in nexora_side_wallets.json'
    out['box'] = sum((life.get(a) or {}).get('k') == 'box' for a in v['wallets'])
    log(f"  {len(rows)} tokens, {tot['b']} buys, till {out['flow']['out'][1]} -> {out['flow']['back'][1]} ETH, CHONK {p1['trades']} trades, {p1['out'][0]} from others")
    return out


def double(c, head, log=print):
    """Case 014 (31/12/2026): everything comes from the reading in data/research/ (case_double.py, on Base, up to one block); here it is made small and checked again."""
    J = json.loads((Path(__file__).resolve().parents[2] / 'data/research' / c['study']).read_text())
    rows = []
    for r in J['rows']:
        w, side = r['was'], {r['a']: 'c', r['real']: 'r'}
        assert min(r['letters']) >= 3 and r['a'] != r['real'] and w['ts'] < r['pay'][0][0] and r['a'][:5] == r['real'][:5] and r['a'][-3:] == r['real'][-3:], r['a']
        rows.append({'a': r['a'], 'who': r['who'], 'real': r['real'], 'k': r['letters'], 'ts': r['pay'][0][0], 'tx': r['pay'][-1][2] if len(r['pay']) == 1 else max(r['pay'], key=lambda x: x[1])[2], 'usd': r['usd'], 'n': len(r['pay']),
                     'was': [w['ts'], w['usd'] if w['token'] == BASE_USDC else None, w['eth']], 'htx': w['tx'], 'now': r['now'], 'af': r['after'], 'L': [[t, d, v, side[a]] for t, d, v, a, _h in r['lines']], 'sold': 0})
    rows.sort(key=lambda r: r['ts'])
    P, H, M, N = J['paper'], J['hydra'], J['machine'], J['crumbs']
    line = [[w['a'], w['n'], w['first'], *w['last'], w['to'], w['tx'], [w['paid'][k] for k in ('by', 'eth', 'ts', 'tx')] if w.get('paid') else None] for w in J['line']]
    out = {'chain': J['chain'], 'wallet': c['wallet'], 'at': J['at'], 'block': J['block'], 'rows': rows, 'n': N, 'line': line, 'total': sum(w[1] for w in line), 'paper': {k: P[k] for k in ('orders', 'sample', 'min', 'max', 'mid', 'est', 'low', 'high')},
           'both': {'a': H['copy'], 'press': H['ftx'], 'crumb': J['both']}, 'press': {'n': len(J['press']), 'who': len({x[0] for x in J['press']}), 'secs': [min(x[4] for x in J['press']), max(x[4] for x in J['press'])]}, 'mc': {'to': M['to'], 'body': M['points'][0]}, 'hydra': {k: H[k] for k in ('who', 'real', 'copy', 'usd', 'ts', 'fts', 'tx', 'ftx', 'logs', 'fee')} | {'fake': H['lines'][0][0]},
           'held': {k: J['held'][k] for k in ('copies', 'usd', 'mine')} | {'left': len(J['held']['left'])}, **({'some': {k: J['arrived'][k] for k in ('copies', 'n', 'usd', 'people')}} if J.get('arrived') else {})}
    # what the page says
    assert M['boss'] == M['to'] and M['owner'] == M['by'] == c['wallet'] == line[4][0] and M['code'] == '0xef0100' + M['points'][0][2:] and M['type'] == '0x4', 'the copies obey the contract of the crumbs, and the wallet of the case signs'
    assert [w['paid']['by'] if w.get('paid') else None for w in J['line']] == [None, line[0][0], line[1][0], line[2][0], line[3][0], None, line[5][0]], 'the line of wallets'
    assert all(w['last'][1] == J['line'][i + 1]['paid']['tx'] for i, w in enumerate(J['line'][:3])), 'the first three end with the payment to the next one'
    assert {w['fn'] for i, w in enumerate(J['line']) if i != 4} == {P['fn']} and len({line[i][5] for i in (3, 5, 6)}) == 1, 'the same function, and the same contract in three of them'
    assert all(x[1] and 0 < x[4] < 600 for x in J['press']) and len(J['press']) * 2 == H['logs'], 'every forged line of that order repeats a real payment of minutes before'
    assert N['max'] < .0001 and H['lines'][0][1] == H['usd'] and H['lines'][1] == [BASE_USDC, 0] and 0 < H['fts'] - H['ts'] < 600, 'the crumbs and the copy of the payment of $HYDRA'
    assert all(r['now'] >= .97 * sum(x['usd'] for x in rows if x['a'] == r['a']) for r in rows), 'the money is still there'
    assert len([r for r in rows if len(r['L']) > 1]) >= 3, 'the scene needs three histories'
    log(f"  {N['copies']} copies, {N['crumbs']} crumbs, {out['total']} orders, about {P['est']} forged lines; {len(rows)} payments to a copy, US$ {sum(r['usd'] for r in rows):.2f}")
    return out


def look(name):
    """The second look at a case: who bought with the launcher, where their money came from and who holds the token now. Everything comes
    from the study in data/research/ (on-chain facts, read once at the hour it says); here it is only made small and checked again."""
    J = json.loads((Path(__file__).resolve().parents[2] / 'data/research' / name).read_text())
    ts = lambda s: calendar.timegm(time.strptime(s[:16].replace('T', ' '), '%Y-%m-%d %H:%M')) + (int(s[17:19]) if s[17:19].isdigit() else 0)
    F, M, N, P, H = J['facts'], J['moneyTrail'], J['crossCheck']['newWallets'], J['withoutThePool'], J['crossCheck']['topHolder']
    g, kind = P['groups'], {'service': 's', 'relay b': 'b'}
    first = dict((r['a'], r['first_money']) for r in J['group'])
    crew = [[r['wallet'], round(r['eth'], 5), kind.get(r['kind'][:7], 'o'), r['throwaway'] or 0, *r['tx'][:2]] for r in M['operation']]
    crew.sort(key=lambda r: (r[0] != J['launcher'], first.get(r[0], '')))
    curve = {t: v for t, v in J['operationCurve']['bySecond']}
    at = lambda t: curve[max(k for k in curve if k <= t)]
    steps = [0, 3, 4, 6, 8, 11, 20, 30, 45, 60, 90, 120, 180, 300, 600, 900, 1200, 1800, 2700, 3600, 4435]
    out = {'at': ts(P['at']), 'n': F['wallets_using_it'], 'acct': J['commission_account'], 'tx': [J['examples']['group_buy_with_the_account'], J['examples']['launcher_sale_with_the_account'], J['examples']['commission_paid_to_the_launcher'][1][0]],
           'with': F['launches_with_the_group'], 'others': [F['of_others_with_the_group'], F['launches_of_others_checked']], 'peak': [F['peak_after_s'], F['peak_joint_share_pct']], 'in': F['usd_in'], 'out': F['usd_out'], 'last': ts(F['last_sale']),
           'curve': [[t, F['peak_joint_share_pct'] if t == F['peak_after_s'] else at(t)] for t in steps], 'crew': crew, 'thrown': [M['throwawayWallets'], *M['secondsHeld']], 'control': [M['control']['fromThrowaway'], M['control']['biggestHoldersWithReadableFirstEth']],
           'cap': J['sharesNow']['marketCapUsd'], 'pool': round(J['sharesNow']['poolLiquidityUsd']), 'people': [P['heldByPeopleWallets'], P['heldByPeoplePct']], 'lock': [P['ponsLocker']['address'], P['ponsLocker']['pct'], P['ponsLocker']['tx']], 'inPool': P['pool']['pct'],
           'new': [N['neverUsedBeforeLaunch'], N['holders'], min(N['otherTokensSameAgePct'].values()), max(N['otherTokensSameAgePct'].values()), len(N['otherTokensSameAgePct']), N['signedByAnotherPayer'], g['newWallets']['pctOfSupply'], g['newWallets']['usd']],
           'snipe': [g['firstMinute']['stillHolding'], J['crossCheck']['earlyBuyersOutsideOperation'][2]['buyers'], g['firstMinute']['pctOfSupply'], g['firstMinute']['usd']], 'big': [H['wallet'], H['sentTo'], *H['pct'], g['topPersonAnd12th']['pctOfSupply'], g['topPersonAnd12th']['usd'], ts(H['firstMoneyUTC'])],
           'past': [g['pastLaunchersWhoEmptiedAShare'][k] for k in ('wallets', 'pctOfSupply', 'usd')], 'all': [g['allWithoutDoubleCount'][k] for k in ('pctOfSupply', 'usd')]}
    assert len(crew) == out['n'] == 30 and sum(bool(r[3]) for r in crew) == out['thrown'][0] and all(re.fullmatch('0x[0-9a-f]{64}', h) for r in crew for h in r[4:]), name
    assert J['sharesNow']['pct']['operation'] == 0 and J['holders']['linked_to_the_launcher_found'] == 0 and curve[max(curve)] == 0 and out['last'] - ts(J['operationCurve']['launch']) == max(curve), name      # the page says: they hold nothing, no link found
    return out


def end(name, case=None):
    """The reading that closes a case (data/research/, made by case_close.py): what the token is worth, and what of the file is still true.
    A file with several cases (case_shut.py, 26/12/2026) gives the small record of one of them: k its kind, the page writes the last page from it."""
    J = json.loads((Path(__file__).resolve().parents[2] / 'data/research' / name).read_text())
    if 'cases' in J:
        d = J['cases'][case]; k = d['kind']
        if k == 'spread':
            out = {'k': k, 'at': J['ts'], 'n': d['addresses'], 'sold': d['sold'], 'zero': d['soldToZero'], 'eth': d['soldEth'], 'last': d['lastSale'], 'quiet': d['quietHours'], 'never': [d['neverSold'], d['neverSoldPct']],
                   'cap': d['market']['capUsd'], 'pool': d['market']['poolLiquidityUsd'], 'v24': d['market']['volume24hUsd']}
            assert d['devSales'] == 0 and d['devPctNow'] == 0 and d['sold'] + d['neverSold'] == d['addresses'], name
            return out
        out = {'k': k, 'at': J['ts'], 'n': d['rows'], 'last': d['last'], 'quiet': d['quietHours'], 'tx24': d['walletTx24h'], 'eth': d['walletEth'], 'tok': [d['traded'], d['tokens'], d['listed'], d['topCapUsd']]}
        if k == 'hub':
            out['s60'] = d['soldWithin60s']; assert d['sold'] == d['rows'] == d['devs'], name            # the page says: every bag sold, one dev each
        if k == 'second':
            out['role'] = [d['roles'][x] for x in ('paid', 'buy', 'bag')]
        if k == 'serial':
            out['all'] = d['soldAll']
        return out
    if J.get('kind') == 'robot':                                                 # 010, 28/12/2026 (case_robot.py): the whole life of the robot, every trade
        n = J['nexora']; out = {'k': 'robot', 'at': J['ts'], 'born': J['born'], 'days': J['days'], 'launches': J['launches'], 'n': J['bought'], 'devs': J['devs'], 'late': J['late'], 'fast': J['fastest'], 'hold': J['hold'], 'win': J['win'], 'loss': J['loss'], 'net': J['net'],
                                'rest': J['withoutBest5'], 'in': J['in'], 'eth': J['holdsEth'], 'hands': J['hands'], 'after': J['after'], 'alone': [J['nobodyAfter'], J['nobodyAfterLost']], 'with': J['winWithSomebodyAfter'], 'last': J['last'], 'day': J['last24h'],
                                'tok': [J['market']['traded1000'], J['market']['listed']], 'nx': [n['ts'], n['late'], n['pct'], n['ss'], n['paid'], n['back'], n['htx'], n['stx']]}
        assert J['bought'] == J['sold'] == J['soldAll'] == J['win'] + J['loss'] and J['kept'] == 0 and J['sellers'] == 1 and J['crewIsDev'] == 0, name          # the page says: everything sold, by one wallet, and none of its wallets launched a token
        return out
    if J.get('kind') == 'suitcase':                                              # 009, 29/12/2026 (case_suitcase.py): every hand the money passed through
        q, m, N = J['sample'], J['joined'], J['names']; b = {x['eth']: x for x in J['bags']}
        out = {'k': 'suitcase', 'at': J['ts'], 'born': J['born'], 'days': J['days'], 'n': J['rooms'], 'wal': J['wallets'], 'fresh': J['fresh'], 'handed': J['handed'][0], 'cast': J['cast'], 'given': J['given'], 'big': J['bags'][0]['eth'], 'all': J['all'], 'gas': J['gas'], 'usd': J['ethUsd'], 'old': {k: J['old'][k] for k in ('ts', 'tx', 'eth')},
               's': {'rooms': q['rooms'], 'ct': q['castTrades'], 'ce': q['castEth'], 'w': q['outWallets'], 'oe': q['outEth'], 'left': q['left'], 'once': q['once'], 'most': q['most']},
               'mix': {'w': m['wallet'], 'tx': m['tx'], **{k: [*m['from'][s][-1][2:5], float(s)] for k, s in (('a', '3.513421'), ('b', '3.211342'))}},
               'names': {'checked': N['checked'], 'within30': N['within30'], 'median': N['median'], 'top': [{k: x[k] for k in ('s', 'name', 'chain', 'min', 'n', 'tx')} for x in N['top'] if x['chain'] != 'bsc'][:8]}, 'aside': [J['aside']['eth'], J['aside']['becomes'][0][3], J['aside']['crowd']]}
        assert J['rooms'] == sum(x['n'] for x in J['bags']) and J['handed'][0] > .999 * J['rooms'] and q['castMin'] >= 0 and b[7.513421]['next'][0] > .999 * b[7.513421]['next'][1] and all('DEV_REMOVED_LIQUIDITY' in f[2] for f in J['filter']), name      # the page says: hand to hand, and the filter refuses it
        return out
    if J.get('kind') == 'strings':                                               # 013, 29/12/2026 (case_strings_close.py): the three tills, every wallet they paid, and the last night
        P, H, S, W, C = J['pool2'], J['till3'], J['silence'], J['roles'], J['market']['chonk']
        out = {'k': 'strings', 'at': J['ts'], 'till3': W['till3'], 'payer6': W['payer6'], 'ends': [J['ends'][k] for k in ('till1', 'till2', 'till3')], 'since': H['in'][1], 'cast': J['cast'], 'days': J['days'], 'n': len(J['tokens']), 'buys': J['buys'], 'rest': J['rest'], 'tok': [J['market'][k] for k in ('traded1000', 'listed', 'top')], 'chonk': [C['cap'], C['pool']],
               'p': {'open': P['open'][:2], 'last': P['to'], 'trades': P['trades'], 'eth': P['eth'], 'w': P['wallets'], 'paid': P['paid'], 'one': [P['one'][k] for k in ('a', 'eth', 'ts', 'tx')], 'took': P['took']},
               'home': H['home'], 'back': H['back'], 'away': [H['last'][0], *H['out'][2:4]], 'gas': [J['gas'][k] for k in ('till1', 'till2', 'till3')], 'ret': [J['returned'][k] for k in ('till1', 'till2', 'till3')], 'quiet': [S['wallets'], S['signed'], S['eth'], S['since']], 'vault': [J['vault']['signed'], *J['vault']['eth']]}
        assert P['new'] == P['wallets'] == P['paid'] + 1 and S['signed'] == 0 and J['buys'] > 90 * J['rest'] and out['ends'] == sorted(out['ends']) and P['took'][1] < H['home'][2] < H['back'][1] < H['out'][2] < S['since'], name      # the page says: all but one paid by the third till, and nobody has signed since
        never = (Path(__file__).resolve().parents[2] / 'data/nexora_side_wallets.json').read_text()
        assert W['till3'] in never and W['payer6'] in never, 'case 013: the third till and its payer are not in nexora_side_wallets.json'
        return out
    ts = lambda s: calendar.timegm(time.strptime(s[:16], '%Y-%m-%d %H:%M'))
    M, B, L, H = J['market'], J['before'], J['ponsLocker'], J['topHolder']
    out = {'at': ts(J['at']), 'cap': M['capUsd'], 'pool': M['poolLiquidityUsd'], 'v24': M['volume24hUsd'], 'ch': M['change24hPct'], 'tr': [M['buys24h'], M['sells24h']], 'top': [B['peakAt'], B['peakUsd']], 'then': [ts(B['secondLookAt']), B['secondLookUsd']],
           'fall': [J['fall']['fromPeakPct'], J['fall']['fromSecondLookPct']], 'crew': J['launchWallets']['pctNow'], 'lock': [int(L['stillThere']), L['tokenTransfersOutSince'], L['pctNow']], 'big': [*H['pctThen'], *H['pctNow']]}
    assert out['crew'] == 0 and out['lock'][:2] == [1, 0] and abs((1 - out['cap'] / out['top'][1]) * 100 - out['fall'][0]) < .06 and abs((1 - out['cap'] / out['then'][1]) * 100 - out['fall'][1]) < .06, name      # the page says: they hold nothing, the liquidity never left
    return out
