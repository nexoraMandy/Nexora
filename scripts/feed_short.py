"""A atividade ao vivo resumida (26/12/2026, ideia 7 escolhida pelo dono): uma linha por carteira e token ("comprou 6 vezes, US$ 80"), no lugar de uma por
operação. Chave `atividade_resumida` (precisa da `carteiras_v3`). Desligada, volta a tabela com todas as operações."""
from token_logo import js_source, css_source

MARK = '/*nx-fd*/'


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new, count=1):
        nonlocal html
        n = html.count(old)
        if n != count:
            raise SystemExit(f'feed_short: ponto de inserção inválido ({n}x): {old[:90]}')
        html = html.replace(old, new)

    once('</head>', '<style id="nxfd-css">' + css_source('feed_short.css') + '</style></head>')
    at = 'function nxV3Feed(wallet, token) {'
    once(at, js_source('feed_short.js') + '\n' + at)
    a = html.index('  const rows = events.slice(0, wallet || token ? 25 : 40).map(e => {')
    b = html.index('["FDV", "n"], ["TX"]], rows) +\n', a)
    b = html.index('rows) +\n', b) + len('rows) +\n')
    html = html[:a] + '  return head + nxFdList(events, byAddr, byTok, d, wallet || token || "all", wallet, token) +\n' + html[b:]
    if '/*nx-rd*/' in html:        # só o que mudou é escrito: as imagens e o foco ficam
        once('el.innerHTML = nxV3Feed(el.dataset.nxV3Feed || null);', 'nxRdPut(el, nxV3Feed(el.dataset.nxV3Feed || null));')
        once('el.innerHTML = nxV3Feed(null, el.dataset.nxV3FeedToken);', 'nxRdPut(el, nxV3Feed(null, el.dataset.nxV3FeedToken));')
    return html
