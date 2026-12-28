// THE CARD OF A TOKEN (28/12/2026, the owner: "uma foto da Mandy com o token e com o PNL máximo e o valor atual dele. E uma breve tese… uma cartinha mesmo,
// frente e verso"). Drawn on the server: front and back (1080 × 1350) and the picture of the link (1200 × 630). The colour is the one of the network. The best
// moment is never told alone: beside it goes what the token is worth now. Pieces (light, Mandy): out/token-card/make.py. Data: _share.cjs.
const fs = require('fs'), path = require('path');
const dir = path.join(__dirname, '_card'), fdir = path.join(__dirname, '_fonts');
const FONT = {b: 'barlow-600', l: 'barlow-300', m: 'plexmono-400'};
const FAM = {b: 'font-family="Barlow Condensed SemiBold" font-weight="600"', l: 'font-family="Barlow Condensed Light" font-weight="300"', m: 'font-family="IBM Plex Mono" font-weight="400"'};
const NET = {robinhood: {n: 'ROBINHOOD CHAIN', c: '#56f0a0', mid: '#168c5c', deep: '#02140f'}, base: {n: 'BASE', c: '#8fa9ff', mid: '#2242e6', deep: '#040724'}, ink: {n: 'INK', c: '#c39bff', mid: '#7132f5', deep: '#0c0428'}};
const UP = '#6ff0ac', DOWN = '#ff8f99', DIM = '#a9b4dc', GOLD = '#ffd6a6';
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const kept = new Map();
const pic = f => { if (!kept.has(f)) kept.set(f, `data:image/${f.endsWith('png') ? 'png' : 'jpeg'};base64,` + fs.readFileSync(path.join(dir, f)).toString('base64')); return kept.get(f); };

// the width of a text, from the font file itself (cmap 4 and hmtx)
const metrics = {};
function font(k) {
  if (metrics[k]) return metrics[k];
  const b = fs.readFileSync(path.join(fdir, FONT[k] + '.ttf')), T = {};
  for (let i = 0; i < b.readUInt16BE(4); i++) { const o = 12 + 16 * i; T[b.toString('latin1', o, o + 4)] = b.readUInt32BE(o + 8); }
  const em = b.readUInt16BE(T.head + 18), n = b.readUInt16BE(T.hhea + 34), adv = g => b.readUInt16BE(T.hmtx + 4 * Math.min(g, n - 1));
  let c = 0;
  for (let i = 0; i < b.readUInt16BE(T.cmap + 2); i++) { const o = T.cmap + b.readUInt32BE(T.cmap + 8 + 8 * i); if (b.readUInt16BE(o) === 4) c = o; }
  const seg = b.readUInt16BE(c + 6) / 2, glyph = u => {
    for (let i = 0; i < seg; i++) {
      if (u > b.readUInt16BE(c + 14 + 2 * i)) continue;
      const s = b.readUInt16BE(c + 16 + 2 * seg + 2 * i), d = b.readUInt16BE(c + 16 + 4 * seg + 2 * i), ro = c + 16 + 6 * seg + 2 * i, r = b.readUInt16BE(ro);
      if (u < s) return 0;
      const g = r ? b.readUInt16BE(ro + r + 2 * (u - s)) : u;
      return g || !r ? (g + d) & 65535 : 0;
    }
    return 0;
  };
  return metrics[k] = {w: ch => adv(glyph(ch.codePointAt(0))) / em, has: ch => glyph(ch.codePointAt(0)) > 0};
}
const wide = (s, k, px, ls = 0) => { const f = font(k); let w = 0; for (const ch of String(s)) w += f.w(ch) * px + ls; return w; };
const clean = s => [...String(s || '')].map(ch => ch === '’' || ch === '‘' ? "'" : ch === '“' || ch === '”' ? '"' : ch).filter(ch => ch === ' ' || font('l').has(ch) && font('b').has(ch)).join('').replace(/\s+/g, ' ').trim();
const fit = (s, k, max, px, min = 20) => Math.max(min, Math.min(px, Math.floor(px * max / Math.max(1, wide(s, k, px)))));
// words into lines; what does not fit ends with "…" at a word
function wrap(s, k, px, max, lines) {
  const out = [''], W = clean(s).split(' ');
  for (let i = 0; i < W.length; i++) {
    const t = (out[out.length - 1] + ' ' + W[i]).trim();
    if (wide(t, k, px) <= max) { out[out.length - 1] = t; continue; }
    if (out.length < lines) { out.push(W[i]); continue; }
    let l = out[out.length - 1];
    while (l && wide(l + '…', k, px) > max) l = l.replace(/\s*\S+$/, '');
    out[out.length - 1] = l.replace(/[,;:.]$/, '') + '…';
    break;
  }
  return out.filter(Boolean);
}
const tx = (x, y, s, k, px, c, o = '') => `<text x="${x}" y="${y}" ${FAM[k]} font-size="${px}" fill="${c}" ${o}>${esc(s)}</text>`;
const para = (x, y, L, k, px, c, lh = 1.16) => L.map((s, i) => tx(x, Math.round(y + i * px * lh), s, k, px, c)).join('');

function words(l) {
  const pt = l === 'pt', t = (en, p) => pt ? p : en;
  return {pt, t, usd: v => { if (v == null || !Number.isFinite(v)) return '—'; const a = Math.abs(v), d = (x, n) => x.toFixed(n).replace(/\.0+$/, '').replace('.', pt ? ',' : '.');
    return (v < 0 ? '−' : '') + (pt ? 'US$ ' : '$') + (a >= 1e6 ? d(a / 1e6, a >= 1e7 ? 1 : 2) + (pt ? ' mi' : 'M') : a >= 1e4 ? d(a / 1e3, a >= 1e5 ? 0 : 1) + (pt ? ' mil' : 'K') : Math.round(a).toLocaleString(pt ? 'pt-BR' : 'en-US')); },
  pct: v => (v >= 0 ? '+' : '−') + (a => a >= 1000 ? Math.round(a).toLocaleString(pt ? 'pt-BR' : 'en-US') : a.toFixed(a >= 100 ? 0 : 1).replace(/\.0$/, '').replace('.', pt ? ',' : '.'))(Math.abs(v)) + '%',
  when: s => { const d = new Date((s - (pt ? 10800 : 0)) * 1000), z = n => String(n).padStart(2, '0'); return pt ? `${z(d.getUTCDate())}/${z(d.getUTCMonth() + 1)}/${d.getUTCFullYear()} · ${z(d.getUTCHours())}:${z(d.getUTCMinutes())} BRT`
    : `${d.getUTCDate()} ${'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ')[d.getUTCMonth()]} ${d.getUTCFullYear()} · ${z(d.getUTCHours())}:${z(d.getUTCMinutes())} UTC`; }};
}
// The number of the card. The most it made since it entered the list, when it made something; a token that entered a moment ago, or never was on the list,
// tells its last 24 hours; and when neither went up, what it is worth now. Always said by its name.
function hero(d, w) {
  const p = d.p;
  if (d.no && p) return {k: 'max', lab: w.t('MAX PNL', 'PNL MÁXIMO'), sub: '', v: w.pct(Math.max(0, p.max)), c: '#ffffff'};
  if (p && p.max >= 10) return {k: 'max', lab: w.t('MAX PNL', 'PNL MÁXIMO'), sub: w.t('since NEXORA found it', 'desde que a NEXORA achou'), v: w.pct(p.max), c: UP};
  if (d.c24 != null && d.c24 >= 10) return {k: 'day', lab: w.t('LAST 24 HOURS', 'ÚLTIMAS 24 HORAS'), sub: '', v: w.pct(d.c24), c: UP};
  if (p) return {k: 'max', lab: w.t('MAX PNL', 'PNL MÁXIMO'), sub: w.t('since NEXORA found it', 'desde que a NEXORA achou'), v: w.pct(Math.max(0, p.max)), c: '#ffffff'};
  return {k: 'day', lab: w.t('LAST 24 HOURS', 'ÚLTIMAS 24 HORAS'), sub: '', v: d.c24 == null ? '—' : w.pct(d.c24), c: d.c24 == null ? '#ffffff' : d.c24 >= 0 ? UP : DOWN};
}
const STATE = {perm: ['REJECTED', 'REJEITADO', 1], mkt: ['OUT: WEAK MARKET', 'FORA: MERCADO FRACO', 1], obs: ['UNDER OBSERVATION', 'EM OBSERVAÇÃO', 0], on: ['PASSED THE FILTER · WATCH', 'PASSOU NO FILTRO · OBSERVAÇÃO', 0], map: ['ON THE NEXORA MAP', 'NO MAPA DA NEXORA', 0]};

function defs(d, N, foil) {
  const g = foil >= 500 ? ['#fff3c9', '#ffb84d', '#fff6d8', '#d98a1f', '#ffe9ad'] : foil >= 100 ? ['#9ff7ff', N.c, '#ffd6f4', '#fff3b8', N.c] : [N.c, N.mid, N.c, N.mid, N.c];
  return `<linearGradient id="fr" x1="0" y1="0" x2="1" y2="1">${g.map((c, i) => `<stop offset="${i / 4}" stop-color="${c}"/>`).join('')}</linearGradient>
  <radialGradient id="ck" cx="34%" cy="26%" r="82%"><stop offset="0" stop-color="#3b478c"/><stop offset="1" stop-color="#070a20"/></radialGradient>
  <radialGradient id="gl"><stop offset="0" stop-color="${d.no ? '#ff4d5e' : N.c}" stop-opacity=".62"/><stop offset="1" stop-color="${d.no ? '#ff4d5e' : N.c}" stop-opacity="0"/></radialGradient>
  <linearGradient id="sh" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity=".42"/><stop offset=".34" stop-color="#ffffff" stop-opacity=".06"/><stop offset=".36" stop-color="#ffffff" stop-opacity="0"/><stop offset="1" stop-color="#000014" stop-opacity=".28"/></linearGradient>`;
}
// the token as a coin with an edge, floating
function coin(d, x, y, r, N, img, id = 'c') {
  const ring = d.no ? '#ff4d5e' : GOLD, edge = d.no ? '#7d1622' : '#a8691f', ini = d.name.replace(/^\$/, '').slice(0, 2).toUpperCase(), th = Math.round(r * .13);
  let e = ''; for (let i = th; i > 0; i -= 2) e += `<circle cx="${x + i * .55}" cy="${y + i * .72}" r="${r + 5}" fill="${i > th - 3 ? '#1a0d04' : edge}"/>`;
  return `<clipPath id="${id}"><circle cx="${x}" cy="${y}" r="${r - 5}"/></clipPath><circle cx="${x}" cy="${y}" r="${r * 2}" fill="url(#gl)"/>${e}<circle cx="${x}" cy="${y}" r="${r + 5}" fill="${ring}"/><circle cx="${x}" cy="${y}" r="${r - 4}" fill="url(#ck)"/>
  ${img ? `<image x="${x - r}" y="${y - r}" width="${2 * r}" height="${2 * r}" preserveAspectRatio="xMidYMid slice" clip-path="url(#${id})" href="${img}"/>` : tx(x, y + r * .3, ini, 'b', Math.round(r * .86), '#e6edff', 'text-anchor="middle"')}
  <circle cx="${x}" cy="${y}" r="${r - 5}" fill="url(#sh)"/><circle cx="${x}" cy="${y}" r="${r - 4}" fill="none" stroke="#5b3208" stroke-opacity=".55" stroke-width="3"/>`;
}
const mandy = (net, x, y, w, name) => { const [W, H] = name === 'stop' ? [693, 958] : [912, 958], h = w * H / W; return `<mask id="mk"><image x="${x}" y="${y}" width="${w}" height="${h}" href="${pic(name + '-mask.png')}"/></mask><g mask="url(#mk)"><image x="${x}" y="${y}" width="${w}" height="${h}" href="${pic(name + '-' + net + '.jpg')}"/></g>`; };
const pill = (x, y, s, c, N, right) => { const w = Math.round(wide(s, 'm', 22) + 58), X = right ? x - w : x; return `<rect x="${X}" y="${y}" width="${w}" height="46" rx="23" fill="${N.deep}" fill-opacity=".72" stroke="${c}" stroke-width="2"/><circle cx="${X + 25}" cy="${y + 23}" r="7" fill="${c}"/>` + tx(X + 42, y + 31, s, 'm', 22, '#ffffff'); };
const frame = (W, H, m = 24, r = 46) => `<rect x="${m}" y="${m}" width="${W - 2 * m}" height="${H - 2 * m}" rx="${r}" fill="none" stroke="url(#fr)" stroke-width="7"/><rect x="${m + 13}" y="${m + 13}" width="${W - 2 * m - 26}" height="${H - 2 * m - 26}" rx="${r - 11}" fill="none" stroke="url(#fr)" stroke-opacity=".34" stroke-width="2"/>`;
const svg = (W, H, body) => `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">${body}</svg>`;
const thesis = (d, i) => d.th ? d.th.line[i] : d.ds ? '"' + d.ds + '"' : '';
const foilOf = d => d.no ? 0 : d.p ? d.p.max : 0;

function front(d, img, l) {
  const w = words(l), N = NET[d.chain] || NET.robinhood, H = hero(d, w), st = STATE[d.st] || STATE.map, i = w.pt ? 1 : 0, say = thesis(d, i), L = wrap(say, 'l', 43, 944, 2), x = 68, p = d.p;
  const nm = fit(d.name, 'b', 944, 148), hv = fit(H.v, 'b', 500, 172), X2 = 640, now = w.usd(d.fdv), nv = fit(now, 'b', 372, 98), y0 = L.length ? 0 : 40;
  const small = [p && w.t('FOUND AT ', 'ACHADO COM ') + w.usd(p.v0 * d.S), p && w.t('HIGHEST ', 'TOPO ') + w.usd(p.top * d.S), H.k !== 'day' && d.c24 != null && '24H ' + w.pct(d.c24)].filter(Boolean).join('  ·  ');
  return svg(1080, 1350, `<defs>${defs(d, N, foilOf(d))}<linearGradient id="fd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${N.deep}" stop-opacity="0"/><stop offset=".42" stop-color="${N.deep}" stop-opacity=".9"/><stop offset=".62" stop-color="${N.deep}"/></linearGradient></defs>
  <image width="1080" height="1350" href="${pic('front-' + d.chain + '.jpg')}"/>
  ${d.no ? mandy(d.chain, 392, 122, 640, 'stop') : mandy(d.chain, 128, 130, 906, 'hold')}
  <rect y="500" width="1080" height="850" fill="url(#fd)"/>
  ${coin(d, d.no ? 268 : 258, d.no ? 410 : 318, 118, N, img)}
  ${tx(x, 112, 'NEXORA', 'l', 56, '#ffffff', 'letter-spacing="17"')}${pill(1012, 70, N.n, N.c, N, 1)}
  ${tx(x, 868 + y0, d.name, 'b', nm, '#ffffff', 'letter-spacing="1"')}${para(x, 930, L, 'l', 43, '#e3e8ff')}
  <rect x="${x}" y="1012" width="944" height="2" fill="${N.c}" fill-opacity=".34"/>
  ${tx(x, 1058, H.lab, 'm', 25, N.c)}${tx(x - 5, 1058 + 24 + hv * .74, H.v, 'b', hv, H.c)}
  ${tx(X2, 1058, w.t('VALUE NOW', 'VALE AGORA'), 'm', 25, N.c)}${tx(X2 - 2, 1058 + 22 + nv * .74, now, 'b', nv, '#ffffff')}
  ${p ? tx(X2, 1202, w.pct(p.end), 'b', 40, p.end >= 0 ? UP : DOWN) + tx(X2 + wide(w.pct(p.end), 'b', 40) + 12, 1201, d.out ? w.t('when it left', 'quando saiu') : w.t('since we found it', 'desde que achamos'), 'l', 34, DIM) : ''}
  ${small ? tx(x, 1254, small, 'm', fit(small, 'm', 944, 23), DIM) : ''}
  ${tx(x, 1294, st[i], 'm', 20, d.no ? DOWN : d.st === 'on' ? UP : GOLD)}${tx(1012, 1294, w.when(d.at), 'm', 20, DIM, 'text-anchor="end"')}
  ${d.no ? `<g transform="rotate(-7 770 668)"><rect x="560" y="622" width="420" height="92" rx="10" fill="${N.deep}" fill-opacity=".6" stroke="#ff4d5e" stroke-width="6"/>${tx(770, 690, w.t(...(d.st === 'mkt' ? ['OUT FOR NOW', 'FORA POR ORA'] : ['REJECTED', 'REJEITADO'])), 'b', 66, '#ff7280', 'text-anchor="middle" letter-spacing="6"')}</g>` : ''}${frame(1080, 1350)}`);
}

function line(d, x, y, W, H, N, w) {
  const P = d.line; if (!P || P.length < 3) return '';
  const t0 = P[0][0], t1 = P[P.length - 1][0], v = P.map(c => Math.log(c[1])), lo = Math.min(...v), sp = Math.max(...v) - lo || 1, X = t => x + (t - t0) / (t1 - t0 || 1) * W, Y = q => y + H - (Math.log(q) - lo) / sp * H, pt = P.map(c => X(c[0]).toFixed(1) + ',' + Y(c[1]).toFixed(1));
  const mark = (t, q, s, c, up) => { const a = X(t), b = Y(q), r = a > x + W * .7; return `<circle cx="${a.toFixed(1)}" cy="${b.toFixed(1)}" r="9" fill="${N.deep}" stroke="${c}" stroke-width="4"/>` + tx(+(a + (r ? -18 : 18)).toFixed(1), +(b + (up ? -14 : 32)).toFixed(1), s, 'm', 21, c, `text-anchor="${r ? 'end' : 'start'}"`); };
  const p = d.p, near = p && Math.abs(X(p.at) - X(p.topAt)) < 40;
  return `<linearGradient id="ln" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${N.c}" stop-opacity=".34"/><stop offset="1" stop-color="${N.c}" stop-opacity="0"/></linearGradient><path d="M${pt.join('L')}L${x + W},${y + H + 8}L${x},${y + H + 8}Z" fill="url(#ln)"/><path d="M${pt.join('L')}" fill="none" stroke="${N.c}" stroke-width="4" stroke-linejoin="round"/>`
    + (p && p.at > t0 && !near ? mark(p.at, p.v0, w.t('FOUND ', 'ACHADO ') + w.usd(p.v0 * d.S), GOLD, 0) : '') + (p && p.max >= 1 ? mark(p.topAt, p.top, 'MAX ' + w.pct(p.max), UP, 1) : '') + `<circle cx="${x + W}" cy="${Y(P[P.length - 1][1]).toFixed(1)}" r="8" fill="#ffffff"/>`;
}
function back(d, img, l) {
  const w = words(l), N = NET[d.chain] || NET.robinhood, i = w.pt ? 1 : 0, x = 68, W = 944, out = [], g = d.g || {};
  let y = 270;
  const head = s => { out.push(tx(x, y, s, 'm', 25, N.c)); y += 50; }, body = (s, px, n) => { const L = wrap(s, 'l', px, W, n); out.push(para(x, y, L, 'l', px, '#eef1ff')); y += L.length * px * 1.16 + 26; };
  const t = d.th, is = t && (t.is || t.line)[i], say = is || thesis(d, i);
  head(w.t('WHAT IT IS', 'O QUE É'));
  body(say || w.t('The project has not published a website that says what it is.', 'O projeto não publicou um site que diga o que ele é.'), 45, 4);
  if (!t && d.ds) { y -= 12; out.push(tx(x, y, w.t('the words are from the project itself', 'as palavras são do próprio projeto'), 'm', 20, DIM)); y += 46; }
  if (t && t.why) { head(w.t('THE BET', 'A APOSTA')); body(t.why[i], 38, 4); }
  if (t && t.must) { head(w.t('WHAT IS MISSING', 'O QUE FALTA')); body(t.must[i], 38, 2); }
  const C = [];
  if (d.no) C.push([0, st0(d, i)]);
  else {
    if (g.dev === 'CLEAN') C.push([1, w.t('The dev never sold', 'O dev nunca vendeu') + (g.bn ? w.t(`, and burned ${g.bn}×`, `, e queimou ${g.bn}×`) : '')]);
    if (g.dev === 'CLEAN' && g.dl != null) C.push([1, g.dl ? g.dl === 1 ? w.t('1 wallet linked to the dev, and it did not sell', '1 carteira ligada ao dev, e ela não vendeu') : w.t(`${g.dl} wallets linked to the dev, none sold`, `${g.dl} carteiras ligadas ao dev, nenhuma vendeu`) : w.t('The dev funded no side wallet at the launch', 'O dev não abasteceu carteira lateral no lançamento')]);
    if (g.ts) C.push([1, w.t(`Sale tested: ${g.ts[0]} of ${g.ts[1]} holders can sell`, `Venda testada: ${g.ts[0]} de ${g.ts[1]} donos conseguem vender`)]);
    if (g.sl) C.push([1, w.t(`${g.sl} real sellers in 24 hours`, `${g.sl} vendedores de verdade em 24 horas`) + (d.liq ? w.t(` · liquidity ${w.usd(d.liq)}`, ` · liquidez ${w.usd(d.liq)}`) : '')]);
    if (d.nw) C.push([2, w.t(d.nw > 1 ? `${d.nw} wallets of the NEXORA map traded it` : 'A wallet of the NEXORA map traded it', d.nw > 1 ? `${d.nw} carteiras do mapa da NEXORA negociaram` : 'Uma carteira do mapa da NEXORA negociou')]);
    if (d.th && d.th.con) C.push([0, 'Red flag: ' + d.th.con[i]]);      // what the project itself admits: a card never shows only the good side
  }
  const bottom = 1166, tight = () => bottom - y - C.length * 50 - 44 < 26;
  if (tight()) { const k = C.findIndex(c => c[0] === 2); if (k >= 0) C.splice(k, 1); }      // a long thesis takes the place of the least important row
  const ck = C.length * 50 + 44, room = bottom - y - ck;
  if (room > 130) { out.push(tx(x, y, w.t('PRICE SINCE THE LAUNCH', 'PREÇO DESDE O LANÇAMENTO'), 'm', 25, N.c)); const s = line(d, x, y + 58, W, Math.min(330, room - 118), N, w); if (s) out.push(s); else out.pop(); }
  let q = bottom - C.length * 50 + 34;
  out.push(tx(x, q - 48, d.no ? w.t('WHY IT IS OUT', 'POR QUE SAIU') : w.t('WHAT NEXORA CHECKED', 'O QUE A NEXORA CONFERIU'), 'm', 25, N.c));
  for (const [ok, s] of C) {
    const c = ok === 1 ? UP : ok === 2 ? N.c : DOWN;
    out.push(`<circle cx="${x + 15}" cy="${q - 11}" r="15" fill="${c}" fill-opacity=".18" stroke="${c}" stroke-width="2"/>` + (ok === 1 ? `<path d="M${x + 8},${q - 11}l5,6l9,-11" fill="none" stroke="${c}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>` : ok === 2 ? `<circle cx="${x + 15}" cy="${q - 11}" r="5" fill="${c}"/>` : `<path d="M${x + 9},${q - 17}l12,12m0,-12l-12,12" stroke="${c}" stroke-width="3.4" stroke-linecap="round"/>`) + tx(x + 48, q, s, 'l', fit(s, 'l', W - 50, 37), '#ffffff'));
    q += 50;
  }
  const ca = d.a, cs = fit(ca, 'm', 850, 32);
  return svg(1080, 1350, `<defs>${defs(d, N, foilOf(d))}</defs><image width="1080" height="1350" href="${pic('back-' + d.chain + '.jpg')}"/>
  ${coin(d, 128, 140, 54, N, img)}${tx(212, 168, d.name, 'b', fit(d.name, 'b', 480, 92), '#ffffff')}${pill(1012, 70, N.n, N.c, N, 1)}${tx(1012, 158, 'NEXORA', 'l', 34, '#ffffff', 'text-anchor="end" letter-spacing="9"')}
  ${out.join('')}
  <rect x="${x}" y="1196" width="${W}" height="62" rx="12" fill="${N.deep}" fill-opacity=".8" stroke="${N.c}" stroke-opacity=".5" stroke-width="2"/>${tx(x + 22, 1237, 'CA', 'm', 24, N.c)}${tx(x + 74, 1238, ca, 'm', cs, '#ffffff')}
  ${tx(x, 1296, w.t('Observation, not a recommendation', 'Observação, não é recomendação'), 'm', 20, DIM)}${tx(1012, 1296, w.when(d.at), 'm', 20, DIM, 'text-anchor="end"')}${frame(1080, 1350)}`);
}
const WHY = {DEV_SOLD: ['The dev sold tokens', 'O dev vendeu tokens'], DEV_SIDE_WALLET_SOLD: ['A wallet the dev funded sold', 'Uma carteira abastecida pelo dev vendeu'], DEV_SIBLING_SOLD: ['A wallet linked to the dev sold', 'Uma carteira ligada ao dev vendeu'], DEV_REMOVED_LIQUIDITY: ['The dev took liquidity out', 'O dev tirou liquidez do pool'],
  X_GONE: ['The project\'s X account is gone', 'A conta do projeto no X sumiu'], SITE_GONE: ['The project\'s website is gone', 'O site do projeto saiu do ar'], PRICE_COLLAPSE: ['The price collapsed', 'O preço despencou'], DRAWDOWN_ABOVE_MAX: ['It fell too far from its top', 'Caiu demais desde o topo'], NO_BUYS_LAST_60_MIN: ['No buys in 24 hours', 'Nenhuma compra em 24 horas'], LIQUIDITY_BELOW_MIN: ['Too little liquidity', 'Liquidez baixa demais']};
const st0 = (d, i) => { for (const c of d.why || []) if (WHY[c]) return WHY[c][i]; return i ? 'Saiu do filtro da NEXORA' : 'It fell out of the NEXORA filter'; };

// the picture X, Telegram and WhatsApp show with the link. Nothing is written in the 18% at the bottom left: X puts the title of the page there.
function link(d, img) {
  const w = words('en'), N = NET[d.chain] || NET.robinhood, H = hero(d, w), L = wrap(thesis(d, 0), 'l', 36, 500, 3), p = d.p, now = w.usd(d.fdv), x = 52, hv = fit(H.v, 'b', 330, 138), X2 = Math.max(330, x + wide(H.v, 'b', hv) + 44), yn = L.length > 2 ? 196 : L.length ? 214 : 246, nv = fit(now, 'b', 610 - X2, 72);
  return svg(1200, 630, `<defs>${defs(d, N, foilOf(d))}<linearGradient id="lf" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="${N.deep}" stop-opacity=".86"/><stop offset=".42" stop-color="${N.deep}" stop-opacity=".5"/><stop offset=".62" stop-color="${N.deep}" stop-opacity="0"/></linearGradient></defs>
  <image width="1200" height="630" href="${pic('wide-' + d.chain + '.jpg')}"/><rect width="1200" height="630" fill="url(#lf)"/>
  ${d.no ? mandy(d.chain, 770, 40, 430, 'stop') : mandy(d.chain, 606, 34, 602, 'hold')}
  ${coin(d, d.no ? 690 : 690, d.no ? 250 : 150, 82, N, img)}
  ${tx(x, 74, 'NEXORA', 'l', 38, '#ffffff', 'letter-spacing="11"')}${pill(262, 38, N.n, N.c, N)}
  ${tx(x, yn, d.name, 'b', fit(d.name, 'b', 520, 112), '#ffffff')}${para(x, yn + 46, L, 'l', 35, '#e6eaff')}
  ${tx(x, 372, H.lab, 'm', 22, N.c)}${tx(x - 4, 372 + 18 + hv * .74, H.v, 'b', hv, H.c)}
  ${tx(X2, 372, w.t('VALUE NOW', ''), 'm', 22, N.c)}${tx(X2 - 2, 372 + 18 + nv * .74, now, 'b', nv, '#ffffff')}
  ${p ? tx(X2, 488, w.pct(p.end), 'b', 32, p.end >= 0 ? UP : DOWN) + tx(X2 + wide(w.pct(p.end), 'b', 32) + 9, 487, d.out ? 'when it left' : 'since found', 'l', 28, DIM) : ''}
  ${tx(1164, 606, w.when(d.at) + ' · not a recommendation', 'm', 17, '#c3cbee', 'text-anchor="end"')}<rect x="5" y="5" width="1190" height="620" fill="none" stroke="url(#fr)" stroke-width="10"/>`);
}
module.exports = {front, back, link, hero, words, wrap, wide, clean, NET};
