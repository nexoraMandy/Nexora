"""The wallets behind a rejected token (28/12/2026, the owner, about the rejected ones on the map: "já vê a possibilidade de colocar as wallets junto também. Pra elas ficar salvas").

Only what the robots already read: who launched it, who the dev fed, who sold, the group that holds it and who gave them their first money. Each robot writes them beside the
token it refused (`wl` in top10.json, base.json and ink.json) and keeps them in a book of its own (radar/behind_<robot>.json), so that a wallet of a refused token is
recognised when it is behind another one, also after the first has left the page. Nothing is said about who a person is: an address is not a person."""
import json
import re
from collections import Counter
from pathlib import Path

ADDRESS = re.compile(r'0x[0-9a-f]{40}|[1-9A-HJ-NP-Za-km-z]{32,44}')      # of the EVM networks or of Solana
SENT = 24                                          # wallets of a token that go to the page (the map draws 22 and says how many are left)
KEPT = 40                                          # of each token in the book
BOOK = 600                                         # tokens in each book
BOOKS = ('top10', 'base', 'ink', 'sol')
# a refusal that is about what wallets did. Lack of volume, a fall or a website that is gone says nothing about the wallets, and they do not go to the book
ABOUT = {'DEV_SOLD', 'DEV_AUTO_SALE', 'HOUSE_SOLD', 'DEV_SIDE_WALLET_SOLD', 'DEV_SIBLING_SOLD', 'DEV_SAME_HAND', 'LINKED_TO_RUG', 'DEV_REMOVED_LIQUIDITY', 'WALLET_FARM', 'DEV_HOLDS_SUPPLY', 'GROUP_HOLDS_SUPPLY',
         'ONE_PAYER_HOLDS_SUPPLY', 'SNIPER_HOLDS_SUPPLY', 'HONEYPOT', 'CANNOT_SELL_ALL', 'WALLETS_BLOCKED'}
HELD = {'DEV_HOLDS_SUPPLY', 'GROUP_HOLDS_SUPPLY', 'ONE_PAYER_HOLDS_SUPPLY', 'SNIPER_HOLDS_SUPPLY'}      # true while they hold it: a token refused for this alone may come back


def low(a):
    """an address in the one way it is written here: small letters on the EVM networks; on Solana a capital letter is another address"""
    a = str(a or '')
    return a.lower() if a[:2].lower() == '0x' else a


RANK = {'p': 0, 'd': 1, 'g': 3, 's': 4, 'f': 5}


def wallets(w, pay=None):
    """[[address, role, % of the supply it holds or None, 1 if it sold]], the ones that say most first. p = gave the others their first money, d = launched it, g = of the group
    that holds it, s = fed by the dev, f = paid the dev"""
    m, deep, hd, L = w.get('map') or {}, ((w.get('e') or {}).get('deep') or {}), w.get('hd') or {}, {}

    def put(a, role, pct=None, sold=0):
        a = low(a)
        if not ADDRESS.fullmatch(a) or a[:2] == '0x' and int(a, 16) < 0x10000:
            return
        x = L.setdefault(a, [a, role, None, 0])
        if RANK[role] < RANK[x[1]]:
            x[1] = role
        if isinstance(pct, (int, float)):
            x[2] = round(pct, 2)
        x[3] = x[3] or (1 if sold else 0)

    ev = m.get('events') or []
    put(m.get('dev') or w.get('dev'), 'd', (m.get('now') or {}).get('pct'), any(e.get('k') == 'sell' for e in ev))
    for a, x in (deep.get('members') or {}).items():
        if not ((x or {}).get('up') and x.get('via') == 'sibling'):      # it comes from `side`, below, when it has to do with the token (deep_dev.quiet)
            put(a, 'f' if (x or {}).get('via') == 'funder' else 's')
    for s in m.get('side') or []:
        put(s.get('a'), 'f' if s.get('via') == 'funder' else 's', s.get('pct'))
    for a in [e.get('a') for e in ev if e.get('k') == 'side_sell'] + [s.get('wallet') for s in deep.get('sold') or [] if isinstance(s, dict) and s.get('via') != 'hand']:
        put(a, L[low(a)][1] if low(a) in L else 's', None, 1)
    if hd.get('lv') in ('alert', 'refuse'):                # a common suspicion never leaves the robot (hands.py)
        W, fed = hd.get('w') or [], Counter()
        for x in hd.get('it') or []:
            mine = [W[i] for i in x['ix'] if 0 <= i < len(W)] if 'ix' in x else W
            for a in mine:
                x.get('k') == 'DEV_GROUP' and a in L or put(a, 's' if x.get('k') == 'DEV_GROUP' else 'g')
            if x.get('k') == 'PAYER' or 'payer' in (x.get('how') or []):
                fed.update(p for p in ((pay or {}).get(a) for a in mine) if p)
        if fed and fed.most_common(1)[0][1] >= 3:
            put(fed.most_common(1)[0][0], 'p')
    return sorted(L.values(), key=lambda x: (RANK[x[1]] if not x[3] else min(2, RANK[x[1]]), -(x[2] or 0), x[0]))


def dev_of(w):
    return low((w.get('map') or {}).get('dev') or (w.get('g') or {}).get('dev') or (w.get('e') or {}).get('dev') or w.get('dev') or '')


def right(w):
    """A sale of the dev himself is not "a side wallet of the dev sold" (28/12/2026: the live watch called every sale that, and five tokens of the page said it). Only where the
    sellers were read, and none of them is another wallet. Changes w['why']; says whether it did"""
    why, dev = list(w.get('why') or []), dev_of(w)
    if 'DEV_SIDE_WALLET_SOLD' not in why or not dev:
        return False
    ev = (w.get('map') or {}).get('events') or []
    who = {low(s.get('wallet')) for s in ((w.get('e') or {}).get('deep') or {}).get('sold') or [] if isinstance(s, dict) and s.get('via') not in ('lp', 'rug', 'hand')}
    who |= {low(e.get('a')) for e in ev if e.get('k') == 'side_sell'} | ({dev} if any(e.get('k') == 'sell' for e in ev) else set())
    if who - {''} != {dev}:
        return False
    w['why'] = list(dict.fromkeys('DEV_SOLD' if c == 'DEV_SIDE_WALLET_SOLD' else c for c in why))
    return True


def right_all(work):
    """the same over what a robot keeps, and over the entries and exits it already told"""
    done = {t for t, w in work['tokens'].items() if right(w)}
    for e in work.get('events') or []:
        w = work['tokens'].get(e.get('token'))
        if w and 'DEV_SIDE_WALLET_SOLD' in (e.get('why') or []) and 'DEV_SOLD' in (w.get('why') or []) and 'DEV_SIDE_WALLET_SOLD' not in w['why']:
            e['why'] = list(dict.fromkeys('DEV_SOLD' if c == 'DEV_SIDE_WALLET_SOLD' else c for c in e['why']))
    return done


def sale(v, w):
    """the reason of a sale that the live watch saw"""
    code = v.get('reason') or 'DEV_SIDE_WALLET_SOLD'
    return 'DEV_SOLD' if code == 'DEV_SIDE_WALLET_SOLD' and v.get('wallet') and low(v['wallet']) == dev_of(w) else code


def read(state):
    """every book, of the robots: {robot: {token: {...}}}"""
    out = {}
    for b in BOOKS:
        try:
            out[b] = json.loads((Path(state) / f'behind_{b}.json').read_text(encoding='utf-8'))['tokens']
        except (OSError, ValueError, KeyError, TypeError):
            out[b] = {}
    return out


def note(book, token, sym, why, at, L):
    """a refused token goes into the book, or is brought up to date there. What the wallets did is never taken back by a later reading that saw less"""
    if not set(why or []) & ABOUT:
        return
    old = {x[0]: x for x in (book.get(token) or {}).get('w') or []}
    keep = {x[0]: x[:2] + [x[3]] for x in L if x[3] or x[1] in 'pdg'}
    for a, x in old.items():
        keep[a] = [a, keep[a][1], keep[a][2] or x[2]] if a in keep else x
    if keep:
        book[token] = {'s': sym, 'at': int(at), 'why': sorted(set(why) & ABOUT), 'w': sorted(keep.values(), key=lambda x: (-x[2], RANK[x[1]], x[0]))[:KEPT]}


def forget(book, tokens):
    """A token that was refused and is good again (29/12/2026: $INKAT, $EQUI, $QWO and $BV had been refused by a wrong count, and their devs stayed in the book). Refused by mistake:
    its line goes, with everybody in it. The group that held too much of it and left (`hl`, hands.py) did hold it: the group stays, the dev goes, and the token is no longer told as a
    refused one (`ok`)."""
    for t in [t for t in book if (tokens.get(t) or {}).get('st') == 'CLEAN' and not book[t].get('ok')]:
        x, w = book[t], tokens[t]
        if (w.get('hd') or {}).get('lv') == 'refuse':        # still held: it is on its way out
            continue
        W = [a for a in x['w'] if a[1] in 'pg'] if w.get('hl') and set(x['why']) <= HELD else []
        if W:
            book[t] = {**x, 'w': W, 'ok': 1}
        else:
            del book[t]


def also(books, token):
    """{wallet: [symbols of the other refused tokens it is behind]}"""
    out = {}
    for b in books.values():
        for t, x in b.items():
            if t != token and not x.get('ok'):
                for a in x.get('w') or []:
                    s = out.setdefault(a[0], [])
                    x['s'] in s or s.append(x['s'])
    return out


def add(robot, state, rejected, work):
    """writes `wl` (and `wn` when there are more) beside each refused token of the public list, and brings the book of this robot up to date. Returns the book."""
    books = read(state)
    book, L = books[robot], {}
    forget(book, work['tokens'])
    for x in rejected:
        if x.get('rk') != 'obs':
            L[x['token']] = wallets(work['tokens'][x['token']], work.get('pay'))
            note(book, x['token'], x['sym'], work['tokens'][x['token']].get('why') or x['why'], x['rj'], L[x['token']])
    for x in rejected:
        W = L.get(x['token'])
        if W:
            seen = also(books, x['token'])
            x['wl'] = [[*a, seen[a[0]][:3]] if a[0] in seen else a for a in W[:SENT]]
            if len(W) > SENT:
                x['wn'] = len(W)
    return dict(sorted(book.items(), key=lambda q: -q[1]['at'])[:BOOK])
