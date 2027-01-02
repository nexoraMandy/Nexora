"""The tokens of Solana: the same hard gate as the other networks (token_gate.py), with what Solana has of its own (01/01/2027).

    NEXORA_CACHE=PASTA python3 scripts/radar/sol_tokens.py            finds, filters and writes data/nexora_token_radar_sol.json and data/nexora_dev_maps_sol.json
    NEXORA_CACHE=PASTA python3 scripts/radar/sol_tokens.py TOKEN …     reads these and prints what was found (writes nothing)

The rules are the ones of the site, in the same order of cost. Data that did not come is a failure, never a pass:
  1 market      token_gate.market_reasons: value, liquidity, volume, trades, falls (DEX Screener)
  2 contract    the mint account itself: who can make more, freeze, tax, take back or stop transfers. Nobody has to be trusted for this: it is written there
  3 dev         who signed the birth of the token and who the launchpad names as its creator. One cent sold, by him or by a wallet tied to him (money of the launch, token handed over),
                and the token is out for good
  4 pool        the real money on the other side, and who can take it out
  5 people      the last trades of the pool: how many different wallets sold and traded
  6 sale        a sale of what real holders have, simulated on the chain in their name
  7 hands       every holder: the share of one group, one sniper, the dev, one payer behind the largest ones (the ruler of hands.py)
  8 price path  the fall from its own top (price_path.py)
  9 name        other tokens with the same name, and what the site of the project shows
 10 project     its X and its site are there
An address is not a person: everything here says what a wallet did."""
import base64
import collections
import concurrent.futures as cf
import hashlib
import json
import math
import os
import pickle
import re
import statistics
import struct
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import hands  # noqa: E402
import price_path  # noqa: E402
import project_check  # noqa: E402
import sol_rpc as S  # noqa: E402
import token_gate as gate  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT, MAPS = ROOT / 'data/nexora_token_radar_sol.json', ROOT / 'data/nexora_dev_maps_sol.json'
CHAIN = 'solana'
TOKEN, T22, ATA = 'TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA', 'TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb', 'ATokenGPvbdGVxr1b2hvZbsiqW5xWH25efTNsLJA8knL'
PUMP, PSWAP, CPMM, LAUNCHLAB = '6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P', 'pAMMBay6oceH9fJKBRHGP5D4bD4sWpmSwMn52FMfXEA', 'CPMMoo8L3F4NbTegBCKVNunggL7H1ZpdTHKxQB5qKP1C', 'LanMV9sAd7wArD4vJFi2qDdfnVhFxYSUg6eADduJ3uj'
DBC, DAMM2, AMM4 = 'dbcij3LWUppWqq96dh6gJWwBifmcGfLSB5D4DuSMaqN', 'cpamdpZCGKUy5JxQXB4dcpGPiikHawvSWAd6mEn1sGG', '675kPX9MHTjS2zt1qfr1NYHuzeLXfQM9H24wFSUt1Mp8'
# program of the pool -> (name, offset of the mints, offset of their vaults, offset of the LP mint, offset of the creator)
LAYOUT = {PSWAP: ('PumpSwap', (43, 75), (139, 171), 107, 11), CPMM: ('Raydium', (168, 200), (72, 104), 136, 40), LAUNCHLAB: ('LaunchLab', (205, 237), (269, 301), None, 333),
          DBC: ('Meteora DBC', (136, None), (168, 200), None, 104), DAMM2: ('Meteora', (168, 200), (232, 264), None, None), AMM4: ('Raydium', (400, 432), (336, 368), 464, None)}
KNOWN = {PUMP: 'Pump.fun', PSWAP: 'PumpSwap', CPMM: 'Raydium', LAUNCHLAB: 'Raydium LaunchLab', DBC: 'Meteora DBC', DAMM2: 'Meteora', AMM4: 'Raydium', S.SOL: 'WETH', S.USDC: 'USDC'}
PRE_S, POST_S = 3 * 3600, 3600          # the money of the launch: from three hours before to one after, as in deep_dev.py
LAMPORTS = 3_000_000                    # 0.003 SOL: below this it is the rent of an account or a tip, not money given
SERVICE_DAY = 400                       # an address with more transactions a day than this is a service (exchange, bridge, trading app), not somebody
MAX_GROUP, HOPS, PIPES = 30, 2, 6
PADS = {PUMP, PSWAP, CPMM, LAUNCHLAB, DBC, DAMM2}      # the programs that pay creators their part of the trading fees
LIST = 6000                             # signatures of one account at most: a robot can name the account of a dev in thousands of transactions that fail (01/01/2027, $AINN)
FEE_LOOK = 200                          # newest transactions of the dev looked at for that
TOP = 20                                # largest holders whose first money and first buy are looked for
SNIPE_S = 60
SKIP = {'SOL', 'WSOL', 'USDC', 'USDT', 'USD1', 'PYUSD', 'JUP', 'RAY', 'ORCA'}
PER_RUN = 60                            # tokens read in full in one run
log = S.log


# ---------------------------------------------------------------- addresses
P = 2 ** 255 - 19
D = -121665 * pow(121666, P - 2, P) % P


def raw(a):
    n = 0
    for c in a:
        n = n * 58 + S.B58.index(c)
    b = n.to_bytes(32, 'big')
    return b


def on_curve(b):
    """a wallet has a key, so its address is a point of the curve; the address of a program account never is"""
    y = int.from_bytes(b, 'little') & ((1 << 255) - 1)
    if y >= P:
        return False
    y2 = y * y % P
    x2 = (y2 - 1) * pow(D * y2 + 1, P - 2, P) % P
    return x2 == 0 or pow(x2, (P - 1) // 2, P) == 1


def ata(owner, mint, program):
    for bump in range(255, -1, -1):
        h = hashlib.sha256(raw(owner) + raw(program) + raw(mint) + bytes([bump]) + raw(ATA) + b'ProgramDerivedAddress').digest()
        if not on_curve(h):
            return S.b58(h)


_kind = {}


def kinds(addresses):
    """{address: 'wallet' | 'contract'}: a wallet has a key of its own and no program behind it"""
    todo = [a for a in dict.fromkeys(addresses) if a and a not in _kind]
    _kind.update({a: 'contract' for a in todo if not on_curve(raw(a))})
    todo = [a for a in todo if a not in _kind]
    if todo:
        _kind.update({a: S.kind(x) for a, x in S.accounts(todo, 'base64').items()})
    return {a: _kind.get(a) for a in addresses}


_busy = {}


def busy(a):
    """(transactions a day, how many were counted) by its last thousand. A failed one says nothing of the address: robots name other people's accounts in thousands of them"""
    if a not in _busy:
        L = S.sigs(a, most=1000)
        days = max(1 / 24, (L[0][2] - L[-1][2]) / 86400) if L else 1
        _busy[a] = (sum(not x[3] for x in L) / days if len(L) >= 1000 else 0, len(L), L)
    return _busy[a]


service = lambda a: busy(a)[0] >= SERVICE_DAY      # noqa: E731


def launch_robot(a):
    """a busy address that signs most of what it appears in works for others. One that only gets the dust strangers send to known people is somebody"""
    if not service(a):
        return False
    L = [x[0] for x in busy(a)[2] if not x[3]]
    R = S.read(L[::max(1, len(L) // 20)], strict=False).values()
    return not R or busy(a)[0] * sum(a in r['g'] for r in R) / len(R) >= SERVICE_DAY


class Long(Exception):
    """a list of signatures too long to be read whole"""


def moves(account, most=3000, since=0):
    """[(signature, slot, time)] of what really happened in an account, newest first, back to its first day (or to `since`). Too many = OverflowError"""
    L = S.sigs(account, since=since, most=LIST)
    ok = [x for x in L if not x[3]]
    if len(ok) >= most:
        raise OverflowError(account)
    if len(L) >= LIST:
        raise Long(account)
    return ok


# ---------------------------------------------------------------- 0. who to look at
def find(known=()):
    """{mint: what Jupiter says of it}: what people trade now (Jupiter, 1 h to 24 h), what pays to be seen and what is rising (DEX Screener, GeckoTerminal), and the ones we know already"""
    def jupiter():
        return [t for k in ('toptrending', 'toptraded', 'toporganicscore') for w in ('1h', '6h', '24h') for t in S.get(f'https://lite-api.jup.ag/tokens/v2/{k}/{w}?limit=100', gap=1.1) or []]

    def dex():
        return [x['tokenAddress'] for u in ('token-profiles/latest/v1', 'token-boosts/latest/v1', 'token-boosts/top/v1', 'community-takeovers/latest/v1') for x in S.get('https://api.dexscreener.com/' + u) or [] if x.get('chainId') == CHAIN]

    def gecko():
        L = [(S.get(f'https://api.geckoterminal.com/api/v2/networks/solana/{u}', gap=2.4, tries=2) or {}).get('data') or [] for u in [f'trending_pools?page={p}&duration={d}' for d in ('24h', '6h') for p in (1, 2, 3)] + ['pools?page=1', 'pools?page=2']]
        return [x['relationships']['base_token']['data']['id'].split('_', 1)[1] for d in L for x in d]
    with cf.ThreadPoolExecutor(3) as ex:
        j, d, g = [ex.submit(f) for f in (jupiter, dex, gecko)]
        out, extra = {t['id']: t for t in j.result()}, list(known) + d.result() + g.result()
    extra = [a for a in dict.fromkeys(extra) if a not in out and S.valid(a) and a not in S.MONEY]
    for i in range(0, len(extra), 100):
        for t in S.get('https://lite-api.jup.ag/tokens/v2/search?query=' + ','.join(extra[i:i + 100]), gap=1.1) or []:
            out[t['id']] = t
    return {a: t for a, t in out.items() if a not in S.MONEY and (t.get('symbol') or '').upper() not in SKIP}


def quotes(mints):
    """{mint: the row of token_radar.py} from the pool with most money"""
    out = {}
    parts = [mints[i:i + 30] for i in range(0, len(mints), 30)]
    for pairs in S.many(lambda p: S.get(f'https://api.dexscreener.com/tokens/v1/{CHAIN}/' + ','.join(p)), parts, 4):
        by = collections.defaultdict(list)
        for p in pairs or []:
            by[p['baseToken']['address']].append(p)
        for a, L in by.items():
            out[a] = row(a, L)
    return out


def row(a, pairs):
    p = max(pairs, key=lambda q: ((q.get('liquidity') or {}).get('usd') or 0, (q.get('volume') or {}).get('h24') or 0))
    n, liq, px, nat = gate.num, p.get('liquidity') or {}, gate.num(p.get('priceUsd')), gate.num(p.get('priceNative'))
    rate = px / nat if px and nat else None
    links = {}
    for q in sorted(pairs, key=lambda q: -((q.get('liquidity') or {}).get('usd') or 0)):
        i = q.get('info') or {}
        links.setdefault('web', next((w['url'] for w in i.get('websites') or [] if w.get('url')), None) or links.get('web'))
        links.setdefault('x', next((w['url'] for w in i.get('socials') or [] if w.get('type') == 'twitter'), None) or links.get('x'))
    return {'token': a, 'symbol': p['baseToken']['symbol'], 'name': p['baseToken'].get('name') or '', 'chain': CHAIN, 'pool': p['pairAddress'], 'dex': p.get('dexId'), 'url': p.get('url'), 'quote': p['quoteToken']['address'],
            'priceUsd': px, 'fdv': n(p.get('fdv')), 'marketCap': n(p.get('marketCap')), 'liquidity': n(liq.get('usd')), 'quoteUsd': round(liq['quote'] * rate, 2) if liq.get('quote') is not None and rate else None,
            'volume': p.get('volume') or {}, 'change': p.get('priceChange') or {}, 'txns': p.get('txns') or {}, 'createdAt': min([q['pairCreatedAt'] for q in pairs if q.get('pairCreatedAt')], default=0) / 1000 or None,
            'categories': [], 'info': {k: v for k, v in links.items() if v}, 'rate': rate}


# ---------------------------------------------------------------- 2. the contract is written in the mint account
def contract(mint):
    """(reasons, {program, decimals, supply})"""
    a = S.call('getAccountInfo', [mint, {'encoding': 'jsonParsed'}])['value']
    i = ((a or {}).get('data') or {}).get('parsed', {}).get('info') if isinstance((a or {}).get('data'), dict) else None
    if not i or 'supply' not in i:
        return ['CONTRACT_UNREAD'], None
    out, now = [], None
    if i.get('mintAuthority'):
        out.append('MINTABLE_BY_OWNER')
    if i.get('freezeAuthority'):
        out.append('FREEZE_AUTHORITY')
    for e in i.get('extensions') or []:
        k, s = e.get('extension'), e.get('state') or {}
        if k == 'transferFeeConfig':
            now = max((s.get(f) or {}).get('transferFeeBasisPoints') or 0 for f in ('olderTransferFee', 'newerTransferFee'))
            if now >= gate.MAX_TAX * 10000:
                out.append('TRANSFER_TAX_HIGH')
            if s.get('transferFeeConfigAuthority'):
                out.append('TAX_MODIFIABLE')
        elif k == 'permanentDelegate' and s.get('delegate'):
            out.append('OWNER_CAN_CHANGE_BALANCE')
        elif k == 'transferHook' and (s.get('programId') or s.get('authority')):
            out.append('TRANSFER_HOOK')
        elif k == 'defaultAccountState' and s.get('accountState') == 'frozen':
            out.append('WHITELIST')
        elif k == 'nonTransferable':
            out.append('CANNOT_SELL_ALL')
        elif k == 'pausableConfig' and (s.get('authority') or s.get('paused')):
            out.append('TRANSFER_PAUSABLE')
        elif k in ('scaledUiAmountConfig', 'interestBearingConfig') and (s.get('authority') or s.get('rateAuthority')):
            out.append('OWNER_CAN_CHANGE_BALANCE')
        elif k in ('unparseableExtension', 'uninitialized', 'confidentialTransferFeeConfig'):
            out.append('CONTRACT_UNREAD')
    return list(dict.fromkeys(out)), {'program': a['owner'], 'decimals': i['decimals'], 'supply': int(i['supply']) / 10 ** i['decimals'], 'tax': (now or 0) / 100}


# ---------------------------------------------------------------- 4. the pool
def key(b, o):
    return S.b58(b[o:o + 32])


def pool_of(r, c, rate=None):
    """{name, money US$, vaults, free: {wallet: share of the liquidity it can take out}, creator, curve}. Raises when it was not read"""
    a = S.call('getAccountInfo', [r['pool'], {'encoding': 'base64'}])['value']
    if not a:
        raise RuntimeError('no pool')
    b, prog, mint = base64.b64decode(a['data'][0]), a['owner'], r['token']
    if prog == PUMP:                                    # the curve: the SOL is in the account itself and nobody can take it out
        vt, vs, rt, rs, _, done = struct.unpack_from('<QQQQQ?', b, 8)
        px = S.sol_price()(time.time())
        return {'n': 'Pump.fun', 'prog': prog, 'money': rs / 1e9 * px, 'free': {}, 'creator': key(b, 49), 'curve': 1, 'own': {r['pool']}, 'vaults': []}
    lay = LAYOUT.get(prog)
    if not lay:
        raise RuntimeError('pool of a program that is not read: ' + prog)
    name, mints, vaults, lp, cr = lay
    i = 0 if key(b, mints[0]) == mint else 1
    vs = [key(b, vaults[i]), key(b, vaults[1 - i])]
    got = S.accounts(vs)
    inf = [(got[v] or {}).get('data', {}).get('parsed', {}).get('info') if isinstance((got[v] or {}).get('data'), dict) else None for v in vs]
    if not all(inf) or inf[0]['mint'] != mint:
        raise RuntimeError('vaults not read')
    qm, have = inf[1]['mint'], float(inf[1]['tokenAmount']['uiAmountString'])
    money = have * (S.sol_price()(time.time()) if qm == S.SOL else 1 if qm in S.USD else r.get('rate') or 0)
    out = {'n': name, 'prog': prog, 'money': round(money, 2), 'quote': qm, 'vaults': vs, 'own': {inf[0]['owner'], r['pool']}, 'free': {}, 'creator': key(b, cr) if cr else None, 'curve': int(prog in (LAUNCHLAB, DBC))}
    if lp:
        m = key(b, lp)
        L = holders(m, TOKEN)
        off = 333 if prog == CPMM else 203 if prog == PSWAP else None
        whole = struct.unpack_from('<Q', b, off)[0] if off else sum(L.values())
        who = kinds(list(L))
        out['free'] = {o: round(v / max(1, whole), 4) for o, v in L.items() if who[o] == 'wallet' and v}
        out['lp'] = round(1 - sum(out['free'].values()), 4)
    elif prog == DAMM2:
        liq, lock = int.from_bytes(b[360:376], 'little'), int.from_bytes(b[552:568], 'little')
        out['lp'] = round(lock / liq, 4) if liq else 0
    return out


def holders(mint, program):
    """{owner: units} of everybody who has it"""
    f = [{'memcmp': {'offset': 0, 'bytes': mint}}] + ([{'dataSize': 165}] if program == TOKEN else [])
    got = S.call('getProgramAccounts', [program, {'encoding': 'base64', 'dataSlice': {'offset': 32, 'length': 40}, 'filters': f}], timeout=70, tries=6)
    out = collections.Counter()
    for x in got:
        b = base64.b64decode(x['account']['data'][0])
        v = struct.unpack_from('<Q', b, 32)[0]
        if v:
            out[b[:32]] += v
    return {S.b58(k): v for k, v in out.items()}


# ---------------------------------------------------------------- 3. the dev, and who is tied to the money of the launch
def birth(mint, times, dev=None):
    """the first transaction of the token: {at, slot, tx, signer, all its signers}. First in the list of the wallet the launchpad names as its creator, which is short; then in the one of the
    token itself, from as near to the birth as it can: a hot one makes a thousand transactions a second"""
    made = lambda r: any(q[0].startswith('initializeMint') and q[1] in (mint, None) for q in r['q']) or mint in r['g']      # noqa: E731
    say = lambda h, r: {'at': r['t'], 'slot': r['b'], 'tx': h, 'signer': r['g'][0], 'signers': r['g'], 'prog': r['p']}      # noqa: E731
    times = sorted({int(t) for t in times if t and time.time() - t > 120})
    for t in times[:2] if dev and S.valid(dev) else ():
        L = [x for x in S.sigs(dev, since=t - 120, before=S.sig_at(t + 60), most=1000) if not x[3]]
        for h, r in sorted(S.read([x[0] for x in L[-60:]], strict=False).items(), key=lambda x: x[1]['b']):
            if made(r):
                return say(h, r)
    for start in [t + d for t in times[:2] for d in (20, 120)] + [t + 900 for t in times[:1]] + [None]:
        most = 60_000 if start is None else 20_000
        L = S.sigs(mint, before=S.sig_at(start) if start else None, most=most)
        if len(L) >= most:
            return None                                 # a later start would only have more in front of it
        for s in [x for x in reversed(L[-12:]) if not x[3]]:
            r = S.read([s[0]])[s[0]]
            if made(r):
                return say(s[0], r)
    return None


def token_history(owner, mint, program, since):
    """every transaction that moved this token in the accounts of this wallet: [(sig, slim)] old to new. since = the birth of the token"""
    acc, now = {ata(owner, mint, program)}, None
    try:
        got = S.call('getTokenAccountsByOwner', [owner, {'mint': mint}, {'encoding': 'jsonParsed'}], tries=5)['value']
        acc |= {x['pubkey'] for x in got}
        now = sum(float(x['account']['data']['parsed']['info']['tokenAmount']['uiAmountString']) for x in got)
    except (RuntimeError, ValueError, KeyError, TypeError):
        pass                                            # closed or none: the address everybody uses is already there
    sg = set()
    try:
        for a in acc:
            ok = moves(a)
            sg |= {x[0] for x in ok}
            if ok and not S.born_here(a, S.read([ok[-1][0]])[ok[-1][0]]):
                raise RuntimeError('history incomplete: ' + a)     # its first movement is missing: nothing is said of a dev whose past did not come whole
        H = S.read(list(sg))
    except Long:
        # a robot names this account in thousands of transactions that fail. Nothing leaves a wallet without its signature, so its own list since the birth of the token has every exit, and
        # the balance of now tells if one is missing
        H = S.read([x[0] for x in moves(owner, since=since - 60)])
        H = {h: r for h, r in H.items() if (r['d'].get(owner) or {}).get(mint)}
        seen = sum(r['d'][owner][mint] for r in H.values())
        if now is None or now < seen * .999 - 1:
            raise RuntimeError('history incomplete: ' + owner) from None
    return sorted(H.items(), key=lambda x: (x[1]['b'], x[1]['t'] or 0))


def steps(owner, mint, H, px, birth_tx=None, pools=()):
    """what the wallet did with the token: [{k: launch | buy | sell | in | out | burn | lp_in | lp_out, …}]"""
    out = []
    for h, r in H:
        v = (r['d'].get(owner) or {}).get(mint, 0)
        if not v:
            continue
        _, sol, usd, _ = S.moved(r, owner)
        money, kind = sol * px(r['t']) + usd, None
        ev = {'tx': h, 'b': r['b'], 'ts': r['t'], 'v': v, 'sol': sol, 'usd': round(money, 2), 'sg': owner in r['g']}
        near = [(o, y[mint]) for o, y in r['d'].items() if o != owner and y.get(mint, 0) * v < 0]
        t = [x for x in S.trades(r, owner, px(r['t'])) if x[0] == mint]
        kind = t[0][2] if t else 'tin' if v > 0 else 'tout'
        ev['usd'] = ev['usd'] or round(t[0][3], 2) if t else ev['usd']
        ev['to'] = [o for o, _ in sorted(near, key=lambda x: -abs(x[1]))]
        if v > 0:
            ev['k'] = 'launch' if h == birth_tx else 'buy' if kind == 'buy' else 'lp_out' if money > 1 and any(o in pools for o in ev['to']) else 'in'
        elif any(q[0].startswith('burn') and q[1] == mint for q in r['q']) or S.INCINERATOR in ev['to']:
            ev['k'] = 'burn'
        elif kind == 'sell':
            ev['k'] = 'sell'
        else:
            gave = any(r['d'].get(o, {}).get(S.SOL, 0) < 0 or any(r['d'].get(o, {}).get(u, 0) < 0 for u in S.USD) for o in ev['to'])
            ev['k'] = 'sell' if gave else 'lp_in' if money < -1 and any(o in pools for o in ev['to']) else 'out'      # the pool paid, to whoever it was: it is a sale
        out.append(ev)
    return out


def money_rows(owner, lo, hi):
    """[(sig, slim)] of a wallet between two moments, and whether it is all there"""
    all_ = S.sigs(owner, since=lo, before=S.sig_at(hi + 30) if hi < time.time() - 1800 else None, most=LIST)
    L = [x for x in all_ if x[2] <= hi and not x[3]]
    if len(all_) >= LIST or len(L) >= 4000:
        return [], False
    return sorted(S.read([x[0] for x in L]).items(), key=lambda x: x[1]['b']), True


def gifts(rows, owner, way):
    """{other: [lamports, sig, time]} of plain SOL it sent (way=1) or got (way=-1)"""
    out = {}
    for h, r in rows:
        if r['e'] or way > 0 and owner not in r['g']:
            continue
        for a, b, v in r['x']:
            o, me = (b, a) if way > 0 else (a, b)
            if me == owner and o and o != owner and o not in r['a']:
                x = out.setdefault(o, [0, h, r['t']])
                x[0] += v
    return {o: x for o, x in out.items() if x[0] >= LAMPORTS}


def first_money(w, L=None):
    """who gave this wallet its first SOL: (payer, sig, time) · ('', …) it is an old one (a thousand transactions or more) · (0, …) cannot be told"""
    L = L or busy(w)[2]
    if len(L) >= 1000:
        return '', None, None
    for s in reversed(L[-4:]):
        r = S.read([s[0]], strict=False).get(s[0])
        if r and w in r['k'] and r['k'][w][1] > r['k'][w][0]:
            f = [a for a, b, v in r['x'] if b == w and a != w]
            return (f[0] if f else next((g for g in r['g'] if g != w), 0)), s[0], r['t']
    return 0, None, None


def read_dev(r, c, b, pool, jup):
    """{seeds, group: {wallet: {via, from, tx, ts, sol}}, ev: [events], sold, side_sold, why: [codes]}"""
    mint, px, why = r['token'], S.sol_price(), []
    own = set(pool['own']) | set(pool['vaults'])
    seeds = [a for a in dict.fromkeys([b['signer'], pool.get('creator') if pool.get('curve') or pool['prog'] == PSWAP and False else None, jup.get('dev')]) if a and S.valid(a)]
    k = kinds(seeds)
    seeds = [a for a in seeds if k[a] == 'wallet' and (a == jup.get('dev') or not launch_robot(a))]      # the one the launchpad names made this token, however busy: how many it made is asked below
    made = (jup.get('audit') or {}).get('devMints') or 0
    if made >= gate.SHARED_DEPLOYER:
        return {'seeds': seeds, 'why': ['DEV_SHARED_DEPLOYER'], 'made': made}
    if not seeds:
        return {'seeds': [], 'why': ['DEV_UNKNOWN'], 'made': made}
    dev, group, ev, sold, side = jup.get('dev') if jup.get('dev') in seeds else seeds[0], {}, {}, [], []
    lo, hi = b['at'] - PRE_S, b['at'] + POST_S
    # the token first: one cent sold and there is nothing else to look at
    for s in seeds:
        ev[s] = steps(s, mint, token_history(s, mint, c['program'], b['at']), px, b['tx'], own)
        sold += [(s, e) for e in ev[s] if e['k'] == 'sell']
        if any(e['k'] == 'lp_out' for e in ev[s]):
            why.append('DEV_REMOVED_LIQUIDITY')
    if sold:
        return {'dev': dev, 'seeds': seeds, 'group': group, 'ev': ev, 'sold': sold, 'side': side, 'why': ['DEV_SOLD', *why], 'made': made}

    def join(w, via, frm, tx, ts, v=0):
        if w not in group and w not in seeds and w not in own:
            group[w] = {'via': via, 'from': frm, 'tx': tx, 'ts': ts, **({'sol': round(v / 1e9, 6)} if v else {})}
            return True
    rows = {}
    for s in seeds:
        rows[s], whole = money_rows(s, lo, hi)
        if not whole:
            return {'dev': dev, 'seeds': seeds, 'why': ['DEEP_CHECK_ERROR'], 'made': made}
    # who paid the launch, up the pipe: a wallet that was born to pass the money on is not the source
    fund = set()
    for s in seeds:
        src = {o: x for o, x in gifts([x for x in rows[s] if x[1]['t'] <= b['at']], s, -1).items()}
        if not src:
            f, tx, ts = first_money(s)
            src = {f: [0, tx, ts]} if f else {}
        for o, x in src.items():
            frm, hop = s, 0
            while o and kinds([o])[o] == 'wallet' and not service(o) and hop < PIPES:
                if not join(o, 'funder', frm, x[1], x[2], x[0]):
                    break
                fund.add(o)
                if busy(o)[1] > 12:                     # it has a life of its own
                    break
                f, tx, ts = first_money(o)
                frm, o, x, hop = o, f, [0, tx, ts], hop + 1
    for s in seeds:
        for o, x in gifts(rows[s], s, 1).items():
            if kinds([o])[o] == 'wallet' and not service(o):
                join(o, 'eth', s, x[1], x[2], x[0])
    for f in sorted(fund):                              # the other ones its payer fed around the launch
        got, whole = money_rows(f, lo, hi)
        out = gifts(got, f, 1)
        if len(out) > 40:
            continue                                    # it pays a crowd: a till, not a hand
        for o, x in out.items():
            if kinds([o])[o] == 'wallet' and not service(o):
                join(o, 'sibling', f, x[1], x[2], x[0])
    # the token handed over, two hops
    hand = [(s, 0) for s in seeds]
    while hand:
        w, hop = hand.pop(0)
        for e in ev.get(w) or []:
            if e['k'] != 'out' or hop >= HOPS:
                continue
            k = kinds(e['to'])
            for o in e['to']:
                if k[o] == 'wallet':
                    if o in group and group[o]['via'] in ('funder', 'sibling', 'eth') and abs(e['v']) >= .005 * c['supply'] and w in seeds:
                        why.append('DEV_SAME_HAND')
                    if join(o, 'token', w, e['tx'], e['ts']):
                        if len(group) > MAX_GROUP * 2:
                            return {'dev': dev, 'seeds': seeds, 'group': group, 'ev': ev, 'sold': sold, 'side': side, 'why': ['DEV_CLUSTER_TOO_WIDE'], 'made': made}
                        ev[o] = steps(o, mint, token_history(o, mint, c['program'], b['at']), px, b['tx'], own)
                        hand.append((o, hop + 1))
    left = [w for w in group if w not in ev]
    for w, H in zip(left, S.many(lambda w: token_history(w, mint, c['program'], b['at']), left, 6)):      # a dev with forty wallets around him took 13 minutes, one after the other
        ev[w] = steps(w, mint, H, px, b['tx'], own)
    for w, g in group.items():
        for e in ev[w]:
            if e['k'] == 'sell' and not (g['via'] == 'token' and e['ts'] < g['ts']):
                side.append((w, e))
            if e['k'] == 'lp_out':
                why.append('DEV_REMOVED_LIQUIDITY')
    if side:
        why.insert(0, 'DEV_SIBLING_SOLD' if all(group[w]['via'] in ('funder', 'sibling') for w, _ in side) else 'DEV_SIDE_WALLET_SOLD')
    if any(pool['free'].get(w, 0) > .02 for w in [*seeds, *group]) or any(e['k'] == 'lp_in' for w in [*seeds, *group] for e in ev.get(w) or []) and not pool.get('lp', 0) > .9:
        why.append('DEV_CONTROLS_LIQUIDITY')
    return {'dev': dev, 'seeds': seeds, 'group': group, 'ev': ev, 'sold': sold, 'side': side, 'why': list(dict.fromkeys(why)), 'made': made, 'rows': rows}


# ---------------------------------------------------------------- 5. people · 6. the sale · 7. hands
def people(r, pool, skip):
    """who traded it in the last day: the last 300 trades GeckoTerminal saw in its pool, and the ones of the chain itself, by who signed them. {last, sellers, traders, n}"""
    px, sell, all_, n, last = S.sol_price(), set(), set(), 0, 0
    d = S.get(f"https://api.geckoterminal.com/api/v2/networks/solana/pools/{r['pool']}/trades", gap=2.4) or {}
    for t in d.get('data') or []:
        a = t.get('attributes') or {}
        at, w = datetime.fromisoformat(a['block_timestamp'].replace('Z', '+00:00')).timestamp(), a.get('tx_from_address')
        last = max(last, at)
        if w and w not in skip and time.time() - at <= 86400 and (gate.num(a.get('volume_in_usd')) or 0) >= 1:
            n += 1
            all_.add(w)
            if a.get('kind') == 'sell':
                sell.add(w)
    if len(sell) < 2 * gate.MIN_SELLERS or len(all_) < 2 * gate.MIN_TRADERS:
        L = [x for x in S.sigs(r['pool'], since=time.time() - 86400, most=1000) if not x[3]]
        last = max(last, L[0][2] if L else 0)
        for h, t in S.read([x[0] for x in L[::max(1, len(L) // 200)]], strict=False).items():
            for w in t['g']:
                for tok, v, k, usd in S.trades(t, w, px(t['t'])):
                    if tok == r['token'] and k in ('buy', 'sell') and usd >= 1 and w not in skip:
                        n += 1
                        all_.add(w)
                        if k == 'sell':
                            sell.add(w)
    return {'last': int(last) or None, 'sellers': len(sell), 'traders': len(all_), 'n': n}


def sale_test(r, c, pool, H, skip, want=6):
    """[could sell, were asked]: a sale of what real holders have, built by Jupiter and simulated on the chain in their name. Nothing is signed or sent"""
    who = [o for o, v in sorted(H.items(), key=lambda x: -x[1]) if o not in skip and v > 0][2:60]
    k = kinds(who)
    who = [o for o in who if k[o] == 'wallet']
    acc = S.accounts(who, 'base64')
    who = [o for o in who if acc.get(o) and acc[o]['lamports'] > 6_000_000][:want]       # with something to pay the fee

    def one(o):
        n = min(H[o], int(150 / max(r['priceUsd'] or 1e-12, 1e-12) * 10 ** c['decimals']))
        for i in range(3):
            q = S.get(f"https://lite-api.jup.ag/swap/v1/quote?inputMint={r['token']}&outputMint={S.SOL}&amount={n}&slippageBps=2500&restrictIntermediateTokens=true", gap=1.05)
            if not q or not q.get('outAmount'):
                continue
            try:
                req = urllib.request.Request('https://lite-api.jup.ag/swap/v1/swap', json.dumps({'quoteResponse': q, 'userPublicKey': o, 'wrapAndUnwrapSol': True, 'dynamicComputeUnitLimit': False}).encode(), S.UA)
                tx = json.loads(urllib.request.urlopen(req, timeout=20).read())['swapTransaction']
                v = S.call('simulateTransaction', [tx, {'sigVerify': False, 'replaceRecentBlockhash': True, 'encoding': 'base64', 'commitment': 'confirmed'}], tries=5)['value']
                back = int(q['outAmount']) / 1e9 * S.sol_price()(time.time()) / max(1e-9, n / 10 ** c['decimals'] * r['priceUsd'])
                return (v['err'] is None and back > .5, str(v['err'])[:90] if v['err'] else round(back, 2))
            except Exception as e:  # noqa: BLE001
                err = str(e)[:80]
                time.sleep(1 + i)
        return None, 'not asked'
    res = [one(o) for o in who]
    done = [x for x in res if x[0] is not None]
    return [sum(x[0] for x in done), len(done)], [x[1] for x in res if not x[0]]


def read_hands(r, c, b, pool, H, dev):
    """the items of hands.py, from every holder there is: groups (same payer, token passed on, trades in the same blocks), snipers of the first minute still inside, the dev's own"""
    whole = sum(H.values()) or 1
    top = [o for o, v in sorted(H.items(), key=lambda x: -x[1])[:120] if v * 1000 >= whole]
    k = kinds(top)
    top = [o for o in top if k[o] == 'wallet' and o not in pool['own']][:TOP]
    share = lambda ws: round(100 * sum(H.get(w, 0) for w in ws) / whole, 2)      # noqa: E731
    paid, slots, first = {}, {}, {}

    def one(w):
        try:
            ok = moves(ata(w, r['token'], c['program']), 2000)
        except (OverflowError, Long):
            ok = []
        f = first_money(w)[0]
        return w, {x[1] for x in ok}, ok[-1][1:3] if ok else None, f if not f or kinds([f])[f] == 'wallet' and not service(f) else 0
    for w, s, f0, f in S.many(one, top, 5):
        slots[w], first[w], paid[w] = s, f0, f
    up = {}

    def root(x):
        while up.get(x, x) != x:
            x = up[x]
        return x
    how = collections.defaultdict(set)
    for i, a in enumerate(top):
        for o in top[i + 1:]:
            n = len(slots[a] & slots[o])
            if paid[a] and paid[a] == paid[o] or paid[a] == o or paid[o] == a:
                up[root(a)] = root(o)
                how[a].add('payer')
            elif n >= 3 and n >= .4 * min(len(slots[a]), len(slots[o])) and n >= .25 * max(len(slots[a]), len(slots[o])):
                up[root(a)] = root(o)
                how[a].add('together')
    G = collections.defaultdict(list)
    for w in top:
        G[root(w)].append(w)
    items, mine, value = [], [w for w in [*dev['seeds'], *(dev.get('group') or {})] if H.get(w)], r.get('fdv') or r.get('marketCap')
    for g in G.values():
        if len(g) > 1:
            fed = max(collections.Counter(paid[w] for w in g if paid[w]).values(), default=0)
            items.append(('GROUP', {'n': len(g), 'now': share(g), 'peak': share(g), 'how': sorted({x for w in g for x in how[w]}), 'dev': bool(set(g) & set(mine)), 'rise': 0, 'w': sorted(g, key=lambda w: -H[w]), 'fed': fed}))
    tied = {w for g in G.values() if len(g) > 1 for w in g} | set(mine)
    for w in top:
        if w not in tied and first[w] and first[w][1] - b['at'] <= SNIPE_S:
            items.append(('SNIPER', {'n': 1, 'now': share([w]), 'peak': share([w]), 'in': first[w][1] - b['at'], 'rise': 0, 'w': [w]}))
    items.append(('DEV_GROUP', {'n': len(mine), 'now': share(mine), 'peak': share(mine), 'rise': 0, 'w': mine}))
    fed = collections.Counter(paid[w] for w in top if paid[w]).most_common(1)
    if fed and fed[0][1] >= 3:
        ws = [w for w in top if paid[w] == fed[0][0]]
        items.append(('PAYER', {'n': len(ws), 'of': len(top), 'now': share(ws), 'peak': share(ws), 'how': ['payer'], 'rise': 0, 'w': ws, 'by': fed[0][0]}))
    for _, f in items:
        f['top'] = f['now']
        hands.worth(f, value)
    return sorted(items, key=lambda x: -x[1]['now']), len(top)


# ---------------------------------------------------------------- 9. the name
LIKE = str.maketrans('АВЕКМНОРСТУХаеорсухіѕјԁԛԝΑΒΕΖΗΙΚΜΝΟΡΤΥΧο', 'ABEKMHOPCTYXaeopcyxisjdqwABEZHIKMNOPTYXo')
norm = lambda s: re.sub(r'[^\w]|_', '', (s or '').translate(LIKE)).upper()      # noqa: E731
CA = re.compile(r'(?<![1-9A-HJ-NP-Za-km-z])[1-9A-HJ-NP-Za-km-z]{32,44}(?![1-9A-HJ-NP-Za-km-z])')


def page(url, most=1_500_000):
    """a page of the project: only public https names, and never one that asks robots to stay out"""
    try:
        if not url.startswith('https://') or not project_check._public(url):
            return ''
        req = urllib.request.Request(url, headers={'User-Agent': 'nexora-research/0.1', 'Accept': '*/*'})
        with urllib.request.urlopen(req, timeout=12) as f:
            return f.read(most).decode('utf8', 'replace')
    except Exception:  # noqa: BLE001
        return ''


def name(r):
    """{v: own | copy | open | name | only, n: tokens with this name that trade, b: older ones}: the project decides, never who came first (api/_scan_name.cjs, the same verdicts)"""
    me, sym = r['token'], norm(r['symbol'])
    if not sym:
        return {'v': 'open', 'n': 0, 'b': 0}
    same = {}
    d = S.get('https://api.dexscreener.com/latest/dex/search?q=' + urllib.request.quote(r['symbol'])) or {}
    for p in d.get('pairs') or []:
        if p['chainId'] == CHAIN and norm(p['baseToken']['symbol']) == sym:
            x = same.setdefault(p['baseToken']['address'], {'at': 9e12, 'mc': 0, 'liq': 0})
            x['at'] = min(x['at'], (p.get('pairCreatedAt') or 9e15) / 1000)
            x['mc'] = max(x['mc'], p.get('marketCap') or p.get('fdv') or 0)
            x['liq'] += (p.get('liquidity') or {}).get('usd') or 0
    for t in S.get('https://lite-api.jup.ag/tokens/v2/search?query=' + urllib.request.quote(r['symbol']), gap=1.1) or []:
        if norm(t.get('symbol')) == sym:
            x = same.setdefault(t['id'], {'at': 9e12, 'mc': 0, 'liq': 0})
            at = t.get('createdAt') or (t.get('firstPool') or {}).get('createdAt')
            if at:
                x['at'] = min(x['at'], datetime.fromisoformat(at.replace('Z', '+00:00')).timestamp())
            x['mc'], x['liq'] = max(x['mc'], t.get('mcap') or 0), max(x['liq'], t.get('liquidity') or 0)
    mine = min(r.get('born') or r.get('createdAt') or 9e12, same.get(me, {}).get('at', 9e12))
    others = {a: x for a, x in same.items() if a != me and x['liq'] >= 1000}
    old = {a: x for a, x in others.items() if x['at'] < mine - 60}
    base = {'n': len(others) + 1, 'b': len(old), 'at': int(time.time())}
    web = (r.get('info') or {}).get('web')
    host = re.sub(r'^www\.', '', (web or '').split('/')[2].lower()) if web and web.count('/') >= 2 else ''
    if host and not re.search(r'(^|\.)(x\.com|twitter\.com|t\.me|dexscreener\.com|pump\.fun|linktr\.ee|github\.com|medium\.com|reddit\.com|wikipedia\.org|youtube\.com|tiktok\.com|instagram\.com)$', host) and me not in web:
        home = page(web)
        text = home + ''.join(page(urllib.request.urljoin(web, s)) for s in re.findall(r'<script[^>]+src="([^"]+\.js[^"]*)"', home)[:12] if urllib.request.urljoin(web, s).split('/')[2].lower().endswith(host.split('.', host.count('.') - 1)[-1]))
        shown = set(CA.findall(text))
        if me in shown:
            return {'v': 'own', 'how': 'site', **base}
        hit = [a for a in shown if a in others]
        if hit:
            return {'v': 'copy', 'of': hit[0], **base}
    mc = r.get('marketCap') or r.get('fdv') or 0
    big = sorted((x for x in old.items() if x[1]['liq'] >= 5000 and x[1]['mc'] >= 3 * mc), key=lambda x: -x[1]['mc'])
    if big or len(old) >= 2:
        return {'v': 'open', **({'of': big[0][0]} if big else {}), **base}
    return {'v': 'name' if old else 'first' if others else 'only', **base}


# ---------------------------------------------------------------- all of it, for one token
def candles(pool, mint):
    d = S.get(f'https://api.geckoterminal.com/api/v2/networks/solana/pools/{pool}/ohlcv/hour?aggregate=1&limit=1000&currency=usd&token={mint}', gap=2.4)
    return sorted([float(y) for y in x] for x in ((d or {}).get('data') or {}).get('attributes', {}).get('ohlcv_list') or [])


def check(r, jup, policy, full=False):
    """fills r: gateReasons (empty = it passed), gate, deep, hd, nm, map. Cheap first; `full` reads everything even after a failure"""
    t0, why, th = time.time(), [], policy['thresholds']
    r['status'], r['reasons'] = 'REJECTED', ['INDEPENDENCE_NOT_VERIFIED']
    stop = lambda: why and not full      # noqa: E731
    bad, c = contract(r['token'])
    why += bad
    if not c or stop():
        return done(r, why, t0)
    try:
        pool = pool_of(r, c)
    except (RuntimeError, ValueError, struct.error, KeyError) as e:
        r['err'] = str(e)[:120]
        return done(r, [*why, 'POOL_UNREAD'], t0)
    r['poolName'], r['poolMoney'] = pool['n'], round(pool['money'], 2)
    if pool['money'] < 1000:
        why.append('POOL_MONEY_LOW')
    if stop():
        return done(r, why, t0)
    iso = lambda s: datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp() if s else None      # noqa: E731
    b = birth(r['token'], [iso(jup.get('createdAt')), iso((jup.get('firstPool') or {}).get('createdAt')), r.get('createdAt'), iso(jup.get('graduatedAt'))], jup.get('dev'))
    if not b:
        return done(r, [*why, 'DEV_UNKNOWN'], t0)
    r['born'] = r['createdAt'] = b['at']
    try:
        dev = read_dev(r, c, b, pool, jup)
    except OverflowError:
        return done(r, [*why, 'DEV_CLUSTER_TOO_WIDE'], t0)
    why += dev['why']
    r['dev'], r['made'] = dev.get('dev'), dev.get('made')
    if dev.get('ev'):
        r['map'] = (b, c, pool, dev)
    if stop():
        return done(r, why, t0)
    H = holders(r['token'], c['program'])
    team = {*dev['seeds'], *(dev.get('group') or {})}
    pp = people(r, pool, team)
    if not pp['last'] or time.time() - pp['last'] > gate.MAX_IDLE_MIN * 60:
        why.append('NO_TRADES_LAST_60_MIN')
    if pp['sellers'] < gate.MIN_SELLERS:
        why.append('FEW_INDEPENDENT_SELLERS')
    if pp['traders'] < gate.MIN_TRADERS:
        why.append('FEW_TRADERS')
    r['gate'] = {'devStatus': 'SOLD' if dev.get('sold') else 'CLEAN', 'sellers24h': pp['sellers'], 'traders24h': pp['traders'], 'lastTradeAt': pp['last'], 'holders': len(H), 'burns': sum(e['k'] == 'burn' for L in (dev.get('ev') or {}).values() for e in L), 'checkedAt': int(time.time())}
    r['people'] = pp
    if stop():
        return done(r, why, t0)
    r['gate']['saleTest'], note = sale_test(r, c, pool, H, team | pool['own'])
    ok, n = r['gate']['saleTest']
    if n < 3:
        why.append('SELL_TEST_UNREAD')
    elif ok < n:
        why.append('WALLETS_BLOCKED' if ok else 'CANNOT_SELL_ALL')
        r['saleNote'] = note
    if stop():
        return done(r, why, t0)
    items, looked = read_hands(r, c, b, pool, H, dev)
    lv, hit = hands.level({'items': items})
    r['hands'] = [(k, {x: y for x, y in f.items() if x != 'w'} | {'w': f['w'][:12]}) for k, f in items]
    if lv == 'refuse':
        why.append(hands.CODES[hit[0][0]])
    r['hd'] = {**hands.verdict({'items': items}), 'at': int(time.time())}
    whole = sum(H.values()) or 1
    r['deep'] = {'status': 'CLEAN' if not dev['why'] else 'SOLD', 'linked': len(dev.get('group') or {}), 'holdPct': round(100 * sum(H.get(w, 0) for w in team) / whole, 2)}
    r['pct'] = {w: round(100 * H.get(w, 0) / whole, 4) for w in team}
    if stop():
        return done(r, why, t0)
    if not price_path.measure(r, candles(r['pool'], r['token']), CHAIN, None, th):
        why.append('DRAWDOWN_UNREAD')
    elif price_path.fell(r, th):
        why.append('DRAWDOWN_ABOVE_MAX')
    if stop():
        return done(r, why, t0)
    r['nm'] = name(r)
    if r['nm']['v'] in ('copy', 'open'):
        why.append({'copy': 'IMITATION', 'open': 'NAME_UNPROVEN'}[r['nm']['v']])
    x = (r.get('info') or {}).get('x') or ''
    m = re.match(r'https?://(?:www\.)?(?:x|twitter)\.com/(\w{1,15})(?:[/?]|$)', x)
    if m and m.group(1).lower() not in ('i', 'search', 'home', 'intent') and project_check.x_state(m.group(1)) == 0:
        why.append('X_GONE')
    if not why:
        r['dexPaid'] = paid(r['token'])
    return done(r, why, t0)


def paid(mint):
    """the project paid for its page on DEX Screener: only then the site shows its website and its X"""
    d = S.get(f'https://api.dexscreener.com/orders/v1/{CHAIN}/{mint}')
    return any(o.get('type') == 'tokenProfile' and o.get('status') == 'approved' for o in (d.get('orders') if isinstance(d, dict) else d) or [])


def done(r, why, t0):
    r['gateReasons'] = list(dict.fromkeys(why))
    r['status'] = 'QUARANTINE' if not why else 'REJECTED'
    r['took'] = round(time.time() - t0, 1)
    return r


# ---------------------------------------------------------------- the map of the dev, in the format of dev_map.py
def dev_map(r):
    """what the wallet that launched it did, in the events the page already draws (eth = SOL here)"""
    b, c, pool, dev = r['map']
    d, whole, ev, nodes = dev['dev'], c['supply'], [], {}
    pct = lambda v: round(max(100 * abs(v) / whole, 1e-4), 4) if v else 0      # noqa: E731
    lab = lambda a: KNOWN.get(a)      # noqa: E731
    L = dev['ev'].get(d) or []
    did = {e['tx'] for e in L}
    first = next((e for e in L if e['k'] == 'launch'), None)
    ev.append({'k': 'launch', 'b': b['slot'], 'tx': b['tx'], 'a': pool['prog'], 'eth': round(-first['sol'], 6) if first and first['sol'] < 0 else 0, 'pct': pct(first['v']) if first else None, 'ts': b['at']})
    for h, x in (dev.get('rows') or {}).get(d) or []:
        for o, (v, _, ts) in gifts([(h, x)], d, -1).items():
            ev.append({'k': 'eth_in', 'b': x['b'], 'tx': h, 'a': o, 'eth': round(v / 1e9, 6), 'ts': ts})
        for o, (v, _, ts) in gifts([(h, x)], d, 1).items() if h not in did and h != b['tx'] else ():
            ev.append({'k': 'fund' if kinds([o])[o] == 'wallet' and o in dev['group'] else 'eth_out', 'b': x['b'], 'tx': h, 'a': o, 'eth': round(v / 1e9, 6), 'ts': ts})
    for e in L:
        if e is first:
            continue
        o = next(iter(e['to']), None) or pool['prog']
        o = pool['prog'] if o in pool['own'] else o
        k = {'buy': 'buy', 'sell': 'sell', 'burn': 'burn', 'in': 'tok_in', 'launch': 'buy', 'lp_in': 'tok_contract', 'lp_out': 'tok_in'}.get(e['k']) or ('tok_wallet' if kinds([o])[o] == 'wallet' else 'tok_contract')
        ev.append({'k': k, 'b': e['b'], 'tx': e['tx'], 'a': S.INCINERATOR if k == 'burn' else o, 'pct': pct(e['v']), 'ts': e['ts'], **({'eth': round(-e['sol'], 6)} if k == 'buy' and e['sol'] < 0 else {}),
                   **({'asset': 'SOL', 'amt': round(e['sol'], 6)} if k == 'sell' and e['sol'] > 0 else {})})
    for h, x in S.read([s[0] for s in busy(d)[2][:FEE_LOOK] if not s[3]], strict=False).items():
        # what the launchpad pays the creator for the trades: it signed alone, a program gave it SOL and no token moved. It is not a sale
        tok, sol, _, _ = S.moved(x, d)
        if x['g'][:1] == [d] and not tok and sol > .01 and PADS & set(x['p']) and h not in did and h != b['tx'] and x['t'] >= b['at']:
            ev = [e for e in ev if e['tx'] != h] + [{'k': 'fee', 'b': x['b'], 'tx': h, 'a': next(q for q in x['p'] if q in PADS), 'asset': 'SOL', 'amt': round(sol, 6), 'ts': x['t']}]
    for w, e in dev.get('side') or []:
        ev.append({'k': 'side_sell', 'b': e['b'], 'tx': e['tx'], 'a': w, 'pct': pct(e['v']), 'via': dev['group'][w]['via'], 'ts': e['ts']})
    ev.sort(key=lambda e: (e['b'], e['k'] != 'eth_in'))
    for a in {e['a'] for e in ev} | set(dev['group']):
        k = 'burn' if a == S.INCINERATOR else kinds([a])[a]
        nodes[a] = {'k': 'service' if k == 'wallet' and a not in dev['group'] and service(a) else 'contract' if k != 'wallet' and k != 'burn' else 'eoa' if k == 'wallet' else k, **({'l': lab(a)} if lab(a) else {})}
    acc = S.call('getAccountInfo', [d, {'encoding': 'base64'}])['value']
    side = [{'a': w, 'via': g['via'], 'from': g['from'], 'tx': g['tx'], 'ts': g['ts'], 'pct': (r.get('pct') or {}).get(w, 0), **({'eth': g['sol']} if g.get('sol') else {})} for w, g in dev['group'].items()]
    return {'v': 1, 'chain': CHAIN, 'token': r['token'], 'sym': '$' + r['symbol'], 'dev': d, 'builtAt': int(time.time()), 'head': b['slot'], 'launch': {'b': b['slot'], 'ts': b['at'], 'tx': b['tx'], 'factory': pool['prog']},
            'win': {'loTs': b['at'] - PRE_S, 'hiTs': b['at'] + POST_S, 'pre': PRE_S // 3600, 'post': POST_S // 3600}, 'now': {'eth': round((acc or {}).get('lamports', 0) / 1e9, 6), 'nonce': busy(d)[1], 'pct': (r.get('pct') or {}).get(d, 0)},
            'deep': {'status': 'CLEAN' if not dev['why'] else 'SOLD', 'holdPct': (r.get('deep') or {}).get('holdPct', 0), 'linked': len(dev['group'])}, 'sold': len(dev['sold']), 'sideSold': len(dev['side']), 'dropped': max(0, len(ev) - 200), 'rd': 2,
            'events': ev[-200:], 'side': side[:40], 'nodes': nodes, 'devLaunches': {'n': max(0, (dev.get('made') or 0) - 1), 'sym': []}}      # Jupiter counts this token too


def buys_more(r):
    h1 = (r.get('txns') or {}).get('h1') or {}
    return (h1.get('buys') or 0) - (h1.get('sells') or 0)


def main():
    policy = json.loads((ROOT / 'risk-intelligence/policy.json').read_text())
    asked = [a for a in sys.argv[1:] if S.valid(a)]
    jup = {t['id']: t for t in S.get('https://lite-api.jup.ag/tokens/v2/search?query=' + ','.join(asked)) or []} if asked else find([a for a, v in kept().items() if not v['r']['gateReasons']])
    rows = quotes(asked or list(jup))
    gate.CHAIN = CHAIN
    std = gate.mark_market(rows.values(), policy, measure=not asked)
    if asked:
        for a in asked:
            r = check(rows[a], jup.get(a) or {}, policy, full=True) if a in rows else {'symbol': a, 'gateReasons': ['NO_QUOTE']}
            r.pop('map', None)
            print(json.dumps({k: v for k, v in r.items() if k not in ('volume', 'change', 'txns')}, ensure_ascii=False, default=str)[:3500])
        return
    live = {a: gate.market_reasons(r, policy) for a, r in rows.items()}
    ok = [rows[a] for a, w in live.items() if not w]
    log(len(jup), 'found ·', len(rows), 'quoted ·', len(ok), 'inside the market rules ·', std, collections.Counter(x for w in live.values() for x in w).most_common(8))
    # the ones with more to say for themselves first (who trades them now, how young they are); the ones Jupiter says came from a serial launcher last. Each one takes minutes: with
    # NEXORA_SOL_MIN=30 no other is started after half an hour, and the next run goes on from there
    now = time.time()
    hot = lambda r: 2 * (1 if (r.get('fdv') or 0) < 25000 else .7 if r['fdv'] < 150000 else .2) + math.log10(1 + ((r.get('volume') or {}).get('h24') or 0)) + .05 * max(-20, min(20, buys_more(r)))      # noqa: E731
    ok.sort(key=lambda r: (((jup[r['token']].get('audit') or {}).get('devMints') or 0) >= gate.SHARED_DEPLOYER, -hot(r)))
    out = run(ok, jup, policy, end=now + 60 * float(os.environ.get('NEXORA_SOL_MIN') or 600))
    write(out, len(rows), std)


KEEP_H = {'passed': 2, 'soft': 3, 'hard': 72}      # hours a reading is worth inside one study: a sale of the dev does not go away
HARD = {'DEV_SOLD', 'DEV_SIDE_WALLET_SOLD', 'DEV_SIBLING_SOLD', 'DEV_SAME_HAND', 'DEV_SHARED_DEPLOYER', 'DEV_CLUSTER_TOO_WIDE', 'DEV_REMOVED_LIQUIDITY', 'MINTABLE_BY_OWNER', 'FREEZE_AUTHORITY', 'TAX_MODIFIABLE', 'TRANSFER_TAX_HIGH', 'OWNER_CAN_CHANGE_BALANCE', 'TRANSFER_HOOK'}


def kept():
    """{mint: {at, r}}: the tokens this study already read (a token stays known after it leaves the lists of the day)"""
    f = S.DIR / 'checked.pkl'
    return pickle.loads(f.read_bytes()) if f.exists() else {}


def run(ok, jup, policy, workers=12, end=None):
    f = S.DIR / 'checked.pkl'
    seen, lock = kept(), S.threading.Lock()

    def one(r):
        old = seen.get(r['token'])
        if old and time.time() - old['at'] < 3600 * KEEP_H['hard' if HARD & set(old['r']['gateReasons']) else 'soft' if old['r']['gateReasons'] else 'passed'] and old['r']['gateReasons'] != ['UNREAD']:
            return {**old['r'], **{k: r[k] for k in ('priceUsd', 'fdv', 'marketCap', 'liquidity', 'volume', 'change', 'txns', 'vl', 'categories') if k in r}}
        if end and time.time() > end:
            return {**r, 'gateReasons': ['UNREAD']}
        try:
            check(r, jup[r['token']], policy)
        except Exception as e:  # noqa: BLE001      a server that did not answer: nothing is said against the token, and it does not pass
            r.update(status='REJECTED', gateReasons=['UNREAD'], err=f'{type(e).__name__}: {e}'[:160])
        log(f"${r['symbol'][:12]:<12} {r['token'][:6]} {r.get('took', 0):>6}s  {' '.join(r['gateReasons']) or 'PASSED'} {r.get('err', '')}")
        with lock:
            seen[r['token']] = {'at': time.time(), 'r': r}
            f.write_bytes(pickle.dumps(seen))
        return r
    with cf.ThreadPoolExecutor(workers) as ex:
        return list(ex.map(one, ok))


def write(out, checked, std):
    passed = [r for r in out if not r['gateReasons']]

    def drawn(r):
        try:
            return dev_map(r)
        except (S.Late, RuntimeError, ValueError) as e:      # the map is a drawing of what was read: without it the token only has no map
            log('no dev map', r['symbol'], str(e)[:80])
    maps = {r['token']: m for r, m in zip(passed, S.many(drawn, passed, 8)) if m}
    keep = []
    for r in out:
        r.pop('map', None)
        v = r.get('fdv') or 0
        r['band'] = 'EARLY' if v < 25000 else 'ALPHA' if v < 150000 else 'GROWTH'
        age = (time.time() - (r.get('createdAt') or 0)) / 3600
        r['categories'] = (['NEW'] if age < 48 else []) + [x for x in r.get('categories') or [] if x == 'VOLUME']
        if r in passed or r.get('took'):
            keep.append(r)
    OUT.write_text(json.dumps({'version': 1, 'chain': CHAIN, 'observedAt': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'policy': '0.1.1', 'checked': checked, 'std': std,
                               'note': 'Observation only. Not approved, not a buy signal.', 'tokens': keep}, ensure_ascii=False, indent=None, separators=(',', ':'), default=list).replace('{"token":', '\n{"token":') + '\n')
    MAPS.write_text(json.dumps({'version': 1, 'builtAt': int(time.time()), 'tokens': maps}, ensure_ascii=False, separators=(',', ':')) + '\n')
    log(len(passed), 'passed:', ' '.join('$' + r['symbol'] for r in passed), '·', collections.Counter(x for r in out for x in r['gateReasons']).most_common())


if __name__ == '__main__':
    main()
