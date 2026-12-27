"""A entrada das partes da página (26/12/2026, ideia 10 escolhida pelo dono): cada uma só na primeira vez que é vista, em menos de um segundo; os números
grandes contam até o valor. "Reduzir movimento": tudo no lugar. Chave `entrada_secoes` (precisa da `carteiras_v3`)."""
from token_logo import js_source, css_source

MARK = '/*nx-in*/'


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new, count=1):
        nonlocal html
        n = html.count(old)
        if n != count:
            raise SystemExit(f'enter: ponto de inserção inválido ({n}x): {old[:90]}')
        html = html.replace(old, new)

    once('</head>', '<style id="nxin-css">' + css_source('enter.css') + '</style></head>')
    at = 'function R(){const e=ut.view,t=ut.id,n=500,a=280;'
    once(at, js_source('enter.js') + '\n' + at)
    a = html.index('new IntersectionObserver(e=>{Je=e[0].isIntersecting')
    html = html[:a] + 'nxInBoot(),' + html[a:]
    return html
