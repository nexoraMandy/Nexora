"""The life of the wallets on the page (key 'carteiras_vivas', 27/12/2026): only the active ones on the map and in the ranking, the others in the board
UNDER OBSERVATION with where their money went. The reading is of scripts/radar/wallet_life.py: `nxV3.life` comes with the page
(data/nexora_wallet_life.json) and /api/activity brings the robot's last round. Needs 'carteiras_por_dentro' (it uses its place of each wallet)."""
import json
from pathlib import Path

from token_logo import js_source

HERE = Path(__file__).resolve().parent
MARK = '/*nx-lv*/'


def snapshot():
    """What the page starts from: the fields /api/activity gives, no more (never the numbers of the bar of the map)."""
    src = HERE.parent / 'data/nexora_wallet_life.json'
    if not src.exists():
        return None
    d = json.loads(src.read_text())['life']
    step = lambda g: {k: g[k] for k in ('a', 'u', 'k', 'at', 'ch', 'tx', 'x', 'n', 'c', 'new', 'm') if g.get(k) is not None}      # noqa: E731
    w = {a: {**{k: r[k] for k in ('k', 'c', 'h', 'la', 'lx', 'at', 'box', 'cp', 'side') if r.get(k) is not None}, **({'go': [step(g) for g in r['go']]} if r.get('go') else {})} for a, r in d['w'].items()}
    return {'version': 1, 'at': d['at'], 'eth': d['eth'], 'count': d['count'], 'w': w, 'moves': [{**step(m), 'from': m['from']} for m in d.get('moves', [])],
            'eyes': {a: {'n': len(e['w']), 'c': round(sum(x.get('c') or 0 for x in e['w']), 2), 'log': [{**step(m), 'from': m['from']} for m in e['log']]}
                     for a, e in (d.get('eyes') or {}).items() if (d['w'].get(a) or {}).get('k', 'on') != 'on'}}


def apply(html):
    if MARK in html:
        return html

    def once(old, new):
        nonlocal html
        n = html.count(old)
        if n != 1:
            raise SystemExit(f'wallet_live: ponto de inserção inválido ({n}x): {old[:90]}')
        html = html.replace(old, new)

    once('function q(){return nxResearchSidebar()}', js_source('wallet_live.js') + 'function q(){return nxResearchSidebar()}')
    html = html.replace('</style>', (HERE / 'wallet_live.css').read_text(encoding='utf-8') + '</style>', 1)
    # who is off the map has no place on it, in no style (the wallets under observation of Solana have one in the overview, after all the others)
    once('  const f = nxWiF();\n  if (!f) return _e[w.id];', '  if (w.off && w.off !== "few") return null;\n  const f = nxWiF();\n  if (!f) return _e[w.id];')
    once('function nxWiList(k) { return ee.filter(w => nxWiStyle(w) === k); }', 'function nxWiList(k) { return ee.filter(w => !w.off && nxWiStyle(w) === k); }')
    return html
