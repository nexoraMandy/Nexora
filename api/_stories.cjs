// The story of one token (scripts/radar/stories.py, radar/stories.json on the state branch): what its own site says, what the wallet that launched it did, who
// recommended it with the wallet signed and what was paid to have it shown. The sentences come from sites written by strangers: only well-formed fields go to the page.
// _stories_seed.json is the last reading of the build: it answers until the robot has written its first file, and for a token the robot has not read yet.
const {ADDR} = require('./_addr.cjs');
const num = v => typeof v === 'number' && Number.isFinite(v) ? v : null;
const KINDS = new Set(['gpu', 'stocks', 'privacy', 'launchpad', 'game', 'nft', 'lend', 'trade', 'wallet', 'security', 'agents', 'ai', 'data', 'meme']);
const CODES = new Set(['AUDIT', 'TESTNET', 'PAPER', 'NOTLIVE', 'ONEHAND', 'NORIGHT', 'TAX']);
const https = (u, host) => typeof u === 'string' && u.length <= 300 && u.startsWith('https://' + (host || '')) && !/["'<>\s\\]/.test(u) ? u : null;
// words of a stranger: short, plain, with nothing that sends anybody anywhere
const words = (s, n) => typeof s === 'string' && s.length > 5 && s.length <= n && !/[<>"\u0000-\u001f\u007f-\u009f\u200b-\u200f\u202a-\u202e]|https?:|www\.|0x[0-9a-f]{6}/i.test(s) ? s : null;
const DEV = ['ts', 'at', 'got', 'buys', 'burn', 'lock', 'sent', 'fees', 'auto', 'sold', 'side', 'now', 'all', 'links', 'made'];

// a launch of Bankr (api/_scan_factory.cjs)
function bankr(f) {
  if (!f || !['old', 'new'].includes(f.era)) return null;
  const a = x => ADDR.test(x || '') ? x : null, h = x => typeof x === 'string' && /^\w{1,15}$/.test(x) ? x : null;
  return {era: f.era, by: a(f.by), byX: h(f.byX), fees: (Array.isArray(f.fees) ? f.fees : []).filter(a).slice(0, 3), feesX: h(f.feesX), ...(a(f.relay) ? {relay: f.relay} : {}), ...(f.seal === 1 ? {seal: 1} : {}), ...(num(f.n) ? {n: f.n} : {}), ...(f.more ? {more: 1} : {})};
}

function clean(s) {
  if (!s || typeof s !== 'object') return null;
  const out = {}, w = s.site, d = s.dev, c = s.calls, p = s.pay, l = s.lk;
  if (w && num(w.at) && https(w.u)) {
    const same = u => { try { return new URL(u).hostname.replace(/^www\./, '').endsWith(new URL(w.u).hostname.replace(/^www\./, '')); } catch (e) { return false; } };
    out.site = {u: w.u, at: w.at, n: num(w.n) || 0, ...(w.pad === 1 ? {pad: 1} : {}), ...(KINDS.has(w.k) ? {k: w.k} : {}), ...(words(w.d, 160) ? {d: w.d} : {}), ...(w.beta === 1 ? {beta: 1} : {}),
      ...(https(w.gh, 'github.com/') ? {gh: w.gh} : {}), ...(https(w.docs) && same(w.docs) ? {docs: w.docs} : {}),
      f: (Array.isArray(w.f) ? w.f : []).filter(f => Array.isArray(f) && CODES.has(f[0]) && words(f[1], 420) && https(f[2]) && same(f[2])).slice(0, 7).map(f => f.slice(0, 3)),
      away: Object.entries(w.away || {}).filter(([k, n]) => CODES.has(k) && n >= 2).map(([k]) => k)};
  }
  // what its profile on DEX Screener shows: the name, and whether anybody filled in a website and an X
  if (l && num(l.at)) out.lk = {at: l.at, ...(https(l.w) ? {w: l.w} : {}), ...(typeof l.x === 'string' && /^\w{1,15}$/.test(l.x) ? {x: l.x} : {}), ...(typeof l.nm === 'string' && l.nm.length <= 40 && /^[\p{L}\p{N}_ .,&'’()-]+$/u.test(l.nm) ? {nm: l.nm} : {})};
  if (d && ADDR.test(d.a)) out.dev = {a: d.a, ...Object.fromEntries(DEV.filter(k => num(d[k]) !== null).map(k => [k, d[k]])), ...(bankr(d.fac) ? {fac: bankr(d.fac)} : {})};
  if (c && num(c.at)) out.calls = {at: c.at, l: (Array.isArray(c.l) ? c.l : []).filter(x => Array.isArray(x) && ADDR.test(x[0]) && num(x[1])).slice(0, 12).map(x => [x[0], x[1], num(x[2]), num(x[3]) || 1, 'sphnu'.includes(x[4]) && x[4] ? x[4] : 'u'])};
  if (p && num(p.at)) out.pay = {at: p.at, o: (Array.isArray(p.o) ? p.o : []).filter(x => Array.isArray(x) && ['P', 'A', 'T', 'C'].includes(x[0]) && num(x[1])).slice(0, 8).map(x => [x[0], x[1]]), ...(num(p.b) ? {b: p.b} : {})};
  return Object.keys(out).length ? out : null;
}

// the newest reading of each part: the robot's, or the one of the build
function story(token, live) {
  const seed = require('./_stories_seed.json'), pick = o => clean(o && o.tokens && Object.hasOwn(o.tokens, token) ? o.tokens[token] : null) || {};
  const a = pick(live), b = pick(seed), out = {};
  for (const k of ['lk', 'site', 'dev', 'calls', 'pay']) if (a[k] || b[k]) out[k] = !a[k] ? b[k] : !b[k] || (a[k].at || 0) >= (b[k].at || 0) ? a[k] : b[k];
  return {token, at: num(live && live.at) || num(seed.at), ...out};
}

module.exports = {clean, story};
