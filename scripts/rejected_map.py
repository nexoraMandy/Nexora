"""Os tokens rejeitados no mapa (28/12/2026, pedido do dono: "eu quero que eles apareçam no mapa, mesmo estando rejeitados. Nem que seja outra aba… pelo menos 24 horas"):
a chave NA LISTA | REJEITADOS no mapa dos tokens, o motivo embaixo de cada bolha e, no token aberto, uma carta para cada motivo com o mapa do dev ao lado.
Chave `rejeitados_mapa` (precisa da `tokens_rejeitados`, da `mapa_canvas` e da `logos_tokens`). Roda depois do token_thesis."""
from token_logo import css_source, js_source

MARK = '/*nx-rj*/'


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new):
        nonlocal html
        n = html.count(old)
        if n != 1:
            raise SystemExit(f'rejected_map: ponto de inserção inválido ({n}x): {old[:90]}')
        html = html.replace(old, new)

    once('</head>', '<style id="nxrj-css">' + css_source('rejected_map.css') + '</style></head>')
    at = 'function R(){const e=ut.view,t=ut.id,n=500,a=280;'
    once(at, MARK + '\n' + js_source('rejected_web.js') + '\n' + js_source('rejected_map.js') + '\n' + at)
    # o mapa: quem está nele e quando é redesenhado
    once('function nxV3MapList() {\n', 'function nxV3MapList() {\nif (nxRjOn()) return nxRjList();\n')
    once('function nxV3MapDraw() {\n', 'function nxV3MapDraw() {\nNXRJ.at = 0; if (nxRjSync()) { W(); H(); X("#side").innerHTML = q(); }\n')
    once('.map((t, i) => t.id + (i < n ? "" : t.acc ? "a" : "o")).join();', '.map((t, i) => t.id + (nxRjOn() ? "r" + nxRjSay(t) : i < n ? "" : t.acc ? "a" : "o")).join();')
    # o tamanho e o lugar de cada bolha, com espaço para duas linhas e para a chave no alto
    once('function nxLkPush(A, W, H, cx, cy, gap, tp, bx, by) {\n', 'function nxLkPush(A, W, H, cx, cy, gap, tp, bx, by) {\nconst tl = NXLK.tl;\n')
    once('a.y = Math.min(H - a.r - a.lh - 6, Math.max(a.r + 8, a.y));\n', 'a.y = Math.min(H - a.r - a.lh - 6, Math.max(a.r + (tl && a.x - a.r < tl[0] && (W < 520 || a.y < tl[1]) ? W < 520 ? tl[1] + 6 : 8 : 8), a.y));\n'
         'if (tl) { const nx = Math.min(a.x, tl[0]), ny = Math.min(a.y, tl[1]), d = Math.hypot(a.x - nx, a.y - ny); if (d < a.r + 4) { a.x > tl[0] ? a.x += (a.r + 4 - d) * .6 : a.y += (a.r + 4 - d) * .6; hit = 1; } }\n')
    once('const top = v === "tokens" ? nxV3RadarList(100).length : N.filter(e => !e.d.off).length, all = v === "tokens" || n <= 24, sig = v + ',
         'const rj = v === "tokens" && nxRjOn(), tl = L.tl = v === "tokens" ? nxRjRoom(W) : null, top = v === "tokens" ? rj ? 0 : nxV3RadarList(100).length : N.filter(e => !e.d.off).length, all = v === "tokens" || n <= 24, '
         'sig = v + (tl ? tl.join() : "") + (rj ? NXRW.v + N.map(e => nxRjSay(e.d)).join() : "") + ')
    once('r = nxLkSize(v, i, n, obs) * s0, nm = v === "tokens" || (all || i < 10) && !obs, f = (slim ? 9.5 : 11) * (i < 10 ? 1.27 : 1);',
         'r = (rj ? nxRjSize(e.d, i, n) : nxLkSize(v, i, n, obs)) * s0, nm = v === "tokens" || (all || i < 10) && !obs, f = (slim ? 9.5 : 11) * (rj ? slim ? NXRJK.fs : NXRJK.fp : i < 10 ? 1.27 : 1);')
    once('lh: nm ? v === "tokens" ? 1.25 * f + 3 : 2.3 * f + 3 : 0, lw: nm ? v === "tokens" ?', 'lh: nm ? v === "tokens" && !rj ? 1.25 * f + 3 : 2.3 * f + 3 : 0, lw: nm ? rj ? nxRjLw(e.d, f) : v === "tokens" ?')
    once('if (v === "tokens") {\nconst m1 = ', 'if (rj) nxRjPut(A, W, H, N); else if (v === "tokens") {\nconst m1 = ')
    once('nxLkPush(A, W, H, cx, cy, gap, 10,', 'rj || nxLkPush(A, W, H, cx, cy, gap, 10,')
    once('const cx = W / 2, cy = H / 2 - (slim ? 4 : 8), gap', 'const cx = W / 2, cy = H / 2 - (slim ? 4 : 8) + (tl && slim ? tl[1] / 2 : 0), gap')
    once('e.fm = e.pk ? v === "tokens" ? 1.27 : 1.16 : 1;', 'e.fm = rj ? slim ? NXRJK.fs : NXRJK.fp : e.pk ? v === "tokens" ? 1.27 : 1.16 : 1;')
    # vidro escuro com a luz na borda, no lugar da bola vermelha
    once('sp = nxCvSpr(o.fill, Rd * d), sz = Rd * sp.f;', 'sp = NXRJ.pv && !w ? nxRjOrb(o.st === NXCVK.rej ? 0 : 1, Rd * d) : nxCvSpr(o.fill, Rd * d), sz = Rd * sp.f;')
    once('c.strokeStyle = isHl ? st.ringH : pl ?', 'NXRJ.pv && (c.lineWidth = isHl ? 2 : .01); c.strokeStyle = isHl ? st.ringH : pl ?')
    # o motivo embaixo do nome
    once('cl.t2 = kind === "w" ? o.t2 : ""; cl.gen = -1;', 'cl.t2 = kind === "w" ? o.t2 : nxRjOn() ? nxRjSay(n.d) : ""; cl.gen = -1;')
    once('sig += "|" + d.id + ":" + n.tx.toFixed(1)', 'sig += "|" + d.id + (kind === "t" && nxRjOn() ? nxRjSay(d) : "") + ":" + n.tx.toFixed(1)')
    once('for (const el of [X("#nxgal"),', 'for (const el of [X("#nxgal"), X("#nxrjs:not([hidden])"),')
    once('nxCvTxt(cl.t2, 2, 400, +(.78 * nf * d).toFixed(2), .08,', 'nxCvTxt(cl.t2, nxRjOn() ? 1 : 2, nxRjOn() ? 500 : 400, +((nxRjOn() ? NXRJK.f2 : .78) * nf * d).toFixed(2), .08,')
    once('tp = y + (s === "b" ? R + gp :', 'tp = y + (s === "b" ? R + gp + (NXRJ.pv && n.rg || 0) :')
    # o nome sempre embaixo: o lugar dele já foi guardado, e em volta ficam as carteiras
    once('let bb = null; best = 1e9;', 'const rjb = nxRjOn(); if (rjb) K.splice(0, K.length, K.find(q => q[0] === "b"));\nlet bb = null; best = 1e9;')
    once('best > 0 && (i2 > (nxLkOn(v) ? 9 : 2) || n.d.off) || (put(GN,', 'rjb && (best = 0);\nbest > 0 && (i2 > (nxLkOn(v) ? 9 : 2) || n.d.off) || (put(GN,')
    # as carteiras em volta de cada um, embaixo das bolhas
    once('const top = [];\nfor (let pass = 0; pass < 2; pass++) {', 'if (nxRjDraw(c, k, ox, oy, T, dimN)) busy = 1;\nconst top = [];\nfor (let pass = 0; pass < 2; pass++) {')
    # quem foi mandado no scan e recusado: o que a página diz dele e o que o toque abre
    once('  if (!nxV3.rejOn || !t) return null;', '  if (!nxV3.rejOn || !t) return null;\n  if (t.sr) { if (!(t.kl || t.kr || t.acc || t.bl)) return nxRjScan(t); t.sr = null; }')
    once('function nxV3RejKind(r) {', 'function nxV3RejKind(r) {\n  if (r.sc) return nxV3T("REFUSED IN THE SCAN", "RECUSADO NO SCAN");')
    once('if (d && Array.isArray(d.tokens)) nxV3P2.data =', 'if (d) nxRjRef(d.refused);\n    if (d && Array.isArray(d.tokens)) nxV3P2.data =')
    once('nxV3P2.busy = 0; nxV3AccSync(); nxV3P2Draw(); });', 'nxV3P2.busy = 0; nxV3AccSync(); nxV3P2Draw(); ut.view === "tokens" && nxV3MapDraw(); });')
    once('function P(e,t,n=!0,a){', 'function P(e,t,n=!0,a){if("t"===e&&nxRjOpen1(t))return;')
    # o título, a legenda e o painel do lado
    once('function W(){', 'function W(){nxRjSync();')
    once('"tokens"===e?"TOP TOKENS":"wallet"===e?"WALLET DETAIL"', '"tokens"===e?nxRjOn()?nxV3T(innerWidth<380?"REJECTED":"REJECTED TOKENS","TOKENS REJEITADOS"):"TOP TOKENS":"wallet"===e?"WALLET DETAIL"')
    once('"tokens"===e?"LOW-CAP TOKEN RADAR"', '"tokens"===e?nxRjOn()?nxV3T("WHAT THE ROBOT REFUSED, AND WHY","O QUE O ROBÔ RECUSOU, E POR QUÊ"):"LOW-CAP TOKEN RADAR"')
    once('"tokens"===e?[["size",nxLkOn("tokens")', '"tokens"===e?nxRjOn()?nxRjLeg():[["size",nxLkOn("tokens")')
    once('const radar = nxV3RadarList(100).length;\n', 'if (nxRjOn()) return nxRjSide();\nconst radar = nxV3RadarList(100).length;\n')
    once('st(nxV3T("REJECTED", "REJEITADOS"), nxV3RejList().length)', 'st(nxV3T("REJECTED · TOTAL", "REJEITADOS · TOTAL"), nxV3RejList().length)')
    if '/*nx-th*/' in html or 'function nxThLive(t)' in html:      # key tese_token
        once('function nxThLive(t) {', 'function nxThLive(t) { const rj = nxRjWhy(t); if (rj) return rj;')
        once('L.key = key; L.html = h; L.el.innerHTML = h;', 'L.key = key; L.html = h; L.el.innerHTML = h; nxRjArt();')
        once('["r", "RED FLAG"]]', '["r", nxRjTab(se[ut.id])]]')
        once('return `<div class="vw"><div class="list n${Math.min(4, L.length)}">${L.map((c, i) => `<article class="cd rf${c.al ? " al" : ""}">',
             'return `<div class="vw">${nxRjHead(t)}<div class="list n${Math.min(4, L.length)}${nxRjCalm(t) ? " rjc" : ""}">${L.map((c, i) => `<article class="cd rf${c.al ? " al" : ""}">')
    return html
