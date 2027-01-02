"""O novo visual do mapa de bolhas (26/12/2026, ideias 1 e 3 escolhidas pelo dono), em cima do canvas (map_canvas.py).

Chave `logos_tokens`: o logo de cada token dentro da bolha; no TOP TOKENS os dez primeiros maiores, com aro dourado e o número.
Chave `mapa_podio`: no TOP WALLETS as melhores notas no meio, as dez primeiras numeradas, todas à vista ao abrir, e a bolha que pulsa
quando a carteira compra. As duas precisam da `mapa_canvas`; cada uma desligada devolve a vista dela ao que era.
"""
import features
from token_logo import js_source

MARK = '/*nx-lk*/'


def apply(html: str, logos: bool, podium: bool) -> str:
    if MARK in html:
        return html

    def once(old, new):
        nonlocal html
        n = html.count(old)
        if n != 1:
            raise SystemExit(f'map_look: ponto de inserção inválido ({n}x): {old[:90]}')
        html = html.replace(old, new)

    js = js_source('map_look.js').replace('/*lg*/0', str(int(logos))).replace('/*pd*/0', str(int(podium)))
    at = 'function R(){const e=ut.view,t=ut.id,n=500,a=280;'
    once(at, js + '\n' + at)

    # O LUGAR DAS BOLHAS: nas visões gerais quem arruma é o nxLkPlace, em pixels do quadro
    once('if (!S.on || typeof je === "undefined") return nxRelax0();', 'if (!S.on || typeof je === "undefined") return nxRelax0();\nif (nxLkOn(ut.view)) return nxLkPlace();\nfor (const k in je) { const e = je[k]; e.pk = 0; e.nm = 0; e.fm = 1; e.fa = 1; e.far = 0; }\nif (nxLkGal()) return;')
    once('if (ch) { NXfw = gr.w; S.lbQ = 1; S.lbV++; nxCvNavSize(); }', 'if (ch) { NXfw = gr.w; S.lbQ = 1; S.lbV++; nxCvNavSize(); }\nif (ch || !NXLK.n0) nxLkFit();')
    once('S.ui = out; S.uiT = t;', 'S.ui = out; S.uiT = t; nxLkBar();')
    # todas à vista ao abrir
    once('function nxIV(v){', 'function nxIV(v){if(nxLkOn(v))return[0,0,1000,560];')
    if 'nxGo(NXWI.f ? nxWiView() : nxIV("wallets"), 420);' in html:
        once('nxGo(NXWI.f ? nxWiView() : nxIV("wallets"), 420);', 'nxGo(NXWI.f && !nxLkOn("wallets") ? nxWiView() : nxIV("wallets"), 420);')
    # o arrasto alcança o que passa da área de 1000 × 560 num quadro de outro formato
    once('return[Math.min(Math.max(v[0],-80),1080-w),Math.min(Math.max(v[1],-50),610-h),w,h]}',
         'const ox=nxLkOver(0),oy=nxLkOver(1);return[Math.min(Math.max(v[0],-80-ox),1080+ox-w),Math.min(Math.max(v[1],-50-oy),610+oy-h),w,h]}')

    # A ESFERA: o logo por cima dela (aparece aos poucos quando chega) e o halo da cor do logo
    once('const ga = (isC && !w && o.st === NXCVK.tok ? .55 : o.ga) * al;',
         'const lg = nxLkPic(n), la0 = lg ? 1 : 0; n.la == null && (n.la = la0);\n'
         'if (n.la !== la0) { n.la += (la0 - n.la) * qf; Math.abs(la0 - n.la) > .02 ? busy = 1 : n.la = la0; }\n'
         'const ga = (isC && !w && o.st === NXCVK.tok ? .55 : lg && o.st === NXCVK.tok ? (n.pk ? .75 : .34) : w && n.pk ? .85 : o.ga) * al;')
    once('c.drawImage(nxCvGlow(o.gf), x - g2, y - g2, 2 * g2, 2 * g2); }', 'c.drawImage(lg && lg.col && o.st === NXCVK.tok ? nxLkGlow(lg.col) : nxCvGlow(o.gf), x - g2, y - g2, 2 * g2, 2 * g2); }')
    once('c.globalAlpha = al * (1 - .87 * n.lf); c.drawImage(sp.cv, x - sz, y - sz, 2 * sz, 2 * sz);',
         'const fa = ov && n.fa < 1 && !isHl ? n.fa : 1;\n'
         'c.globalAlpha = al * fa * (1 - .87 * n.lf); (!lg || n.la < 1) && c.drawImage(sp.cv, x - sz, y - sz, 2 * sz, 2 * sz);\n'
         'if (lg) { const s2 = nxLkSpr(lg, Rd * d), z2 = Rd * s2.f; c.globalAlpha = al * n.la; c.drawImage(s2.cv, x - z2, y - z2, 2 * z2, 2 * z2); }')
    once('c.lineWidth = Math.max(1, .045 * b); c.strokeStyle = "rgba(214,224,255,.22)"; c.beginPath(); c.arc(m, m, b, 0, 6.2832); c.stroke();',
         'nxLkRim(c, m, b, id); c.lineWidth = Math.max(1, .045 * b); c.strokeStyle = "rgba(214,224,255,.22)"; c.beginPath(); c.arc(m, m, b, 0, 6.2832); c.stroke();')
    # o aro do token: dourado e mais grosso nos dez primeiros, discreto nos outros; a cor de estado (aceito, em observação, rejeitado) continua
    once('c.lineWidth = Math.max(.7, st.rw * sk); c.strokeStyle = isHl ? st.ringH : st.ring;',
         'const lk = NXLK.lg && ov, pl = lk && st === NXCVK.tok;\n'
         'c.lineWidth = lk ? Math.max(1, Rd * (n.pk ? .062 : .075)) : Math.min(NXLK.gx ? 2.2 : 99, Math.max(.7, st.rw * sk)); c.strokeStyle = isHl ? st.ringH : pl ? n.pk ? "rgba(255,214,166,.95)" : "rgba(190,206,255,.42)" : st.ring;')
    once('st.dash && c.setLineDash([st.dash[0] * sk, st.dash[1] * sk]);', 'st.dash && c.setLineDash(lk ? [5, 4] : [st.dash[0] * sk, st.dash[1] * sk]);')
    once('if (rn > 3.5) {', 'if (rn > 3.5 && !lk) {')
    once('c.lineWidth = Math.max(.6, (gold ? 1.5 : 1.3) * sk);', 'c.lineWidth = Math.min(NXLK.gx ? 1.6 : 99, Math.max(.6, (gold ? 1.5 : 1.3) * sk));')
    once('c.lineWidth = Math.max(.5, .8 * sk); c.strokeStyle = st.out;', 'c.lineWidth = Math.min(NXLK.gx ? 1 : 99, Math.max(.5, .8 * sk)); c.strokeStyle = st.out;')
    # as palavras dentro da esfera: com o logo, o nome do centro fica embaixo dele
    once('let tg = !ov && (isC || n.id === hid || det) ? 1 : 0;', 'let tg = !ov && (isC || n.id === hid || det) ? 1 : 0;\nif (NXLK.gx) tg = 0;')
    once('nxCvSay(c, o.t1, 1, 500, p1, .04, o.st.tx, hc, .16 * p1, x, y, .5, ta, rest);',
         'lg ? nxCvSay(c, o.t1, 1, 500, 19 * k, .06, o.st === NXCVK.tok ? "#fff" : o.st.tx, "rgba(3,5,16,.88)", 3.4 * k, x, y + Rd + 17 * k, .5, ta, rest) : nxCvSay(c, o.t1, 1, 500, p1, .04, o.st.tx, hc, .16 * p1, x, y, .5, ta, rest);')
    once('if (w && o.wi) {', 'nxLkOver10(c, n, x, y, Rd, al, v, k, still && Math.abs(n.ts - n.s) < .004 * n.ts, lg);\nif (w && o.wi) {')
    once('const tb = v !== "wallets" || S.lbl ? 1 : 0;', 'const tb = v !== "wallets" || S.lbl || n.nm ? 1 : 0;')

    # uma carteira ou um token aberto: o anel do tamanho do quadro e os nomes embaixo das bolhas
    once('const R = v === "token" ? [335, 192] : [300, 195];', 'const R = NXLK.gx && NXLK.gr || (v === "token" ? [335, 192, 500, 280] : [300, 195, 500, 280]);')
    once('for (const m of [1, .62]) {', 'for (const m of [1, R[4] || .62]) {')
    once('c.ellipse(ox + 500 * k, oy + 280 * k, R[0] * m * k, R[1] * m * k, 0, 0, 6.2832);', 'c.ellipse(ox + R[2] * k, oy + R[3] * k, R[0] * m * k, R[1] * m * k, 0, 0, 6.2832);')
    once('if (al < .03 || n.dx == null) continue;\nif (e.t1 == null) {', 'if (al < .03 || n.dx == null) continue;\nif (NXLK.gx) { nxLkTag(c, e, k, ox, oy, al, !!(hl && hl.has(n.id)), still, qf) && (busy = 1); continue; }\nif (e.t1 == null) {')

    # OS NOMES: os dez primeiros sempre (maiores); a segunda linha deles é a nota, em dourado (o número já está na bolha)
    once('L = v === "wallets" ? ee : te.slice(0, 100), C = [];', 'L = nxLkOn(v) ? NXLK.order.map(n => n.d) : v === "wallets" ? ee : te.slice(0, 100), C = [];')
    once('cl.t1 = o.t1; cl.t2 = kind === "w" ? o.t2 : ""; cl.gen = -1;',
         'cl.t1 = o.t1; cl.t2 = kind === "w" ? o.t2 : ""; cl.gen = -1; cl.f = f * (n.fm || 1);\nif (n.pk && kind === "w") cl.t2 = n.d.s.toFixed(1);')
    once('cl.w1 = nxCvMeas(cl.t1, 1, 500, .05) * f; cl.w2 = cl.t2 ? nxCvMeas(cl.t2, 2, 400, .08) * f2 : 0;', 'cl.w1 = nxCvMeas(cl.t1, 1, 500, .05) * cl.f; cl.w2 = cl.t2 ? nxCvMeas(cl.t2, 2, 400, .08) * .78 * cl.f : 0;')
    once('h = 1.15 * f + (cl.t2 ? 1.3 * f2 : 0), r = c[2];', 'nf = cl.f, h = 1.15 * nf + (cl.t2 ? 1.02 * nf : 0), r = c[2] * (!nxLkOn(v) ? 1 : kind === "t" ? .84 : n.nm ? 1.16 : 1);')
    once('let s = "t", best = 0;\nif (on) {', 'let s = "t", best = 0;\nif (on || n.nm) {')
    once('1.84 * r >= w && 1.5 * r >= h && K.unshift(', 'nxLkOn(v) && (n.nm || kind === "t") || 1.84 * r >= w && 1.5 * r >= h && K.unshift(')
    # (os dez primeiros sempre têm nome; uma carteira em observação nunca: sem lugar livre, o nome dela espera o toque)
    once('cl.hide = on && best > 0 && i2 > 2 ? 1 : 0;', 'cl.hide = (on || n.nm) && best > 0 && (i2 > (nxLkOn(v) ? 9 : 2) || n.d.off) ? 1 : 0;')
    once('best > 0 && i2 > 2 || (put(GN,', 'best > 0 && (i2 > (nxLkOn(v) ? 9 : 2) || n.d.off) || (put(GN,')
    # um nome nunca cobre o número de um dos dez; entre cobrir um nome e encostar numa bolha pequena, encosta na bolha; e nenhum sai por cima ou por baixo do quadro
    once('for (let i2 = 0; i2 < C.length; i2++) {', 'const lkp = nxLkOn(v), at1 = lkp && NXvb[2] > 990, y0 = 280 * P - S.gh / 2 + 2, y1 = 280 * P + S.gh / 2 - 2;\nif (lkp && kind === "t") for (const c of C) if (c[3].pk) { const R = c[2] * .84, b = Math.max(7.6, R * .33) + 1, x = c[0] + R * .74, y = c[1] - R * .74; put(GN, B.length, x - b, y - b, x + b, y + b); B.push([x - b, y - b, x + b, y + b]); }\nfor (let i2 = 0; i2 < C.length; i2++) {')
    # (com um filtro das carteiras ligado todos os nomes são pedidos: como os dos tokens, nenhum fica cortado pelo lado do quadro)
    once('let sc = v === "tokens" && (q[0] < x0 || q[2] > x1) ? 1 : 0;', 'let sc = (v === "tokens" || lkp && nxCvPick()) && (q[0] < x0 || q[2] > x1) ? 1 : 0;\nat1 && (q[1] < y0 || q[3] > y1) && (sc += 2);')
    once('(v === "tokens" ? x0.toFixed(0) + "," + x1.toFixed(0) : "");', '(v === "tokens" || nxCvPick() ? x0.toFixed(0) + "," + x1.toFixed(0) : "");')
    once('q[0] < z[2] && q[2] > z[0] && q[1] < z[3] && q[3] > z[1] && sc++;', 'q[0] < z[2] && q[2] > z[0] && q[1] < z[3] && q[3] > z[1] && (sc += lkp ? 3 : 1);')
    once('cl.p1 = nxCvTxt(cl.t1, 1, 500, +(S.lf * d).toFixed(2),', 'const nf = cl.f || S.lf; cl.p1 = nxCvTxt(cl.t1, 1, 500, +(nf * d).toFixed(2),')
    once('nxCvTxt(cl.t2, 2, 400, +(S.lf2 * d).toFixed(2), .08, inn ? "#dfe6ff"', 'nxCvTxt(cl.t2, 2, 400, +(.78 * nf * d).toFixed(2), .08, n.pk && !tok ? "#ffd6a6" : inn ? "#dfe6ff"')
    once('pop = !S.lbl && (hov === n.id || isHl && hov == null)', 'nm = S.lbl || n.nm, f = cl.f || S.lf, f2 = .78 * f, pop = !nm && (hov === n.id || isHl && hov == null)')
    once(': S.lbl ? (cl.hide && !isHl ? 0 : 1) : pop ? 1 : 0;', ': nm ? (cl.hide && !isHl ? 0 : 1) : pop ? 1 : 0;')
    once('const s = S.lbl && !cl.hide ? cl.s : "t", inn = s === "c", R = n.r * n.s * k * (S.lbl ? 1 : NXCVR.hl)', 'const s = nm && !cl.hide ? cl.s : "t", inn = s === "c", R = n.r * n.s * k * (nm ? 1 : NXCVR.hl) * (n.k === "t" && NXLK.lg ? .84 : n.nm ? 1.16 : 1)')
    once('const f = S.lf, f2 = S.lf2, gp = 3, kind = v === "wallets" ? "w" : "t", hov = S.hov;', 'const gp = 3, kind = v === "wallets" ? "w" : "t", hov = S.hov;')
    # por último, a compra que está pulsando
    once('S.vis = vis;\n', 'if (NXLK.pl && nxLkBeat(c, t)) busy = 1;\nS.vis = vis;\n')
    if podium:
        once('typeof nxWiSync === "function" && nxWiSync();\n', 'typeof nxWiSync === "function" && nxWiSync();\nnxLkLive();\n')
    # A LEGENDA
    once('["size","SIZE = LINKED WALLETS"]', '["size",nxLkOn("tokens")?"NUMBER = PLACE ON THE RADAR":"SIZE = LINKED WALLETS"]')
    once('["glow","GOLD RING = TOKEN"]', '["glow",nxLkOn("tokens")?"GOLD RING = TOP 10":"GOLD RING = TOKEN"]')
    once('["size","SIZE = NEXORA SCORE"]', '["size",nxLkOn("wallets")?"NUMBER = BEST SCORES":"SIZE = NEXORA SCORE"]')
    return html
