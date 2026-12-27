"""O mapa de bolhas da página pintado num canvas (26/12/2026).

Pedido do dono: "Otimização do mapa de bolhas, eles tem que ter um esquema de só ser renderizado quando são vistos pois estão
travando muito, ou então renderizar uma vez ao abrir o site e ficarem pré renderizados, aprimore isso e deixe tudo mais fluido
e bonito, com regras de design".

O mapa era um SVG de ~3.100 elementos que o navegador recalculava e repintava inteiro a cada movimento. Agora quem pinta é um
canvas (scripts/map_canvas.js): cada esfera e cada nome são desenhados uma vez e reaproveitados, só o que está à vista é
copiado em cada quadro e nada é desenhado com o mapa fora da tela. O SVG continua na página, invisível, recebendo o mouse e o
toque: cliques, zoom, arrasto, teclado e os destaques do Roadmap são os mesmos de antes.

Chave `mapa_canvas` (precisa da `bolhas_novas`). Desligada, a página sai idêntica à de antes.
"""
import os

import features

HERE = os.path.dirname(os.path.abspath(__file__))
MARK = '/*nx-cv*/'


def js_source() -> str:
    """lê o map_canvas.js e tira os comentários de linha inteira e a indentação (o código continua legível no .js)"""
    out = []
    for ln in open(os.path.join(HERE, 'map_canvas.js'), encoding='utf-8').read().splitlines():
        s = ln.strip()
        if not s or s.startswith('//'):
            continue
        out.append(s)
    js = '\n'.join(out)
    if '</script' in js.lower():
        raise SystemExit('map_canvas: o JS não pode conter </script>')
    return js


def css_source() -> str:
    css = open(os.path.join(HERE, 'map_canvas.css'), encoding='utf-8').read()
    return ' '.join(ln.strip() for ln in css.splitlines() if ln.strip())


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new):
        nonlocal html
        n = html.count(old)
        if n != 1:
            raise SystemExit(f'map_canvas: ponto de inserção inválido ({n}x): {old[:80]}')
        html = html.replace(old, new)

    def any_of(*pairs):
        nonlocal html
        html = features.once_any(html, list(pairs), 'map_canvas')

    once('</head>', '<style id="nxcv-css">' + css_source() + '</style></head>')
    # (R dá o lugar novo de cada bolha: uma vista que abre, um token que entra ou sai. O laço do mapa, que pode estar à espera
    # da próxima batida lenta, roda já no próximo quadro: nxCvWake)
    once('function R(){const e=ut.view,t=ut.id,n=500,a=280;', js_source() + '\nfunction R(){const e=ut.view,t=ut.id,n=500,a=280;NXCV.on&&nxCvWake(300);')
    # RITMO NO CELULAR. O perf.py troca o requestAnimationFrame do celular por um portão de ~30 quadros por segundo (01/12, do
    # tempo em que cada quadro do mapa era caro). O canvas pede os quadros dele direto à tela (self.nxRaf0), e o portão passa
    # a devolver ao navegador os pedidos que não são dele (números próprios, a partir de 2 bilhões: um cancelamento nunca
    # acerta o pedido errado).
    once('const raf=window.requestAnimationFrame.bind(window);let q=new Map,',
         'const raf=self.nxRaf0=window.requestAnimationFrame.bind(window),caf=window.cancelAnimationFrame.bind(window);let q=new Map,')
    once('window.requestAnimationFrame=cb=>{const i=++id;q.set(i,cb);', 'window.requestAnimationFrame=cb=>{const i=2e9+ ++id;q.set(i,cb);')
    once('window.cancelAnimationFrame=i=>{q.delete(i)}', 'window.cancelAnimationFrame=i=>{q.delete(i)||caf(i)}')
    # começa quando as bolhas já existem, logo antes do laço do mapa
    once('et=Object.values(je),requestAnimationFrame(function e(t){', 'et=Object.values(je),nxCvInit(),requestAnimationFrame(function e(t){')

    # O LAÇO DO MAPA: com o canvas ligado, o SVG só recebe o que o mouse precisa (o lugar de cada bolha quando ela anda de
    # verdade); o que era só para os olhos não é mais escrito nele (opacidade, anel girando, linhas, rótulos das linhas)
    once('e.g.setAttribute("transform",`translate(${e.rx.toFixed(1)},${e.ry.toFixed(1)}) scale(${e.s.toFixed(3)})`);',
         'if(NXCV.on){nxCvNode(e);continue}'
         'e.g.setAttribute("transform",`translate(${e.rx.toFixed(1)},${e.ry.toFixed(1)}) scale(${e.s.toFixed(3)})`);')
    once('if(e.hid&&(e.g.style.display="",e.hid=0),!i)continue;const n=je[e.e.w]',
         'if(e.hid&&(e.g.style.display="",e.hid=0),!i||NXCV.on)continue;const n=je[e.e.w]')
    once('Qe.forEach(e=>{if(e.o+=(1-e.o)*a*.7,o=Math.max(o,40*(1-e.o)),!i)return;',
         'Qe.forEach(e=>{if(e.o+=(1-e.o)*a*.7,o=Math.max(o,40*(1-e.o)),!i||NXCV.on)return;')
    # no fim de cada quadro do laço, o canvas pede o dele (antes do `tt=`: o perf_pc.py remenda o trecho que vem depois)
    any_of(('tt=o<.3&&!nt&&!NXPH.on,', 'nxCvFrame(t,i,o<.3&&!nt&&!NXPH.on),tt=o<.3&&!nt&&!NXPH.on,'),
           ('tt=o<.3&&!nt,', 'nxCvFrame(t,i,o<.3&&!nt),tt=o<.3&&!nt,'))

    # BARRA DE BOTÕES do mapa (nxCtl a refaz a cada vista): nas telas estreitas, com uma carteira ou um token aberto, ela ganha
    # uma faixa própria embaixo do desenho (nxCvStrip), em vez de ficar por cima do anel de baixo
    once('c.innerHTML=h;c.classList.add("on")}', 'c.innerHTML=h;c.classList.add("on");NXCV.on&&nxCvSize()}')

    # ZOOM E ARRASTO: o canvas pinta no próximo quadro. O SVG continua recebendo o zoom a cada passo (ele não é mais pintado,
    # então isso custa pouco, e o mouse sempre acerta o que está desenhado)
    once('g.setAttribute("viewBox",NXvb.map(v=>+v.toFixed(1)).join(" "));',
         'NXCV.on&&nxCvVB();g.setAttribute("viewBox",NXvb.map(v=>+v.toFixed(1)).join(" "));')
    # a roda do mouse desliza até o zoom novo, em vez de pular (só existe com a física das bolhas, que criou o nxWheel)
    if 'nxZoom(Math.exp(Math.max(-90,Math.min(90,e.deltaY*k))*.0035),e.clientX,e.clientY);return 1}' in html:
        once('nxZoom(Math.exp(Math.max(-90,Math.min(90,e.deltaY*k))*.0035),e.clientX,e.clientY);return 1}',
             '(NXCV.on?nxCvWheel:nxZoom)(Math.exp(Math.max(-90,Math.min(90,e.deltaY*k))*.0035),e.clientX,e.clientY);return 1}')
    # o número do zoom ("2.3×") só é escrito quando muda (antes, a cada passo)
    once('zl&&(zl.textContent=(1e3/NXvb[2]).toFixed(1)+"×");',
         'if(zl){const s=(1e3/NXvb[2]).toFixed(1)+"×";zl.textContent!==s&&(zl.textContent=s)}')

    # NOMES E DESTAQUE: quem arruma e desenha os nomes, o nome sob o mouse e o destaque é o canvas
    once('function nxLbZ(g){', 'function nxLbZ(g){if(NXCV.on)return nxCvZoom();')
    once('function nxLbPlace(){', 'function nxLbPlace(){if(NXCV.on)return nxCvLb();')
    once('function nxHov(id){', 'function nxHov(id){if(NXCV.on)return nxCvHov(id);')
    any_of(('function C(e){nxHov(e);nxPhyHov(e);const t=X("#g");', 'function C(e){nxHov(e);nxPhyHov(e);if(NXCV.on)return nxCvHl(e);const t=X("#g");'),
           ('function C(e){nxHov(e);const t=X("#g");', 'function C(e){nxHov(e);if(NXCV.on)return nxCvHl(e);const t=X("#g");'))

    # AS BOLHAS DO SVG não são mais pintadas: continuam sentindo o mouse pela folha de estilo (map_canvas.css). A que sai
    # da vista é tirada do desenho na hora (display none, nxCvShow) em vez de ter o pointer-events desligado: essa propriedade
    # é herdada, e cada troca de vista fazia o navegador recalcular o estilo de cada bolha e de tudo dentro dela (~1.400
    # elementos). O laço do site devolve a bolha ao desenho quando ela começa a aparecer, e não mais enquanto ela some.
    once('e.g.style.pointerEvents=e.to>0?"auto":"none"', 'NXCV.on?nxCvShow(e):e.g.style.pointerEvents=e.to>0?"auto":"none"')
    once('e.o<.02){e.hid||(e.g.style.display="none",e.hid=1);continue}if(e.hid&&(e.g.style.display="",e.hid=0),',
         'e.o<.02){e.hid||(e.g.style.display="none",e.hid=1);continue}if(e.hid&&!(NXCV.on&&!(e.to>0))&&(e.g.style.display="",e.hid=0,e.wx=null),')
    # o mapa fora da tela: a classe que pausava as animações do SVG (#g.paused *) fazia o navegador recalcular o desenho
    # inteiro cada vez que o mapa entrava ou saía da tela na rolagem; com o canvas nada se anima no SVG
    once('X("#g").classList.toggle("paused",!Je)', '(NXCV.on||X("#g").classList.toggle("paused",!Je))')
    # o zoom de abertura de cada vista usa a largura que o canvas já mediu (perguntar ao navegador no meio de um clique
    # obrigava a refazer o layout da página ali mesmo)
    once('const g=X("#g"),w0=g&&(g.clientWidth||g.getBoundingClientRect().width);w0&&(NXfw=w0);',
         'const g=X("#g"),w0=NXCV.on&&NXCV.gw?NXCV.gw:g&&(g.clientWidth||g.getBoundingClientRect().width);w0&&(NXfw=w0);')
    # o espaçamento das bolhas é guardado por arrumação (nxRelax do canvas chama o do site, nxRelax0, só quando precisa)
    if 'function nxRelax(){if(typeof je==="undefined")return;' in html:
        once('function nxRelax(){if(typeof je==="undefined")return;', 'function nxRelax0(){if(typeof je==="undefined")return;')
    else:
        once('\nfunction nxRelax() {\nconst S = NXCV;', '\nfunction nxRelaxCv() {\nconst S = NXCV;')
    # o mapinha do canto: o quadro do que está à vista e os pontos vão para um canvas pequeno (nada no SVG dele a cada passo)
    once('const r=n.querySelector(".vr");r.setAttribute("x",NXvb[0].toFixed(1));',
         'if(NXCV.on)return void nxCvNav(n);const r=n.querySelector(".vr");r.setAttribute("x",NXvb[0].toFixed(1));')
    # o cartão que segue o mouse anda por `translate` (camada própria): não refaz layout nem pintura a cada movimento
    once('t.style.left=n+"px",t.style.top=a+"px"}', 'NXCV.on?nxCvTip(t,n,a):(t.style.left=n+"px",t.style.top=a+"px")}')
    # arrastar uma bolha (física): a posição do mouse sai do zoom de agora, sem pedir a matriz do SVG (que força um layout)
    if 'const pt=e=>{const m=g.getScreenCTM();' in html:
        once('const pt=e=>{const m=g.getScreenCTM();', 'const pt=e=>{if(NXCV.on)return nxCvPt(e.clientX,e.clientY);const m=g.getScreenCTM();')

    # O SELO DE ESTILO de cada carteira (wallet_inside.js, aplicado antes deste): quem o desenha é o canvas (nxCvMark); no SVG,
    # que não é mais pintado, ele nem é criado
    if 'function nxWiPaint() {' in html:
        once('n.wi = k;\n    n.g.querySelectorAll(".nx-wi-b")',
             'n.wi = k;\n    if (NXCV.on) { n.cv = null; NXCV.dirty = 1; nxCvKick(); continue; }\n    n.g.querySelectorAll(".nx-wi-b")')

    # O MAPA DO TERMINAL DA MANDY (mandy_map.js) segue a mesma regra de ritmo. Parado, o laço dele pedia um quadro a cada
    # atualização da tela (60 por segundo) para desenhar 30: cada pedido é um quadro da página inteira montado de novo.
    # Agora, parado, ele desenha e dorme (~28 quadros por segundo; ~14 no modo leve) e qualquer toque, mouse, roda ou tecla
    # no mapa acorda o laço na hora; em movimento, o ritmo de antes (cheio; metade no modo leve).
    tm = ('if (!((S.lite || !busy && !S.mob) && (S.fr = (S.fr | 0) + 1) % 2)) { nxTMstep(S, S.acc, now); S.acc = 0; nxTMdraw(S, now); }\n'
          'S.raf = requestAnimationFrame(nxTMloop);')
    kick = 'function nxTMkick() { const S = nxTMS; if (S && !S.raf) { S.lt = 0; S.raf = requestAnimationFrame(nxTMloop); } }'
    if tm in html and kick in html:
        once(tm, 'if (!busy) { nxTMstep(S, S.acc, now); S.acc = 0; nxTMdraw(S, now);\n'
                 'S.wk || (S.wk = 1, ["pointermove", "pointerdown", "wheel", "keydown"].forEach(t => S.cv.addEventListener(t, nxTMkick, {capture: true, passive: true})));\n'
                 'clearTimeout(S.tmr); S.tmr = setTimeout(nxTMkick, S.lite ? 62 : 30); return; }\n'
                 'if (!(S.lite && (S.fr = (S.fr | 0) + 1) % 2)) { nxTMstep(S, S.acc, now); S.acc = 0; nxTMdraw(S, now); }\n'
                 'S.raf = (self.nxRaf0 || requestAnimationFrame)(nxTMloop);')
        # (self.nxRaf0: em movimento, o mapa do terminal também segue a tela no celular, e não o portão de ~30 por segundo)
        once(kick, 'function nxTMkick() { const S = nxTMS; if (S && !S.raf) { clearTimeout(S.tmr); S.lt = 0; S.raf = (self.nxRaf0 || requestAnimationFrame)(nxTMloop); } }')
    return html


def apply_late(html: str) -> str:
    """Roda depois do perf_pc (que reescreve o portão do celular e põe o descanso do computador). Enquanto o mapa se mexe
    (self.nxHotT, escrito pelo canvas: uma vista abrindo, bolhas a caminho, a roda, um arrasto solto), o laço do mapa segue a
    taxa da tela também no celular e mesmo com a página em descanso; antes, 30 por segundo no celular e 5 no descanso."""
    if MARK not in html:
        return html
    # já no topo da página: não pede para rolar (a pergunta obrigava a refazer o desenho da página inteira a cada troca de vista; 27/12/2026)
    ht = 'ht=()=>window.scrollTo({top:0,behavior:j?"auto":"smooth"})'
    if html.count(ht) != 1:
        raise SystemExit('map_canvas: ht() mudou')
    html = html.replace(ht, 'ht=()=>{$t<1||window.scrollTo({top:0,behavior:j?"auto":"smooth"})}')
    html = features.once_any(html, [
        # com o computador_leve: o portão já pergunta ao nxWin
        ('go(w?n+w-n%w+1:n+28);return i', 'go(w?n+w-n%w+1:n+(n<(self.nxHotT||0)?1:28));return i'),
        # sem ele: o portão original, de tempo fixo
        ('q.set(i,cb);tm||(tm=setTimeout(()=>{tm=null;raf(flush)},28));return i',
         'q.set(i,cb);tm||(tm=setTimeout(()=>{tm=null;raf(flush)},performance.now()<(self.nxHotT||0)?1:28));return i'),
    ], 'map_canvas (portão do celular)')
    pc = "    if (k === 3) return MS / 2;  // the terminal's background never draws more than 30 times per second\n"
    if pc in html:
        if html.count(pc) != 1:
            raise SystemExit('map_canvas: perf_pc.js mudou (nxWin)')
        html = html.replace(pc, pc + "    if (k === 1 && !cov && performance.now() < (self.nxHotT || 0)) return 0;  // the map is moving: its loop keeps the screen's rate\n")
        now1 = "  const now1 = () => { for (const x of Q.values()) x.at = 0; flush(); self.nxCapNow && nxCapNow(); };\n"
        if html.count(now1) != 1:
            raise SystemExit('map_canvas: perf_pc.js mudou (now1)')
        html = html.replace(now1, now1 + "  self.nxPcNow = now1;\n")
    return html
