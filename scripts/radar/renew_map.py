"""The renewal of the map's wallets (30/12/2026, owner: "vamos remover as que for ruim, tem pouca atividade, colocar carteiras novas, analisar antes se não são fraudulentas… manter o
número de carteiras no site"). Run after the full readings of the three networks (wallet_history.py, base_wallets.py, ink_wallets.py) and before the build.

    NEXORA_CACHE=FOLDER python3 scripts/radar/renew_map.py [STATE]     -> data/nexora_map_renewal.json      (STATE = a copy of the radar/ folder of the state branch: what is known already)

Who may be on the map is still wallets_v3.kept_wallets: the same bar, on the record that was read. Here, every wallet that reaches it, in any of the networks, is looked at one by one.
The same address is the same hand everywhere: what is found about it on one network counts on all of them. It stays out when:

  SIDE_WALLET            a side wallet of who launches tokens (wallet_life.check_side), or one of the lists of data/nexora_side_wallets.json
  WALLET_FARM            one of the wallets of the farm of Ink
  COORDINATED_GROUP      another network, or a group read before, has it buying together with others or paid by the same money
  SYNCHRONIZED_ENTRIES   buys in the same second as another one that was read, now one first, now the other (together(), tells who follows who)
  BAD_MONEY              its first money came from a wallet of those lists
  SHARED_FUNDER          its first money came from the same wallet as another one of the map (the best of them stays); SAME_HAND: from one that is on the map
  SMART_CONTRACT, BOT    a contract, or a robot in the reading of another network
  COPIES_ANOTHER         buys right after another one, again and again. The one that is followed stays: being copied says nothing against it, and the two count once
  EMPTY IDLE SHARED_BOX COPIES_ANOTHER       off the map now by its life (wallet_life.py)
  NO_ROOM                good, but there are WANT better ones

What could not be read is written in `unread`, and that wallet stays out until it is. If fewer than WANT are left, the places stay empty: the bar does not go down.
"""
import json
import os
import sys
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'scripts'), str(ROOT / 'scripts/radar')]
import rpc  # noqa: E402
import wallet_life as life  # noqa: E402
import wallet_rotation as rota  # noqa: E402
import wallets_v3  # noqa: E402

OUT = ROOT / 'data/nexora_map_renewal.json'
WANT = 94                      # the number of wallets the owner wants on the map (30/12/2026)
FILES = (('robinhood', 'nexora_wallet_scores.json'), ('base', 'nexora_wallet_scores_base.json'), ('ink', 'nexora_wallet_scores_ink.json'))
BAD_READING = {'BOT_HIGH_FREQUENCY': 'BOT', 'CONTRACT': 'SMART_CONTRACT', 'SMART_CONTRACT': 'SMART_CONTRACT'}


def log(*a):
    print(time.strftime('%H:%M:%S'), 'renew:', *a, flush=True)


def load(path, default=None):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return default


def bad_lists():
    """({address: code}) of the wallets nobody puts on the map, whatever their score."""
    out = {a: 'COORDINATED_GROUP' for a in rota.coordinated()}
    for g in (load(ROOT / 'data/nexora_side_wallets.json', {}) or {}).get('groups', []):
        out |= {a: 'SIDE_WALLET' for k in ('payers', 'makers', 'sides', 'wallets') for a in g.get(k, [])}
    farm = load(ROOT / 'data/nexora_ink_farm.json', {}) or {}
    out |= {a: 'WALLET_FARM' for a in [farm.get('hub'), farm.get('disperse')] if a}
    out |= {p['a']: 'WALLET_FARM' for p in farm.get('payers', [])}
    out |= {(w if isinstance(w, str) else w['a']): 'WALLET_FARM' for w in farm.get('wallets', [])}
    return out


def elsewhere(scores):
    """{address: code} of what each full reading found against a wallet: it counts on every network."""
    out = {}
    for d in scores.values():
        for w in d['wallets']:
            codes = [r.split(':')[0] for r in w.get('reasons') or []]
            if w.get('syncWith') or 'SYNCHRONIZED_ENTRIES' in codes:
                out[w['address']] = 'SYNCHRONIZED_ENTRIES'
            elif 'SHARED_FUNDING_GROUP' in codes:
                out[w['address']] = 'COORDINATED_GROUP'
            elif next((c for c in codes if c in BAD_READING), None):
                out[w['address']] = BAD_READING[next(c for c in codes if c in BAD_READING)]
    return out


def candidates(scores):
    """[(address, score, chain)] of everyone that reaches the bar, best first, one line for each address (its first network, as on the map)."""
    got = {}
    for chain, d in scores.items():
        for w in wallets_v3.kept_wallets(d, renewed=False):
            got.setdefault(w['address'], (w['address'], w['score'], chain))
    return sorted(got.values(), key=lambda x: -x[1])


NEAR_MIN, NEAR_SHARE, LEAD = 3, .25, .8          # tokens bought within a second of each other, their part of the tokens both bought, and how often the same one is the first


def together(names, entries):
    """[(a, b, tokens)]: for each wallet of `names`, the ones that bought NEAR_MIN or more tokens within a second of it, and a good part of all the tokens both bought.
    entries = {address: {token: second of the first purchase}} of everybody that was read, on every network."""
    at = defaultdict(set)
    for a, e in entries.items():
        for t, s in e.items():
            at[t, int(s)].add(a)
    out = []
    for a in names:
        near = defaultdict(set)
        for t, s in entries.get(a, {}).items():
            for k in (-1, 0, 1):
                for b in at.get((t, int(s) + k), ()):
                    near[b].add(t)
        for b, ts in near.items():
            if b != a and len(ts) >= NEAR_MIN and len(ts) >= NEAR_SHARE * len(entries[a].keys() & entries[b].keys()):
                out.append((a, b, sorted(ts)))
    return out


def verdict(pairs, entries, place):
    """{address: code} of the pairs above. place = {(address, token): (block, index)}: who was first. A pair whose order was not read says nothing."""
    out = {}
    for a, b, ts in pairs:
        got = [(place[a, t], place[b, t]) for t in ts if (a, t) in place and (b, t) in place]
        if len(got) < NEAR_MIN:
            continue
        first, one_block = sum(1 for x, y in got if x < y), sum(1 for x, y in got if x[0] == y[0])
        if one_block >= NEAR_MIN:
            out[a] = 'SYNCHRONIZED_ENTRIES'
        elif first <= (1 - LEAD) * len(got):
            out.setdefault(a, 'COPIES_ANOTHER')
        elif first < LEAD * len(got) and sum(1 for t in ts if int(entries[a][t]) == int(entries[b][t])) >= NEAR_MIN:
            out[a] = 'SYNCHRONIZED_ENTRIES'
    return out


def choose(cands, why, funders, want=WANT, on=lambda a: True):
    """(who is on the map, {who is not: code}): the best ones first; two with the same first money count once. funders = {address: {'f', 'svc'}}."""
    stay, off, by = [], {}, {}
    names = {a for a, _, _ in cands}
    for a, _, _ in cands:
        f = funders.get(a) or {}
        src = f.get('f') if not f.get('svc') else None
        code = why.get(a)
        if not code and src and (src in stay or by.get(src)):
            code = 'SAME_HAND' if src in stay else 'SHARED_FUNDER'
        if not code and src in names and why.get(src) in ('SIDE_WALLET', 'WALLET_FARM', 'COORDINATED_GROUP', 'SYNCHRONIZED_ENTRIES'):
            code = 'BAD_MONEY'
        if not code and len(stay) >= want:
            code = 'NO_ROOM'
        if code:
            off[a] = code
            continue
        stay.append(a)
        if src:
            by[src] = a
    return stay, off


def read_funders(cands, scores, state, cache):
    """Who sent the first money of each one. Base and Ink were read with the scores; the Robinhood Chain is searched here (or was, by the daily rotation)."""
    known = {a: f for a, f in ((load(state / 'wallets_work.json', {}) or {}).get('funders') or {}).items() if f} if state else {}
    known |= cache.setdefault('funders', {})
    search = cache.setdefault('search', {})
    ask = {}
    for chain in ('base', 'ink'):
        for w in scores[chain]['wallets']:
            if w.get('funder'):
                ask.setdefault(w['address'], (chain, w['funder']))
    svc = {}
    for chain in ('base', 'ink'):
        fs = sorted({f for a, (c, f) in ask.items() if c == chain and a in {x[0] for x in cands}})
        n = rpc.batch(chain, [('eth_getTransactionCount', [f, 'latest']) for f in fs])
        code = rpc.batch(chain, [('eth_getCode', [f, 'latest']) for f in fs])
        for f, x, c in zip(fs, n, code, strict=True):
            if x is not None and c is not None:
                svc[chain, f] = int(x, 16) >= rota.SERVICE_TXS or len(c) > 2 and not c.startswith('0xef0100')
    for a, _, _ in cands:
        if a in ask and ask[a] in svc and a not in known:
            known[a] = {'f': ask[a][1], 'svc': svc[ask[a]], 'on': ask[a][0]}
    # the rest is searched in the old state of its own network, one network after the other
    home = rota.CHAIN, rota.STATE_URLS
    for chain, urls in ((home[0], home[1]), ('base', ['https://base.api.pocket.network']), ('ink', ['https://rpc-qnd.inkonchain.com', 'https://ink-rpc.publicnode.com'])):
        todo = [a for a, _, c in cands if c == chain and a not in known]
        if not todo:
            continue
        head, rota.CHAIN, rota.STATE_URLS = rpc.head(chain), chain, urls

        def one(a, head=head, chain=chain):
            try:
                known[a] = cache['funders'][a] = {**rota.first_funder(a, head, search), 'on': chain}
            except Exception as e:  # noqa: BLE001
                log('funder unread', a, str(e)[:80])
        with ThreadPoolExecutor(3) as ex:
            list(ex.map(one, todo))
    rota.CHAIN, rota.STATE_URLS = home
    return known


def main(argv):
    state = Path(argv[1]) if len(argv) > 1 else None
    scores = {c: load(ROOT / 'data' / f) for c, f in FILES}
    cache_file = Path(os.environ.get('NEXORA_CACHE', '/tmp/nexora-cache')) / 'renew.json'
    cache_file.parent.mkdir(parents=True, exist_ok=True)
    cache = load(cache_file, {}) or {}
    cands = candidates(scores)
    log('reach the bar:', {c: sum(1 for x in cands if x[2] == c) for c in scores}, len(cands))
    lists, found = bad_lists(), elsewhere(scores)
    why = {a: lists.get(a) or found.get(a) for a, _, _ in cands if lists.get(a) or found.get(a)}
    # the same second as another one that was read, on any network
    entries, tx = defaultdict(dict), {}
    for c, d in scores.items():
        for w in d['wallets']:
            for p in w.get('positions') or []:
                if p.get('firstBuyAt') and p.get('firstTx'):
                    entries[w['address']][c, p['token']], tx[w['address'], (c, p['token'])] = p['firstBuyAt'], p['firstTx']
    pairs = together([a for a, _, _ in cands if a not in why], entries)
    place = {}
    for c in scores:
        ask = sorted({(w, t) for a, b, ts in pairs for t in ts if t[0] == c for w in (a, b)})
        for k, r in zip(ask, rpc.batch(c, [('eth_getTransactionReceipt', [tx[k]]) for k in ask], size=40), strict=True):
            if r:
                place[k] = (int(r['blockNumber'], 16), int(r['transactionIndex'], 16))
    why |= verdict(pairs, entries, place)
    # a contract is not a wallet
    for chain in scores:
        for (a, _, _), c in zip(cands, rpc.batch(chain, [('eth_getCode', [a, 'latest']) for a, _, _ in cands]), strict=True):
            if c and len(c) > 2 and not c.startswith('0xef0100'):
                why.setdefault(a, 'SMART_CONTRACT')
    log('out by what was already read:', dict(count(why.values())))
    left = [x for x in cands if x[0] not in why]
    # what each one is doing now: money, last signature, who pays, who it copies, whose launches (the same robot that runs on the site)
    life.roster = lambda _state: left
    first = load(ROOT / 'data/nexora_wallet_life.json', {}) or {}
    prev, work = cache.get('life') or first.get('life') or {}, cache.get('work') or first.get('work') or {}
    if not cache.get('work'):
        for k in ('paid', 'checked', 'pairs', 'heldAt', 'at', 'head', 'n'):          # read again: the histories are new
            work.pop(k, None)
        prev = {'w': {}}
    for turn in range(12):
        prev, work = life.round_(None, prev, work, budget=100)
        cache['life'], cache['work'] = prev, work
        cache_file.write_text(json.dumps(cache))
        miss = [a for a, _, c in left if prev['w'][a].get('h') is None or not prev['w'][a].get('la') or c == 'robinhood' and a not in work['side']]
        log('round', turn + 1, prev['count'], 'still to read', len(miss))
        if not miss and turn:
            break
    unread = {}
    for a, _, _ in left:
        r = prev['w'][a]
        if a in miss:
            unread[a] = 'LIFE'
        elif r['k'] != 'on':
            why[a] = 'EMPTY' if r['k'] == 'zero' else rota.OFF[r['k']]
    funders = read_funders([x for x in left if x[0] not in why], scores, state, cache)
    cache_file.write_text(json.dumps(cache))
    for a, _, _ in left:
        f = funders.get(a)
        if a in why:
            continue
        if not f:
            unread.setdefault(a, 'FUNDER')
        elif f.get('f') in lists:
            why[a] = 'BAD_MONEY'
    why |= {a: 'UNREAD' for a in unread}
    stay, off = choose(cands, why, funders)
    out = {'version': 1, 'at': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'want': WANT, 'scoresAt': {c: d['observedAt'] for c, d in scores.items()},
           'on': stay, 'off': off, 'unread': unread, 'life': {a: {k: prev['w'][a].get(k) for k in ('k', 'c', 'h', 'la', 'nt')} for a in prev['w'] if a in dict.fromkeys(x[0] for x in cands)},
           'funders': {a: funders[a] for a in stay if funders.get(a)}}
    OUT.write_text(json.dumps(out, separators=(',', ':')) + '\n')
    log('on the map', len(stay), {c: sum(1 for x in cands if x[0] in set(stay) and x[2] == c) for c in scores}, 'missing', WANT - len(stay), 'out', dict(count(off.values())))


def count(xs):
    n = defaultdict(int)
    for x in xs:
        n[x] += 1
    return n


if __name__ == '__main__':
    main(sys.argv)
