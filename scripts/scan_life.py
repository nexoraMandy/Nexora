"""A tela da FILA DO SCAN com vida (27/12/2026, chave 'fila_viva', precisa da `tvs_vivas`). O dono: "a fila do scan deve ter mais detalhes piscando na tela, mais
estilos de animações na mesma tela variando… algo mostrando ligações ou pontos piscando como sendo movimentações".

Na investigação ao vivo, três desenhos ao mesmo tempo que vão trocando (dois no celular): as ligações, a linha das movimentações, as horas do dia, quem mais
mexeu, o registro sendo escrito e a fase da análise. Cada ponto é uma transferência de verdade (api/moves.js). Nas TVs da lateral, a fase se reveza com as
ligações do mesmo endereço. Desligada, volta o desenho só da fase (scripts/tv_live.js)."""
from token_logo import js_source, css_source

MARK = '/*nx-sl*/'


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'scan_life: ponto de inserção inválido ({html.count(old)}x): {old[:90]}')
        html = html.replace(old, new)

    once('</head>', '<style id="nxsl-css">' + css_source('scan_life.css') + '</style></head>')
    at = 'function R(){const e=ut.view,t=ut.id,n=500,a=280;'
    once(at, js_source('scan_life.js') + '\n' + at)
    once('if (b.h > 14) f(c, b, NXWL.still.matches ? Math.max(t, 6e3) : t, q);',
         'if (b.h > 14 && !(a.k === "run" && nxSlPaint(s, c, b, NXWL.still.matches ? Math.max(t, 6e3) : t, q, now, scene))) f(c, b, NXWL.still.matches ? Math.max(t, 6e3) : t, q);')
    # the strips of the list are painted by the same loop
    once('NXWL.n++; NXWL.ms += ', 'nxSlCardsDraw(now); NXWL.n++; NXWL.ms += ')
    once('st = NXWL.st && NXWL.st.a && NXWL.st.cv.isConnected, idle', 'st = NXWL.st && NXWL.st.a && NXWL.st.cv.isConnected || nxSlCardsOn(), idle')
    once('NXWL.w.length || NXWL.st) { if (!NXWL.raf', 'NXWL.w.length || NXWL.st || nxSlCardsOn()) { if (!NXWL.raf')
    return html
