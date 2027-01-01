"""Solana, read from the chain (01/01/2027, the owner: "A gente vai criar um sistema de Solana. Mesma coisa da EVM, só que com Solana").

Only public servers, without a key. What was measured on 01/01/2027: four of them answer `getTransaction`, ~30 a second for what happened in the last half day, and only two keep the rest,
~6 a second; only two give the list of an address; the official one is slow and keeps everything. Transactions of version 1 exist since the end of 2026: whoever asks with version 0 loses about a third of them.

Two things Solana has that the EVM networks do not, and everything here leans on them:
  * the whole past of a wallet is a list (`sigs`), so nothing has to be found by reading blocks;
  * every transaction says the balance of every account before and after (`read`), so a trade is what the wallet gave and what it got, whatever the program in the middle.
A transaction is kept small (`slim`) in $NEXORA_CACHE/sol/tx.db and never asked twice."""
import collections
import concurrent.futures as cf
import json
import os
import sqlite3
import threading
import time
import urllib.error
import urllib.request
import zlib
from pathlib import Path

UA = {'content-type': 'application/json', 'user-agent': 'nexora-research/0.1', 'accept': 'application/json'}
DIR = Path(os.environ.get('NEXORA_CACHE', '/tmp/nexora-cache')) / 'sol'
SOL = 'So11111111111111111111111111111111111111112'
USDC, USDT = 'EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v', 'Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB'
USD = {USDC, USDT, 'USD1ttGY1N17NEEHLmELoaybftRBUSErhqYiQzvEmuB', '2b1kV6DkPAnxd5ixfnxCpjxmKwqjjaYmCZfHsFu24GXo'}      # USDC, USDT, USD1, PYUSD
MONEY = {SOL} | USD
SYSTEM = '11111111111111111111111111111111'
INCINERATOR = '1nc1nerator11111111111111111111111111111111'
B58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
SLOT_S = 0.4

# address, requests at the same time, seconds between two. The official one counts each kind of question by itself
NODES = {'main': ('https://api.mainnet-beta.solana.com', 4, .3), 'pnode': ('https://solana-rpc.publicnode.com', 4, .16), 'pocket': ('https://solana.api.pocket.network', 40, .022),
         'tatum': ('https://solana-mainnet.gateway.tatum.io', 3, .2)}
CAN = {'getTransaction': ('pocket', 'tatum', 'pnode', 'main'), 'getSignaturesForAddress': ('pocket', 'main'), 'getMultipleAccounts': ('tatum', 'pnode', 'main'), 'getAccountInfo': ('tatum', 'pnode', 'main'),
       'getTokenLargestAccounts': ('tatum', 'main'), 'getTokenAccountsByOwner': ('main', 'tatum'), 'getBlock': ('main', 'pocket'), 'getSlot': ('tatum', 'main'), 'simulateTransaction': ('main', 'pnode', 'tatum'),
       'getProgramAccounts': ('main',), 'getTokenSupply': ('tatum', 'main'), 'getBlockTime': ('tatum', 'main')}
stat = {}
_gate, _next, _lock, _busy = {k: threading.Semaphore(v[1] + 2) for k, v in NODES.items()}, collections.defaultdict(float), threading.Lock(), collections.Counter()


class Late(Exception):
    """the time ran out: nothing wrong with the token or the wallet"""


def _turn(node, method):
    """waits for the next moment in which this server may be asked"""
    k = (node, method) if node == 'main' else node
    with _lock:
        at = max(time.time(), _next[k])
        _next[k] = at + NODES[node][2]
    time.sleep(max(0, at - time.time()))


def _rest(node, method, s):
    """it refused: nobody asks it for a moment"""
    k = (node, method) if node == 'main' else node
    with _lock:
        _next[k] = max(_next[k], time.time() + s)


def _ask(node, method, params, timeout):
    req = urllib.request.Request(NODES[node][0], json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params}).encode(), UA)
    with urllib.request.urlopen(req, timeout=timeout) as f:
        return json.loads(f.read())


def _ahead(node, method):
    return max(0, _next[(node, method) if node == 'main' else node] - time.time())


def call(method, params, tries=9, timeout=20, end=None, first=0, names=None):
    """the answer, asked to one server after the other, the freest one first. A server that refuses waits its turn: nobody is insisted on"""
    names, err, asked = list(names or CAN[method]), None, []
    for i in range(tries):
        if end and time.time() > end:
            raise Late(method)
        if len(asked) >= len(names):
            asked = []
        node = min((x for x in names if x not in asked), key=lambda x: _ahead(x, method) + _busy[x] / NODES[x][1])
        asked.append(node)
        s = stat.setdefault(node, [0, 0])
        _busy[node] += 1
        try:
            with _gate[node]:
                _turn(node, method)
                d = _ask(node, method, params, timeout)
            e = d.get('error')
            if e is None and 'result' in d and not (method == 'getTransaction' and d['result'] is None):
                s[0] += 1
                return d['result']
            err = e or 'empty'
            if e and e.get('code') in (-32602, -32600) and 'rate' not in str(e).lower():
                raise ValueError(str(e)[:160])
        except urllib.error.HTTPError as e:
            err = f'http {e.code}'
            _rest(node, method, 1.5 if e.code == 429 else 2.5)
        except ValueError:
            raise
        except Exception as e:  # noqa: BLE001
            err = str(e)[:80]
        finally:
            _busy[node] -= 1
        s[1] += 1
        time.sleep(.15 * (i + 1) if i < len(names) else .6 * i)
    raise RuntimeError(f'{method}: {err}')


def many(fn, items, workers=14):
    with cf.ThreadPoolExecutor(workers) as ex:
        return list(ex.map(fn, items))


# ---------------------------------------------------------------- the past of an address
def sigs(address, since=0, before=None, most=10**9, end=None, until_ts=None, first=0):
    """[(signature, slot, time, failed)] newest first, back to `since`. `before` = any signature, also one of another address: the list starts at its moment.

    A server that forgot the past does not say so: it answers a short list, as if the address had been born this morning (01/01/2027: one of them keeps twelve hours, and the gateway of
    Pocket sends part of the questions to others like it). So a short list is only whole when its oldest transaction is the one that made the address, or when the server of the
    foundation, which keeps everything, says there is nothing before it."""
    out = []
    while len(out) < most:
        p = {'limit': 1000}
        if before:
            p['before'] = before
        got = call('getSignaturesForAddress', [address, p], end=end, first=first)
        for short in (0, 1):
            for r in got:
                t = r.get('blockTime') or 0
                if t and t < since:
                    return out
                out.append((r['signature'], r['slot'], t, r.get('err') is not None))
            if len(got) >= 1000:
                break
            if short:
                return out                                  # the one that keeps everything has nothing more
            if got and not out[-1][3] and born_here(address, read([out[-1][0]], end=end, strict=False).get(out[-1][0])):
                return out
            got = call('getSignaturesForAddress', [address, {'limit': 1000, **({'before': out[-1][0]} if out else p)}], tries=12, end=end, names=('main',))
        before = got[-1]['signature']
    return out


def born_here(address, r):
    """was this address made in this transaction? It had nothing before it: the list that ends here is whole"""
    return bool(r) and address in r['k'] and r['k'][address][0] == 0


_clock = []


def slot_at(ts):
    """the slot of a moment, within a minute: the clock of the chain is read twice a day, once, and kept"""
    f = DIR / 'clock.json'
    if not _clock:
        have = {int(k): v for k, v in (json.loads(f.read_text()) if f.exists() else {}).items()}
        now = call('getSlot', [])
        marks = [now - i * 108_000 for i in range(1, 90)]                 # every 12 hours, 44 days back
        todo = [m // 108_000 * 108_000 for m in marks if m // 108_000 * 108_000 not in have]

        def when(m):
            for k in range(8):
                try:
                    t = call('getBlockTime', [m + k], tries=3)
                    if t:
                        return m + k, t
                except (RuntimeError, ValueError):
                    continue
            return m, None
        for m, (n, t) in zip(todo, many(when, todo, 4)):
            if t:
                have[m] = [n, t]
        DIR.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(have))
        _clock.extend(sorted([v[1], v[0]] for v in have.values()))
        _clock.append([int(time.time()), now])
    import bisect
    i = max(1, min(len(_clock) - 1, bisect.bisect_left(_clock, [ts, 0])))
    (t0, s0), (t1, s1) = _clock[i - 1], _clock[i]
    return int(s0 + (s1 - s0) * (ts - t0) / max(1, t1 - t0))


def block(slot, details='signatures'):
    for k in range(6):                                  # some slots have no block
        try:
            return call('getBlock', [slot + k, {'encoding': 'json', 'transactionDetails': details, 'maxSupportedTransactionVersion': 1, 'rewards': False}], tries=6)
        except RuntimeError:
            continue
    return None


_sigat = {}


def time_of(slot):
    """(slot, time) of the first slot with a block from this one on"""
    for k in range(8):
        try:
            t = call('getBlockTime', [slot + k], tries=4)
            if t:
                return slot + k, t
        except (RuntimeError, ValueError):
            continue
    return None


def sig_at(ts):
    """a signature of that moment (within a few seconds), to start a list from there. The clock gives a first guess, which is far off for a day of months ago: the block there says how far"""
    ts = int(ts)
    if ts not in _sigat:
        n, top = slot_at(ts), _clock[-1][1]
        for _ in range(9):
            at = time_of(max(1, min(n, top - 40)))
            if not at:
                break
            n = at[0]
            if abs(at[1] - ts) <= 5 or at[1] < ts and n >= top - 50:
                break
            n += int((ts - at[1]) / SLOT_S) or 1
        b = block(n)
        _sigat[ts] = b['signatures'][0] if b and b.get('signatures') else None
        if not _sigat[ts]:
            raise RuntimeError(f'no block read near {ts}')     # without it a list would start today and say something else
    return _sigat[ts]


# ---------------------------------------------------------------- transactions, kept small
def _db():
    t = threading.local() if not hasattr(_db, 't') else _db.t
    _db.t = t
    if not hasattr(t, 'c'):
        DIR.mkdir(parents=True, exist_ok=True)
        t.c = sqlite3.connect(DIR / 'tx.db', timeout=60)
        t.c.execute('pragma journal_mode=wal')
        t.c.execute('create table if not exists tx(s text primary key, v blob)')
    return t.c


def slim(r):
    """{t time, b slot, f fee, e failed, g [signers], k {account: [lamports before, after]} of the ones that changed, a {token account: [owner, mint]},
    d {owner: {mint: change, in units}}, x [[from, to, lamports]] plain transfers, p [programs], n name of the first instruction of the launchpads}"""
    m, msg = r['meta'], r['transaction']['message']
    keys = [k['pubkey'] if isinstance(k, dict) else k for k in msg['accountKeys']]
    pre, post = m['preBalances'], m['postBalances']
    own, d = {}, {}
    for side, rows in ((-1, m.get('preTokenBalances') or []), (1, m.get('postTokenBalances') or [])):
        for q in rows:
            o, mint = q.get('owner'), q['mint']
            own[keys[q['accountIndex']]] = [o, mint]
            x = d.setdefault(o, {})
            x[mint] = x.get(mint, 0) + side * int(q['uiTokenAmount']['amount']) / 10 ** q['uiTokenAmount']['decimals']
    x, prog, kinds = [], [], []
    ins = list(msg.get('instructions') or []) + [i for g in m.get('innerInstructions') or [] for i in g['instructions']]
    for i in ins:
        if i.get('programId') and i['programId'] not in prog:
            prog.append(i['programId'])
        p = i.get('parsed')
        if isinstance(p, dict):
            f = p.get('info') or {}
            if i.get('program') == 'system' and p.get('type') in ('transfer', 'transferWithSeed', 'createAccount', 'createAccountWithSeed') and f.get('lamports'):
                x.append([f['source'], f.get('destination') or f.get('newAccount'), int(f['lamports'])])
            elif i.get('program') in ('spl-token', 'spl-token-2022') and p.get('type') in ('burn', 'burnChecked', 'initializeMint', 'initializeMint2', 'setAuthority'):
                kinds.append([p['type'], f.get('mint') or f.get('account'), f.get('authority') or f.get('multisigAuthority'), (f.get('tokenAmount') or {}).get('amount') or f.get('amount')])
    return {'t': r.get('blockTime'), 'b': r['slot'], 'f': m['fee'], 'e': int(m.get('err') is not None), 'g': [k['pubkey'] for k in msg['accountKeys'] if isinstance(k, dict) and k.get('signer')],
            'k': {keys[i]: [pre[i], post[i]] for i in range(len(keys)) if pre[i] != post[i]}, 'a': own, 'd': {o: {t: v for t, v in y.items() if v} for o, y in d.items() if any(y.values())},
            'x': x, 'p': prog, 'q': kinds}


# Every reading puts what it wants here, and the servers go around the readings taking one transaction from each, at their own pace. Before (01/01/2027) each reading had its own threads, and
# a transaction already taken waited behind a slow server: twelve tokens at the same time read three a second where the servers give thirty.
ENOUGH = {'pocket': 1, 'tatum': 2, 'pnode': 1, 'main': 3}      # how many times a server says "I do not have it" before it is believed. Pocket and publicnode only keep the last half day
KEEPS = ('tatum', 'main')                                    # the two that keep the rest: they are slow, so they only get what the others do not have
_wanted, _hands = collections.deque(), []


class _Wanted:
    def __init__(self, todo, end=None):
        self.jobs, self.done, self.left, self.end, self.news = collections.deque([x, 0, {}] for x in todo), collections.deque(), len(todo), end, threading.Event()
        if todo:
            with _lock:
                _wanted.append(self)
                if not _hands:
                    _hands.extend(threading.Thread(target=_hand, args=(k,), daemon=True) for k in CAN['getTransaction'] for _ in range(NODES[k][1] + (k == 'main') * 3))
                    new = list(_hands)
                else:
                    new = []
            for t in new:
                t.start()

    def stop(self):
        with _lock:
            if self in _wanted:
                _wanted.remove(self)

    def take(self, node):
        """one this server was not asked enough times about"""
        for _ in range(min(len(self.jobs), 60)):
            j = self.jobs.popleft()
            if j[2].get(node, 0) < ENOUGH[node] and (node not in KEEPS or j[2].get('pocket') or j[1] >= 3):
                return j
            self.jobs.append(j)
        return None

    def back(self, j, got=None):
        if got:
            self.done.append((j[0], got))
        elif j[1] < 30 and any(j[2].get(k, 0) < ENOUGH[k] for k in ENOUGH):
            self.jobs.append(j)
            return
        with _lock:
            self.left -= 1                                      # read, or nobody has it
        self.news.set()


def _next_job(node):
    with _lock:
        for _ in range(len(_wanted)):
            w = _wanted[0]
            _wanted.rotate(-1)
            if w.end and time.time() > w.end:
                continue
            j = w.take(node)
            if j:
                return w, j
    return None


def _hand(node):
    st = stat.setdefault(node, [0, 0])
    while True:
        if not any(w.jobs for w in list(_wanted)) or _ahead(node, 'getTransaction') > .15:
            time.sleep(.03)
            continue
        _turn(node, 'getTransaction')
        got = _next_job(node)
        if not got:
            time.sleep(.05)
            continue
        w, j = got
        j[1] += 1
        r = None
        try:
            d = _ask(node, 'getTransaction', [j[0], {'encoding': 'jsonParsed', 'maxSupportedTransactionVersion': 1, 'commitment': 'confirmed'}], 15)
            if d.get('result'):
                r = slim(d['result'])
            elif 'error' not in d:
                j[2][node] = j[2].get(node, 0) + 1
        except urllib.error.HTTPError as e:
            _rest(node, 'getTransaction', (2 if node == 'main' else .6) if e.code == 429 else 2.5)
        except Exception:  # noqa: BLE001
            pass
        st[0 if r else 1] += 1
        w.back(j, r)


def read(signatures, end=None, strict=True):
    """{signature: slim transaction}, from the cache or from the servers. strict: a hole is an error"""
    want, out, c = list(dict.fromkeys(signatures)), {}, _db()
    for i in range(0, len(want), 800):
        part = want[i:i + 800]
        for s, v in c.execute(f"select s,v from tx where s in ({','.join('?' * len(part))})", part):
            out[s] = json.loads(zlib.decompress(v))
    todo = [s for s in want if s not in out]

    w = _Wanted(todo, end)
    while w.left > 0 and not (end and time.time() > end) or w.done:
        part = [w.done.popleft() for _ in range(min(len(w.done), 400))]
        if part:
            c.executemany('insert or replace into tx values(?,?)', [(x, zlib.compress(json.dumps(r, separators=(',', ':')).encode(), 6)) for x, r in part])
            c.commit()
            out.update(part)
        elif w.left > 0:
            w.news.wait(.5)
            w.news.clear()
    w.stop()
    if strict and len(out) < len(want):
        raise Late(f'{len(want) - len(out)} of {len(want)} transactions were not read')
    return out


def prune(most=350_000):
    """the book of transactions does not grow for ever: the ones read longest ago go"""
    c = _db()
    top = c.execute('select max(rowid), count(*) from tx').fetchone()
    if top[1] > most * 1.2:
        c.execute('delete from tx where rowid <= (select rowid from tx order by rowid desc limit 1 offset ?)', (most,))
        c.commit()
        c.execute('vacuum')


# ---------------------------------------------------------------- accounts
def accounts(addresses, enc='jsonParsed'):
    out, L = {}, list(dict.fromkeys(addresses))
    parts = [L[i:i + 100] for i in range(0, len(L), 100)]
    for part, r in zip(parts, many(lambda p: call('getMultipleAccounts', [p, {'encoding': enc}]), parts, 4)):
        out.update(zip(part, r['value']))
    return out


def b58(raw):
    n, s = int.from_bytes(raw, 'big'), ''
    while n:
        n, r = divmod(n, 58)
        s = B58[r] + s
    return '1' * (len(raw) - len(raw.lstrip(b'\0'))) + s


def valid(a):
    return isinstance(a, str) and 32 <= len(a) <= 44 and all(c in B58 for c in a)


def kind(acc):
    """wallet, new (never funded or emptied), program account, token account"""
    if acc is None:
        return 'wallet'
    return 'wallet' if acc['owner'] == SYSTEM and not acc.get('executable') and (acc.get('space') or 0) == 0 else 'contract'


# ---------------------------------------------------------------- a trade is what the wallet gave and what it got
def moved(r, w):
    """({token: change}, SOL change, dollars change) of wallet w in one transaction. What it paid for opening accounts of its own is not money spent, and what came back when they closed is not
    money made; the fee of the network is given apart. Tips and the cut of a trading app stay in: the wallet did pay them."""
    d = r['d'].get(w) or {}
    mine = [a for a, (o, _) in r['a'].items() if o == w]
    lam = sum(r['k'][a][1] - r['k'][a][0] for a in [w, *mine] if a in r['k'])
    fee = r['f'] if r['g'] and r['g'][0] == w else 0
    return {t: v for t, v in d.items() if t not in MONEY}, (lam + fee) / 1e9, sum(v for t, v in d.items() if t in USD), fee / 1e9


def trades(r, w, sol):
    """[(token, change, kind, US$)] of wallet w in this transaction. kind: buy, sell, tin (came in without paying), tout. sol = price of SOL at that moment"""
    if r['e']:
        return []
    tok, s, u, _ = moved(r, w)
    if not tok:
        return []
    usd, signed, out = s * sol + u, w in r['g'], []
    up, down = [t for t, v in tok.items() if v > 0], [t for t, v in tok.items() if v < 0]
    if signed and len(up) == 1 and not down and usd <= -.05:
        return [(up[0], tok[up[0]], 'buy', -usd)]
    if signed and len(down) == 1 and not up and usd >= .01:
        return [(down[0], tok[down[0]], 'sell', usd)]
    for t, v in tok.items():                          # one token for another, or several at once: the money is the one the pools of each token moved
        m = 0
        if signed:
            for o, y in r['d'].items():
                if o != w and y.get(t, 0) * v < 0 and abs(y[t]) > .2 * abs(v):
                    q = y.get(SOL, 0) * sol + sum(z for k, z in y.items() if k in USD)
                    if q * v > 0:                     # the pool that gave the token got the money
                        m += abs(q)
        out.append((t, v, ('buy' if v > 0 else 'sell') if m >= .05 else 'tin' if v > 0 else 'tout', m))
    return out


def get(url, tries=3, timeout=20, gap=0):
    for i in range(tries):
        try:
            if gap:
                with _lock:
                    at = max(time.time(), _next.get(url.split('/')[2], 0))
                    _next[url.split('/')[2]] = at + gap
                time.sleep(max(0, at - time.time()))
            return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={k: v for k, v in UA.items() if k != 'content-type'}), timeout=timeout).read())
        except urllib.error.HTTPError as e:
            if e.code in (400, 404):
                return None
            time.sleep((6 if e.code == 429 else 2) * (i + 1))
        except Exception:  # noqa: BLE001
            time.sleep(1.5 * (i + 1))
    return None


_sol = {}


def sol_price():
    """f(time) -> US$ of one SOL, hour by hour"""
    if not _sol:
        f = DIR / 'sol_hourly.json'
        old = json.loads(f.read_text()) if f.exists() else {}
        if not old or max(map(int, old)) < time.time() - 5400:
            for before in ('', f'&before_timestamp={int(time.time()) - 41 * 86400}'):
                d = get(f'https://api.geckoterminal.com/api/v2/networks/solana/pools/Czfq3xZZDmsdGdUyrNLtRhGc47cXcZtLG4crryfu44zE/ohlcv/hour?aggregate=1&limit=1000&currency=usd&token={SOL}{before}', gap=2.3)
                old |= {str(int(x[0])): float(x[4]) for x in ((d or {}).get('data') or {}).get('attributes', {}).get('ohlcv_list') or []}
            if not old:
                raise RuntimeError('price of SOL not read')
            DIR.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps(old))
        _sol.update({int(k): v for k, v in old.items()})
    hours = sorted(_sol)

    def at(ts):
        h = int(ts // 3600 * 3600)
        return _sol.get(h) or _sol[min(hours, key=lambda x: abs(x - h))]
    return at


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)
