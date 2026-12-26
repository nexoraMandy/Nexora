"""A lista de tokens nova (26/12/2026, ideias 2 e 8 escolhidas pelo dono): os três primeiros em cartões, os outros em linhas, com a imagem, a curva das
últimas 24 horas e um botão principal; na página inicial e no TOP TOKENS (a tabela que cortava colunas à direita em 1440 px).

A curva usa as variações de 24 h, 6 h, 1 h e 5 min da DEX Screener. Os selos que saíram dos cartões continuam na ficha do token.
Chave `radar_novo` (precisa da `carteiras_v3`). Desligada, voltam os dez cartões iguais e a tabela de antes.
"""
from token_logo import js_source, css_source

MARK = '/*nx-rd*/'


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new, count=1):
        nonlocal html
        n = html.count(old)
        if n != count:
            raise SystemExit(f'radar_new: ponto de inserção inválido ({n}x): {old[:90]}')
        html = html.replace(old, new)

    once('</head>', '<style id="nxrd-css">' + css_source('radar_new.css') + '</style></head>')
    at = 'function nxV3RadarTable(limit) {'
    once(at, js_source('radar_new.js') + '\n' + at)
    # a página inicial: o quadro TOP 10 AO VIVO e a faixa do MANDY FILES em cima, a lista nova embaixo
    once('function nxV3RadarTable(limit) {\n', 'function nxV3RadarTable(limit) {\nreturn nxV3TopBar() + (typeof nxMfBar === "function" ? nxMfBar() : "") + nxRdTable(limit);\n')
    once('function nxV3TopTable() {\n', 'function nxV3TopTable() {\nreturn nxV3TopBar() + nxRdTable(100, 1);\n')
    # no TOP TOKENS a mesma lista não aparece duas vezes
    i = html.index('if (ut.view === "tokens") {\n    sections.innerHTML = it("TOP TOKENS",')
    j = html.index('+ radar + feed;', i)
    html = html[:j] + '+ feed;' + html[j + len('+ radar + feed;'):]
    k = html.index('`<p class="note">${nxV3T("The radar list, live: only tokens that pass the filter right now', i)
    e = html.index('</p>` +\n', k) + len('</p>` +\n')
    html = html[:k] + html[e:]
    # a cada cotação só o que mudou é escrito (as imagens e o foco ficam)
    once('el.innerHTML = nxV3RadarTable(+el.dataset.nxV3Radar || 10);', 'nxRdPut(el, nxV3RadarTable(+el.dataset.nxV3Radar || 10));')
    once('el.innerHTML = nxV3TopTable();', 'nxRdPut(el, nxV3TopTable());')
    once('const list = nxV3RadarList(10);\n', 'const list = nxV3RadarList(ut.view === "tokens" ? 100 : 10);\n')
    once('nxV3VolLevel(t), t.krf || 0].join(":")', 'nxV3VolLevel(t), t.krf || 0, Math.round((t.chg24 || 0) * 10), t.lg || ""].join(":")')
    return html
