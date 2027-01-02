// An address of any network of the site (01/01/2027, when Solana came in). The EVM ones are 0x + 40 digits and are kept in small letters; the ones of Solana are base58,
// where A and a are two different letters: canon() is the only place that decides whether an address may be lowered.
const B58 = '[1-9A-HJ-NP-Za-km-z]';
const ADDR = new RegExp('^(?:0x[0-9a-f]{40}|' + B58 + '{32,44})$');
const POOL = new RegExp('^(?:0x(?:[0-9a-f]{40}|[0-9a-f]{64})|' + B58 + '{32,44})$');
const TX = new RegExp('^(?:0x[0-9a-f]{64}|' + B58 + '{80,90})$');
const canon = a => { const s = String(a ?? ''); return /^0x/i.test(s) ? s.toLowerCase() : s; };
const isSol = a => typeof a === 'string' && !a.startsWith('0x') && ADDR.test(a);
module.exports = {ADDR, POOL, TX, canon, isSol};
