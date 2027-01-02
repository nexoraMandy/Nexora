#!/usr/bin/env python3
"""THE RECORD OF EVERY TOKEN THAT ENTERED THE LIST (02/01/2027; the owner: "Página de sinais com resultado").

The page SIGNALS shows every token the site put on its list, with what it was worth then, the highest it went while it was there
and what it is worth now: the ones that went up and the ones that did not. The public lists forget a token some days after it
leaves (top10.py keeps a refused one 72 hours or 14 days, and 30 of them at most; base_live.py and ink_live.py delete it from
their work files), so a page made from the lists alone would lose exactly the ones that went badly. This keeps them.

  fold(rec, chain, doc, at)                 one version of a public list (radar/top10.json, base.json, ink.json, sol.json) into the record
  keep(state, name, chain, doc, now)        what each robot calls right after it writes its list: radar/record_<name>.json
  python3 scripts/radar/record.py --seed [REPO]
      the record read from the history of the state branch (one version of each list per hour) → api/_record_seed.json.
      REPO = a clone that has the branch nexora-radar-state fetched (default: fetched here, without the file contents).
      Run it before publishing: it answers until the robots have written their own record, and they start from it.

A row, in short keys (the file goes to the page through /api/activity?sg=1, api/_record.cjs):
  s symbol · c chain · i when it entered (the robot's `in`) · ip the price then · mp the highest price while it was on the list,
  ma when · sp the supply (value / price) · p the last price seen, pa when · u the pool · on = 1 while it is on the list ·
  o when it left, w why (codes), k the kind (perm, mkt, obs) · n how many times it entered, ri when it came back the last time ·
  e = 1 when the price at the entry was read from the hourly history, not kept by the robot at the minute.
Nothing here is a rule of the filter: only what happened, with the same reason codes the lists already show.
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = ROOT / 'api/_record_seed.json'
B58 = '[1-9A-HJ-NP-Za-km-z]'                                           # an address of Solana: its letters are never lowered (api/_addr.cjs)
ADDR = re.compile(r'^(?:0x[0-9a-f]{40}|' + B58 + r'{32,44})$')
POOL = re.compile(r'^(?:0x(?:[0-9a-f]{40}|[0-9a-f]{64})|' + B58 + r'{32,44})$')
CODE = re.compile(r'^[A-Z0-9_]{2,40}$')
LISTS = (('top10', 'robinhood'), ('base', 'base'), ('ink', 'ink'), ('sol', 'solana'))      # the file of each robot and its chain
KEEP_S = 180 * 86400                                                   # a token that left stays on the record this long
MOST = 4000                                                            # and a record never holds more rows than this
LATE = 2 * 3600                                                        # a robot's `in` later than the first time the token was seen by more than this is a second life


def _num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) and v == v and abs(v) != float('inf') else None


def _see(r, row, at):
    """What a row of a list says that is worth keeping whatever list it is on: the name, the pool, the last price and the supply."""
    s = row.get('sym')
    if isinstance(s, str) and s.strip('$ '):
        r['s'] = re.sub(r'[^\w .#-]', '', s.lstrip('$'))[:20]
    pool = row.get('pool')
    if isinstance(pool, str) and POOL.match(pool):
        r['u'] = pool
    px = _num(row.get('px'))
    if px and px > 0:
        r['p'], r['pa'] = px, int(at)
        v = _num(row.get('fdv'))
        v = v if v is not None else _num(row.get('mcap'))              # the value the page shows (nxV3Value): FDV, else market cap
        if v and v > 0:
            r['sp'] = float('%.6g' % (v / px))
    # What the robot itself kept at the minute is the truth; the history only fills what it did not keep. One exception: a robot forgets a
    # token some days after it leaves (base_live.prune), and when the token comes back it gets a new `in`, days later. The record keeps the
    # first time the site showed it: that is when the signal was given ($PAWN: shown on 28/12, "found" again on 01/01 for one instant).
    t_in, ip, mp = _num(row.get('in')), _num(row.get('ip')), _num(row.get('mp'))
    if not t_in or t_in <= r.get('i', t_in) + LATE:
        if t_in:
            r['i'] = int(t_in)
        if ip and ip > 0:
            r['ip'] = ip
            r.pop('e', None)
        if mp and mp > 0:
            r['mp'], r['ma'] = mp, int(_num(row.get('ma')) or at)
    elif mp and mp > (r.get('mp') or 0):
        r['mp'], r['ma'] = mp, int(_num(row.get('ma')) or at)
    if 'ip' not in r and px and px > 0 and r.get('on') != 0:
        r['ip'], r['e'] = px, 1


def _left(r, at, rj=None, why=None, kind=None):
    if r.get('on') or 'o' not in r:
        rj = _num(rj)
        r['o'] = int(min(rj, at)) if rj and rj >= r.get('i', 0) else int(at)
    r['on'] = 0
    codes = [c for c in (why or []) if isinstance(c, str) and CODE.match(c)][:4]
    if codes:
        r['w'] = codes
    if kind in ('perm', 'mkt', 'obs'):
        r['k'] = kind


def fold(rec, chain, doc, at):
    """One version of a public list folded into the record `rec` ({token: row}). Pure: the same answer for the same versions in order."""
    at = int(at)
    on = set()
    for row in doc.get('list') or []:
        tok = row.get('token') if isinstance(row, dict) else None
        if not isinstance(tok, str) or not ADDR.match(tok):
            continue
        on.add(tok)
        r = rec.get(tok)
        if r is None:
            r = rec[tok] = {'c': chain, 'i': at, 'n': 0}
        back = not r.get('on')
        if back:
            r['n'] = r.get('n', 0) + 1
            if r['n'] > 1:
                r['ri'] = at
            r['on'] = 1
            for k in ('o', 'w', 'k'):
                r.pop(k, None)
        _see(r, row, at)
        px = _num(row.get('px'))
        if not _num(row.get('mp')) and px and px > (r.get('mp') or 0):    # before the robot kept the highest: the highest seen on the list
            r['mp'], r['ma'] = px, at
    for row in doc.get('rejected') or []:
        tok = row.get('token') if isinstance(row, dict) else None
        if tok in on or not isinstance(tok, str) or not ADDR.match(tok):
            continue
        r = rec.get(tok)
        if r is None:
            if not _num(row.get('in')):
                continue                                               # it never was on the list: it is not on the record
            r = rec[tok] = {'c': chain, 'i': int(row['in']), 'n': 1}
        _left(r, at, row.get('rj'), row.get('why'), row.get('rk'))
        _see(r, row, at)
    why = {}
    for e in doc.get('events') or []:                                  # a token that left and is on no list: the reason is in the events
        if isinstance(e, dict) and e.get('k') in ('out', 'rej') and e.get('token') not in why and e.get('why') != ['BELOW_THE_TOP']:
            why[e.get('token')] = e
    for tok, r in rec.items():
        if r.get('c') == chain and r.get('on') and tok not in on:
            e = why.get(tok) or {}
            _left(r, at, e.get('at'), e.get('why'))
    return rec


def trim(rec, now):
    for tok in [t for t, r in rec.items() if not r.get('on') and now - (r.get('o') or r.get('i') or 0) > KEEP_S]:
        del rec[tok]
    if len(rec) > MOST:
        for tok in sorted((t for t, r in rec.items() if not r.get('on')), key=lambda t: rec[t].get('o') or 0)[:len(rec) - MOST]:
            del rec[tok]
    return rec


def keep(state, name, chain, doc, now=None, seed=SEED, log=print):
    """What a robot calls right after it writes its list. It never raises: the record must not stop a robot."""
    try:
        now = int(now or time.time())
        path = Path(state) / f'record_{name}.json'
        try:
            rec = json.loads(path.read_text())['tokens']
        except (OSError, ValueError, KeyError, TypeError):
            try:                                                       # the first time: from what the history of the lists told
                rec = {t: r for t, r in json.loads(Path(seed).read_text())['tokens'].items() if r.get('c') == chain}
            except (OSError, ValueError, KeyError, TypeError):
                rec = {}
        trim(fold(rec, chain, doc, now), now)
        path.write_text(json.dumps({'version': 1, 'at': now, 'chain': chain, 'tokens': rec}, separators=(',', ':')) + '\n')
        return rec
    except Exception as e:  # noqa: BLE001
        log('  record failed', name, type(e).__name__, str(e)[:120])
        return None


# ------------------------------------------------------------------ the seed: the record read from the history of the state branch
def _git(repo, *args, data=None):
    return subprocess.run(['git', '-C', str(repo), *args], capture_output=True, input=data, check=True).stdout


def history(repo, ref='FETCH_HEAD', step=3600, log=print):
    """[(chain, time, document)] of the three lists, one version per `step` seconds, oldest first."""
    want = []
    for name, chain in LISTS:
        path = f'radar/{name}.json'
        rows = [l.split() for l in _git(repo, 'log', '--format=%H %ct', ref, '--', path).decode().split('\n') if l.strip()]
        seen = set()
        for sha, ct in rows:                                           # newest first: the last version of each hour
            h = int(ct) // step
            if h in seen:
                continue
            seen.add(h)
            tree = _git(repo, 'ls-tree', sha, path).decode().split()
            if len(tree) >= 3:
                want.append((chain, int(ct), tree[2]))
        log(f'  {path}: {len(rows)} versions, {len(seen)} kept')
    ids = sorted({b for _, _, b in want})
    # a clone without the file contents (--filter=blob:none): the versions that are not here are asked for in a few requests
    check = subprocess.run(['git', '-C', str(repo), 'cat-file', '--batch-check'], input='\n'.join(ids).encode(), capture_output=True,
                           env={**os.environ, 'GIT_NO_LAZY_FETCH': '1'}).stdout.decode().split('\n')
    missing = [l.split()[0] for l in check if l.endswith(' missing')]
    for i in range(0, len(missing), 200):
        subprocess.run(['git', '-C', str(repo), '-c', 'fetch.negotiationAlgorithm=noop', 'fetch', '-q', '--no-tags', '--no-write-fetch-head',
                        '--filter=blob:none', 'origin', *missing[i:i + 200]], check=True)
    out = []
    for chain, ct, blob in want:
        try:
            out.append((chain, ct, json.loads(_git(repo, 'cat-file', 'blob', blob))))
        except ValueError:
            continue
    return sorted(out, key=lambda x: x[1])


def seed(repo=None, out=SEED, log=print):
    if repo is None:                                                   # the branch, without the contents of the files (a few MB)
        repo = Path(subprocess.run(['mktemp', '-d'], capture_output=True, text=True, check=True).stdout.strip())
        url = subprocess.run(['git', '-C', str(ROOT), 'remote', 'get-url', 'origin'], capture_output=True, text=True, check=True).stdout.strip()
        for cmd in (['init', '-q'], ['remote', 'add', 'origin', url], ['config', 'extensions.partialClone', 'origin'],
                    ['config', 'remote.origin.promisor', 'true'], ['config', 'remote.origin.partialclonefilter', 'blob:none'],
                    ['fetch', '-q', '--filter=blob:none', 'origin', 'nexora-radar-state']):
            _git(repo, *cmd)
    rec, last = {}, 0
    for chain, ct, doc in history(repo, log=log):
        fold(rec, chain, doc if isinstance(doc, dict) else {}, ct)
        last = max(last, ct)
    rec = {t: r for t, r in rec.items() if r.get('ip')}                # without the price at the entry there is nothing to tell
    Path(out).write_text(json.dumps({'version': 1, 'at': last, 'tokens': rec}, separators=(',', ':'), sort_keys=True) + '\n')
    on = sum(1 for r in rec.values() if r.get('on'))
    log(f'{len(rec)} tokens on the record ({on} on the list, {len(rec) - on} left), until {time.strftime("%d/%m %H:%M UTC", time.gmtime(last))} → {out}')
    return rec


if __name__ == '__main__':
    if '--seed' in sys.argv:
        a = [x for x in sys.argv[1:] if x != '--seed']
        seed(Path(a[0]) if a else None)
    else:
        print(__doc__)
