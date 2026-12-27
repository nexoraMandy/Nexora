"""Case 013, "Strings Attached" (27/12/2026): two tills, the wallets they pay and the tokens those wallets trade among themselves. Everything is read on the
Robinhood chain up to one block; the names of the roles are ours (an address is not a person).
    NEXORA_CACHE=FOLDER python3 scripts/radar/case_strings.py  →  data/research/strings-2026-12-26.json  (~6 min without the cache)
Payments made inside a contract that pays many wallets at once do not show as a transfer of ETH: they are read from the call itself (router(), disperse())."""
import collections
import concurrent.futures as cf
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

import rpc
import token_gate as tg
from pool_lp import INIT

C, H0, HEAD = 'robinhood', 130_000_000, 147_444_128
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'data/research/strings-2026-12-26.json'
CACHE = Path(os.environ.get('NEXORA_CACHE', '/tmp/nexora')) / 'strings'
STATE = ['https://robinhood.api.pocket.network', 'https://rpc.nodeflare.app/robinhood/public']      # two public nodes that keep the old state (nonce at a block)
SWAP = tg.topic('Swap(bytes32,address,int128,int128,uint160,uint128,int24,uint24)')
W = {'till1': '0xe80825550fe0a1236c2bd243686819539c9d2e1c', 'till2': '0xbdf608fb197186d51e63a32b8d304626542ab8e0', 'payer1': '0x301c0474fa425036145120c4929d1485ba40fe7a', 'payer2': '0x5e67aa1f44588c25a158b1b821aa8547d989ecf4',
     'payer3': '0x637dc78235dead0b01e26a10ec2090cc2b07e13d', 'payer4': '0x64d5a4305e1fb37ef5c77e3c9a4ef927f36ebaec', 'creator': '0xaa4df8c44811b7b707475f0f72ccf527303f3fb2', 'opener': '0xe6d48a2da6107f3e0ed72191072a25236f575994',
     'chonkdev': '0xefd36be2515af70198d8211454f842b8c141fab3', 'payer5': '0x4061b15ab88eb1c42f89de65583120f4b680473e'}
NAME = {a: n for n, a in W.items()}
CHONK, CHONK_POOLS = '0x717d38587504b79e2e888c860bd1569c0d5984af', ('0xec6e7a3520', '0x635be5b9a6')
SIGN = ['0x858276e9bffffa4ea1e22d2561046930755f323a', '0x9c259095294540b9e6f38aebff56a4c26cd3fa0a', '0x81fb842dfebeae723f567970ddf6c4e98b23c16b', '0xd506967bbb0a29669046f2fd74071e940feb6f79']
VAULT = '0x3fc71b6b28f62a6d369bbbdeb269b0d0bc1789d5'
signed = lambda x: (lambda v: v - (1 << 256) if v >> 255 else v)(int(x, 16))


def kept(name, make):
    p = CACHE / f'{name}.json'
    if not p.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(make()))
    return json.loads(p.read_text())


def state(calls, size=40):
    def one(a):
        i, c = a
        out = [None] * len(c)
        for k in range(12):
            left = [j for j, v in enumerate(out) if v is None]
            if not left:
                break
            try:
                q = urllib.request.Request(STATE[(i + k) % 2], data=json.dumps([{'jsonrpc': '2.0', 'id': j, 'method': c[j][0], 'params': c[j][1]} for j in left]).encode(), headers=rpc.UA)
                for x in json.load(urllib.request.urlopen(q, timeout=25)):
                    out[x['id']] = x.get('result')
            except Exception:  # noqa: BLE001  (a node that refuses: the other one next)
                time.sleep(.5 + k * .5)
        assert all(v is not None for v in out), 'state missing'
        return out
    with cf.ThreadPoolExecutor(6) as ex:
        return [v for r in ex.map(one, enumerate(calls[i:i + size] for i in range(0, len(calls), size))) for v in r]


def sent(w):
    """every transaction signed by w: the blocks where its nonce goes up, found by halving, and those blocks whole"""
    q = lambda bs: [int(x, 16) for x in state([('eth_getTransactionCount', [w, hex(b)]) for b in bs])]      # noqa: E731
    a, z = q([H0, HEAD])
    open_, got = [(H0, a, HEAD, z)] if a != z else [], []
    while open_:
        parts, cuts = 16 if len(open_) < 12 else 4, []
        for x, _, y, _ in open_:
            cuts.append(sorted({x + (y - x) * i // parts for i in range(1, parts)} - {x, y}))
        v, nx = iter(q([b for c in cuts for b in c])), []
        for (x, p, y, r), c in zip(open_, cuts):
            pts = [(x, p)] + [(b, next(v)) for b in c] + [(y, r)]
            for (x0, n0), (x1, n1) in zip(pts, pts[1:]):
                if n0 != n1:
                    got.append(x1) if x1 - x0 == 1 else nx.append((x0, n0, x1, n1))
        open_ = nx
    got = sorted(set(got))
    B = dict(zip(got, rpc.batch(C, [('eth_getBlockByNumber', [hex(n), True]) for n in got], size=20, workers=6, fast=True)))
    for n in [n for n, b in B.items() if b is None]:
        B[n] = rpc.call(C, 'eth_getBlockByNumber', [hex(n), True])
    out = [{'h': t['hash'], 'to': (t['to'] or '').lower(), 'v': int(t['value'], 16) / 1e18, 'i': t['input'], 'b': n, 'ts': int(b['timestamp'], 16)} for n, b in B.items() for t in b['transactions'] if t['from'].lower() == w]
    mine = {t['b'] for t in out}                                    # a nonce can also be spent by an authorization (EIP-7702) inside somebody else's transaction: only a block with one of those may have none of w
    assert len(out) == z - a or all(any(t.get('type') == '0x4' for t in B[n]['transactions']) for n in got if n not in mine), (w, z - a, len(out))
    return out


def router(i):
    """execute(bytes commands, bytes[] inputs): its TRANSFER commands (0x05) in ETH → [(to, amount)]"""
    d = bytes.fromhex(i[10:]); u = lambda p: int.from_bytes(d[p:p + 32], 'big'); c = u(0); cmd, ia, out = d[c + 32:c + 32 + u(c)], u(32), []      # noqa: E702, E731
    for k in range(u(ia)):
        p = ia + 32 + u(ia + 32 + 32 * k); x = d[p + 32:p + 32 + u(p)]      # noqa: E702
        if cmd[k] & 0x3f == 5 and not any(x[12:32]):
            out.append(('0x' + x[44:64].hex(), int.from_bytes(x[64:96], 'big') / 1e18))
    return out


def disperse(i):
    """disperseEther(address[],uint256[])"""
    d = bytes.fromhex(i[10:]); u = lambda p: int.from_bytes(d[p:p + 32], 'big'); a, b = u(0), u(32)      # noqa: E702, E731
    return [('0x' + d[a + 44 + 32 * k:a + 64 + 32 * k].hex(), u(b + 32 + 32 * k) / 1e18) for k in range(u(a))]


def pays(t):
    s = t['i'][:10]
    return router(t['i']) if s == '0x24856bc3' else disperse(t['i']) if s == '0xe63d38ed' else [(t['to'], t['v'])] if t['i'] in ('0x', '') else []


def swaps(pool, b0, b1, span):
    return [(int(x['blockNumber'], 16), x['transactionHash'], signed(x['data'][2:66]) / 1e18) for x in rpc.logs(C, b0, b1, [SWAP, pool], address=tg.POOL_MANAGER, span=span, workers=3)]


def signers(hs):
    hs = list(dict.fromkeys(hs)); r = rpc.batch(C, [('eth_getTransactionByHash', [h]) for h in hs], size=50, workers=6, fast=True)      # noqa: E702
    return {h: (x or rpc.call(C, 'eth_getTransactionByHash', [h]))['from'].lower() for h, x in zip(hs, r)}


def main():
    T = {n: kept(f'tx-{n}', lambda a=a: sent(a)) for n, a in W.items()}
    print({n: len(v) for n, v in T.items()}, flush=True)
    # 1. who pays whom, among the ten
    F = {}
    for n, L in T.items():
        for t in sorted(L, key=lambda t: t['b']):
            for a, e in pays(t):
                if a in NAME and a != W[n] and e:
                    f = F.setdefault((n, NAME[a]), {'n': 0, 'eth': 0, 'first': t['ts'], 'big': (0, None)}); f['n'] += 1; f['eth'] += e; f['last'] = t['ts']; f['big'] = max(f['big'], (e, t['h']))      # noqa: E702
    flows = [{'from': a, 'to': b, 'n': f['n'], 'eth': round(f['eth'], 4), 'first': f['first'], 'last': f['last'], 'tx': f['big'][1], 'txEth': round(f['big'][0], 4)} for (a, b), f in F.items()]
    # 2. the launches: one payment gives money to the creator and to the opener; the next thing the opener signs opens the pool
    fed80 = [{a for a, _ in pays(t)} for n in ('payer1', 'payer2', 'payer3') for t in T[n] if t['i'][:10] == '0x24856bc3']
    crowd = next(s for s in fed80 if len(s) == 80); assert all(s == crowd for s in fed80 if len(s) == 80)      # noqa: E702
    rows, P3 = [], sorted((t for n in ('payer1', 'payer2', 'payer3') for t in T[n]), key=lambda t: t['b'])
    for t in P3:
        g = dict(pays(t))
        if not {W['creator'], W['opener']} <= set(g):
            continue
        for o in sorted((x for x in T['opener'] if x['b'] > t['b']), key=lambda x: x['b'])[:3]:
            r = rpc.call(C, 'eth_getTransactionReceipt', [o['h']]); pool = [x for x in r['logs'] if x['topics'][0] == INIT]      # noqa: E702
            if pool:
                break
        tok = next(rpc.unpad(x) for x in pool[0]['topics'][2:4] if int(x, 16)); got = collections.Counter()      # noqa: E702
        for x in r['logs']:
            if x['address'].lower() == tok and x['topics'][0] == rpc.TRANSFER:
                got[rpc.unpad(x['topics'][2])] += int(x['data'], 16) / 1e18; got[rpc.unpad(x['topics'][1])] -= int(x['data'], 16) / 1e18      # noqa: E702
        G = {a: v for a, v in got.items() if v > 1 and a != tg.POOL_MANAGER}
        rows.append({'t': tok, 'pay': t['h'], 'payer': next(n for n in ('payer1', 'payer2', 'payer3') if t in T[n]), 'payTs': t['ts'], 'eth': round(g[W['opener']], 4), 'paid': len(g), 'tx': o['h'], 'ts': o['ts'], 'b': o['b'], 'pools': [x['topics'][1] for x in pool],
                     'took': round(sum(G.values()) / 1e7, 2), 'took_n': len(G), 'crew': sorted(G)})
    sym = [re.sub(r'[^ -~]', '', bytes.fromhex(x[2:]).decode('utf8', 'ignore')).strip() for x in rpc.batch(C, [('eth_call', [{'to': r['t'], 'data': '0x95d89b41'}, 'latest']) for r in rows])]
    crew = {a for r in rows for a in r['crew']} | {W['creator'], W['opener']}
    for r, s in zip(rows, sym):
        r['s'] = s.lstrip('$ ')
        L = [x for p in r['pools'] for x in kept(f'sw-{p[:12]}', lambda p=p: swaps(p, r['b'], min(HEAD, r['b'] + 3_000_000), 1_000_000))]
        who = kept(f"who-{r['t'][:12]}", lambda: signers([x[1] for x in L])); g = lambda h: 'crowd' if who[h] in crowd else 'crew' if who[h] in crew else 'out'      # noqa: E702, E731
        B, S, eb, es = (collections.Counter() for _ in range(4))
        for b, h, e in L:
            if e < 0 and h != r['tx']:
                B[g(h)] += 1; eb[g(h)] -= e      # noqa: E702
            elif e > 0:
                S[g(h)] += 1; es[g(h)] += e      # noqa: E702
        r.update(buys=dict(B), sells=dict(S), eBuy={k: round(v, 4) for k, v in eb.items()}, eSell={k: round(v, 4) for k, v in es.items()}, outWallets=len({who[h] for b, h, e in L if e < 0 and g(h) == 'out'}), last=max([b for b, h, _ in L if g(h) != 'out']) - r['b'])
        r.pop('crew'); r.pop('b'); print(r['s'], r['took'], r['buys'], r['eBuy'], r['eSell'], flush=True)      # noqa: E702
    # 3. CHONK: the wallets that the second till and its payer gave gas to, and who signs each trade of the two pools
    fed = {n: {a for t in T[n] if t['i'][:10] == '0xe63d38ed' for a, _ in disperse(t['i'])} - set(NAME) for n in ('till2', 'payer5')}
    I = kept('chonk-pools', lambda: [x for lo in range(H0, HEAD, 9_900_000) for tp in ([INIT, None, None, rpc.pad(CHONK)], [INIT, None, rpc.pad(CHONK)]) for x in rpc.logs(C, lo, min(HEAD, lo + 9_899_999), tp, address=tg.POOL_MANAGER, span=9_900_000, workers=1)])
    cut, ch = 147_236_718, []                                     # the block in which its creator takes the liquidity out of the first pool (26/12 19:29:47 UTC)
    for k in CHONK_POOLS:
        p = next(x for x in I if x['topics'][1].startswith(k)); b0 = int(p['blockNumber'], 16)      # noqa: E702
        L = kept(f'chonk-{k}', lambda: swaps(p['topics'][1], b0, HEAD, 60_000)); L = [x for x in L if x[0] <= cut] if k == CHONK_POOLS[0] else L; who = kept(f'chonk-who-{k}', lambda: signers([x[1] for x in L]))      # noqa: E702
        g = lambda h: 'till2' if who[h] in fed['till2'] else 'payer5' if who[h] in fed['payer5'] else 'known' if who[h] in NAME else 'out'      # noqa: E731
        n, e, w = collections.Counter(), collections.Counter(), collections.defaultdict(set)
        for b, h, v in L:
            n[g(h)] += 1; e[g(h)] += abs(v); w[g(h)].add(who[h])      # noqa: E702
        ts = rpc.block_times(C, [b0, min(x[0] for x in L), max(x[0] for x in L)])
        ch.append({'pool': p['topics'][1], 'openTx': p['transactionHash'], 'opened': ts[b0], 'from': ts[min(x[0] for x in L)], 'to': ts[max(x[0] for x in L)], 'trades': len(L), 'by': dict(n), 'wallets': {q: len(v) for q, v in w.items()}, 'eth': {q: round(v, 2) for q, v in e.items()}, 'tx': next((h for _, h, _ in L if g(h) != 'out'), None)})
        print('CHONK', ch[-1]['trades'], ch[-1]['by'], ch[-1]['wallets'], ch[-1]['eth'], flush=True)
    gas = [{'h': t['h'], 'ts': t['ts'], 'n': len(disperse(t['i']))} for t in sorted(T['till2'], key=lambda t: t['b']) if t['i'][:10] == '0xe63d38ed' and len(disperse(t['i'])) > 20]
    # 4. four wallets that sign and never pay: the first buy of every token they touched, from the study of the wallets (data/nexora_wallet_scores.json)
    A = {w['address'].lower(): w for w in json.loads((ROOT / 'data/nexora_wallet_scores.json').read_text())['wallets']}
    pos = {w: {p['token']: p for p in A[w]['positions'] if p.get('firstBuyAt') and p.get('firstTx')} for w in SIGN}; same = sorted(set.intersection(*map(set, pos.values())))      # noqa: E702
    q = [(w, p['firstTx']) for w in SIGN for p in pos[w].values()]; X = rpc.batch(C, [('eth_getTransactionByHash', [h]) for _, h in q], fast=True); via = [(w, h) for (w, h), x in zip(q, X) if x['to'].lower() == VAULT]      # noqa: E702
    assert all(int(x['value'], 16) == 0 for (_, h), x in zip(q, X) if x['to'].lower() == VAULT)
    vault = {'a': VAULT, 'wallets': SIGN, 'same': len(same), 'spread': sorted(max(pos[w][t]['firstBuyAt'] for w in SIGN) - min(pos[w][t]['firstBuyAt'] for w in SIGN) for t in same), 'buys': len(q), 'signed': len(via),
             'eth': round(int(state([('eth_getBalance', [VAULT, hex(HEAD)])])[0], 16) / 1e18, 3), 'owner': rpc.unpad(rpc.call(C, 'eth_call', [{'to': VAULT, 'data': '0x8da5cb5b'}, 'latest'])), 'tx': [next(h for a, h in via if a == w) for w in SIGN]}
    print('vault', vault['same'], vault['buys'], vault['signed'], vault['eth'], vault['owner'])
    J = {'about': 'read on the Robinhood chain up to the block below; the names of the roles are ours, an address is not a person', 'block': HEAD, 'at': rpc.block_times(C, [HEAD])[HEAD], 'roles': W, 'flows': sorted(flows, key=lambda f: f['first']),
         'crowd': sorted(crowd), 'crew': sorted(crew - {W['creator'], W['opener']}), 'crowdPaid': {n: sum({a for a, _ in pays(t)} == crowd for t in T[n]) for n in ('payer1', 'payer2', 'payer3', 'payer4')}, 'rows': rows,
         'chonk': {'t': CHONK, 'fed': {k: len(v) for k, v in fed.items()}, 'gas': gas, 'pools': ch}, 'vault': vault,
         'exits': [{'to': t['to'], 'eth': round(t['v'], 4), 'ts': t['ts'], 'tx': t['h']} for t in sorted(T['till2'], key=lambda t: t['b']) if t['v'] > 5 and t['to'] not in NAME and t['i'][:10] not in ('0xe63d38ed', '0x24856bc3')]}
    OUT.write_text(json.dumps(J, indent=1) + '\n')
    print(OUT, OUT.stat().st_size)


if __name__ == '__main__':
    sys.exit(main())
