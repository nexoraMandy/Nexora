# Every number of the film, read again: python3 data.py → data/film.json. DEX Screener and GeckoTerminal for the price, the blockchain of Base for the rest (public nodes, reading only).
# floor = ETH in the reserve / tokens in circulation, read from the contract every half an hour since it exists. Who sent what: every transfer of the token since the launch.
import json, os, time, urllib.request, datetime, collections
H = os.path.dirname(os.path.abspath(__file__)); RP = ['https://base-rpc.publicnode.com', 'https://mainnet.base.org']
T = '0xa27fcf47e2fbf82c342f10ce57de7dee3c6bcccc'; R = '0x6a2d2c538c01415d5785cf29a22314ddb59033c9'; POOL = '0x023527e5abe959be78b9c55e37bdc55208bdc5b8e98d1289f90c431547778a7d'; DEV = '0ebf183eb80944d32ff034e3a74856473050c2a7'
PM = '498581ff718922c3f8e6a244956af099b2652b2b'; B0, T0 = 75183685, 1798227112; BURN = {'0' * 40, '0' * 36 + 'dead'}; UA = {'content-type': 'application/json', 'user-agent': 'nexora-research/0.1'}
def get(u, body=None):
    for t in range(7):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u if isinstance(u, str) else u[t // 3 % 2], body and json.dumps(body).encode(), UA), timeout=30))
        except Exception as e: err = e; time.sleep(1.3 * (t + 1))
    raise err
def call(L, k=20):
    out = []
    for i in range(0, len(L), k):
        for t in range(6):
            r = get(RP if t < 3 else RP[::-1], [{'jsonrpc': '2.0', 'id': j, 'method': m, 'params': p} for j, (m, p) in enumerate(L[i:i + k])]); r = sorted(r if isinstance(r, list) else [r], key=lambda x: x.get('id') or 0)
            if len(r) == len(L[i:i + k]) and all('result' in x for x in r): break
            time.sleep(1.5 * (t + 1))
        else: raise SystemExit(json.dumps(r)[:400])
        out += [x['result'] for x in r]
    return out
W = lambda x: [int(x[2 + 64 * i:66 + 64 * i], 16) for i in range((len(x) - 2) // 64)]; when = lambda b: T0 + (b - B0) * .2; iso = lambda t: datetime.datetime.fromtimestamp(t, datetime.UTC).strftime('%d %b %H:%M')
head = int(call([('eth_blockNumber', [])])[0], 16); hb = call([('eth_getBlockByNumber', [hex(head), False])])[0]; assert abs(int(hb['timestamp'], 16) - when(head)) < 3; now = int(hb['timestamp'], 16)
# ── the floor
BL = [b for b in range(B0 + 9050, head, 9000)] + [head]; F = [(round(when(b)), *[x / 1e18 for x in W(l)[:5]]) for b, l in zip(BL, call([('eth_call', [{'to': R, 'data': '0xf826c035' + '0' * 63 + '1'}, hex(b)]) for b in BL])) if len(l) > 66]
fl = [(t, r / c * 1e6) for t, r, c, *_ in F]; down = sum(y[1] < x[1] * (1 - 1e-12) for x, y in zip(fl, fl[1:]))
# ── what the stakers were paid, for each million staked, every eight hours
E1 = now // 28800 - 1; E0 = T0 // 28800; acc = [W(x)[0] for x in call([('eth_call', [{'to': R, 'data': '0xae79e69d' + hex(e)[2:].rjust(64, '0')}, 'latest']) for e in range(E0 - 1, E1 + 1)])]
while acc[-1] == 0 and E1 > E0: acc.pop(); E1 -= 1   # an epoch that ended but that nobody has touched yet: the contract has not written it down
for i in range(1, len(acc)): acc[i] = max(acc[i], acc[i - 1])
paid = [[(e + 1) * 28800, (acc[i + 1] - acc[i]) / 1e21] for i, e in enumerate(range(E0, E1 + 1))]
# ── every transfer
TR = '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'; L = []
for r in call([('eth_getLogs', [{'address': T, 'topics': [TR], 'fromBlock': hex(a), 'toBlock': hex(min(head, a + 19999))}]) for a in range(B0, head + 1, 20000)], 4): L += r
L = [(int(l['blockNumber'], 16), l['transactionHash'], l['topics'][1][26:], l['topics'][2][26:], int(l['data'], 16) / 1e18) for l in L]; bal = collections.Counter()
for b, h, f, t, v in L: bal[f] -= v; bal[t] += v
group = [DEV]; moves = []; got = bought = burned = 0
for b, h, f, t, v in L:
    if f in group:
        if t in BURN: burned += v; k = 'burn'
        elif t in group: k = 'inside'
        else:
            code, nonce = call([('eth_getCode', [t and '0x' + t, 'latest']), ('eth_getTransactionCount', ['0x' + t, hex(b)])]); k = 'wallet' if len(code) <= 2 or code.startswith('0xef0100') else 'CONTRACT'
            if k == 'wallet': group.append(t)
        moves.append([round(when(b)), k, f, t, v / 1e7, h])
    elif t in group: 
        if b == B0: got = v
        else: bought += v
sold = [m for m in moves if m[1] == 'CONTRACT']
d = get(f'https://api.dexscreener.com/tokens/v1/base/{T}'); d = max(d, key=lambda p: p['liquidity']['usd']); eth = float(d['priceUsd']) / float(d['priceNative']); price = float(d['priceNative']) * 1e6
C = json.load(open(H + '/../top-gainers-video/data/film.json')); S = next(t for t in C['tokens'] if t['sym'] == '$STAFFA')
g = get(f'https://api.geckoterminal.com/api/v2/networks/base/pools/{POOL}/ohlcv/hour?aggregate=1&limit=200&currency=usd')['data']['attributes']['ohlcv_list']; SUP = float(d['fdv']) / float(d['priceUsd']); assert 9.3e8 < SUP < 9.5e8   # the value the site shows counts the supply without what was burned
hours = sorted([[int(q[0]), q[4] * SUP, q[2] * SUP, q[3] * SUP] for q in g])
hol = {a: v for a, v in bal.items() if v > 1}
out = dict(at=now, block=head, eth=eth, price=price, fdv=float(d['fdv']), vol=d['volume']['h24'], liq=d['liquidity']['usd'], buys=d['txns']['h24']['buys'], sells=d['txns']['h24']['sells'], launch=T0, found=S['found'], atFound=S['atFound'], peakAt=S['peakAt'], atPeak=S['atPeak'], peak=S['peak'],
    reserve=F[-1][1], circ=F[-1][2], staked=F[-1][4] + F[-1][5], floor=fl[-1][1], ratio=price / fl[-1][1], floors=[[t, v] for t, v in fl], down=down, paid=paid, hours=hours,
    holders=len(hol), burnedAll=sum(v for b, h, f, t, v in L if t in BURN) / 1e7, pool=bal[PM] / 1e7, vault=bal[R[2:]] / 1e7, dev=dict(got=got / 1e7, bought=bought / 1e7, burned=burned / 1e7, now=bal[DEV] / 1e7, moved=sum(m[4] for m in moves if m[1] == 'wallet' and m[2] == DEV), group=[[a, bal[a] / 1e7] for a in group], held=sum(bal[a] for a in group) / 1e7, moves=moves, sold=len(sold)),
    top=sorted([round(v / 1e7, 4) for a, v in hol.items() if a not in BURN and a not in (PM, R[2:]) and a not in group], reverse=True))
json.dump(out, open(H + '/data/film.json', 'w'))
print('at', iso(now), 'eth %.0f price %.4f fdv %.0f' % (eth, price, out['fdv'])); print('floor %.6f = 1/%.1f of the price, %d readings, down %d times, first %s' % (out['floor'], out['ratio'], len(fl), down, iso(fl[0][0]))); print('reserve %.4f staked %.2fM' % (out['reserve'], out['staked'] / 1e6))
print('paid', [(iso(a), round(v, 5)) for a, v in paid]); print('holders', out['holders'], 'burned %.2f pool %.2f vault %.2f' % (out['burnedAll'], out['pool'], out['vault'])); print({k: v for k, v in out['dev'].items() if k != 'moves'}); [print('  ', iso(m[0]), m[1], m[2][:6], '→', m[3][:6], round(m[4], 4)) for m in moves]; print('SOLD?', sold)
print('hours', len(hours), 'found +', round((S['found'] - T0) / 60), 'min')
