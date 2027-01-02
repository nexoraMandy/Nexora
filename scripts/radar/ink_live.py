"""INK AO VIVO: the Ink part of the TOP TOKENS (owner, 28/12/2026: "possibilidade de leitura de tokens e wallets na rede [Ink],
priorizando mais tokens"). The same job base_live.py does for Base, and the same list rules (its functions are used here).

The analysis of a token is the one of the scan queue of the site, run by scripts/radar/scan_tokens.cjs: on Ink nobody answers for the
contract (GoPlus and Honeypot.is do not know the chain), so the code of the contract is read and a sale is simulated from the addresses of
real buyers (api/_scan_evm.cjs); the dev, his side wallets, the pool and the wallets of the site that traded it are read on the chain.

One call = one short turn (.github/workflows/radar-ink.yml calls it again and again):
  1. who is read: what the queue accepted (GET SITE/api/scan?passed=1, `ink`), then the tokens of the list, the one read longest ago first,
     then new ones: what trades on Ink (GeckoTerminal, DEX Screener) and what the wallets of the site received there since the last turn;
  2. a new token whose market fails is not read at all; one that failed is read again after a while, never when it is out for good;
  3. no token is started after TURN_S; the next turn goes on from there.

  python3 scripts/radar/ink_live.py STATE_DIR OUT_DIR       reads STATE_DIR/radar/ink_work.json and activity.json (vetoes of watch.py);
      writes in OUT_DIR ink.json (public, /api/activity `ink`), ink_work.json and dvi/<token>.json (public: the dev maps)
  python3 scripts/radar/ink_live.py --build OUT_DIR         the list of OUT_DIR goes to data/ for the next build of the site
"""
import json
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import base_live as B  # noqa: E402  (its list rules; importing it sets the Base constants of the engines, which are not used here)
import behind  # noqa: E402
import cross  # noqa: E402
import pool_lp  # noqa: E402
import record  # noqa: E402
import rpc  # noqa: E402

top10, bt, token_gate, wallets_v3, project_check = B.top10, B.bt, B.bt.token_gate, B.wallets_v3, B.project_check
token_radar = bt.token_radar
CHAIN = 'ink'
token_radar.CHAIN = CHAIN                                # quotes, candidates and paid profiles of Ink
B.UNREAD.update({'CONTRACT_UNREAD', 'SELL_TEST_UNREAD', 'SCAN_TIMEOUT', 'DEEP_INCOMPLETE'})
ROOT = bt.ROOT
OUT, WATCH = ROOT / 'data/nexora_token_radar_ink.json', ROOT / 'data/nexora_deep_watch_ink.json'
SCANNER = Path(__file__).parent / 'scan_tokens.cjs'
TURN_S = 8 * 60
LIST_S = 6 * 60                  # a token of the list read less than this ago waits
FIND_S = 12 * 60                 # how often the market is searched
ASK = ('HKT%20ink', 'HKT', 'wNVDAx', 'wSPYx', 'wQQQx', 'wTSLAx', 'ink')      # what many pools of Ink are quoted in
MAX_NEW = 14                     # new tokens read in one turn
AGAIN = {'veto': 30 * 86400, 'no': 3 * 3600, 'unread': 1200}      # a token that did not enter is read again after this
SEEN_KEEP_S = 30 * 86400
WALLET_SPAN = 10_000             # blocks per query without a contract address (rpc-qnd, 28/12/2026)
DAY_BLOCKS = 86400
MONEY = {'0x4200000000000000000000000000000000000006', '0x2d270e6886d130d724215a266106e6832161eaed', '0xe343167631d89b6ffc58b88d6b7fb0228795491d',
         '0x0200c29006150606b650577bbe7b6248f58470c1', '0xf1815bd50389c46847f0bda824ec8da914045d14', '0x73e0c0d45e048d25fc26fa3159b0aa04bfa4db98'}      # ETH, dollars and kBTC
SKIP = {'KHYPE', 'WHYPE', 'WETH', 'USDC', 'USDT', 'USDG', 'USD₮0', 'KBTC', 'WBTC', 'CBBTC', 'WSTETH', 'WEETH', 'RSETH', 'EZETH',
        'INK'}      # a token that carries the network's own name would be taken for the token of the network
log = B.log
start = time.time()


def get(url, spacing=0.3):
    return token_radar.get(url, spacing=spacing)


def row_of(tok, ps, now, policy, on):
    """A token as DEX Screener quotes it, in the format of the radar rows. None = nothing to read."""
    num = token_radar.num
    p = token_radar.best_pair(ps)
    sym = p['baseToken']['symbol']
    if sym.upper() in token_radar.SKIP_SYMBOLS or sym.upper() in SKIP or tok in MONEY:
        return None
    vol, txn, chg = p.get('volume') or {}, p.get('txns') or {}, p.get('priceChange') or {}
    created = min((q['pairCreatedAt'] for q in ps if q.get('pairCreatedAt')), default=0) / 1000
    fdv, mcap = num(p.get('fdv')), num(p.get('marketCap'))
    value, cap = fdv or mcap, policy['market_cap']
    return {
        'token': tok, 'symbol': sym[:20], 'name': (p['baseToken'].get('name') or '')[:40], 'pool': p['pairAddress'].lower(), 'dex': p.get('dexId'), 'url': p.get('url'),
        'priceUsd': num(p.get('priceUsd')), 'fdv': fdv, 'marketCap': mcap, 'liquidity': num((p.get('liquidity') or {}).get('usd')) or 0, 'quoteUsd': pool_lp.quote_usd(p), 'quote': ((p.get('quoteToken') or {}).get('address') or '').lower() or None,
        'volume': {k: num(vol.get(k)) for k in ('m5', 'h1', 'h6', 'h24')}, 'change': {k: num(chg.get(k)) for k in ('m5', 'h1', 'h6', 'h24')},
        'txns': {k: (txn.get(k) or {}) for k in ('m5', 'h1', 'h6', 'h24')}, 'createdAt': int(created), 'categories': ['NEW'] if now - created <= 48 * 3600 else [],
        'band': 'EARLY' if value and value <= cap['early_upper_usd'] else 'ALPHA' if value and value <= cap['alpha_upper_usd'] else 'ABOVE_ALPHA' if value else 'UNKNOWN',
        'buyers': [], 'holders': [], 'info': token_radar.project_links(ps), 'chain': CHAIN, 'on': on,
    }


def traded_now():
    """Tokens of the pools that trade today, and those that paid for a profile on DEX Screener."""
    found = set()
    for path in ('trending_pools?page=1', 'trending_pools?page=2', 'new_pools?page=1', 'pools?page=1&sort=h24_volume_usd_desc', 'pools?page=2&sort=h24_volume_usd_desc', 'pools?page=3&sort=h24_volume_usd_desc', 'pools?page=1&sort=h24_tx_count_desc'):
        for p in (get(f'https://api.geckoterminal.com/api/v2/networks/{CHAIN}/{path}', 2.3) or {}).get('data', []):
            for side in ('base_token', 'quote_token'):         # of a pool of two tokens (many are quoted in $HKT) either one can be the token
                found.add(str((((p.get('relationships') or {}).get(side) or {}).get('data') or {}).get('id', '')).split('_')[-1].lower())
    for path in ('token-profiles/latest/v1', 'token-boosts/latest/v1', 'token-boosts/top/v1'):
        for p in get('https://api.dexscreener.com/' + path) or []:
            if p.get('chainId') == CHAIN:
                found.add(str(p.get('tokenAddress')).lower())
    # GeckoTerminal does not see the trades of the pools quoted in $HKT or in stocks (28/12/2026: $DAWN, $SIPHON and $INKAT), so they are asked of DEX Screener
    pairs = [p for q in ASK for p in (get('https://api.dexscreener.com/latest/dex/search?q=' + q) or {}).get('pairs') or []] + (get(f'https://api.dexscreener.com/token-pairs/v1/{CHAIN}/0x4200000000000000000000000000000000000006') or [])
    for p in pairs:
        if p.get('chainId') == CHAIN:
            found |= {str((p.get(side) or {}).get('address')).lower() for side in ('baseToken', 'quoteToken')}
    return {t for t in found if wallets_v3.ADDRESS.fullmatch(t)}


def site_wallets():
    return [a for a, _ in json.loads((ROOT / 'api/_scan_data.json').read_text()).get('site') or []]


def wallets_got(work, head):
    """{token: how many wallets of the site received it} since the last turn (a day at most). An airdrop counts too: the market and the
    analysis decide, and only a trade the wallet signed ever links it to a token."""
    lo = max((work.get('wto') or 0) + 1, head - DAY_BLOCKS)
    who = [rpc.pad(a) for a in site_wallets()]
    if lo > head or not who:
        return {}
    got = {}
    for lg in rpc.logs(CHAIN, lo, head, [rpc.TRANSFER, None, who], span=WALLET_SPAN, workers=3):
        if len(lg['topics']) == 3:
            got.setdefault(lg['address'].lower(), set()).add(rpc.unpad(lg['topics'][2]))
    work['wto'] = head
    return {t: len(w) for t, w in got.items() if t not in MONEY}


def due(seen, tok, now):
    """Is this token, read before and refused, worth another reading now?"""
    s = seen.get(tok)
    return not s or now - s['at'] >= AGAIN.get(s['k'], 3600)


def outcome(why):
    s = set(why)
    return 'veto' if s & B.PERMANENT else 'unread' if s <= B.UNREAD else 'no'


def shared(work):
    """Wallets that launched 4 or more of the tokens read: a launch robot, the dev cannot be known."""
    return sorted(a for a, n in Counter((work.get('signers') or {}).values()).items() if n >= token_gate.SHARED_DEPLOYER)


def fill(row, got, policy):
    """What the analysis read goes on the row (the format of base_tokens.py)."""
    res, r2, g = got['result'], got.get('row') or {}, got.get('gate') or {}
    row.update({k: r2[k] for k in ('drawdownPct', 'lifeDropPct', 'floor') if r2.get(k) is not None})
    why = [c for c in res['reasons'] if c != 'SCAN_TIMEOUT' or len(res['reasons']) == 1]
    if not why and not res['passed']:
        why = ['DEEP_INCOMPLETE']                            # never passes without the whole reading
    row['gateReasons'] = sorted(set(token_gate.excused(row, why)))
    row['gate'] = {k: g.get(k) for k in ('devStatus', 'sellers24h', 'traders24h', 'lastTradeAt', 'holders', 'burns', 'checkedAt')} | {'saleTest': [g['sale'].get('sold') or 0, g['sale'].get('tried') or 0] if g.get('sale') else None, 'devStatus': 'CLEAN' if g.get('devStatus') not in ('SOLD', 'SPREAD', 'SHARED_DEPLOYER') else g['devStatus']}
    score = dict(json.loads((ROOT / 'api/_scan_data.json').read_text()).get('site') or [])
    row['links'] = got.get('links') or []
    row['buyers'] = [{'wallet': x['a'], 'score': score.get(x['a'], 50), 'at': x['at']} for x in row['links'] if x.get('b')]
    row['holders'] = [{'wallet': x['a'], 'usd': x['h']} for x in row['links'] if x.get('h')]
    return row


def scan(tokens, work, until):
    """tokens = [(token, on the site)]. Returns {token: what scan_tokens.cjs read}."""
    if not tokens:
        return {}
    with tempfile.TemporaryDirectory() as d:
        jobs, out = Path(d) / 'jobs.json', Path(d) / 'out.json'
        jobs.write_text(json.dumps({'chain': CHAIN, 'until': int(until * 1000), 'shared': shared(work), 'tokens': [{'token': t, 'on': 1 if on and t not in token_gate.LEFT else 0} for t, on in tokens]}))
        try:
            subprocess.run(['node', str(SCANNER), str(jobs), str(out)], timeout=max(60, until - time.time() + 330), check=False)
        except subprocess.TimeoutExpired:
            log('the analysis passed its time: what was read counts')
        return top10.load_json(out, None) or {}


def write(work, out_dir, now, head, state):
    out = Path(out_dir)
    if (out / 'dvi').exists():
        shutil.rmtree(out / 'dvi')
    (out / 'dvi').mkdir(parents=True)
    behind.right_all(work)
    ts = work['tokens']
    clean = sorted((t for t, w in ts.items() if w['st'] == 'CLEAN' and not w.get('ob') and not project_check.suspect(w) and not B.names.suspect(w) and not B.hands.suspect(w, now)),
                   key=lambda t: (token_gate.thin(ts[t]['row'], ts[t].get('g')), ts[t].get('o') if ts[t].get('o') is not None else 1e9))[:B.MAX_LIST]
    for t in clean:
        ts[t]['sh'] = 1                                     # on the list: never hidden again to be read (hands.suspect)
    page = {
        'version': 1, 'chain': CHAIN, 'at': int(now), 'updatedAt': datetime.fromtimestamp(now, timezone.utc).isoformat(timespec='seconds'),
        'slow': True, 'fullAt': work.get('full'), 'read': len(work.get('seen') or {}) + len(ts), 'std': token_gate.use_standard(),
        'list': [B.public(t, ts[t]) for t in clean],
        'rejected': B.off_list(ts, B.public),
        'events': work['events'], 'note': 'Observation only. Not approved, not a buy signal.'}
    # the wallets behind each refused one: beside it on the page, and in the robot's own book (behind.py)
    top10.write_json(out / 'behind_ink.json', {'version': 1, 'at': int(now), 'tokens': behind.add('ink', state, page['rejected'], work)})
    top10.write_json(out / 'cross_ink.json', cross.run('ink', CHAIN, state, page['rejected'], work, now))      # who bought each one in its first minute
    top10.write_json(out / 'ink.json', page)
    record.keep(out, 'ink', CHAIN, page, now, log=B.log)            # every token that entered the list stays on the record (the page SIGNALS)
    for t, w in ts.items():
        if w.get('map'):
            top10.write_json(out / 'dvi' / f'{t}.json', w['map'])
    work['watch'] = watch_rows(ts, head)
    top10.write_json(out / 'ink_work.json', work)


def watch_rows(ts, head):
    """The wallets linked to the dev of each clean token, for the live veto (watch.py)."""
    return [{'token': t, 'symbol': w['row']['symbol'], 'dev': behind.dev_of(w), 'members': sorted(w['e']['deep']['members']), 'from': w['e']['deep'].get('checkedTo') or head,
             'mintTx': w['e']['mint']['tx'], 'pool': w['row']['pool']} for t, w in ts.items()
            if B.kind(w['why']) != 'perm' and ((w.get('e') or {}).get('deep') or {}).get('status') == 'CLEAN' and w['e'].get('mint')]


def fallen(work, shown, rows, now):
    """A token the page was published with and this robot refused goes to the rejected ones, with the reason: the page still shows it as
    passed, with a buy button ($SUMI, 28/12/2026). One that was only not read is not a refusal. Pure."""
    for t in sorted(shown):
        s = work['seen'].get(t)
        if t in work['tokens'] or not s or s['k'] not in ('veto', 'no') or t not in rows:
            continue
        w = work['tokens'][t] = {'st': 'CLEAN', 'why': [], 'row': {k: rows[t][k] for k in B.ROW if rows[t].get(k) is not None}, 'e': {}, 'try': s['at'], 'mc': int(now), **{k: 1 for k in ('fv', 'cv') if s.get(k)}}
        B.reject(work, t, w, s['why'], now)
        work['seen'].pop(t)


def farm_again(work):
    """Refused as a farm by the count that took the wallets that deliver the operations of smart accounts (ERC-4337) for buyers of one owner
    (28/12/2026, $SUMI and $KUTTLE; corrected in api/_scan_trades.cjs). Whoever has no other reason to be out for good is read again, once:
    `fv` marks what was read with the new count."""
    alone = lambda x: 'WALLET_FARM' in x['why'] and not x.get('fv') and not (set(x['why']) - {'WALLET_FARM'}) & B.PERMANENT  # noqa: E731
    for t in [t for t, s in work['seen'].items() if alone(s)]:
        work['seen'].pop(t)
    for t in [t for t, w in work['tokens'].items() if w['st'] == 'REJECTED' and alone(w)]:
        work['tokens'].pop(t)
        work['events'] = [e for e in work['events'] if e['token'] != t]


READ_WRONG = {'BLACKLIST', 'MINTABLE_BY_OWNER', 'WALLETS_BLOCKED', 'CONTRACT_UNREAD'}


def contract_again(work, now):
    """Refused for good only by what the old reader of contracts took for a danger (corrected 1/1/2027, $PRIM and $GPU; api/_scan_evm.cjs): freezing the
    art of the token, a "mint..." that only answers, a number of a sum, holders whose lock they can undo alone. Whoever has no other reason to be out
    for good is read again, once: `cv` marks what was read with the new one. Refused again when the danger is real."""
    alone = lambda x: set(x['why']) & READ_WRONG and not x.get('cv') and not (set(x['why']) - READ_WRONG) & B.PERMANENT  # noqa: E731
    due_now = {'at': int(now) - AGAIN['no'] - 1, 'k': 'no', 'cv': 1}      # kept in the book, so it is looked for even when no list of the market shows it
    for s in work['seen'].values():
        if s['k'] == 'veto' and alone(s):
            s.update(due_now)
    for t in [t for t, w in work['tokens'].items() if w['st'] == 'REJECTED' and alone(w)]:
        w = work['tokens'].pop(t)
        work['seen'][t] = {'why': w['why'][:6], 's': (w.get('row') or {}).get('symbol') or '?', **due_now}
        work['events'] = [e for e in work['events'] if e['token'] != t]


def order(fresh, page, old, new, rows):
    """The reading order of a turn: accepted in the scan queue, on the page but never read here (they stay out of the live list until
    then), the list (oldest reading first), new ones. A turn reads ~17 tokens: whoever is behind the list waits for the next ones."""
    return [(t, False) for t in fresh if t in rows] + [(t, True) for t in sorted(page) if t in rows] + [(t, True) for t in old] + [(t, False) for t in new[:MAX_NEW]]


def main(state_dir, out_dir):
    state, now, until = Path(state_dir) / 'radar', time.time(), start + TURN_S
    policy = json.loads((ROOT / 'risk-intelligence/policy.json').read_text())
    work = top10.load_json(state / 'ink_work.json', None) or {'version': 1, 'tokens': {}, 'events': []}
    ts, seen, signers = work['tokens'], work.setdefault('seen', {}), work.setdefault('signers', {})
    farm_again(work)
    contract_again(work, now)
    B.veto(work, (top10.load_json(state / 'activity.json', None) or {}).get('veto') or [], now)
    token_gate.use_standard(work.get('std'))
    head = rpc.head(CHAIN) - 5
    mine = sorted((t for t, w in ts.items() if B.kind(w['why']) != 'perm'), key=lambda t: ts[t].get('try') or 0)
    fresh = B.merge_accepted(work, top10.fetch_accepted(CHAIN) or [], now)
    # what the page was published with and this robot never read: first of all, or it would leave the site until its turn came
    shown = {t['token'] for t in (top10.load_json(OUT, None) or {}).get('tokens', [])}
    page = shown - set(ts) - set(seen)
    found, bought = set(), {}
    if now - (work.get('full') or 0) >= FIND_S:
        found = traded_now() | {t for t, s in seen.items() if s['k'] != 'veto'}      # one refused before is looked at again even when no list shows it
        try:
            bought = wallets_got(work, head)
        except Exception as e:  # noqa: BLE001   the search goes on without the wallets; the same blocks are read next time
            log('wallets on Ink not read:', type(e).__name__, str(e)[:100])
        work['full'] = int(now)
    want = set(mine) | set(fresh) | page | {t for t in shown if seen.get(t, {}).get('k') in ('veto', 'no')} | {t for t in found | set(bought) if t not in ts and due(seen, t, now)}
    pairs, rows = token_radar.dex_pairs(sorted(want)), {}
    for t in want:
        r = row_of(t, pairs[t], now, policy, t in ts) if pairs.get(t) else None
        if r:
            rows[t] = r
    token_gate.mark_market(rows.values(), policy, measure=len(found) > 0)
    work['std'] = token_gate.use_standard()
    fallen(work, shown, rows, now)                           # refused in a turn before: not read again as if it were new
    new = [t for t in rows if t not in ts and t not in fresh and t not in page and not token_gate.market_reasons(rows[t], policy)]
    new.sort(key=lambda t: (t in seen, -bought.get(t, 0), -((rows[t]['volume'].get('h24')) or 0)))
    old = [t for t in mine if t in rows and now - (ts[t].get('try') or 0) >= LIST_S]
    log(f'ink turn: {len(found)} trading, {len(bought)} received by wallets of the site, {len(new)} new with a market, {len(old)} of the list, {len(page)} of the page, {len(fresh)} accepted')
    got = scan(order(fresh, page, old, new, rows), work, until)
    now, done = time.time(), []
    for t, g in got.items():
        res = g.get('result')
        if not res:
            log('  not read', t, g.get('error'))
            continue
        r = fill(rows[t], g, policy)
        if not r['gateReasons']:
            r['dexPaid'] = token_radar.dex_paid(t)
        mint = (g.get('entry') or {}).get('mint')
        if mint:
            signers[t] = mint['signer']
            if not r['createdAt']:
                r['createdAt'] = int(now - (head - mint['block']) * rpc.BLOCK_S[CHAIN])
        if r['gateReasons'] and t not in ts:
            seen[t] = {'at': int(now), 'k': outcome(r['gateReasons']), 'why': r['gateReasons'][:6], 's': r['symbol'], 'fv': 1, 'cv': 1}
        else:
            seen.pop(t, None)
        done.append(r)
    if work['tokens'].keys() & {r['token'] for r in done} or any(not r['gateReasons'] for r in done):
        radar = json.loads((ROOT / 'data/nexora_token_radar.json').read_text())
        places = {t: round(p[0], 4) for t, p in wallets_v3.base_places(radar, [r for r in done if not r['gateReasons']], now).items()}
    else:
        places = {}
    B.absorb(work, done, {t: g.get('entry') for t, g in got.items()}, places, now)
    B.tried_accepted(work, done, now)
    fallen(work, shown, rows, now)
    for r in done:
        w, g = ts.get(r['token']), got[r['token']]
        if not w:
            continue
        w['try'], w['mc'], w['fv'], w['cv'] = int(now), int(now), 1, 1
        if r['links']:
            w['lk'] = [{k: x[k] for k in ('a', 'u', 's', 'h', 'b', 'n', 'q', 'at', 'last', 'tx') if x.get(k) is not None} for x in r['links']]
        if g.get('map'):
            w['map'] = g['map']
    # what is only quoted this time keeps its last reading, with the market of now
    for t in mine:
        if t in ts and t in rows and t not in got and not (ts[t]['st'] == 'REJECTED'):
            keep = {k: ts[t]['row'].get(k) for k in ('drawdownPct', 'lifeDropPct', 'floor', 'dexPaid')}
            q = dict(rows[t], **{k: v for k, v in keep.items() if v is not None}, **token_gate.found_of(ts[t]))
            ts[t]['row'] = {k: q[k] for k in B.ROW if q.get(k) is not None}
            top10.track_price(ts[t], q.get('priceUsd'), now)
            why = token_gate.market_reasons(q, policy)
            if why:
                B.reject(work, t, ts[t], why, now)
    B.check_projects(work, now)
    B.check_names(work, now, CHAIN)
    B.check_hands(work, now, CHAIN)
    B.prune(work, now)
    B.observe(work, now)
    for t in [t for t, s in seen.items() if now - s['at'] > SEEN_KEEP_S] + sorted(seen, key=lambda t: seen[t]['at'])[:-3000]:
        seen.pop(t, None)
    write(work, out_dir, now, head, state)
    log('ink live: turn', round(time.time() - start), 's |', ' '.join(f"{w['row']['symbol']}:{w['st'] if not w['why'] else w['why'][0]}" for w in ts.values()))


def build(out_dir):
    """The list of a turn becomes the first list of the site (data/), until the live one arrives."""
    out = Path(out_dir)
    work, pub = json.loads((out / 'ink_work.json').read_text()), json.loads((out / 'ink.json').read_text())
    score = dict(json.loads((ROOT / 'api/_scan_data.json').read_text()).get('site') or [])
    rows, watch = [], work['watch']
    for t, w in work['tokens'].items():
        if w['st'] != 'CLEAN':
            continue
        d, lk = (w['e'] or {}).get('deep') or {}, w.get('lk') or []
        rows.append(dict(w['row'], chain=CHAIN, name=w['row'].get('name') or '', status='QUARANTINE', gateReasons=[], reasons=['INDEPENDENCE_NOT_VERIFIED'], gate=w['g'], links=lk,
                         buyers=[{'wallet': x['a'], 'score': score.get(x['a'], 50), 'at': x['at']} for x in lk], holders=[{'wallet': x['a'], 'usd': x['h']} for x in lk if x.get('h')],
                         deep={'status': d.get('status'), 'linked': d.get('linked'), 'holdPct': d.get('holdPct')}, dev=w['e']['mint']['signer']))
    policy = json.loads((ROOT / 'risk-intelligence/policy.json').read_text())
    OUT.write_text(json.dumps({'version': 1, 'chain': CHAIN, 'observedAt': pub['updatedAt'], 'policy': policy['version'], 'checked': pub['read'],
                               'note': 'Observation only. Not approved, not a buy signal.', 'shared': shared(work), 'tokens': rows}, separators=(',', ':')) + '\n')
    WATCH.write_text(json.dumps({'version': 1, 'chain': CHAIN, 'builtAt': int(time.time()), 'fromBlock': min((x['from'] for x in watch), default=0), 'tokens': watch}, separators=(',', ':')) + '\n')
    maps = {r['token']: json.loads((out / 'dvi' / (r['token'] + '.json')).read_text()) for r in rows if (out / 'dvi' / (r['token'] + '.json')).exists()}
    (ROOT / 'data/nexora_dev_maps_ink.json').write_text(json.dumps({'version': 1, 'builtAt': int(time.time()), 'tokens': maps}, separators=(',', ':')) + '\n')
    log('data/', len(rows), 'tokens of Ink for the build,', len(watch), 'watched,', len(maps), 'maps of the dev')


if __name__ == '__main__':
    build(sys.argv[2]) if sys.argv[1] == '--build' else main(sys.argv[1], sys.argv[2])
