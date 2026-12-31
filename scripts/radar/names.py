"""Is each token of the site the original, and why the ones that fell a lot did (owner, 31/12/2026, after the film of $OOZE: "ja adiciona um filtro novo de imitacao. Se o token
caiu muito, voce tem que pesquisar o porque… e se ele e imitacao. Se tem muito token lancando ao mesmo tempo, com o mesmo nome, entao voce tem que verificar se ele e original ou
nao").

The rule and the readings are in one place, api/_scan_name.cjs and api/_scan_fell.cjs (the scan queue uses them too); this runs them for the robots of the three lists (names.cjs)
and keeps, in the state of each token:

  nm   {v, n, b, m, how, of, at}: own / first / only / name = nothing against it; open = many of the same name and nobody proves it is the original → under observation
       (NAME_UNPROVEN, top10.watched), and back by itself when its project shows the contract; copy = the project shows another contract → IMITATION, refused for good. Two
       readings in a row say that, CONFIRM_S apart: at the first one it leaves the list.
  fw   why it fell, for a token FELL % or more under its highest: the worst two hours of its life, who sold and who bought in them.

A token is read before it is shown for the first time, again every week (one without a proof every few hours), and at once when it falls that much. A source that does not answer
says nothing against anybody."""
import json
import subprocess
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVERY_S, OPEN_S, AGAIN_S, CONFIRM_S, FELL_S = 7 * 86400, 6 * 3600, 3600, 600, 24 * 3600
FELL, UP = 50, 35              # % under its highest that asks for the reason; back above this, a new fall is a new question
MAX_RUN, TRIES = 8, 3          # tokens in one turn; turns that try to read a new token before it is shown without this
CODES = {'copy': 'IMITATION', 'open': 'NAME_UNPROVEN'}
SAYS = ('v', 'n', 'b', 'm', 'how', 'of')
WHY = ('at', 'to', 'd', 's', 'b', 'us', 'ub', 'top', 'dev', 'my', 'slow')


def fall(row, w):
    """% under its highest, of the last 72 h or of its life: the larger of the two"""
    d = [row.get('drawdownPct'), row.get('lifeDropPct'), *(w.get('dd') or [])]
    return max([x for x in d if isinstance(x, (int, float))] or [0])


def asks(w, row, now):
    """what there is to read of a token now: 'n' = the name, 'f' = why it fell"""
    nm, fw, d = w.get('nm') or {}, w.get('fw') or {}, fall(row, w)
    if d < UP:
        nm.pop('fl', None)
    new_fall = d >= FELL and nm.get('v') and not nm.get('fl')
    return ('n' if now >= nm.get('nx', 0) or new_fall and nm.get('v') != 'copy' else '') + ('f' if d >= FELL and row.get('quote') and now >= (fw.get('nx') or 0) else '')


def record(w, got, ask, row, now):
    """writes down one reading"""
    nm, new = w.get('nm') or {}, got.get('nm')
    if 'n' in ask:
        if new and new.get('v'):
            c = (nm.get('c') or 0) + 1 if new['v'] == 'copy' else 0
            w['nm'] = {**{k: new[k] for k in SAYS if new.get(k) is not None}, 'at': int(now), **({'c': c} if c else {}), **({'fl': 1} if fall(row, w) >= FELL else {}),
                       'nx': int(now) + (CONFIRM_S if c == 1 else OPEN_S if new['v'] == 'open' else EVERY_S)}
        else:
            w['nm'] = {**nm, 'q': (nm.get('q') or 0) + 1, 'nx': int(now) + (CONFIRM_S if not nm.get('v') else AGAIN_S)}
    if 'f' in ask:
        fw = got.get('fw')
        w['fw'] = {**{k: fw[k] for k in WHY if fw.get(k) is not None}, 'ck': int(now), 'nx': int(now) + FELL_S} if fw else {**(w.get('fw') or {}), 'nx': int(now) + AGAIN_S}


def suspect(w):
    """off the list until it is read: a new token never read, or one whose project showed another contract once"""
    nm = w.get('nm') or {}
    return nm.get('v') == 'copy' or not nm.get('v') and bool((w.get('e') or {}).get('mint')) and not (w.get('sh') or w.get('was')) and (nm.get('q') or 0) < TRIES


def unproven(w):
    return (w.get('nm') or {}).get('v') == 'open'


def public(w):
    """what the page gets"""
    nm, fw = w.get('nm') or {}, w.get('fw') or {}
    return {**({'nm': {k: nm[k] for k in (*SAYS, 'at') if k in nm}} if nm.get('v') else {}), **({'fw': {k: fw[k] for k in WHY if k in fw}} if fw.get('d') else {})}


def ask_node(chain, jobs, budget):
    with tempfile.TemporaryDirectory(prefix='nx-names-') as d:
        a, b = Path(d) / 'jobs.json', Path(d) / 'out.json'
        a.write_text(json.dumps({'chain': chain, 'until': int((time.time() + budget) * 1000), 'tokens': jobs}))
        try:
            subprocess.run(['node', str(HERE / 'names.cjs'), str(a), str(b)], timeout=budget + 100, check=False)
        except subprocess.TimeoutExpired:
            pass                                            # what was written counts
        return json.loads(b.read_text()) if b.exists() else {}


def run(items, chain, now, budget=60, log=print, node=ask_node):
    """items = {token: (state in the work file, its market row, wallets of the dev)}. Returns {token: codes} for the ones to refuse for good now."""
    due, mine = [], None
    for t, (w, row, group) in items.items():
        a = asks(w, row, now) if row and (row.get('symbol') or w.get('sym')) else ''
        if a:
            due.append((not suspect(w), bool((w.get('nm') or {}).get('v')), 'n' not in a, (w.get('nm') or {}).get('nx') or 0, t, a))
    due.sort()                                              # whoever is hidden until this is read goes first
    if due:
        try:
            mine = [r[0] for r in json.loads((HERE.parents[1] / 'api/_share_wallets.json').read_text())['list']]
        except (OSError, ValueError, KeyError):
            mine = []
        jobs = []
        for *_, t, a in due[:MAX_RUN]:
            w, row, group = items[t]
            mint, info = (w.get('e') or {}).get('mint') or {}, row.get('info') or w.get('info') or {}
            born = {'block': mint['block']} if mint.get('block') else {'at': row['createdAt']} if row.get('createdAt') else None
            jobs.append({'token': t, 'sym': row.get('symbol') or w.get('sym'), 'born': {**(born or {}), 'at': row.get('createdAt')} if born else None, 'web': info.get('web') or info.get('site'), 'mint': {k: mint[k] for k in ('signer', 'tx') if mint.get(k)}, 'ask': a,
                         'pool': row.get('pool'), 'quote': row.get('quote'), 'priceUsd': row.get('priceUsd'), 'group': sorted(group), 'mine': mine})
        got = node(chain, jobs, budget)
        for j in jobs:
            w, row, _ = items[j['token']]
            if j['token'] in got:                           # out of time before its turn: first of the next one
                record(w, got[j['token']], j['ask'], row, now)
        said = {t: (items[t][0].get('nm') or {}).get('v') for t in got}
        log(f'names: {len(got)} of {len(due)} read', {t[:10]: v for t, v in said.items() if v in CODES} or '')
    return {t: [CODES['copy']] for t, (w, *_) in items.items() if (w.get('nm') or {}).get('v') == 'copy' and (w['nm'].get('c') or 0) >= 2}
