"""O 2º anel do mapa com um token ou uma carteira aberta (27/12/2026, pedido do dono: "o mapa de bolhas no terminal é mais completo, ele mostra mais
conexões"): em volta de um token, os outros tokens que as carteiras dele negociaram; em volta de uma carteira, as outras carteiras do mapa nesses tokens.
Só ligações que o site já tem. Chave `mapa_ligacoes` (precisa da `mapa_podio`). O lugar de cada uma é do nxLkGal (map_look.js)."""
from token_logo import js_source

MARK = '/*nx-wb*/'


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new):
        nonlocal html
        n = html.count(old)
        if n != 1:
            raise SystemExit(f'map_web: ponto de inserção inválido ({n}x): {old[:90]}')
        html = html.replace(old, new)

    at = 'function R(){const e=ut.view,t=ut.id,n=500,a=280;'
    once(at, js_source('map_web.js') + '\n' + at)
    # as linhas do 2º anel embaixo de tudo; os nomes por cima das bolhas
    once('c.lineCap = "round";\nfor (const e of Xe) {', 'nxWbLines(c, k, ox, oy, hl, dimE) && (busy = 1);\nc.lineCap = "round";\nfor (const e of Xe) {')
    once('if (Qe.length) {\nconst p1 = 16 * k,', 'nxWbNames(c, k, ox, oy, hl, still, qf) && (busy = 1);\nif (Qe.length) {\nconst p1 = 16 * k,')
    # numa bolha pequena, sem a marca de estilo e sem os dois aros de fora
    once('if (w && o.wi) {', 'if (w && o.wi && !n.far) {')
    once('if (rn > 3.5 && !lk) {', 'if (rn > 3.5 && !lk && !n.far) {')
    # o mouse numa bolha acende o que está ligado a ela, também entre os dois anéis
    once('S.hlE.add(e), S.hl.add(e.e.w === id ? e.e.t : e.e.w));', 'S.hlE.add(e), S.hl.add(e.e.w === id ? e.e.t : e.e.w));\ndt(ut.view) || id === ut.id || (NXWB.of.get(id) || []).forEach(i => S.hl.add(i));')
    once('["ring","RINGED SPHERE = TOKEN"]];', '...nxWbLeg(),["ring","RINGED SPHERE = TOKEN"]];')
    return html
