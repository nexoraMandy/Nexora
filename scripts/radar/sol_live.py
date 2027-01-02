"""SOLANA AO VIVO: the Solana part of the site, kept by itself (01/01/2027, the owner: "adicionar poucas carteiras, poucos tokens e aumentando aos poucos").

The same job ink_live.py does for Ink, and the same list rules (base_live.py); the reading of a token is the one of sol_tokens.py, whole, every time.

One call = one short turn (.github/workflows/radar-solana.yml calls it again and again):
  1. the tokens of the list are read again, the one read longest ago first: the dev, his side wallets, the pool, the contract, who trades it, the sale test, the holders, the name;
  2. every FIND_S the market is searched. What fits the market rules goes through the same reading, and enters only when there is room: the list starts small and grows a few places a day
     (solana.room). A token with more to say for itself does not push out one that is there;
  3. no token is started after TURN_S: the next turn goes on from there.

  NEXORA_CACHE=PASTA python3 scripts/radar/sol_live.py STATE_DIR OUT_DIR
      reads STATE_DIR/radar/sol_work.json; writes in OUT_DIR sol.json (public, /api/activity `solana`), sol_work.json, behind_sol.json, record_sol.json (the page SIGNALS)
      and dvs/<token>.json (public: the dev maps)"""
import concurrent.futures as cf
import json
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import base_live as B  # noqa: E402  (its list rules; importing it sets the Base constants of the EVM engines, which are not used here)
import behind  # noqa: E402
import record  # noqa: E402
import sol_rpc as S  # noqa: E402
import sol_tokens as T  # noqa: E402
import solana  # noqa: E402

top10, gate, names, hands, project_check, V = B.top10, T.gate, B.names, B.hands, B.project_check, B.wallets_v3
TURN_S, LIST_S, FIND_S = 8 * 60, 6 * 60, 15 * 60
MAX_NEW, WORKERS = 24, 10               # a reading is a row of small questions, one after the other: it is the number of tokens at the same time that uses the servers
AGAIN = {'veto': 30 * 86400, 'no': 3 * 3600, 'unread': 1500}        # a token that did not enter is read again after this
SEEN_KEEP_S = 30 * 86400
B.UNREAD.update({'UNREAD', 'CONTRACT_UNREAD', 'SELL_TEST_UNREAD'})
B.PERMANENT.update(T.HARD | {'WHITELIST', 'TRANSFER_PAUSABLE', 'CANNOT_SELL_ALL'})
ROW = (*B.ROW, 'quoteUsd')
log = S.log
start = time.time()


def outcome(why):
    s = set(why)
    return 'veto' if s & B.PERMANENT else 'unread' if s <= B.UNREAD else 'no'


def due(seen, tok, now):
    s = seen.get(tok)
    return not s or now - s['at'] >= AGAIN.get(s['k'], 3600)


def entry(r, old=None):
    """what the list rules ask of a reading: the birth, who is tied to the dev and the sales, in the shape of the EVM robots"""
    if not r.get('map'):
        return old or {}
    b, _, _, dev = r['map']
    via = {w: {'via': g['via'], 'from': g['from']} for w, g in (dev.get('group') or {}).items()}
    sold = [{'wallet': w, 'via': (dev.get('group') or {}).get(w, {}).get('via', 'dev'), 'tx': e['tx'], 'block': e['b'], 'raw': str(abs(e['v']))} for w, e in [*(dev.get('sold') or []), *(dev.get('side') or [])][:40]]
    return {'mint': {'block': b['slot'], 'tx': b['tx'], 'signer': b['signer'], 'at': b['at']}, 'dev': dev.get('dev'),
            'deep': {**(r.get('deep') or {}), 'status': 'SOLD' if sold else 'CLEAN' if not dev['why'] else 'OUT', 'members': {**{a: {'via': 'dev'} for a in dev['seeds']}, **via}, 'sold': sold}}


def read(tokens, rows, jup, policy, until):
    """{token: its row, read whole}. tokens = [(token, on the list)]"""
    def one(x):
        tok, on = x
        if time.time() > until:
            return tok, None
        r = dict(rows[tok])
        try:
            T.check(r, jup.get(tok) or {}, policy)
        except Exception as e:  # noqa: BLE001      a server that did not answer: nothing is said against the token, and it does not pass
            r.update(gateReasons=['UNREAD'], err=f'{type(e).__name__}: {e}'[:160])
        r['entry'] = entry(r)
        try:
            m = T.dev_map(r) if r.get('map') and (on or not set(r['gateReasons']) - {'NAME_UNPROVEN'}) else None
        except Exception as e:  # noqa: BLE001      the old map stays
            m = None
            log('  map not read', r['symbol'], type(e).__name__, str(e)[:80])
        r.pop('map', None)
        r['devmap'] = m
        log(f"  ${r['symbol'][:12]:<12} {tok[:6]} {r.get('took', 0):>6}s {'list' if on else 'new '} {' '.join(r['gateReasons']) or 'PASSED'} {r.get('err', '')}")
        return tok, r
    with cf.ThreadPoolExecutor(WORKERS) as ex:
        return {t: r for t, r in ex.map(one, tokens) if r}


def jupiter(mints):
    out = {}
    for i in range(0, len(mints), 100):
        for t in S.get('https://lite-api.jup.ag/tokens/v2/search?query=' + ','.join(mints[i:i + 100]), gap=1.1) or []:
            out[t['id']] = t
    return out


def take(work, got, now, places, room, shown=()):
    """A reading goes into the list. A name nobody proved does not fail the token: it waits under observation (top10.watched). New ones enter while there is room.
    One the page was published with (`shown`) and that fails goes to the refused ones with its reason: the page still shows it as passed. Returns who was read and counts. Pure."""
    ts, seen, done, left = work['tokens'], work['seen'], [], room
    for tok, r in sorted(got.items(), key=lambda x: (x[0] not in shown, places.get(x[0], 1e9))):      # the ones the page has already keep their place
        why = [c for c in r['gateReasons'] if c != 'NAME_UNPROVEN']
        new = tok not in ts
        if new and tok in shown and outcome(why) != 'unread' and why:
            w = ts[tok] = {'st': 'CLEAN', 'why': [], 'row': {k: r[k] for k in ROW if r.get(k) is not None}, 'e': r['entry'], 'try': int(now), **({'map': r['devmap'], 'mc': int(now)} if r.get('devmap') else {})}
            B.reject(work, tok, w, why, now)
            continue
        if new and why:
            seen[tok] = {'at': int(now), 'k': outcome(why), 'why': why[:6], 's': r['symbol']}
            continue
        if new and tok not in shown and (r.get('nm') or {}).get('v') == 'open':
            seen[tok] = {'at': int(now), 'k': 'no', 'why': ['NAME_UNPROVEN'], 's': r['symbol']}      # it was never on the site: nothing to keep under observation
            continue
        if new and left <= 0:
            seen[tok] = {'at': int(now), 'k': 'no', 'why': [], 's': r['symbol']}      # good, and no place yet: looked at again later
            continue
        left -= new
        done.append({**r, 'gateReasons': why})
        seen.pop(tok, None)
    for x in done:                                          # before the list rules: they ask whose hands it is in and whether the name is its own
        w = ts.get(x['token'])
        if w and not set(x['gateReasons']) - B.UNREAD and x['gateReasons']:
            continue
        keep = {k: x[k] for k in ('hd', 'nm') if x.get(k)}
        if w:
            w.update(keep)
    B.absorb(work, done, {x['token']: x['entry'] or None for x in done}, places, now)
    for x in done:
        w = ts.get(x['token'])
        if not w:
            continue
        w['try'] = int(now)
        if x['gateReasons'] and set(x['gateReasons']) <= B.UNREAD:
            continue
        w.update({k: x[k] for k in ('hd', 'nm') if x.get(k)})
        if x.get('devmap'):
            w['map'], w['mc'] = x['devmap'], int(now)
    return [x['token'] for x in done]


def places_of(rows, now, radar=None):
    """the order of the list, on the scale every list of the site shares (wallets_v3.base_places, as Base and Ink: how many tokens of the radar of the build rank above each one; smaller =
    higher). With it the tokens of Solana take their places among the others on TOP TOKENS (the owner, 02/01/2027: Solana on the same map, "não precisa deixar Solana separado")."""
    radar = radar or json.loads((T.ROOT / 'data/nexora_token_radar.json').read_text())
    return {t: round(p[0], 4) for t, p in V.base_places(radar, [{**r, 'token': t, 'band': band(r)} for t, r in rows.items()], now).items()}


def band(r):
    v = r.get('fdv') or r.get('marketCap') or 0
    return 'EARLY' if v < 25000 else 'ALPHA' if v < 150000 else 'GROWTH'


def write(work, out_dir, now, state):
    out = Path(out_dir)
    if (out / 'dvs').exists():
        shutil.rmtree(out / 'dvs')
    (out / 'dvs').mkdir(parents=True)
    behind.right_all(work)
    ts = work['tokens']
    clean = sorted((t for t, w in ts.items() if w['st'] == 'CLEAN' and not w.get('ob') and not project_check.suspect(w) and not names.suspect(w) and not hands.suspect(w, now)),
                   key=lambda t: (gate.thin(ts[t]['row'], ts[t].get('g')), ts[t].get('o') if ts[t].get('o') is not None else 1e9))[:B.MAX_LIST]
    for t in clean:
        ts[t]['sh'] = 1
    page = {'version': 1, 'chain': T.CHAIN, 'at': int(now), 'updatedAt': datetime.fromtimestamp(now, timezone.utc).isoformat(timespec='seconds'), 'slow': True, 'fullAt': work.get('full'),
            'read': len(work['seen']) + len(ts), 'std': gate.use_standard(), 'list': [public(t, ts[t]) for t in clean], 'rejected': B.off_list(ts, public), 'events': work['events'],
            'note': 'Observation only. Not approved, not a buy signal.'}
    top10.write_json(out / 'behind_sol.json', {'version': 1, 'at': int(now), 'tokens': behind.add('sol', state, page['rejected'], work)})
    top10.write_json(out / 'sol.json', page)
    for t, w in ts.items():
        if w.get('map'):
            top10.write_json(out / 'dvs' / f'{t}.json', w['map'])
    top10.write_json(out / 'sol_work.json', work)
    if (Path(state) / 'record_sol.json').exists():           # the turn works outside the state branch: the record of before comes along, and goes back with the new list in it
        shutil.copy(Path(state) / 'record_sol.json', out / 'record_sol.json')
    record.keep(out, 'sol', T.CHAIN, page, now, log=log)      # every token that entered the list stays on the record (the page SIGNALS)
    return page


def public(tok, w):
    out = B.public(tok, w)
    if w.get('map'):
        out['dv'], out['dvAt'] = w['map'].get('dev'), w['map'].get('builtAt')
    if tok.endswith('pump'):
        out['lp'] = 'pumpfun'
    return out


def main(state_dir, out_dir):
    state, now, until = Path(state_dir) / 'radar', time.time(), start + TURN_S
    policy = json.loads((T.ROOT / 'risk-intelligence/policy.json').read_text())
    work = top10.load_json(state / 'sol_work.json', None) or {'version': 1, 'tokens': {}, 'events': []}
    ts, seen = work['tokens'], work.setdefault('seen', {})
    gate.CHAIN = T.CHAIN
    gate.use_standard(work.get('std'))
    shown = {t for t, x in (top10.load_json(T.ROOT / 'data/nexora_map_tokens.json', None) or {}).items() if x[0] == T.CHAIN}      # what the page was published with: first of all, or it would leave the site until its turn came
    page = {t for t in shown if t not in ts and due(seen, t, now)}
    mine = sorted((t for t, w in ts.items() if B.kind(w['why']) != 'perm'), key=lambda t: ts[t].get('try') or 0)
    jup, free = {}, max(0, solana.room(now) - sum(w['st'] == 'CLEAN' for w in ts.values()))
    if now - (work.get('full') or 0) >= FIND_S:
        jup = T.find()
        work['full'] = int(now)
        work['looked'] = len(jup)
    jup.update(jupiter(sorted((set(mine) | page) - set(jup))))
    rows = T.quotes(sorted({*jup, *mine, *page}))
    work['std'] = gate.mark_market(rows.values(), policy, measure=work['full'] == int(now))
    for t in mine:
        if t in rows:
            rows[t].update(gate.found_of(ts[t]), on=1)
    shared = lambda t: ((jup.get(t, {}).get('audit') or {}).get('devMints') or 0) >= gate.SHARED_DEPLOYER      # noqa: E731
    new = [t for t in rows if t not in ts and t not in page and due(seen, t, now) and not shared(t) and not gate.market_reasons(rows[t], policy)]
    places = places_of(rows, now)
    new.sort(key=lambda t: (t in seen, places[t]))
    old = [t for t in mine if t in rows and now - (ts[t].get('try') or 0) >= LIST_S]
    log(f'solana turn: {len(jup)} looked at, {len(new)} new with a market, {len(old)} of the list, {len(page)} of the page, room for {free}')
    order = [(t, True) for t in sorted(page) if t in rows] + [(t, True) for t in old] + [(t, False) for t in new[:MAX_NEW] if free]
    got = read(order, rows, jup, policy, until)
    now = time.time()
    take(work, got, now, places, max(free, len(page)), shown)
    for t in mine:                                          # only quoted this time: the last reading stays, with the market of now
        if t in ts and t in rows and t not in got and ts[t]['st'] != 'REJECTED':
            keep = {k: ts[t]['row'].get(k) for k in ('drawdownPct', 'lifeDropPct', 'floor', 'dexPaid')}
            q = dict(rows[t], **{k: v for k, v in keep.items() if v is not None}, **gate.found_of(ts[t]))
            ts[t]['row'] = {k: q[k] for k in ROW if q.get(k) is not None}
            top10.track_price(ts[t], q.get('priceUsd'), now)
            why = gate.market_reasons(q, policy)
            if why:
                B.reject(work, t, ts[t], why, now)
    B.check_projects(work, now)
    B.prune(work, now)
    B.observe(work, now)
    for t in [t for t, s in seen.items() if now - s['at'] > SEEN_KEEP_S] + sorted(seen, key=lambda t: seen[t]['at'])[:-4000]:
        seen.pop(t, None)
    p = write(work, out_dir, now, state)
    S.prune()
    log('solana live: turn', round(time.time() - start), 's |', len(p['list']), 'on the list |', ' '.join(f"{w['row']['symbol']}:{w['st'] if not w['why'] else w['why'][0]}" for w in ts.values()))


if __name__ == '__main__':
    main(*sys.argv[1:3])
