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
    # o mapa do terminal da Mandy: a imagem dentro da bolha (o aro continua com a cor do momento); no centro, o nome vai para baixo
    if 'function nxTMdraw(S, now) {' in html:
        for old, new in [
            ('c.drawImage(spr, n.x - r, n.y - r, 2 * r, 2 * r);\n', 'c.drawImage(spr, n.x - r, n.y - r, 2 * r, 2 * r);\nconst dc = tk && r > 5 && n.ring < 3 ? nxLgDisc(tk) : null, dq = r * .84;\ndc && c.drawImage(dc, n.x - dq, n.y - dq, 2 * dq, 2 * dq);\n'),
            ('nxTMtxt(c, s, n.x, n.y + fs * .36, "center", "#fff", n.a);\n', 'const dc = tk && nxLgDisc(tk); dc && (c.font = `500 20px ${S.f1}`);\nnxTMtxt(c, s, n.x, dc ? n.y + n.r + 28 : n.y + fs * .36, "center", "#fff", n.a);\n'),
            ('nxTMtxt(c, sub, n.x, n.y + n.r + 22, "center",', 'nxTMtxt(c, sub, n.x, n.y + n.r + (dc ? 43 : 22), "center",'),
        ]:
            if html.count(old) != 1:
                raise SystemExit(f'token_logo: ponto de inserção inválido no mapa do terminal ({html.count(old)}x): {old[:80]}')
            html = html.replace(old, new)
    return html.replace(at, js_source('token_logo.js') + '\n' + at)
