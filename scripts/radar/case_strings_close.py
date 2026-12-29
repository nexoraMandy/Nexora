#!/usr/bin/env python3
"""The reading that closes case 013, Strings Attached (29/12/2026, the owner: "Fecha esse caso então"). The file had one afternoon of the first cast (nine tokens) and
the first pool of $CHONK; this reads the WHOLE LIFE of the tills, up to one block. On-chain facts and the public quote only: an address is not a person.

    NEXORA_CACHE=DIR python3 scripts/radar/case_strings_close.py → data/research/strings-close-2026-12-29.json     (about 8 minutes; every part is kept in DIR)

What is counted, and how:
  cast 1   every wallet the first four payers gave ETH to (18 to 23/12), and every token they bought: a Transfer of the token from the pool manager to one of them.
  others   in the same stretch of blocks of each token, every other wallet that got it from the pool manager. A trade that goes through a router counts here, so
           the part of the cast is never made bigger than it is.
  pool 2   the second pool of $CHONK: who signed each trade, what each of them had when the pool opened (transactions and ETH), and who gave it its first ETH.
  till 3   the wallet that paid the payer of pool 2; every time its ETH went up or down.
  silence  the nonce of everybody at the last block against the one after their last act."""
import collections
import json
import sys
import time
import urllib.request
from pathlib import Path

import case_strings as cs
import rpc
import token_gate as tg

C, HEAD, BEFORE = 'robinhood', 149_125_502, 147_444_128                    # BEFORE: where the first reading of the case stopped
cs.HEAD = HEAD
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / 'data/research/strings-close-2026-12-29.json'; OLD = json.loads((ROOT / 'data/research/strings-2026-12-26.json').read_text())      # noqa: E702
W = {**cs.W, 'till3': '0x2a3213331f37be299618a921b840082a1ff5f095', 'payer6': '0x5b14ba35bb357d1397b53077a4c047c092fecd8f'}
PM, POOL2 = tg.POOL_MANAGER, OLD['chonk']['pools'][1]
PAID1, SPLIT = ('payer1', 'payer2', 'payer3', 'payer4'), '0xe63d38ed'
wei = lambda x: int(x, 16) / 1e18                                                                              # noqa: E731
near = lambda a, b, e=1e-4: abs(a - b) < e                                                                     # noqa: E731


def bal(pairs): return [wei(x) for x in cs.state([('eth_getBalance', [a, hex(b)]) for a, b in pairs])]          # noqa: E704
def nonce(pairs): return [int(x, 16) for x in cs.state([('eth_getTransactionCount', [a, hex(b)]) for a, b in pairs])]      # noqa: E704


def first_eth(A, lo, hi):
    """the first block where each wallet has ETH, looked for before its first trade"""
    L = {a: [lo, hi[a]] for a in A}
    while q := [a for a in A if L[a][1] - L[a][0] > 1]:
        cuts = sorted({(a, L[a][0] + (L[a][1] - L[a][0]) * i // 4) for a in q for i in (1, 2, 3)}); cuts = [c for c in cuts if L[c[0]][0] < c[1] < L[c[0]][1]]      # noqa: E702
        r = list(zip(cuts, bal(cuts)))
        for (a, b), x in r:
            if x > 0: L[a][1] = min(L[a][1], b)                                                                # noqa: E701
        for (a, b), x in r:
            if x == 0 and b < L[a][1]: L[a][0] = max(L[a][0], b)                                               # noqa: E701
    return {a: v[1] for a, v in L.items()}


def blocks(ns):
    ns = sorted(set(ns)); B = dict(zip(ns, rpc.batch(C, [('eth_getBlockByNumber', [hex(n), True]) for n in ns], size=20, workers=6, fast=True)))      # noqa: E702
    return {n: b or rpc.call(C, 'eth_getBlockByNumber', [hex(n), True]) for n, b in B.items()}


def names(ts):
    r = rpc.batch(C, [('eth_call', [{'to': t, 'data': '0x95d89b41'}, 'latest']) for t in ts])
    return [''.join(c for c in bytes.fromhex(x[2:]).decode('utf8', 'ignore') if ' ' <= c <= '~').strip('$ ') if x and x != '0x' else '' for x in r]


def bought(T):
    """cast 1: every token, with the buys of the cast and of everybody else in the same blocks"""
    cast = sorted({a for n in PAID1 for t in T[n] for a, _ in cs.pays(t)} - {W['till1'], W['till2']}); b0, b1 = T['payer1'][0]['b'] - 500, max(t['b'] for t in T['payer4']) + 2000      # noqa: E702
    I = cs.kept('cast1-buys', lambda: [(x['address'].lower(), int(x['blockNumber'], 16), x['transactionHash'], rpc.unpad(x['topics'][2])) for i in range(0, len(cast), 120)
                                       for x in rpc.logs(C, b0, b1, [rpc.TRANSFER, rpc.pad(PM), [rpc.pad(a) for a in cast[i:i + 120]]], span=60_000, workers=4)])
    by = collections.defaultdict(list)
    for t, b, h, w in I:
        by[t].append(b)
    S = set(cast)

    def rest():
        out = {}
        for t, bs in by.items():
            L = rpc.logs(C, min(bs), max(bs), [rpc.TRANSFER, rpc.pad(PM)], address=t, span=100_000, workers=3); w = [rpc.unpad(x['topics'][2]) for x in L]      # noqa: E702
            out[t] = [sum(a in S for a in w), sum(a not in S for a in w)]
        return out
    R = cs.kept('cast1-rest', rest); assert all(R[t][0] == len(bs) for t, bs in by.items())                   # noqa: E702  (the two ways of counting the cast agree)
    ks = sorted(by, key=lambda t: min(by[t])); ts = rpc.block_times(C, [min(by[t]) for t in ks] + [max(max(v) for v in by.values())])      # noqa: E702
    return cast, [{'t': t, 's': s, 'ts': ts[min(by[t])], 'buys': len(by[t]), 'rest': R[t][1]} for t, s in zip(ks, names(ks))], ts[max(max(v) for v in by.values())]


def market(ks):
    q = []
    for i in range(0, len(ks), 30):
        q += json.load(urllib.request.urlopen(urllib.request.Request('https://api.dexscreener.com/tokens/v1/robinhood/' + ','.join(ks[i:i + 30]), headers=rpc.UA), timeout=25)); time.sleep(.4)      # noqa: E702
    best = {}
    for p in q:
        a, v = p['baseToken']['address'].lower(), (p.get('volume') or {}).get('h24') or 0
        if a in ks and v >= best.get(a, (-1,))[0]:
            best[a] = (v, p.get('fdv') or 0, (p.get('liquidity') or {}).get('usd') or 0)
    return best


def main():
    T = {}
    for n, a in W.items():
        T[n] = sorted(cs.kept(f'tx-{n}', lambda: cs.sent(a)), key=lambda t: t['b'])
    tx = lambda n, h: next(t for t in T[n] if t['h'].startswith(h))                                            # noqa: E731
    cast1, toks, lastBuy = bought(T); print('cast 1', len(cast1), 'tokens', len(toks), 'buys', sum(t['buys'] for t in toks), 'others', sum(t['rest'] for t in toks), flush=True)
    # the second pool of $CHONK
    opened, shut = tx('chonkdev', POOL2['openTx']), tx('chonkdev', '0x166ca9a58e')
    L = cs.kept('p2-swaps', lambda: cs.swaps(POOL2['pool'], opened['b'], HEAD, 60_000)); who = cs.kept('p2-who', lambda: cs.signers([x[1] for x in L])); A = sorted(set(who.values()))      # noqa: E702
    n0, e0 = nonce([(a, opened['b'] - 1) for a in A]), bal([(a, opened['b'] - 1) for a in A]); hi = {}                 # noqa: E702
    for b, h, _ in L:
        hi[who[h]] = min(hi.get(who[h], HEAD), b)
    F = cs.kept('p2-first', lambda: first_eth(A, opened['b'] - 40_000, hi)); B = blocks(F.values()); paid = {}          # noqa: E702
    for a, b in F.items():
        paid[a] = next(t for t in B[b]['transactions'] if (t['to'] or '').lower() == a or a[2:] in t['input'].lower())['from'].lower()
    by = collections.Counter(paid.values()); out = [a for a in A if paid[a] not in (W['payer6'], W['till3'])]; assert len(out) == 1 and by[W['payer6']] + by[W['till3']] == len(A) - 1, by      # noqa: E702
    one, buys, sells = [x for x in L if who[x[1]] == out[0]], [x for x in L if x[2] < 0], [x for x in L if x[2] > 0]; assert len(one) == 1 and one[0][2] < 0      # noqa: E702
    took = bal([(W['chonkdev'], shut['b'] - 1), (W['chonkdev'], shut['b'])]); took = took[1] - took[0]                  # noqa: E702
    left = -sum(x[2] for x in L); assert near(took, left, .01), (took, left)                                 # noqa: E702  (what the buyers put in and did not take out is what its creator took)
    ts = rpc.block_times(C, [L[0][0], L[-1][0], one[0][0]])
    p2 = {'pool': POOL2['pool'], 'open': [opened['ts'], opened['h'], opened['v']], 'from': ts[L[0][0]], 'to': ts[L[-1][0]], 'trades': len(L), 'buys': len(buys), 'eth': round(sum(abs(x[2]) for x in L), 1), 'wallets': len(A),
          'new': sum(n == 0 and e == 0 for n, e in zip(n0, e0)), 'paid': by[W['payer6']] + by[W['till3']], 'one': {'a': out[0], 'eth': round(-one[0][2], 6), 'ts': ts[one[0][0]], 'tx': one[0][1]}, 'took': [round(took, 4), shut['ts'], shut['h']]}
    assert opened['v'] == 0; print('pool 2', p2, flush=True)                                                 # noqa: E702
    # the third till: 40 ETH came in, the money went round, and it left
    back = tx('chonkdev', '0x291c806961'); t3 = T['till3']; ends = [t for t in t3 if t['i'][:10] in ('0x1e04ce08', '0x4c279d6b')]      # noqa: E702
    came = [147_371_912, 147_372_183, 147_380_783, 147_381_077]; v = bal([(W['till3'], b + d) for b in came for d in (-1, 0)]); came = [round(v[i + 1] - v[i], 4) for i in range(0, 8, 2)]      # noqa: E702
    home = blocks(range(148_053_425, 148_053_455)); home = [(int(b['timestamp'], 16), t['from'].lower(), wei(t['value'])) for b in home.values() for t in b['transactions'] if (t['to'] or '').lower() == W['till3'] and int(t['value'], 16)]      # noqa: E702
    till3 = {'in': [round(sum(came), 2), rpc.block_times(C, [147_371_912])[147_371_912]], 'out': [round(sum(t['v'] for t in ends), 4), len(ends), ends[-1]['ts'], ends[-1]['h']], 'last': [round(sum(t['v'] for t in ends[-4:]), 4), ends[-4]['ts']],
             'back': [round(back['v'], 4), back['ts'], back['h']], 'home': [len({a for _, a, _ in home}), round(sum(e for *_, e in home), 2), min(t for t, *_ in home), max(t for t, *_ in home)], 'paid': [W['payer6'], sum(len(cs.disperse(t['i'])) for t in T['payer6'] if t['i'][:10] == SPLIT)]}
    assert set(a for _, a, _ in home) <= set(A); print('till 3', till3, flush=True)                          # noqa: E702
    # the creator of $CHONK got its gas from each of the three tills and paid each of them back
    gas = {n: next(([t['v'], t['ts'], t['h']] for t in T[n] if t['to'] == W['chonkdev']), None) for n in ('till1', 'till2', 'till3')}
    ret = {n: next(([round(t['v'], 4), t['ts'], t['h']] for t in T['chonkdev'] if t['to'] == W[n]), None) for n in gas}; assert all(gas.values()) and all(ret.values()); print('creator', gas, ret, flush=True)      # noqa: E702
    # silence
    cast2 = sorted({a for n in ('till2', 'payer5') for t in T[n] if t['i'][:10] == SPLIT for a, _ in cs.disperse(t['i'])} - set(W.values()))
    end = {n: t[-1]['ts'] for n, t in T.items()}; ALL = [*W.values(), *cast1, *cast2, *[a for a in A if a != out[0]]]; ALL = list(dict.fromkeys(ALL))      # noqa: E702
    q1, q2 = nonce([(a, 148_060_000) for a in ALL]), nonce([(a, HEAD) for a in ALL]); have = bal([(a, HEAD) for a in ALL])      # noqa: E702
    still = {'wallets': len(ALL), 'signed': sum(b - a for a, b in zip(q1, q2)), 'who': sum(b > a for a, b in zip(q1, q2)), 'eth': round(sum(have), 4), 'since': rpc.block_times(C, [148_060_000])[148_060_000]}; print('silence', still, flush=True)      # noqa: E702
    V, S = OLD['vault'], OLD['vault']['wallets']; a, b = nonce([(w, BEFORE) for w in S]), nonce([(w, HEAD) for w in S])      # noqa: E702
    vault = {'signed': sum(b) - sum(a), 'eth': [V['eth'], round(bal([(V['a'], HEAD)])[0], 3)]}
    M = market([t['t'] for t in toks]); K = market([cs.CHONK])[cs.CHONK]; at = rpc.block_times(C, [HEAD])[HEAD]          # noqa: E702
    J = {'about': 'the whole life of the tills on the Robinhood chain up to the block below; the names of the roles are ours, an address is not a person', 'kind': 'strings', 'block': HEAD, 'ts': at, 'roles': W, 'ends': end,
         'cast': [len(cast1), len(cast2), len(A) - 1], 'days': round((lastBuy - toks[0]['ts']) / 86400, 1), 'first': toks[0]['ts'], 'lastBuy': lastBuy, 'buys': sum(t['buys'] for t in toks), 'rest': sum(t['rest'] for t in toks), 'tokens': toks,
         'market': {'at': int(time.time()), 'listed': len(M), 'traded1000': sum(v[0] >= 1000 for v in M.values()), 'top': round(max((v[1] for v in M.values()), default=0)), 'chonk': {'v24': round(K[0], 2), 'cap': round(K[1]), 'pool': round(K[2], 2)}},
         'pool2': p2, 'till3': till3, 'gas': gas, 'returned': ret, 'silence': still, 'vault': vault}
    OUT.write_text(json.dumps(J, indent=1) + '\n'); print(OUT, OUT.stat().st_size, J['cast'], J['days'], J['buys'], J['rest'], J['market'], J['vault'])      # noqa: E702


if __name__ == '__main__':
    sys.exit(main())
