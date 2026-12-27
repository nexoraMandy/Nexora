"""NEURÔNIOS (27/12/2026, chave 'neuronios'): as carteiras ativas do mapa operando, como um sistema nervoso. O dono: "os gráficos na tela não devem ser
fictícios, devem mostrar coisas reais acontecendo, quero um exclusivo para a função de analisar as wallets em tempo real… algo no estilo neurônios que
brilham nas conexões". Uma das TVs é sempre ela e, tocada, abre por cima da página (também em #neuronios). Precisa da `tvs_vivas` e da `carteiras_vivas`."""
from token_logo import js_source, css_source

MARK = '/*nx-nu*/'


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'neurons: ponto de inserção inválido ({html.count(old)}x): {old[:90]}')
        html = html.replace(old, new)

    once('</head>', '<style id="nxnu-css">' + css_source('neurons.css') + '</style></head>')
    at = 'function R(){const e=ut.view,t=ut.id,n=500,a=280;'
    once(at, js_source('neurons.js') + '\n' + at)
    # the page under it stays still, and the terminal does not take its keys
    if 'function nxOvl(){' in html:
        once('function nxOvl(){', 'function nxOvl(){if(NXNU.on)return!0;')
    return html
