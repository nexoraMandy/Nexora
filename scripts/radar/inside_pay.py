#!/usr/bin/env python3
"""Money that travels inside a contract (27/12/2026).

The checks of the dev's side wallets (deep_dev.py, base_tokens.py) follow the ETH a wallet sends to another. A launch operation does not
send it that way: one transaction goes to a contract with the ETH, and the addresses that get it are only in the data of the transaction
(`0x24856bc3` with a list of commands, `disperseEther`...). No event is written, so nothing was seen: the wallet that was number 1 of the
site was paid like that, in the same transaction as the creator of the token, 13 blocks before the launch (0xa8ff8e01…, 18/12/2026):
seven new wallets at once, 0.01 ETH to the creator and 3.11 to the one that bought.

How it is read here: every address written in the data of a transaction that carries ETH, and of those only the ones whose balance went up
in that very block. An address that is only mentioned is not a payment, and neither is the fee of a service: in a transaction that also moves
tokens only a wallet that was new and empty counts, and in the others not a crumb beside what the wallet already had ($UPOCH, 27/12/2026: 0.001
ETH to a safe with 24.5).
The Robinhood chain asks two public nodes that keep old state; the Base node keeps about 28 days of it.
"""
import json
import sys
import threading
import time
import queue
import urllib.request
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import rpc  # noqa: E402

UA = {'Content-Type': 'application/json', 'User-Agent': 'nexora-research/0.1'}
# (node, questions per request, seconds between requests): they count requests, not questions (measured 27/12/2026)
OLD = (('https://rpc.nodeflare.app/robinhood/public', 100, .35), ('https://rpc.nodeflare.app/robinhood/public', 100, .35), ('https://robinhood.api.pocket.network', 50, 1.2))
DUST_WEI = 10 ** 13
PART = .05                    # of the tokens of one purchase: less than this is a commission (deep_dev.bought_for)
CRUMB = .01                   # of what the wallet already had: less than this is a fee
NAMES = 60                    # addresses in one transaction: more than this is a payroll or an airdrop, not a dev
MOVES = 400                   # blocks where one wallet moved in the window: more is not read
STATE_S = 90                  # one reading of old state gives up after this


class Unread(RuntimeError):
    """The nodes did not answer: nothing can be said, and the caller must not say it is clean."""


def named(data):
    """The addresses written in the data of a call: words with twelve empty bytes in front, also inside a call that carries another one."""
    d, out = (data or '')[2:].lower(), {}
    for first in (8, 16):                                     # after the selector, and after a second one inside it
        for i in range(first, len(d) - 63, 64):
            w = d[i:i + 64]
            if w[:24] == '0' * 24 and w[24:32] != '0' * 8 and w[-8:] != '0' * 8:      # not a number, not an offset, not a selector
                out['0x' + w[24:]] = 1
    return list(out)


def state(chain, asks, nodes=None):
    """[(nonce, balance)] of [(address, block, what)], as they were then. what: 'n' the nonce, 'b' the balance, 'nb' both (None = not asked). nodes: ask only these of OLD."""
    ask, calls = {'b': 'eth_getBalance', 'n': 'eth_getTransactionCount'}, []
    for a, b, w in asks:
        calls += [(ask[k], [a, hex(b)]) for k in w]
    got = rpc.batch(chain, calls, size=50, workers=6) if chain == 'base' else _old(calls, nodes)
    if any(r is None for r in got):
        raise Unread('old state unread')
    out, got = [], iter(got)
    for _, _, w in asks:
        v = {k: int(next(got), 16) for k in w}
        out.append((v.get('n'), v.get('b')))
    return out


def _old(calls, nodes=None):
    out, q, end = [None] * len(calls), queue.Queue(), time.time() + STATE_S
    for i in range(0, len(calls), 50):
        q.put(list(range(i, min(i + 50, len(calls)))))

    def run(url, size, gap):
        pace = gap
        while time.time() < end:
            try:
                ix = q.get_nowait()
                while len(ix) + 50 <= size and not q.empty():
                    ix = ix + q.get_nowait()
            except queue.Empty:
                if all(o is not None for o in out):
                    return
                time.sleep(.2)
                continue
            t = time.time()
            try:
                body = json.dumps([{'jsonrpc': '2.0', 'id': i, 'method': calls[i][0], 'params': calls[i][1]} for i in ix]).encode()
                got = rpc.many(json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA, data=body), timeout=12)))
                for x in got if isinstance(got, list) else ():
                    if x.get('result') is not None and x.get('id') in ix:
                        out[x['id']] = x['result']
            except Exception:  # noqa: BLE001     (429, timeouts: asked again)
                pass
            miss = [i for i in ix if out[i] is None]
            for i in range(0, len(miss), 50):
                q.put(miss[i:i + 50])
            pace = min(8, pace * 1.7) if miss else max(gap, pace * .9)
            time.sleep(max(0, min(end - time.time(), pace - (time.time() - t))))
    ts = [threading.Thread(target=run, args=x, daemon=True) for x in nodes or OLD]
    [t.start() for t in ts]
    [t.join() for t in ts]
    return out


def paid(chain, txs, only=None):
    """Rows [block, from, to, value, hash] of the ETH these transactions gave to addresses that are only in their data. txs = transactions as
    the node gives them. only: keep just the transactions that paid one of these wallets (what else they paid comes with it)."""
    look = []
    for x in txs:
        v, to, who = int(x.get('value') or '0x0', 16), (x.get('to') or '').lower(), x['from'].lower()
        if v < DUST_WEI or len(x.get('input') or '') < 74:
            continue
        names = [a for a in named(x['input']) if a not in (to, who)]
        if names and len(names) <= NAMES and (not only or any(a in only for a in names)):
            look.append((x, v, names))
    rc = rpc.batch(chain, [('eth_getTransactionReceipt', [x['hash']]) for x, _, _ in look], workers=4, fast=True) if look else []
    if any(r is None for r in rc):
        raise Unread('receipt missing')
    asks = sorted({(a, int(x['blockNumber'], 16) + d, 'b') for x, _, names in look for a in names for d in (-1, 0)})
    asks = [(a, b, 'nb') for a, b, _ in asks]
    was = dict(zip(((a, b) for a, b, _ in asks), state(chain, asks))) if asks else {}

    def up(a, b, trade):                                       # what it got in the block, or 0 when it is a fee
        (n, had), now = was[a, b - 1], was[a, b][1]
        fee = (n > 0 or had >= DUST_WEI) if trade else now - had < had * CRUMB and a not in (only or ())
        return 0 if fee else now - had
    out = []
    for (x, v, names), r in zip(look, rc):
        b, trade = int(x['blockNumber'], 16), any(g['topics'][:1] == [rpc.TRANSFER] for g in r['logs'])
        got = [(a, min(v, w)) for a in names if (w := up(a, b, trade)) >= DUST_WEI]
        if not only or any(a in only for a, _ in got):
            out += [[b, x['from'].lower(), a, hex(w), x['hash']] for a, w in got]
    return out


def moved(chain, wallets, lo, hi, dev=None, sent=None):
    """{wallet: blocks of [lo, hi] where it signed something, and for the dev also where ETH came in}. Its count of transactions and its balance are equal at the two ends of a
    stretch only when nothing happened in it, so the stretches that differ are cut until the block is found (as api/_scan_sends.cjs).
    sent = a dict to be told how many each one signed: the reading that stands for the whole window (deep_dev.quick), so here the two nodes must agree about the two ends."""
    wallets, out, what = sorted(set(wallets)), {}, lambda a: 'nb' if a == dev else 'n'
    asks = [(a, b, what(a)) for a in wallets for b in (max(0, lo - 1), hi)]
    ends = state(chain, asks)
    if sent is not None:
        if chain != 'base' and any(state(chain, asks, [x]) != ends for x in (OLD[0], OLD[-1])):
            raise Unread('the two nodes do not agree')
        sent.update({a: ends[2 * k + 1][0] - ends[2 * k][0] for k, a in enumerate(wallets)})
    todo = []
    for k, a in enumerate(wallets):
        s0, s1 = ends[2 * k], ends[2 * k + 1]
        out[a] = [] if s1[0] - s0[0] <= MOVES else None      # None = too busy to be the dev's: not read
        if out[a] is not None and s0 != s1:
            todo.append((a, max(0, lo - 1), s0, hi, s1))
    while todo:
        cut = 8 if len(todo) < 25 else 3
        marks = [sorted({b0 + (b1 - b0) * i // cut for i in range(1, cut)} - {b0, b1}) for _, b0, _, b1, _ in todo]
        got = iter(state(chain, [(t[0], m, what(t[0])) for t, ms in zip(todo, marks) for m in ms]) if any(marks) else [])
        nxt = []
        for (a, b0, s0, b1, s1), ms in zip(todo, marks):
            pts = [(b0, s0)] + [(m, next(got)) for m in ms] + [(b1, s1)]
            for (p, sp), (q, sq) in zip(pts, pts[1:]):
                if sp == sq or out[a] is None:
                    continue
                if q - p == 1:
                    out[a].append(q)
                else:
                    nxt.append((a, p, sp, q, sq))
            if out[a] is not None and len(out[a]) > 2 * MOVES:
                out[a] = None
        todo = [t for t in nxt if out[t[0]] is not None]
    return {a: sorted(b) if b is not None else None for a, b in out.items()}


def rows(chain, wallets, dev, lo, hi):
    """Every row of the window that has to do with these wallets: the ETH they sent, by themselves or inside a contract, and what the dev got."""
    direct, theirs, todev = blocks(chain, wallets, dev, lo, hi)
    return direct + paid(chain, theirs) + (paid(chain, todev, {dev}) if todev else [])


def blocks(chain, wallets, dev, lo, hi, whole=False):
    """(rows of the plain transfers, the transactions these wallets signed with ETH in them, the ones of others that name the dev).
    whole: nothing may be missing. Every transaction the nonce of a wallet counts has to be in the blocks found, or it is Unread."""
    sent = {} if whole else None
    at = moved(chain, wallets, lo, hi, dev, sent)
    if whole and any(v is None for v in at.values()):
        raise Unread('a wallet that moved too much')
    nums = sorted({b for v in at.values() for b in v or ()})
    got = rpc.batch(chain, [('eth_getBlockByNumber', [hex(b), True]) for b in nums], size=10, workers=4, fast=True)
    if any(b is None for b in got):
        raise Unread('blocks missing')
    mine, direct, theirs, todev = {a for a, v in at.items() if v is not None}, [], [], []
    if whole:
        signed, by = Counter(x['from'].lower() for k in got for x in k['transactions']), {int(k['number'], 16): k for k in got}
        for a in at:                                       # an EIP-7702 authorization spends a nonce without being a transaction of the wallet
            if signed[a] != sent[a] and not (signed[a] < sent[a] and any(x.get('type') == '0x4' for b in at[a] for x in by[b]['transactions'])):
                raise Unread('transactions missing')
    for n, k in zip(nums, got):
        for x in k['transactions']:
            f, t, v = x['from'].lower(), (x.get('to') or '').lower(), int(x.get('value') or '0x0', 16)
            if v < DUST_WEI or not t:
                continue
            if f in mine or t == dev:
                direct.append([n, f, t, x['value'], x['hash']])
            if f in mine:
                theirs.append(x)
            elif dev in mine and dev[2:] in (x.get('input') or '').lower():
                todev.append(x)
    return direct, theirs, todev


if __name__ == '__main__':                                    # inside_pay.py CHAIN WALLET LO HI: what is read of one wallet
    c, w, a, z = sys.argv[1], sys.argv[2].lower(), int(sys.argv[3]), int(sys.argv[4])
    t0 = time.time()
    for r in sorted(rows(c, [w], w, a, z)):
        print(r[0], r[1], '->', r[2], round(int(r[3], 16) / 1e18, 6), r[4])
    print(f'{time.time() - t0:.1f}s')
