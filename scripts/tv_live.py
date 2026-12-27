"""As TVs que mostram o trabalho (27/12/2026). O dono: "quero agora uma reformulação nas tvs, o sistema enquanto funciona deve ter alguma forma de
mostrar ele trabalhando em tempo real".

Cada TV desenha, num canvas, o que o servidor está lendo naquela análise (os 30 dias da carteira, as negociações do token, o dev e as carteiras em
volta dele…); TV sem análise mostra um dos robôs que estão mesmo rodando (vigia das carteiras, TOP 10, Base, preços, últimos resultados).
No celular as cinco viram uma fileira embaixo do mapa; na investigação ao vivo (tocar numa TV) a mesma cena aparece grande.
Chave `tvs_vivas` (precisa da `fila_tvs`). Desligada, voltam as TVs de palavras do scan_tvs.js e a faixa fina no celular.
"""
from token_logo import js_source, css_source

MARK = '/*nx-wl*/'


def apply(html: str) -> str:
    if MARK in html:
        return html
    if 'nxWl' in html.replace('nxWlRender', '').replace('nxWlStage', '').replace('nxWlTvOf', '') or 'nxwl' in html:
        raise SystemExit('tv_live: o prefixo nxWl já existe na página')

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'tv_live: ponto de inserção inválido ({html.count(old)}x): {old[:90]}')
        html = html.replace(old, new)

    once('</head>', '<style id="nxwl-css">' + css_source('tv_live.css') + '</style></head>')
    at = 'function R(){const e=ut.view,t=ut.id,n=500,a=280;'
    once(at, js_source('tv_live.js') + '\n' + at)
    return html
