"""O DESENHO NOVO, etapa 1 (02/01/2027). O dono mandou o conceito "Nexora full redesign concept" e pediu: "quero que você comece a alterar o site,
aqui está a imagem de como deve ficar", sem mexer no site publicado.

O que esta etapa traz (chave `redesenho`):
- um sistema só para todas as telas: as cores do conceito, cantos arredondados, dourado = a ação principal;
- a barra de cima: busca (endereço, $TICKER ou número da carteira), de quando são os dados, alertas, som, idioma e carteira;
- o menu: 03 SIGNALS (era MANDY FOMO), 04 MANDY FILES, 05 GUIDE (era ROADMAP);
- a primeira visita no lugar do START: o que a NEXORA faz, a busca e três caminhos; quem volta vai direto para o mapa;
- o som começa desligado (um botão só para música, efeitos e voz); a escolha fica guardada;
- TOP WALLETS: Mapa | Lista, filtros de rede, ritmo e histórico curto, a carteira escolhida ao lado com VIGIAR e ABRIR FICHA, e a marca
  CEDO (anel tracejado no mapa) em quem tem menos de 20 operações fechadas;
- TOP TOKENS: a lista primeiro, simples, com filtros, Na lista | Rejeitados e as mudanças ao vivo numa linha;
- celular: o nome da página e a idade dos dados em cima; embaixo, cinco lugares, o último é MAIS.

Nenhum número, regra do filtro ou robô muda. O método da nota continua interno (Fase V): o painel da carteira mostra só fatos públicos.
Com `?ui=old` no endereço a mesma página abre com o desenho de antes (para comparar). Desligada a chave, nada disto vai para a página.
"""
import glob
import json
import os

from token_logo import js_source, css_source

MARK = '/*nx-ui*/'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MAG = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg>'
SPK = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5h3.5L12 6v12l-4.5-3.5H4z" stroke-linejoin="round"/>'
       '<path class="w" d="M15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11"/></svg>')
BELL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 16.5V11a6 6 0 0 1 12 0v5.5l1.5 2h-15zM10 20.5a2 2 0 0 0 4 0" stroke-linejoin="round"/></svg>'

# antes de pintar: o desenho novo e, para quem nunca veio (e não chegou por um link direto), a primeira visita
HEAD = ('<script id="nxui-head">(function(){var d=document.documentElement,s=location.search;if(/[?&]ui=old\\b/.test(s))return;d.classList.add("nxui");'
        'try{var deep=location.pathname!=="/"||location.hash.length>1||/[?&](open|intro|diag)=/.test(s);'
        'if(/[?&]hero=1/.test(s)||(!deep&&!localStorage.getItem("nx_seen")))d.classList.add("nxui-new")}catch(e){}})()</script>')

TOP = ('<form id="nxuis" role="search" data-noi18n>' + MAG + '<input id="nxuiq" type="search" autocomplete="off" spellcheck="false" enterkeyhint="search" '
       'placeholder="Search any token or wallet, or paste an address" aria-label="Search any token or wallet"><button class="nxui-g" type="submit">SCAN</button></form>'
       '<button type="button" class="nxui-p" id="nxuil" data-noi18n aria-haspopup="dialog" aria-expanded="false"><i class="d"></i><span>Live</span></button>'
       '<button type="button" class="nxui-p" id="nxuia" data-noi18n aria-haspopup="dialog" aria-expanded="false">' + BELL + '<span>Alerts</span><b hidden></b></button>'
       '<button type="button" class="nxui-p" id="nxuisd" data-noi18n aria-pressed="false">' + SPK + '<span>Sound off</span></button> ')


def art():
    """A Mandy acenando (o busto 00 do terminal), já publicada com o site."""
    f = sorted(glob.glob(os.path.join(ROOT, 'assets', 'mt', 'b00.*.webp')))
    if not f:
        raise SystemExit('redesign: falta assets/mt/b00.*.webp (a Mandy acenando)')
    return '/assets/mt/' + os.path.basename(f[0])


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new, count=1):
        nonlocal html
        n = html.count(old)
        if n != count:
            raise SystemExit(f'redesign: ponto de inserção inválido ({n}x): {old[:90]}')
        html = html.replace(old, new)

    cfg = 'const NXUIC = ' + json.dumps({'art': art(), 'mag': MAG, 'spk': SPK}) + ';\n'
    once('</head>', HEAD + '<style id="nxui-css">' + css_source('redesign.css') + '</style></head>')
    # a página: a barra de cima e a primeira visita
    once('<div id="topr">', '<div id="topr">' + TOP)
    once('<header id="hud">', '<div id="nxuih" data-noi18n></div><header id="hud">')
    # liga tudo, e abre sem o START
    once('nxApBoot(),', 'nxApBoot(),nxUiBoot(),')
    once('function Y(){if(bt)return;', 'function Y(){if(NXUI.on)return void nxUiOpen();if(bt)return;')
    once('nxApSync()}const ct={size:', 'nxApSync(),nxUiHead()}const ct={size:')
    # TOP WALLETS: a carteira escolhida ao lado, a lista nova embaixo, o toque na bolha escolhe
    once('const radar = nxV3RadarList(100).length;', 'if (NXUI.on && ut.view === "wallets") return nxUiSide();\n  const radar = nxV3RadarList(100).length;')
    once("sections.innerHTML = radar.replace('class=\"sec in half r\"', 'class=\"sec in\"') + feed + rot + sections.innerHTML + lv;",
         "sections.innerHTML = NXUI.on ? nxUiWalletSecs(feed, rot, lv) : radar.replace('class=\"sec in half r\"', 'class=\"sec in\"') + feed + rot + sections.innerHTML + lv;")
    once('e.addEventListener("click",()=>{F(null),P(je[t].k,t)})', 'e.addEventListener("click",()=>{F(null),nxUiTap(t)||P(je[t].k,t)})')
    # os filtros de rede e de histórico curto andam junto com o de ritmo (no mapa e na lista)
    once('function nxWiF() { return NXWI && ut.view === "wallets" ? NXWI.f : null; }',
         'function nxWiF() { return NXWI && ut.view === "wallets" ? NXWI.f || (nxUiWAny() ? "*" : null) : null; }')
    once('function nxWiList(k) { return ee.filter(w => !w.off && nxWiStyle(w) === k); }',
         'function nxWiList(k) { return ee.filter(w => !w.off && (k === "*" || nxWiStyle(w) === k) && nxUiWOk(w)); }')
    once('const n = nxWiList(NXWI.f).length, ps = nxV3Ring(n)', 'const n = nxWiList(nxWiF()).length, ps = nxV3Ring(n)')
    # o histórico curto no mapa: anel dourado tracejado
    once('c.beginPath(); c.arc(x, y, R + Math.max(2.4, R * .13), 0, 6.2832); c.stroke();',
         'nxUiDash(c, n, R); c.beginPath(); c.arc(x, y, R + Math.max(2.4, R * .13), 0, 6.2832); c.stroke(); c.setLineDash([]);')
    once('if (!pk || al < .02) return;', 'if (w && !pk && al >= .02) nxUiRing(c, n, x, y, R, al, v);\nif (!pk || al < .02) return;')
    # TOP TOKENS: a lista simples, uma linha por token, e as mudanças numa linha
    once('return `<div class="nxrd"><div class="nxrd-g">${list.slice(0, 3).map(nxRdCard).join("")}</div>',
         'if (NXUI.on) return nxUiTokens(list, cut);\nreturn `<div class="nxrd"><div class="nxrd-g">${list.slice(0, 3).map(nxRdCard).join("")}</div>')
    once('return nxV3TopBar() + nxRdTable(100, 1);', 'return (NXUI.on ? nxUiLive() : nxV3TopBar()) + nxRdTable(100, 1);')
    # o menu de compra: o link que leva o nosso código de indicação diz isso, e a frase embaixo explica
    once('<em>${b.app?"APP · COPIES THE CA":"TELEGRAM · COPIES THE CA"}</em>', '<em>${b.app?"APP · COPIES THE CA":"TELEGRAM · COPIES THE CA"}${nxUiPartner(b)}</em>')
    once('DYOR, not financial advice.</p>`;p.innerHTML=h;', 'DYOR, not financial advice.</p>`+nxUiPartnerNote();p.innerHTML=h;')
    # o scan: o que cada palavra do resultado quer dizer
    once('(r.phase2 ? phase2Box(j, r) : mapBtn(j, r));', '(r.phase2 ? phase2Box(j, r) : mapBtn(j, r));\n    out += self.nxUiWords ? nxUiWords(j.kind) : "";')
    # o código novo entra por último: os remendos de cima não podem casar com ele
    at = 'function R(){const e=ut.view,t=ut.id,n=500,a=280;'
    once(at, cfg + js_source('redesign.js') + '\n' + at)
    return html
