"""What the DEX Screener liquidity does not show: the money really in the pool now, and who took liquidity out.

Owner, 22/12/2026 ("Corrigir o filtro"), after five Base tokens and one Robinhood token passed every check with an empty
pool: the dev added 7.5 ETH, took everything out 1 to 3 minutes later and moved on to the next token, while the public
quote went on showing US$ 30 to 45 thousand.

  1. Real money: the other side of the pool (ETH, USDG, WETH…), read on chain. V4: every position of the pool is added up
     from the ModifyLiquidity events and priced at the current tick; V2 / V3: the balance of the pool. The token's own side
     never counts. Under MIN_REAL_USD = POOL_MONEY_LOW.
  2. Any liquidity taken out of the pool by the dev or a wallet linked to the dev = DEV_REMOVED_LIQUIDITY, for good (the
     owner's rule for sales: one cent is enough). A migration (the same transaction puts it in another pool) is not one.
  3. The dev group still owns an unlocked position with 20% or more of the pool = DEV_CONTROLS_LIQUIDITY.
  4. A wallet of the group opened another pool and took half or more of its own liquidity out = LINKED_TO_RUG.
  5. The contract that launched the token takes liquidity of the pool out by itself and hands the money to the dev = DEV_AUTO_SALE, for good. $MK90
     (29/12/2026): it left orders to sell in 8 price ranges at the launch and, each time one was sold, sent the money to the dev: 0.753 WETH in 7 payments,
     with nothing leaving the wallet of the dev. The owner: "Acho que conta" (as a sale by the dev). Only positions of the launch contract itself, and only
     money that comes from it: nobody else can make a token look like this.
  6. The contract that launched the token also trades it, buying and selling for itself, and makes half or more of the trades = HOUSE_BOTS. $RUNNER, $FROSH
     and $MCAT (29/12/2026): 63%, 88% and 89% of the trades of three days were of the launch contract; the owner: "deveria ser motivo para remover ele".
     It has to be born with the token: a stranger who runs a robot on a good token cannot take it out. It may come back when people trade it.
  7. The robots that got part of the supply in the launch itself sold more of it than they bought = HOUSE_SOLD, for good, like any sale by the dev. $RUNNER
     (29/12/2026; the owner: "o dev tem supply em wallets laterais"): three contracts of the launch got 19.2% of the supply, sold 33.1% and bought 25.5%, and all
     the wallets that run them were opened with money of the wallet that opened the one of the launch. Robots that buy as much as they sell stay in rule 6.

What cannot be read is never a pass: Unread is raised and the token waits (POOL_UNREAD).
"""
import math
import time

import proof
import rpc
from keccak import keccak256, topic

MIN_REAL_USD = 1000
MIN_SHARE = 0.2
LOOKBACK_DAYS = 7              # other pools opened by the group: this long before the launch
MAX_WALLETS = 24               # wallets of the group read for other pools (the dev and its funder come first)
MAX_POOLS = 12
MAX_PAID = 8                   # wallets of the group asked for money of the launch contract (rule 5: the dev first)
MAX_AUTO = 40
SWAP_V4 = '0x40e9cecb9f5f1f1c5b9c97dec2917b7ee92e57ba5563708daca94dd84ad7112f'
HOUSE_DAYS, HOUSE_MIN, HOUSE_SHARE, HOUSE_SIDE, HOUSE_S = 3, 20, .5, .2, 2 * 3600      # rule 6: days read, trades to judge, its part of them, its smaller side, read again after
HOUSE_NET = .01                # rule 7: sold minus bought, in parts of the supply
MAX_TXS = 5000                 # PIPEDOG (23/12/2026): 2 601 withdrawals by its many liquidity providers
MODIFY = topic('ModifyLiquidity(bytes32,address,int24,int24,int256,bytes32)')
INIT = topic('Initialize(bytes32,address,address,uint24,int24,address,uint160,int24)')
BURN_V2 = topic('Burn(address,uint256,uint256,address)')
BURN_V3 = topic('Burn(address,int24,int24,uint128,uint256,uint256)')
MINT_V2 = topic('Mint(address,uint256,uint256)')
MINT_V3 = topic('Mint(address,address,int24,int24,uint128,uint256,uint256)')
ADDS = {MINT_V2, MINT_V3}
NATIVE = '0x' + '0' * 40
OWNER_OF, BALANCE_OF, DECIMALS = '0x6352211e', '0x70a08231', '0x313ce567'
TOKEN0, TOKEN1, EXTSLOAD, SLOT0 = '0x0dfe1681', '0xd21220a7', '0x1e2eaeaf', '0x3850c7bd'
VIA_ORDER = {'seed': 0, 'funder': 1, 'eth': 2, 'weth': 3, 'usdg': 3, 'quote': 3, 'sibling': 4, 'token': 5}


class Unread(Exception):
    """The chain did not answer: not a fault of the token, never a pass."""


def _signed(h, bits=256):
    v = int(h, 16)
    return v - (1 << bits) if v >> (bits - 1) else v


def modify(lg):
    d = lg['data'][2:]
    return {'pool': lg['topics'][1].lower(), 'by': rpc.unpad(lg['topics'][2]), 'lo': _signed(d[:64]), 'hi': _signed(d[64:128]),
            'delta': _signed(d[128:192]), 'salt': d[192:256], 'tx': lg['transactionHash'], 'block': int(lg['blockNumber'], 16)}


def positions(events):
    """(manager, salt, lower, upper) -> liquidity still in the pool."""
    out = {}
    for e in events:
        k = (e['by'], e['salt'], e['lo'], e['hi'])
        out[k] = out.get(k, 0) + e['delta']
    return {k: v for k, v in out.items() if v > 0}


def amounts(sqrt_price, pos):
    """(currency0, currency1) the positions hold at this price (Uniswap concentrated liquidity)."""
    a0 = a1 = 0.0
    p = sqrt_price / 2 ** 96
    for (_, _, lo, hi), liq in pos.items():
        s0, s1 = math.pow(1.0001, lo / 2), math.pow(1.0001, hi / 2)
        x = min(max(p, s0), s1)
        a0 += liq * (1 / x - 1 / s1)
        a1 += liq * (x - s0)
    return a0, a1


def _batch(chain, calls, what, fast=True):
    res = rpc.batch(chain, calls, workers=4, fast=fast) if calls else []
    if any(r is None for r in res):
        res = [r if r is not None else rpc.batch(chain, [c], tries=3)[0] for r, c in zip(res, calls)]
    if any(r is None for r in res):
        raise Unread(what)
    return res


def _view(chain, to, data):
    try:
        r = rpc.call(chain, 'eth_call', [{'to': to, 'data': data}, 'latest'], tries=3)
    except Exception as e:  # noqa: BLE001
        raise Unread(f'call {data[:10]}: {str(e)[:60]}') from e
    if not r or r == '0x':
        raise Unread(f'call {data[:10]} empty')
    return r


def _logs(chain, lo, head, topics, address):
    try:
        return rpc.logs(chain, lo, head, topics, address=address, span=10_000_000, workers=4)
    except Exception as e:  # noqa: BLE001
        raise Unread('logs: ' + str(e)[:80]) from e


def signers(chain, hashes):
    hashes = sorted(set(hashes))
    if len(hashes) > MAX_TXS:
        raise Unread('too many liquidity transactions')
    txs = _batch(chain, [('eth_getTransactionByHash', [h]) for h in hashes], 'liquidity transaction')
    return {h: t['from'].lower() for h, t in zip(hashes, txs)}


def moved_pool(receipt, token, pools):
    """True when the liquidity taken out went into another pool in the same transaction (launchpad graduation, range move)."""
    out = into = 0
    adds = False
    for lg in (receipt or {}).get('logs', []):
        t = lg.get('topics') or []
        if not t:
            continue
        if t[0] in ADDS or (t[0] == MODIFY and _signed(lg['data'][130:194]) > 0):
            adds = True
        if t[0] == rpc.TRANSFER and len(t) == 3 and lg['address'].lower() == token:
            v = int(lg['data'], 16) if lg['data'] not in ('0x', '') else 0
            if rpc.unpad(t[1]) in pools:
                out += v
            if rpc.unpad(t[2]) in pools or adds:
                into += v
    return adds and into >= 0.9 * out


def read(chain, token, pool, price_usd, start, head, manager, stable):
    """State of the token's pool: {'usd': real money, 'removals': [...], 'adders': {...}, 'pos': {...}}."""
    token, pool = token.lower(), pool.lower()
    if len(pool) == 66:
        init = _logs(chain, start, head, [INIT, pool], manager)
        ev = [modify(x) for x in _logs(chain, start, head, [MODIFY, pool], manager)]
        if not init:
            raise Unread('pool older than the launch or not found')
        c0, c1 = rpc.unpad(init[0]['topics'][2]), rpc.unpad(init[0]['topics'][3])
        if token not in (c0, c1):
            raise Unread('pool of another token')
        base = int.from_bytes(keccak256(bytes.fromhex(pool[2:]) + (6).to_bytes(32, 'big')), 'big')
        slot0 = int(_view(chain, manager, EXTSLOAD + hex(base)[2:].rjust(64, '0')), 16)
        sqrt_p = slot0 & ((1 << 160) - 1)
        pos = positions(ev)
        a = amounts(sqrt_p, pos)
        quote, raw = (c1, a[1]) if token == c0 else (c0, a[0])
        p = (sqrt_p / 2 ** 96) ** 2                        # currency1 per currency0, raw units
        per_token = p if token == c0 else (1 / p if p else 0)
        removals = [{'tx': e['tx'], 'block': e['block']} for e in ev if e['delta'] < 0]
        pools = {manager}
    else:
        c0, c1 = rpc.unpad(_view(chain, pool, TOKEN0)), rpc.unpad(_view(chain, pool, TOKEN1))
        quote = c1 if token == c0 else c0
        raw = int(_view(chain, quote, BALANCE_OF + rpc.pad(pool)[2:]), 16)
        ev, pos, pools = [], {}, {pool}
        try:                                               # V3: price at the current tick; V2 has no slot0: the two balances
            sq = int(rpc.call(chain, 'eth_call', [{'to': pool, 'data': SLOT0}, 'latest'], tries=2)[2:66], 16)
            p = (sq / 2 ** 96) ** 2
            per_token = p if token == c0 else (1 / p if p else 0)
        except Exception:  # noqa: BLE001
            mine = int(_view(chain, token, BALANCE_OF + rpc.pad(pool)[2:]), 16)
            per_token = raw / mine if mine else 0
        burns = _logs(chain, start, head, [BURN_V2], pool) + \
            [x for x in _logs(chain, start, head, [BURN_V3], pool) if int(x['data'][2:66], 16) > 0]
        removals = [{'tx': x['transactionHash'], 'block': int(x['blockNumber'], 16)} for x in burns]
    dec = 18 if quote == NATIVE else int(_view(chain, quote, DECIMALS), 16)
    if quote == stable:
        q_usd = 1.0
    elif per_token:
        tdec = int(_view(chain, token, DECIMALS), 16)
        q_usd = price_usd / (per_token * 10 ** (tdec - dec))
    else:
        q_usd = None
    return {'usd': raw / 10 ** dec * q_usd if q_usd else None, 'quote': quote, 'amount': raw / 10 ** dec, 'events': ev, 'pos': pos,
            'removals': removals, 'pools': pools}


def group_removed(chain, token, st, group):
    """Transactions of the group that took liquidity out of the pool of the token (rule 2)."""
    who = signers(chain, [r['tx'] for r in st['removals']])
    mine = {r['tx']: r['block'] for r in st['removals'] if who[r['tx']] in group}
    if not mine:
        return []
    rcs = _batch(chain, [('eth_getTransactionReceipt', [h]) for h in mine], 'removal receipt')
    return [{'tx': h, 'wallet': who[h], 'block': mine[h]} for h, rc in zip(mine, rcs) if not moved_pool(rc, token, st['pools'])]


def group_holds(chain, st, group):
    """Share of the pool in positions the group can still take out (V4: the owner of the position now, rule 3)."""
    total = sum(st['pos'].values())
    if not total:
        return 0.0
    big = sorted(((v, k) for k, v in st['pos'].items() if v / total >= 0.01), key=lambda x: -x[0])[:40]
    calls = [('eth_call', [{'to': k[0], 'data': OWNER_OF + k[1]}, 'latest']) for _, k in big]
    res = rpc.batch(chain, calls, workers=2, tries=2, fast=True) if calls else []      # a revert (not a position manager) = None
    return sum(v for (v, _), r in zip(big, res) if r and len(r) >= 66 and rpc.unpad(r[:66]) in group) / total


def linked_rugs(chain, token, members, start, head, manager, own_pool):
    """Other pools a wallet of the group opened and emptied (rule 4). members: {wallet: {'via': …}} or {wallet: hop}."""
    order = sorted(members, key=lambda a: VIA_ORDER.get((members[a] or {}).get('via') if isinstance(members[a], dict) else 'seed', 9))
    lo = max(0, start - int(LOOKBACK_DAYS * 86400 / rpc.BLOCK_S[chain]))
    posm = POSM[chain]
    found = {}
    order = order[:MAX_WALLETS]
    # Robinhood reads long ranges only with one wallet per query; Base takes the list (its windows are short)
    for ws in ([order] if chain == 'base' else [[w] for w in order]):
        for lg in _logs(chain, lo, head, [rpc.TRANSFER, rpc.pad(NATIVE), [rpc.pad(w) for w in ws] if len(ws) > 1 else rpc.pad(ws[0])], posm):
            found.setdefault(lg['transactionHash'], rpc.unpad(lg['topics'][2]))
    if not found:
        return []
    hashes = list(found)[:80]
    rcs = _batch(chain, [('eth_getTransactionReceipt', [h]) for h in hashes], 'position receipt')
    pools = {}
    for h, rc in zip(hashes, rcs):
        opened = {lg['topics'][1].lower() for lg in rc['logs'] if lg.get('topics') and lg['topics'][0] == INIT}
        for lg in rc['logs']:
            if lg.get('topics') and lg['topics'][0] == MODIFY:
                e = modify(lg)
                if e['pool'] in opened and e['pool'] != own_pool and e['delta'] > 0:
                    pools.setdefault(e['pool'], (found[h], e['block']))
    out = []
    for pid, (w, block) in list(pools.items())[:MAX_POOLS]:
        ev = [modify(x) for x in _logs(chain, block, head, [MODIFY, pid], manager)]
        who = signers(chain, [e['tx'] for e in ev][:MAX_TXS])
        put = sum(e['delta'] for e in ev if e['delta'] > 0 and who.get(e['tx']) == w)
        took = [e for e in ev if e['delta'] < 0 and who.get(e['tx']) == w]
        if put and -sum(e['delta'] for e in took) >= 0.5 * put:
            out.append({'wallet': w, 'pool': pid, 'tx': took[-1]['tx'], 'block': took[-1]['block']})
    return out


def quote_usd(pair):
    """The other side of a DEX Screener pair in US$ (None when it is not given). It can be old: read() has the last word."""
    try:
        q, usd, native = float(pair['liquidity']['quote']), float(pair['priceUsd']), float(pair['priceNative'])
        return round(q * usd / native, 2) if native > 0 else None
    except (KeyError, TypeError, ValueError):
        return None


def auto_sales(chain, st, mint, group, start, head, coins):
    """Rule 5: [{tx, block, by, wallet, asset, raw}], the money of liquidity taken out by the launch contract that went to the dev group. A V4 pool only.
    coins: WETH and the dollars of the chain (the coin of the pool is added). Fees do not count (nothing is taken out), nor a move to another pool."""
    born = {e['by'] for e in st['events'] if e['tx'] == mint.get('tx') and e['delta'] > 0} - {POSM.get(chain)} - set(group)
    took = {e['tx']: e['block'] for e in st['events'] if e['delta'] < 0 and e['by'] in born}
    if not took:
        return []
    who = ([mint['signer']] + sorted(set(group) - {mint['signer']}))[:MAX_PAID]
    lists = [who] if chain == 'base' and len(who) > 1 else [[w] for w in who]      # Robinhood reads long ranges only with one wallet per query
    got = []
    for by in sorted(born):
        for asset in dict.fromkeys([*coins, *([st['quote']] if st['quote'] != NATIVE else [])]):
            for ws in lists:
                for lg in _logs(chain, start, head, [rpc.TRANSFER, rpc.pad(by), [rpc.pad(w) for w in ws] if len(ws) > 1 else rpc.pad(ws[0])], asset):
                    if lg['transactionHash'] in took:
                        got.append({'tx': lg['transactionHash'], 'block': took[lg['transactionHash']], 'by': by, 'wallet': rpc.unpad(lg['topics'][2]), 'asset': asset, 'raw': str(int(lg['data'], 16))})
    if not got and st['quote'] == NATIVE:                  # paid in ETH itself: no event says it, the balance of the dev does
        got = _paid_eth(chain, took, sorted(born)[0], mint['signer'])
    hashes = sorted({g['tx'] for g in got})[:MAX_AUTO]
    moved = {h for h, rc in zip(hashes, _batch(chain, [('eth_getTransactionReceipt', [h]) for h in hashes], 'automatic sale')) if _adds(rc)}
    return sorted((g for g in got if g['tx'] in hashes and g['tx'] not in moved), key=lambda g: g['block'])


def _adds(receipt):
    """Liquidity went in somewhere in the same transaction: a graduation or a move, not a sale."""
    return any((lg.get('topics') or [None])[0] in ADDS or ((lg.get('topics') or [None])[0] == MODIFY and modify(lg)['delta'] > 0) for lg in receipt['logs'])


def _paid_eth(chain, took, by, dev):
    """In two or more of these blocks the ETH of the dev went up, and it was not the dev who signed."""
    import inside_pay
    last = sorted(took.items(), key=lambda x: -x[1])[:6]
    signed = signers(chain, [h for h, _ in last])
    last = [(h, b) for h, b in last if signed[h] != dev]
    if len(last) < 2:
        return []
    try:
        was = inside_pay.state(chain, [(dev, b + d, 'b') for _, b in last for d in (-1, 0)])
    except inside_pay.Unread as e:
        raise Unread('balance of the dev') from e
    up = [(h, b, was[2 * i + 1][1] - was[2 * i][1]) for i, (h, b) in enumerate(last)]
    up = [x for x in up if x[2] >= inside_pay.DUST_WEI]
    return [{'tx': h, 'block': b, 'by': by, 'wallet': dev, 'asset': NATIVE, 'raw': str(v)} for h, b, v in up] if len(up) > 1 else []


def crowd(chain, token, pool, mint, head, manager):
    """Who traded the token in the last HOUSE_DAYS: {n trades, p people, w the token is older than those days, a the launch contract that trades for itself, h its trades, hb its buys, at}. The trader is who
    ends the transaction with more or less of the token, never who signs it."""
    lo = max(mint['block'], head - int(HOUSE_DAYS * 86400 / rpc.BLOCK_S[chain]))
    v4 = len(pool) == 66
    side, ok = manager if v4 else pool, {lg['transactionHash'] for lg in _logs(chain, lo, head, [SWAP_V4, pool], manager)} if v4 else None
    per = {}
    for lg in _logs(chain, lo, head, [rpc.TRANSFER], token):
        h = lg['transactionHash']
        if len(lg['topics']) != 3 or lg['data'] in ('0x', '') or ok is not None and h not in ok:
            continue
        v, d = int(lg['data'], 16), per.setdefault(h, {})
        for a, x in ((rpc.unpad(lg['topics'][1]), -v), (rpc.unpad(lg['topics'][2]), v)):
            d[a] = d.get(a, 0) + x
    n, trades, buys = 0, {}, {}
    for d in per.values():
        went = d.pop(side, 0)
        who = [(abs(v), a) for a, v in d.items() if v and went and (v > 0) != (went > 0) and a != NATIVE]
        if who:
            a = max(who)[1]
            n, trades[a], buys[a] = n + 1, trades.get(a, 0) + 1, buys.get(a, 0) + (d[a] > 0)
    out = {'n': n, 'p': len(trades), 'w': int(lo > mint['block']), 'a': None, 'h': 0, 'hb': 0, 'at': int(time.time())}
    big = [a for a in sorted(trades, key=lambda a: -trades[a])[:3] if trades[a] * 5 >= n and a != token]
    if big:
        born = str(_batch(chain, [('eth_getTransactionReceipt', [mint['tx']])], 'launch')[0]['logs'])
        code = _batch(chain, [('eth_getCode', [a, 'latest']) for a in big], 'who trades it')
        for a, c in zip(big, code):
            if len(c) > 60 and a[2:] in born:              # a contract (a wallet with code of its own, EIP-7702, is short), there since the launch
                out.update(a=a, h=trades[a], hb=buys[a], p=len(trades) - 1)
                break
    return out


def house(c):
    """rule 6 over what `crowd` read"""
    return c['n'] >= HOUSE_MIN and c['h'] >= HOUSE_SHARE * c['n'] and min(c['hb'], c['h'] - c['hb']) >= HOUSE_SIDE * c['h']


def own_trades(chain, token, quote, pool, mint, head, manager):
    """Rule 7: what the contracts that kept some of the token in the launch transaction bought and sold in the pool since then: {own: {contract: [bought, sold, its last sale, the
    block of it]}, got, buy, sell} in parts of the supply. A V4 pool only: there the swap says who made it."""
    if len(pool) != 66:
        return {}
    rc = _batch(chain, [('eth_getTransactionReceipt', [mint['tx']])], 'launch')[0]
    pms = {manager} if isinstance(manager, str) else set(manager)
    kept, supply = {}, 0
    for lg in rc['logs']:
        if lg['address'].lower() == token and lg['topics'][0] == rpc.TRANSFER and len(lg['topics']) == 3 and lg['data'] not in ('0x', ''):
            a, b, v = rpc.unpad(lg['topics'][1]), rpc.unpad(lg['topics'][2]), int(lg['data'], 16)
            supply += v if a == NATIVE else 0
            kept[a], kept[b] = kept.get(a, 0) - v, kept.get(b, 0) + v
    own = sorted(a for a, v in kept.items() if supply and v * 1000 >= supply and a not in pms and a not in (NATIVE, token))
    code = _batch(chain, [('eth_getCode', [a, 'latest']) for a in own], 'who got it in the launch') if own else []
    own, first = [a for a, c in zip(own, code) if len(c) > 60], int(token, 16) < int(quote, 16)      # which side of the pool is the token
    buy = sell = 0
    who = {}
    for a in own:
        rows, b, s, last = _logs(chain, mint['block'], head, [SWAP_V4, pool, rpc.pad(a)], manager), 0, 0, None
        for lg in rows:
            v = _signed(lg['data'][2:66] if first else lg['data'][66:130])                                             # what the one who made the swap got (+) or gave (-) of the token
            b, s, last = b + max(0, v), s + max(0, -v), lg if v < 0 else last
        if rows:
            who[a] = [round(b / supply, 6), round(s / supply, 6), last and last['transactionHash'], last and int(last['blockNumber'], 16)]
        buy, sell = buy + b, sell + s
    return {'own': who, 'got': round(sum(kept[a] for a in who) / supply, 4), 'buy': round(buy / supply, 4), 'sell': round(sell / supply, 4)} if who else {}


def sold_own(c):
    """rule 7 over what `own_trades` read"""
    return bool(c) and c.get('sell', 0) - c.get('buy', 0) >= HOUSE_NET


def new_removals(chain, token, pool, lo, head, manager, group):
    """Liquidity the group took out of the pool in [lo, head] (the live watch)."""
    if len(pool) == 66:
        rows = [modify(x) for x in _logs(chain, lo, head, [MODIFY, pool], manager)]
        rows, pools = [{'tx': e['tx'], 'block': e['block']} for e in rows if e['delta'] < 0], {manager} if isinstance(manager, str) else set(manager)
    else:
        lgs = _logs(chain, lo, head, [BURN_V2], pool) + [x for x in _logs(chain, lo, head, [BURN_V3], pool) if int(x['data'][2:66], 16) > 0]
        rows, pools = [{'tx': x['transactionHash'], 'block': int(x['blockNumber'], 16)} for x in lgs], {pool}
    return group_removed(chain, token, {'removals': rows, 'pools': pools}, group) if rows else []


def gate_check(chain, token, pool, price_usd, entry, head, manager, stable):
    """Rules 1 to 3 for the hard gate. Fills entry['lp'] (kept in the cache) and returns the reasons."""
    lp = entry.setdefault('lp', {})
    lp['pool'] = pool.lower()
    if lp.get('out'):                                      # taken out once = out for good
        return ['DEV_REMOVED_LIQUIDITY']
    if lp.get('auto'):
        return ['DEV_AUTO_SALE']
    if sold_own(lp.get('own')):
        return ['HOUSE_SOLD']
    group = set((entry.get('scan') or {}).get('cluster') or {}) | set((entry.get('deep') or {}).get('members') or {})
    try:
        st = read(chain, token, pool, price_usd or 0, max(0, entry['mint']['block'] - 3000), head, manager, stable)
        out = group_removed(chain, token, st, group) if st['removals'] else []
        holds = group_holds(chain, st, group) if not out else 0
        auto = auto_sales(chain, st, entry['mint'], group, entry['mint']['block'], head, proof.ASSETS[chain]) if not out and entry['mint'].get('signer') else []
        last = lp.get('crowd') or {'at': 0}
        if entry['mint'].get('tx') and time.time() - last['at'] >= HOUSE_S:
            try:
                last = crowd(chain, token, lp['pool'], entry['mint'], head, manager)
                own = own_trades(chain, token, st['quote'], lp['pool'], entry['mint'], head, manager) if last['a'] else {}
                lp['crowd'] = last
                lp.pop('own', None)
                if own:
                    lp['own'] = own
            except Unread:
                if time.time() - last['at'] > 86400:       # the last reading stands for a day
                    raise
    except Unread as e:
        lp['why'] = str(e)[:100]
        return ['POOL_UNREAD']
    lp.pop('why', None)
    lp.update(usd=round(st['usd'], 2) if st['usd'] is not None else None, at=int(time.time()), q=st['quote'])
    reasons = []
    if out:
        lp['out'] = out[:5]
        reasons.append('DEV_REMOVED_LIQUIDITY')
    if auto:
        lp['auto'] = auto[-MAX_AUTO:]
        reasons.append('DEV_AUTO_SALE')
    if sold_own(lp.get('own')):
        reasons.append('HOUSE_SOLD')
    if last.get('n') and house(last):
        reasons.append('HOUSE_BOTS')
    if holds >= MIN_SHARE:
        reasons.append('DEV_CONTROLS_LIQUIDITY')
    if st['usd'] is not None and st['usd'] < MIN_REAL_USD or st['usd'] is None and not st['amount']:
        reasons.append('POOL_MONEY_LOW')
    return reasons


def deep_check(chain, token, entry, members, head, manager):
    """Rules 2 and 4 with the wallets linked to the dev: rows in the shape of deep_dev's `sold` (via 'lp' or 'rug').
    Raises Unread."""
    pool, start = (entry.get('lp') or {}).get('pool'), entry['mint']['block']
    if not pool:
        return []
    out = new_removals(chain, token, pool, max(0, start - 3000), head, manager, set(members))
    if out:
        return [{'wallet': x['wallet'], 'via': 'lp', 'tx': x['tx'], 'block': x['block'], 'raw': '0'} for x in out]
    return [{'wallet': x['wallet'], 'via': 'rug', 'tx': x['tx'], 'block': x['block'], 'raw': '0', 'pool': x['pool']}
            for x in linked_rugs(chain, token, members, start, head, manager, pool)]


POSM = {'robinhood': '0x58daec3116aae6d93017baaea7749052e8a04fa7', 'base': '0x7c5f5a4bbd8fd63184577525326123b519429bdc'}
