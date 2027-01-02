// GET /api/card?k=t|w&a=0x…&d=<hour>[&s=front|back][&l=pt]: the picture of a shared link of a token or a wallet of the site (1200 × 630, PNG), and the two sides of
// the card of a token (1080 × 1350: _card.cjs). It carries the time of its numbers,
// because X and Telegram keep a picture for days. d only makes the address change with the hour.
const fs = require('fs'), path = require('path');
const resvg = () => require('@resvg/resvg-wasm');          // (asked only when a picture is drawn: the tests of the drawing run without the package)
const {info, usd, STYLE, ADDR, canon} = require('./_share.cjs');
const CARD = require('./_card.cjs');
const {picture} = require('./logo.js');
const fonts = ['barlow-300', 'barlow-600', 'plexmono-400'].map(f => fs.readFileSync(path.join(__dirname, '_fonts', f + '.ttf')));
let ready = null;
const wasm = () => ready || (ready = resvg().initWasm(fs.readFileSync(require.resolve('@resvg/resvg-wasm/index_bg.wasm'))).catch(e => { if (!/already/i.test(String(e))) { ready = null; throw e; } }));
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const L = 'font-family="Barlow Condensed Light" font-weight="300"', B = 'font-family="Barlow Condensed SemiBold" font-weight="600"', M = 'font-family="IBM Plex Mono" font-weight="400"';
const TONE = {ok: ['#6fe7ad', 'rgba(63,208,143,.14)', '#3fd08f'], no: ['#ff9ca5', 'rgba(255,77,94,.16)', '#ff4d5e'], wt: ['#ffd58a', 'rgba(240,180,80,.16)', '#f0b450'], nd: ['#cfdcff', 'rgba(79,109,255,.2)', '#8fa3ff']};

// the last 24 hours, with the moments DEX Screener tells (24 h, 6 h, 1 h, now)
function line(d) {
  const day = d.born ? Math.max(1, Math.min(24, (Date.now() - d.born) / 3600e3)) : 24, P = [[day, 1]];
  for (const [h, c] of [[1, d.c1], [6, d.c6], [24, d.c24]]) if (c != null && c > -99.9 && (h <= day || h === 24)) P.push([day - Math.min(h, day), 1 / (1 + c / 100)]);
  if (P.length < 3) return '';
  P.sort((a, b) => a[0] - b[0]);
  const v = P.map(p => p[1]), lo = Math.min(...v), sp = Math.max(...v) - lo || 1, X = h => 470 + h / day * 670, Y = p => 556 - (p - lo) / sp * 72, pt = P.map(p => [X(p[0]).toFixed(1), Y(p[1]).toFixed(1)]), col = v[0] <= 1 ? '#4fd996' : '#ff7c89';
  let s = 'M' + pt[0]; for (let i = 1; i < pt.length; i++) { const m = ((+pt[i - 1][0] + +pt[i][0]) / 2).toFixed(1); s += `C${m},${pt[i - 1][1]} ${m},${pt[i][1]} ${pt[i]}`; }
  const e = pt[pt.length - 1];
  return `<path d="${s}L${e[0]},572L${pt[0][0]},572Z" fill="${col}" fill-opacity=".1"/><path d="${s}" fill="none" stroke="${col}" stroke-width="4" stroke-linecap="round"/><circle cx="${e[0]}" cy="${e[1]}" r="8" fill="${col}"/>`;
}
const stat = (x, t, v, c = '#ffffff') => `<text x="${x}" y="398" ${M} font-size="21" fill="#93a4d2">${t}</text><text x="${x}" y="455" ${B} font-size="56" fill="${c}">${esc(v)}</text>`;
function svg(d, pic) {
  const tok = d.k === 't', [tc, tb, tr] = TONE[tok ? d.tone : 'nd'], n = d.name, fs1 = Math.min(128, Math.round(1270 / Math.max(6, n.length * (tok ? 1 : .86)))), when = new Date().toLocaleString('en-GB', {day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit', timeZone: 'UTC'}).replace(',', ' ·') + ' UTC';
  const pct = v => v == null ? '—' : (v >= 0 ? '+' : '−') + Math.abs(v).toFixed(Math.abs(v) >= 100 ? 0 : 1) + '%', green = d.chain !== 'base', net = {base: 'BASE', ink: 'INK', solana: 'SOLANA'}[d.chain] || 'ROBINHOOD CHAIN';
  let seed = parseInt(d.a.slice(2, 10), 16) || 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const dots = Array.from({length: 40}, () => { const x = rnd() * 1200, y = rnd() * 630, r = 5 + rnd() * 13; return x > 430 && y > 130 || x > 640 && y > 50 && y < 110 || x < 420 && y > 560 ? '' : `<circle cx="${x.toFixed(0)}" cy="${y.toFixed(0)}" r="${r.toFixed(1)}" fill="url(#${rnd() < .3 ? 'b' : 'g'})" opacity="${(.1 + rnd() * .16).toFixed(2)}"/>`; }).join('');
  const pill = (x, y, t, c, bg, st) => `<rect x="${x}" y="${y}" width="${(t.length * 13.3 + 40).toFixed(0)}" height="46" rx="23" fill="${bg}" stroke="${st}" stroke-width="1.6"/><text x="${x + 20}" y="${y + 31}" ${M} font-size="22" fill="${c}">${esc(t)}</text>`;
  const ring = tok && d.tone === 'no' ? '#ff4d5e' : tok && d.tone === 'wt' ? '#f0b450' : d.ten ? '#ffd6a6' : '#8fa3ff', ini = n.replace(/^\$/, '').slice(0, 2).toUpperCase(), S = !tok && STYLE[d.style];
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630"><defs>
    <radialGradient id="bg" cx="23%" cy="45%" r="95%"><stop offset="0" stop-color="#17226a"/><stop offset=".5" stop-color="#0a1038"/><stop offset="1" stop-color="#04061a"/></radialGradient>
    <radialGradient id="g" cx="34%" cy="30%" r="80%"><stop offset="0" stop-color="#d9ffe9"/><stop offset=".4" stop-color="#31ce81"/><stop offset="1" stop-color="#062b1e"/></radialGradient>
    <radialGradient id="b" cx="34%" cy="30%" r="80%"><stop offset="0" stop-color="#eef2ff"/><stop offset=".4" stop-color="#4f6dff"/><stop offset="1" stop-color="#0f1868"/></radialGradient>
    <radialGradient id="k" cx="34%" cy="26%" r="80%"><stop offset="0" stop-color="#33407f"/><stop offset="1" stop-color="#070a20"/></radialGradient>
    <radialGradient id="h"><stop offset="0" stop-color="${tok && d.tone === 'no' ? '#ff4d5e' : '#7f9bff'}" stop-opacity=".5"/><stop offset="1" stop-color="#7f9bff" stop-opacity="0"/></radialGradient>
    <radialGradient id="l" cx="34%" cy="24%" r="62%"><stop offset="0" stop-color="#ffffff" stop-opacity=".34"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>
    <clipPath id="c"><circle cx="240" cy="330" r="136"/></clipPath></defs>
    <rect width="1200" height="630" fill="url(#bg)"/>${dots}
    <circle cx="240" cy="330" r="270" fill="url(#h)"/>
    <circle cx="240" cy="330" r="136" fill="url(#${tok ? 'k' : green ? 'g' : 'b'})"/>
    ${tok ? pic ? `<image x="104" y="194" width="272" height="272" preserveAspectRatio="xMidYMid slice" clip-path="url(#c)" href="${pic}"/><circle cx="240" cy="330" r="136" fill="url(#l)"/>` : `<text x="240" y="372" ${B} font-size="118" fill="#cfe0ff" text-anchor="middle">${esc(ini)}</text>`
    : `<text x="240" y="${d.rank == null ? 362 : d.rank > 9 ? 382 : 388}" ${B} font-size="${d.rank == null ? 96 : d.rank > 9 ? 150 : 172}" fill="#ffffff" text-anchor="middle">${d.rank == null ? 'OBS' : d.rank}</text>`}
    <circle cx="240" cy="330" r="146" fill="none" stroke="${ring}" stroke-width="5"/><circle cx="240" cy="330" r="164" fill="none" stroke="${ring}" stroke-opacity=".34" stroke-width="2"/>
    <text x="56" y="94" ${L} font-size="54" letter-spacing="17" fill="#ffffff">NEXORA</text>
    <text x="1144" y="86" ${M} font-size="21" fill="#93a4d2" text-anchor="end">${tok ? 'TOKEN' : 'WALLET'} · ${net}</text>
    <text x="466" y="${tok ? 262 : 262}" ${B} font-size="${fs1}" letter-spacing="2" fill="#ffffff">${esc(n)}</text>
    ${tok ? pill(470, 294, d.state, tc, tb, tr) : pill(470, 294, d.rank == null ? 'UNDER OBSERVATION' : `No. ${d.rank} OF THE NEXORA MAP`, tc, tb, tr)}
    ${tok ? stat(470, 'VALUE', usd(d.fdv)) + stat(720, '24 HOURS', pct(d.c24), d.c24 == null ? '#ffffff' : d.c24 >= 0 ? '#6fe7ad' : '#ff929d') + stat(950, 'LIQUIDITY', usd(d.liq)) + line(d)
    : stat(470, 'NEXORA SCORE', d.score.toFixed(1), '#ffd6a6') + stat(720, 'IN PROFIT', d.wr == null ? '—' : Math.round(d.wr) + '%') + stat(950, '30-DAY RESULT', (d.pnl > 0 ? '+' : '') + usd(d.pnl)) + (S ? `<text x="470" y="532" ${B} font-size="38" letter-spacing="2" fill="#dfe7ff">${S[0]}</text><text x="${470 + S[0].length * 20 + 22}" y="531" ${M} font-size="23" fill="#a3b2de">${S[1]}</text>` : '')}
    <text x="56" y="600" ${M} font-size="19" fill="#93a4d2">${esc(when)}</text><text x="1144" y="600" ${M} font-size="19" fill="#93a4d2" text-anchor="end">Observation, not a recommendation</text></svg>`;
}
async function render(d, side, lang) {
  let pic = null;
  if (d.k === 't') { const p = await picture(d.a, 256, 'png').catch(() => null); if (p) pic = 'data:' + p.kind + ';base64,' + p.body.toString('base64'); }
  await wasm();
  const r = new (resvg().Resvg)(d.k === 't' ? CARD[side || 'link'](d, pic, lang) : svg(d, pic), {fitTo: {mode: 'width', value: side ? 1080 : 1200}, font: {fontBuffers: fonts, defaultFontFamily: 'IBM Plex Mono'}}), img = r.render(), png = Buffer.from(img.asPng());
  img.free(); r.free();
  return png;
}

module.exports = async (req, res) => {
  if (req.method !== 'GET' && req.method !== 'HEAD') { res.setHeader('Allow', 'GET'); return res.status(405).json({error: 'method_not_allowed'}); }
  const q = req.query || {}, a = canon(q.a || '');
  if (!/^[tw]$/.test(String(q.k)) || !ADDR.test(a) || q.d && !/^\d{8,10}$/.test(String(q.d)) || q.s && !(q.k === 't' && /^(front|back|info)$/.test(String(q.s))) || q.l && !/^(en|pt)$/.test(String(q.l)) || Object.keys(q).some(k => !['k', 'a', 'd', 's', 'l', '_vercel_share'].includes(k))) return res.status(400).json({error: 'bad_request'});
  const plain = code => { res.setHeader('Location', '/og.jpg'); res.setHeader('Cache-Control', 'public, max-age=300'); return res.status(code).send(''); };
  try {
    const d = await info(q.k, a, 1);
    if (!d) return plain(302);
    if (q.s === 'info') {      // the words of the card, for the page that shows it
      const w = CARD.words('en'), H = CARD.hero(d, w), p = d.p;
      res.setHeader('Cache-Control', 'public, max-age=60'); res.setHeader('Vercel-CDN-Cache-Control', 'public, s-maxage=300, stale-while-revalidate=86400');
      return res.status(200).json({name: d.name, lab: H.lab, v: H.v, x: H.x, found: H.found && H.found.v, on: H.found && H.found.sub, ath: p && H.k === 'max' ? w.usd(p.top * d.S) : null, now: w.usd(d.fdv), say: d.th ? d.th.line[0] : null, state: d.state});
    }
    const png = await render(d, q.s, 'en');       // the cards are always in English (the owner, 28/12/2026)
    res.setHeader('Content-Type', 'image/png');
    res.setHeader('Cache-Control', 'public, max-age=600');
    // drawn without its life (the candles did not come): asked again soon
    res.setHeader('Vercel-CDN-Cache-Control', d.k === 't' && !d.line ? 'public, s-maxage=120' : 'public, s-maxage=900, stale-while-revalidate=86400');
    return res.status(200).send(png);
  } catch (e) {
    console.warn('[card] unavailable', e && e.message);
    return plain(302);
  }
};
module.exports.svg = svg;
module.exports.render = render;
