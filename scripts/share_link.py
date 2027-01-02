"""O link de cada token e carteira (26/12/2026, ideia 9 escolhida pelo dono): enquanto um está aberto o endereço da página é o dele (/t/0x… e /w/0x…), com botão
COMPARTILHAR; no X e no Telegram o link mostra a imagem daquele token (api/share.js e api/card.js). Chave `link_cartao` (precisa da `carteiras_v3`)."""
from token_logo import js_source, css_source

MARK = '/*nx-sh*/'
AT = '/^#\\/[tw]\\/\\w{32,44}$/.test(location.hash)||/^\\/[tw]\\/\\w{32,44}\\/?$/.test(location.pathname)'


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new, count=1):
        nonlocal html
        n = html.count(old)
        if n != count:
            raise SystemExit(f'share_link: ponto de inserção inválido ({n}x): {old[:90]}')
        html = html.replace(old, new)

    once('</head>', '<style id="nxsh-css">html.nxsh-go #intro{visibility:hidden}' + css_source('share_link.css') + '</style><script>(' + AT + ')&&document.documentElement.classList.add("nxsh-go")</script></head>')
    at = 'function R(){const e=ut.view,t=ut.id,n=500,a=280;'
    once(at, js_source('share_link.js') + '\n' + at)
    a = html.index('function W(){')                     # a barra de cima do mapa, escrita a cada vista
    html = html[:a] + 'function W(){nxShSync();' + html[a + len('function W(){'):]
    # who arrives by the link has no opening: the background that follows the mouse looked for its layers before they were drawn, and stopped for good
    once("xt&&xt[0].isConnected||", "xt&&xt[0]&&xt[0].isConnected||")
    once('"wallets"===ut.view?location.pathname:"tokens"===ut.view?"#top-tokens":"#"+ut.view+"-"+ut.id', 'nxShTo()')
    a = html.index('new IntersectionObserver(e=>{Je=e[0].isIntersecting')
    html = html[:a] + 'setTimeout(nxShBoot,0),' + html[a:]
    return html
