"""Whose hands is the token in? Groups that move together, snipers still inside, supply kept in side wallets, and who paid for the rise.
    python3 scripts/radar/hands.py robinhood 0xTOKEN [0xTOKEN …]      (prints one line per token)
28/12/2026, the owner: a bad wallet does not bring a token down, it raises a suspicion. A strong one (a group getting in together, a sniper still holding, a lot of supply in side
wallets, many wallets paid by one) is an alert; a very ugly one on the first reading refuses the token, and when those wallets leave the token is read again.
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
SPAN = {'robinhood': 5_000_000, 'base': 45_000, 'ink': 9_000}
TIMES = {'robinhood': 2, 'base': 2, 'ink': 3}     # shared blocks that make a pair (an Ink block lasts a whole second)
SNIPE_S, SPRAY = 60, 25
FAN = 3                                           # a transaction that moves the token of this many wallets is a delivery, not a trade of each
CRUMB = 20                                        # who gets less than one part in this many of what another one got in the same transaction takes a commission
BURST = 3                                         # trades come in bursts: a block is this many times likelier to be shared than if they were spread evenly
signed = lambda x: (lambda v: v - (1 << 256) if v >> 255 else v)(int(x, 16))      # noqa: E731


def read(chain, token, birth, pool=None, head=None):
    head = head or rpc.head(chain) - 5
    T = [x for x in rpc.logs(chain, birth, head, [rpc.TRANSFER], address=token, span=SPAN[chain], workers=5) if len(x['topics']) == 3 and x['data'] not in ('0x', '')]
    T = sorted(((int(x['blockNumber'], 16), int(x['logIndex'], 16), x['transactionHash'], rpc.unpad(x['topics'][1]), rpc.unpad(x['topics'][2]), int(x['data'], 16)) for x in T))
    S = []
    if pool and len(pool) == 66:
        S = rpc.logs(chain, birth, head, [SWAP, pool], address=PM[chain], span=SPAN[chain], workers=5)
        S = sorted((int(x['blockNumber'], 16), int(x['logIndex'], 16), x['transactionHash'], signed(x['data'][2:66]), signed(x['data'][66:130]), int(x['data'][130:194], 16)) for x in S)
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


def judge(chain, d, token, dev=(), bad=(), paid=None, hubs=()):
    """{'level': None | 'watch' | 'alert' | 'refuse', 'why': [(code, numbers)], …}. The numbers of the ruler are here, in one place."""
    G, start = groups(d, TIMES[chain], paid, hubs)
    up, times = rise(d, token)
    P, out, dev = d['people'], [], {a for a in dev if a in d['people']}
    for g, how in G:
        f = {**facts(d, g), 'how': how, 'dev': bool(g & dev)}
        f['rise'] = round(100 * sum(up.get(w, 0) for w in g), 1)
        f['w'] = sorted(g)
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
    b = {a for a in P if a in bad}
    if b:
        out.append(('KNOWN', {**facts(d, b), 'rise': round(100 * sum(up.get(w, 0) for w in b), 1), 'w': sorted(b)}))
    one = max(up.items(), key=lambda x: x[1]) if up else None
    for _, f in out:
        f['w'] = sorted(f['w'], key=lambda a: (-d['bal'][a], a))      # the ones with most of it first
        f['top'] = round(100 * sum(d['bal'][a] for a in f['w'][:KEEP]) / (d['supply'] or 1), 4)
    out.sort(key=lambda x: -x[1]['now'])
    return {'items': out, 'times': times, 'one': one and [one[0], round(100 * one[1], 1)], 'holders': sum(d['bal'][a] > 0 for a in P)}



# the ruler, in one place (28/12/2026, measured on the 73 tokens of that day's lists): % of the supply held NOW by one group, one sniper, or the creator with the wallets tied to him
REFUSE = {'GROUP': 20, 'DEV_GROUP': 20, 'SNIPER': 15}
ALERT = {'GROUP': 10, 'DEV_GROUP': 10, 'SNIPER': 5}
PAID = 5                                            # a group paid by one same wallet is worth an alert from here
SEEN, LEFT, BACK = 2, 10, .75                       # BACK: a refused token is read again when what they hold falls under this part of the limit
RULE = 2                                            # goes up when the way of counting changes: what was read the old way, a refusal too, is read again (28/12/2026: $INKAT)
KEEP = 100                                          # wallets of each item that are counted again at every turn: the ones with most of it
CODES = {'GROUP': 'GROUP_HOLDS_SUPPLY', 'DEV_GROUP': 'DEV_HOLDS_SUPPLY', 'SNIPER': 'SNIPER_HOLDS_SUPPLY'}


def level(j):
    """'refuse' (very ugly: out, and read again when they leave) · 'alert' · 'watch' (never public) · None; and the items that say why."""
    for name, ruler in (('refuse', REFUSE), ('alert', ALERT)):
        hit = [x for x in j['items'] if x[0] in ruler and x[1]['now'] >= (PAID if ruler is ALERT and 'payer' in x[1].get('how', []) else ruler[x[0]])]
        if hit:
            return name, hit
    hit = [x for x in j['items'] if x[1]['now'] >= SEEN or x[0] == 'KNOWN']
    return ('watch', hit) if hit else (None, [])


def gone(j):
    """groups that held a lot and are out: the good side of the story ($QYRON on 26/12)."""
    return [x for x in j['items'] if x[0] in ('GROUP', 'SNIPER') and x[1]['peak'] >= LEFT and x[1]['now'] < 1]


# ---------------------------------------------------------------- who gave each wallet its first money
STATE = {'robinhood': [('https://rpc.nodeflare.app/robinhood/public', 90), ('https://robinhood.api.pocket.network', 48)], 'ink': [('https://rpc-qnd.inkonchain.com', 90), ('https://ink-rpc.publicnode.com', 90)]}
SERVICE_TXS = 1000                                  # a payer with this many transactions is a service (bridge, exchange), not a tie


def _old(chain, calls, k, end):
    """answers of old state, or None where the nodes did not give it in time"""
    urls = STATE[chain]
    for t in range(8):
        url, n = urls[(k + t) % len(urls)]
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


def payers(chain, wallets, head, end):
    """{wallet: the wallet that gave it its first money, or 0 when that is a service, a bridge or cannot be told}. Only what was read in time."""
    import concurrent.futures as cf
    if chain not in STATE:
        return {}
    W = {a: (0, head) for a in wallets}
    while time.time() < end:
        act = [a for a, (lo, hi) in W.items() if hi - lo > 1]
        if not act:
            break
        cuts = {a: sorted({W[a][0] + (W[a][1] - W[a][0]) * i // 4 for i in (1, 2, 3)} - set(W[a])) for a in act}
        calls = [(a, b, m) for a in act for b in cuts[a] for m in ('eth_getTransactionCount', 'eth_getBalance')]
        parts = [calls[i:i + 90] for i in range(0, len(calls), 90)]
        with cf.ThreadPoolExecutor(6) as ex:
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
        x = next((t for t in tx if (t.get('to') or '').lower() == a and int(t['value'], 16) > 0), None) or next((t for t in tx if a[2:] in t['input'].lower() and (t.get('to') or '').lower() != a), None)
        got[a] = x['from'].lower() if x else 0
    who = sorted({f for f in got.values() if f})
    n = dict(zip(who, rpc.batch(chain, [('eth_getTransactionCount', [f, 'latest']) for f in who], size=40, fast=True)))
    return {a: f if f and n.get(f) and int(n[f], 16) < SERVICE_TXS else 0 for a, f in got.items() if not f or n.get(f)}


# ---------------------------------------------------------------- the robots of the three networks (same shape as project_check.run)
EVERY_S, NEW_S, MAX_PAY = 60 * 60, 30 * 60, 20
short = lambda k, f: {'k': k, 'n': f['n'], 'now': f['now'], 'peak': f['peak'], **({'how': f['how']} if f.get('how') else {}), **({'dev': 1} if f.get('dev') and k == 'GROUP' else {})}      # noqa: E731


def verdict(j):
    """what is kept of a reading. The state branch is public: a common suspicion leaves no trace in it."""
    lv, why = level(j)
    if lv not in ('refuse', 'alert'):
        return {'lv': None}
    w = list(dict.fromkeys(a for _, f in why[:3] for a in f['w'][:KEEP]))
    part = {str(i): [f['now'], f['top']] for i, (_, f) in enumerate(why[:3]) if len(f['w']) > KEEP and f.get('top')}      # too many to keep: what the biggest ones have of it
    return {'lv': lv, 'it': [short(k, f) for k, f in why[:3]], 'w': w, 'i': [[w.index(a) for a in f['w'][:KEEP]] for _, f in why[:3]], **({'b': part} if part else {})}


def codes(hd):
    return sorted({CODES[x['k']] for x in hd['it'] if x['now'] >= REFUSE[x['k']]}) or [CODES[hd['it'][0]['k']]]      # the dev first


def out(w):
    """refused by this rule, and they still hold it"""
    return (w.get('hd') or {}).get('lv') == 'refuse'


def suspect(w, now=None):
    """a token that enters is not shown before this reading (three failures in a row and it goes in without it)"""
    return bool((w.get('e') or {}).get('mint')) and not w.get('hd') and (w.get('hf') or 0) < 3 and not (w.get('in') and (now or time.time()) - w['in'] > NEW_S)


def recount(chain, token, hd):
    """what those same wallets hold now: one request"""
    pad = lambda a: '0x70a08231' + '0' * 24 + a[2:]      # noqa: E731
    got = rpc.multicall(chain, [(token, '0x18160ddd'), (token, pad(DEAD)), (token, pad(ZERO))] + [(token, pad(a)) for a in hd['w']])
    if any(x is None for x in got) or not int(got[0], 16):
        raise RuntimeError('balances not read')
    v = [int(x, 16) for x in got]
    s = max(1, v[0] - v[1] - v[2])
    for k, (x, ix) in enumerate(zip(hd['it'], hd['i'])):
        whole, kept = (hd.get('b') or {}).get(str(k)) or (1, 1)      # a group too large to keep whole: it moved as much as its biggest wallets did
        x['now'] = round(100 * sum(v[3 + q] for q in ix) / s * whole / kept, 2)
    return hd


def run(items, chain, now, pay=None, budget=60, log=print, clock=time.time):
    """items = {token: (w, birth, dev wallets)}. Keeps in w['hd'] what was found. Returns {token: codes} for the ones to refuse now, and the set of the ones refused before whose
    wallets left (to be read again from the start)."""
    end, bad, back, pay = clock() + budget, {}, set(), {} if pay is None else pay
    old = lambda w: bool(w.get('hd')) and w['hd'].get('r') != RULE      # noqa: E731
    for t, (w, _, _) in items.items():                 # the ones with somebody big inside: a look at every turn
        hd = w.get('hd') or {}
        if hd.get('lv') and not old(w) and clock() < end:
            try:
                recount(chain, t, hd)
            except Exception as e:  # noqa: BLE001
                log('  hands: not counted again', t, str(e)[:80])
                continue
            hd['ck'] = int(now)
            if hd['lv'] == 'refuse' and not any(x['now'] >= BACK * REFUSE[x['k']] for x in hd['it']):
                back.add(t)
                w.pop('hd')
            elif hd['lv'] == 'alert' and any(x['now'] >= REFUSE[x['k']] for x in hd['it']):
                hd['lv'] = 'refuse'
                bad[t] = codes(hd)
    due = [t for t, (w, _, _) in items.items() if old(w) or t not in back and not out(w) and now - (w.get('hd') or {}).get('at', 0) >= max(EVERY_S, 60 * (w.get('hd') or {}).get('s', 0))]      # one that takes long is read less often
    held = lambda w: ((w.get('e') or {}).get('deep') or {}).get('holdPct') or 0      # noqa: E731   the dev with most of it goes first
    for t in sorted(due, key=lambda t: (not (old(items[t][0]) and out(items[t][0])), (items[t][0].get('hd') or {}).get('at', 0), -held(items[t][0]))):
        if clock() >= end:
            break
        w, birth, dev = items[t]
        t0, was = clock(), codes(w['hd']) if out(w) else None
        try:
            d = read(chain, t, birth)
            big = [a for a, v in d['bal'].most_common(60) if a in d['people'] and v * 200 >= d['supply']][:MAX_PAY]
            left = [a for a in big if a not in pay] if chain in STATE else []
            w['hd'] = {**verdict(judge(chain, d, t, dev, paid={a: pay.get(a) for a in big})), 'at': int(now), 'r': RULE, **({'q': left} if left else {})}
            if clock() - t0 >= 60:
                w['hd']['s'] = round(clock() - t0)
            w.pop('hf', None)
        except Exception as e:  # noqa: BLE001   not read: the last reading stays
            w['hf'] = (w.get('hf') or 0) + 1
            log('  hands: not read', t, type(e).__name__, str(e)[:80])
            continue
        if out(w):
            if codes(w['hd']) != was:
                bad[t] = codes(w['hd'])
        elif was:                                      # refused by the old way of counting, and not by this one: the filter reads it again
            back.add(t)
    # who paid each big holder is slow to read: it takes the time that is left, a few wallets at every turn (`q` = still to read). One that ties two of them has the token judged again
    ask = [t for t, (w, _, _) in items.items() if (w.get('hd') or {}).get('q') and not out(w)]
    while ask and clock() < end - 8:
        some, ask = ask[:4], ask[4:]
        try:
            pay.update(payers(chain, sorted({a for t in some for a in items[t][0]['hd']['q'] if a not in pay}), rpc.head(chain) - 50, end))
        except Exception as e:  # noqa: BLE001
            log('  hands: payers not read', type(e).__name__, str(e)[:80])
            break
        for t in some:
            hd = items[t][0]['hd']
            new = {pay[a] for a in hd['q'] if pay.get(a)}
            hd['q'] = [a for a in hd['q'] if a not in pay]
            if new:
                hd['at'] = 0
            if not hd['q']:
                hd.pop('q')
    return bad, back


if __name__ == '__main__':
    c = sys.argv[1]
    for t in sys.argv[2:]:
        t, _, b = t.partition('@')
        t0 = time.time()
        d = read(c, t, int(b))
        print(t, len(d['T']), json.dumps(judge(c, d, t))[:1500], f'{time.time() - t0:.0f}s')
