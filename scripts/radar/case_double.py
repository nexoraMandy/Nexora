#!/usr/bin/env python3
"""The reading behind case 014, The Double (31/12/2026): the machines that make addresses which look like somebody else's and leave them in people's history, on Base.
On-chain facts only: an address is not a person, and nobody here is said to be anybody.

    NEXORA_CACHE=DIR python3 scripts/radar/case_double.py [again PART…] → data/research/double-2026-12-31.json     (~40 minutes; every part is kept in DIR/double)

Everything stops at block TOP, but the balance of the copies, which is read at the very end (what is "still there" has to be true at the hour written on the page).

  crumbs   every event of the contract MACHINE in the last 27.6 days (the public nodes keep no more): one event = one crumb, a copy paying a real amount of USDC,
           smaller than a hundredth of a cent, to a person. Copies, people and orders are counted by address.
  line     the seven wallets that sign the orders. How many each one signed = its nonce at TOP; the hand-over = the payment of ETH that the next one started with.
  orders   what one order of the paper machine carries: a sample spread evenly over the life of each wallet (its input lists the forged lines; checked against the
           receipt of three of them). The total of forged lines comes out of that mean: it is an ESTIMATE and is called one.
  held     the copies that hold one cent of USDC or more now, when it came and who sent it. A person counts as somebody who paid the wrong address only when the
           address they had paid before is found in their own orders, with the same letters at both ends. The rest is left out.
  arrived  one in every ten copies: all the USDC that came in from outside since the copy was first used. It says how often the trick works; not used if it did not end.
  hydra    the pair that fooled our own map of the dev (scripts/radar/proof.py; risk-intelligence/poison-hydra.json)."""
import collections
import concurrent.futures as cf
import itertools
import json
import os
import pickle
import random
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import rpc  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'data/research/double-2026-12-31.json'
KEEP = Path(os.environ.get('NEXORA_CACHE') or '/tmp/nexora-cache') / 'double'
C, TOP, LO = 'base', 77_488_000, 65_561_800
USDC = '0x833589fcd6edb6e08f4c7c32d4f71b54bda02913'
MACHINE, OWNER, BEFORE = '0xf39fdf817edc78e4709635ece93d097f71422797', '0xdf97d92d6d9e5acef8f277e516bd92c79ca9b89d', '0x858a9b756bd65a512f009d2d1e6e1ea90519681a'   # the contract of the crumbs, who signs, and the contract it used before
BODY = '0x9aa4d3e5f1009be9c5009b0a09cfc55cd5974104'                                                    # the code every copy points at (EIP-7702)
CRUMB, PAPER = '0xf57b0de383850a0698b76f6f85ebcc94687f139a1944025cd7c54954304c20d9', '0x12514bba'               # the event of one crumb: the copy, the person, how much the machine gave the copy for it, how much the copy paid
# the seven wallets, in order: the blocks their life is looked for in, and the payment that opened the next one: (the one who paid, the transaction)
LINE = [('0x0000d5e998586c5530a89dbeb7e58df04445baee', 13_017_660, 17_650_800, None),
        ('0x5e8d3d8dd5221b2ae3aa68728b7ba2e29ca85e25', 17_650_740, 17_954_100, '0x686d24734d17654bee0b6729e5a9f01a4df42fb5c372413c8848d102b68ee916'),
        ('0xd64fd0e7bf96f8be007fe0e4569efbba27d6a8ca', 17_954_020, 19_100_000, '0x3d6c15efdb16c1c7ee3726486c1f375fdc374e9abd7fcb7f4af276f2e5592939'),
        ('0xd9203d60432569d4b9d144a431364660d241e089', 19_099_970, 30_168_800, '0x863ad5616bbf1bcf971f362f16c78b41ff3c3b81fe06e772c85c695edc2bbef8'),
        (OWNER, 30_034_490, TOP, '0x5a6d69a127d62ed350c0ae51f115fc305d49577dd95423f37fae1ad241228edc'),
        ('0xaea174f87e0222701cf9962d0b29ab9b2e7d4110', 29_765_780, 49_303_300, None),
        ('0x3959e49639d3b1bd9d1746a7971155e94fecf1f6', 38_607_200, 76_817_800, '0x71429b85acf9cfdfdfbb12577c11cc6bc1783e392132af2fbd61a0d3a37e8560')]
PAPER_TX, CRUMB_TX, BOTH = '0x558c964f8b29bc7d5523d5af8c11caf5e93072e7bb5f66a96619df096366eb01', '0xac9959300832ee6c6aeb776eab8ae99f533059b251d8e3bc256cce54f9529afc', '0x4d61062862cfa6f5159108037df0f8e2eb38e9e9'
HYDRA = {'who': '0x148cabc4f32283f4e844d29dead2de4613db5b16', 'real': '0x4d6155e119415af4b61b4356c04d2befb13fe9e9', 'tx': '0xf78b3707057ba0b87d7dbabbad279a3d3a736f9f2de90d764d601cbfa936c4a2'}

# the nodes that answer about old blocks. They mind being hurried: two or three questions at a time, and the next node when one is tired
OLD = ['https://mainnet.base.org', 'https://base-mainnet.public.blastapi.io', 'https://base.drpc.org', 'https://api.zan.top/base-mainnet', 'https://base.api.pocket.network']
LOGS = ['https://base.api.pocket.network', 'https://base.api.pocket.network', 'https://mainnet.base.org']             # the ones that take 10 thousand blocks of old logs at once
_turn = itertools.count()


def ask(method, params):
    for k in range(40):
        N = LOGS if method == 'eth_getLogs' and params[0]['fromBlock'] != params[0]['toBlock'] else OLD
        url = N[next(_turn) % len(N)]
        try:
            body = json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params}).encode()
            out = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'content-type': 'application/json', 'user-agent': 'nexora-research/0.1'}, data=body), timeout=15))
            if out.get('result') is not None:
                return out['result']
        except Exception:                            # tired, busy or gone: the next one
            pass
        time.sleep(.3 + .15 * k)
    raise RuntimeError('nobody answered ' + method)


def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)                                                 # noqa: E704
def nonce(a, b): return int(ask('eth_getTransactionCount', [a, hex(b) if isinstance(b, int) else b]), 16)      # noqa: E704
def usdc(a, b='latest'): r = ask('eth_call', [{'to': USDC, 'data': '0x70a08231' + rpc.pad(a)[2:]}, hex(b) if isinstance(b, int) else b]); return int(r, 16) if r != '0x' else 0      # noqa: E702, E704
def blk(b, full=False): return ask('eth_getBlockByNumber', [hex(b) if isinstance(b, int) else b, full])        # noqa: E704
def when(b): return int(blk(b)['timestamp'], 16)                                                               # noqa: E704


def kept(name, fn, again=()):
    f = KEEP / (name + '.pkl')
    if f.exists() and name not in again:
        return pickle.loads(f.read_bytes())
    log(name)
    out = fn(); KEEP.mkdir(parents=True, exist_ok=True); f.write_bytes(pickle.dumps(out)); return out         # noqa: E702


def nth(a, k, lo, hi):
    """(block, transaction) of the order number k of a wallet"""
    while hi - lo > 1:
        m = (hi + lo) // 2
        lo, hi = (lo, m) if nonce(a, m) > k else (m, hi)
    b = blk(hi, True)
    for t in b['transactions']:
        if t['from'] == a and int(t['nonce'], 16) == k:
            return hi, int(b['timestamp'], 16), t
    raise RuntimeError(f'order {k} of {a} is not in block {hi}')


def split(a, b):
    """how many letters two addresses share at the start and at the end"""
    p = next((i for i in range(2, 42) if a[i] != b[i]), 42) - 2
    s = next((i for i in range(1, 41) if a[-i] != b[-i]), 41) - 1
    return [p, s]


def crumbs():
    def one(b):
        for k in range(8):
            try:
                out = rpc.call(C, 'eth_getLogs', [{'address': MACHINE, 'fromBlock': hex(b), 'toBlock': hex(min(b + 9_999, TOP))}], tries=1)
                return [(int(g['blockNumber'], 16), g['transactionHash'], g['topics'][1][26:], g['topics'][2][26:], int(g['data'][66:130], 16)) for g in out if g['topics'][0] == CRUMB]
            except Exception as e:                   # never split here: "too many" and "too fast" come with the same words from this node
                err = e; time.sleep(1 + k)           # noqa: E702
        raise err
    rows = [r for part in cf.ThreadPoolExecutor(4).map(one, range(LO, TOP + 1, 10_000)) for r in part]
    first, both = {}, None
    for b, tx, copy, _who, _v in rows:
        first.setdefault(copy, b)
        if copy == BOTH[2:] and not both:
            both = tx
    v = sorted(r[4] for r in rows)
    return {'first': first, 'both': both, 'n': {'from': when(LO), 'to': when(TOP), 'crumbs': len(rows), 'copies': len(first), 'people': len({r[3] for r in rows}), 'orders': len({r[1] for r in rows}),
                                                'usd': round(sum(v) / 1e6, 2), 'max': v[-1] / 1e6, 'mid': v[len(v) // 2] / 1e6}}


def line():
    def one(x):
        a, lo, hi, pay = x
        n = nonce(a, TOP)
        b0, t0, _ = nth(a, 0, lo, hi)
        last = nth(a, n - 1, b0, TOP if a == OWNER else hi) if n > 1 else None
        mid = nth(a, n // 2, b0, hi)
        r = {'a': a, 'n': n, 'first': t0, 'last': [last[1], last[2]['hash']], 'to': mid[2]['to'], 'fn': mid[2]['input'][:10], 'tx': mid[2]['hash']}
        if pay:
            t = ask('eth_getTransactionByHash', [pay])
            assert t['to'] == a, a
            r['paid'] = {'by': t['from'], 'eth': int(t['value'], 16) / 1e18, 'ts': when(int(t['blockNumber'], 16)), 'tx': pay, 'nonce': int(t['nonce'], 16)}
        return r
    return list(cf.ThreadPoolExecutor(2).map(one, LINE))


def orders(size=240):
    J, rnd = [], random.Random(14)
    P = [(a, lo, hi, nonce(a, TOP)) for a, lo, hi, _ in LINE if a != OWNER]
    tot = sum(p[3] for p in P)
    for a, lo, hi, q in P:
        m = max(4, round(size * q / tot)); J += [(a, int((i + rnd.random()) * q / m), lo, hi) for i in range(m)]      # noqa: E702

    def one(x):
        a, k, lo, hi = x
        _b, ts, t = nth(a, k, lo, hi)
        d, q = t['input'], 0
        if d.startswith(PAPER):                      # after two words, the list of the tokens: one word for each forged line, up to the first zero
            q = next((i for i, w in enumerate(d[j:j + 64] for j in range(138, len(d), 64)) if int(w, 16) == 0), 0)
        return a, k, ts, t['hash'], d[:10], q
    return list(cf.ThreadPoolExecutor(3).map(one, J))


def held_ever(copies):
    """the copies with one cent of USDC or more"""
    out = {}
    for i in range(0, len(copies), 600):
        P = copies[i:i + 600]
        for k in range(6):
            try:
                R = rpc.multicall(C, [(USDC, '0x70a08231' + rpc.pad(a)[2:]) for a in P], size=600); break      # noqa: E702
            except Exception as e:
                err = e; time.sleep(1 + k)           # noqa: E702
        else:
            raise err
        out.update({a: int(x, 16) for a, x in zip(P, R) if x and x != '0x' and int(x, 16) >= 10_000})
    return out


def came(a, now):
    """who sent the money that is there: the block where the balance reached what it has now, and again for what was there before that, down to one cent"""
    top, first, got = TOP, 0, []
    while now >= 10_000 and len(got) < 6:
        lo, hi = 30_000_000, top
        while hi - lo > 1:
            m = (hi + lo) // 2
            lo, hi = (lo, m) if usdc(a, m) >= now * .6 else (m, hi)
        G = ask('eth_getLogs', [{'address': USDC, 'topics': [rpc.TRANSFER, None, rpc.pad(a)], 'fromBlock': hex(hi), 'toBlock': hex(hi)}])
        got += [[rpc.unpad(g['topics'][1]), int(g['data'], 16) / 1e6, g['transactionHash'], hi] for g in G]
        first, top, now = first or when(hi), hi - 1, usdc(a, hi - 1)
    return [first, got]


def meant(copy, who, b, back=40):
    """the address that person had paid before: their own orders before the mistake, one by one, until one goes to an address with the same letters at both ends"""
    if len(ask('eth_getCode', [who, 'latest'])) > 60:
        return {'contract': 1}
    k = nonce(who, b) - 1
    for j in range(k - 1, max(-1, k - back), -1):
        lo = next(x for x in (b - 200_000, b - 6_000_000, 1) if x > 0 and (x == 1 or nonce(who, x) <= j))
        b, ts, t = nth(who, j, lo, b)
        d = t['input']; erc = d.startswith('0xa9059cbb') and len(d) >= 138                                      # noqa: E702
        to = '0x' + d[34:74] if erc else (t['to'] or '0x' + '0' * 40)
        s = split(copy, to)
        if min(s) >= 3 and to != copy and (erc or int(t['value'], 16)):
            return {'real': to, 'letters': s, 'ts': ts, 'tx': t['hash'], 'usd': int(d[74:138], 16) / 1e6 if erc else None, 'eth': int(t['value'], 16) / 1e18 if not erc else None, 'token': t['to'] if erc else 'eth', 'back': k - j, 'block': b}
    return {'looked': min(back, k)}


def history(copy, real, who, b0, b1):
    """the lines of the person's own history of USDC with the two addresses, from the right payment to the mistake: (when, in or out, amount, address, transaction)"""
    P, both = rpc.pad(who), [rpc.pad(copy), rpc.pad(real)]
    J = [(T, lo) for lo in range(b0, b1 + 1, 10_000) for T in ([rpc.TRANSFER, P, both], [rpc.TRANSFER, both, P])]
    G = [g for part in cf.ThreadPoolExecutor(4).map(lambda j: ask('eth_getLogs', [{'address': USDC, 'topics': j[0], 'fromBlock': hex(j[1]), 'toBlock': hex(min(j[1] + 9_999, b1))}]), J) for g in part]
    out = []
    for g in G:
        f, t = rpc.unpad(g['topics'][1]), rpc.unpad(g['topics'][2])
        out.append([int(g['blockNumber'], 16), 'out' if f == who else 'in', int(g['data'], 16) / 1e6, t if f == who else f, g['transactionHash']])
    B = {b: when(b) for b in sorted({r[0] for r in out})}
    return [[B[r[0]], *r[1:]] for r in sorted(out)]


def after(pairs):
    """the crumbs that each of these copies went on sending to the very person who had paid it, in the days that were read: only the ones the machine gave no money for (they came out of what the person had sent)"""
    def one(b):
        for k in range(8):
            try:
                return rpc.call(C, 'eth_getLogs', [{'address': MACHINE, 'topics': [CRUMB, [rpc.pad(a) for a in pairs]], 'fromBlock': hex(b), 'toBlock': hex(min(b + 49_999, TOP))}], tries=1)
            except Exception as e:
                err = e; time.sleep(1 + 2 * k)       # noqa: E702
        raise err
    out = collections.defaultdict(list)
    for part in cf.ThreadPoolExecutor(4).map(one, range(LO, TOP + 1, 50_000)):
        for g in part:
            a, who, b = rpc.unpad(g['topics'][1]), rpc.unpad(g['topics'][2]), int(g['blockNumber'], 16)
            if who in pairs[a] and b > pairs[a][who] and int(g['data'][2:66], 16) == 0:
                out[a, who].append((b, int(g['data'][66:130], 16) / 1e6, g['transactionHash']))
    return {k: [len(v), round(sum(x[1] for x in v), 6), when(max(v)[0]), max(v)[2]] for k, v in out.items()}


def arrived(first):
    """one copy in ten: the USDC that came in from anybody but the machine. None = the reading did not end"""
    A, S, M = sorted(first, key=first.get)[::10], 11_100, rpc.pad(MACHINE)
    jobs = [(b, ['0x' + '0' * 24 + a for a in A[i:i + S]]) for i in range(0, len(A), S) for b in range(first[A[i]], TOP, 50_000)]

    def one(j, span=50_000):
        b, T = j
        for k in range(6):
            try:
                r = rpc._post(C, {'jsonrpc': '2.0', 'id': 1, 'method': 'eth_getLogs', 'params': [{'address': USDC, 'topics': [rpc.TRANSFER, None, T], 'fromBlock': hex(b), 'toBlock': hex(min(b + span - 1, TOP))}]}, timeout=90)
                if 'error' in r:
                    raise RuntimeError(str(r['error'])[:100])
                return [(int(g['blockNumber'], 16), rpc.unpad(g['topics'][1]), rpc.unpad(g['topics'][2]), int(g['data'], 16), g['transactionHash']) for g in r['result'] if g['topics'][1] != M and int(g['data'], 16)]
            except Exception as e:
                if 'exceeds max results' in str(e) and span > 1_000:
                    h = span // 2; return one((b, T), h) + one((b + h, T), span - h)                            # noqa: E702
                err = e; time.sleep(2 + 2 * k)       # noqa: E702
        raise err
    return {'copies': len(A), 'in': [r for part in cf.ThreadPoolExecutor(3).map(one, jobs) for r in part]}


def hydra():
    """our own mistake: the dev of $HYDRA paid one address, and the copy of it went into our map of the dev. The seconds between the payment and the copy"""
    r = ask('eth_getTransactionReceipt', [HYDRA['tx']])
    g = next(g for g in r['logs'] if g['address'] == USDC and rpc.unpad(g['topics'][2]) == HYDRA['real'] and rpc.unpad(g['topics'][1]) == HYDRA['who'])
    f = ask('eth_getTransactionReceipt', [PAPER_TX])
    fake = [x for x in f['logs'] if rpc.unpad(x['topics'][2]) == BOTH and rpc.unpad(x['topics'][1]) == HYDRA['who']]
    b0, b1 = int(r['blockNumber'], 16), int(f['blockNumber'], 16)
    return {**HYDRA, 'copy': BOTH, 'letters': split(HYDRA['real'], BOTH), 'usd': int(g['data'], 16) / 1e6, 'ts': when(b0), 'fts': when(b1), 'ftx': PAPER_TX,
            'lines': [[x['address'], int(x['data'], 16) / 1e6] for x in fake], 'logs': len(f['logs']), 'fee': (int(f['gasUsed'], 16) * int(f['effectiveGasPrice'], 16) + int(f.get('l1Fee') or '0x0', 16)) / 1e18}


def press():
    """one order of the press against the real payments: for every forged line, the payment of the same person and the same amount to an address with the same letters, and how many seconds before"""
    f = ask('eth_getTransactionReceipt', [PAPER_TX]); b, out = int(f['blockNumber'], 16), []                     # noqa: E702
    t1 = when(b)
    for x in f['logs']:
        if x['address'] == USDC:
            continue
        who, copy, v = rpc.unpad(x['topics'][1]), rpc.unpad(x['topics'][2]), int(x['data'], 16)
        G = [g for g in rpc.call(C, 'eth_getLogs', [{'address': USDC, 'topics': [rpc.TRANSFER, rpc.pad(who)], 'fromBlock': hex(b - 20_000), 'toBlock': hex(b)}]) if int(g['data'], 16) == v]
        g = next((g for g in reversed(G) if rpc.unpad(g['topics'][2]) != copy and min(split(rpc.unpad(g['topics'][2]), copy)) >= 3), None)
        out.append([who, rpc.unpad(g['topics'][2]) if g else None, copy, v / 1e6, t1 - when(int(g['blockNumber'], 16)) if g else None])
    return out


def machine():
    """who the copies obey: the code they point at names one caller, and that caller is the contract of the crumbs"""
    boss = '0x' + ask('eth_call', [{'to': BOTH, 'data': '0x97dc97cb'}, 'latest'])[-40:]                         # authorizedCaller()
    own = '0x' + ask('eth_call', [{'to': MACHINE, 'data': '0x893d20e8'}, 'latest'])[-40:]                       # getOwner()
    t = ask('eth_getTransactionByHash', [CRUMB_TX])
    return {'code': ask('eth_getCode', [BOTH, 'latest']), 'boss': boss, 'owner': own, 'by': t['from'], 'type': t['type'], 'to': t['to'], 'points': sorted({x['address'].lower() for x in t.get('authorizationList') or []})}


def main(again):
    K = lambda name, fn: kept(name, fn, again)                                                                  # noqa: E731
    P2 = lambda fn, X: list(cf.ThreadPoolExecutor(2).map(fn, X))                                                # noqa: E731
    m = K('crumbs', crumbs)
    ln, od, hy, mc = K('line', line), K('orders', orders), K('hydra', hydra), K('machine', machine)
    pr = K('press', press)
    # the sample of the paper orders. The words of the input are the lines that come out: read again in three receipts
    S = [r for r in od if r[5]]
    for r in S[:3]:
        n = sum(g['topics'][0] == rpc.TRANSFER for g in ask('eth_getTransactionReceipt', [r[3]])['logs'])
        assert n == r[5], (r, n)
    paper = {w['a']: w['n'] for w in ln if w['a'] != OWNER}
    each = {a: [r[5] for r in S if r[0] == a] for a in paper}
    total = lambda pick: sum(paper[a] * sum(v) / len(v) for a, v in ((a, pick(v)) for a, v in each.items()))       # noqa: E731   each wallet with the mean of its own sample
    rnd = random.Random(14); tries = sorted(total(lambda v: rnd.choices(v, k=len(v))) for _ in range(4000))       # noqa: E702   how far the total moves when the sample is another
    # the copies with money: which, who sent it, and the address that person had paid before
    held = K('held', lambda: held_ever(['0x' + a for a in m['first']]))
    tr = K('came', lambda: dict(zip(held, P2(lambda a: came(a, held[a]), held))))
    by = collections.defaultdict(list)               # (the copy, who sent money to it) -> each time
    for a, (_t, G) in tr.items():
        for g in G:
            if g[0] not in (BEFORE, MACHINE):
                by[a, g[0]].append(g)
    J = sorted(((k, sorted(G, key=lambda g: g[3])) for k, G in by.items()), key=lambda x: -sum(g[1] for g in x[1]))
    mt = K('meant', lambda: dict(zip([j[0] for j in J], P2(lambda j: meant(j[0][0], j[0][1], j[1][0][3]), J))))
    found = [(k, G, mt[k]) for k, G in J if mt.get(k, {}).get('real')]
    hi = K('history', lambda: {k: history(k[0], x['real'], k[1], x['block'], G[0][3]) for k, G, x in found if x['token'] == USDC and G[0][3] - x['block'] < 600_000})      # the longer ones are left out: only the scene needs these
    pairs = collections.defaultdict(dict)
    for (a, who), G, _x in found:
        pairs[a][who] = max(g[3] for g in G)
    af = K('after', lambda: after(pairs))
    now, at = {a: usdc(a) for a in held}, int(blk('latest')['timestamp'], 16)
    rows = [{'a': a, 'who': who, 'real': x['real'], 'letters': split(a, x['real']), 'usd': round(sum(g[1] for g in G), 6), 'pay': [[when(g[3]), g[1], g[2]] for g in G],
             'was': {'ts': x['ts'], 'usd': x['usd'], 'eth': x.get('eth'), 'token': x['token'], 'tx': x['tx'], 'back': x['back']}, 'now': now[a] / 1e6, 'after': af.get((a, who)), 'lines': hi.get((a, who)) or []} for (a, who), G, x in found]
    ar = pickle.loads((KEEP / 'arrived.pkl').read_bytes()) if (KEEP / 'arrived.pkl').exists() else K('arrived', lambda: arrived(m['first'])) if 'arrived' in again else None
    D = {'v': 1, 'block': TOP, 'at': at, 'chain': C, 'crumbs': m['n'], 'both': m['both'], 'line': ln, 'paper': {'orders': sum(paper.values()), 'sample': len(S), 'read': len(od), 'mid': sorted(r[5] for r in S)[len(S) // 2], 'min': min(r[5] for r in S), 'max': max(r[5] for r in S),
                                                                                                                         'est': round(total(list)), 'low': round(tries[100]), 'high': round(tries[-100]), 'fn': PAPER},
         'machine': mc, 'press': pr, 'hydra': hy, 'held': {'copies': len(held), 'usd': round(sum(now.values()) / 1e6, 2), 'mine': sum(1 for _t, G in tr.values() if all(g[0] in (BEFORE, MACHINE) for g in G)),
                                             'left': [[a, who, G[0][1], G[0][2], (mt.get((a, who)) or {}).get('looked', 0)] for (a, who), G in J if not mt.get((a, who), {}).get('real')]}, 'rows': rows}
    if ar:
        big = [r for r in ar['in'] if r[3] >= 10_000 and r[1] != BEFORE]
        D['arrived'] = {'copies': ar['copies'], 'n': len(big), 'usd': round(sum(r[3] for r in big) / 1e6, 2), 'people': len({r[1] for r in big}), 'big': [[r[1], r[2], r[3] / 1e6, r[4]] for r in sorted(big, key=lambda r: -r[3])[:12]]}
    OUT.write_text(json.dumps(D, ensure_ascii=False, separators=(',', ':')) + '\n')
    log('orders', sum(w['n'] for w in ln), D['paper'], '| held', D['held']['copies'], D['held']['usd'], '| proven', len(rows), round(sum({r['a']: r['now'] for r in rows}.values()), 2), collections.Counter(w['fn'] for w in ln))


if __name__ == '__main__':
    main(sys.argv[1:])
