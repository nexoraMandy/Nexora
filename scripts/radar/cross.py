"""The web between the refused tokens (28/12/2026, the owner: "a carteira fraudulenta do token A também está no token B e faz aquele cruzamento legal").

For each refused token of the page: who bought it in its first minute, read once on the chain and kept in a book of the robot (radar/cross_<robot>.json). The server crosses the
three books (api/_cross.cjs): the same address is the same wallet on every chain. Only a purchase that the wallet signed itself counts. A token that somebody sent to it says
nothing about the wallet (measured on 28/12: almost every "tie" of the first reading was a token given away on Ink), and the dev is not a buyer. Buying first is not a fraud either: the same
wallets buy good tokens too, so the page says what they did and when, never what they are."""
import json
from collections import defaultdict
from pathlib import Path

import rpc

FIRST_S = 60                                        # seconds after the launch
MOST = 80                                           # wallets kept of each token, the fastest ones
TURN = 6                                            # tokens read at each turn of a robot
KEEP_S = 5 * 86400                                  # a token stays in the book this long after it left the page
MANY = 6                                            # a transaction that gives the token to more wallets than this is a delivery


def born(w):
    """the block of the launch, as the map of the dev knows it"""
    b = ((w.get('map') or {}).get('launch') or {})
    return b.get('b') or b.get('block') or ((w.get('e') or {}).get('mint') or {}).get('block')


def buyers(moves, signer, dev=''):
    """[[wallet, blocks after the launch]], the fastest first. moves = [(from, to, blocks after the launch, transaction)]; signer = {transaction: who signed it}"""
    by, got = defaultdict(list), {}
    for f, to, n, h in moves:
        if int(f, 16) > 0 and int(to, 16) > 0x10000:         # (a mint is not a purchase)
            by[h].append((to, n))
    for h, L in by.items():
        s = signer.get(h)
        if s and s != dev and len({to for to, _ in L}) <= MANY and any(to == s for to, _ in L):
            got[s] = min(got.get(s, 1 << 60), L[0][1])
    return sorted(([a, n] for a, n in got.items()), key=lambda x: (x[1], x[0]))


def early(chain, token, block, dev=''):
    s = rpc.BLOCK_S[chain]
    L = rpc.logs(chain, block, block + int(FIRST_S / s), [rpc.TRANSFER], address=token, span=20_000 if chain == 'robinhood' else 5_000, workers=2, most=60_000)
    M = [('0x' + x['topics'][1][-40:], '0x' + x['topics'][2][-40:], int(x['blockNumber'], 16) - block, x['transactionHash']) for x in L if len(x['topics']) == 3 and int(x['data'][:66] or '0x0', 16)]
    H = sorted({m[3] for m in M})
    R = rpc.batch(chain, [('eth_getTransactionByHash', [h]) for h in H], size=60, workers=4, fast=chain == 'robinhood')
    if sum(1 for r in R if not r) > len(H) * .1:
        raise RuntimeError('transactions missing')
    return [[a, round(n * s, 1)] for a, n in buyers(M, {h: str((r or {}).get('from') or '').lower() for h, r in zip(H, R)}, str(dev or '').lower())][:MOST]


def run(robot, chain, state, rejected, work, now, log=print):
    """the book of this robot, with up to TURN tokens more. Whatever goes wrong costs only the lines between the tokens"""
    try:
        book = json.loads((Path(state) / f'cross_{robot}.json').read_text(encoding='utf-8'))['tokens']
    except (OSError, ValueError, KeyError, TypeError):
        book = {}
    on, left = {x['token']: x for x in rejected or [] if x.get('rk') != 'obs'}, TURN
    for t in on:
        w = (work.get('tokens') or {}).get(t) or {}
        if t in book:
            book[t]['at'] = int(now)
        elif left and born(w):
            left -= 1
            try:
                book[t] = {'s': on[t].get('sym') or '', 'at': int(now), 'w': early(chain, t, born(w), (w.get('map') or {}).get('dev'))}
                log(f'cross: {t} {len(book[t]["w"])} wallets in its first minute', flush=True)
            except Exception as e:  # noqa: BLE001
                log(f'cross: {t} not read ({str(e)[:80]})', flush=True)
    return {'version': 1, 'at': int(now), 'tokens': {t: x for t, x in book.items() if now - x['at'] < KEEP_S}}


def both(books, tokens):
    """only the wallets that are in two or more of these tokens: what goes with the page until the robots have read them all (api/_cross_seed.json)"""
    n = defaultdict(set)
    for t in tokens:
        for a, _ in (books.get(t) or {}).get('w') or []:
            n[a].add(t)
    return {t: [x for x in books[t]['w'] if len(n[x[0]]) > 1] for t in tokens if t in books}


if __name__ == '__main__':                          # python3 scripts/radar/cross.py: reads every refused token of the page now and writes the seed (~1 min)
    import subprocess
    import time
    import concurrent.futures as cf
    ROOT, now, books = Path(__file__).resolve().parents[2], time.time(), {}
    get = lambda f: json.loads(subprocess.run(['git', 'show', f'origin/nexora-radar-state:radar/{f}'], cwd=ROOT, capture_output=True, text=True, check=True).stdout)      # noqa: E731
    subprocess.run(['git', 'fetch', '-q', 'origin', 'nexora-radar-state:refs/remotes/origin/nexora-radar-state'], cwd=ROOT, check=True)
    TURN = 99
    import tempfile
    with tempfile.TemporaryDirectory() as d, cf.ThreadPoolExecutor(3) as ex:
        for b in ex.map(lambda q: run(q[0], q[1], d, get(q[0] + '.json')['rejected'], get(q[0] + '_work.json'), now), [('top10', 'robinhood'), ('base', 'base'), ('ink', 'ink')]):
            books.update(b['tokens'])
    out = both(books, list(books))
    (ROOT / 'api' / '_cross_seed.json').write_text(json.dumps({'at': int(now), 'tokens': {t: {'w': L} for t, L in sorted(out.items())}}, separators=(',', ':')) + '\n', encoding='utf-8')
    print(len(books), 'tokens read;', sum(1 for L in out.values() if L), 'tied;', len({x[0] for L in out.values() for x in L}), 'wallets in two or more')
