// GET /t/0x… and /w/0x… (vercel.json): what X, Telegram and the others read when somebody shares a token or a wallet of the site: its name, its picture
// (api/card.js) and nothing else. A person is taken to the site at once, with that token or wallet open.
const {info, usd, ADDR} = require('./_share.cjs');
const SITE = 'https://nexorapons.app';
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));

module.exports = async (req, res) => {
  if (req.method !== 'GET' && req.method !== 'HEAD') { res.setHeader('Allow', 'GET'); return res.status(405).json({error: 'method_not_allowed'}); }
  const q = req.query || {}, k = String(q.k), a = String(q.a || '').toLowerCase(), good = /^[tw]$/.test(k) && ADDR.test(a);
  const d = good ? await info(k, a).catch(() => null) : null;
  const to = good ? '/#/' + k + '/' + a : '/', hour = new Date().toISOString().slice(0, 13).replace(/\D/g, '');
  const title = !d ? 'NEXORA — AI Wallet Intelligence' : k === 't' ? `${d.name} on NEXORA` : d.rank == null ? `Wallet ${d.name} · under observation on NEXORA` : `Wallet ${d.name} · No. ${d.rank} on NEXORA`;
  const text = !d ? 'Smart wallets, tokens and the conviction between them.' : k === 't'
    ? `${d.state.charAt(0) + d.state.slice(1).toLowerCase()}${d.fdv ? ` · value ${usd(d.fdv)}` : ''}. The wallets that bought it, what the dev did and its price since launch. Observation, not a recommendation.`
    : `NEXORA Score ${d.score.toFixed(1)}. What it traded in the last 30 days, straight from the chain. Observation, not a recommendation.`;
  const img = d ? `${SITE}/api/card?k=${k}&a=${a}&d=${hour}` : SITE + '/og.jpg', url = good ? `${SITE}/${k}/${a}` : SITE + '/';
  res.setHeader('Content-Type', 'text/html; charset=utf-8');
  res.setHeader('Cache-Control', 'public, max-age=60');
  res.setHeader('Vercel-CDN-Cache-Control', 'public, s-maxage=900, stale-while-revalidate=86400');
  return res.status(200).send(`<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${esc(title)}</title><meta name="description" content="${esc(text)}"><meta name="theme-color" content="#030409"><link rel="canonical" href="${esc(url)}"><meta property="og:type" content="website"><meta property="og:site_name" content="NEXORA"><meta property="og:url" content="${esc(url)}"><meta property="og:title" content="${esc(title)}"><meta property="og:description" content="${esc(text)}"><meta property="og:image" content="${esc(img)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="${esc(title)}"><meta name="twitter:description" content="${esc(text)}"><meta name="twitter:image" content="${esc(img)}"><style>html{background:#030409;color:#c9d4ff;font:16px system-ui,sans-serif}a{color:#fff}</style><script>location.replace('/'+location.search+${JSON.stringify(to.slice(1))})</script></head><body><noscript><p><a href="${esc(to)}">${esc(title)}</a></p></noscript></body></html>`);
};
