// A token leaves the page as soon as the server's list says so, or stops saying it is there (28/12/2026: $SUMI, refused by the Ink robot, still read PASSED with a buy
// button; and with the robot stopped, $IHG, a red flag, passed again).
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '../scripts/wallets_v3.js'), 'utf8');
const fn = n => src.match(new RegExp('^function ' + n + '\\([\\s\\S]*?^}', 'm'))[0];
const load = lists => new Function('nxV3', 'lists', `const nxV3RejSeen = {}, nxV3RejCodes = {}; const nxV3Base = c => lists[c], nxV3Top = () => lists.robinhood, nxV3LiveFail = () => "", nxV3Quote = () => ({}), nxV3Vetoed = () => false;
  ${fn('nxV3Rej')} ${fn('nxV3Unseen')} ${fn('nxV3BaseOk')} return {rej: nxV3Rej, unseen: nxV3Unseen, ok: nxV3BaseOk};`)({top10: 1, rejOn: 1}, lists);
const at = Date.now() / 1000, ink = o => ({id: 'x', chain: 'ink', dpb: 1, bl: 0, krf: at, ...o});
test('not on a fresh list and not rejected: nobody vouches for it', () => {
  const p = load({ink: {at}, robinhood: {at}});
  assert.equal(p.unseen(ink()), true);
  assert.equal(p.unseen(ink({bl: 1})), false);
  assert.equal(p.unseen(ink({kr: {rk: 'mkt'}})), false);
  assert.equal(p.unseen({chain: 'robinhood', dp: 1, kl: 0}), true);
  assert.equal(p.unseen({chain: 'robinhood', dp: 1, kl: 1}), false);
  assert.equal(p.unseen({chain: 'robinhood'}), false);      // of the galaxies only: it never was on the list
});
test('the robot stopped: what is out for good stays out, the rest follows the live quote', () => {
  const p = load({ink: null, robinhood: null}), bad = ink({kr: {rk: 'perm', why: ['SITE_GONE'], rj: 1}});
  assert.equal(p.rej(bad).k, 'perm'); assert.equal(p.ok(bad), false);
  assert.equal(p.rej(ink({kr: {rk: 'mkt'}})), null);
  assert.equal(p.unseen(ink()), false); assert.equal(p.ok(ink()), true);
});
