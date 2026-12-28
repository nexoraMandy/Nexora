// GET /api/logo?t=0x…&v=<id>: the picture of a token of the site, 256 px (the CDN there only knows 64, 128, 160, 256 and 800), served by us and kept by the CDN and the browser. v is the id of the
// picture (it comes with the quotes): a project that changes its picture gets a new address, so the old one can be kept for long.
const tokens = require('./_market_tokens.json');
const {createStateReader} = require('./_state.cjs');
const {logoId, logoUrl, ID} = require('./_logo.cjs');
const ADDR = /^0x[0-9a-f]{40}$/, MAX = 200 * 1024;
const known = new Map(tokens.map(t => [String(t.address).toLowerCase(), t.chain]));
const readState = createStateReader(60000);
const ids = new Map();                         // token → {id, at}
// the tokens that just passed the scan queue: they are on the map before the robot of the TOP 10 writes them in its list (26/12/2026, the owner: "os tokens entram primeiro e logo você já coloca a foto")
const PASSED = 'https://nexorapons.app/api/scan?passed=1';
let acc = {at: 0, set: new Map()};
async function accepted(token) {
  if (Date.now() - acc.at > 20000) {
    const d = await fetch(PASSED, {headers: {Accept: 'application/json'}, redirect: 'error', signal: AbortSignal.timeout(4000)}).then(r => r.ok ? r.json() : null).catch(() => null);
    acc = {at: Date.now(), set: d && Array.isArray(d.tokens) ? new Map([['tokens', 'robinhood'], ['base', 'base'], ['ink', 'ink']].flatMap(([k, chain]) => (Array.isArray(d[k]) ? d[k] : []).map(x => [x && x.token, chain])).filter(x => ADDR.test(x[0]))) : acc.set};
  }
  return acc.set.get(token) || null;
}

// the network of a token of the site, or null (never a token from outside: this is not an open door to anybody's pictures)
async function chainOf(token) {
  if (known.has(token)) return known.get(token);
  for (const [file, chain] of [['top10.json', 'robinhood'], ['base.json', 'base'], ['ink.json', 'ink']]) {
    const d = await readState(file).catch(() => null);
    for (const k of ['list', 'phase2', 'rejected']) if (d && Array.isArray(d[k]) && d[k].some(x => x && x.token === token)) return chain;
  }
  return accepted(token);
}
// want: the picture the quotes speak of. A token without a picture, or with another one, is looked at again after a few seconds, not after ten minutes
async function idOf(token, chain, want) {
  const hit = ids.get(token);
  if (hit && Date.now() - hit.at < (!hit.id || want && want !== hit.id ? 15000 : 600000)) return hit.id;
  const r = await fetch('https://api.dexscreener.com/tokens/v1/' + chain + '/' + token, {headers: {Accept: 'application/json'}, redirect: 'error', signal: AbortSignal.timeout(5000)});
  if (!r.ok) throw Error('HTTP ' + r.status);
  const pairs = await r.json(), p = (Array.isArray(pairs) ? pairs : []).find(p => p && p.info && String(p.baseToken && p.baseToken.address).toLowerCase() === token && logoId(p.info.imageUrl, token));
  const id = p ? logoId(p.info.imageUrl, token) : null;
  ids.size > 400 && ids.clear();
  ids.set(token, {id, at: Date.now()});
  return id;
}
async function picture(token, px, type, want) {
  const chain = await chainOf(token);
  const id = chain && await idOf(token, chain, want);
  if (!id) return null;
  const r = await fetch(logoUrl(id, px, type), {headers: {Accept: 'image/' + type}, redirect: 'error', signal: AbortSignal.timeout(6000)});
  if (r.status === 404) return null;
  if (!r.ok) throw Error('HTTP ' + r.status);
  const kind = String(r.headers.get('content-type') || '').split(';')[0], body = Buffer.from(await r.arrayBuffer());
  if (!/^image\/(webp|png|jpeg|gif|avif)$/.test(kind) || !body.length || body.length > MAX) return null;
  return {id, kind, body};
}

module.exports = async (req, res) => {
  if (req.method !== 'GET') { res.setHeader('Allow', 'GET'); return res.status(405).json({error: 'method_not_allowed'}); }
  const q = req.query || {}, token = String(q.t || '').toLowerCase();
  if (!ADDR.test(token) || Object.keys(q).some(k => !['t', 'v', '_vercel_share'].includes(k)) || q.v && !ID.test(String(q.v))) return res.status(400).json({error: 'bad_request'});
  try {
    const p = await picture(token, 256, 'webp', q.v && String(q.v));
    if (!p) {
      // a token enters first and its picture comes right after: "no picture" is never kept for long
      res.setHeader('Cache-Control', 'public, max-age=10');
      res.setHeader('Vercel-CDN-Cache-Control', 'public, s-maxage=20');
      return res.status(404).json({error: 'no_picture'});
    }
    const keep = q.v === p.id;                 // an address with an old id shows the new picture, and is not kept
    res.setHeader('Content-Type', p.kind);
    res.setHeader('X-Content-Type-Options', 'nosniff');
    res.setHeader('Content-Security-Policy', "default-src 'none'");
    res.setHeader('Cache-Control', keep ? 'public, max-age=604800, stale-while-revalidate=604800' : 'public, max-age=600');
    res.setHeader('Vercel-CDN-Cache-Control', 'public, s-maxage=' + (keep ? 604800 : 600));
    return res.status(200).send(p.body);
  } catch (e) {
    console.warn('[logo] unavailable', e && e.message);
    res.setHeader('Cache-Control', 'no-store');
    return res.status(503).json({error: 'picture_unavailable'});
  }
};
module.exports.picture = picture;
module.exports.chainOf = chainOf;
