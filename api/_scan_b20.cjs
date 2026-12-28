'use strict';
// B20, the native token standard of Base (address 0xb2000…, 28/12/2026). There is no code to audit: what the issuer can do is in the
// roles and policies of the token (docs.base.org/specifications/b20), and GoPlus does not read them, so such a token could never be
// checked. Read on chain here: who holds each role, whether an administrator can still give one, the lists that block transfers and
// what is paused. A token made with no administrator can never get one: nobody can mint, pause, block or seize, for good.
const L = require('./_scan_lib.cjs');

const FACTORY = '0xb20f000000000000000000000000000000000000';
const T_CREATED = '0xfd9bf2730513a1709722ff379a0844dfd8f997d600693c2bcc659e188bbdba0d';
const T_GRANTED = '0x2f8788117e7eff1d82e926ec794901d17c78024a50270940304540a733656f0d';
const T_REVOKED = '0xf6391f5c32d9c69d2a47ea670b442974b53935d1edc7fd64eb21e047a839171b';
const T_ROLE_ADMIN = '0xbd79b86ffe0ab8e8776151514217cd7cacd52c909f66475c3af44e129f0b00ff';
const ADMIN = '0x' + '0'.repeat(64);
const ROLES = {
  [ADMIN]: 'admin',
  '0x154c00819833dac601ee5ddded6fda79d9d8b506b911b3dbd54cdb95fe6c3686': 'mint',
  '0x139c2898040ef16910dc9f44dc697df79363da767d8bc92f2e310312b816e46d': 'pause',
  '0x3469b8b0d89e9604f8510ed143f74a8336d22955d4f83e23bf53d9414e27f432': 'seize',
  '0x7408fdc0d31c7bcb349eab611f5d1168acd4303574993f8cdc98b1cd18c41cae': 'burn_blocked',
};
// METADATA (name, logo), BURN (own balance) and OPERATOR (display multiplier) cannot hurt a holder
const HARMLESS = new Set(['0x6bd6b5318a46e5fff572d5e4258a20774aab40cc35ac7680654b9081fcc82f80', '0xe97b137254058bd94f28d2f3eb79e2d34074ffb488d042e3bc958e0a57d2fa22',
  '0x97667070c54ef182b0f5858b034beac1b6f3089aa2d3188bb1e8929f4fa9b929']);
const POLICIES = [      // transfer: sender, receiver, executor. 0 = everybody can
  '0xb81736c875ab819dd97f59f2a6542cfb731ad52b4ae15a6f24df2fb02b0327f5',
  '0x8a4b3fa2d8b921852bc0089c6ef0958aa6961897be36fd731330fe2cd23f8363',
  '0x10be5173aff2a44e748bd9acd8b19fe34689581398a9db7ba2fb671e786ff7d8',
];
const PAUSED = '0xde9997e3', POLICY = '0xdb3de624', HAS_ROLE = '0x91d14854';

const is = address => L.CHAIN === 'base' && /^0xb2000000000000000000/.test(address);

// Who holds what, from the grants and revocations in order. Pure (tested).
function holders(rows) {
  const by = {};
  for (const lg of rows.slice().sort((a, b) => L.int(a.blockNumber) - L.int(b.blockNumber) || L.int(a.logIndex) - L.int(b.logIndex))) {
    const role = lg.topics[1], who = L.unpad(lg.topics[2]), set = by[role] || (by[role] = new Set());
    if (lg.topics[0] === T_GRANTED) set.add(who); else set.delete(who);
  }
  return by;
}

// {powers: {admin: [address], ...}, lists, paused} or null when it could not be read whole (never "clean" by lack of an answer).
// born: the block where the token appeared, 'old' when that is before what the nodes keep (_scan_sends.born)
async function read(token, born, deadline, memo) {
  if (typeof born !== 'number') return null;                        // older than the logs: a role given then would not be seen
  const head = await L.head();
  const made = await L.logs(born, born, [T_CREATED, L.pad(token)], { address: FACTORY, deadline, memo });
  if (made.length !== 1) return null;                               // without the birth in sight, the history is not whole
  const rows = await L.logs(L.int(made[0].blockNumber), head, [[T_GRANTED, T_REVOKED, T_ROLE_ADMIN]], { address: token, deadline, memo });
  const by = holders(rows.filter(r => r.topics[0] !== T_ROLE_ADMIN)), ask = [], moved = rows.some(r => r.topics[0] === T_ROLE_ADMIN);
  for (const [role, set] of Object.entries(by)) for (const who of set) ask.push([role, who]);
  const call = data => ['eth_call', [{ to: token, data }, 'latest']];
  const res = await L.batch([call(PAUSED), ...POLICIES.map(p => call(POLICY + p.slice(2))),
    ...ask.map(([role, who]) => call(HAS_ROLE + role.slice(2) + L.pad(who).slice(2)))], { workers: 2 });
  if (res.some(r => !r || r.length < 66)) return null;
  const powers = {};
  ask.forEach(([role, who], i) => {
    if (L.big(res[4 + i]) !== 1n) return;
    // a role that is not one of the standard gives other roles only when it was made the administrator of one (RoleAdminChanged)
    const name = ROLES[role] || (moved ? 'other' : HARMLESS.has(role) ? null : 'other');
    if (name) (powers[name] || (powers[name] = [])).push(who);
  });
  return { powers, lists: res.slice(1, 4).filter(r => L.big(r) !== 0n).length, paused: L.int('0x' + res[0].slice(66, 130)) };
}

// Any of these and the token does not pass: somebody can stop the holders from selling, or make more of it.
function reasons(b) {
  const p = b.powers, out = [];
  if (Object.keys(p).length || b.lists || b.paused) out.push('ISSUER_POWERS');
  return out;
}

module.exports = { is, read, reasons, holders, ROLES, T_GRANTED, T_REVOKED, T_ROLE_ADMIN, T_CREATED, FACTORY };
