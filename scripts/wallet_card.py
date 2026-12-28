"""The wallet's card (key 'ficha_carteira', 27/12/2026): the cash it has now, the profit of the 30 days and the profit token by token, beside the map, on the
map and in a chart under it. Needs 'carteiras_vivas' (the reading of the robot is shown until the page's own arrives)."""
from pathlib import Path

from token_logo import js_source

HERE = Path(__file__).resolve().parent
MARK = '/*nx-wc*/'


def apply(html):
    if MARK in html:
        return html

    def once(old, new):
        nonlocal html
        n = html.count(old)
        if n != 1:
            raise SystemExit(f'wallet_card: ponto de inserção inválido ({n}x): {old[:90]}')
        html = html.replace(old, new)

    once('function q(){return nxResearchSidebar()}', js_source('wallet_card.js') + 'function q(){return nxResearchSidebar()}')
    html = html.replace('</style>', (HERE / 'wallet_card.css').read_text(encoding='utf-8') + '</style>', 1)
    once('if (k) h = `${nxWiTag(w)}<b>${nxV3T("STAYS ", "FICA ")}', 'h = nxWcStrip(w) + (!k ? "" : `${nxWiTag(w)}<b>${nxV3T("STAYS ", "FICA ")}')
    once('<span class="nx-wi-n">${nxV3T(...NXWI_K[k].w)}</span>`;', '<span class="nx-wi-n">${nxV3T(...NXWI_K[k].w)}</span>`);')
    # the second line under a token of an open wallet: what it made there
    once('function nxWiLab(e) {\n  if (!e.wi) return null;', 'function nxWiLab(e) {\n  if (!e.wi) return nxWcLab(e);')
    once('" · $" + Math.round(e.wi.usd) : "") : null;', '" · $" + Math.round(e.wi.usd) : "") : nxWcLab(e);')
    once('(/TRADED|LEFT|SAIU| 0\\.0%/.test(e.lab)?"":" al")', '(/TRADED|LEFT|SAIU| 0\\.0%|^[+−]/.test(e.lab)?"":" al")')
    return html


def apply_look(html):
    """On the canvas (map_look.js): profit in green, loss in coral, and on a phone the number stays under the name."""
    def once(old, new):
        nonlocal html
        n = html.count(old)
        if n != 1:
            raise SystemExit(f'wallet_card: ponto de inserção inválido ({n}x): {old[:90]}')
        html = html.replace(old, new)
    once('e.al ? "#ffd8ac" : "rgba(176,192,236,.95)", hc, 3, x, y + f * 1.04', 'e.al ? "#ffd8ac" : e.t2[0] === "+" ? "#7ff0b4" : e.t2[0] === "−" ? "#ffb0a8" : "rgba(176,192,236,.95)", hc, 3, x, y + f * 1.04')
    once('function nxLkOne(e, slim, m) { return slim && m && e && !e.al && e.n.k === "t" }', 'function nxLkOne(e, slim, m) { return slim && m && e && !e.al && e.n.k === "t" && !/^[+−]/.test(e.t2 || "") }')
    return html
