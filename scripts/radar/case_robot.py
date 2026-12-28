#!/usr/bin/env python3
"""The reading that closes case 010, The Fastest Hand (28/12/2026, the owner: "Faz um vídeo fechando o caso 10"). The file had two days of the robot;
this reads its WHOLE LIFE, from the block it was created in. On-chain facts and the public quote only: an address is not a person.

   python3 scripts/radar/case_robot.py → data/research/robot-close-2026-12-28.json     (about 4 minutes; the page and the film take their numbers from it)

What is counted, and how:
  buy, sale   the robot's own transfers of a token launched on Pons (factory event). It buys once and sells once in each token.
  late        blocks between the launch and its buy (a block is a tenth of a second); every time in seconds comes from the clock of the blocks.
  paid, back  what the ETH of the contract did in the block of the trade (balance one block before, and at it): the fees are inside. A block with a
              buy AND a sale has one balance change for the two: the sale is read in the pool event and the buy is the rest.
  in, small   ETH that came into the contract outside a trade (the money its owner put in), and the small amounts it pays out all the time.
  tries       how many of its wallets sent the same buy in the block where one of them got it.
  after       buys of other people in the pool while it held the token.
  market      DEX Screener at the time of the reading: how many of its tokens still trade."""
import collections, concurrent.futures as cf, json, statistics as S, sys, time, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import dev_map, rpc, token_gate as tg
from case_more import STATE, V4_SWAP, _all, _signed
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / 'data/research/robot-close-2026-12-28.json'; C = 'robinhood'
W, BORN, BORN_TX = '0xd79f7ca93c152381dcfe57edad98e4edf7ab4eda', 138505758, '0xcb0784bfc9c36c6635be9de27e718e5ef47ab11b9f6204b249cde7cc9263a612'
OWN = '0xe3dc40f3951b4a4079ec689e6e59e57be2707fd6'                # $NEXORA: it bought that one too
B = lambda l: int(l['blockNumber'], 16)                          # noqa: E731
u = rpc.unpad


def balances(blocks):
    """The ETH of the robot at every block, from one node that keeps old state, checked against the other one on a sample."""
    def ask(url, part):
        body = json.dumps([{'jsonrpc': '2.0', 'id': i, 'method': 'eth_getBalance', 'params': [W, hex(b)]} for i, b in enumerate(part)]).encode()
        for i in range(8):
            try:
                r = json.load(urllib.request.urlopen(urllib.request.Request(url, data=body, headers=rpc.UA), timeout=20))
                g = {part[x['id']]: int(x['result'], 16) for x in r if x.get('result')}
                if len(g) == len(part):
                    return g
            except Exception:  # noqa: BLE001
                pass
            time.sleep(.6 * (i + 1))
        raise SystemExit(f'{url} did not give the balances: run again')
    got = {}
    for i in range(0, len(blocks), 100):
        got.update(ask(STATE[1], blocks[i:i + 100]))
    some = blocks[::max(1, len(blocks) // 100)][:100]
    other = {**ask(STATE[0], some[:50]), **ask(STATE[0], some[50:])}
    assert all(other[b] == got[b] for b in some), 'the two nodes disagree'
    return got


def main():
    head = rpc.head(C) - 20
    with cf.ThreadPoolExecutor(3) as ex:
        a = ex.submit(rpc.logs, C, BORN, head, [rpc.TRANSFER, None, rpc.pad(W)], None, 30_000, 2)
        b = ex.submit(rpc.logs, C, BORN, head, [rpc.TRANSFER, rpc.pad(W)], None, 30_000, 2)
        p = ex.submit(rpc.logs, C, BORN, head, [dev_map.PONS_CREATED], dev_map.PONS_FACTORY, 200_000, 1)
        inn, out, made = a.result(), b.result(), p.result()
    L = {u(l['topics'][1]): l for l in made}
    I = {l['address'].lower(): l for l in inn if l['address'].lower() in L}; O = {l['address'].lower(): l for l in out}
    assert len(I) == sum(l['address'].lower() in L for l in inn) and len(O) == len(out) and set(O) <= set(I), 'a token bought or sold twice: read it by hand'
    held = sorted(set(I) - set(O))
    hs = [l['transactionHash'] for t in I for l in (I[t], O.get(t)) if l]
    rc, tx = _all(C, hs, lambda h: ('eth_getTransactionReceipt', [h]), fast=True), _all(C, hs, lambda h: ('eth_getTransactionByHash', [h]), fast=True)
    need = {BORN, head} | {B(L[t]) for t in I} | {B(l) for l in [*I.values(), *O.values()]}
    tm = {b: int(v['timestamp'], 16) for b, v in _all(C, sorted(need), lambda b: ('eth_getBlockByNumber', [hex(b), False]), fast=True).items()}
    tb = sorted({B(l) for l in [*I.values(), *O.values()]})
    bal = balances(sorted({b + d for b in tb for d in (-1, 0)} | {head}))
    full = _all(C, sorted({B(l) for l in I.values()}), lambda b: ('eth_getBlockByNumber', [hex(b), True]), fast=True)
    twice = {b for b, n in collections.Counter([B(l) for l in [*I.values(), *O.values()]]).items() if n > 1}
    rows = []
    for t, l in sorted(I.items(), key=lambda kv: B(kv[1])):
        o = O.get(t); b0 = B(l); b1 = B(o) if o else None; h0 = l['transactionHash']
        pool = next(x['topics'][1] for x in rc[h0]['logs'] if x['topics'][0] == V4_SWAP)
        d = lambda b: (bal[b] - bal[b - 1]) / 1e18                # noqa: E731
        tries = [x for x in full[b0]['transactions'] if (x['to'] or '').lower() == W and x['input'][:74] == tx[h0]['input'][:74]]
        rows.append({'t': t, 'dev': u(L[t]['topics'][2]), 'ts': tm[B(L[t])], 'tx': L[t]['transactionHash'], 'late': b0 - B(L[t]), 'htx': h0, 'hand': tx[h0]['from'].lower(), 'tries': len(tries), 'pct': round(int(l['data'], 16) / 1e25, 4),
                     'paid': -d(b0), 'pool': pool, 'b': [b0, b1], **({'back': d(b1), 'ss': tm[b1] - tm[b0], 'stx': o['transactionHash'], 'all': o['data'] == l['data']} if o else {})})
    for b in twice:                                               # a buy and a sale in the same tenth of a second
        s, x = next(r for r in rows if r['b'][1] == b), next(r for r in rows if r['b'][0] == b)
        s['back'] = sum(_signed(e['data'][2:66]) for e in rc[s['stx']]['logs'] if e['topics'][0] == V4_SWAP and e['topics'][1] == s['pool']) / 1e18
        x['paid'] = s['back'] - (bal[b] - bal[b - 1]) / 1e18
        assert s['back'] > 0 and x['paid'] > 0
    done = [r for r in rows if 'stx' in r]
    for r in done:
        r['net'] = r['back'] - r['paid']
    by = {r['pool']: r for r in done}; wins = []
    for a in range(rows[0]['b'][0], head + 1, 100_000):
        near = [r['pool'] for r in done if r['b'][0] <= a + 99_999 and r['b'][1] >= a]
        if near:
            wins.append((a, min(a + 99_999, head), near))
    A = collections.defaultdict(lambda: [0, 0.0])
    with cf.ThreadPoolExecutor(3) as ex:
        for e in (e for part in ex.map(lambda w: rpc.logs(C, w[0], w[1], [V4_SWAP, w[2]], address=tg.POOL_MANAGER, span=100_000, workers=1), wins) for e in part):
            r, b, v = by[e['topics'][1]], B(e), _signed(e['data'][2:66]) / 1e18
            if r['b'][0] < b < r['b'][1] and v < 0:
                A[r['t']][0] += 1; A[r['t']][1] -= v
    prev, money, small = 0, [], 0.0                               # what moved in the contract between one trade and the next
    for b in tb + [head]:
        d = (bal[b - 1 if b != head else b] - prev) / 1e18; prev = bal[b]
        if d > 0:
            money.append(round(d, 5))
        small -= min(d, 0)
    ds = {}
    T = [r['t'] for r in rows]
    for i in range(0, len(T), 30):
        for p in json.load(urllib.request.urlopen(urllib.request.Request('https://api.dexscreener.com/tokens/v1/robinhood/' + ','.join(T[i:i + 30]), headers=rpc.UA), timeout=30)):
            t = p['baseToken']['address'].lower()
            if t in I:
                ds[t] = ds.get(t, 0) + ((p.get('volume') or {}).get('h24') or 0)
        time.sleep(.3)
    net = sum(r['net'] for r in done); best = sorted(done, key=lambda r: -r['net']); win = [r for r in done if r['net'] > 0]; none = [r for r in done if r['t'] not in A]
    assert abs(sum(money) - small + net - bal[head] / 1e18) < 1e-4 or held, ('the account does not close', sum(money), small, net, bal[head] / 1e18)
    crew = {r['hand'] for r in rows} | {x['from'].lower() for r in rows for x in full[r['b'][0]]['transactions'] if (x['to'] or '').lower() == W} | {tx[r['stx']]['from'].lower() for r in done}
    others = {}
    for c in json.loads((ROOT / 'data/nexora_mandy_files.json').read_text())['cases']:
        if c['id'] != '010':
            mine = {c.get('wallet'), c.get('dev')} | {x.get(k) for x in [*c.get('rows', []), *(c.get('rest') or [])] if isinstance(x, dict) for k in ('dev', 'a')} - {None}
            others[c['id']] = [len(mine & {r['dev'] for r in rows}), len(mine & crew)]
    mid = lambda v: S.median_low(sorted(v))                        # noqa: E731
    slim = lambda r: {k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items() if k not in ('pool', 'all')} | {'after': [A[r['t']][0], round(A[r['t']][1], 4)] if r['t'] in A else [0, 0]}      # noqa: E731
    own = slim(next(r for r in rows if r['t'] == OWN))
    d = {'kind': 'robot', 'note': 'The reading that closes case 010: the whole life of the robot. On-chain facts and the public quote only: an address is not a person.', 'at': time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime(tm[head])), 'ts': tm[head], 'block': head,
         'wallet': W, 'born': tm[BORN], 'bornTx': BORN_TX, 'creator': tx[done[0]['stx']]['from'].lower(), 'days': round((tm[head] - tm[BORN]) / 86400, 1), 'launches': len(L), 'bought': len(rows), 'sold': len(done), 'soldAll': sum(r['all'] for r in done), 'kept': len(held), 'devs': len({r['dev'] for r in rows}),
         'late': mid([r['late'] for r in rows]), 'fastest': min(r['late'] for r in rows), 'within3s': sum(r['late'] <= 30 for r in rows), 'hold': mid([r['ss'] for r in done]), 'longest': max(r['ss'] for r in done),
         'win': len(win), 'loss': len(done) - len(win), 'paid': round(sum(r['paid'] for r in done), 3), 'back': round(sum(r['back'] for r in done), 3), 'net': round(net, 3), 'best': [slim(r) for r in best[:5]], 'withoutBest5': round(net - sum(r['net'] for r in best[:5]), 3),
         'moneyIn': money, 'in': round(sum(money), 3), 'small': round(small, 3), 'holdsEth': round(bal[head] / 1e18, 3), 'hands': len({r['hand'] for r in rows}), 'sellers': len({tx[r['stx']]['from'] for r in done}), 'tries': [mid([r['tries'] for r in rows]), max(r['tries'] for r in rows)],
         'after': [sum(v[0] for v in A.values()), round(sum(v[1] for v in A.values()), 1)], 'nobodyAfter': len(none), 'nobodyAfterLost': sum(r['net'] <= 0 for r in none), 'winWithSomebodyAfter': sum(r['t'] in A for r in win),
         'last': max(r['ts'] for r in rows), 'last24h': sum(tm[head] - r['ts'] <= 86400 for r in rows), 'perDay': sorted(collections.Counter(time.strftime('%Y-%m-%d', time.gmtime(tm[r['b'][0]])) for r in rows).items()),
         'market': {'source': 'DEX Screener', 'listed': len(ds), 'traded1000': sum(v >= 1000 for v in ds.values())}, 'nexora': own, 'sameWalletInOtherCases': others, 'crewIsDev': len(crew & {u(l['topics'][2]) for l in made})}
    OUT.write_text(json.dumps(d, indent=1) + '\n')
    print(json.dumps({k: v for k, v in d.items() if k != 'best'}, indent=None)); print([(r['t'], r['net'], r['ss']) for r in d['best']])


if __name__ == '__main__':
    main()
