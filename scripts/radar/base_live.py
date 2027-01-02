"""BASE AO VIVO: the Base part of the TOP TOKENS kept up to date by the server (owner, 23/12/2026: "deixe a analise da base
rodando sozinha pois o volume esta alto, as do top 10 devem ter dev wallet sendo analisadas, as que forem ruins caem para
rejeitadas direto […] dando lugar a outras, tokens do top 10 terao sempre analise periodica da wallet do dev").

One call = one short turn (.github/workflows/radar-base.yml calls it again and again), of one of two kinds:
  * the list: its tokens are read again (the one read longest ago first), starting from the dev (base_tokens.dev_first: dev, side wallets and
    pool, contract, traders and price), and the CARTEIRA DO DEV map is built again when the dev or his group moved;
  * the search, every FULL_S: what the active Base wallets bought (base_active.py) goes through the same analysis, so new
    tokens enter. On the GitHub runner this does not fit in one turn (23/12/2026: a whole round was cut at 25 min and lost
    everything): each turn stops after TURN_S, keeps what it read, and the next search goes on from there.
  * FASE 2 of Base (28/12/2026): every Base token the scan queue of the site accepted (GET SITE/api/scan?passed=1, `base`) is read
    here first, whole, with the rules for entering. Only this reading puts it on the list; one that fails is tried again later.
    The tokens a new build of the page went out with come in the same way (published).
A token of the list that fails goes to TOKENS REJEITADOS at once: for good when it is the
dev, his side wallets, the pool or the contract; `mkt` when only the market failed (it comes back when it passes again);
`obs` = under observation, only after a day without a single buy (owner, 24/12/2026), up to 48 h, then it is dropped. A
source that did not answer is not a defect: the last full reading stays, and after STALE_S without one the page hides it.

  NEXORA_CACHE=PASTA python3 scripts/radar/base_live.py STATE_DIR OUT_DIR
Reads STATE_DIR/radar/base_work.json and activity.json (vetoes of watch.py). Writes in OUT_DIR (copied to the state branch):
  base.json (public, /api/activity `base`), base_work.json (what the next round needs, and the wallets watch.py watches)
  and dvb/<token>.json (public: the dev maps, /api/activity?dv=).
"""
import json
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import base_map  # noqa: E402  (first: it sets the Base constants of the shared engines)
import base_active  # noqa: E402
import names  # noqa: E402
import project_check  # noqa: E402
import hands  # noqa: E402
import behind  # noqa: E402
import cross  # noqa: E402
import record  # noqa: E402
import top10  # noqa: E402

bt, bw, wallets_v3 = base_map.bt, base_map.bw, base_map.bt.wallets_v3
FULL_S = 25 * 60
ACTIVE_S = 45 * 60
LIST_S = 5 * 60                 # a list read less than this ago leaves the turn to the search
TURN_S = 8 * 60                 # no new token (or map) is started after this
STALE_S = 2 * 3600
LONG_S = 40 * 60                # a launch of Bankr on the list is read by the analysis of the queue, minutes each time: past this it gets a turn of its own (the list turn may have no time left for it)
MAX_LIST, MAX_REJ, EVENTS = 60, 20, 20      # 60 = what the page takes (api/activity.js). It was 25: on 28/12/2026 Ink had more clean tokens than that and the last ones stayed out
ACC_KEEP_S, ACC_MAX, ACC_AGAIN_S = 7 * 86400, 40, 3600         # accepted by the queue: how long, how many, and when one that failed is read again
TH = json.loads((Path(__file__).resolve().parents[2] / 'risk-intelligence/policy.json').read_text())['thresholds']
UNREAD = top10.UNREAD | {'DEEP_CHECK_ERROR', 'GOPLUS_NO_DATA', 'DEV_UNKNOWN', bt.NOT_READ}      # for a token that was already read whole once
WIDE = 'DEEP_CHECK_TOO_WIDE'     # the dev's group was too large to read: a count, not something the dev did
PERMANENT = top10.PERMANENT | {WIDE}
GATE = bw.CACHE / 'gate.json'
ROW = ('token', 'symbol', 'pool', 'dex', 'url', 'priceUsd', 'fdv', 'marketCap', 'liquidity', 'volume', 'change', 'txns', 'createdAt',
       'categories', 'band', 'info', 'dexPaid', 'vl', 'floor', 'drawdownPct', 'lifeDropPct', 'quote')
log = bt.deep_dev.log


def kind(why):
    return 'perm' if set(why) & PERMANENT else top10.rej_kind(why)


def event(work, k, tok, w, now, why=()):
    work['events'].insert(0, {'at': int(now), 'k': k, 'token': tok, 'sym': w['row']['symbol'], 'why': list(why)[:4], 'sc': w.get('ok')})
    del work['events'][EVENTS:]


def reject(work, tok, w, why, now):
    if w['st'] == 'CLEAN':
        w['rj'] = int(now)
        event(work, 'out', tok, w, now, why)
    if w['st'] == 'CLEAN' or kind(w['why']) != 'perm':       # out for good never becomes a weak market again
        w['why'] = sorted(why, key=lambda c: (c not in PERMANENT, c))
    w['st'] = 'REJECTED'


def absorb(work, rows, entries, places, now):
    """The result of a reading goes into the list. Pure (tested in test_base.py)."""
    for r in rows:
        tok, why, w = r['token'], r['gateReasons'], work['tokens'].get(r['token'])
        if w and w['st'] == 'REJECTED' and kind(w['why']) == 'perm':
            continue
        if why and not w:
            continue                                        # never approved: it never shows on the site
        if not w:
            w = work['tokens'][tok] = {'st': 'NEW', 'why': []}
        if why and set(why) <= UNREAD:
            w['un'] = why                                   # not read this time: the last full reading stays
            continue
        w.pop('un', None)
        if bt.token_gate.fell_since_found({**bt.token_gate.found_of({**w, 'e': entries.get(tok) or w.get('e')}), 'priceUsd': r.get('priceUsd')}, TH) and 'FELL_SINCE_FOUND' not in why:
            why = [*why, 'FELL_SINCE_FOUND']
        why = why or (hands.codes(w['hd']) if hands.out(w) else [])      # the filter passed it, but a group still holds too much of it
        w['row'] = {k: r[k] for k in ROW if r.get(k) is not None}
        w['e'] = entries.get(tok) or w.get('e') or {}
        if why:
            reject(work, tok, w, why, now)
            continue
        if w['st'] != 'CLEAN':
            w.setdefault('in', int(now))                    # the first time: one that left for a weak market and came back keeps it
            event(work, 'in', tok, w, now)
        w.update(st='CLEAN', why=[], ok=int(now), g=r.get('gate') or {}, o=places.get(tok))
        top10.track_price(w, w['row'].get('priceUsd'), now)
        w.pop('rj', None)


def merge_accepted(work, got, now, site=()):
    """What the queue accepted goes into work['acc']; returns the ones to read now (not on the site, not tried in the last hour).
    The wallets of the map the queue found in a token stay with it, like on the Robinhood Chain (31/12/2026: they were thrown away here, and no Base token of the live list showed any). Pure."""
    acc = work.setdefault('acc', {})
    for x in got if isinstance(got, list) else []:
        tok, at = (x.get('token'), x.get('at')) if isinstance(x, dict) else (None, None)
        if not wallets_v3.ADDRESS.fullmatch(str(tok or '')) or not isinstance(at, (int, float)) or not now - ACC_KEEP_S < at <= now + 600:
            continue
        if at > (acc.get(tok) or {}).get('at', 0):
            acc[tok] = {'at': int(at)}                       # accepted again: its turn comes at once
            links = top10.clean_links(x.get('links'), site)
            if links:
                acc[tok]['lk'] = links
    for tok in sorted(acc, key=lambda t: -acc[t]['at'])[ACC_MAX:] + [t for t in acc if now - acc[t]['at'] > ACC_KEEP_S]:
        acc.pop(tok, None)
    out = [t for t, a in acc.items() if t not in work['tokens'] and not a.get('no') and now - a.get('try', 0) >= ACC_AGAIN_S]
    return sorted(out, key=lambda t: (acc[t].get('try', 0), -acc[t]['at']))


def link(work):
    """The wallets the queue found go to the token once it is on the list. Pure."""
    for tok, a in (work.get('acc') or {}).items():
        if a.get('lk') and tok in work['tokens']:
            work['tokens'][tok]['lk'] = a['lk']


def published(last):
    """The tokens this build went out with, in the shape of the ones the queue accepted: the robot reads whole, first of all, the ones it does not know
    (30/12/2026: $FYP was on the page and not on the list; the robot only took the tokens of a build on the first day of its life). Pure."""
    try:
        at = datetime.fromisoformat(last['observedAt']).timestamp()
    except (KeyError, TypeError, ValueError):
        return []
    return [{'token': r['token'], 'at': at} for r in last.get('tokens') or [] if not r.get('gateReasons') and (r.get('deep') or {}).get('status') == 'CLEAN']


def long_ones(work, mine, now):
    """The tokens of the list with a long reading (launches of Bankr) that wait for it: read before the page hides them (STALE_S). Pure."""
    ts = work['tokens']
    return [t for t in mine if (ts[t].get('e') or {}).get('fac') and now - max(ts[t].get('try') or 0, ts[t].get('ok') or 0) >= LONG_S]


def turn(now, work, fresh, mine):
    """What this turn does: `list` = the new ones and the tokens of the list; `fresh` = only the new ones (and the long_ones), when the list was read just now
    (an old launch of Bankr needs the whole turn, several times); `search`. These never stop the search for good: the two take turns. Pure."""
    if not mine and not fresh:
        return 'search'
    if mine and now - (work.get('listAt') or 0) >= LIST_S:
        return 'list'
    search = now - (work.get('full') or 0) >= FULL_S
    if fresh and not (search and work.get('last') == 'fresh'):
        return 'fresh'
    return 'search' if search else 'list'


def tried_accepted(work, rows, now):
    """What the reading of the accepted tokens said: `no` = out for good, never read again."""
    for r in rows:
        a, why = work['acc'].get(r['token']), r['gateReasons']
        if a is None or bt.NOT_READ in why:
            continue
        a.update({'try': int(now), 'why': sorted(why)[:6]})
        if set(why) & PERMANENT:
            a['no'] = 1


def veto(work, vetoes, now):
    """Sales and liquidity taken out that watch.py saw between two readings."""
    for v in vetoes:
        w = work['tokens'].get(v.get('token'))
        if not w or (w['st'] == 'REJECTED' and kind(w['why']) == 'perm'):
            continue
        why = behind.sale(v, w)
        if why != 'DEV_REMOVED_LIQUIDITY' and v.get('tx'):
            deep = w['e'].setdefault('deep', {})
            deep['status'] = 'SOLD'
            deep.setdefault('sold', []).append({'wallet': v['wallet'], 'via': 'eth', 'tx': v['tx'], 'block': v.get('block') or 0, 'raw': str(v.get('raw') or 0)})
        reject(work, v['token'], w, [why], now)
        w.pop('pulse', None)


def check_projects(work, now):
    """The X and the website of every token, once a day (project_check.py): a project that vanished is out for good."""
    items = {t: (w, w['row'].get('info')) for t, w in work['tokens'].items() if w.get('row') and kind(w['why']) != 'perm'}
    for tok, why in project_check.run(items, now, log=log).items():
        reject(work, tok, work['tokens'][tok], why, now)


def check_names(work, now, chain='base', budget=60):
    """Is it the original, and why it fell (names.py): a token is read before it is shown."""
    items = {t: (w, w['row'], set(((w.get('e') or {}).get('deep') or {}).get('members') or {})) for t, w in work['tokens'].items() if w.get('row') and kind(w['why']) != 'perm'}
    for tok, why in names.run(items, chain, now, budget, log).items():
        reject(work, tok, work['tokens'][tok], why, now)


def check_hands(work, now, chain='base', budget=60, pay_s=90):
    """Whose hands each token is in (hands.py): one group, one sniper or the dev with most of it = out; when they leave, the token is read again."""
    if not work.get('sh'):                                  # the first turn that marks what is on the list: what was there before is not hidden to be read
        work['sh'] = 1
        for w in work['tokens'].values():
            if w['st'] == 'CLEAN' and (w.get('in') or 0) < now - 1:
                w['sh'] = 1
    items = {t: (w, w['e']['mint']['block'], {w['e']['mint']['signer']} | set((w['e'].get('deep') or {}).get('members') or {}), w['row'].get('pool'), w['row'].get('fdv')) for t, w in work['tokens'].items()
             if (w.get('e') or {}).get('mint') and kind(w['why']) != 'perm' and (w['st'] == 'CLEAN' or hands.out(w))}
    bad, back = hands.run(items, chain, now, work.setdefault('pay', {}), budget, log, pay_s=pay_s)
    for t, w in work['tokens'].items():
        why = bad.get(t) or (hands.codes(w['hd']) if hands.out(w) and w['st'] == 'CLEAN' else None)      # read again by the filter while they still hold it
        if why:
            reject(work, t, w, why, now)
        if t in back:
            w['try'] = 0                                    # first of the next turn; until then it stays out, with the old reason


def observe(work, now):
    """A token that passed the filter and is under observation (top10.watched): off the list with its reason, read like the others, and back by itself."""
    for t, w in work['tokens'].items():
        why = top10.watched(w) if w['st'] == 'CLEAN' else []
        if why and not w.get('ob'):
            if project_check.suspect(w) or names.suspect(w) or hands.suspect(w, now):
                continue                                    # new, and not read whole yet: it does not show anywhere
            w['ob'] = int(now)
            if w.get('sh'):
                event(work, 'out', t, w, now, why)
            else:                                           # straight under observation: it did not enter the list
                work['events'][:] = [e for e in work['events'] if not (e['token'] == t and e['k'] == 'in')]
            w['sh'] = 1
        elif not why and w.pop('ob', None) and w['st'] == 'CLEAN':
            event(work, 'in', t, w, now)


def off_list(ts, public_of):
    """the tokens that are off the list, for the page: refused ones and the ones under observation, the last to leave first"""
    out = [dict(public_of(t, w), rk='obs', why=top10.watched(w), rj=w['ob']) if w['st'] == 'CLEAN' else
           dict(public_of(t, w), rk=kind(w['why']), why=w['why'][:4], rj=w['rj'], **({'ob': w['rj']} if kind(w['why']) == 'obs' else {}))
           for t, w in ts.items() if w['st'] == 'REJECTED' or w['st'] == 'CLEAN' and w.get('ob')]
    return sorted(out, key=lambda x: (x['rk'] != 'obs', -x['rj']))


def wide_again(work, oldest):
    """Out only because the dev's group was too large, by a count that took the clients of a service for wallets of the dev (corrected
    on 27/12/2026: deep_dev.pruned; $KELD had 1,618 of them). Counted again once: if the group fits, the token is read whole again and
    that reading decides. A group that is still too large stays out."""
    for w in work['tokens'].values():
        d = (w.get('e') or {}).get('deep') or {}
        if w['st'] != 'REJECTED' or set(w['why']) & PERMANENT != {WIDE} or w.get('wa') or d.get('status') != 'TOO_WIDE':
            continue
        try:
            group = bt.deep_dev.pruned(d['members'])
        except Exception as e:  # noqa: BLE001   the nonces did not come: next turn
            log(f"  {w['row']['symbol']}: group not counted again: {type(e).__name__}")
            continue
        w['wa'] = 1
        log(f"  {w['row']['symbol']}: group counted again, {len(d['members'])} -> {len(group)}")
        if len(group) > bt.deep_dev.MAX_MEMBERS:
            continue
        w['why'] = [c for c in w['why'] if c != WIDE] or ['DEEP_CHECK_ERROR']
        if d['window'][0] >= oldest:
            w['e'].pop('deep')                              # the launch can still be read: from the start
        else:
            d['members'] = group


def prune(work, now):
    for tok, w in list(work['tokens'].items()):
        if w['st'] == 'REJECTED' and now - w['rj'] > {'perm': top10.REJ_PERM_S, 'obs': top10.OBS_S}.get(kind(w['why']), top10.REJ_MKT_S):
            del work['tokens'][tok]
    out = sorted((t for t, w in work['tokens'].items() if w['st'] == 'REJECTED'), key=lambda t: -work['tokens'][t]['rj'])
    for tok in out[MAX_REJ:]:
        del work['tokens'][tok]


def update_maps(work, head):
    def one(item):
        tok, w = item
        if (w.get('e') or {}).get('fac'):                       # a launch of Bankr: its map came with the reading (factory.py)
            if w['e'].get('map'):
                w['map'], w['mc'] = w['e'].pop('map'), w['e'].get('checkedAt')
            return
        if not (w.get('e') or {}).get('mint') or time.time() > bt_start + TURN_S + 120:
            return
        try:
            p = base_map.pulse(tok, w['e'])
            if w.get('map') and p == w.get('pulse'):
                w['mc'] = int(time.time())                  # looked again, nothing moved
                return
            if w.get('map') and w['map']['win']['lo'] < bt.clock()['oldest']:
                w['pulse'] = p                              # the node no longer keeps the launch: a new map would lose it
                return                                      # (the sale check of the dev goes on in dev_first)
            m = base_map.build(tok, w['row']['symbol'], w['e'], head, rows=w.get('rows'))
            if not m:
                return
            w['rows'], w['map'], w['pulse'], w['mc'] = m.pop('_rows'), m, p, int(time.time())
            log(f"  devmap {w['row']['symbol']:<12} {len(m['events'])} moves side {len(m['side'])} sold {m['sold']}+{m['sideSold']} ({m['secs']}s)")
            if w['st'] == 'CLEAN' and (m['sold'] or m['sideSold']):
                # the map reads every move of the dev: a sale in it always takes the token out
                sales = [e for e in m['events'] if e['k'] == 'sell']
                reject(work, tok, w, ['DEV_AUTO_SALE' if sales and all(e.get('auto') for e in sales) else 'DEV_SOLD' if m['sold'] else 'DEV_SIDE_WALLET_SOLD'], time.time())
        except Exception as e:  # noqa: BLE001   the old map stays; tried again next round
            log(f"  devmap {w['row']['symbol']:<12} not read: {type(e).__name__} {str(e)[:120]}")
    bt.each(one, list(work['tokens'].items()))


def public(tok, w):
    x = dict(w, rf=w.get('ok'), sc=w.get('ok'), fp=w['row'].get('floor'), dd=[w['row'].get('drawdownPct'), w['row'].get('lifeDropPct')], paid=[0, bool(w['row'].get('dexPaid'))], info=w['row'].get('info') or {})
    out = top10.public_token(tok, x, dict(w['row'], _ok=w['st'] == 'CLEAN', on=1), {})
    out['mc'] = w.get('mc')
    return out


def write(work, out_dir, now, head, state):
    out = Path(out_dir)
    if (out / 'dvb').exists():
        shutil.rmtree(out / 'dvb')
    (out / 'dvb').mkdir(parents=True)
    behind.right_all(work)
    ts = work['tokens']
    clean = sorted((t for t, w in ts.items() if w['st'] == 'CLEAN' and not w.get('ob') and not project_check.suspect(w) and not names.suspect(w) and not hands.suspect(w, now)),
                   key=lambda t: (bt.token_gate.thin(ts[t]['row'], ts[t].get('g')), ts[t].get('o') if ts[t].get('o') is not None else 1e9))[:MAX_LIST]
    for t in clean:
        ts[t]['sh'] = 1                                     # on the list: never hidden again to be read (hands.suspect)
    page = {
        'version': 1, 'chain': 'base', 'at': int(now), 'updatedAt': datetime.fromtimestamp(now, timezone.utc).isoformat(timespec='seconds'),
        'slow': True, 'fullAt': work.get('full'), 'read': work.get('read'),
        'std': bt.token_gate.use_standard(),                # volume asked today (servers only)
        'list': [public(t, ts[t]) for t in clean], 'rejected': off_list(ts, public),
        'events': work['events'], 'note': 'Observation only. Not approved, not a buy signal.'}
    # the wallets behind each refused one: beside it on the page, and in the robot's own book (behind.py)
    top10.write_json(out / 'behind_base.json', {'version': 1, 'at': int(now), 'tokens': behind.add('base', state, page['rejected'], work)})
    top10.write_json(out / 'cross_base.json', cross.run('base', 'base', state, page['rejected'], work, now))      # who bought each one in its first minute
    top10.write_json(out / 'base.json', page)
    record.keep(out, 'base', 'base', page, now, log=log)           # every token that entered the list stays on the record (the page SIGNALS)
    for t, w in ts.items():
        if w.get('map'):
            top10.write_json(out / 'dvb' / f'{t}.json', w['map'])
    work['watch'] = [{'token': t, 'symbol': w['row']['symbol'], 'dev': behind.dev_of(w), 'members': sorted(w['e']['deep']['members']), 'from': w['e']['deep'].get('checkedTo') or head,
                      'mintTx': w['e']['mint']['tx'], 'pool': w['row']['pool']} for t, w in ts.items()
                     if kind(w['why']) != 'perm' and (w['e'].get('deep') or {}).get('status') == 'CLEAN' and w['e'].get('mint')]
    top10.write_json(out / 'base_work.json', work)


def main(state_dir, out_dir):
    state, now, deadline = Path(state_dir) / 'radar', time.time(), bt_start + TURN_S
    work = top10.load_json(state / 'base_work.json', None) or {'version': 1, 'tokens': {}, 'events': []}
    last = json.loads(bt.OUT.read_text())                  # in the first turn of an execution, the reading the page was built with
    if GATE.exists():                                      # what the last rounds already read (GitHub cache)
        shutil.copy(GATE, bt.token_gate.CACHE_FILE)
    put = bt.seed_old_logs()
    if put:
        log('old logs that came with the project:', put)
    wide_again(work, bt.clock()['oldest'])
    cache = bt.token_gate.load_cache()
    if not work['tokens']:                                  # first time: the tokens of the last build are already on the site
        absorb(work, [r for r in last['tokens'] if not r['gateReasons'] and (r.get('deep') or {}).get('status') == 'CLEAN'],
               cache['tokens'], {}, datetime.fromisoformat(last['observedAt']).timestamp())
        work['events'] = []
    for tok, w in work['tokens'].items():
        top10.mark_found(tok, w)
        if w.get('e'):
            cache['tokens'][tok] = w['e']
    bt.token_gate.save_cache(cache)
    veto(work, (top10.load_json(state / 'activity.json', None) or {}).get('veto') or [], now)
    bt.token_gate.use_standard(work.get('std'))            # the last search measured the market; the list turns use it
    mine = sorted((t for t, w in work['tokens'].items() if kind(w['why']) != 'perm'), key=lambda t: work['tokens'][t].get('try') or 0)
    fresh = merge_accepted(work, (top10.fetch_accepted('base') or []) + published(last), now, top10.site_wallets())
    own = long_ones(work, mine, now)
    does = turn(now, work, fresh + own, mine)
    if does != 'list':
        work['last'] = does                                # between two readings of the list, the new ones and the search take turns
    search, rows = does == 'search', []
    if not search:
        bt.main(only=fresh + (mine if does == 'list' else own), fresh=set(fresh), deadline=deadline)
        rows = json.loads(bt.OUT.read_text())['tokens']
        tried_accepted(work, rows, time.time())
        for r in rows:
            if bt.NOT_READ not in r['gateReasons'] and r['token'] in work['tokens']:
                work['tokens'][r['token']]['try'] = int(time.time())
        if does == 'list':
            work['listAt'] = int(time.time())
    elif now - (bw.load('active.json') or {'at': 0})['at'] < ACTIVE_S or base_active.main(deadline):
        since = work.setdefault('since', int(now))          # when this search began
        bt.main(skip=set(mine), since=since, deadline=deadline)
        rows = json.loads(bt.OUT.read_text())['tokens']
        left = sum(bt.NOT_READ in r['gateReasons'] for r in rows)
        log('search:', len(rows), 'tokens,', left, 'left for the next turn')
        if not left:
            work['full'], work['read'] = int(time.time()), len(rows)
            work.pop('since')
    work['std'] = bt.token_gate.use_standard()
    now = time.time()
    radar = json.loads((bt.ROOT / 'data/nexora_token_radar.json').read_text())
    places = {t: round(p[0], 4) for t, p in wallets_v3.base_places(radar, [r for r in rows if not r['gateReasons']], now).items()}
    absorb(work, rows, bt.token_gate.load_cache()['tokens'], places, now)
    link(work)
    check_projects(work, now)                              # before the list is written: a new token too
    check_names(work, now)
    check_hands(work, now)
    prune(work, now)
    observe(work, now)
    head = bt.clock()['head']
    bw.CACHE.mkdir(parents=True, exist_ok=True)
    shutil.copy(bt.token_gate.CACHE_FILE, GATE)
    write(work, out_dir, now, head, state)                        # the readings are already worth keeping if the maps take too long
    log('list written, maps next')
    update_maps(work, head)
    write(work, out_dir, time.time(), head, state)
    bt.drop_old_logs()
    log('base live:', does, 'turn', round(time.time() - bt_start), 's |', ' '.join(
        f"{w['row']['symbol']}:{w['st'] if not w['why'] else w['why'][0]}" for w in work['tokens'].values()))


bt_start = time.time()
if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
