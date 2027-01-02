"""O DESENHO NOVO, etapas 1 e 2 (02/01/2027). O dono mandou o conceito "Nexora full redesign concept" e pediu: "quero que você comece a alterar o site,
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

Etapa 2 (mesmo dia; `redesign_pages.js` e `.css`), a resposta primeiro nas telas de dentro:
- página do token: três respostas em cima (checagens, red flags, quem segura), o gráfico de valor primeiro, as red flags à vista, as
  checagens em cinco grupos e o que não foi checado;
- ficha da carteira: uma frase com os números públicos dela, lucro ou mapa de ligações, token por token, VIGIAR e o que não dá para verificar;
- carteira do dev: uma frase em cima do mapa (o mesmo veredito do mapa), a linha do tempo curta e "como é um ruim" (o caso grátis do MANDY FILES);
- menu de compra: "antes de ir"; premium: grátis e premium lado a lado;
- a visita guiada aponta para onde cada coisa mora no desenho novo e leva a página ao mapa quando fala do mapa.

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


def bad_case():
    """O caso grátis do MANDY FILES em que o dev vendeu em segundos (o 002, de clones), para o "como é um ruim" do mapa do dev:
    os números saem do arquivo do caso, nunca escritos à mão. Sem o caso, sem o quadro."""
    try:
        with open(os.path.join(ROOT, 'data', 'nexora_mandy_files.json'), encoding='utf-8') as f:
            cases = json.load(f).get('cases', [])
    except (OSError, ValueError):
        return None
    for c in cases:
        if c.get('kind') == 'clones' and c.get('free'):
            m = next((r for r in c.get('rows', []) if r.get('t') == c.get('token')), None)
            if m and m.get('sold', 0) >= 1 and 0 < m.get('ss', 0) <= 120:
                return {'id': c['id'], 'pct': round(m['sold']), 's': m['ss']}
    return None


# UMA ANÁLISE GRÁTIS POR DIA (etapa 3): o que entra no código do premium (scripts/premium.js), só com o desenho novo
FREE_JS = r'''  // ---- ONE FREE SCAN A DAY with the wallet connected (02/01/2027; only with the new design). The server counts it (api/scan.js); the page
  // only remembers when the next one comes, so it does not send a scan that will be refused.
  function freeOn() { return document.documentElement.classList.contains("nxui"); }
  function freePt() { return /^pt/i.test(document.documentElement.lang || ""); }
  function freeMem() { try { var m = JSON.parse(localStorage.getItem("nx_free") || "null"); return m && S.addr && m.a === S.addr && m.next > Date.now() ? m : null; } catch (e) { return null; } }
  function freeSet(next) { try { S.addr && localStorage.setItem("nx_free", JSON.stringify({ a: S.addr, next: next })); } catch (e) {} }
  function freeOk() { return freeOn() && !!S.addr && S.st === "low" && !freeMem(); }
  function freeWhen(ms) { return new Date(ms).toLocaleTimeString(freePt() ? "pt-BR" : "en-US", { hour: "2-digit", minute: "2-digit", hour12: false }); }
  function freeBox() {
    if (!freeOn() || S.ok || S.why !== "queue") return "";
    var m = freeMem(), pt = freePt();
    var say = m ? (pt ? "A análise grátis de hoje já foi usada. A próxima libera às " + freeWhen(m.next) + "." : "Today's free scan is used. The next one opens at " + freeWhen(m.next) + ".")
      : S.addr ? (pt ? "Você tem 1 análise grátis por dia com esta carteira conectada." : "You have 1 free scan a day with this wallet connected.")
      : (pt ? "Conecte a carteira e ganhe 1 análise grátis por dia." : "Connect a wallet and get 1 free scan a day.");
    return '<div class="nxpr-free' + (m ? " used" : "") + '"><b>' + (pt ? "GRÁTIS" : "FREE") + "</b><span>" + esc(say) + "</span></div>";
  }
  self.nxPrFreeSeen = function (r) {               // what the server answered to a scan that was sent
    if (!r || !r.free || !r.free.next || !freeOn()) return;
    freeSet(r.free.next);
    r.ok && r.free.used && typeof nxToast === "function" && nxToast(freePt() ? "ANÁLISE GRÁTIS DE HOJE USADA · A PRÓXIMA LIBERA ÀS " + freeWhen(r.free.next) : "TODAY'S FREE SCAN USED · THE NEXT ONE OPENS AT " + freeWhen(r.free.next));
  };
  self.nxPrWhyQ = function () {                    // the sentence of the queue when it says no
    if (!freeOn() || S.ok) return null;
    var m = freeMem(), pt = freePt();
    return m ? (pt ? "A análise grátis de hoje já foi usada: a próxima libera às " + freeWhen(m.next) + ". Com 250 mil $NEXORA na carteira você analisa sem limite." : "Today's free scan is used: the next one opens at " + freeWhen(m.next) + ". With 250,000 $NEXORA in the wallet you scan without a limit.")
      : !S.addr ? (pt ? "Conecte a carteira: você tem 1 análise grátis por dia. Com 250 mil $NEXORA, sem limite." : "Connect a wallet: you get 1 free scan a day. With 250,000 $NEXORA, no limit.") : null;
  };
  self.nxPrFree = function () { return freeOn() && !S.ok ? { wallet: !!S.addr, ok: freeOk(), next: (freeMem() || {}).next || 0 } : null; };
'''


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new, count=1):
        nonlocal html
        n = html.count(old)
        if n != count:
            raise SystemExit(f'redesign: ponto de inserção inválido ({n}x): {old[:90]}')
        html = html.replace(old, new)

    import features
    cfg = 'const NXUIC = ' + json.dumps({'art': art(), 'mag': MAG, 'spk': SPK, 'bad': features.on('mandy_files') and bad_case() or None}) + ';\n'
    once('</head>', HEAD + '<style id="nxui-css">' + css_source('redesign.css') + css_source('redesign_pages.css') + css_source('redesign_game.css') + css_source('redesign_more.css') + '</style></head>')
    # a página: a barra de cima e a primeira visita
    once('<div id="topr">', '<div id="topr">' + TOP)
    once('<header id="hud">', '<div id="nxuih" data-noi18n></div><header id="hud">')
    # liga tudo, e abre sem o START
    once('nxApBoot(),', 'nxApBoot(),nxUiBoot(),')
    once('function Y(){if(bt)return;', 'function Y(){if(NXUI.on)return void nxUiOpen();if(bt)return;')
    once('nxApSync()}const ct={size:', 'nxApSync(),nxUiHead()}const ct={size:')
    # TOP WALLETS: a carteira escolhida ao lado, a lista nova embaixo, o toque na bolha escolhe
    once('const radar = nxV3RadarList(100).length;',
         'if (NXUI.on && ut.view === "wallets") return nxUiSide();\nif (NXUI.on && ut.view === "tokens") return nxUiTSide();\n  const radar = nxV3RadarList(100).length;')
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
    if features.on('trade'):
        once('<em>${b.app?"APP · COPIES THE CA":"TELEGRAM · COPIES THE CA"}</em>', '<em>${b.app?"APP · COPIES THE CA":"TELEGRAM · COPIES THE CA"}${nxUiPartner(b)}</em>')
        once('DYOR, not financial advice.</p>`;p.innerHTML=h;', 'DYOR, not financial advice.</p>`+nxUiPartnerNote();p.innerHTML=h;')
    # o scan: o que cada palavra do resultado quer dizer
    if features.on('scan_real'):
        once('(r.phase2 ? phase2Box(j, r) : mapBtn(j, r));', '(r.phase2 ? phase2Box(j, r) : mapBtn(j, r));\n    out += self.nxUiWords ? nxUiWords(j.kind) : "";')
    # ---- etapa 2: a página de um token (a resposta primeiro)
    once('function W(){', 'function W(){nxUiTokPre();')
    # as linhas do filtro saem também como lista, para a página pôr em grupos
    once('const row = (ok, en, pt, extra = "", soft = 0) => `<li class="${ok ?',
         'const row = (ok, en, pt, extra = "", soft = 0) => (nxV3Checks.rows && nxV3Checks.rows.push({ok: !!ok, en, pt}), "") + `<li class="${ok ?')
    once('const t = se[ut.id], rank = nxV3Rank(t);', 'const t = se[ut.id], rank = nxV3Rank(t);\nif (NXUI.on) return nxUiTokSide(t);')
    # o topo, as três linhas e os quadros seguem cada leitura da página
    once('nxThHead(); nxTyLoad(se[ut.id]);', 'nxThHead(); nxTyLoad(se[ut.id]); nxUiTok();')
    once('L.wait = 0; nxThOn() && nxThDraw(); });', 'L.wait = 0; nxThOn() && nxThDraw(); ut.view === "token" && nxUiTok(); });')
    once('nxThOn() ? nxThDraw() : ut.view === "token" && nxPxSync();\n', 'nxThOn() ? (nxThDraw(), nxUiTok()) : ut.view === "token" && nxPxSync();\n')
    # as abas: RESUMO (o valor desde o lançamento) primeiro, CARTEIRAS (o mapa) depois
    tabs = ('`<button type="button" data-px="0" aria-pressed="${!on}">${nxV3T("MAP", "MAPA")}</button>'
            '<button type="button" data-px="1" aria-pressed="${!!on}">${nxV3T("PRICE", "PREÇO")}</button>`;')
    once('const h = ' + tabs, 'const h = NXUI.on ? nxUiTabs(on) : ' + tabs)
    # ---- etapa 2: a ficha de uma carteira (uma frase primeiro, o lucro e os tokens à vista)
    once('if (typeof nxWcSide === "function") return nxWcSide(w);', 'if (NXUI.on) return nxUiWalSide(w);\nif (typeof nxWcSide === "function") return nxWcSide(w);')
    once('sections.innerHTML = (typeof nxWcSection === "function" ? nxWcSection(w) : "") + it(nxV3T("TRADES · LAST 30 DAYS"',
         'sections.innerHTML = (typeof nxWcSection === "function" ? NXUI.on ? (nxUiWal(), "") : nxWcSection(w) : "") + it(nxV3T("TRADES · LAST 30 DAYS"')
    once('if (w) { const h = nxWcVault(w); if (el.innerHTML !== h) el.innerHTML = h; }', 'if (w) { const h = nxWcVault(w); if (el.innerHTML !== h) el.innerHTML = h; }\nnxUiWal();')
    # ---- etapa 2: a carteira do dev (uma frase primeiro; a lista longa a um toque; como é um ruim), o menu de compra (antes de ir) e o
    # premium (grátis e premium lado a lado). Cada um só existe com a chave da tela dele.
    if features.on('mapa_dev'):
        once('el.querySelector(".nxdv-body").innerHTML = `<div class="nxdv-lead">${nxDvMRow()}', 'el.querySelector(".nxdv-body").innerHTML = `${nxUiDevSay(m)}<div class="nxdv-lead">${nxDvMRow()}')
        once('<ol class="nxdv-tl">${more}${rows}</ol>`;', '<ol class="nxdv-tl">${more}${rows}</ol>${nxUiDevMore(ev.length)}`;')
        once('</div>${nxDvTimeline(m, g)}', '</div>${nxDvTimeline(m, g)}${nxUiDevBad(m)}')
        # defeito antigo (existe no main): o mouse numa LINHA do mapa do dev dava erro de página, porque a linha não tem esfera; agora a dica aparece na carteira em que a linha chega
        once('r = g.querySelector(".sph").getBoundingClientRect();',
             'r = (g.querySelector(".sph") || el.querySelector(`.nxdv-map [data-dvn="${CSS.escape(a)}"] .sph`) || g).getBoundingClientRect();')
    if features.on('trade'):
        once('aria-label="Close">✕</button></div><button class="ca" type="button" data-copy', 'aria-label="Close">✕</button></div>${nxUiBefore(t)}<button class="ca" type="button" data-copy')
    if features.on('premium'):
        once("var perks = '<div class=\"nxpr-pk\"><small>'", "var perks = typeof nxUiPrem === \"function\" && nxUiPrem(S.why, C.free) || '<div class=\"nxpr-pk\"><small>'")
        # ---- UMA ANÁLISE GRÁTIS POR DIA com a carteira conectada (02/01/2027, o dono: "Deixe a parte grátis por 1 pesquisa com a pessoa tendo
        # que conectar"). Quem conta é o servidor (api/scan.js, api/_scan_queue.cjs); a página só lembra de quando volta a próxima.
        once('  self.nxPrShow = show;\n', FREE_JS + '  self.nxPrShow = show;\n')
        once('    if (S.ok) return false;\n    gate(why, info, retry);', '    if (S.ok) return false;\n    if (why === "queue" && freeOk()) return false;\n    gate(why, info, retry);')
        once('      setOk(S.st === "ok");\n', '      setOk(S.st === "ok");\n      if (S.st === "low" && S.open && S.retry && S.why === "queue" && freeOk()) { var fr = S.retry; S.retry = null; close(); setTimeout(fr, 80); }\n')
        once('  self.nxPrDenied = function (why, retry) {\n', '  self.nxPrDenied = function (why, retry, r) {\n    if (r && r.free && r.free.next && freeOn()) { freeSet(r.free.next); return show(why, null, retry); }\n')
        once("main.innerHTML = head + (S.ok ? status : need + perks + status) + '<div class=\"nxpr-acts\">'", "main.innerHTML = head + (S.ok ? status : need + freeBox() + perks + status) + '<div class=\"nxpr-acts\">'")
        if features.on('scan_real'):
            once('holder: self.nxPrHolder ? nxPrHolder() : null }) });', 'holder: self.nxPrHolder ? nxPrHolder() : null }) }).then(function (r) { self.nxPrFreeSeen && nxPrFreeSeen(r); return r; });')
            once('nxPrDenied("queue", again)', 'nxPrDenied("queue", again, r)', count=2)
            once('{ msg.textContent = premiumMsg; self.nxPrDenied && nxPrDenied("queue", resend); }', '{ self.nxPrDenied && nxPrDenied("queue", resend, r); msg.textContent = self.nxPrWhyQ && nxPrWhyQ() || premiumMsg; }')
            once('      show(T("Colocar na fila do scan é premium:', '      show(self.nxPrWhyQ && nxPrWhyQ() || T("Colocar na fila do scan é premium:')
            once('var premiumMsg = T("Colocar na fila é premium:', 'var premiumMsg = self.nxPrWhyQ && nxPrWhyQ() || T("Colocar na fila é premium:')
    # o lugar aceso no menu (e na barra do celular): um token é de TOP TOKENS e uma carteira é de TOP WALLETS, de onde quer que a pessoa tenha vindo
    once('Q(".mi[data-menu]").forEach(e=>e.classList.toggle("act",e.dataset.menu===ut.list))',
         'Q(".mi[data-menu]").forEach(e=>e.classList.toggle("act",e.dataset.menu===nxUiAt()))', count=2)
    once('const on = b.dataset.ap === (r ? "radio" : ut.list);', 'const on = b.dataset.ap === (r ? "radio" : nxUiAt());')
    # ---- a visita guiada (GUIDE) no desenho novo: as mesmas falas, apontadas para onde cada coisa mora agora; e, quando a fala é sobre o mapa,
    # a página vai para o mapa (lista, lucro da carteira ou preço do token) e volta ao que a pessoa tinha escolhido quando a visita fecha
    if features.on('roadmap_mandy'):
        for k, old in (
            ('talk_btn', 'nxrtQ("#mtopen")'),
            ('score_where', 'ut.view === "wallet" ? nxrtQ("#side .kv").slice(0, 1) : nxrtScoreCol()'),
            ('wallet_tokens', 'nxrtQ("#secs > .sec .frame").slice(0, 1)'),
            ('net_label', 'nxrtQ("#side .note")'),
            ('trade_btn', '{ const a = nxrtQ("#nxgal .nxtrb"); return a.length ? a : nxrtQ("#side .nxbots") }'),
            ('status', '[...nxrtQ(".tbar .demo:not([data-nx-live])"), ...nxrtQ(".tbar .live").filter(e => !/\\bLIVE\\b|AO VIVO/i.test(e.textContent))]'),
        ):
            n = html.count('\n  ' + k + ': {')
            if n != 1:
                raise SystemExit(f'redesign: alvo da visita guiada inválido ({n}x): {k}')
            i = html.index('\n  ' + k + ': {')
            j = html.find('sel: () => ' + old, i)
            if j < 0 or j - i > 90:
                raise SystemExit(f'redesign: alvo da visita guiada fora do lugar: {k}')
            html = html[:j] + 'sel: () => nxUiTourSel("' + k + '", () => ' + old + ')' + html[j + len('sel: () => ' + old):]
        once('const b = document.querySelector("#nxgal .nxtrb[data-tr]") || document.querySelector("button.nxtrp[data-tr]");',
             'const b = NXUI.on && nxrtQ("#nxuitr .nx-v3-shop[data-tr], #nxuita .nx-v3-shop[data-tr]")[0] || document.querySelector("#nxgal .nxtrb[data-tr]") || document.querySelector("button.nxtrp[data-tr]");')
        once('if (A.run) { try { A.run() } catch (e) {} }', 'nxUiTourPre(a);\n  if (A.run) { try { A.run() } catch (e) {} }')
        once('NXRT.mode = ""; self.nxRtCon = false; nxrtBlock(0); nxrtSave();', 'NXRT.mode = ""; self.nxRtCon = false; nxrtBlock(0); nxrtSave(); nxUiTourEnd();')
    # ---- etapa 3: o mapa de bolhas primeiro, abrindo em dois tempos (toque = abre de leve; ABRIR = revela o resto)
    # o token que entra na lista com a página aberta também passa pelo toque em dois tempos
    once('g.addEventListener("click", () => { F(null); P("t", t.id); });', 'g.addEventListener("click", () => { F(null); nxUiTap(t.id) || P("t", t.id); });')
    # o destaque do mapa fica na bolha aberta de leve
    once('function nxCvHl(id) {', 'function nxCvHl(id) {\nid = nxUiPkHl(id);')
    once('S.hid = id; S.hl = new Set([id]); S.hlE = new Set();', 'S.hid = id; S.hl = new Set(nxUiPkBoth(id)); S.hlE = new Set();')
    # logo depois do toque o mapa anda por baixo do mouse parado: nenhuma outra bolha acende nem mostra a dica até o mouse se mexer
    once('e.addEventListener("mouseenter",e=>{C(t),F(t,e),i("tick")})', 'e.addEventListener("mouseenter",e=>{nxUiQuiet()||(C(t),F(t,e),i("tick"))})')
    once('g.addEventListener("mouseenter", ev => { C(t.id); F(t.id, ev); i("tick"); });', 'g.addEventListener("mouseenter", ev => { nxUiQuiet() || (C(t.id), F(t.id, ev), i("tick")); });')
    # o que sai da bolha aberta é pintado por cima das bolhas
    a = 'nxWbNames(c, k, ox, oy, hl, still, qf) && (busy = 1);\nif (Qe.length) {'
    if a not in html:
        a = 'c.globalAlpha = 1;\nif (Qe.length) {'
    once(a, 'nxUiPkDraw(c, t, k, ox, oy, d) && (busy = 1);\n' + a)
    # as vizinhas abrem espaço para ela (a física do mapa), e o espaço fica aberto enquanto ela estiver aberta
    if features.on('fisica_bolhas'):
        once('ra=a.r*a.ts*(a===hv?1.25:1)', 'ra=a.r*a.ts*nxUiPkK(a,hv)')
        once('m=ra+b.r*b.ts*(b===hv?1.25:1)+G', 'm=ra+b.r*b.ts*nxUiPkK(b,hv)+G')
        once('fa=a===dg||a===hv||a===c?0:1', 'fa=a===dg||a===hv||a===c||a===NXPH.pk?0:1')
        once('fb=b===dg||b===hv||b===c?0:1', 'fb=b===dg||b===hv||b===c||b===NXPH.pk?0:1')
        once('if(!hv)for(const e of L)e.px=e.py=e.vx=e.vy=0;NXPH.on=0', 'if(!hv&&!NXPH.pk)for(const e of L)e.px=e.py=e.vx=e.vy=0;NXPH.on=0')
    # com uma bolha aberta de leve, o resto do mapa recua mais; e nenhum nome do mapa fica embaixo da chave MAPA | LUCRO da ficha
    once('const dimN = 1 - (1 - (ov ? NXCVR.dimO : NXCVR.dim)) * S.fo', 'const dimN = 1 - (1 - (ov ? nxUiPk() ? .34 : NXCVR.dimO : NXCVR.dim)) * S.fo')
    # o nome da bolha aberta de leve vai para baixo dela (o que sai dela se abre por cima e pelos lados)
    once('const s = nm && !cl.hide ? cl.s : "t", inn = s === "c"', 'const s = nxUiPkAt(n, nm && !cl.hide ? cl.s : "t"), inn = s === "c"')
    once('X("#nxnav .pad"), X("#nxhint.on")]', 'X("#nxnav .pad"), X("#nxhint.on"), nxUiOver()]')
    # os filtros dos tokens valem também no mapa (agora ele é o primeiro); o número da bolha continua sendo o lugar de verdade na lista
    once('return nxV3Map.list = top.concat(acc, obs);', 'return nxV3Map.list = nxUiTMap(top.concat(acc, obs));')
    once('nxV3RadarList(100).length : N.filter(e => !e.d.off).length, all = v === "tokens"', 'nxUiTTop(N, nxV3RadarList(100).length) : N.filter(e => !e.d.off).length, all = v === "tokens"')
    once('e.pk = i < 10 && i < top ? i + 1 : 0;', 'e.pk = nxUiTPk(e, i, top);')
    # ---- etapa 3: o som em três chaves (efeitos ligados de fábrica; música e voz da Mandy desligadas até a pessoa ligar) e FASE 1 no lugar de BETA
    once('function i(e){if(we.ctx&&we.on)try{', 'function i(e){if(we.ctx&&we.on&&nxUiSfx())try{')
    once('if("m"===e.key||"M"===e.key)return n(),o(!we.on),void(we.on&&i("metal"));', 'if("m"===e.key||"M"===e.key)return NXUI.on?void nxUiMute():(n(),o(!we.on),void(we.on&&i("metal")));')
    once('function y(e,t){Oe.voice=e&&!0;', 'function y(e,t){Oe.voice=e&&!0;nxUiVozSeen();')
    # (o texto do rodapé é o da chave `intro_beta`; sem ela, o de antes)
    for foot in ('<span>NEXORA · BETA 1.1</span>', '<span>NEXORA v0.5 · CINEMATIC BUILD</span>'):
        if foot in html:
            once(foot, foot.replace('<span>', '<span id="nxuiph" data-noi18n>'))
            break
    # as setas do teclado não escolhem mais o menu (o dono, 02/01/2027: "Tire isso de selecionar menu com teclas"): no desenho novo elas fazem o que fazem
    # em qualquer página (rolar). Tab e Enter continuam, como em todo site; com ?ui=old vale o de antes
    once('if("ArrowDown"===e.key||"ArrowUp"===e.key){e.preventDefault();const t=Q("[data-nav]")',
         'if(("ArrowDown"===e.key||"ArrowUp"===e.key)&&!nxUiKeysOff()){e.preventDefault();const t=Q("[data-nav]")')
    # o código novo entra por último: os remendos de cima não podem casar com ele
    at = 'function R(){const e=ut.view,t=ut.id,n=500,a=280;'
    once(at, cfg + js_source('redesign.js') + '\n' + js_source('redesign_pages.js') + '\n' + js_source('redesign_game.js') + '\n' + js_source('redesign_more.js') + '\n' + at)
    return html
