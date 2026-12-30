#!/usr/bin/env python3
"""Ink: the wallets that got early into the tokens that rose the most, crossed over several of them, with the same Score V3 as the other
networks (METHODOLOGY_V3.md, section 1) -> data/nexora_wallet_scores_ink.json, the format of nexora_wallet_scores_base.json.

Ink is small and its public nodes keep everything, so nothing is guessed from candles: every pool of Uniswap V4 and Calamari since the first
block, and every trade of the last 32 days, are read. What the other networks take from GeckoTerminal comes from the chain here, also the
tokens whose pool is against another token ($HKT) or a stock (wNVDAx).

Uso: NEXORA_CACHE=PASTA python3 scripts/radar/ink_wallets.py pools | swaps | winners | early | transfers | receipts | score     (~8 min in all)
     each step keeps what it read and goes on from there; `all` runs them in order."""
import bisect
import concurrent.futures as cf
import json
import math
import os
import pickle
import re
import statistics
import sys
import time
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wallet_history as wh  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
DIR = Path(os.environ.get('NEXORA_CACHE', '/tmp/nexora-cache')) / 'ink'
CHAIN, DAYS, DAY = 'ink', 32, 86400
NODE, WIDE = 'https://ink-rpc.publicnode.com', 'https://rpc-qnd.inkonchain.com'      # 50,000 blocks with a contract; 10,000 without one
VAULTS = ['0x360e68faccca8ca495c1b759fd9eee466db9fb32', '0x6e4723a612831afb9f5b2a5ae22723c37aab9560']                    # Uniswap V4, Calamari
ZERO, WETH = '0x' + '0' * 40, '0x4200000000000000000000000000000000000006'
USD = {'0x2d270e6886d130d724215a266106e6832161eaed', '0xe343167631d89b6ffc58b88d6b7fb0228795491d', '0x0200c29006150606b650577bbe7b6248f58470c1',
       '0xf1815bd50389c46847f0bda824ec8da914045d14'}                                 # USDC, USDG, USDT0, USDC.e: all with 6 decimals
MONEY = {ZERO, WETH} | USD
T_INIT, T_SWAP4 = '0xdd466e674ea557f56295e2d0218a125ea4b4f0f6f3307b95f85e6110838d6438', wh.T_SWAP_V4
T_TRANSFER, T_SWAP3, T_PCS, T_SWAP2 = wh.T_TRANSFER, wh.T_SWAP_V3, wh.T_SWAP_PCS, wh.T_SWAP_V2
T_AERO = '0xb3e2773606abfd36b5bd91394b3a54d1398336c65005baf7bf7a05efeffaf75b'
KEEP = {T_TRANSFER, T_SWAP4, T_SWAP3, T_PCS, T_SWAP2, T_AERO}
MIN_RISE, MIN_PEAK, MIN_VOLUME = 4, 60_000, 20_000   # a winner: 4 times its first price, a peak of US$ 60k, real money traded
MAX_PEAK = 1_000_000_000
EARLY_SHARE, MIN_BUY = 4, 20            # early = below a quarter of the peak; US$ 20 or more in all
MIN_WINNERS = 2
MORE_RISE, MORE_PEAK, MORE_VOLUME, MORE_SHARE = 2, 20_000, 10_000, 2      # the smaller ones, bought below half of the peak: two of them, or one and
BUSY = (12, 1500)                       # this many transactions in the window, is enough to be READ. It widens who is read, never who passes
SNIPE_BLOCKS = 3                        # one block a second here: up to 3 s after the launch
BOT_TXS, BOT_SWAPS, BOT_NONCE = 3000, 100, 30_000
SYNC_MIN, SYNC_SHARE = 3, 0.25          # the same second in 3 tokens or more, and in a quarter of the tokens both bought
SAME_SHARE, SAME_MIN, FARM = 0.6, 8, 4  # base_active.py: a group that buys the same tokens is one hand
SERVICE_NONCE = 1000
# bitcoin, staked ether, stocks: what is paid with, not a launch. Only a coin many pools are against counts, never one that copies the name
ASSET = re.compile(r'w[A-Z0-9]{1,6}x|k(BTC|HYPE)|[a-z]{0,3}(BTC|ETH)|XAUT0?|GHO|USD.*')


def farm():
    """(wallets, tokens) of the farm of Ink, scripts/radar/ink_farm.py"""
    f = ROOT / 'data/nexora_ink_farm.json'
    d = json.loads(f.read_text()) if f.exists() else {'payers': [], 'tokens': []}
    return {w for p in d['payers'] for w in [p['a'], *p['fed']]} | {d.get('hub')}, {t['token'] for t in d['tokens']}


def coordinated():
    """the same address is the same hand on every network: who enters together, or was fed by one hand, on the other ones; and the side wallets"""
    out = set()
    for f in ('nexora_wallet_scores.json', 'nexora_wallet_scores_base.json'):
        for w in json.loads((ROOT / 'data' / f).read_text())['wallets'] if (ROOT / 'data' / f).exists() else []:
            if w.get('syncWith') or any(x.startswith('SHARED_FUNDING_GROUP') for x in w.get('reasons') or []):
                out.add(w['address'])
    side = ROOT / 'data/nexora_side_wallets.json'
    return out | set(re.findall(r'0x[0-9a-f]{40}', side.read_text().lower()) if side.exists() else [])


def log(*a):
    print(datetime.now(timezone.utc).strftime('%H:%M:%S'), *a, flush=True)


def post(url, body, timeout=50):
    r = urllib.request.Request(url, json.dumps(body).encode(), {'content-type': 'application/json', 'user-agent': 'nexora-research/0.1'})
    return json.load(urllib.request.urlopen(r, timeout=timeout))


def call(method, params, url=NODE, tries=9):
    err = ''
    for k in range(tries):
        try:
            j = post(url, {'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params})
            if 'result' in j:
                return j['result']
            err = str(j.get('error'))
            if re.search('max results|too large|limit exceeded|too many', err, re.I) and method == 'eth_getLogs':
                return None                                                # the window has to be cut
        except Exception as e:  # noqa: BLE001
            err = str(e)
        time.sleep(0.8 * (k + 1))
    raise RuntimeError(f'{method}: {err[:160]}')


def logs(lo, hi, topics, address=None, url=NODE):
    f = {'fromBlock': hex(lo), 'toBlock': hex(hi), 'topics': topics, **({'address': address} if address else {})}
    r = call('eth_getLogs', [f], url)
    if r is not None:
        return r
    if hi <= lo:
        raise RuntimeError('one block has too many logs')
    m = (lo + hi) // 2
    return logs(lo, m, topics, address, url) + logs(m + 1, hi, topics, address, url)


def batch(calls, size=90, workers=10):
    def one(i):
        c = calls[i:i + size]
        for k in range(10):
            try:
                j = {x['id']: x.get('result') for x in post(NODE, [{'jsonrpc': '2.0', 'id': n, 'method': m, 'params': p} for n, (m, p) in enumerate(c)])}
                return [j.get(n) for n in range(len(c))]
            except Exception:  # noqa: BLE001
                time.sleep(1 + k)
        return [None] * len(c)
    with cf.ThreadPoolExecutor(workers) as ex:
        return [y for r in ex.map(one, range(0, len(calls), size)) for y in r]


def save(name, x):
    DIR.mkdir(parents=True, exist_ok=True)
    f = DIR / name
    f.with_suffix('.part').write_bytes(pickle.dumps(x))
    f.with_suffix('.part').replace(f)


def load(name, default=None):
    f = DIR / name
    return pickle.loads(f.read_bytes()) if f.exists() else default


def sint(h):
    v = int(h, 16)
    return v - (1 << 256) if v >> 255 else v


# ---------------------------------------------------------------- the chain
def pools():
    """every V4 pool since the first block: {id: (vault, coin 0, coin 1, block)}. A new run reads only the new blocks."""
    d = load('pools.pkl', {'head': -1, 'rows': {}})
    head = int(call('eth_blockNumber', []), 16) - 5
    jobs = [(v, a, min(a + 49_999, head)) for v in VAULTS for a in range(d['head'] + 1, head + 1, 50_000)]
    with cf.ThreadPoolExecutor(8) as ex:
        for (v, _, _), rows in zip(jobs, ex.map(lambda j: logs(j[1], j[2], [T_INIT], j[0]), jobs)):
            for x in rows:
                d['rows'][x['topics'][1]] = (v, '0x' + x['topics'][2][26:], '0x' + x['topics'][3][26:], int(x['blockNumber'], 16))
    d['head'] = head
    save('pools.pkl', d)
    log('pools', len(d['rows']), 'head', head)


def swaps():
    """every trade of the last DAYS days, an hour in each file: (pool, block, tx, log index, amount 0, amount 1, sqrt price)."""
    head = load('pools.pkl')['head']
    (DIR / 'sw').mkdir(parents=True, exist_ok=True)
    hours = [h for h in range(head // 3600 - 1, (head - DAYS * DAY) // 3600 - 1, -1) if not (DIR / 'sw' / f'{h * 3600}.pkl').exists()]

    def one(h):
        rows = logs(h * 3600, h * 3600 + 3599, [T_SWAP4], VAULTS)
        f = DIR / 'sw' / f'{h * 3600}.pkl'
        f.write_bytes(pickle.dumps([(x['topics'][1], int(x['blockNumber'], 16), x['transactionHash'], int(x['logIndex'], 16), sint(x['data'][2:66]),
                                     sint(x['data'][66:130]), int(x['data'][130:194], 16)) for x in rows]))
        return len(rows)
    with cf.ThreadPoolExecutor(10) as ex:
        log('hours read', len(hours), 'trades', sum(ex.map(one, hours)))


class Prices:
    """US$ of a coin by the hour, from the trades themselves: ETH against the dollars, then the coins other tokens are sold against."""

    def __init__(self, eth):
        self.t = {}
        self.eth = self.row(eth)

    @staticmethod
    def row(d):
        hs = sorted(d)
        return hs, [d[h] for h in hs]

    @staticmethod
    def at_(row, block):
        hs, v = row
        i = bisect.bisect_right(hs, block // 3600) - 1
        return v[max(0, i)] if v else None

    def usd(self, coin, block):
        """US$ of one raw unit"""
        if coin in (ZERO, WETH):
            return self.at_(self.eth, block) / 1e18
        if coin in USD:
            return 1e-6
        r = self.t.get(coin)
        return self.at_(r, block) if r else None


def trades():
    d = load('pools.pkl')
    lo, by = d['head'] - DAYS * DAY, defaultdict(list)
    for f in sorted((DIR / 'sw').glob('*.pkl'), key=lambda f: int(f.stem)):
        if int(f.stem) + 3599 >= lo:
            for p, b, tx, li, a0, a1, sq in pickle.loads(f.read_bytes()):
                by[p].append((b, li, tx, a0, a1, sq))
    return d, by


def winners():
    d, by = trades()
    info, head = d['rows'], d['head']
    hour = defaultdict(list)
    for p, v in by.items():                                    # ETH against a dollar
        r = info.get(p)
        if r and r[1] in (ZERO, WETH) and r[2] in USD:
            for b, _li, _tx, a0, a1, _sq in v:
                if a0 and abs(a1) > 20e6:
                    hour[b // 3600].append(abs(a1 / 1e6) / abs(a0 / 1e18))
    px = Prices({h: statistics.median(v) for h, v in hour.items()})
    # the coins many pools are against ($HKT, stocks, staked ether…): their own price first
    n = Counter(c for p in by if p in info for c in info[p][1:3] if c not in MONEY)
    for coin in [c for c, k in n.most_common(60) if k >= 8]:
        h = defaultdict(list)
        for p, v in by.items():
            r = info.get(p)
            if not r or coin not in r[1:3]:
                continue
            first, other = r[1] == coin, r[2] if r[1] == coin else r[1]
            if other not in MONEY:
                continue
            for b, _li, _tx, a0, a1, sq in v:
                u = px.usd(other, b)
                if sq and abs(a1 if first else a0) * u >= 5:
                    x = (sq / 2 ** 96) ** 2
                    h[b // 3600].append((x if first else 1 / x) * u)
        if len(h) >= 3:
            px.t[coin] = px.row({k: statistics.median(v) for k, v in h.items()})
    rank = lambda c: -1e9 if c in MONEY else -n[c] if c in px.t else 1  # noqa: E731     of two coins, the one more pools are against is the money
    sold = defaultdict(list)
    for p in by:
        r = info.get(p)
        if r and rank(r[1]) != rank(r[2]):
            first = rank(r[1]) > rank(r[2])                     # is the token the first coin of the pool?
            sold[r[1] if first else r[2]].append((p, r[2] if first else r[1], first))
    toks = [t for t, ps in sold.items() if sum(len(by[p[0]]) for p in ps) >= 60]
    res = batch([('eth_call', [{'to': t, 'data': f}, 'latest']) for t in toks for f in ('0x18160ddd', '0x313ce567', '0x95d89b41')])
    out = {}
    for i, t in enumerate(toks):
        try:
            supply, dec = int(res[3 * i], 16), int(res[3 * i + 1], 16)
        except (TypeError, ValueError):
            continue
        pts = []
        for p, q, first in sold[t]:
            for b, li, tx, a0, a1, sq in by[p]:
                mine, paid, u = (a0, a1, px.usd(q, b)) if first else (a1, a0, px.usd(q, b))
                if mine and paid and sq and u:
                    x = (sq / 2 ** 96) ** 2
                    pts.append((b, li, (x if first else 1 / x) * u * 10 ** dec, abs(paid) * u, tx, mine > 0))     # mine > 0: they received the token
        if len(pts) < 60:
            continue
        pts.sort()
        s, h = supply / 10 ** dec, defaultdict(list)
        for q in pts:
            if q[3] >= 5:
                h[q[0] // 3600].append(q[2])
        if len(h) < 2:
            continue
        top = sorted((statistics.median(v) for v in h.values()), reverse=True)[1]          # the second best hour, never one spike
        out[t] = {'sym': wh.decode_str(res[3 * i + 2]) or '?', 'dec': dec, 'supply': s, 'born': min(info[p[0]][3] for p in sold[t]), 'launch': statistics.median(q[2] for q in pts[:7]) * s,
                  'peak': top * s, 'now': pts[-1][2] * s, 'volume': sum(q[3] for q in pts), 'pts': pts, 'hours': {k: statistics.median(v) for k, v in h.items()}}
    theirs = farm()[1]                                       # tokens the farm made look like winners
    win = [t for t, x in out.items() if t not in theirs and x['born'] > head - DAYS * DAY and MIN_PEAK <= x['peak'] < MAX_PEAK and x['peak'] >= MIN_RISE * max(x['launch'], 1) and x['volume'] >= MIN_VOLUME]
    more = [t for t, x in out.items() if t not in theirs and t not in win and x['born'] > head - DAYS * DAY and MORE_PEAK <= x['peak'] < MAX_PEAK
            and x['peak'] >= MORE_RISE * max(x['launch'], 1) and x['volume'] >= MORE_VOLUME]
    save('winners.pkl', {'head': head, 'more': {t: {**out[t], 'pts': [p for p in out[t]['pts'] if p[5] and p[3] >= 5]} for t in more}, 'tokens': {t: {k: v for k, v in x.items() if k not in ('pts', 'hours')} for t, x in out.items()}, 'win': {t: out[t] for t in win}, 'eth': px.eth, 'prices': px.t})
    log('tokens', len(out), 'winners', len(win), 'smaller', len(more), 'coins with a price of their own', len(px.t))


def early():
    d, need = load('winners.pkl'), {}
    all_ = {**d['win'], **d['more']}
    for t, x in all_.items():
        bar = x['peak'] / (EARLY_SHARE if t in d['win'] else MORE_SHARE) / x['supply']
        over = [h for h in sorted(x['hours']) if x['hours'][h] >= bar]
        need[t] = [p for p in x['pts'] if p[0] < (over[0] + 1) * 3600 and p[2] < bar and p[3] >= 5 and p[5]] if over else []
    hs = sorted({p[4] for v in need.values() for p in v})
    who = {h: (r or {}).get('from') for h, r in zip(hs, batch([('eth_getTransactionByHash', [h]) for h in hs], 100, 12))}
    got = defaultdict(dict)
    for t, v in need.items():
        x = all_[t]
        for b, _li, p, usd, tx, _in in v:
            w = who.get(tx)
            if w:
                e = got[w].setdefault(t, {'usd': 0, 'first': b, 'room': round(x['peak'] / max(p * x['supply'], 1), 1)})
                e['usd'] += usd
    got = {w: {t: e for t, e in v.items() if e['usd'] >= MIN_BUY} for w, v in got.items()}
    theirs, one = farm()[0], sorted(w for w, v in got.items() if len(v) < MIN_WINNERS)
    n = batch([('eth_getTransactionCount', [w, hex(b)]) for w in one for b in (d['head'] - DAYS * DAY, d['head'])], 100, 12)
    busy = {w for i, w in enumerate(one) if n[2 * i] and n[2 * i + 1] and BUSY[0] <= int(n[2 * i + 1], 16) - int(n[2 * i], 16) <= BUSY[1]}
    got = {w: v for w, v in got.items() if w not in theirs and (len(v) >= MIN_WINNERS or w in busy)}
    save('early.pkl', got)
    log('early buys', len(hs), 'unread', sum(not who[h] for h in hs), 'wallets in', MIN_WINNERS, 'or more', len(got) - len(busy & set(got)), 'in one, and busy', len(busy & set(got)))


def transfers():
    """every ERC-20 transfer of the candidates, in windows of 10,000 blocks, up to 300 wallets in each question."""
    ws, head = sorted(load('early.pkl')), load('pools.pkl')['head']
    tag = f'{head}_{len(ws)}'
    folder = DIR / ('wl_' + tag)
    folder.mkdir(parents=True, exist_ok=True)
    pad = ['0x' + '0' * 24 + w[2:] for w in ws]
    groups = [pad[i:i + 300] for i in range(0, len(pad), 300)]
    jobs = [(g, side, lo) for lo in range(head - DAYS * DAY, head, 10_000) for g in range(len(groups)) for side in (0, 1)]

    def one(j):
        g, side, lo = j
        f = folder / f'{g}_{side}_{lo}.pkl'
        if not f.exists():
            rows = logs(lo, min(head, lo + 9_999), [T_TRANSFER, groups[g], None] if side == 0 else [T_TRANSFER, None, groups[g]], url=WIDE)
            f.write_bytes(pickle.dumps([(int(x['blockNumber'], 16), int(x['logIndex'], 16), x['transactionHash'], x['address'].lower(), '0x' + x['topics'][1][26:], '0x' + x['topics'][2][26:],
                                         int(x['data'][:66], 16)) for x in rows if len(x['topics']) == 3 and len(x['data']) > 2]))
    with cf.ThreadPoolExecutor(12) as ex:
        list(ex.map(one, jobs))
    rows = sorted({r for f in folder.glob('*.pkl') for r in pickle.loads(f.read_bytes())})
    save('rows.pkl', rows)
    log('transfers of the candidates', len(rows))


def receipts():
    rows, ws = load('rows.pkl'), set(load('early.pkl'))
    tx = defaultdict(set)
    for r in rows:
        for w in r[4:6]:
            if w in ws:
                tx[w].add(r[2])
    robots = {w for w, v in tx.items() if len(v) > BOT_TXS}
    have = load('receipts.pkl', {})
    todo = sorted({h for w, v in tx.items() if w not in robots for h in v} - set(have))
    for i in range(0, len(todo), 6000):
        part = todo[i:i + 6000]
        for h, r in zip(part, batch([('eth_getTransactionReceipt', [h]) for h in part], 60, 12)):
            if r:
                gas = int(r['gasUsed'], 16) * int(r['effectiveGasPrice'], 16) + int(r.get('l1Fee') or '0x0', 16)
                have[h] = (r['from'], r['status'] == '0x1', int(r['blockNumber'], 16), gas,
                           [(int(g['logIndex'], 16), g['address'].lower(), g['topics'], g['data']) for g in r['logs'] if g['topics'] and g['topics'][0] in KEEP])
    save('receipts.pkl', have)
    save('robots.pkl', robots)
    log('receipts', len(have), 'missing', len([h for h in todo if h not in have]), 'robots by number of transactions', len(robots))


# ---------------------------------------------------------------- the score
def first_money(ws, head):
    """who sent each wallet its first ETH: the first block where it had a balance or had signed something (the nodes keep every block)."""
    lo, hi = {w: 0 for w in ws}, {w: head for w in ws}
    while True:
        act = [w for w in ws if hi[w] - lo[w] > 1]
        if not act:
            break
        mid = {w: (lo[w] + hi[w]) // 2 for w in act}
        r = batch([c for w in act for c in (('eth_getBalance', [w, hex(mid[w])]), ('eth_getTransactionCount', [w, hex(mid[w])]))], 60, 8)
        for k, w in enumerate(act):
            b, n = r[2 * k], r[2 * k + 1]
            if b is None or n is None:
                hi[w] = lo[w] = -1                             # not read: nothing is said about it
            elif int(b, 16) or int(n, 16):
                hi[w] = mid[w]
            else:
                lo[w] = mid[w]
    blocks = sorted({hi[w] for w in ws if hi[w] > 0})
    full = dict(zip(blocks, batch([('eth_getBlockByNumber', [hex(b), True]) for b in blocks], 5, 8)))
    out = {}
    for w in ws:
        txs = (full.get(hi[w]) or {}).get('transactions') or []
        paid = [(int(t['value'], 16), t['from']) for t in txs if (t.get('to') or '').lower() == w and int(t['value'], 16)]
        paid = paid or [(int(t['value'], 16), t['from']) for t in txs if w[2:] in t['input'].lower()]                    # inside a contract, or a bridge
        out[w] = {'block': hi[w], 'from': max(paid)[1] if paid else None}
    fr = sorted({v['from'] for v in out.values() if v['from']})
    n = dict(zip(fr, batch([('eth_getTransactionCount', [a, 'latest']) for a in fr])))
    code = dict(zip(fr, batch([('eth_getCode', [a, 'latest']) for a in fr])))
    for v in out.values():
        if v['from']:
            c = code.get(v['from']) or '0x'
            v['nonce'], v['eoa'] = int(n.get(v['from']) or '0x0', 16), c == '0x' or c.startswith('0xef0100')
    return out


def groups_of(first):
    """wallets that keep buying the same tokens: base_active.py's rule for a farm. {wallet: size of its group}"""
    toks = {w: set(f) for w, f in first.items() if len(f) >= SAME_MIN}
    up = {w: w for w in toks}

    def root(w):
        while up[w] != w:
            up[w] = up[up[w]]
            w = up[w]
        return w
    ws = sorted(toks)
    for i, a in enumerate(ws):
        for b in ws[i + 1:]:
            k = len(toks[a] & toks[b])
            if k >= SAME_MIN and k >= SAME_SHARE * max(len(toks[a]), len(toks[b])):
                up[root(a)] = root(b)
    size = Counter(root(w) for w in ws)
    return {w: size[root(w)] for w in ws}


def score():
    W, rc, rows, cands, robots = load('winners.pkl'), load('receipts.pkl'), load('rows.pkl'), load('early.pkl'), load('robots.pkl')
    d = load('pools.pkl')
    info, head = d['rows'], d['head']
    head_ts = int(call('eth_getBlockByNumber', [hex(head), False])['timestamp'], 16)
    ts = lambda b: head_ts - (head - b)  # noqa: E731                                    one block a second, always
    px = Prices({})
    px.eth, px.t = W['eth'], dict(W['prices'])
    # tokens, and the pairs that are contracts of their own (V2 and V3)
    pairs = sorted({a for r in rc.values() for _, a, t, _ in r[4] if t[0] in (T_SWAP3, T_PCS, T_SWAP2, T_AERO)})
    res = batch([('eth_call', [{'to': a, 'data': f}, 'latest']) for a in pairs for f in ('0x0dfe1681', '0xd21220a7')])
    two = {a: tuple('0x' + r[26:66] for r in res[2 * i:2 * i + 2]) for i, a in enumerate(pairs) if all(r and len(r) >= 66 for r in res[2 * i:2 * i + 2])}
    toks = sorted({r[3] for r in rows} | {c for v in two.values() for c in v})
    res = batch([('eth_call', [{'to': a, 'data': f}, 'latest']) for a in toks for f in ('0x313ce567', '0x95d89b41')])
    meta = {}
    for i, a in enumerate(toks):
        try:
            meta[a] = {'dec': int(res[2 * i], 16), 'sym': wh.decode_str(res[2 * i + 1]) or '?'}
        except (TypeError, ValueError):
            meta[a] = {'dec': 18, 'sym': '?'}
    assets = {c for c, (_, v) in px.t.items() if c in meta and (ASSET.fullmatch(meta[c]['sym']) or all(0.9 < x * 10 ** meta[c]['dec'] < 1.15 for x in v))}
    log('not launches', sorted(meta[c]['sym'] for c in assets))
    money = MONEY | assets

    def legs(r):
        for _li, a, t, data in r[4]:
            w = [data[2 + 64 * k:66 + 64 * k] for k in range((len(data) - 2) // 64)]
            if t[0] == T_SWAP4 and a in VAULTS:
                p = info.get(t[1])
                if p:
                    yield p[1], abs(sint(w[0])), p[2], abs(sint(w[1]))
            elif a in two and t[0] in (T_SWAP3, T_PCS):
                yield two[a][0], abs(sint(w[0])), two[a][1], abs(sint(w[1]))
            elif a in two and t[0] in (T_SWAP2, T_AERO):
                yield two[a][0], abs(int(w[0], 16) - int(w[2], 16)), two[a][1], abs(int(w[1], 16) - int(w[3], 16))

    def price(tok, ls, b):
        """US$ of a raw unit in this trade: along the legs of the transaction to a coin whose price is known, up to 3 steps"""
        near, seen = [(tok, 1.0)], {tok}
        for _ in range(3):
            nxt = []
            for c, k in near:
                for a0, x0, a1, x1 in sorted(ls, key=lambda g: -g[1]):
                    for me, mine, it, its in ((a0, x0, a1, x1), (a1, x1, a0, x0)):
                        if me == c and it not in seen and mine and its:
                            u = px.usd(it, b)
                            if u:
                                return k * its / mine * u
                            seen.add(it)
                            nxt.append((it, k * its / mine))
            near = nxt
        return px.usd(tok, b)

    events, unpriced, per, gone = defaultdict(list), 0, Counter(), Counter()
    by_tx = defaultdict(list)
    for r in rows:
        by_tx[r[2]].append(r)
    ws = set(cands) - robots
    for h, tr in by_tx.items():
        delta = defaultdict(int)
        for _b, _li, _h, tok, fr, to, amt in tr:
            if fr in ws:
                delta[(fr, tok)] -= amt
            if to in ws:
                delta[(to, tok)] += amt
        r = rc.get(h)
        if not r:
            gone.update({w for w, _ in delta})
            continue
        ls = list(legs(r)) if r[1] else []
        in_legs = {c for g in ls for c in (g[0], g[2])}
        for (w, tok), q in delta.items():
            if not q or tok in money:
                continue
            usd = None
            if tok in in_legs and r[0] == w:
                u = price(tok, ls, r[2])
                if u:
                    usd = abs(q) * u
                    per[(w, tok)] += 1
                else:
                    unpriced += 1
            kind = ('buy' if q > 0 else 'sell') if usd is not None else ('tin' if q > 0 else 'tout')
            events[w].append((ts(r[2]), r[2], h, tok, q / 10 ** meta[tok]['dec'], kind, usd, r[3] * px.usd(ZERO, r[2]) if usd is not None else 0))
    robots |= {w for (w, _), n in per.items() if n > BOT_SWAPS}
    ask = sorted(cands)
    nonce = dict(zip(ask, batch([('eth_getTransactionCount', [w, 'latest']) for w in ask])))
    robots |= {w for w, n in nonce.items() if n and int(n, 16) > BOT_NONCE}
    code = dict(zip(ask, batch([('eth_getCode', [w, 'latest']) for w in ask])))
    log('trades with a price', sum(per.values()), 'without', unpriced, 'robots', len(robots))

    # who enters together: the same second, again and again; and who buys the same list of tokens
    first = {w: {} for w in events}
    for w, ev in events.items():
        for _t, b, _h, tok, _q, kind, _u, _g in sorted(ev, key=lambda e: e[1]):
            if kind == 'buy':
                first[w].setdefault(tok, b)
    at = defaultdict(set)
    for w, f in first.items():
        for tok, b in f.items():
            at[(tok, b)].add(w)
    pair = Counter()
    for v in at.values():
        v = sorted(v)
        if 2 <= len(v) <= 12:
            pair.update((v[i], v[j]) for i in range(len(v)) for j in range(i + 1, len(v)))
    sync = defaultdict(set)
    for (a, b), n in pair.items():
        if n >= SYNC_MIN and n >= SYNC_SHARE * len(set(first[a]) & set(first[b])):
            sync[a].add(b)
            sync[b].add(a)
    herd = groups_of(first)
    born = {}
    for p in info.values():
        for c in p[1:3]:
            born[c] = min(born.get(c, p[3]), p[3])
    snipes = Counter(w for w, f in first.items() for t in cands[w] if t in f and f[t] - (W['win'].get(t) or W['more'].get(t) or {}).get('born', 0) <= SNIPE_BLOCKS)

    used = sorted({e[3] for ev in events.values() for e in ev})
    wh.CHAIN = CHAIN
    kept = load('market.pkl', {'at': 0})
    market = kept['rows'] if time.time() - kept['at'] < 3600 and set(used) <= kept['asked'] else wh.dexscreener_tokens(used)
    save('market.pkl', kept if market is kept.get('rows') else {'at': time.time(), 'asked': set(used), 'rows': dict(market)})
    for t in used:                                             # a dead token leaves DEX Screener: its birth is still on the chain
        market.setdefault(t, {'sym': meta[t]['sym'], 'price': 0, 'liq': 0, 'pool': None, 'dex': None})
        if born.get(t):
            market[t]['created'] = ts(born[t]) * 1000
    policy = json.loads((ROOT / 'risk-intelligence/wallet-policy.json').read_text())
    out = []
    for w in ask:
        ps, st, gas, last, t24, t7 = wh.wallet_positions(events.get(w, []), market, meta, head_ts)
        sc, parts = wh.wallet_score(st)
        why = []
        if gone[w] > 5 and gone[w] > 0.03 * len(events.get(w, [1])):
            sc, parts = None, None
            why.append('HISTORY_INCOMPLETE')
        c = code.get(w)
        if c is None or not (c == '0x' or c.startswith('0xef0100')):
            why.append('CONTRACT')
        if w in robots:
            why.append('BOT_HIGH_FREQUENCY')
        if snipes[w] >= 2:
            why.append('LAUNCH_SNIPER')
        if sync.get(w) or herd.get(w, 0) >= FARM:
            why.append('SYNCHRONIZED_ENTRIES')
        if st['closed'] >= 5 and st['realized_pnl_usd'] < 0 and (st['win_rate'] or 0) < 0.4:
            why.append('NET_LOSS_LOW_WIN_RATE')
        if st['positions_paid'] >= 5 and st['heavy_losses'] / st['positions_paid'] >= 0.6:
            why.append('HEAVY_LOSSES')
        out.append({'w': w, 'ps': ps, 'st': st, 'gas': gas, 'last': last, 't24': t24, 't7': t7, 'sc': sc, 'parts': parts, 'why': why})
    hope = [r['w'] for r in out if r['sc'] is not None and not r['why'] and r['st']['realized_pnl_usd'] > 0]
    money_from = first_money(hope, head)
    same = defaultdict(list)
    for w, v in money_from.items():
        if v['from'] and v['eoa'] and v['nonce'] < SERVICE_NONCE:
            same[v['from']].append(w)
    group = {w: 'FUND-' + f[2:6].upper() for f, v in same.items() for w in v if len(v) >= 2 or f in cands}
    group.update({f: 'FUND-' + f[2:6].upper() for f in same if f in cands})      # who paid another wallet of the list is the same hand
    fed, others = farm()[0], coordinated()
    group.update({r['w']: 'FARM-INK' for r in out if r['w'] in fed})
    done = []
    for r in out:
        w, st = r['w'], r['st']
        if w in others:
            r['why'].append('COORDINATED_ELSEWHERE')
        if w in group:
            r['why'].append('SHARED_FUNDING_GROUP:' + group[w])
        crit = {'distinct_tokens': st['positions_paid'] >= policy['min_distinct_tokens'], 'closed_positions': st['closed'] >= policy['min_verified_closed_positions'],
                'realized_2x': len(set(st['tokens_2x'])) >= policy['min_realized_2x_tokens'], 'win_rate': (st['win_rate'] or 0) >= policy['min_closed_win_rate'],
                'net_pnl_positive': st['realized_pnl_usd'] > policy['min_net_realized_pnl_usd_exclusive'], 'history_days': DAYS >= policy['min_history_days'], 'independence_verified': False}
        hard = ('CONTRACT', 'COORDINATED_ELSEWHERE', 'BOT_HIGH_FREQUENCY', 'LAUNCH_SNIPER', 'SHARED_FUNDING_GROUP', 'NET_LOSS_LOW_WIN_RATE', 'HEAVY_LOSSES')
        status = 'REJECTED' if any(x.split(':')[0] in hard for x in r['why']) else 'NO_DATA' if r['sc'] is None else 'WATCHLIST'
        r['ps'].sort(key=lambda p: (-(p['buyUsd'] + (p['openUsd'] or 0)), -(p['lastAt'] or 0)))
        done.append({'address': w, 'chain': CHAIN, 'sources': ['ink_early'], 'status': status, 'reasons': r['why'], 'score': r['sc'], 'parts': r['parts'],
                     'meetsNumericCriteria': all(v for k, v in crit.items() if k != 'independence_verified'), 'criteria': crit,
                     'stats': {k: (round(v, 2) if isinstance(v, float) else v) for k, v in st.items() if k != 'delays'}, 'gasUsd': round(r['gas'], 2), 'lastTradeAt': r['last'],
                     'trades24h': r['t24'], 'trades7d': r['t7'], 'syncWith': sorted(sync.get(w, []))[:20] or ([w] if herd.get(w, 0) >= FARM else []),
                     'earlyIn': [{'token': t, 'sym': W['win'][t]['sym'], 'room': e['room']} for t, e in sorted(cands[w].items(), key=lambda x: -x[1]['room']) if t in W['win']],
                     'funder': (money_from.get(w) or {}).get('from'), 'positions': r['ps'][:60], 'positionsTotal': len(r['ps'])})
    done.sort(key=lambda x: (x['status'] != 'WATCHLIST', -(x['score'] or -1)))
    done = [x for x in done if x['status'] == 'WATCHLIST'] + [dict(x, positions=[]) for x in done if x['status'] != 'WATCHLIST']      # the refused ones: why, not every trade
    names = {p['token'] for x in done for p in x['positions']}
    result = {'version': 1, 'chain': CHAIN, 'observedAt': datetime.fromtimestamp(head_ts, timezone.utc).isoformat(timespec='seconds'), 'window': {'days': DAYS, 'toBlock': head},
              'policy': {'wallet': policy['version'], 'status': policy['status']},
              'method': 'Ink: early buyers of the tokens that rose the most, crossed over several winners, from every trade of Uniswap V4 and Calamari; Score V3 experimental '
                        '(METHODOLOGY_V3.md section 1); independence not verifiable from public logs.',
              'universe': {'winners': [{'token': t, 'sym': x['sym'], 'multiple': round(x['peak'] / max(x['launch'], 1), 1), 'peakFdv': round(x['peak']), 'early': sum(t in v for v in cands.values())}
                                       for t, x in sorted(W['win'].items(), key=lambda k: -k[1]['peak'] / max(k[1]['launch'], 1))], 'tokens': len(W['tokens']), 'candidates': len(cands)},
              'counts': dict(Counter(x['status'] for x in done)), 'reasons': dict(Counter(y.split(':')[0] for x in done for y in x['reasons'])),
              'wallets': done, 'crossChain': {}, 'market': {k: v for k, v in market.items() if k in names}, 'tokenMeta': {k: v for k, v in meta.items() if k in names}}
    sys.path.insert(0, str(ROOT / 'scripts'))
    from wallets_v3 import light
    (ROOT / 'data/nexora_wallet_scores_ink.json').write_text(json.dumps(light(result), separators=(',', ':')) + '\n')
    log('score', result['counts'], result['reasons'])
    return result


STEPS = {f.__name__: f for f in (pools, swaps, winners, early, transfers, receipts, score)}
if __name__ == '__main__':
    for s in (STEPS if sys.argv[1:] == ['all'] else sys.argv[1:]):
        STEPS[s]()
