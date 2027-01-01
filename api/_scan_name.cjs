'use strict';
// IS IT THE ORIGINAL? (31/12/2026, the owner, after the film of $OOZE: "ja adiciona um filtro novo de imitacao… se tem muito token lancando ao mesmo tempo, com o
// mesmo nome, entao voce tem que verificar se ele e original ou nao"). That day 44 tokens called OOZE had been opened on Ink, 34 of them before the one of the site, and no
// screen said it. One place for the rule: the scan queue calls read(), and the robots of the three lists run it through scripts/radar/names.cjs.
//
// What is read of a token, in this order:
//   swarm   every pool opened on its chain in the 24 h before and after it was born: how many tokens carry the same name, and how many came first. DEX Screener does not list them: it
//           showed none of the 34;
//   market  the tokens of the same name that trade now, on every chain (DEX Screener);
//   proof   its own project. The site of the profile (its pages and its code) or the Telegram channel the site links to shows a contract: this one (`own`), or another one of the same
//           name (`copy`). Or the contract that launched it is written in the site and belongs to the wallet that launched the token ($OOZE: its own launchpad). A site that says nothing:
//           a contract listed by CoinGecko counts.
// Verdict: own, copy, open (many of the same name, or an older and much larger one, and nobody proves this is the original), first (same names, and it came first), only.
// Being first is no proof when the name was announced before the launch: the copies come first ($OOZE). And a proof is of the project, not of the price.
const dns = require('dns').promises, net_ = require('net');
const L = require('./_scan_lib.cjs');
const lc = a => String(a || '').toLowerCase();
const DAY = 86400, MANY = 3, LARGER = 3, WEIGHT = 5000;      // MANY of the same name in the two days, this one included; LARGER: how many times the value of this one, with at least WEIGHT dollars in its pool
const MULTI = '0xca11bde05977b3631167028862be2a173976ca11', GROUP = 250;

// ---------------------------------------------------------------- names
// letters of other alphabets that look like the Latin ones: a copy written with them is a copy all the same
const LIKE = Object.fromEntries([...'АВЕКМНОРСТУХаеорсухіѕјԁԛԝΑΒΕΖΗΙΚΜΝΟΡΤΥΧο'].map((c, i) => [c, 'ABEKMHOPCTYXaeopcyxisjdqwABEZHIKMNOPTYXo'[i]]));
const norm = s => [...String(s || '').normalize('NFKC')].map(c => LIKE[c] || c).join('').replace(/[^\p{L}\p{N}]/gu, '').toUpperCase();

// symbol() of many contracts in few questions (Multicall3, at the same address on the three chains); null = it has none, undefined = not read
const word = n => BigInt(n).toString(16).padStart(64, '0');
function pack(list, data) {
  const d = data.slice(2), one = a => lc(a).slice(2).padStart(64, '0') + word(64) + word(d.length / 2) + d.padEnd(Math.ceil(d.length / 64) * 64, '0');
  let off = list.length * 32, heads = '', body = '';
  for (const a of list) { const b = one(a); heads += word(off); body += b; off += b.length / 2; }
  return '0xbce38bd7' + word(0) + word(64) + word(list.length) + heads + body;
}
function unpack(r, n) {
  const b = Buffer.from(String(r).slice(2), 'hex'), at = i => Number(BigInt('0x' + (b.subarray(i, i + 32).toString('hex') || '0'))), base = at(0) + 32, out = [];
  for (let i = 0; i < n; i++) { const p = base + at(base + 32 * i), q = p + at(p + 32), len = at(q); out.push(at(p) && len ? '0x' + b.subarray(q + 32, q + 32 + len).toString('hex') : null); }
  return out;
}
async function symbols(list) {
  const out = {}, calls = [];
  for (let i = 0; i < list.length; i += GROUP) calls.push(['eth_call', [{ to: MULTI, data: pack(list.slice(i, i + GROUP), '0x95d89b41') }, 'latest']]);
  (await L.batch(calls, { size: 4, workers: 4 })).forEach((r, k) => {
    const part = list.slice(k * GROUP, (k + 1) * GROUP);
    if (r) try { unpack(r, part.length).forEach((v, j) => { out[part[j]] = v ? L.decodeString(v) : null; }); } catch { /* not read */ }
  });
  return out;
}

// ---------------------------------------------------------------- the swarm: everything opened on the chain around its birth
async function blockAt(t, head) {                            // the block of a time; near enough where the blocks are not steady
  const b = await L.call('eth_getBlockByNumber', [L.hex(head), false]);
  let n = head - Math.round((L.int(b.timestamp) - t) / L.NET.sec);
  for (let i = 0; !L.NET.steady && i < 4 && n > 0; i++) { const x = await L.call('eth_getBlockByNumber', [L.hex(n), false]); n -= Math.round((L.int(x.timestamp) - t) / L.NET.sec); }
  return Math.max(1, Math.min(head, n));
}
async function swarm(token, sym, born, deadline, signer, max = 60000) {
  const head = await L.head(), day = Math.round(DAY / L.NET.sec), at = born.block || await blockAt(born.at, head), from = at - day, to = Math.min(head, at + day), first = new Map();
  if (from < L.oldest()) return null;                         // older than what the public nodes keep (Base)
  for (const [pm] of L.vaults()) {
    const span = Number.isFinite(L.NET.span) ? L.NET.span : 1000000, l = await L.logs(from, to, [L.T.INIT_V4], { address: pm, span, workers: 4, deadline, most: max, slim: x => [L.int(x.blockNumber), x.transactionHash, L.unpad(x.topics[2]), L.unpad(x.topics[3])] });
    for (const [b, tx, ...two] of l) for (const c of two) if (/[1-9a-f]/.test(c.slice(2)) && !(first.has(c) && first.get(c)[0] <= b)) first.set(c, [b, tx]);
  }
  const mine = Math.min((first.get(token) || [at])[0], at), names = await symbols([...first.keys()]);
  if (first.size && Object.keys(names).length < first.size * .9) return null;
  let all = [...first].filter(([c]) => c !== token && norm(names[c]) === norm(sym)).map(([c, [b, tx]]) => [c, b, tx]).sort((a, b) => a[1] - b[1]);
  if (all.length && signer) {                               // the same wallet launching it again is a second try, not somebody else with the name
    const by = await L.batch(all.map(x => ['eth_getTransactionByHash', [x[2]]]));
    all = all.filter((x, i) => !by[i] || lc(by[i].from) !== lc(signer));
  }
  const old = all.filter(x => x[1] < mine);
  return { n: all.length + 1, b: old.length, m: old.length ? Math.round((mine - old[0][1]) * L.NET.sec / 60) : 0, l: all.slice(0, 80).map(x => x[0]) };
}

// ---------------------------------------------------------------- the market: who trades with this name now
const link = u => lc(u).replace(/^https?:\/\//, '').replace(/^www\./, '').replace(/^twitter\.com/, 'x.com').replace(/[?#].*$/, '').replace(/\/+$/, '');
async function market(token, sym) {
  const d = await L.fetchJson('https://api.dexscreener.com/latest/dex/search?q=' + encodeURIComponent(norm(sym).length > 1 ? norm(sym) : sym), { timeout: 10000, tries: 2 }), by = {};
  for (const p of (d && d.pairs) || []) {
    if (norm((p.baseToken || {}).symbol) !== norm(sym)) continue;
    const t = lc(p.baseToken.address), o = by[p.chainId + t] || (by[p.chainId + t] = { c: String(p.chainId).slice(0, 20), t, at: 0, mc: 0, liq: 0, v: 0 }), at = Math.round((p.pairCreatedAt || 0) / 1000), i = p.info || {};
    if (at && (!o.at || at < o.at)) o.at = at;
    o.mc = Math.max(o.mc, p.marketCap || p.fdv || 0); o.liq += (p.liquidity || {}).usd || 0; o.v += (p.volume || {}).h24 || 0;
    o.web = o.web || link(((i.websites || [])[0] || {}).url); o.x = o.x || link(((i.socials || []).find(s => s.type === 'twitter') || {}).url);
  }
  return Object.values(by);
}

// ---------------------------------------------------------------- the project: what its own pages say
const UA = 'nexora-research/0.1', ADDR = /0x[0-9a-fA-F]{40}(?![0-9a-fA-F])/g, SOCIAL = /(^|\.)(x\.com|twitter\.com|t\.me|telegram\.me|dexscreener\.com|discord\.(com|gg)|linktr\.ee|github\.com|medium\.com)$/;
const INNER = /^\/(docs?|token|tokenomics|about|faq|whitepaper|contracts?|ca|buy|how|stats|info)\b/i, PAGES = 5, SCRIPTS = 40, BYTES = 9e6;
const privateIp = a => net_.isIP(a) && (/^(0|10|127)\.|^169\.254\.|^192\.168\.|^172\.(1[6-9]|2\d|3[01])\.|^100\.(6[4-9]|[7-9]\d|1[01]\d|12[0-7])\./.test(a) || /^(::1?$|::ffff:|f[cd]|fe[89ab])/i.test(a));
async function open_(url) {                                  // these links are written by strangers: only public names, https
  let u; try { u = new URL(url); } catch { return null; }
  if (u.protocol !== 'https:' || net_.isIP(u.hostname.replace(/^\[|\]$/g, '')) || !/\.[a-z]{2,}$/i.test(u.hostname) || /\.(local|internal|localhost)$/i.test(u.hostname) || u.port) return null;
  const ips = await dns.lookup(u.hostname, { all: true }).catch(() => []);
  return ips.some(x => privateIp(x.address)) ? null : u;
}
async function text(url, max = 1.5e6, hop = 0) {
  const u = await open_(url);
  if (!u || hop > 3) return null;
  try {
    const r = await fetch(u, { headers: { 'user-agent': UA, accept: '*/*' }, redirect: 'manual', signal: AbortSignal.timeout(9000) });
    if (r.status >= 300 && r.status < 400 && r.headers.get('location')) return text(new URL(r.headers.get('location'), u).href, max, hop + 1);
    if (!r.ok || !r.body) return null;
    const parts = []; let n = 0;
    for await (const c of r.body) { parts.push(c); if ((n += c.length) > max) break; }
    return { url: u.href, body: Buffer.concat(parts).toString('utf8') };
  } catch { return null; }
}
const closed = async host => {                               // the site asks robots not to read it
  const r = await text(`https://${host}/robots.txt`, 60000);
  if (!r || /<html/i.test(r.body)) return false;
  let on = false, all = false;
  for (const l of r.body.split('\n').map(x => x.replace(/#.*/, '').trim())) { const m = /^user-agent:\s*(.+)$/i.exec(l); if (m) on = m[1].trim() === '*'; else if (on && /^disallow:\s*\/\s*$/i.test(l)) all = true; else if (on && /^allow:\s*\/\s*$/i.test(l)) all = false; }
  return all;
};
const found = s => new Set((s.match(ADDR) || []).map(lc));
// {read, page: addresses in what people see, code: addresses in the code of the site, tg: addresses in its Telegram channel}
async function project(web, token, sym) {
  const out = { read: 0, page: new Set(), code: new Set(), tg: new Set() };
  let host; try { host = new URL(web).hostname; } catch { return out; }
  if (SOCIAL.test(host) || lc(web).includes(token)) return out;                    // a page somebody else keeps for every token (a launchpad, an explorer) proves nothing
  if (await closed(host)) return { ...out, closed: 1 };
  const home = await text(web);
  if (!home) return out;
  host = new URL(home.url).hostname;
  const near = (h, base) => { try { const u = new URL(h, base); return u.hostname === host || u.hostname === 'docs.' + host.replace(/^www\./, '') ? u : null; } catch { return null; } };
  const mine = u => { const a = lc(u.pathname).split('/').filter(Boolean)[0] || ''; return !!sym && a.replace(/^\$|^%24/, '') === lc(sym).replace(/^\$/, ''); };      // the page with the name of the token ($KIT: /kit, 01/01/2027)
  const links = [...home.body.matchAll(/href="([^"#]+)"/g)].map(m => near(m[1], home.url)).filter(u => u && (mine(u) || INNER.test(u.pathname) || u.hostname !== host));
  const inner = [...new Set([...links.filter(mine), ...links].map(u => u.origin + u.pathname))].slice(0, PAGES);
  const pages = [home, ...(await Promise.all(inner.map(u => text(u)))).filter(Boolean)], js = new Set();
  for (const p of pages) {
    out.read++;
    for (const a of found(p.body.replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, m => { found(m).forEach(x => out.code.add(x)); return ' '; }))) out.page.add(a);
    for (const m of p.body.matchAll(/(?:src|href)="([^"]+\.js(?:\?[^"]*)?)"/g)) { const u = near(m[1], p.url); if (u) js.add(u.href); }
  }
  const tg = [...new Set(pages.flatMap(p => [...p.body.matchAll(/https?:\/\/(?:t|telegram)\.me\/(?:s\/)?([A-Za-z]\w{3,31})\b/g)].map(m => m[1])))].filter(x => !/^(share|joinchat|addstickers|proxy|iv)$/i.test(x)).slice(0, 2);
  let bytes = 0;
  const queue = [...js].slice(0, SCRIPTS);
  await Promise.all([
    ...Array.from({ length: 8 }, async () => { while (queue.length && bytes < BYTES) { const r = await text(queue.shift()); if (r) { bytes += r.body.length; found(r.body).forEach(a => out.code.add(a)); } } }),
    ...tg.map(async n => { const r = await text('https://t.me/s/' + n); if (r) { const own = r.body.replace(/tgme_widget_message_reply[\s\S]*?<\/a>/g, ' '); found(own).forEach(a => out.tg.add(a)); } }),
  ]);
  return out;
}
const OWNER = '0x8da5cb5b';
async function proof(token, sym, web, mint) {
  if (!web) return { no: 'site' };
  const p = await project(web, token, sym);
  if (p.closed) return { no: 'robots' };
  if (!p.read) return { no: 'unread' };
  const how = p.page.has(token) ? 'site' : p.tg.has(token) ? 'telegram' : p.code.has(token) ? 'site' : null;
  if (how) return { own: how };
  const m = mint || {}, f = lc(m.factory), seen = new Set([...p.page, ...p.code, ...p.tg]);
  if (m.signer && seen.has(lc(m.signer))) return { own: 'dev' };
  if (f && seen.has(f)) {                                     // the contract that launched it is in its site: it only counts when it belongs to the wallet that launched the token
    const r = await L.call('eth_call', [{ to: f, data: OWNER }, 'latest']).catch(() => null);
    if (r && r.length >= 66 && L.unpad(r) === lc(m.signer)) return { own: 'launcher' };
  }
  const others = [...p.page, ...p.tg, ...p.code].filter((a, i, l) => l.indexOf(a) === i && a !== token).slice(0, 400), names = others.length ? await symbols(others) : {};
  const named = others.filter(a => norm(names[a]) === norm(sym));
  return named.length ? { other: named.slice(0, 3) } : { no: 'silent' };
}

// ---------------------------------------------------------------- the verdict
// f: {token, chain, swarm: {n, b, m} | null, market: [{c, t, at, mc, liq}] | null, proof: {own} | {other} | {no}}. null = not enough was read to say anything
function verdict(f) {
  const s = f.swarm, p = f.proof || { no: 'unread' }, k = f.market || [], me = k.find(x => x.t === f.token && x.c === f.chain) || {}, near = k.filter(x => x.c === f.chain && x.t !== f.token), old = near.filter(x => x.at && me.at && x.at < me.at && x.liq >= 1000);
  const base = { n: Math.max(s ? s.n : 1, 1), b: s ? s.b : 0, ...(s && s.b ? { m: s.m } : {}) };
  if (p.own) return { v: 'own', how: p.own, ...base };
  if (p.other) return { v: 'copy', of: p.other[0], ...base };
  const big = old.filter(x => x.liq >= WEIGHT && x.mc >= LARGER * (me.mc || 0)).sort((a, b) => b.mc - a.mc)[0];
  if (big) return { v: 'open', of: big.t, ...base };
  if (!s) return f.market ? (old.length ? { v: 'name', ...base } : { v: 'only', ...base }) : null;
  if (s.b && s.n >= MANY) return { v: 'open', ...base };
  return { v: s.b || old.length ? 'name' : s.n > 1 ? 'first' : 'only', ...base };
}
const CODES = { copy: 'IMITATION', open: 'NAME_UNPROVEN' };      // refused for good; under observation until the project shows this contract

// x: {token, sym, born: {block} | {at}, web, mint: {signer, factory, tx}}
async function read(x, deadline) {
  const token = lc(x.token), mint = { ...(x.mint || {}) };
  if (!norm(x.sym)) return null;
  if (mint.tx && !mint.factory) { const t = await L.call('eth_getTransactionByHash', [mint.tx]).catch(() => null); if (t) { mint.factory = lc(t.to); mint.signer = mint.signer || lc(t.from); } }
  const quiet = p => p.catch(e => { if (e && e.soft) throw e; return null; });
  const [s, k, p] = await Promise.all([x.born ? quiet(swarm(token, x.sym, x.born, deadline, mint.signer)) : null, quiet(market(token, x.sym)), quiet(proof(token, x.sym, x.web, mint))]);
  let v = verdict({ token, chain: L.CHAIN, swarm: s, market: k, proof: p });
  if (v && v.v === 'open') {                                 // the site says nothing: CoinGecko lists a contract only after looking at the project ($AGRIPPA, $OFFROUTER)
    const g = await L.fetchJson(`https://api.geckoterminal.com/api/v2/networks/${L.CHAIN}/tokens/${token}`, { timeout: 8000, tries: 3 }).catch(() => undefined);
    if (g === undefined) return null;                        // not answered: nothing is said against it for now
    if ((((g || {}).data || {}).attributes || {}).coingecko_coin_id) v = { ...v, v: 'own', how: 'gecko', of: undefined };
  }
  return v && { ...v, ...(p && p.no ? { no: p.no } : {}), ...(s ? {} : { sw: 0 }), at: Math.round(Date.now() / 1000) };
}

module.exports = { read, verdict, norm, swarm, symbols, market, project, proof, found, pack, unpack, CODES, MANY, LARGER };
