"""A wallet is only linked to the dev when something really went from one to the other.
    python3 scripts/radar/proof.py [FOLDER of the state branch, with radar/*_work.json]      (reads every link of the three robots again)
Exit 1 when something false was taken for true by the reading of today (a link marked `ok`, or a map with `rd`); what an older reading left is only said: the robots read it again
by themselves. It runs at the end of every run of the workflow radar-wallets, so a false link turns that run red and GitHub writes to the owner of the repository.
29/12/2026, the owner, after the map of $HYDRA showed two side wallets that were not the dev's: "Corrija e adicione verificação para não cometer mais esse erro".
Address poisoning: anybody can make a token write "the dev sent 0 to X" (transferFrom of zero needs no permission), with X made to look like a wallet the dev really paid (same first
and last letters), so that he copies the wrong one from his history. The same transaction carries a fake token with the amount of the real payment. 8 wallets like that were in the
groups of 4 of the 26 Base tokens. One of them selling the token would have thrown it out as "a side wallet of the dev sold".
Three barriers: 1. rpc.logs and L.logs (api/_scan_lib.cjs) never hand over an empty transfer; 2. `proven` asks the receipt of every link for a transfer above zero, of the token or of a
known money (never of whatever contract is in the transaction), before the link is believed, and drops who came in through a link that is false; 3. this file, run on what the robots keep."""
import json
import sys
from collections import Counter
from pathlib import Path

import rpc

MONEY = ('weth', 'usdg', 'quote')                 # links made of money sent: WETH, the dollar of the chain, the coin the pool is paired with
LINKS = MONEY + ('token',)                        # every link that comes from a token transfer (the ones of ETH are read in the blocks: nobody can write them for somebody else)
ASSETS = {'robinhood': ('0x0bd7d308f8e1639fab988df18a8011f41eacad73', '0x5fc5360d0400a0fd4f2af552add042d716f1d168'),
          'base': ('0x4200000000000000000000000000000000000006', '0x833589fcd6edb6e08f4c7c32d4f71b54bda02913'),
          'ink': ('0x4200000000000000000000000000000000000006', '0x2d270e6886d130d724215a266106e6832161eaed', '0xe343167631d89b6ffc58b88d6b7fb0228795491d',
                  '0x0200c29006150606b650577bbe7b6248f58470c1', '0xf1815bd50389c46847f0bda824ec8da914045d14')}


def alike(a, b):
    """Two addresses made to be mistaken for each other: the same first 3 and last 4 letters (one pair in 268 million by chance)."""
    return a != b and a[2:5] == b[2:5] and a[-4:] == b[-4:]


def copies(amounts):
    """{address: what went between it and the dev} -> the ones that look like another one that moved more: the fakes of the real ones."""
    return {a for a, v in amounts.items() if any(alike(a, b) and w > v for b, w in amounts.items())}


def paid(receipt, m, to, token, money):
    """Does this transaction really give `to` what the link says?"""
    good = {token} if m.get('via') == 'token' else set(money)
    signed = (receipt.get('from') or '').lower() == m.get('from')      # the token can be bought for it: it comes from the pool, in a transaction the group signed
    for lg in receipt.get('logs') or []:
        t = lg.get('topics') or []
        if len(t) == 3 and t[0] == rpc.TRANSFER and not rpc.empty(lg) and lg['address'].lower() in good and rpc.unpad(t[2]) == to:
            if rpc.unpad(t[1]) == m.get('from') or (m.get('via') == 'token' and signed):
                return True
    return False


def proven(chain, token, members, quote=None):
    """The members whose link is true. A proven one is marked (`ok`) and never asked again; one whose receipt did not come stays, and is asked at the next check."""
    todo = [a for a, m in members.items() if m.get('via') in LINKS and m.get('tx') and not m.get('ok')]
    if not todo:
        return dict(members)
    money = set(ASSETS[chain]) | ({quote} if quote else set())
    hashes = sorted({members[a]['tx'].split(':')[0] for a in todo})
    got = dict(zip(hashes, rpc.batch(chain, [('eth_getTransactionReceipt', [h]) for h in hashes], workers=4, fast=True)))
    out = {a: dict(m) for a, m in members.items()}
    for a in todo:
        rc = got[members[a]['tx'].split(':')[0]]
        if rc is None:
            continue
        if paid(rc, members[a], a, token, money):
            out[a]['ok'] = 1
        else:
            out.pop(a)
    return rooted(members, out)


def clean(chain, token, entry):
    """The group an older reading left, without who has no proof: every reading of a token starts here (token_gate.dev_check), so the pool check, the map and the hands never see
    a false one, even when the token is refused before the deep check."""
    d = entry.get('deep') or {}
    if isinstance(d.get('members'), dict) and d.get('status') != 'SOLD':
        good = proven(chain, token, d['members'], (entry.get('lp') or {}).get('q'))
        if good != d['members']:
            entry['deep'] = {**d, 'members': good, **({'linked': sum(m.get('via') != 'seed' and not (m.get('up') and m['via'] == 'sibling') for m in good.values())} if set(good) != set(d['members']) else {})}
    return entry


def rooted(before, out):
    """And who came in through a wallet that is out."""
    while True:
        gone = [a for a, m in out.items() if m.get('via') != 'seed' and m.get('from') in before and m.get('from') not in out]
        if not gone:
            return out
        for a in gone:
            out.pop(a)


def nothing(e):
    """An event of a map that says something moved, with every amount at zero. (A launch can be free.)"""
    size = [e[k] for k in ('amt', 'pct', 'eth') if e.get(k) is not None]
    return e.get('k') != 'launch' and bool(size) and not any(size)


def shown(m):
    """What a map of the dev says that cannot be true: a move of nothing, or a side wallet that is the copy of another one. It does not use `paid`: a mistake there shows here."""
    side = [s['a'] for s in m.get('side') or [] if s.get('a')]
    bad = [(a, 'copy of ' + b) for a in side for b in side if a > b and alike(a, b)]
    return bad + [(e.get('a'), 'nothing went: ' + str(e.get('k'))) for e in m.get('events') or [] if nothing(e)]


def audit(folder):
    """([(chain, symbol, token, wallet, how, believed)], links read): the links the robots keep that have no proof and what the maps say that is not true. believed = by the
    reading of today."""
    bad, n = [], 0
    for name, chain in (('top10', 'robinhood'), ('base', 'base'), ('ink', 'ink')):
        path = Path(folder) / 'radar' / f'{name}_work.json'
        if not path.exists():
            continue
        for tok, w in (json.loads(path.read_text()).get('tokens') or {}).items():
            e = w.get('e') or {}
            members = (e.get('deep') or {}).get('members') or {}
            if not isinstance(members, dict):
                continue
            sym = w.get('sym') or (w.get('row') or {}).get('symbol')
            said = {a for a, m in members.items() if isinstance(m, dict) and m.get('ok')}
            members = {a: {k: v for k, v in m.items() if k != 'ok'} for a, m in members.items() if isinstance(m, dict)}      # asked again, whatever they say of themselves
            good = proven(chain, tok, members, (e.get('lp') or {}).get('q'))
            n += sum(m.get('via') in LINKS for m in members.values())
            bad += [(chain, sym, tok, a, members[a].get('via'), a in said) for a in members if a not in good]
            mp = w.get('map') or {}
            bad += [(chain, sym, tok, a, how, bool(mp.get('rd'))) for a, how in shown(mp)]
    return bad, n


if __name__ == '__main__':
    wrong, read = audit(sys.argv[1] if len(sys.argv) > 1 else '.')
    for (chain_, sym_, tok_, how_, new), k in Counter((c, s, t, h, b) for c, s, t, _, h, b in wrong).items():
        print('NO PROOF   ' if new else 'old reading', chain_, sym_, tok_, how_, f'({k}x)', *([a for c, s, t, a, h, b in wrong if (c, t, h, b) == (chain_, tok_, how_, True)][:5]))
    print(f'{read} links read, {len(wrong)} without proof, {sum(x[-1] for x in wrong)} of the reading of today')
    sys.exit(1 if any(x[-1] for x in wrong) else 0)
