"""The wallets of Solana, with the same Score V3 and the same bar as the other networks (METHODOLOGY_V3.md, section 1) -> data/nexora_wallet_scores_sol.json.

    NEXORA_CACHE=PASTA python3 scripts/radar/sol_wallets.py seek     who to look at: who bought the risen tokens early, and who holds several tokens that people trade now
    NEXORA_CACHE=PASTA python3 scripts/radar/sol_wallets.py read [minutes]     their last 30 days, every transaction. A first look at the newest ones drops who is losing
    NEXORA_CACHE=PASTA python3 scripts/radar/sol_wallets.py score    the score, and who is left out and why

Each step keeps what it read and goes on from there: run `read` again and it takes the next ones. The owner (01/01/2027): "adicionar poucas carteiras, poucos tokens e aumentando aos poucos".
Nothing is lowered to have more wallets. Two things are read better here than on the EVM networks: who holds a token is a list of its own, and the past of a wallet is another."""
import collections
import json
import math
import pickle
import random
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sol_rpc as S  # noqa: E402
import sol_tokens as T  # noqa: E402
import wallet_history as wh  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'data/nexora_wallet_scores_sol.json'
CHAIN, DAYS, DAY = 'solana', 30, 86400
RISEN = 100_000                         # a winner: worth this much now or more, from a launch at a few thousand dollars, born in the window
EARLY_SHARE, MIN_BUY = 4, 20            # early = paid a quarter of what it is worth now, or less; US$ 20 or more
LOOK, SHORT, TAKE = 15 * 60, 100, 500               # the first minutes of each winner, and how many of its transactions are read
SNIPE_S = 2
MAX_TXS = 3000                          # transactions in 30 days: more than this is a robot (wallet_history.BOT_TXS)
MIN_TXS = 15
RUSH_S, EVERYWHERE = 5 * DAY, 12
CRUMBS = 40                # trades of less than a few cents in one token: who does that is a machine making noise. Of 165 wallets read, one had 81 and the next one 11
REST, AWAKE = 4 * 3600, 48 * 3600        # nobody trades two days and two nights without stopping for four hours. On the map of the other networks the longest stretch is 18 hours
HANDED = 600                # tokens that came from another wallet and were on sale this soon
DOLLARS = ('EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v', 'Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB')      # USDC, USDT
FIRST_LOOK = 160                        # the newest transactions read before deciding whether the whole month is worth reading
SYNC_MIN, SYNC_SHARE = 3, .25
log = S.log


def save(name, x):
    S.DIR.mkdir(parents=True, exist_ok=True)
    (S.DIR / name).write_bytes(pickle.dumps(x))


def load(name, default=None):
    f = S.DIR / name
    return pickle.loads(f.read_bytes()) if f.exists() else default


def coordinated():
    """wallets already known for launching or for moving together on Solana: never on the map"""
    f = ROOT / 'data/nexora_side_wallets.json'
    d = json.loads(f.read_text()) if f.exists() else {}
    return set(d.get('solana') or {})


# ---------------------------------------------------------------- who to look at
def seek(most=30):
    """cand.pkl: {wallet: {early: {mint: how much it rose since}, holds: {mint: US$}}}"""
    found = load('found.pkl') or {}
    if time.time() - found.get('at', 0) > 6 * 3600:
        jup = T.find()
        found = {'at': time.time(), 'jup': jup, 'rows': T.quotes(list(jup))}
        save('found.pkl', found)
    jup, rows, now, px = found['jup'], found['rows'], time.time(), S.sol_price()
    iso = lambda s: datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp() if s else None      # noqa: E731
    born = {a: iso(t.get('createdAt') or (t.get('firstPool') or {}).get('createdAt')) for a, t in jup.items()}
    win = [a for a, r in rows.items() if (r.get('fdv') or 0) >= RISEN and born.get(a) and 2 * 3600 < now - born[a] < DAYS * DAY and (r.get('liquidity') or 0) >= 10_000 and ((r.get('txns') or {}).get('h24') or {}).get('buys', 0) >= 50]
    win.sort(key=lambda a: -((rows[a].get('volume') or {}).get('h24') or 0))
    cand = load('cand.pkl', {})
    seen = load('seen.pkl', {'win': {}, 'hold': set()})
    # who holds several of the tokens that trade now: the lists of holders are read whole
    live = [a for a, r in rows.items() if 50_000 <= (r.get('fdv') or 0) <= 30e6 and (r.get('liquidity') or 0) >= 10_000 and born.get(a) and now - born[a] < DAYS * DAY and a not in seen['hold']]

    def who(a):
        try:
            bad, c = T.contract(a)
            H = T.holders(a, c['program']) if c else {}
        except (RuntimeError, ValueError):
            return a, {}
        u = (rows[a]['priceUsd'] or 0) / 10 ** (c or {'decimals': 6})['decimals']
        return a, {o: v * u for o, v in H.items() if 100 <= v * u <= .02 * rows[a]['fdv']}
    for a, H in S.many(who, live[:90], 3):
        seen['hold'].add(a)
        for o, u in H.items():
            cand.setdefault(o, {'early': {}, 'holds': {}})['holds'][a] = round(u)
    save('cand.pkl', cand)
    save('seen.pkl', seen)
    # the first minutes of every token that rose: the quiet launches first, where there are people and not only machines. To be early in two of them is what we look for
    def first(a):
        L, w = [], LOOK
        try:
            while w >= SHORT:                            # the window gets shorter until it can be read. A launch that cannot be read for two minutes is a fight of robots: nobody to follow there
                L = S.sigs(a, before=S.sig_at(born[a] + w), most=12_001)
                if len(L) <= 12_000:
                    break
                w //= 3
        except (S.Late, RuntimeError, ValueError, TypeError) as e:
            return log('  ', rows[a]['symbol'], type(e).__name__, str(e)[:80])
        return w, [x[0] for x in L if not x[3]] if w >= SHORT else []
    new = [a for a in win if a not in seen['win']]
    lists = {a: x for a, x in zip(new, S.many(first, new, 6)) if x}
    log(len(win), 'winners ·', sum(w >= SHORT for w, _ in lists.values()), 'launches that can be read, of', sorted(len(ok) for w, ok in lists.values() if w >= SHORT)[::4], 'transactions')
    for a in sorted((a for a in lists if lists[a][1]), key=lambda a: len(lists[a][1]))[:int(most)]:
        w, ok = lists[a]
        pick = list(ok)
        random.Random(7).shuffle(pick)
        R = S.read(pick[:TAKE], strict=False)
        n = 0
        for h, r in R.items():
            for o in r['g']:
                for tok, q, k, usd in S.trades(r, o, px(r['t'])):
                    if tok == a and k == 'buy' and usd >= MIN_BUY and q and r['t'] - born[a] > SNIPE_S:
                        x = rows[a]['priceUsd'] / (usd / q)
                        if x >= EARLY_SHARE:
                            c = cand.setdefault(o, {'early': {}, 'holds': {}})
                            c['early'][a] = max(c['early'].get(a, 0), round(x, 1))
                            n += 1
        seen['win'][a] = {'sym': rows[a]['symbol'], 'fdv': rows[a]['fdv'], 'born': born[a], 'w': w, 'n': len(ok), 'early': n}
        log(f"${rows[a]['symbol'][:12]} worth {rows[a]['fdv'] / 1e3:.0f}k: {len(ok)} transactions in {w}s, {len(R)} read, {n} early buys")
        save('cand.pkl', cand)
        save('seen.pkl', seen)
    few = {o: c for o, c in cand.items() if c['early'] or len(c['holds']) >= 3}
    save('cand.pkl', few)
    save('seen.pkl', seen)
    log(len(win), 'winners ·', len(few), 'wallets ·', sum(len(c['early']) >= 2 for c in few.values()), 'early in two or more ·', sum(len(c['holds']) >= 3 for c in few.values()), 'holding three or more')


def traders(most=240):
    """who buys and sells several of these tokens, from the public list of the last trades of each pool (GeckoTerminal, US$ 100 or more). It asks nothing of the servers of Solana, so it can run
    while `read` is working. cand.pkl gets {trades: {mint: [bought, sold]}}"""
    found = load('found.pkl')
    rows = sorted((r for r in found['rows'].values() if 30_000 <= (r.get('fdv') or 0) <= 30e6 and (r.get('liquidity') or 0) >= 10_000), key=lambda r: -((r.get('volume') or {}).get('h24') or 0))[:most]
    seen = load('traded.pkl', {})
    for i, r in enumerate(rows):
        a = r['token']
        if a in seen:
            continue
        d = S.get(f"https://api.geckoterminal.com/api/v2/networks/solana/pools/{r['pool']}/trades?trade_volume_in_usd_greater_than=100", gap=2.4)
        if d is None:
            continue
        v = seen[a] = {}
        for x in (y['attributes'] for y in d.get('data') or []):
            side = (x['kind'] == 'buy') if x.get('to_token_address' if x['kind'] == 'buy' else 'from_token_address') == a else (x['kind'] != 'buy')      # the pool may have the token on either side
            t = v.setdefault(x['tx_from_address'], [0, 0])
            t[0 if side else 1] += float(x['volume_in_usd'] or 0)
        if i % 20 == 0:
            save('traded.pkl', seen)
    save('traded.pkl', seen)
    by = collections.defaultdict(dict)
    for a, v in seen.items():
        for w, t in v.items():
            by[w][a] = [round(t[0]), round(t[1])]
    good = lambda T_: len(T_) >= 2 or any(b >= 50 and s_ >= 1.5 * b for b, s_ in T_.values())      # noqa: E731
    log(len(seen), 'pools ·', len(by), 'traders ·', sum(len(x) >= 2 for x in by.values()), 'in two or more ·', sum(len(x) >= 3 for x in by.values()), 'in three or more ·', sum(good(x) for x in by.values()), 'worth a look')
    save('by.pkl', {w: x for w, x in by.items() if good(x)})


def linked(launch=240):
    """who touched the tokens of the map (02/01/2027, the owner: "tente fazer ligações entre tokens e wallets"): who bought in the first minutes, who holds now and who is in the last trades. near.pkl gets {wallet: {mint: how}}, and
    `read MINUTES HOW_MANY near` opens these first. They pass through the same reading and the same bar as everybody: this only says where to look."""
    import solana
    rows = {r['token']: r for r in solana.passed(json.loads(T.OUT.read_text(encoding='utf-8')))}
    near, cand, seen, px = load('near.pkl', {}), load('cand.pkl', {}), load('seen.pkl', {'win': {}, 'hold': set()}), S.sol_price()
    done = load('near_done.pkl', {})
    put = lambda w, a, how: near.setdefault(w, {}).setdefault(a, how)      # noqa: E731
    for w, c in cand.items():
        for a in rows:
            if a in c['early']:
                put(w, a, 'early')

    def trades(a):
        d = S.get(f"https://api.geckoterminal.com/api/v2/networks/solana/pools/{rows[a]['pool']}/trades?trade_volume_in_usd_greater_than={MIN_BUY}", gap=2.4)
        return None if d is None else {x['attributes']['tx_from_address'] for x in d.get('data') or []}

    def who(a):
        try:
            bad, c = T.contract(a)
            u = rows[a]['priceUsd'] / 10 ** c['decimals']
            return a, {o: v * u for o, v in T.holders(a, c['program']).items() if MIN_BUY <= v * u <= .02 * rows[a]['fdv']}
        except (RuntimeError, ValueError, TypeError) as e:
            log('  ', rows[a]['symbol'], type(e).__name__, str(e)[:80])
            return a, None

    def first(a):
        """the quietest stretch right after the launch that can be read: a token whose launch was a fight of robots is read from the first hour on"""
        t0 = rows[a].get('born')
        try:
            for start, w in ((SNIPE_S, LOOK), (SNIPE_S, LOOK // 3), (3600, LOOK), (6 * 3600, LOOK)):
                L = S.sigs(a, since=int(t0 + start), before=S.sig_at(t0 + start + w), most=6_001)
                if 20 <= len(L) <= 6_000:
                    return [x[0] for x in L if not x[3]]
        except (S.Late, RuntimeError, ValueError, TypeError) as e:
            log('  ', rows[a]['symbol'], type(e).__name__, str(e)[:80])
        return []
    for a, H in S.many(who, [a for a in rows if time.time() - done.get((a, 'holds'), 0) > DAY / 2], 3):
        for o in H or {}:
            put(o, a, 'holds')
        if H is not None:
            done[a, 'holds'] = time.time()
    for a in [a for a in rows if time.time() - done.get((a, 'trades'), 0) > DAY / 2]:
        W = trades(a)
        for o in W or ():
            put(o, a, 'trades')
        if W is not None:
            done[a, 'trades'] = time.time()
    save('near.pkl', near)
    save('near_done.pkl', done)
    new = [a for a in rows if a not in seen['win'] and (a, 'early') not in done]
    for a, ok in zip(new, S.many(first, new, 4)):
        random.Random(7).shuffle(ok)
        R, n = S.read(ok[:int(launch)], strict=False), 0
        for r in R.values():
            for o in r['g']:
                if any(tok == a and k == 'buy' and usd >= MIN_BUY for tok, q, k, usd in S.trades(r, o, px(r['t']))):
                    near.setdefault(o, {})[a] = 'early'
                    n += 1
        done[a, 'early'] = time.time()
        log(f"${rows[a]['symbol'][:12]}: {len(ok)} transactions after the launch, {len(R)} read, {n} buys")
        save('near.pkl', near)
        save('near_done.pkl', done)
    got = load('got.pkl', {})
    log(len(rows), 'tokens ·', len(near), 'wallets ·', dict(collections.Counter(h for w, x in near.items() for h in x.values())), '·', sum(len(x) >= 2 for x in near.values()), 'in two or more ·', sum(w not in got for w in near), 'not read yet')


# ---------------------------------------------------------------- their last 30 days
def promise(c):
    """who was in several of the risen tokens in their first minutes comes first: of the first 77 wallets read whole (02/01/2027), chosen for what they hold and trade now, none reached the bar,
    and all of them had come in days after the launch. Then who sold for more than it paid in what could be seen, and who shows up in more of these tokens"""
    T_ = c.get('trades') or {}
    won, lost = sum(b >= 50 and v >= 1.2 * b for b, v in T_.values()), sum(b >= 50 and 0 < v < .8 * b for b, v in T_.values())
    N = collections.Counter((c.get('near') or {}).values())
    return 4 * len(c['early']) + 1.5 * won - lost + .5 * min(len(c['holds']), 6) + .3 * min(len(T_), 5) + 3 * N['early'] + 1.5 * N['holds'] + N['trades']


def w_ok(c):
    return c['early'] or len(c['holds']) >= 3 or c.get('trades')


def order(cand):
    return sorted(cand, key=lambda o: (-round(promise(cand[o]), 2), o))


def events(w, R, px):
    out = []
    for h, r in R.items():
        fee = r['f'] / 1e9 * px(r['t']) if r['g'] and r['g'][0] == w else 0
        for tok, q, k, usd in S.trades(r, w, px(r['t'])):
            out.append((r['t'], r['b'], h, tok, q, k, usd if k in ('buy', 'sell') else None, fee if k in ('buy', 'sell') else 0))
    return out


def crumbs(w, R):
    """{token: how many trades of less than a few cents it signed with a pool}. S.trades calls them transfers, because no money worth the name moved; a person never does them, a machine does dozens in a row, so that a token
    looks busy: eight in one second, all its own (4UdT8G, 02/01/2027, which passed for a person with 157 of them)"""
    out = collections.Counter()
    for r in R.values():
        if r['e'] or w not in r['g']:
            continue
        for tok, q, k, _ in S.trades(r, w, 1):
            if k in ('tin', 'tout') and any(o != w and y.get(tok, 0) * q < 0 and (y.get(S.SOL, 0) + sum(y.get(d, 0) for d in S.USD) + (r['k'].get(o) or [0, 0])[1] - (r['k'].get(o) or [0, 0])[0]) * q > 0 for o, y in r['d'].items()):
                out[tok] += 1
    return dict(out)


def other_hand(w, ev, R):
    """the wallet that hands it tokens to sell, or None: twice, with two different tokens, the same wallet sent one to it alone and it began to sell within minutes (CMFo4k, 02/01/2027: six and ten seconds later).
    One person, or one group, trades with both, and the record of this one alone does not tell the story. Tokens thrown at many wallets at once are advertising, and say nothing"""
    sold, by = collections.defaultdict(list), collections.defaultdict(set)
    for e in ev:
        if e[5] in ('sell', 'tout'):
            sold[e[3]].append(e[0])
    for t, _, h, tok, _, k, _, _ in ev:
        r = R.get(h)
        if k != 'tin' or not r or w in r['g'] or not any(0 <= x - t <= HANDED for x in sold[tok]):
            continue
        give, get = [o for o, d in r['d'].items() if d.get(tok, 0) < 0], [o for o, d in r['d'].items() if d.get(tok, 0) > 0]
        if len(give) == 1 and get == [w]:
            by[give[0]].add(tok)
    return max((o for o in by if len(by[o]) >= 2), key=lambda o: len(by[o]), default=None)


def one_hand(whole):
    """{wallet: the others that move with it}, from one shared token on. Two people never do any of these by chance: make their wallets in the same two minutes and buy the same token;
    buy it in the same minutes, keep it for half a day or more and sell it in the same quarter of an hour; or, three or more of them, buy it in the same instant for the same money.
    $DEWAR, 02/01/2027: 23 wallets that looked like 23 people with one good trade each. Eleven were made in four moments and sold within eleven minutes three days later, and four bought in one slot."""
    by, out = collections.defaultdict(dict), collections.defaultdict(set)
    for w, x in whole.items():
        for t, b, _, tok, _, k, usd, _ in sorted(x['ev']):
            if k == 'buy' and usd >= MIN_BUY and tok not in by[w]:
                by[w][tok] = [t, b, usd, None]
            elif k == 'sell' and tok in by[w] and by[w][tok][3] is None:
                by[w][tok][3] = t
    toks = collections.defaultdict(list)
    for w, v in by.items():
        for tok, (t, b, usd, sold) in v.items():
            toks[tok].append((w, t, b, usd, sold, whole[w].get('made')))
    for L in toks.values():
        for i, (a, t, b, u, sold, made) in enumerate(L):
            same = [c[0] for c in L if c[2] == b and abs(c[3] - u) <= .25 * max(c[3], u)]
            if len(same) >= 3:
                out[a] |= set(same) - {a}
            for c, t2, _, _, sold2, made2 in L[i + 1:]:
                if made and made2 and abs(made - made2) <= 120 or sold and sold2 and abs(t - t2) <= 600 and abs(sold - sold2) <= 900 and min(sold - t, sold2 - t2) >= 12 * 3600:
                    out[a].add(c)
                    out[c].add(a)
    # and the same list of tokens, whatever the hour: among hundreds of new ones a day nobody picks the same three by chance (DWurjb: its six were the six of two others, and five of another two)
    L = sorted(by)
    for i, a in enumerate(L):
        for c in L[i + 1:]:
            n = len(by[a].keys() & by[c].keys())
            if n >= 3 and n >= .6 * min(len(by[a]), len(by[c])):
                out[a].add(c)
                out[c].add(a)
    return out


def awake(times):
    """the longest time a wallet went on trading without a pause of REST seconds"""
    L, best = sorted(set(times)), 0
    a = L[0] if L else 0
    for x, y in zip(L, L[1:] + [float('inf')]):
        if y - x >= REST:
            best, a = max(best, x - a), y
    return best


def quick(evs):
    """money that came back minus money that went, of the tokens it both bought and sold in what was read: is there anything here?"""
    b, s = collections.Counter(), collections.Counter()
    for _, _, _, tok, _, k, usd, _ in evs:
        if k == 'buy':
            b[tok] += usd
        elif k == 'sell':
            s[tok] += usd
    both = [t for t in b if b[t] >= MIN_BUY and s[t]]
    return len(both), sum(s[t] - b[t] for t in both)


def read(minutes=25, most=400, only=''):
    """First how many transactions each one has in the month, which is quick and drops the robots; then what is inside them, the shortest months first: what is older than a day comes at a few
    transactions a second, and one wallet with three thousand of them would hold all the others."""
    cand, got, px, end = load('cand.pkl', {}), load('got.pkl', {}), S.sol_price(), time.time() + 60 * float(minutes)
    for w, t in load('by.pkl', {}).items():
        cand.setdefault(w, {'early': {}, 'holds': {}})['trades'] = t      # in the last trades of a dozen tokens at the same time: a machine
    cand = {o: c for o, c in cand.items() if len(c.get('trades') or {}) <= EVERYWHERE}
    near = load('near.pkl', {}) if only == 'near' else {}
    for w, x in near.items():
        cand.setdefault(w, {'early': {}, 'holds': {}})['near'] = x
    todo = [w for w in order({o: c for o, c in cand.items() if (w_ok(c) if not near else c.get('near') and len(c['near']) <= EVERYWHERE)}) if w not in got and T.on_curve(T.raw(w))][:int(most)]
    log(len(todo), 'to read ·', len(got), 'read before')
    since, lists, lock = int(time.time()) - DAYS * DAY, load('lists.pkl', {}), threading.Lock()

    def keep(w, x):
        with lock:
            got[w] = x
            save('got.pkl', got)

    def count(w):
        if len(lists.get(w) or ()) == 4 or time.time() > end:
            return
        try:
            L = S.sigs(w, since=since, most=1000, end=end)
            if len(L) >= 1000 and L[0][2] - L[-1][2] < RUSH_S:          # a thousand in five days: nobody does that by hand, and one question is enough to know it
                return keep(w, {'why': 'BOT_HIGH_FREQUENCY', 'n': len(L)})
            if len(L) >= 1000:
                L = S.sigs(w, since=since, most=MAX_TXS + 1, end=end)
        except (S.Late, RuntimeError, ValueError) as e:
            return log('  ', w[:6], type(e).__name__, str(e)[:80])
        if len(L) > MAX_TXS or len(L) < MIN_TXS:
            return keep(w, {'why': 'BOT_HIGH_FREQUENCY' if len(L) > MAX_TXS else 'FEW', 'n': len(L)})
        with lock:
            # strangers write in this list too (dust), so a list without a pause proves nothing by itself: it only sends the wallet to the end of the row
            lists[w] = (len(L), [x[0] for x in L if not x[3]], L[-1][2], awake([x[2] for x in L if not x[3]]))

    def one(w):
        n, ok, at = lists[w][:3]
        if time.time() > end:
            return
        try:
            R = S.read(ok[:FIRST_LOOK], end=end, strict=False)
            k, made = quick(events(w, R, px))
            own = [r['t'] for r in R.values() if w in r['g']]
            if awake(own) >= AWAKE or max(crumbs(w, R).values(), default=0) >= CRUMBS:
                return keep(w, {'why': 'BOT_HIGH_FREQUENCY', 'n': n})
            if len(ok) > FIRST_LOOK:
                if k >= 2 and made <= 0 or k < 2:
                    return keep(w, {'why': 'LOOKED', 'n': n, 'made': round(made), 'tokens': k})
                R = S.read(ok, end=end, strict=False)
            hole = len(ok) - len(R)
            if hole <= max(3, .02 * len(ok)):
                keep(w, {'n': n, 'hole': hole, 'ev': events(w, R, px), 'from': at, 'mini': crumbs(w, R)})
                log(f'   {w[:6]} {n} transactions, {k} tokens bought and sold, {made:+,.0f} in the first look')
        except (S.Late, RuntimeError, ValueError) as e:
            log('  ', w[:6], type(e).__name__, str(e)[:80])
    S.many(count, [w for w in todo if w not in got], 6)
    save('lists.pkl', lists)
    left = sorted((w for w in todo if w in lists and w not in got), key=lambda w: (len(lists[w]) > 3 and lists[w][3] >= AWAKE, len(lists[w][1]) / (1 + max(0, promise(cand[w])))))
    log('counted:', dict(collections.Counter(x.get('why') or 'READ' for x in got.values())), '·', len(left), 'to open, of', [len(lists[w][1]) for w in left[::max(1, len(left) // 10)]], 'transactions ·', sum(len(lists[w]) > 3 and lists[w][3] >= AWAKE for w in left), 'whose list never rests')
    S.many(one, left, 5)
    log(len(got), dict(collections.Counter(x.get('why') or 'READ' for x in got.values())), S.stat)


# ---------------------------------------------------------------- the score
def prices(mints):
    """{mint: what wallet_positions needs}: the price, the pool, and when the token was born (Jupiter knows it better than the page of the pool)"""
    kept = load('market.pkl', {'at': 0, 'rows': {}})
    if time.time() - kept['at'] > 3600 or not set(mints) <= set(kept['rows']):
        rows, out = T.quotes(sorted(mints)), {}
        born = {}
        L = sorted(mints)
        for part in S.many(lambda p: S.get('https://lite-api.jup.ag/tokens/v2/search?query=' + ','.join(p), gap=1.1) or [], [L[i:i + 100] for i in range(0, len(L), 100)], 2):
            for t in part:
                at = t.get('createdAt') or (t.get('firstPool') or {}).get('createdAt')
                born[t['id']] = (datetime.fromisoformat(at.replace('Z', '+00:00')).timestamp() if at else None, t.get('symbol'), t.get('usdPrice'), t.get('liquidity'))
        for a in L:
            r, b = rows.get(a) or {}, born.get(a) or (None, None, None, None)
            at = min([x for x in (b[0], r.get('createdAt')) if x], default=None)
            out[a] = {'sym': r.get('symbol') or b[1] or '?', 'price': r.get('priceUsd') or b[2] or 0, 'liq': r.get('liquidity') or b[3] or 0, 'fdv': r.get('fdv'), 'mcap': r.get('marketCap'), 'pool': r.get('pool'), 'dex': r.get('dex'), 'created': at * 1000 if at else None}
        kept = {'at': time.time(), 'rows': out}
        save('market.pkl', kept)
    return kept['rows']


def score():
    cand, got, seen, now = load('cand.pkl', {}), load('got.pkl', {}), load('seen.pkl', {'win': {}}), time.time()
    whole = {w: x for w, x in got.items() if 'ev' in x}
    market = prices({e[3] for x in whole.values() for e in x['ev']})
    meta = {a: {'sym': m['sym']} for a, m in market.items()}
    policy = json.loads((ROOT / 'risk-intelligence/wallet-policy.json').read_text())
    first, per = {}, collections.Counter()
    for w, x in whole.items():
        f = first.setdefault(w, {})
        for t, b, _, tok, _, k, _, _ in sorted(x['ev']):
            per[w, tok] += k in ('buy', 'sell')
            if k == 'buy':
                f.setdefault(tok, (b, t))
        if 'mini' not in x:                                # read before this was counted: its transactions are kept on this machine
            x['mini'] = crumbs(w, S.read(list(dict.fromkeys(e[2] for e in x['ev'] if e[5] in ('tin', 'tout'))), strict=False))
            save('got.pkl', got)
        for tok, n in x['mini'].items():
            per[w, tok] += n
    robots = {w for (w, _), n in per.items() if n > wh.BOT_SWAPS_ONE_TOKEN} | {w for w, x in whole.items() if max(x['mini'].values(), default=0) >= CRUMBS or awake([e[0] for e in x['ev'] if e[5] in ('buy', 'sell')]) >= AWAKE}
    # who enters together: the same slot (0.4 s), again and again
    at, pair, sync = collections.defaultdict(set), collections.Counter(), collections.defaultdict(set)
    for w, f in first.items():
        for tok, (b, _) in f.items():
            for k in (b, b + 1):
                at[tok, k].add(w)
    for v in at.values():
        v = sorted(v)
        if 2 <= len(v) <= 12:
            pair.update({(v[i], v[j]) for i in range(len(v)) for j in range(i + 1, len(v))})
    for (a, b), n in pair.items():
        if n >= SYNC_MIN and n >= SYNC_SHARE * len(set(first[a]) & set(first[b])):
            sync[a].add(b)
            sync[b].add(a)
    lists = load('lists.pkl', {})
    for w, x in whole.items():
        if 'made' not in x:                                # when it was made: its oldest transaction found it empty. The first thing in the list may be only an advertisement sent to thousands of wallets at once
            r = (S.read([lists[w][1][-1]], strict=False) if lists.get(w) and lists[w][1] else {}).get(lists[w][1][-1] if lists.get(w) and lists[w][1] else None)
            k = (r or {'k': {}})['k'].get(w)
            x['made'] = r['t'] if k and k[0] == 0 and k[1] > 0 else None
    save('got.pkl', got)
    for w, L in one_hand(whole).items():
        sync[w] |= L
    out = []
    for w, x in whole.items():
        ps, st, gas, last, t24, t7 = wh.wallet_positions(x['ev'], market, meta, now)
        sc, parts = wh.wallet_score(st)
        why = []
        if w in robots:
            why.append('BOT_HIGH_FREQUENCY')
        if sum(1 for tok, (_, t) in first[w].items() if (market[tok].get('created') or 0) and 0 <= t - market[tok]['created'] / 1000 <= SNIPE_S) >= 2:
            why.append('LAUNCH_SNIPER')
        if sync.get(w):
            why.append('SYNCHRONIZED_ENTRIES')
        if st['closed'] >= 5 and st['realized_pnl_usd'] < 0 and (st['win_rate'] or 0) < .4:
            why.append('NET_LOSS_LOW_WIN_RATE')
        if st['positions_paid'] >= 5 and st['heavy_losses'] / st['positions_paid'] >= .6:
            why.append('HEAVY_LOSSES')
        out.append({'w': w, 'ps': ps, 'st': st, 'gas': gas, 'last': last, 't24': t24, 't7': t7, 'sc': sc, 'parts': parts, 'why': why})
    hope = [r['w'] for r in out if r['sc'] is not None and not r['why'] and r['st']['realized_pnl_usd'] > 0 and r['st']['closed'] >= 3]
    given = {w: other_hand(w, sorted(whole[w]['ev']), S.read(list(dict.fromkeys(e[2] for e in whole[w]['ev'] if e[5] == 'tin')), strict=False)) for w in hope}      # kept on this machine since they were read
    fund = load('fund.pkl', {})
    for w, f in zip([w for w in hope if w not in fund], S.many(lambda w: payer(w), [w for w in hope if w not in fund], 4)):
        fund[w] = f
    save('fund.pkl', fund)
    same = collections.defaultdict(list)
    for w in hope:
        if fund.get(w):
            same[fund[w]].append(w)
    group = {w: 'FUND-' + f[:4].upper() for f, v in same.items() for w in v if len(v) >= 2 or f in whole}
    group.update({f: 'FUND-' + f[:4].upper() for f in same if f in whole})
    others, done = coordinated(), []
    for r in out:
        w, st = r['w'], r['st']
        if w in others:
            r['why'].append('COORDINATED_ELSEWHERE')
        if given.get(w):
            r['why'].append('SAME_HAND')
        if w in group:
            r['why'].append('SHARED_FUNDING_GROUP:' + group[w])
        crit = {'distinct_tokens': st['positions_paid'] >= policy['min_distinct_tokens'], 'closed_positions': st['closed'] >= policy['min_verified_closed_positions'], 'realized_2x': len(set(st['tokens_2x'])) >= policy['min_realized_2x_tokens'],
                'win_rate': (st['win_rate'] or 0) >= policy['min_closed_win_rate'], 'net_pnl_positive': st['realized_pnl_usd'] > policy['min_net_realized_pnl_usd_exclusive'], 'history_days': DAYS >= policy['min_history_days'], 'independence_verified': False}
        hard = ('COORDINATED_ELSEWHERE', 'SAME_HAND', 'BOT_HIGH_FREQUENCY', 'LAUNCH_SNIPER', 'SHARED_FUNDING_GROUP', 'NET_LOSS_LOW_WIN_RATE', 'HEAVY_LOSSES')
        status = 'REJECTED' if any(y.split(':')[0] in hard for y in r['why']) else 'NO_DATA' if r['sc'] is None else 'WATCHLIST'
        r['ps'].sort(key=lambda p: (-(p['buyUsd'] + (p['openUsd'] or 0)), -(p['lastAt'] or 0)))
        done.append({'address': w, 'chain': CHAIN, 'sources': ['sol_early' if cand.get(w, {}).get('early') else 'sol_holder'], 'status': status, 'reasons': r['why'], 'score': r['sc'], 'parts': r['parts'],
                     'meetsNumericCriteria': all(v for k, v in crit.items() if k != 'independence_verified'), 'criteria': crit, 'stats': {k: round(v, 2) if isinstance(v, float) else v for k, v in st.items() if k != 'delays'},
                     'gasUsd': round(r['gas'], 2), 'lastTradeAt': r['last'], 'trades24h': r['t24'], 'trades7d': r['t7'], 'syncWith': sorted(sync.get(w, []))[:20],
                     'earlyIn': [{'token': t, 'sym': seen['win'][t]['sym'], 'room': x} for t, x in sorted((cand.get(w) or {'early': {}})['early'].items(), key=lambda y: -y[1]) if t in seen['win']],
                     'usdAccounts': [T.ata(w, m, T.TOKEN) for m in DOLLARS],        # where its dollars sit: the page asks the chain for these, because no public server tells a page what a wallet holds
                     'funder': fund.get(w) or None, 'positions': r['ps'][:60], 'positionsTotal': len(r['ps'])})
    done += [{'address': w, 'chain': CHAIN, 'sources': ['sol'], 'status': 'REJECTED', 'reasons': ['BOT_HIGH_FREQUENCY' if x['why'] == 'BOT_HIGH_FREQUENCY' else 'NO_PROFIT_IN_THE_FIRST_LOOK'], 'score': None, 'stats': {}, 'positions': []}
             for w, x in got.items() if x.get('why') in ('BOT_HIGH_FREQUENCY', 'LOOKED')]
    done.sort(key=lambda x: (x['status'] != 'WATCHLIST', -(x['score'] or -1)))
    done = [x if x['status'] == 'WATCHLIST' else {**x, 'positions': []} for x in done]
    names = {p['token'] for x in done for p in x['positions']}
    res = {'version': 1, 'chain': CHAIN, 'observedAt': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'window': {'days': DAYS}, 'policy': {'wallet': policy['version'], 'status': policy['status']},
           'method': 'Solana: early buyers of the tokens that rose and holders of several tokens that trade now; every transaction of 30 days, what the wallet gave and got in each one; Score V3 experimental (METHODOLOGY_V3.md section 1); '
                     'independence not verifiable from public data.',
           'universe': {'winners': [{'token': t, 'sym': x['sym'], 'fdv': round(x['fdv']), 'early': x['early']} for t, x in seen['win'].items()], 'candidates': len(cand), 'read': len(got)},
           'counts': dict(collections.Counter(x['status'] for x in done)), 'reasons': dict(collections.Counter(y.split(':')[0] for x in done for y in x['reasons'])), 'wallets': done,
           'market': {k: v for k, v in market.items() if k in names}, 'tokenMeta': {k: v for k, v in meta.items() if k in names}}
    OUT.write_text(json.dumps(res, ensure_ascii=False, separators=(',', ':')).replace('{"address":', '\n{"address":') + '\n')
    import wallets_v3
    kept = [x for x in done if x['status'] == 'WATCHLIST' and wallets_v3.fits(x['score'], x['stats']['closed'], x['stats']['without_best_usd']) and not x['syncWith'] and x['stats']['realized_pnl_usd'] > 0]
    log('score', res['counts'], res['reasons'], '· reach the bar of the map:', len(kept))
    for x in kept:
        s = x['stats']
        log(f"  {x['address'][:6]}…{x['address'][-4:]} {x['score']:>5} closed {s['closed']:>3} won {s['wins']:>3} 2x {s['x2']:>2} made {s['realized_pnl_usd']:>9,.0f} without best {s['without_best_usd']:>9,.0f} holds {s['hold_min']} min · open {s['open_value_usd']:,.0f} · 7d {x['trades7d']}")


def payer(w):
    f = T.first_money(w)[0]
    return f if f and T.kinds([f])[f] == 'wallet' and not T.service(f) else ''


if __name__ == '__main__':
    {'seek': seek, 'traders': traders, 'linked': linked, 'read': read, 'score': score}[sys.argv[1]](*sys.argv[2:])
