"""Whose hands is the token in? Groups that move together, snipers still inside, supply kept in side wallets, and who paid for the rise.
    python3 scripts/radar/hands.py robinhood 0xTOKEN [0xTOKEN …]      (prints one line per token)
28/12/2026, the owner: a bad wallet does not bring a token down, it raises a suspicion. A strong one (a group getting in together, a sniper still holding, a lot of supply in side
wallets, many wallets paid by one) is an alert; a very ugly one on the first reading refuses the token, and when those wallets leave the token is read again.
29/12/2026, the owner: from OBS on the token goes under observation (off the list, no buy, still read like the others), and a slice worth more than SLICE_USD refuses it sooner.
What counts is who RECEIVES and SENDS the token, never who signs: a deliverer of smart accounts signs for other people ($SUMI). Same block once is chance, twice or more is a pattern.
What a contract hands out to many wallets at once (rewards to the holders, a delivery) is not a trade of theirs: $INKAT pays its holders like that, and all of them looked like one group.
An address is not a person: a group may be one hand, or the customers of one copy-trade robot. For whoever buys, it is the same risk: they sell together."""
import bisect
import collections
import json
import math
import statistics
import sys
import time
import urllib.request

import rpc

ZERO, DEAD = '0x' + '0' * 40, '0x' + '0' * 36 + 'dead'
PM = {'robinhood': '0x8366a39cc670b4001a1121b8f6a443a643e40951', 'base': '0x498581ff718922c3f8e6a244956af099b2652b2b', 'ink': '0x360e68faccca8ca495c1b759fd9eee466db9fb32'}
SWAP = '0x40e9cecb9f5f1f1c5b9c97dec2917b7ee92e57ba5563708daca94dd84ad7112f'      # Swap(bytes32,address,int128,int128,uint160,uint128,int24,uint24)
BPS = {'robinhood': 10, 'base': 5, 'ink': 1}      # blocks per second, more or less: only to say "seconds after the launch"
SPAN = {'robinhood': 5_000_000, 'base': 45_000, 'ink': 50_000}
TIMES = {'robinhood': 2, 'base': 2, 'ink': 3}     # shared blocks that make a pair (an Ink block lasts a whole second)
SNIPE_S, SPRAY = 60, 25
MOST = 500_000                                    # transfers of one token (300 thousand take 170 MB): one with more than this is not read
FAN = 3                                           # a transaction that moves the token of this many wallets is a delivery, not a trade of each
CRUMB = 20                                        # who gets less than one part in this many of what another one got in the same transaction takes a commission
BURST = 3                                         # trades come in bursts: a block is this many times likelier to be shared than if they were spread evenly
signed = lambda x: (lambda v: v - (1 << 256) if v >> 255 else v)(int(x, 16))      # noqa: E731


def read(chain, token, birth, pool=None, head=None, swaps=True):
    """every transfer of the token, what its wallets hold, and the trades of its V4 pool (`swaps`)"""
    head = head or rpc.head(chain) - 5
    same = sys.intern                                  # an address and a hash come many times: kept once
    row = lambda x: (int(x['blockNumber'], 16), int(x['logIndex'], 16), same(x['transactionHash']), same(rpc.unpad(x['topics'][1])), same(rpc.unpad(x['topics'][2])),  # noqa: E731
                     int(x['data'], 16)) if len(x['topics']) == 3 and x['data'] not in ('0x', '') else None
    T = sorted(rpc.logs(chain, birth, head, [rpc.TRANSFER], address=token, span=SPAN[chain], workers=5, slim=row, most=MOST))
    S = []
    if swaps and pool and len(pool) == 66:
        S = sorted(rpc.logs(chain, birth, head, [SWAP, pool], address=PM[chain], span=SPAN[chain], workers=5, most=MOST, slim=lambda x: (
            int(x['blockNumber'], 16), int(x['logIndex'], 16), same(x['transactionHash']), signed(x['data'][2:66]), signed(x['data'][66:130]), int(x['data'][130:194], 16))))
    bal, most = collections.Counter(), collections.Counter()
    for _, _, _, a, b, v in T:
        bal[a] -= v
        bal[b] += v
        most[b] = max(most[b], bal[b])
    whole = sum(v for a, v in bal.items() if v > 0 and a not in (ZERO, DEAD)) or 1
    every = [a for a, v in most.items() if v * 5000 >= whole and a not in (ZERO, DEAD)]      # who ever held 0.02% of it: the crowd below that moves nothing
    code = rpc.batch(chain, [('eth_getCode', [a, 'latest']) for a in every], size=60, workers=5, fast=True)
    again = [i for i, c in enumerate(code) if c is None]       # an address nobody answered for would vanish from the count: asked again, one node at a time
    for i, c in zip(again, rpc.batch(chain, [('eth_getCode', [every[i], 'latest']) for i in again], size=20, workers=2) if again else []):
        code[i] = c
    if any(c is None for c in code):
        raise RuntimeError('what some addresses are was not read')
    people = {a for a, c in zip(every, code) if c is not None and (c == '0x' or c.startswith('0xef0100'))} - {DEAD}
    return {'T': T, 'S': S, 'people': people, 'supply': whole, 'bal': bal, 'birth': birth, 'head': head, 'near': 300 * BPS[chain], 'pools': {PM[chain], pool or ''}}


def tail(n, mean):
    """chance of n or more when `mean` is what is expected (Poisson)"""
    if mean <= 0:
        return 0.0
    t = math.exp(-mean)
    left = 1 - t
    for k in range(1, n):
        t *= mean / k
        left -= t
    return max(0.0, left)


def trades(d):
    """{wallet: blocks where it bought or sold}, {wallet: block of its first one}. The other side is a contract. Left out: a contract that hands the token to many wallets at once (the
    rewards of the holders, a multisender), the deliveries of several wallets in one transaction, which only share the deliverer, and who only takes a commission of the buys of
    others ($PRISM: a wallet with a crumb of every buy made through one robot tied its customers to one another)."""
    P, pools, per, crowd, rows, most = d['people'], d.get('pools') or (), collections.defaultdict(dict), collections.defaultdict(set), [], collections.Counter()
    for _, _, h, x, y, v in d['T']:
        if (x in P) != (y in P):
            most[h] = max(most[h], v)
    for b, _, h, x, y, v in d['T']:
        if v * CRUMB < most[h]:
            continue
        if y in P and x not in P and x != ZERO:
            per[x].setdefault(h, set()).add(y)
            crowd[h].add(y)
            rows.append((b, h, x, y))
        elif x in P and y not in P and y not in (ZERO, DEAD):
            crowd[h].add(x)
            rows.append((b, h, y, x))
    hands_out = {c for c, t in per.items() if c not in pools and sum(len(v) >= FAN for v in t.values()) >= max(1, .2 * len(t))}
    ev, first = collections.defaultdict(set), {}
    for b, h, c, w in rows:
        first.setdefault(w, b)                         # bought for several at the launch, through a contract: each one is still a sniper
        if c in hands_out:
            continue
        if len(crowd[h]) < FAN:
            ev[w].add(b)
    return ev, first


def groups(d, times, paid=None, hubs=()):
    """Groups of wallets, as a bubble map ties them: they passed the token to one another, the same wallet gave them their first money (`paid` = {wallet: payer}), or they trade in the
    same block, `times` or more, and in a good part of what they do. A sender with more than SPRAY receivers is a prize or an airdrop, not a tie."""
    P, by = d['people'], collections.defaultdict(set)
    ev, start = trades(d)
    for w, bs in ev.items():
        for b in bs:
            by[b].add(w)
    pair = collections.Counter()
    for b, ws in by.items():
        if 2 <= len(ws) <= 60:
            ws = sorted(ws)
            for i, a in enumerate(ws):
                for c in ws[i + 1:]:
                    pair[a, c] += 1
    up, tie = {}, collections.defaultdict(set)

    def top(x):
        while up.get(x, x) != x:
            x = up[x]
        return x
    many = max(1, len(ev) * (len(ev) - 1) / 2)
    near = lambda xs, b: bisect.bisect_right(xs, b + d['near']) - bisect.bisect_left(xs, b - d['near'])      # noqa: E731
    own = {}
    for (a, b), n in pair.items():
        if n >= times and n >= .4 * min(len(ev[a]), len(ev[b])) and n >= .25 * max(len(ev[a]), len(ev[b])):      # for both of them: a robot that trades in every block meets everybody
            # by chance? In a busy minute everybody shares blocks: count how many shared blocks this pair would have anyway, trading at that rhythm
            other = own.setdefault(b, sorted(ev[b]))
            chance = BURST * sum(near(other, x) for x in ev[a]) / (2 * d['near'])
            if many * tail(n, chance) > .05:
                continue
            up[top(a)] = top(b)
            tie[a, b].add('together')
    # one transaction of the first minute that takes the token out of the pool for several wallets: one order, not several buyers ($PAWN: five wallets, 32%). A contract that already had it
    # and hands it out is a sale made before the launch, and those are its customers ($BRAIN: 21 wallets)
    launch, bought = collections.defaultdict(set), set()
    for b, _, h, x, y, _ in d['T']:
        if b - d['birth'] > d['near'] * SNIPE_S / 300:
            break
        if x in (d.get('pools') or ()):
            bought.add(h)
        if y in P and x not in P:
            launch[h].add(y)
    for h, ws in launch.items():
        if h in bought and FAN <= len(ws) <= SPRAY:
            a, *rest = sorted(ws)
            for c in rest:
                up[top(a)] = top(c)
                tie[a, c].add('together')
    sent, got = collections.defaultdict(set), collections.defaultdict(set)
    for _, _, _, x, y, v in d['T']:
        if x in P and y in P and x != y and v * 5000 > d['supply']:      # 0.02% of the supply or more: dust is not a tie
            sent[x].add(y)
            got[y].add(x)
    for x, ys in sent.items():
        if len(ys) <= SPRAY and x not in hubs:
            for y in ys:
                if len(got[y]) > SPRAY or y in hubs:      # a till: everybody pays into it
                    continue
                up[top(x)] = top(y)
                tie[x, y].add('token')
    by = collections.defaultdict(list)
    for w, f in (paid or {}).items():
        if f and w in P:
            by[f].append(w)
    for f, ws in by.items():
        ws += [f] if f in P and f not in ws else []
        for w in ws[1:]:
            up[top(ws[0])] = top(w)
            tie[ws[0], w].add('payer')
    g, how = collections.defaultdict(set), collections.defaultdict(set)
    for (a, b), k in tie.items():
        g[top(a)] |= {a, b}
        how[top(a)] |= k
    return [(v, sorted(how[r])) for r, v in g.items() if len(v) >= 2], start


def facts(d, W):
    """what a set of wallets did: the most it ever held, what it holds, when it came in."""
    now = most = 0
    first = last = None
    for b, _, _, x, y, v in d['T']:
        i, o = y in W and x not in W, x in W and y not in W
        if i:
            now += v
            first = first or b
        if o:
            now -= v
            last = b
        most = max(most, now)
    s = d['supply'] or 1
    return {'n': sum(d['bal'][a] * 10000 >= s for a in W) or len(W), 'now': round(100 * now / s, 2), 'peak': round(100 * most / s, 2), 'in': first and first - d['birth'], 'out': last}


def rise(d, token, quote_first=None):
    """the climb to the top: who put the money in. Returns {wallet: share of the money of the climb} and how many times the price went up."""
    S = d['S']
    if len(S) < 20:
        return {}, None
    who = collections.defaultdict(set)
    for _, _, h, x, y, _ in d['T']:
        if y in d['people'] and x not in d['people'] and x != ZERO:
            who[h].add(y)
    # which side is the token: the side whose amount matches the transfers of the same transaction
    amt = collections.defaultdict(set)
    for _, _, h, _, _, v in d['T']:
        amt[h].add(v)
    side = sum((abs(a) in amt[h]) - (abs(b) in amt[h]) for _, _, h, a, b, _ in S)
    tok0 = side > 0
    px = [((s / 2 ** 96) ** 2 if tok0 else 1 / ((s / 2 ** 96) ** 2)) if s else 0 for *_, s in S]
    med = [statistics.median(px[max(0, i - 1):i + 2]) for i in range(len(px))]
    hi = max(range(len(med)), key=med.__getitem__)
    lo = min(range(hi + 1), key=med.__getitem__)
    if hi - lo < 5 or not med[lo]:
        return {}, None
    money = collections.Counter()
    for _, _, h, a, b, _ in S[lo:hi + 1]:
        t, q = (a, b) if tok0 else (b, a)
        if t > 0 > q or t < 0 < q:                     # v4 speaks for the swapper: + = received. A buy gives the quote and gets the token
            if t > 0:
                for w in who.get(h) or ['?']:
                    money[w] += abs(q) / max(1, len(who.get(h) or [1]))
    s = sum(money.values()) or 1
    return {w: v / s for w, v in money.items()}, round(med[hi] / med[lo], 1)


def largest(d, n):
    """the wallets with most of it now, from 0.1% of the supply on"""
    return [a for a, v in d['bal'].most_common(300) if a in d['people'] and v * 1000 >= d['supply']][:n]


def judge(chain, d, token, dev=(), bad=(), paid=None, hubs=(), value=None):
    """{'items': [(kind, numbers)], …}: what the wallets inside the token did. What is too much is said by `level`. `value` = what the whole token is worth, in US$."""
    G, start = groups(d, TIMES[chain], paid, hubs)
    up, times = rise(d, token)
    P, out, dev = d['people'], [], {a for a in dev if a in d['people']}
    for g, how in G:
        f = {**facts(d, g), 'how': how, 'dev': bool(g & dev)}
        f['rise'] = round(100 * sum(up.get(w, 0) for w in g), 1)
        f['w'] = sorted(g)
        f['fed'] = max(collections.Counter(paid[a] for a in g if (paid or {}).get(a)).values(), default=0)
        if f['peak'] >= 2:
            out.append(('GROUP', f))
    for w in P:
        first = start.get(w, d['head'] + 1) - d['birth']
        if first <= SNIPE_S * BPS[chain] and w not in dev and not any(w in g for g, _ in G):
            f = facts(d, {w})
            if f['peak'] >= 2:
                out.append(('SNIPER', {**f, 'rise': round(100 * up.get(w, 0), 1), 'w': [w]}))
    if dev:
        f = facts(d, dev)
        out.append(('DEV_GROUP', {**f, 'rise': 0, 'w': sorted(dev)}))
    # who put the money of the climb, and is still in it. Whoever could not be told ('?') is nobody
    known = {w for g, _ in G for w in g} | dev
    for who, how in [(set(g), how) for g, how in G] + [(dev, None)] + [({w}, None) for w in up if w != '?' and w not in known]:
        share = round(100 * sum(up.get(w, 0) for w in who), 1)
        if share >= RISEN and times >= CLIMB:
            out.append(('RISE', {**facts(d, who), 'how': how, 'dev': bool(who & dev), 'rise': share, 'up': times, 'w': sorted(who)}))
    # one wallet that gave their first money to many of the largest holders: `of` = how many of those were read
    top = [a for a in largest(d, LOOK) if a in (paid or {})]
    fed = collections.Counter(paid[a] for a in top if paid[a]).most_common(1)
    if fed and fed[0][1] >= 3:
        who = {a for a, f in paid.items() if f == fed[0][0] and a in P}
        out.append(('PAYER', {**facts(d, who), 'n': fed[0][1], 'of': len(top), 'how': ['payer'], 'rise': 0, 'w': sorted(who)}))
    b = {a for a in P if a in bad}
    if b:
        out.append(('KNOWN', {**facts(d, b), 'rise': round(100 * sum(up.get(w, 0) for w in b), 1), 'w': sorted(b)}))
    one = max(up.items(), key=lambda x: x[1]) if up else None
    for _, f in out:
        f['w'] = sorted(f['w'], key=lambda a: (-d['bal'][a], a))      # the ones with most of it first
        f['top'] = round(100 * sum(d['bal'][a] for a in f['w'][:KEEP]) / (d['supply'] or 1), 4)
        worth(f, value)
    out.sort(key=lambda x: -x[1]['now'])
    return {'items': out, 'times': times, 'one': one and [one[0], round(100 * one[1], 1)], 'holders': sum(d['bal'][a] > 0 for a in P)}



# the ruler, in one place (28/12/2026, measured on the 73 tokens of that day's lists): % of the supply held NOW by one group, one sniper, or the creator with the wallets tied to him
REFUSE = {'GROUP': 20, 'DEV_GROUP': 20, 'SNIPER': 15}
SLICE, SLICE_USD = 15, 20_000                       # owner, 29/12/2026: a group or the dev is refused from here on when what it holds is worth more than this (US$)
OBS = {'GROUP': 10, 'DEV_GROUP': 10, 'SNIPER': 10}  # owner, 29/12/2026: from here on the token is under observation
ALERT = {'GROUP': 10, 'DEV_GROUP': 10, 'SNIPER': 5}
PAID = 5                                            # a group with three or more wallets paid by one is worth an alert from here (two of them are somebody with two wallets)
LOOK, WIDE, READ, HALF, SOME = 20, 60, 10, .5, 5    # one payer behind the LOOK largest holders: with READ of them read, this part of them refuses the token and this many are an alert. WIDE: how far its share is looked for
RISEN, CLIMB = 35, 2                                # one hand that put this % of the money of a climb of so many times (in the 74 tokens of 28/12/2026 only one creator got there)
SEEN, LEFT, BACK = 2, 10, .75                       # BACK: a refused token is read again when what they hold falls under this part of the limit
RULE = 3                                            # goes up when the way of counting changes: what was read the old way, a refusal too, is read again (28/12/2026: $INKAT)
KEEP = 100                                          # wallets of each item that are counted again at every turn: the ones with most of it
CODES = {'PAYER': 'ONE_PAYER_HOLDS_SUPPLY', 'GROUP': 'GROUP_HOLDS_SUPPLY', 'DEV_GROUP': 'DEV_HOLDS_SUPPLY', 'SNIPER': 'SNIPER_HOLDS_SUPPLY'}


def worth(f, value):
    """what this slice of the token is worth now, in US$ (an estimate: selling it all would give less)"""
    if value:
        f['usd'] = int(f['now'] * value / 100)
    return f


def limit(k, f):
    """the part of the supply that refuses the token"""
    return SLICE if k in ('GROUP', 'DEV_GROUP') and (f.get('usd') or 0) > SLICE_USD else REFUSE[k]


def fits(k, f, ruler):
    """does this item reach the limit of `ruler`?"""
    if k == 'PAYER':
        return f['of'] >= READ and f['n'] >= (HALF * f['of'] if ruler is REFUSE else SOME)
    if k == 'RISE':                                    # it raised the price and may bring it down: said, never a reason to refuse
        return ruler is ALERT and f['now'] >= SEEN
    return k in ruler and f['now'] >= (PAID if ruler is ALERT and f.get('fed', 0) >= 3 else limit(k, f) if ruler is REFUSE else ruler[k])


def level(j):
    """'refuse' (very ugly: out, and read again when they leave) · 'alert' · 'watch' (never public) · None; and the items that say why."""
    for name, ruler in (('refuse', REFUSE), ('alert', ALERT)):
        hit = [x for x in j['items'] if fits(*x, ruler)]
        if hit:
            return name, hit
    hit = [x for x in j['items'] if x[1]['now'] >= SEEN or x[0] == 'KNOWN']
    return ('watch', hit) if hit else (None, [])


def gone(j):
    """groups that held a lot and are out: the good side of the story ($QYRON on 26/12)."""
    return [x for x in j['items'] if x[0] in ('GROUP', 'SNIPER') and x[1]['peak'] >= LEFT and x[1]['now'] < 1]


# ---------------------------------------------------------------- who gave each wallet its first money
STATE = {'robinhood': [('https://rpc.nodeflare.app/robinhood/public', 90), ('https://robinhood.api.pocket.network', 48)], 'ink': [('https://ink-rpc.publicnode.com', 90), ('https://rpc-qnd.inkonchain.com', 20)],
         'base': [('https://base-rpc.publicnode.com', 90), ('https://base.api.pocket.network', 48)]}      # compared on 28/12/2026: the same answers up to 120 days back
SINCE = {'base': 30 * 43_200}                        # only wallets born up to 30 days before they first held the token are asked about: an older one was not made for it, and the nodes refuse many questions
ASK, GAP = {'base': 1}, {'base': .3}                 # requests at the same time, and seconds between them
SERVICE_TXS = 1000                                  # a payer with this many transactions is a service (bridge, exchange), not a tie
ENTRY = {'0x0000000071727de22e5e9d8baf0edac6f37da032', '0x5ff137d4b0fdcd49dca30c7cf57e578a026d2789', '0x4337084d9e255ff0702461cf8895ce9e3b5ff108',
         '0x433709009b8330fda32311df1c2afa402ed8d009'}      # deliverers of smart accounts: who signs there pays for nobody


_last = {}


def _old(chain, calls, k, end):
    """answers of old state, or None where the nodes did not give it in time"""
    urls = STATE[chain]
    for t in range(8):
        url, n = urls[0 if chain != 'base' and t < 3 else (k + t) % len(urls)]      # the first one answers in 0.3 s; the other refuses most questions (Pocket: 429, Ink: 20 a second)
        if chain in GAP:
            time.sleep(max(0, _last.get(url, 0) + GAP[chain] - time.time()))
            _last[url] = time.time()
        try:
            out = []
            for i in range(0, len(calls), n):
                part = [{'jsonrpc': '2.0', 'id': q, 'method': m, 'params': p} for q, (m, p) in enumerate(calls[i:i + n])]
                got = json.load(urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(part).encode(), headers=rpc.UA), timeout=20))
                by = {r.get('id'): r.get('result') for r in got}
                if any(by.get(q) is None for q in range(len(part))):
                    raise RuntimeError('hole')
                out += [by[q] for q in range(len(part))]
            return out
        except Exception:  # noqa: BLE001
            if time.time() + t > end:
                break
            time.sleep(.6 * (t + 1))
    return [None] * len(calls)


def payers(chain, wallets, head, end, first=None):
    """{wallet: the wallet that gave it its first money, 0 when that is a service, a bridge or cannot be told, or '' when it was there long before the token}. What was not read in time is
    not in the answer. `first` = {wallet: block of the first token}: where it can be told (SINCE), only the days before that are searched."""
    import concurrent.futures as cf
    if chain not in STATE:
        return {}
    old, back = {}, SINCE.get(chain)
    top = lambda a: (first or {}).get(a, head) if back else head      # noqa: E731
    W = {a: (max(0, top(a) - back) if back else 0, top(a)) for a in wallets}
    calls = [(m, [a, hex(b)]) for a, w in W.items() for b in w if b or back for m in ('eth_getTransactionCount', 'eth_getBalance')]
    res = [x for i in range(0, len(calls), 88) for x in _old(chain, calls[i:i + 88], i // 88, end)]
    for k, a in enumerate(list(W)):
        r = res[4 * k:4 * k + 4] if back else ['0x0', '0x0', *res[2 * k:2 * k + 2]]
        if None in r:
            W.pop(a)
        elif any(int(x, 16) for x in r[:2]) or not any(int(x, 16) for x in r[2:]):      # there long before, or without a cent of its own
            W.pop(a)
            old[a] = '' if any(int(x, 16) for x in r[:2]) else 0
    parts_of = 4 if chain in ASK else 12               # fewer rounds where many questions at once are answered
    while time.time() < end:
        act = [a for a, (lo, hi) in W.items() if hi - lo > 1]
        if not act:
            break
        cuts = {a: sorted({W[a][0] + (W[a][1] - W[a][0]) * i // parts_of for i in range(1, parts_of)} - set(W[a])) for a in act}
        calls = [(a, b, m) for a in act for b in cuts[a] for m in ('eth_getTransactionCount', 'eth_getBalance')]
        parts = [calls[i:i + 90] for i in range(0, len(calls), 90)]
        with cf.ThreadPoolExecutor(ASK.get(chain, 6)) as ex:
            res = [x for part in ex.map(lambda kp: _old(chain, [(m, [a, hex(b)]) for a, b, m in kp[1]], kp[0], end), enumerate(parts)) for x in part]
        seen = collections.defaultdict(dict)
        for (a, b, _), v in zip(calls, res):
            seen[a][b] = None if v is None or seen[a].get(b, 0) is None else bool(seen[a].get(b)) or int(v, 16) > 0
        for a in act:
            lo, hi = W[a]
            for b in cuts[a]:
                if seen[a].get(b) is None:
                    break
                if seen[a][b]:
                    hi = b
                    break
                lo = b
            W[a] = (lo, hi)
    born = {a: hi for a, (lo, hi) in W.items() if hi - lo == 1}
    blocks = sorted(set(born.values()))
    B = dict(zip(blocks, rpc.batch(chain, [('eth_getBlockByNumber', [hex(b), True]) for b in blocks], size=8, workers=4, fast=True)))
    got = {}
    for a, b in born.items():
        if not B.get(b):
            continue
        tx = B[b]['transactions']
        x = next((t for t in tx if (t.get('to') or '').lower() == a and int(t['value'], 16) > 0), None) or next((t for t in tx if a[2:] in t['input'].lower() and (t.get('to') or '').lower() not in ENTRY | {a}), None)
        got[a] = x['from'].lower() if x and x['from'].lower() != a else 0
    who = sorted({f for f in got.values() if f})
    n = dict(zip(who, rpc.batch(chain, [('eth_getTransactionCount', [f, 'latest']) for f in who], size=40, fast=True)))
    return {**old, **{a: f if f and n.get(f) and int(n[f], 16) < SERVICE_TXS else 0 for a, f in got.items() if not f or n.get(f)}}


# ---------------------------------------------------------------- the robots of the three networks (same shape as project_check.run)
EVERY_S, SWAPS_S = 60 * 60, 6 * 60 * 60              # a token is read whole every hour; who made it rise, every 6
FALL, GONE, STILL_S = .8, 1, 24 * 60 * 60           # leaving: under this part of what they had; out: under this % of the supply; no longer "leaving" when nothing went out for this long
TRIES = 3                                           # turns that try to read who paid the largest holders before a new token goes in without it
SHOWN = ('k', 'n', 'now', 'peak', 'how', 'dev', 'of', 'rise', 'up')


def verdict(j):
    """what is kept of a reading. The state branch is public: a common suspicion leaves no trace in it."""
    lv, why = level(j)
    if lv not in ('refuse', 'alert'):
        return {'lv': None}
    w, it = [], []
    for k, f in sorted(why, key=lambda x: (not fits(*x, REFUSE), x[0] == 'RISE'))[:3]:
        mine = f['w'][:KEEP]
        w += [a for a in mine if a not in w]
        x = {'k': k, 'n': f['n'], 'now': f['now'], 'peak': f['peak'], **({'how': f['how']} if f.get('how') else {}), **({'dev': 1} if f.get('dev') and k != 'DEV_GROUP' else {}),
             **({'of': f['of']} if k == 'PAYER' else {}), **({'fed': f['fed']} if f.get('fed', 0) >= 3 else {}), **({'usd': f['usd']} if f.get('usd') else {}), **({'rise': f['rise'], 'up': f['up']} if k == 'RISE' else {}), 'ix': [w.index(a) for a in mine]}
        if len(f['w']) > KEEP and f.get('top'):       # too many to keep: what the biggest ones have of it
            x['b'] = [f['now'], f['top']]
        it.append(x)
    return {'lv': lv, 'it': it, 'w': w}


def leaving(x):
    """they still hold some, and a good part of what they had when the alert came is gone. Only the balance is read: it says they are leaving, never that they sold"""
    return bool(x.get('was')) and GONE <= x['now'] <= FALL * x['was']


def public(hd):
    """what the site gets: {lv, at, ck, it}"""
    it = [{**{k: x[k] for k in SHOWN if k in x}, **({'was': x['was']} if leaving(x) else {})} for x in hd.get('it') or []]
    return {'lv': hd['lv'], 'at': hd['at'], 'ck': hd.get('ck') or hd['at'], 'it': it}


def codes(hd):
    """the reasons a refused token carries (the dev first)"""
    return sorted({CODES[x['k']] for x in hd['it'] if fits(x['k'], x, REFUSE)}) or [CODES.get(x['k'], CODES['GROUP']) for x in hd['it'][:1]] or [CODES['GROUP']]


def out(w):
    """refused by this rule, and they still hold it"""
    return (w.get('hd') or {}).get('lv') == 'refuse'


def heavy(w):
    """not refused, and one hand holds enough of it to keep the token under observation (top10.watched)"""
    hd = w.get('hd') or {}
    return hd.get('lv') == 'alert' and any(fits(x['k'], x, OBS) for x in hd.get('it') or [])


def suspect(w, now=None):
    """a new token is not shown before this reading, with who paid its largest holders (after three failures in a row it goes in without it). `sh`, `was`: it was on the list before"""
    if not (w.get('e') or {}).get('mint') or w.get('sh') or w.get('was'):
        return False
    hd = w.get('hd')
    return bool(hd.get('q')) and (hd.get('pt') or 0) < TRIES if hd else (w.get('hf') or 0) < TRIES


def recount(chain, token, hd):
    """what those same wallets hold now: one request"""
    pad = lambda a: '0x70a08231' + '0' * 24 + a[2:]      # noqa: E731
    got = rpc.multicall(chain, [(token, '0x18160ddd'), (token, pad(DEAD)), (token, pad(ZERO))] + [(token, pad(a)) for a in hd['w']])
    if any(x is None for x in got) or not int(got[0], 16):
        raise RuntimeError('balances not read')
    v = [int(x, 16) for x in got]
    s = max(1, v[0] - v[1] - v[2])
    for x in hd['it']:
        whole, kept = x.get('b') or (1, 1)             # a group too large to keep whole: it moved as much as its biggest wallets did
        x['now'] = round(100 * sum(v[3 + q] for q in x['ix']) / s * whole / kept, 2)
        if x['k'] == 'PAYER':                          # how many of the ones it fed are still large holders
            x['n'] = min(x['n'], sum(v[3 + q] * 1000 >= s for q in x['ix']))
    return hd


def follow(hd, had, now):
    """after a count: the most each one had since the alert (`was`) and the last time something went out. Who is out, or stopped leaving without being too much, is dropped."""
    keep = []
    for x, before in zip(hd['it'], had):
        x['was'] = max(x.get('was') or 0, before, x['now'])
        low = x.get('lo', before)
        if x['now'] < .98 * low:
            x['lo'], x['lt'] = x['now'], int(now)
        elif x['now'] > 1.1 * low:
            x['lo'] = x['now']
        if leaving(x) and now - x.get('lt', now) >= STILL_S:
            x['was'] = x['now']
            if not fits(x['k'], x, ALERT):
                continue
        if x['now'] >= GONE or x['k'] == 'PAYER' and x['n'] >= SOME:      # many wallets of one payer, with little in each
            keep.append(x)
    hd['it'] = keep


def carry(old, new, now, swaps=True):
    """A whole reading does not make the story start again: the same group keeps what it had when the alert came, and one that fell under the limit on its way out is still told.
    Without the swaps read this time, who made the price rise stays as it was."""
    for x in old.get('it') or []:
        mine = {old['w'][i] for i in x['ix']}
        W = new.setdefault('w', [])
        same = next((y for y in new.setdefault('it', []) if y['k'] == x['k'] and 2 * len(mine & {W[i] for i in y['ix']}) >= min(len(mine), len(y['ix']))), None)
        if same:
            same['was'] = max(x.get('was') or x['now'], same['now'])
            same.update({k: x[k] for k in ('lo', 'lt') if k in x})
        elif leaving(x) or x['k'] == 'RISE' and not swaps and fits('RISE', x, ALERT):
            W += [old['w'][i] for i in x['ix'] if old['w'][i] not in W]
            new['it'].append({**x, 'ix': [W.index(old['w'][i]) for i in x['ix']]})
            new['lv'] = new['lv'] or 'alert'
    if not new.get('it'):
        new.pop('it', None)
        new.pop('w', None)
    return new


def run(items, chain, now, pay=None, budget=60, log=print, clock=time.time, pay_s=60):
    """items = {token: (w, birth, dev wallets, pool, what the token is worth)}. Keeps in w['hd'] what was found. Returns {token: codes} for the ones to refuse now, and the set of the ones refused before whose
    wallets left (the filter reads them again from the start). `pay_s` = the time kept in every turn for who paid the largest holders, besides `budget`."""
    start, spent, bad, back, pay = clock(), 0, {}, set(), {} if pay is None else pay
    items = {t: (*v, None, None)[:5] for t, v in items.items()}
    hd_of = lambda t: items[t][0].get('hd') or {}      # noqa: E731
    old = lambda t: bool(hd_of(t)) and hd_of(t).get('r') != RULE      # noqa: E731
    left = set()
    for t, (w, *_) in items.items():                   # the ones with somebody big inside: a look at every turn
        hd = hd_of(t)
        if hd.get('lv') and not old(t) and clock() < start + budget:
            had = [x['now'] for x in hd['it']]
            try:
                recount(chain, t, hd)
            except Exception as e:  # noqa: BLE001
                log('  hands: not counted again', t, str(e)[:80])
                continue
            hd['ck'] = int(now)
            for x in hd['it']:
                worth(x, items[t][4])
            if hd['lv'] == 'refuse':                   # they left: the whole token is read again, and only without anybody else in their place it goes back
                near = lambda x: x['n'] >= BACK * HALF * x['of'] if x['k'] == 'PAYER' else x['k'] in REFUSE and x['now'] >= BACK * limit(x['k'], x)      # noqa: E731
                if not any(map(near, hd['it'])):
                    left.add(t)
            follow(hd, had, now)
            if hd['lv'] == 'alert' and any(fits(x['k'], x, REFUSE) for x in hd['it']):
                hd['lv'] = 'refuse'
                bad[t] = codes(hd)
            elif not hd['it'] and t not in left:
                hd.update(lv=None)
                hd.pop('it'), hd.pop('w', None)
    held = lambda t: ((items[t][0].get('e') or {}).get('deep') or {}).get('holdPct') or 0      # noqa: E731   the dev with most of it goes first
    whole = lambda t: old(t) or t in left or not out(items[t][0]) and now - hd_of(t).get('at', 0) >= max(EVERY_S, 60 * hd_of(t).get('s', 0))      # noqa: E731   one that takes long is read less often
    want = lambda t: chain in STATE and not out(items[t][0]) and bool(hd_of(t).get('q')) and hd_of(t).get('pt', 0) < TRIES      # noqa: E731   who paid its largest holders is still to be read
    first = lambda t: (not (out(items[t][0]) and (old(t) or t in left)), not suspect(items[t][0]), not want(t), hd_of(t).get('at', 0), -held(t))      # noqa: E731
    for t in sorted((t for t in items if (whole(t) or want(t)) and now >= (items[t][0].get('hx') or now - STILL_S) + STILL_S), key=first):
        slow = 15 if chain in SINCE else 8
        if clock() - spent >= start + budget or not whole(t) and spent + slow > pay_s:
            continue
        w, birth, dev, pool, value = items[t]
        t0, had, was, waited = clock(), hd_of(t), codes(w['hd']) if out(w) else None, spent
        swaps = bool(pool) and len(pool) == 66 and now - had.get('rt', 0) >= SWAPS_S and had.get('s', 0) < 60
        try:
            d = read(chain, t, birth, pool, swaps=swaps)
            for n in (LOOK, WIDE):
                some = largest(d, n)
                miss = [a for a in some if a not in pay]
                if miss and chain in STATE and spent + slow <= pay_s:
                    t1, start_of = clock(), {}
                    for b, _, _, _, y, _ in d['T'] if chain in SINCE else ():
                        start_of.setdefault(y, b)
                    for i in range(0, len(miss), 10 if chain in SINCE else LOOK):
                        if spent + clock() - t1 + slow <= pay_s:
                            pay.update(payers(chain, miss[i:i + (10 if chain in SINCE else LOOK)], d['head'], time.time() + pay_s - spent - (clock() - t1), start_of))
                    spent += clock() - t1
                paid = {a: pay[a] for a in some if a in pay}
                if n == LOOK and max(collections.Counter(f for f in paid.values() if f).values(), default=0) < 3:
                    break
            if spent > waited:
                said = [pay.get(a) for a in some]
                log('  hands: payers of', t, f'{len(some)} largest holders, {round(spent - waited)} s:', sum(bool(f) for f in said), 'told,', said.count(''), 'older than the token,',
                    sum(f == 0 and f != '' for f in said), 'service or nobody,', said.count(None), 'not read')
            hd = verdict(judge(chain, d, t, dev, paid=paid, value=value))
            if had.get('r') == RULE:
                hd = carry(had, hd, now, swaps)
            miss = sum(a not in pay for a in some) if chain in STATE else 0
            hd.update({'at': int(now), 'r': RULE, **({'q': miss} if miss else {}), **({'rt': int(now)} if swaps else {'rt': had['rt']} if had.get('rt') else {})})
            if miss and (had.get('pt') or spent > waited):
                hd['pt'] = (had.get('pt') or 0) + (spent > waited)
            if clock() - t0 - (spent - waited) >= 60:
                hd['s'] = round(clock() - t0 - (spent - waited))
            w['hd'] = hd
            w.pop('hf', None)
        except rpc.TooMany as e:                       # the same answer at every turn: asked again a day later, and it holds nobody at the door
            w['hf'], w['hx'] = TRIES, int(now)
            log('  hands: not read', t, str(e))
            continue
        except Exception as e:  # noqa: BLE001   not read: the last reading stays
            w['hf'] = (w.get('hf') or 0) + 1
            log('  hands: not read', t, type(e).__name__, str(e)[:80])
            continue
        if out(w):
            if codes(w['hd']) != was:
                bad[t] = codes(w['hd'])
        elif was:                                      # they left, or it was refused by the old way of counting: the filter reads it again
            back.add(t)
            w['hl'] = int(t in left)                   # which of the two: who only was miscounted is forgotten (behind.py)
    return bad, back


if __name__ == '__main__':
    c = sys.argv[1]
    for t in sys.argv[2:]:
        t, _, b = t.partition('@')
        t0 = time.time()
        d = read(c, t, int(b))
        print(t, len(d['T']), json.dumps(judge(c, d, t))[:1500], f'{time.time() - t0:.0f}s')
