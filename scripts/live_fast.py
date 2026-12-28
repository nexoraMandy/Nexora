"""Leitura rápida das carteiras (27/12/2026, chave 'leitura_rapida', precisa da `neuronios`). O dono: "o mapa de neurônios deve atualizar mais vezes".

Enquanto alguém olha, a página lê a blockchain direto (api/live.js) a cada 4 s com os neurônios abertos e a cada 20 s com a TV deles ou a atividade ao vivo à
vista; o que é novo entra por cima da lista do robô (radar/activity.json, que chega a cada ~4 min). Desligada, só a lista do robô, como antes."""
from token_logo import js_source

MARK = '/*nx-qk*/'


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'live_fast: ponto de inserção inválido ({html.count(old)}x): {old[:90]}')
        html = html.replace(old, new)

    at = 'function R(){const e=ut.view,t=ut.id,n=500,a=280;'
    once(at, js_source('live_fast.js') + '\n' + at)
    once('nxV3Act.data = data;\n', 'nxV3Act.data = data; nxQkMix();\n')
    # the neurons: the line that says what was read, and one wave for each reading
    once('<header><h2></h2><p></p>', '<header><h2></h2><p></p><p class="nxnu-lv"><i></i><span></span></p>')
    once('nxNuTip();\n}\nNXNU.tm = setTimeout', 'nxNuTip(); nxQkSay(); nxQkWave(c, W, H, now);\n}\nNXNU.tm = setTimeout')
    return html
