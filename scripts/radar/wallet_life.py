"""The life of the map's wallets, minute by minute (27/12/2026, owner: "várias wallets do site estão zeradas, inativas, quando as wallets
zerar tente rastrear para onde foi o dinheiro… observação em tempo real… remover wallets inativas, deixe as em observação, caso volte a
atividade coloque ela de volta… veja se carteiras recém criadas receberam dinheiro de outra smart wallet… cuidado com carteiras fraudulentas").

    python3 scripts/radar/wallet_life.py STATE     -> STATE/radar/life.json (the site) and life_work.json (this job)
    python3 scripts/radar/wallet_life.py           -> data/nexora_wallet_life.json (what the page starts from, before the robot runs)

Every round, for every wallet of the map, on both chains: the cash (ETH, WETH and the network's dollar), how many transactions it signed
and, every ten minutes, what its tokens are worth. From that, one state each:

  on     active: on the map.
  side   bought tokens in the second they were launched with money that somebody sent it seconds before, and the same somebody paid who
         created the token: a side wallet of the launch. Its profit is what the others lost. Off the map for good.
  zero   less than US$ 20 in cash and tokens for an hour: a temporary wallet that was emptied. Under observation, off the map.
  idle   signed nothing for 72 hours on either chain. Under observation, off the map.
  box    never paid for a purchase: the money comes from a contract that many wallets sign to. Its result is not its own. Off the map.
  copy   buys the same tokens as another wallet of the map within seconds, long after the launch, again and again: the same hand or a robot
         that copies it. The map counts them once: the one that buys first stays.

A wallet under observation comes back by itself when it moves again. box and copy are read again when the wallets are.

An emptied wallet is followed: its last signed transactions say where the money went (another wallet, a bridge, a contract), and the next
wallet is followed too, up to five steps. Every wallet found there goes to the scan queue (`next`, read by api/_scan_auto.cjs). When a
wallet of the map sends real money to a wallet that had never been used, that is written as well (`moves`).

EYES are wallets the owner asked to keep in sight for good, in any state. Every transaction they sign that moves money is written (`eyes`),
and the wallets that get it are watched from then on, so a change of wallet does not lose the trail. Money that comes in without a
transaction of theirs is written too, with who sent it (k = 'in').

An address is not a person: the page says "may belong to the same owner", never who. What could not be read is left out, never guessed.
"""
import json
import queue
import re
import sys
import threading
import time
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
import rpc  # noqa: E402

DATA = ROOT / 'data/nexora_wallet_life.json'
UA = {'content-type': 'application/json', 'user-agent': 'nexora-research/0.1'}
CHAINS = ('robinhood', 'base', 'ink')          # the same address is the same wallet on all of them
EVM = re.compile(r'0x[0-9a-f]{40}')            # the addresses these networks have (the map also has wallets of Solana)
QUOTES = {'robinhood': (('0x0bd7d308f8e1639fab988df18a8011f41eacad73', 18, 'eth'), ('0x5fc5360d0400a0fd4f2af552add042d716f1d168', 6, 'usd')),
          'base': (('0x4200000000000000000000000000000000000006', 18, 'eth'), ('0x833589fcd6edb6e08f4c7c32d4f71b54bda02913', 6, 'usd')),
          'ink': (('0x4200000000000000000000000000000000000006', 18, 'eth'), ('0x2d270e6886d130d724215a266106e6832161eaed', 6, 'usd'), ('0xe343167631d89b6ffc58b88d6b7fb0228795491d', 6, 'usd'),
                  ('0x0200c29006150606b650577bbe7b6248f58470c1', 6, 'usd'), ('0xf1815bd50389c46847f0bda824ec8da914045d14', 6, 'usd'))}      # USDC, USDG, USD₮0, USDC.e
BRIDGES = {'0x4cd00e387622c35bddb9b4c962c136462338bc31': 'Relay'}
DAY = 86400
LOW_USD = 20                    # the dust line of the project
ZERO_S = 3600                   # empty for this long before it counts (a wallet between two trades is not empty)
IDLE_S = 3 * DAY
HELD_EVERY_S = 600
SEND_USD = 50                   # a drop smaller than this is not followed
SERVICE_TXS = 1000              # a wallet with this many transactions is a service (bridge, exchange) or a robot, not the next home
HOPS, LAST, AT_ONCE = 5, 3, 6          # steps followed, transactions read of each wallet, wallets read together
NEAR_S, AFTER_S, PAIR_MIN = 20, 60, 5       # the same token within 20 s of each other, more than a minute after its launch, five times
LAUNCH_S, PAID_BLOCKS = 3, 400          # a purchase this soon after the launch; blocks read before it (40 s)
SELL, SEND, SPREAD = '0x70a08231', '0xa9059cbb', '0xe63d38ed'          # balanceOf, transfer, disperseEther
EYES = ('0xe6d48a2da6107f3e0ed72191072a25236f575994', '0x858276e9bffffa4ea1e22d2561046930755f323a', '0x9c259095294540b9e6f38aebff56a4c26cd3fa0a',
        '0x33567ea69df46a7a34fcd8c8e4395956231f79fb', '0x81fb842dfebeae723f567970ddf6c4e98b23c16b', '0xd506967bbb0a29669046f2fd74071e940feb6f79')
# wallets of the same money found by hand (27/12/2026), watched with the first one
EYE_WITH = {EYES[0]: ('0xbdf608fb197186d51e63a32b8d304626542ab8e0', '0x4061b15ab88eb1c42f89de65583120f4b680473e', '0x64d5a4305e1fb37ef5c77e3c9a4ef927f36ebaec',
                      '0xefd36be2515af70198d8211454f842b8c141fab3'),
            EYES[1]: ('0x025b3e7f3e6f190fb359ef332eb5279a341e7636',)}      # who the shared contract of four of them answers to
EYE_USD, EYE_MANY, EYE_TXS = 100, 14, 24        # money that opens a new wallet to watch, wallets watched per trail, transactions read per round
OLD = (('https://rpc.nodeflare.app/robinhood/public', .6), ('https://robinhood.api.pocket.network', 1.4))     # nodes that keep old state, and their pace


def log(*a):
    print(time.strftime('%H:%M:%S'), 'life:', *a, flush=True)


def load(path, default=None):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return default


# ---------------------------------------------------------------- the rules (pure: tested in test_life.py)
def decide(r, now):
    """The state of a wallet from its row: c = cash, h = tokens (None = not read yet), la = last time it signed, low = empty since,
    cp = the wallet it moves with (that one is on the map)."""
    if r.get('side'):
        return 'side'
    if r.get('box'):
        return 'box'
    if r.get('low') and now - r['low'] >= ZERO_S:
        return 'zero'
    if r.get('la') and now - r['la'] > IDLE_S:
        return 'idle'
    return 'copy' if r.get('cp') else 'on'


def empty_since(r, now):
    """Since when it is empty, or None: money only leaves a wallet that signs, so since its last signature. Tokens that were not read say
    nothing: it is not called empty."""
    if r.get('c') is None or r.get('h') is None or r['c'] + r['h'] >= LOW_USD:
        return None
    return r.get('low') or min(now, r.get('la') or now)


def together(entries, launch):
    """[(a, b, n, lead)]: pairs of wallets that first bought n (PAIR_MIN or more) tokens within NEAR_S of each other; lead > 0 = a was the
    first more often. Entries in the first minute of a token do not count (everybody who hunts launches is there at the same second), nor do
    tokens whose launch is not known. launch = {token: time}."""
    by_token = defaultdict(list)
    for a, ps in entries.items():
        for t, at in ps.items():
            if at and launch.get(t) and at - launch[t] > AFTER_S:
                by_token[t].append((at, a))
    n, lead = defaultdict(int), defaultdict(int)
    for rows in by_token.values():
        rows.sort()
        for i, (x, a) in enumerate(rows):
            for y, b in rows[i + 1:]:
                if y - x > NEAR_S:
                    break
                k = tuple(sorted((a, b)))
                n[k] += 1
                lead[k] += 0 if x == y else 1 if k[0] == a else -1
    return sorted((a, b, k, lead[a, b]) for (a, b), k in n.items() if k >= PAIR_MIN)


def groups(pairs):
    """The pairs joined: [sorted wallets]."""
    home = {}
    for a, b, *_ in pairs:
        s = home.get(a, {a}) | home.get(b, {b})
        for x in s:
            home[x] = s
    return sorted({tuple(sorted(s)) for s in home.values()})


def copies(pairs, rows, now):
    """{wallet: the one of its group that stays on the map}. Stays the one that buys first, among the ones that are active; then the best score."""
    first = defaultdict(int)
    for a, b, _, lead in pairs:
        first[a] += lead
        first[b] -= lead
    out = {}
    for g in groups(pairs):
        alive = [a for a in g if a in rows and decide({**rows[a], 'cp': None}, now) == 'on']
        if alive:
            stays = max(alive, key=lambda a: (first[a], rows[a].get('s') or 0))
            out |= {a: stays for a in g if a in rows and a != stays}
    return out


def side_of(buys):
    """The payer behind a wallet's launches, or None. buys = [{payer: paid the creator too?}], one per purchase in the first seconds of a
    token: two of them with the same payer, who also paid the creator, are no coincidence."""
    n = defaultdict(int)
    for pays in buys:
        for who, creator in pays.items():
            n[who] += 1 if creator else 0
    who = max(n, key=n.get, default=None)
    return who if who and n[who] >= 2 else None


def paid_itself(tx, receipt, wallet, token):
    """In a purchase, did the wallet pay? Either the transaction carried ETH, or some other token left the wallet."""
    if int(tx.get('value') or '0x0', 16) > 0:
        return True
    return any(l['topics'] and l['topics'][0] == rpc.TRANSFER and len(l['topics']) == 3 and rpc.unpad(l['topics'][1]) == wallet
               and l['address'].lower() != token for l in receipt.get('logs', []))


def money_sent(tx, chain, eth):
    """Where a signed transaction sent money: {'a': to, 'u': US$, 'k': 'wallet' | 'bridge' | 'contract'} or None (a sale, an approval…).
    contract = ETH put into a contract with instructions (a purchase, an exchange). Only the network's own money counts: lookalike tokens
    are sent around to fool who reads."""
    to, data, value = (tx.get('to') or '').lower(), tx.get('input') or '0x', int(tx.get('value') or '0x0', 16) / 1e18
    if data.startswith(SPREAD):                                # one transaction that pays many wallets: the biggest of them, and how many
        try:
            w = [data[10:][i:i + 64] for i in range(0, len(data) - 10, 64)]
            n = int(w[2], 16)
            pays = sorted(zip((int(x, 16) for x in w[4 + n:4 + 2 * n]), ('0x' + x[24:].lower() for x in w[3:3 + n]), strict=True), reverse=True)
            return {'a': pays[0][1], 'u': round(sum(v for v, _ in pays) / 1e18 * eth, 2), 'k': 'wallet', **({'m': n} if n > 1 else {})}
        except (ValueError, IndexError):
            return {'a': to, 'u': round(value * eth, 2), 'k': 'contract'}
    if to in BRIDGES:
        amount = value * eth
        for token, dec, kind in QUOTES[chain]:                 # a deposit of tokens names the token and the amount in its data
            i = data.lower().find(token[2:])
            if not amount and i > 0 and len(data) >= i + 40 + 64:
                q = int(data[i + 40:i + 104], 16) / 10 ** dec
                amount = q * (eth if kind == 'eth' else 1) if q < 1e9 else 0
        return {'a': to, 'u': round(amount, 2), 'k': 'bridge'}
    if data in ('0x', ''):
        return {'a': to, 'u': round(value * eth, 2), 'k': 'wallet'} if value > 0 else None
    q = next((q for q in QUOTES[chain] if q[0] == to), None)
    if q and data.startswith(SEND) and len(data) >= 138:
        amount, home = int(data[74:138], 16) / 10 ** q[1], '0x' + data[34:74].lower()
        return {'a': home, 'u': round(amount * (eth if q[2] == 'eth' else 1), 2), 'k': 'bridge' if home in BRIDGES else 'wallet'}
    return {'a': to, 'u': round(value * eth, 2), 'k': 'contract'} if value > 0 else None


def fell(before, now_, bought):
    """A drop in cash worth following: US$ 50 or more and a third of what it had, not explained by the purchases the feed saw."""
    return before - now_ - bought >= SEND_USD and before - now_ - bought >= before / 3


# ---------------------------------------------------------------- readings
def read_money(addresses, eth):
    """{address: {chain: (cash US$, transactions signed)}}. A chain that does not answer is missing, never zero."""
    out = {a: {} for a in addresses}
    addresses = [a for a in addresses if EVM.fullmatch(str(a))]      # an address of another kind is never sent: the servers refuse the whole batch

    def one(chain):
        n = len(QUOTES[chain])
        calls = [(t, SELL + rpc.pad(a)[2:]) for a in addresses for t, _, _ in QUOTES[chain]]
        rows = rpc.batch(chain, [c for a in addresses for c in (('eth_getBalance', [a, 'latest']), ('eth_getTransactionCount', [a, 'latest']))], tries=3)
        toks = rpc.multicall(chain, calls)
        for i, a in enumerate(addresses):
            bal, cnt, t = rows[2 * i], rows[2 * i + 1], toks[n * i:n * i + n]
            if bal is None or cnt is None or any(x is None or len(x) != 66 for x in t):
                continue
            usd = int(bal, 16) / 1e18 * eth + sum(int(x, 16) / 10 ** d * (eth if k == 'eth' else 1) for x, (_, d, k) in zip(t, QUOTES[chain], strict=True))
            out[a][chain] = (usd, int(cnt, 16))
    with ThreadPoolExecutor(3) as ex:
        for f in [ex.submit(one, c) for c in CHAINS]:
            try:
                f.result()
            except Exception as e:  # noqa: BLE001
                log('money unread', str(e)[:80])
    return out


def prices(chain, tokens):
    """{token: (price, liquidity)} from the DEX Screener, the deepest pool of each."""
    out = {}
    for i in range(0, len(tokens), 30):
        try:
            req = urllib.request.Request(f'https://api.dexscreener.com/tokens/v1/{chain}/' + ','.join(tokens[i:i + 30]), headers=UA)
            rows = json.load(urllib.request.urlopen(req, timeout=20))
        except Exception as e:  # noqa: BLE001
            raise RuntimeError(f'prices unread: {str(e)[:60]}') from None       # half the prices would look like an empty wallet
        for p in rows or []:
            t, liq = p['baseToken']['address'].lower(), (p.get('liquidity') or {}).get('usd') or 0
            if p.get('priceUsd') and (t not in out or liq > out[t][1]):
                out[t] = (float(p['priceUsd']), liq)
    return out


def read_held(chain, touched, dec):
    """{address: US$ of the tokens it still has}, never more than the liquidity of each pool. touched = {address: tokens it ever bought}."""
    keys = [(a, t) for a, ts in touched.items() for t in sorted(ts)]
    new = sorted({t for _, t in keys} - set(dec))
    got = rpc.multicall(chain, [(t, '0x313ce567') for t in new] + [(t, SELL + rpc.pad(a)[2:]) for a, t in keys])
    for t, d in zip(new, got, strict=False):
        dec[t] = int(d, 16) if d and len(d) == 66 and int(d, 16) < 40 else 18
    have = [(a, t, int(x, 16) / 10 ** dec[t]) for (a, t), x in zip(keys, got[len(new):], strict=True) if x and len(x) == 66 and int(x, 16)]
    px = prices(chain, sorted({t for _, t, _ in have}))
    out = {a: 0.0 for a in touched}
    for a, t, q in have:
        p, liq = px.get(t, (0, 0))
        out[a] += min(q * p, liq)
    return out


def old_state(calls, end):
    """Results of calls that need old state, in order (None = not read in time). Two public nodes, each at the pace it accepts."""
    out, q = [None] * len(calls), queue.Queue()
    for i in range(0, len(calls), 20):
        q.put(list(range(i, min(i + 20, len(calls)))))

    def run(url, gap):
        pace = gap
        while time.time() < end:
            try:
                ix = q.get_nowait()
            except queue.Empty:
                if all(o is not None for o in out):
                    return
                time.sleep(.2)
                continue
            t, miss = time.time(), ix
            try:
                req = urllib.request.Request(url, headers=UA, data=json.dumps([{'jsonrpc': '2.0', 'id': i, 'method': calls[i][0], 'params': calls[i][1]} for i in ix]).encode())
                got = rpc.many(json.load(urllib.request.urlopen(req, timeout=12)))
                by = {x.get('id'): x.get('result') for x in got} if isinstance(got, list) else {}
                for i in ix:
                    out[i] = by.get(i) if by.get(i) is not None else out[i]
                miss = [i for i in ix if out[i] is None]
            except Exception:  # noqa: BLE001     (429, timeouts: the same here)
                pass
            if miss:
                q.put(miss)
            pace = min(8, pace * 1.7) if miss else max(gap, pace * .9)
            time.sleep(max(0, min(end - time.time(), pace - (time.time() - t))))
    ts = [threading.Thread(target=run, args=x, daemon=True) for x in OLD]
    [t.start() for t in ts]
    [t.join() for t in ts]
    return out


def find_blocks(jobs, spans, end, cuts=3):
    """{job: block where the wallet's count of transactions reached n}, for jobs = [(address, n)]. spans keeps lo and hi of each, so a
    search that is cut goes on from there in the next round."""
    while time.time() < end:
        act = [j for j in jobs if spans[j][1] - spans[j][0] > 1]
        if not act:
            break
        ask = [(j, m) for j in act for m in sorted({spans[j][0] + (spans[j][1] - spans[j][0]) * i // (cuts + 1) for i in range(1, cuts + 1)} - set(spans[j]))]
        got = old_state([('eth_getTransactionCount', [j[0], hex(m)]) for j, m in ask], end)
        for (j, m), r in zip(ask, got, strict=True):
            if r is None:
                continue
            lo, hi = spans[j]
            spans[j] = (lo, min(hi, m)) if int(r, 16) >= j[1] else (max(lo, m), hi)
    return {j: spans[j][1] for j in jobs if spans[j][1] - spans[j][0] == 1}


def signed(chain, jobs, spans, end):
    """The n-th transactions each wallet signed: ({(address, n): (transaction, time)}, jobs that were settled). A job settled without a
    transaction is one signed before the span that was searched."""
    if not jobs:
        return {}, set()
    if chain != 'robinhood':                                  # these nodes find a transaction by its number
        got = rpc.batch(chain, [('eth_getTransactionBySenderAndNonce', [a, hex(n - 1)]) for a, n in jobs], tries=3)
        ok = {j: x for j, x in zip(jobs, got, strict=True) if x and x.get('blockNumber')}
        at = rpc.block_times(chain, sorted({int(x['blockNumber'], 16) for x in ok.values()})) if ok else {}
        return {j: (x, at.get(int(x['blockNumber'], 16))) for j, x in ok.items()}, set(jobs)
    where = find_blocks(jobs, spans, end)
    nums = sorted(set(where.values()))
    blocks = dict(zip(nums, rpc.batch(chain, [('eth_getBlockByNumber', [hex(b), True]) for b in nums], size=6, fast=True), strict=True))
    out = {}
    for (a, n), b in where.items():
        for x in (blocks.get(b) or {}).get('transactions', []):
            if x['from'].lower() == a and int(x['nonce'], 16) == n - 1:
                out[(a, n)] = (x, int(blocks[b]['timestamp'], 16))
    return out, {j for j, b in where.items() if blocks.get(b)}


def who_is(chain, address, tx, eth, end):
    """What is at the other end of a transfer: {'x': wallet | contract | service, 'n', 'c', 'new'}."""
    code, n = rpc.batch(chain, [('eth_getCode', [address, 'latest']), ('eth_getTransactionCount', [address, 'latest'])])
    money = read_money([address], eth)[address]
    out = {'n': int(n or '0x0', 16)}
    if chain in money:
        out['c'] = round(sum(m[0] for m in money.values()), 2)
        out['n'] = sum(m[1] for m in money.values())
    out['x'] = 'contract' if len(code or '0x') > 2 and not code.startswith('0xef0100') else 'service' if out['n'] >= SERVICE_TXS else 'wallet'
    if out['x'] == 'wallet' and chain == 'robinhood' and tx.get('blockNumber'):
        b = hex(int(tx['blockNumber'], 16) - 1)
        was = old_state([('eth_getTransactionCount', [address, b]), ('eth_getBalance', [address, b])], min(end, time.time() + 6))
        if None not in was:
            out['new'] = 1 if int(was[0], 16) == 0 and int(was[1], 16) == 0 else 0     # it had never been used before this money
    return out


# ---------------------------------------------------------------- the inputs of the map
def roster(state):
    """The wallets of the map: [(address, score, chain)], with the changes of the live rotation.
    Only the ones this robot can read: a wallet of Solana is on the same list of the page (one map), and its address means nothing to an EVM
    server. One of them in the questions made the whole reading of the money fail, for every wallet (seen on 02/01/2027, before it was published).
    A wallet with no row here counts as active on the page."""
    rows = {w[0]: (w[0], w[1], w[2]) for w in (load(ROOT / 'api/_share_wallets.json') or {}).get('list', []) if EVM.fullmatch(str(w[0]))}
    rot, watch = load(state / 'wallets.json', {}) if state else {}, load(ROOT / 'data/nexora_watchlist.json', {})
    if rot and rot.get('scoresAt') == watch.get('scoresAt') and rot.get('rule', 1) == watch.get('rule', 1):
        for x in rot.get('swaps', []):
            rows.pop(x['out']['a'], None)
            rows[x['in']['a']] = (x['in']['a'], x['in']['s'], 'robinhood')
    return list(rows.values())


def ink_tokens(state):
    """The tokens of the Ink list (ink_live.py), of now or of the last build."""
    d = load(state / 'ink.json') if state else None
    d = d or load(ROOT / 'data/nexora_token_radar_ink.json', {})
    return sorted({x['token'] for k in ('list', 'rejected', 'tokens') for x in d.get(k) or []})


def histories():
    """{chain: {address: positions}} of the last full reading (the big files: only when something needs them)."""
    out = {}
    for chain, name in (('robinhood', 'nexora_wallet_scores.json'), ('base', 'nexora_wallet_scores_base.json'), ('ink', 'nexora_wallet_scores_ink.json')):
        d = load(ROOT / 'data' / name, {}) or {}
        out[chain] = {w['address']: w.get('positions') or [] for w in d.get('wallets', [])}
        for a, ps in (d.get('crossChain') or {}).items():
            out[chain].setdefault(a, ps)
    return out


def check_hands(wallets, hist, work):
    """For the wallets that were not checked yet: who pays for the purchases, and who buys together."""
    paid, launch = work.setdefault('paid', {}), work.setdefault('mint', {})
    todo = [a for a, _, c in wallets if a not in paid and hist['robinhood'].get(a)]
    jobs = [(a, p['firstTx'], p['token']) for a in todo for p in sorted((p for p in hist['robinhood'][a] if p.get('buys') and p.get('firstTx')),
                                                                         key=lambda p: -(p.get('firstBuyAt') or 0))[:5]]
    txs = rpc.batch('robinhood', [('eth_getTransactionByHash', [h]) for _, h, _ in jobs], size=40)
    rcs = rpc.batch('robinhood', [('eth_getTransactionReceipt', [h]) for _, h, _ in jobs], size=40)
    seen = defaultdict(list)
    for (a, _, t), x, r in zip(jobs, txs, rcs, strict=True):
        if x and r and x['from'].lower() == a:
            seen[a].append((paid_itself(x, r, a, t), (x['to'] or '').lower()))
    for a, rows in seen.items():
        if len(rows) >= 3:
            paid[a] = {'of': len(rows), 'own': sum(1 for ok, _ in rows if ok), 'to': rows[0][1] if len({t for _, t in rows}) == 1 else None}
    entries = {a: {p['token']: p.get('firstBuyAt') for c in CHAINS for p in hist[c].get(a, []) if p.get('firstBuyAt')} for a, _, _ in wallets}
    for chain in CHAINS:                                      # the launch is read only for tokens two of them bought together
        by_token = defaultdict(list)
        for a, _, _ in wallets:
            for p in hist[chain].get(a, []):
                if p.get('firstBuyAt'):
                    by_token[p['token']].append(p['firstBuyAt'])
        need = [t for t, ats in by_token.items() if t not in launch and any(y - x <= NEAR_S for x, y in zip(sorted(ats), sorted(ats)[1:]))]
        if need:
            launch.update(launches(need) if chain == 'robinhood' else created(chain, need))
    pairs = together(entries, launch)
    work['pairs'] = pairs
    return pairs


def check_side(a, hist, work, end):
    """Is this wallet a side wallet of who launches the tokens? Reads the blocks right before each purchase made in the first seconds of a
    token: a transaction of somebody else that names the wallet, and names (or was signed for) the creator of that token."""
    launch = work.setdefault('mint', {})
    ps = sorted((p for p in hist['robinhood'].get(a, []) if p.get('buys') and p.get('firstBuyAt') and p.get('firstTx') and (p.get('realizedUsd') or 0) > 0),
                key=lambda p: -(p.get('realizedUsd') or 0))[:40]
    need = [p['token'] for p in ps if p['token'] not in launch]
    if need:
        launch.update(launches(need))
    fast = [p for p in ps if launch.get(p['token']) and p['firstBuyAt'] - launch[p['token']] <= LAUNCH_S][:6]
    if len(fast) < 2:
        return None
    buys = []
    txs = rpc.batch('robinhood', [('eth_getTransactionByHash', [p['firstTx']]) for p in fast])
    for p, t in zip(fast, txs, strict=True):
        if not t or time.time() > end:
            raise RuntimeError('launch unread')
        b = int(t['blockNumber'], 16)
        got = rpc.call('robinhood', 'eth_getLogs', [{'address': p['token'], 'topics': [rpc.TRANSFER, '0x' + '0' * 64], 'fromBlock': hex(b - 120), 'toBlock': hex(b)}], tries=3)
        maker = rpc.batch('robinhood', [('eth_getTransactionByHash', [got[0]['transactionHash']])])[0]['from'].lower() if got else None
        blocks = rpc.batch('robinhood', [('eth_getBlockByNumber', [hex(x), True]) for x in range(b - PAID_BLOCKS, b + 1)], size=20, fast=True)
        if None in blocks or not maker:
            raise RuntimeError('launch unread')
        buys.append(payers(a, maker, (x for k in blocks for x in k['transactions'])))
    return side_of(buys)


def payers(wallet, maker, txs):
    """{who: did they pay the creator too?} among the transactions of others that send money to the wallet, by itself or inside a contract
    that pays many at once (the addresses are in the data of the transaction)."""
    out = {}
    for x in txs:
        who, data = x['from'].lower(), (x.get('input') or '').lower()
        if who != wallet and int(x.get('value') or '0x0', 16) > 0 and (wallet[2:] in data or (x.get('to') or '').lower() == wallet):
            out[who] = out.get(who) or maker != wallet and (maker[2:] in data or who == maker) and maker != '0x'
    return out


def created(chain, tokens):
    """{token: when its first pool opened}, from the DEX Screener (the public Base node does not search logs that far)."""
    out = {}
    for i in range(0, len(tokens), 30):
        req = urllib.request.Request(f'https://api.dexscreener.com/tokens/v1/{chain}/' + ','.join(tokens[i:i + 30]), headers=UA)
        for p in json.load(urllib.request.urlopen(req, timeout=20)) or []:
            t, at = p['baseToken']['address'].lower(), (p.get('pairCreatedAt') or 0) / 1000
            if at and at < out.get(t, 9e12):
                out[t] = int(at)
    return out


def launches(tokens):
    """{token: time of its first mint}, from the chain."""
    zero, top, first = '0x' + '0' * 64, rpc.head('robinhood') - 60, {}

    def one(t):
        try:
            for k in range(8):
                hi = top - k * 10_000_000
                got = rpc.call('robinhood', 'eth_getLogs', [{'address': t, 'topics': [rpc.TRANSFER, zero], 'fromBlock': hex(max(0, hi - 9_999_999)), 'toBlock': hex(hi)}], tries=3) if hi > 0 else []
                if got:
                    first[t] = int(got[0]['blockNumber'], 16)
                elif t in first or hi <= 0:
                    return
        except Exception:  # noqa: BLE001     (unknown: read again next time)
            first.pop(t, None)
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(one, tokens))
    at = rpc.block_times('robinhood', sorted(set(first.values()))) if first else {}
    return {t: at[b] for t, b in first.items() if b in at}


# ---------------------------------------------------------------- following the money
def follow(todo, rows, trails, spans, eth, end):
    """One step more of the way the money of each emptied wallet took, all at once. A trail = {'n': transactions when it was read, 'go':
    [steps], 'cur': who is read now, 'b': the block where the money got there, 'done'}. What did not fit in the time goes on in the next round."""
    cur = {a: trails[a].get('cur') or a for a in todo}
    money, top = read_money(sorted(set(cur.values())), eth), rpc.head('robinhood') - 40
    jobs = {c: {a: [(w, n - k) for k in range(LAST) if (n := (money[w].get(c) or (0, 0))[1]) - k > 0] for a, w in cur.items()} for c in CHAINS}
    for a, js in jobs['robinhood'].items():
        for j in js:
            spans.setdefault(j, (trails[a].get('b') or 0, top))
    base, _ = signed('base', sorted({j for js in jobs['base'].values() for j in js}), spans, end)
    rh, settled = signed('robinhood', sorted({j for js in jobs['robinhood'].values() for j in js}), spans, end)
    for a, w in cur.items():
        if not set(jobs['robinhood'][a]) <= settled or not all(c in money[w] for c in CHAINS):
            continue                                           # not finished
        t, sent = trails[a], []
        for chain, got in (('robinhood', rh), ('base', base)):
            for j in jobs[chain][a]:
                spans.pop(j, None)
                x, at = got.get(j, (None, None))
                if x and w == a and at:                       # the exact time, in place of the estimate by the day
                    rows[a]['la'] = at if rows[a].pop('lx', None) else max(rows[a].get('la') or 0, at)
                m = money_sent(x, chain, eth) if x else None
                if m and m['u'] >= 3 and m['a'] != w:
                    sent.append(({**m, 'at': at, 'tx': x['hash'], 'ch': chain}, x))
        out = [q for q in sent if q[0]['k'] != 'contract'] or sent       # a purchase counts only when nothing was sent on
        if not out or t['go'] and max(q[0]['u'] for q in out) < t['go'][-1]['u'] / 20:
            t.update(done=1, cur=None)
            continue
        m, x = max(out, key=lambda q: q[0]['u'])
        if m['a'] == a or any(m['a'] == g['a'] for g in t['go']):
            t.update(done=1, cur=None)                         # the money went round: nothing new to say
            continue
        if m['k'] == 'wallet':
            m |= who_is(m['ch'], m['a'], x, eth, end)
        t['go'] = t['go'] + [{k: v for k, v in m.items() if v is not None}]
        more = m.get('x') == 'wallet' and (m.get('c') or 0) < LOW_USD and m.get('n') and len(t['go']) < HOPS
        t.update(cur=m['a'] if more else None, b=int(x['blockNumber'], 16) - 1 if more and m['ch'] == 'robinhood' else 0, **({} if more else {'done': 1}))


def follow_drop(d, spans, eth, end):
    """The transactions a wallet signed between two readings, when its cash fell for no purchase seen: money sent to somebody?"""
    jobs = [(d['a'], n) for n in range(d['n0'] + 1, min(d['n1'], d['n0'] + 12) + 1)]
    for j in jobs:
        spans.setdefault(j, (d['b0'], d['b1']))
    got, settled = signed('robinhood', jobs, spans, end)
    if len(settled) < len(jobs):
        return None
    out = []
    for j in jobs:
        spans.pop(j, None)
        x, at = got.get(j, (None, None))
        m = money_sent(x, 'robinhood', eth) if x else None
        if m and m['u'] >= SEND_USD and m['a'] != d['a']:
            if m['k'] == 'wallet':
                m |= who_is('robinhood', m['a'], x, eth, end)
            out.append({'at': at, 'from': d['a'], **m, 'tx': x['hash']})
    return out


def came_in(before, now_):
    """Money that got to a wallet that signed nothing in between: US$ 50 or more, and more than the price of ETH moves in a round."""
    return now_ - before >= max(SEND_USD, before * .03)


def who_paid(wallet, lo, hi, eth):
    """The biggest payment to the wallet between two blocks of the Robinhood chain: {'from', 'tx', 'at', 'u'?} or None."""
    if hi - lo > 2400:                                         # too far back to read block by block
        return None
    got = rpc.batch('robinhood', [('eth_getBlockByNumber', [hex(x), True]) for x in range(lo, hi + 1)], size=20, fast=True)
    best = None
    for k in got:
        for x in (k or {}).get('transactions', []):
            who = x['from'].lower()
            if who == wallet or not payers(wallet, '0x', [x]) and not (x.get('input') or '').lower().startswith(SEND + rpc.pad(wallet)[2:]):
                continue
            m = money_sent(x, 'robinhood', eth) or {'u': 0}
            u = m['u'] if m.get('a') == wallet and not m.get('m') else 0           # inside a contract the amount is not read: only who
            if not best or u > best.get('u', 0):
                best = {'from': who, 'tx': x['hash'], 'at': int(k['timestamp'], 16), **({'u': u} if u else {})}
    return best


def keep_eyes(eyes, trails, spans, eth, head, now, end):
    """What the wallets of EYES did since the last round. eyes = {root: {'w': {address: {'n': {chain: transactions}, 'b': block, 'c', 'la'}},
    'log': [money that moved]}}. A wallet that gets real money from one of them joins the same trail."""
    for root in EYES:
        e = eyes.setdefault(root, {'w': {root: {}}, 'log': []})
        for a in EYE_WITH.get(root, ()):
            e['w'].setdefault(a, {})
        for g in (trails.get(root) or {}).get('go') or []:
            if g.get('x') == 'wallet':
                e['w'].setdefault(g['a'], {})
    watched = [(root, w) for root, e in eyes.items() for w in e['w']]
    money = read_money(sorted({w for _, w in watched}), eth)
    todo, jobs = [], {c: set() for c in CHAINS}
    for root, w in watched:
        s, m = eyes[root]['w'][w], money[w]
        if any(c not in m for c in CHAINS):
            continue
        for c in CHAINS if 'n' in s else ():                    # a network the site began to read later: counted from now on
            s['n'].setdefault(c, m[c][1])
        had, s['c'] = s.get('c'), round(sum(m[c][0] for c in CHAINS), 2)
        if had is not None and s.get('n') == {c: m[c][1] for c in CHAINS} and came_in(had, s['c']):
            p = who_paid(w, s['b'], head + 35, eth) if time.time() < end else None
            eyes[root]['log'].append({'at': (p or {}).get('at') or now, 'from': (p or {}).get('from'), 'a': w, 'u': round(s['c'] - had, 2), 'k': 'in', 'tx': (p or {}).get('tx'), 'ch': 'robinhood'})
        if 'n' not in s:                                       # seen for the first time: from here on
            s.update(n={c: m[c][1] for c in CHAINS}, b=head)
            continue
        new = {c: list(range(s['n'][c] + 1, min(m[c][1], s['n'][c] + EYE_TXS) + 1)) for c in CHAINS}
        if any(new.values()):
            todo.append((root, w, new, all(m[c][1] <= s['n'][c] + EYE_TXS for c in CHAINS)))
            for c in CHAINS:
                jobs[c] |= {(w, n) for n in new[c]}
        else:
            s['b'] = head
    if not todo:
        return
    for w, n in jobs['robinhood']:
        spans.setdefault((w, n), (min(eyes[r]['w'][w]['b'] for r, x, _, _ in todo if x == w), head))
    got, settled = {}, set()
    for c in CHAINS:
        g, ok = signed(c, sorted(jobs[c]), spans, end)
        got |= {(c, *j): x for j, x in g.items()}
        settled |= {(c, *j) for j in ok}
    for root, w, new, whole in todo:
        s, e = eyes[root]['w'][w], eyes[root]
        if any((c, w, n) not in settled for c in CHAINS for n in new[c]):
            continue                                           # goes on in the next round, from where the search stopped
        for c in CHAINS:
            for n in new[c]:
                spans.pop((w, n), None) if c == 'robinhood' else None
                x, at = got.get((c, w, n), (None, None))
                s['la'] = max(s.get('la') or 0, at or 0) or None
                m = money_sent(x, c, eth) if x else None
                if not m or m['a'] == w or m['u'] < (EYE_USD if m['k'] == 'contract' else SEND_USD) or x['hash'] in {q['tx'] for q in e['log']}:
                    continue
                if m['k'] == 'wallet':
                    m |= who_is(c, m['a'], x, eth, end) if m['a'] not in e['w'] else {'x': 'wallet'}
                    if m['x'] == 'wallet' and m['u'] >= EYE_USD and len(e['w']) < EYE_MANY:
                        e['w'].setdefault(m['a'], {'n': {k: 0 for k in CHAINS}, 'b': int(x['blockNumber'], 16) - 1} if m.get('new') else {})
                e['log'].append({'at': at, 'from': w, **m, 'tx': x['hash'], 'ch': c})
            s['n'][c] = max([s['n'][c], *new[c]])
        if whole:
            s['b'] = head
        e['log'] = sorted(e['log'], key=lambda q: q['at'] or 0)[-60:]


# ---------------------------------------------------------------- one round
def eth_price(state):
    e = (load(state / 'activity.json', {}) or {}).get('ethUsd') if state else None
    if e:
        return e
    p = prices('robinhood', [QUOTES['robinhood'][0][0]])
    return next(iter(p.values()))[0]


def round_(state, prev, work, budget=25):
    t0, now = time.time(), int(time.time())
    eth, wallets = eth_price(state), roster(state)
    rows, was = {}, prev.get('w') or {}
    feed = (load(state / 'activity.json', {}) or {}).get('events', []) if state else []
    money = read_money([a for a, _, _ in wallets], eth)
    head = rpc.head('robinhood') - 5
    counts, drops = work.setdefault('n', {}), work.setdefault('drops', [])
    for a, s, chain in wallets:
        r = {k: v for k, v in (was.get(a) or {}).items() if k in ('c', 'h', 'la', 'lx', 'low', 'k', 'at', 'nt')}
        m, old = money[a], counts.get(a) or {}
        if all(c in m for c in CHAINS):
            cash = round(sum(m[c][0] for c in CHAINS), 2)
            moved = any(old.get(c) is not None and m[c][1] > old[c] for c in CHAINS)
            if moved:
                r['la'] = now
                r.pop('lx', None)
                bought = sum(e.get('usd') or 0 for e in feed if e['wallet'] == a and e['side'] == 'buy' and e['at'] >= (work.get('at') or now) - 120)
                if m['robinhood'][1] > (old.get('robinhood') or 0) and work.get('head') and fell(r.get('c') or 0, cash, bought):
                    drops.append({'a': a, 'b0': work['head'], 'b1': head, 'n0': old['robinhood'], 'n1': m['robinhood'][1], 'at': now})
            r['c'], counts[a] = cash, {c: m[c][1] for c in CHAINS}
            r['nt'] = {c: [m[c][1], round(m[c][0], 2)] for c in CHAINS if m[c][1] or m[c][0] >= 1}      # where it works: transactions signed and cash, chain by chain
        rows[a] = r | {'s': s, 'ch': chain}
    # the exact time of the last operation the feed saw
    for e in feed:
        r = rows.get(e['wallet'])
        if r and e['at'] > (r.get('la') or 0):
            r['la'] = e['at']
    work['head'], work['at'] = head, now

    # what the tokens are worth (every ten minutes), and who pays and who buys together (once per wallet)
    hist = None
    fresh = [a for a in rows if a not in (work.get('paid') or {}) and a not in (work.get('checked') or [])]
    late = now - (work.get('heldAt') or 0) > HELD_EVERY_S or any(r.get('h') is None for r in rows.values())
    if fresh or late:
        hist = histories()
        if late:
            for chain in CHAINS:
                touched = {a: {p['token'] for p in hist.get(chain, {}).get(a, [])} for a in rows}
                if chain == 'ink':                               # and every token of the list of Ink
                    listed = ink_tokens(state)
                    touched = {a: set(listed) | touched[a] for a in rows}
                if chain == 'robinhood':
                    for e in feed:
                        if e['wallet'] in touched:
                            touched[e['wallet']].add(e['token'])
                try:
                    work.setdefault('held', {})[chain] = read_held(chain, touched, work.setdefault('dec', {}).setdefault(chain, {}))
                    work['heldAt'] = now
                except Exception as e:  # noqa: BLE001
                    log('tokens unread', chain, str(e)[:80])
        if fresh:
            try:
                check_hands(wallets, hist, work)
                work['checked'] = sorted(rows)
            except Exception as e:  # noqa: BLE001
                log('hands unread', str(e)[:80])
    held = work.get('held') or {}
    # who launches with side wallets: one wallet per round until all of them were read (once per wallet)
    sides = work.setdefault('side', {})
    for a in [a for a in rows if a not in sides and rows[a]['ch'] == 'robinhood'][:1 if state else 99]:
        if time.time() > t0 + budget * .6:
            break
        try:
            sides[a] = check_side(a, hist or (hist := histories()), work, t0 + budget) or 0
        except Exception as e:  # noqa: BLE001     (read again in the next round)
            log('launches unread', a[:10], str(e)[:60])
            break
    # the last signature of the ones nobody saw move yet: read once, in the old state
    end = t0 + budget
    unknown = [a for a, r in rows.items() if not r.get('la')]
    if unknown:
        back = (1, 2, 3, 5, 7, 14)
        got = old_state([('eth_getTransactionCount', [a, hex(head - d * 10 * DAY)]) for a in unknown for d in back], end)
        gb = rpc.batch('base', [('eth_getTransactionCount', [a, hex(rpc.head('base') - 20 - d * 5 * DAY)]) for a in unknown for d in back])
        gi = rpc.batch('ink', [('eth_getTransactionCount', [a, hex(rpc.head('ink') - 20 - d * DAY)]) for a in unknown for d in back])
        for i, a in enumerate(unknown):
            part = [x[i * len(back):][:len(back)] for x in (got, gb, gi)]
            if any(None in x for x in part) or not counts.get(a):
                continue
            d = next((d for k, d in enumerate(back) if any(int(x[k], 16) < counts[a].get(c, 0) for x, c in zip(part, CHAINS, strict=True))), 30)
            rows[a]['la'] = now - d * DAY + 3600 if d > 1 else now - 43200
            rows[a]['lx'] = 1                                   # an estimate, by the day

    for a, r in rows.items():
        if all(a in (held.get(c) or {}) for c in CHAINS):
            r['h'] = round(sum(held[c][a] for c in CHAINS), 2)
        if sides.get(a):
            r['side'] = sides[a]
        p = (work.get('paid') or {}).get(a)
        if p and not p['own']:
            r['box'] = p['to'] or 1
        low = empty_since(r, now)
        if low:
            r['low'] = low
        else:
            r.pop('low', None)
    for a, stays in copies(work.get('pairs') or [], rows, now).items():
        rows[a]['cp'] = stays

    # where the money of the emptied ones went, a few steps per round
    trails, spans = work.setdefault('trail', {}), {tuple(k): tuple(v) for k, v in work.get('spans') or []}
    todo = []
    for a, r in rows.items():
        r['k'] = decide(r, now)
        if r['k'] != 'zero' and not (r['k'] == 'side' and r.get('low') and now - r['low'] >= ZERO_S):
            continue
        n = sum((counts.get(a) or {}).values())
        if (trails.get(a) or {}).get('n') != n:
            trails[a] = {'n': n, 'go': []}
        if not trails[a].get('done'):
            todo.append(a)
    todo.sort(key=lambda a: -rows[a]['s'])
    while todo and time.time() < end - 4:
        try:
            follow(todo[:AT_ONCE], rows, trails, spans, eth, end)
        except Exception as e:  # noqa: BLE001     (the next round goes on from here)
            log('trail unread', str(e)[:80])
            break
        todo = [a for a in todo if not trails[a].get('done')]
    # the exact hour the stopped ones signed for the last time
    stopped = [(a, counts[a]['robinhood']) for a, r in rows.items() if r['k'] == 'idle' and r.get('lx') and counts.get(a) and counts[a]['robinhood']][:AT_ONCE]
    if stopped and time.time() < end - 8:
        for j in stopped:
            spans.setdefault(j, (0, head - 40))
        try:
            got, settled = signed('robinhood', stopped, spans, end)
            base = {}
            for c in CHAINS[1:]:
                base |= {(a, n, c): x for (a, n), x in signed(c, [(a, counts[a][c]) for a, _ in stopped if counts[a].get(c)], spans, end)[0].items()}
            for a, n in stopped:
                if (a, n) in settled:
                    spans.pop((a, n), None)
                    last = max([x[1] or 0 for k, x in {**got, **base}.items() if k[0] == a] or [0])
                    if last:
                        rows[a]['la'] = last
                        rows[a].pop('lx', None)
        except Exception as e:  # noqa: BLE001
            log('last signature unread', str(e)[:80])
    moves = [m for m in prev.get('moves') or [] if now - (m.get('at') or 0) < 3 * DAY]
    left = []
    for d in drops:
        if now - d['at'] > DAY:
            continue
        got = follow_drop(d, spans, eth, end) if time.time() < end else None
        if got is None:
            left.append(d)
        else:
            moves += [m for m in got if m['tx'] not in {x['tx'] for x in moves}]
    try:
        keep_eyes(work.setdefault('eyes', {}), trails, spans, eth, head - 35, now, max(end, time.time() + 8))
    except Exception as e:  # noqa: BLE001     (read again in the next round)
        log('eyes unread', str(e)[:80])
    work['drops'], work['spans'] = left[-40:], [[list(k), list(v)] for k, v in spans.items()][-400:]

    for a, r in rows.items():
        k = decide(r, now)
        r['at'] = r['at'] if r.get('at') and (was.get(a) or {}).get('k') == k else now      # in this state since
        r['k'] = k
        if k in ('zero', 'side') and trails.get(a, {}).get('go'):
            r['go'] = trails[a]['go']
    for a in list(trails):
        if a not in rows:
            trails.pop(a)
    # who to analyse next: the wallets the money went to, alive ones first
    heirs = {}
    for a, r in rows.items():
        for g in r.get('go') or []:
            if g.get('x') == 'wallet' and (g.get('n') or 0) >= 3:
                heirs[g['a']] = {'a': g['a'], 'from': a, 'c': g.get('c') or 0}
    for m in moves:
        if m.get('x') == 'wallet' and (m.get('n') or 0) >= 3:
            heirs.setdefault(m['a'], {'a': m['a'], 'from': m['from'], 'c': m.get('c') or 0})
    nxt = sorted((h for x, h in heirs.items() if x not in rows), key=lambda h: -h['c'])[:20]
    n = defaultdict(int)
    for r in rows.values():
        n[r['k']] += 1
    out = {'version': 1, 'at': now, 'eth': round(eth, 2), 'count': dict(n), 'w': rows, 'moves': sorted(moves, key=lambda m: -(m.get('at') or 0))[:30], 'next': nxt,
           'eyes': {r: {'w': [{'a': a, 'c': s.get('c'), 'la': s.get('la')} for a, s in e['w'].items()], 'log': e['log'][-12:][::-1]} for r, e in (work.get('eyes') or {}).items()}}
    log(' '.join(f'{k} {v}' for k, v in sorted(n.items())), f'| followed {sum(1 for t in trails.values() if t.get("done"))} of {len(trails)}, moves {len(moves)}, next {len(nxt)}, {time.time() - t0:.0f}s')
    return out, work


def main(argv):
    first = load(DATA, {}) or {}
    if len(argv) > 1:
        state = Path(argv[1]) / 'radar'
        prev, work = load(state / 'life.json'), load(state / 'life_work.json')
        prev, work = (prev, work) if prev and work else (first.get('life') or {}, first.get('work') or {})
        out, work = round_(state, prev, work)
        state.mkdir(parents=True, exist_ok=True)
        (state / 'life.json').write_text(json.dumps(out, separators=(',', ':')) + '\n')
        (state / 'life_work.json').write_text(json.dumps(work, separators=(',', ':')) + '\n')
    else:
        out, work = round_(None, first.get('life') or {}, first.get('work') or {}, budget=80)
        DATA.write_text(json.dumps({'life': out, 'work': work}, separators=(',', ':')) + '\n')


if __name__ == '__main__':
    main(sys.argv)
