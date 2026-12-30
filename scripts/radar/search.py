"""THE SEARCH OF ROBINHOOD: new tokens are looked for by the server, several times a day (owner, 30/12/2026: "não deixe a lista parada").

Until then only a person ran the search (token_radar.py). Base and Ink look for new tokens by themselves; the Robinhood list lived for days on
the tokens of the last run, and when those stopped trading nothing took their place.

One call = one search (.github/workflows/radar-search.yml; keepers.sh starts it when the last one is older than two hours):
  1. where to look: the pools that trade on GeckoTerminal, the profiles and boosts of DEX Screener, what the wallets of the map bought in the last
     day (radar/activity.json), every token of the last run by hand and the ones this search refused before for a reason that can change;
  2. the market part of the filter, with the standard the keeper of the top 10 measured (top10.json `std`). Most end here;
  3. the analysis of the scan queue (scan_tokens.cjs), the same as when a person pastes the address: contract, traders, dev, side wallets, pool.
Who passes goes to radar/search.json, and that is all: the keeper of the top 10 (top10.merge_found) reads it whole again, with its own code, and
only that reading puts it on the list. Nothing here is approved or a buy signal. A source that did not answer is not a defect: read again later.

  python3 scripts/radar/search.py STATE OUT        (STATE = the folder radar/ of the state branch; OUT gets search.json)
"""
import json
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import token_gate  # noqa: E402
import token_radar  # noqa: E402
import top10  # noqa: E402

CHAIN = token_gate.CHAIN
SCANNER = Path(__file__).with_name('scan_tokens.cjs')
EVERY_S = 100 * 60             # a search asked for sooner than this after the last one does nothing (two keepers may ask at once)
SCAN_S = 20 * 60               # no new token is read after this
MAX_NEW = 14                   # tokens read in one search
AGAIN = {'veto': 30 * 86400, 'no': 5 * 3600, 'unread': 3600}      # a token that did not pass is read again after this
SEEN_KEEP_S = 30 * 86400
STALE_S = 12 * 3600            # no search finished for this long: the run fails, and GitHub writes to the owner
PAGES = ('trending_pools?page=1', 'trending_pools?page=2', 'new_pools?page=1', 'new_pools?page=2', 'pools?page=1&sort=h24_volume_usd_desc',
         'pools?page=2&sort=h24_volume_usd_desc', 'pools?page=3&sort=h24_volume_usd_desc', 'pools?page=1&sort=h24_tx_count_desc')
log = top10.log
address = top10.wallets_v3.ADDRESS.fullmatch


def trading_now():
    """Tokens of the pools that trade today, and those that paid for a profile on DEX Screener. {} = no source answered."""
    found = set()
    for path in PAGES:
        for p in (token_radar.get(f'https://api.geckoterminal.com/api/v2/networks/{CHAIN}/{path}', 2.3) or {}).get('data') or []:
            found.add(str((((p.get('relationships') or {}).get('base_token') or {}).get('data') or {}).get('id', '')).split('_')[-1].lower())
    for path in ('token-profiles/latest/v1', 'token-boosts/latest/v1', 'token-boosts/top/v1'):
        for p in token_radar.get('https://api.dexscreener.com/' + path, 0.3) or []:
            if isinstance(p, dict) and p.get('chainId') == CHAIN:
                found.add(str(p.get('tokenAddress')).lower())
    return {t for t in found if address(t)}


def bought(activity, now):
    """{token: how many wallets of the map bought it in the last day}"""
    who = {}
    for e in (activity or {}).get('events') or []:
        if e.get('side') == 'buy' and address(e.get('token') or '') and now - (e.get('at') or 0) <= 86400:
            who.setdefault(e['token'], set()).add(e.get('wallet'))
    return {t: len(w) for t, w in who.items()}


def outcome(why):
    s = set(why)
    return 'veto' if s & top10.PERMANENT else 'unread' if s and s <= top10.UNREAD | {'SCAN_TIMEOUT', 'DEEP_INCOMPLETE'} else 'no'


def due(seen, tok, now):
    s = seen.get(tok)
    return not s or now - s['at'] >= AGAIN[s['k']]


def closed(top, work, rows, activity):
    """Who is not looked at: what is on the list now, what the keeper reads by itself, and who is out for good. Pure."""
    out = {x['token'] for x in (top or {}).get('list') or []} | {v['token'] for v in (activity or {}).get('veto') or [] if isinstance(v, dict) and v.get('token')} | set(token_gate.FLAGGED)
    kept = (work or {}).get('tokens') or {}
    for t, w in kept.items():
        if w.get('st') == 'CLEAN' or w.get('cm') or w.get('st') == 'REJECTED' and top10.rej_kind(w.get('why')) == 'perm':
            out.add(t)
    return out | {r['token'] for r in rows if r['token'] not in kept and set(r.get('gateReasons') or []) & top10.PERMANENT}


def order(rows, seen, buys, known=()):
    """Never read first, then the ones the last run by hand did not have, then what more wallets of the map bought, then the one that trades more."""
    return sorted(rows, key=lambda t: (t in seen, t in known, -buys.get(t, 0), -((rows[t].get('volume') or {}).get('h24') or 0)))


def analyse(tokens, until):
    """{token: what scan_tokens.cjs read}: the same code as the scan queue."""
    if not tokens:
        return {}
    with tempfile.TemporaryDirectory() as d:
        jobs, out = Path(d) / 'jobs.json', Path(d) / 'out.json'
        jobs.write_text(json.dumps({'chain': CHAIN, 'until': int(until * 1000), 'tokens': [{'token': t, 'on': 0} for t in tokens]}))
        try:
            subprocess.run(['node', str(SCANNER), str(jobs), str(out)], timeout=max(60, until - time.time() + 330), check=False)
        except subprocess.TimeoutExpired:
            log('the analysis passed its time: what was read counts')
        return top10.load_json(out, None) or {}


def judge(got):
    """The reasons against a token that was read ([] = it passed), or None = nothing was read."""
    res = (got or {}).get('result')
    if not res:
        return None
    return list(res.get('reasons') or []) or ([] if res.get('passed') else ['DEEP_INCOMPLETE'])       # never passes without the whole reading


def settle(prev, got, rows, now):
    """The new search.json: who passed (kept while the keeper may still need it) and the book of who was read and refused. Pure."""
    book = {t: s for t, s in ((prev or {}).get('seen') or {}).items() if now - s['at'] < SEEN_KEEP_S}
    keep = {x['token']: x for x in (prev or {}).get('tokens') or [] if now - x['at'] < top10.FOUND_KEEP_S}
    for t, g in got.items():
        why = judge(g)
        if why is None:
            continue
        if why:
            book[t] = {'at': int(now), 'k': outcome(why), 'why': why[:6], 's': rows[t]['symbol']}
            keep.pop(t, None)
        else:
            book.pop(t, None)
            keep[t] = {'token': t, 'sym': rows[t]['symbol'], 'at': int(now), 'links': [{k: x[k] for k in ('a', 'u', 's', 'h', 'n', 'at', 'tx') if x.get(k) is not None} for x in g.get('links') or []][:20]}
    return sorted(keep.values(), key=lambda x: -x['at']), dict(sorted(book.items(), key=lambda x: -x[1]['at'])[:3000])


def main(state, out_dir):
    now, state = time.time(), Path(state)
    prev = top10.load_json(state / 'search.json', None) or {}
    if now - (prev.get('at') or 0) < EVERY_S:
        return log('searched', round((now - prev['at']) / 60), 'min ago: nothing to do')
    policy = json.loads((top10.ROOT / 'risk-intelligence/policy.json').read_text())
    top, work, activity = (top10.load_json(state / f, None) or {} for f in ('top10.json', 'top10_work.json', 'activity.json'))
    if not top.get('list') or not work.get('tokens'):
        raise RuntimeError('the lists of the state branch were not read')      # without them, what is out for good would come back
    _, radar = top10.base_radar()
    trading, buys, seen = trading_now(), bought(activity, now), prev.get('seen') or {}
    if not trading:
        raise RuntimeError('no source of the market answered')
    out = closed(top, work, radar, activity)
    want = {t for t in trading | set(buys) | {r['token'] for r in radar} | {t for t, s in seen.items() if s['k'] != 'veto'} if t not in out and due(seen, t, now)}
    token_gate.use_standard(top.get('std'))
    rows = {t: m for t, m in top10.market_rows(sorted(want), {}).items() if m['symbol'].upper() not in token_radar.SKIP_SYMBOLS}
    token_gate.mark_market(rows.values(), policy, measure=False)
    alive = {t: m for t, m in rows.items() if not token_gate.market_reasons(m, policy)}
    line = order(alive, seen, buys, {r['token'] for r in radar})[:MAX_NEW]
    log(f'search: {len(trading)} trading, {len(buys)} bought by wallets of the map, {len(want)} to look at, {len(rows)} quoted, {len(alive)} pass the market, reading {[alive[t]["symbol"] for t in line]}')
    got = analyse(line, now + SCAN_S)
    end = time.time()
    tokens, book = settle(prev, got, alive, end)
    top10.write_json(Path(out_dir) / 'search.json', {
        'version': 1, 'chain': CHAIN, 'at': int(end), 'updatedAt': datetime.fromtimestamp(end, timezone.utc).isoformat(timespec='seconds'),
        'read': len(got), 'looked': len(want), 'market': len(alive), 'tokens': tokens, 'seen': book,
        'note': 'Observation only. Not approved, not a buy signal: only the full reading of top10.py puts a token on the list.'})
    log('search: done in', round(end - now), 's |', ' '.join(f"{alive[t]['symbol']}:{(judge(g) or ['PASSED'])[0] if judge(g) is not None else 'not read'}" for t, g in got.items()))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: search.py STATE OUT')
    try:
        main(sys.argv[1], sys.argv[2])
    except Exception as e:  # noqa: BLE001   one search that fails is not news: the next one comes in two hours. Many in a row are.
        log('search failed:', type(e).__name__, str(e)[:200])
        last = (top10.load_json(Path(sys.argv[1]) / 'search.json', None) or {}).get('at') or 0
        sys.exit(1 if time.time() - last > STALE_S else 0)
