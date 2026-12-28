"""A CARTA DE CADA TOKEN (28/12/2026, pedido do dono: "junto com o link eu quero cards… uma cartinha mesmo, frente e verso"): COMPARTILHAR, com um token aberto, traz a
carta dele, que vira ao toque. As imagens saem do servidor (api/card.js, api/_card.cjs), as mesmas do link. Chave `carta_token` (precisa da `link_cartao`)."""
from token_logo import css_source, js_source

MARK = '/*nx-ca*/'


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new, count=1):
        nonlocal html
        n = html.count(old)
        if n != count:
            raise SystemExit(f'token_card: ponto de inserção inválido ({n}x): {old[:90]}')
        html = html.replace(old, new)

    once('</head>', '<style id="nxca-css">' + css_source('token_card.css') + '</style></head>')
    once('function nxShSend() {', js_source('token_card.js') + '\nfunction nxShSend() {')
    once('const o = nxShObj(); if (!o) return;\n', 'const o = nxShObj(); if (!o) return;\nif (ut.view === "token") return nxCaOpen(o, X("#nxshr"));\n')
    if 'function nxOvl(){' in html:
        once('function nxOvl(){', 'function nxOvl(){if(NXCA.el)return!0;')
    return html
