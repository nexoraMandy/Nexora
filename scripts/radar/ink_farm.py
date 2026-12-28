#!/usr/bin/env python3
"""THE FARM OF INK (found 28/12/2026): one wallet feeds five payers, the payers feed thousands of wallets in batches (disperseEther), and those
wallets trade tokens among themselves until they look like the ones that rise the most on the network. The money comes back to the first one.

  data/nexora_ink_farm.json   the first wallet, the payers, every wallet they fed and the tokens where most addresses are theirs

Uso: python3 scripts/radar/ink_farm.py            reads what is new since the last time (new payers, new wallets), about 20 s
     python3 scripts/radar/ink_farm.py 0xTOKEN…   how much of a token is the farm: addresses that received it, how many are theirs
An address is not a person: this says that the same money feeds them, never who it belongs to."""
import json
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ink_wallets as I  # noqa: E402

FILE = I.ROOT / 'data/nexora_ink_farm.json'
HUB, DISPERSE, SEL = '0x32ceed492d69220fe882a55c08ffda61b0117a59', '0xf07b210ce2d65821b46df237a8fb8938a229bef0', '0xe63d38ed'
SINCE = 64_437_000                      # 22/12/2026, a little before its first money
SHARE, MIN_FED = 0.3, 50                # a token is theirs from 30% of the addresses on; a payer is a wallet the hub paid that fed 50 or more


def signed(ws, head, lo=SINCE, most=2000):
    """every transaction these wallets signed since `lo`, found by their nonce: {wallet: [(block, tx)]}"""
    ask = lambda q: [int(x or '0x0', 16) for x in I.batch([('eth_getTransactionCount', [w, hex(b)]) for w, b in q], 100, 10)]  # noqa: E731
    a, b = ask([(w, lo) for w in ws]), ask([(w, head) for w in ws])
    act, hit = [(w, lo, a[i], head, b[i]) for i, w in enumerate(ws) if 0 < b[i] - a[i] <= most], defaultdict(set)
    while act:
        for w, _l, _n, h, _m in [x for x in act if x[3] - x[1] == 1]:
            hit[w].add(h)
        act = [x for x in act if x[3] - x[1] > 1]
        n = ask([(x[0], (x[1] + x[3]) // 2) for x in act])
        act = [y for x, v in zip(act, n) for m in [(x[1] + x[3]) // 2] for y in ((x[0], x[1], x[2], m, v), (x[0], m, v, x[3], x[4])) if y[4] > y[2]]
    blocks = sorted({b for v in hit.values() for b in v})
    full = dict(zip(blocks, I.batch([('eth_getBlockByNumber', [hex(b), True]) for b in blocks], 8, 10)))
    return {w: [(b, t) for b in sorted(hit[w]) for t in (full.get(b) or {}).get('transactions', []) if t['from'] == w] for w in ws}


def fed(tx):
    """the wallets of a disperseEther(address[],uint256[])"""
    if tx['to'] != DISPERSE or not tx['input'].startswith(SEL):
        return []
    w = [tx['input'][10 + i:74 + i] for i in range(0, len(tx['input']) - 10, 64)]
    o = int(w[0], 16) // 32
    return ['0x' + a[24:] for a in w[o + 1:o + 1 + int(w[o], 16)]]


def load():
    d = json.loads(FILE.read_text()) if FILE.exists() else {}
    return d, {a for p in d.get('payers', []) for a in p['fed']}


def share(token, wallets, head, lo=SINCE, days=2):
    """(addresses that received the token in its first days, how many of them are of the farm)"""
    got = set()
    for x in range(lo, min(head, lo + days * I.DAY), 25_000):
        got |= {'0x' + g['topics'][2][26:] for g in I.logs(x, min(head, x + 24_999), [I.T_TRANSFER], token) if len(g['topics']) == 3}
    return len(got), len(got & wallets)


def refresh():
    old, _ = load()
    head = int(I.call('eth_blockNumber', []), 16) - 5
    hub = signed([HUB], head)[HUB]
    paid = sorted({t['to'] for _, t in hub if t['to'] and int(t['value'], 16) > 0} | {p['a'] for p in old.get('payers', [])})
    sent, payers = signed(paid, head), []
    for a in paid:
        mine = {}
        for b, t in sent[a]:
            for w in fed(t):
                mine.setdefault(w, b)
        if len(mine) >= MIN_FED:
            payers.append({'a': a, 'back': round(sum(int(t['value'], 16) for _, t in sent[a] if t['to'] == HUB) / 1e18, 2),
                           'from': round(sum(int(t['value'], 16) for _, t in hub if t['to'] == a) / 1e18, 2),
                           'txs': [t['hash'] for _, t in sent[a] if len(fed(t)) >= MIN_FED], 'fed': sorted(mine)})
    head_ts = int(I.call('eth_getBlockByNumber', [hex(head), False])['timestamp'], 16)
    W = (I.load('winners.pkl') or {}).get('tokens', {})
    wallets, known = {a for p in payers for a in p['fed']}, {t['token']: t for t in old.get('tokens', [])}
    todo = [t for t, x in W.items() if x['born'] >= SINCE and x['volume'] >= 60_000 and t not in known]
    with ThreadPoolExecutor(12) as ex:
        for t, (n, k) in zip(todo, ex.map(lambda t: share(t, wallets, head, W[t]['born']), todo)):
            if n and k >= SHARE * n:
                known[t] = {'token': t, 'sym': W[t]['sym'], 'at': head_ts - (head - W[t]['born']), 'got': n, 'farm': k}
    for t, x in known.items():
        if t in W:
            x.update(peak=round(W[t]['peak']), now=round(W[t]['now']), volume=round(W[t]['volume']))
    out = {'version': 1, 'at': head_ts, 'hub': HUB, 'first': hub[0][1]['hash'] if hub else None, 'disperse': DISPERSE, 'payers': payers, 'tokens': sorted(known.values(), key=lambda x: x['at'])}
    FILE.write_text(json.dumps(out, separators=(',', ':')) + '\n')
    I.log('farm: payers', len(payers), 'wallets', len(wallets), 'tokens', len(known), 'volume US$', sum(x.get('volume', 0) for x in known.values()),
          Counter({p['a'][:10]: len(p['fed']) for p in payers}))


if __name__ == '__main__':
    if sys.argv[1:]:
        _, ws = load()
        top = int(I.call('eth_blockNumber', []), 16) - 5
        for tok in sys.argv[1:]:
            t0 = time.time()
            n, k = share(tok.lower(), ws, top, max(SINCE, top - 6 * I.DAY), 6)
            print(tok, n, 'addresses received it,', k, 'of the farm', f'({k / max(1, n):.0%})', round(time.time() - t0, 1), 's')
    else:
        refresh()
