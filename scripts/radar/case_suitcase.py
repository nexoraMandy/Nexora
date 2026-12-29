#!/usr/bin/env python3
"""The reading that closes case 009, The Suitcase (29/12/2026, the owner: "feche mais um caso"). The file had the last 48 tokens of the contract;
this reads its WHOLE LIFE on Base, hand by hand. On-chain facts and the public quote only: an address is not a person.

   NEXORA_CACHE=DIR python3 scripts/radar/case_suitcase.py → data/research/suitcase-close-2026-12-29.json     (about 6 minutes; every part is kept in DIR)

What is counted, and how:
  room     a token opened with one of the exact amounts of ETH, by a call to the contract (three transactions before the pool), emptied by another
           call to it (two after), and then all the ETH of the wallet sent on (three after). A room that breaks the sequence stops the reading.
  cast     the wallets named in that first call, in its list of buyers: the ETH of the call is divided among them in that same transaction.
  given    the wallets of its second list: they get the new token for nothing, in the same transaction.
  next     the wallet that got the ETH is the one that opens the next token of that amount.
  sample   rooms spread evenly over the whole life of every amount: each trade, and who signed it. Everybody who is not in a cast list and never
           opened a room is counted as somebody from outside.
  copy     the same ticker AND the same name, already trading somewhere else (DEX Screener) before the first room with that name.
"""
import collections as C, concurrent.futures as cf, json, os, pickle, random, statistics as S, sys, time, urllib.parse, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import pool_lp, rpc
from case_more import BASE, BASE_PM, INIT, NATIVE, V4_SWAP, _signed
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / 'data/research/suitcase-close-2026-12-29.json'
DIR = Path(os.environ.get('NEXORA_CACHE', '/tmp')) / 'suitcase'; DIR.mkdir(parents=True, exist_ok=True)
W, BORN, HEAD = '0x015810204645a126c9a928c61d3384d6efe6d22b', 68896818, 76683181          # HEAD: the block this file was read up to
SIZES, ASIDE, BEFORE = (7.513421, 3.248413, 3.513421, 3.211342), 2.511342, 64756818         # BEFORE: how far back the public node still answers
OPEN, SHUT = '0x1898d378', '0xa0f7978d'
OLD = ('0x030d0444499f0a76f06a55df054b38371f0f6217', '0x68256d5ebe9b64ae2f5b884c37b963810fa317c7')          # two wallets that carried it long before
NODE, UA = rpc.RPC[BASE][0], rpc.UA


def ask(keys, call, size=40, workers=5, url=NODE):
    """key -> answer. A batch the public node refuses is asked again at once, up to 20 times."""
    keys = list(dict.fromkeys(keys)); parts = [keys[i:i + size] for i in range(0, len(keys), size)]; out = {}

    def one(part):
        left, got = {i: call(k) for i, k in enumerate(part)}, {}
        for n in range(20):
            try:
                body = json.dumps([{'jsonrpc': '2.0', 'id': i, 'method': m, 'params': p} for i, (m, p) in left.items()]).encode()
                for o in json.load(urllib.request.urlopen(urllib.request.Request(url, data=body, headers=UA), timeout=25)):
                    if 'result' in o and (o['result'] is not None or n > 4):
                        got[o['id']] = o['result']; left.pop(o['id'], None)
            except Exception:  # noqa: BLE001
                pass
            if not left:
                break
            time.sleep(.15 if n < 6 else 1)
        return [got.get(i) for i in range(len(part))]
    with cf.ThreadPoolExecutor(workers) as ex:
        for k, r in zip(parts, ex.map(one, parts)):
            out.update(zip(k, r))
    return out


def kept(name, make):
    f = DIR / f'{name}.pkl'
    if not f.exists():
        t = time.time(); f.write_bytes(pickle.dumps(make())); print(f'  {name}: {time.time() - t:.0f} s', flush=True)
    return pickle.loads(f.read_bytes())


TX, NONCE, RC = lambda h: ('eth_getTransactionByHash', [h]), lambda k: ('eth_getTransactionBySenderAndNonce', [k[0], hex(k[1])]), lambda h: ('eth_getTransactionReceipt', [h])
eth, num = lambda t: int(t['value'], 16) / 1e18, lambda t: int(t['blockNumber'], 16)


def pools(lo, hi):
    """Every simple ETH pool opened on Uniswap v4: token, block, transaction, ETH put in, wallet, nonce."""
    def win(a):
        return [(rpc.unpad(g['topics'][3]), int(g['blockNumber'], 16), g['transactionHash'], g['topics'][1].lower()) for g in
                rpc.logs(BASE, a, min(a + 44_999, hi), [INIT, None, rpc.pad(NATIVE)], address=BASE_PM, span=45_000, workers=1) if int(g['data'][2:][128:192], 16) == 0]
    with cf.ThreadPoolExecutor(6) as ex:
        P = [p for r in ex.map(win, range(lo, hi + 1, 45_000)) for p in r]
    t = ask([p[2] for p in P], TX)
    return [{'tok': p[0], 'b': p[1], 'tx': p[2], 'pool': p[3], 'eth': eth(t[p[2]]), 'dev': t[p[2]]['from'].lower(), 'n': int(t[p[2]]['nonce'], 16)} for p in P]


def lists(inp):
    """The launch call: name, ticker, buyers, wallets that are given the token."""
    w = [inp[i:i + 64] for i in range(10, len(inp), 64)]; h = [int(x, 16) if len(x) == 64 else 0 for x in w]
    text = lambda i: bytes.fromhex(''.join(w[i + 1:i + 1 + (h[i] + 31) // 32]))[:h[i]].decode('utf8', 'replace')                    # noqa: E731
    arr = lambda k: ['0x%040x' % v for v in h[14 + h[13 + k] // 32:14 + h[13 + k] // 32 + h[13 + h[13 + k] // 32]]]                # noqa: E731
    return text(h[0] // 32), text(h[1] // 32), arr(0), arr(2)


def hands(P, strict=True):
    g = ask([(p['dev'], p['n'] + j) for p in P for j in (-3, 2, 3) if p['n'] + j >= 0], NONCE); out = []
    for p in P:
        a, z, h = (g.get((p['dev'], p['n'] + j)) for j in (-3, 2, 3))
        ok = a and z and (a['to'] or '').lower() == W == (z['to'] or '').lower() and a['input'][:10] == OPEN and z['input'][:10] == SHUT
        assert ok or not strict, ('a room that breaks the sequence', p)
        r = {**p, 'ok': bool(ok), 'to': h and h['input'] == '0x' and h['to'].lower(), 'sent': h and eth(h), 'hb': h and num(h), 'htx': h and h['hash']}
        if ok:
            nm, sy, cast, given = lists(a['input'])
            r.update({'name': nm, 'sym': sy, 'cast': cast, 'given': given, 'pay': eth(a), 'ab': num(a), 'atx': a['hash'], 'zb': num(z), 'ztx': z['hash']})
        out.append(r)
    return out


def trades(R):
    """Every trade of these rooms: who signed, ETH (minus = put in)."""
    with cf.ThreadPoolExecutor(6) as ex:
        L = list(ex.map(lambda r: rpc.logs(BASE, r['b'], r['hb'] + 60, [V4_SWAP, r['pool']], address=BASE_PM, span=45_000, workers=1), R))
    t = ask([g['transactionHash'] for g in sum(L, [])], TX, workers=6)
    return [{'eth': r['eth'], 'tok': r['tok'], 'tr': [(t[g['transactionHash']]['from'].lower(), _signed(g['data'][2:66]) / 1e18, g['transactionHash']) for g in l]} for r, l in zip(R, L)]


def quote(q):
    for i in range(4):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request('https://api.dexscreener.com/latest/dex/search?q=' + urllib.parse.quote(q), headers=UA), timeout=15))['pairs'] or []
        except Exception:  # noqa: BLE001
            time.sleep(1 + 2 * i)
    raise SystemExit('DEX Screener did not answer')


def main():
    P = kept('pools', lambda: pools(BORN, HEAD)); is_ = lambda p, s: abs(p['eth'] - s) < 1e-5                          # noqa: E731
    R = kept('hands', lambda: hands([p for p in P if any(is_(p, s) for s in SIZES)]))
    A = kept('aside', lambda: hands([p for p in P if is_(p, ASIDE)], strict=False))
    Q = kept('before', lambda: [p for p in pools(BEFORE, BORN - 1) if any(is_(p, s) for s in (4., 4.013455, 3.513421))])
    tm = lambda b: tm0 + (b - BORN) * .2                                                                              # noqa: E731
    hd = {int(v['number'], 16): int(v['timestamp'], 16) for v in ask([BORN, HEAD], lambda b: ('eth_getBlockByNumber', [hex(b), False])).values()}; tm0 = hd[BORN]
    assert abs(tm(HEAD) - hd[HEAD]) < 3, 'a block is no longer a fifth of a second'
    by = {s: sorted((r for r in R if is_(r, s)), key=lambda r: r['b']) for s in SIZES}
    devs, cast, given = {r['dev'] for r in R}, {w for r in R for w in r['cast']}, C.Counter(w for r in R for w in set(r['given']))
    bags = [{'eth': s, 'n': len(v), 'first': round(tm(v[0]['b'])), 'last': round(tm(v[-1]['b'])), 'next': [sum(a['to'] == b['dev'] for a, b in zip(v, v[1:])), len(v) - 1], 'stay': round(S.median((r['zb'] - r['b']) * .2 for r in v)),
             'cast': len({w for r in v for w in r['cast']}), 'given': S.mode(len(set(r['given'])) for r in v), 'paid': round(sum(r['pay'] for r in v), 1)} for s, v in by.items()]
    # two of the amounts end in the same wallet, and that wallet opens the first room of the biggest one; the amount the file had left aside becomes the 3.211342 one
    big, small = by[7.513421][0], by[3.211342][0]

    def walk(w, b, goal):
        path = []
        while w != goal and len(path) < 6:
            n = int(ask([w], lambda a: ('eth_getTransactionCount', [a, 'latest']))[w], 16)
            t = min((t for t in ask([(w, i) for i in range(n)], NONCE).values() if t and num(t) >= b and t['input'] == '0x' and eth(t) > .5), key=num)
            path.append([w, t['to'].lower(), round(eth(t), 3), t['hash'], round(tm(num(t)))]); w, b = t['to'].lower(), num(t)
        assert w == goal, ('the money does not end there', path)
        return path
    ends = {str(s): walk(by[s][-1]['dev'], by[s][-1]['b'], big['dev']) for s in (3.513421, 3.211342)}; was = walk(A[-1]['dev'], A[-1]['b'], small['dev'])
    crew = {w for a in A if a['ok'] for w in a['cast']}; assert crew <= {w for r in by[3.211342] for w in r['cast']}, 'not the same crowd'
    # long before: the same thing, with other contracts and always the same few wallets
    old = []
    for w in OLD:
        n = int(ask([w], lambda a: ('eth_getTransactionCount', [a, 'latest']))[w], 16)
        t = [t for t in ask([(w, i) for i in range(n)], NONCE).values() if t]; t.sort(key=num)
        put = [x for x in t if x['input'][:10] in ('0xf305d719', '0xac9650d8') and eth(x) > 1]
        via = list(dict.fromkeys(t[i - 3]['to'].lower() for i, x in enumerate(t) if x in put and i > 2)); old.append({'wallet': w, 'rooms': len(put), 'block': num(put[0]), 'tx': put[0]['hash'], 'eth': eth(put[0])})
    o = min(old, key=lambda x: x['block'])
    for url in ('https://base.drpc.org', 'https://base.gateway.tenderly.co'):
        v = ask([o['block']], lambda b: ('eth_getBlockByNumber', [hex(b), False]), url=url)[o['block']]
        if v:
            o['ts'] = int(v['timestamp'], 16); break
    # who trades
    k = max(1, len(R) // 1240); some = [r for v in by.values() for r in v[k // 2::k]]
    T = kept('trades', lambda: [t for i in range(0, len(some), 80) for t in trades(some[i:i + 80])])
    known = cast | devs | {q['dev'] for q in Q} | {r['to'] for r in R}
    cn = [sum(a in cast for a, _, _ in t['tr']) for t in T]; inn = [(a, e, h) for t in T for a, e, h in t['tr'] if a in cast]; out = [(a, e, h, i) for i, t in enumerate(T) for a, e, h in t['tr'] if a not in known]
    net, seen = C.Counter(), C.defaultdict(set)
    for a, e, h, i in out:
        net[a] += e; seen[a].add(i)
    once = [a for a in net if len(seen[a]) < 3]; per = {s: [-sum(e for a, e, _ in t['tr'] if a not in known) for t in T if t['eth'] - s < 1e-5 and s - t['eth'] < 1e-5] for s in SIZES}
    random.seed(1); boot = sorted(sum(len(by[s]) * S.mean(random.choices(q, k=len(q))) for s, q in per.items()) for _ in range(2000))
    gs = kept('gas', lambda: ask([h for t in T[::12] for a, e, h in t['tr'] if a in cast] + [r[x] for r in some[::12] for x in ('atx', 'tx', 'ztx', 'htx')], RC, workers=6))
    gas = sum((int(v['gasUsed'], 16) * int(v['effectiveGasPrice'], 16) + int(v.get('l1Fee') or '0x0', 16)) / 1e18 for v in gs.values()) / len(some[::12])
    # the names
    F = {}
    for r in sorted(R, key=lambda r: r['b']):
        F.setdefault((r['sym'], r['name']), [0, r])[0] += 1
    mine, norm, N = {r['tok'] for r in R}, lambda s: ' '.join(s.lower().split()), []                                # noqa: E731

    def names():
        out = []
        for (sy, nm), (n, r) in sorted(F.items(), key=lambda kv: -kv[1][0])[:60]:
            c = {}
            for p in quote(nm) + quote(sy):
                b = p['baseToken']
                if norm(b['symbol']) == norm(sy) and norm(b['name']) == norm(nm) and b['address'].lower() not in mine and p.get('pairCreatedAt'):
                    x = c.setdefault(b['address'], [p['chainId'], p['pairCreatedAt'] / 1000]); x[1] = min(x[1], p['pairCreatedAt'] / 1000)
            t = tm(r['b']); c = {a: x for a, x in c.items() if x[1] < t}; a = min(c, key=lambda a: t - c[a][1], default=None)
            out.append({'s': sy, 'name': nm, 'n': n, 't': r['tok'], 'tx': r['tx'], 'first': round(t), 'ca': a, 'chain': a and c[a][0], 'made': a and round(c[a][1]), 'min': a and round((t - c[a][1]) / 60, 1)}); time.sleep(.4)
        return out
    N = kept('names', names); hit = [n for n in N if n['ca'] and n['min'] <= 30]
    # what the filter of the site says of three of them
    seenby = []
    for r in (by[7.513421][-2], by[3.248413][-2], by[7.513421][-len(by[7.513421]) // 2]):
        e = {'mint': {'block': r['ab'], 'tx': r['atx']}, 'scan': {'cluster': {r['dev']: 0}}, 'dev': r['dev']}
        seenby.append([r['sym'], r['tok'], pool_lp.gate_check(BASE, r['tok'], r['pool'], 1e-5, e, rpc.head(BASE) - 5, BASE_PM, '0x833589fcd6edb6e08f4c7c32d4f71b54bda02913')])
    usd = S.median(float(p['priceUsd']) for p in json.load(urllib.request.urlopen(urllib.request.Request('https://api.dexscreener.com/tokens/v1/base/0x4200000000000000000000000000000000000006', headers={'User-Agent': 'nexora-research/0.1'}), timeout=30)) if p['baseToken']['symbol'] == 'WETH' and p.get('priceUsd'))
    J = {'kind': 'suitcase', 'ts': hd[HEAD], 'block': HEAD, 'contract': W, 'born': tm0, 'days': round((hd[HEAD] - tm0) / 86400, 1), 'rooms': len(R), 'wallets': len(devs), 'fresh': sum(r['n'] == 3 for r in R),
         'handed': [sum(r['to'] in devs for r in R), len(R)], 'bags': bags, 'cast': len(cast), 'castPerRoom': round(S.median(len(r['cast']) for r in R)), 'given': [len(given), max(given.values())],
         'paid': round(sum(r['pay'] for r in R)), 'put': round(sum(r['eth'] for r in R)), 'joined': {'wallet': big['dev'], 'tx': big['tx'], 'ts': round(tm(big['b'])), 'from': ends}, 'aside': {'eth': ASIDE, 'n': len(A), 'becomes': was, 'crowd': len(crew)},
         'before': {'rooms': len(Q), 'since': round(tm(Q[0]['b']))}, 'old': {**o, 'wallets': len(OLD), 'rooms': sum(x['rooms'] for x in old)},
         'sample': {'rooms': len(T), 'castTrades': len(inn), 'castEth': round(sum(abs(e) for _, e, _ in inn), 1), 'outTrades': len(out), 'outEth': round(sum(abs(e) for _, e, _, _ in out), 2), 'outWallets': len(net), 'left': round(-sum(net.values()), 3),
                    'once': [len(once), sum(net[a] < 0 for a in once), round(-sum(net[a] for a in once), 3)], 'most': round(-min(net.values()), 4), 'mostWallet': min(net, key=net.get), 'castMin': min(cn)},
         'all': [round(sum(len(by[s]) * S.mean(q) for s, q in per.items()), 1), round(boot[50], 1), round(boot[1949], 1)], 'gas': round(gas, 6), 'ethUsd': round(usd),
         'names': {'tickers': len({r['sym'] for r in R}), 'checked': len(N), 'before': sum(bool(n['ca']) for n in N), 'within30': len(hit), 'median': S.median(n['min'] for n in hit), 'chains': dict(C.Counter(n['chain'] for n in hit)), 'top': sorted(hit, key=lambda n: -n['n'])[:12]},
         'filter': seenby, 'crowd': sorted(cast), 'lastRoom': [R and max(R, key=lambda r: r['b'])[x] for x in ('sym', 'tok', 'tx')]}
    OUT.write_text(json.dumps(J, indent=1, ensure_ascii=False) + '\n'); J.pop('crowd'); print(json.dumps(J, ensure_ascii=False)[:6000])


if __name__ == '__main__':
    main()
