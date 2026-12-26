"""O logo de cada token (26/12/2026, ideia 1 escolhida pelo dono): dentro das bolhas, nas listas e nos cartões.

A imagem é a que o projeto pôs no perfil da DEX Screener. Quem a entrega ao navegador é o nosso servidor (api/logo.js: só tokens
que estão no site, 192 px) e o endereço vem junto com a cotação (`logo` no /api/market). Para tirar uma imagem ruim: pôr o contrato
do token em api/_logo_block.json. Token rejeitado não tem imagem. Sem imagem, as duas primeiras letras do símbolo.

Chave `logos_tokens` (precisa da `carteiras_v3`). O desenho nas bolhas do mapa está no map_look.py.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
MARK = '/*nx-lg*/'


def js_source(name: str) -> str:
    """lê um módulo e tira os comentários de linha inteira e a indentação (o código continua legível no .js)"""
    out = [ln.strip() for ln in open(os.path.join(HERE, name), encoding='utf-8').read().splitlines()]
    js = '\n'.join(ln for ln in out if ln and not ln.startswith('//'))
    if '</script' in js.lower():
        raise SystemExit(f'{name}: o JS não pode conter </script>')
    return js


def css_source(name: str) -> str:
    return ' '.join(ln.strip() for ln in open(os.path.join(HERE, name), encoding='utf-8').read().splitlines() if ln.strip())


def apply(html: str) -> str:
    if MARK in html:
        return html
    at = 'function R(){const e=ut.view,t=ut.id,n=500,a=280;'
    if html.count(at) != 1 or html.count('</head>') != 1:
        raise SystemExit('token_logo: ponto de inserção inválido')
    html = html.replace('</head>', '<style id="nxlg-css">' + css_source('token_logo.css') + '</style></head>')
    return html.replace(at, js_source('token_logo.js') + '\n' + at)
