'use strict';
// The first place given by hand (30/12/2026, the owner: "você fixa durante um curto período de tempo… Você vai fixar, mas se der merda, você tira"): on the page, the rules of token_gate.released.
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '../scripts/wallets_v3.js'), 'utf8'), py = fs.readFileSync(path.join(__dirname, '../scripts/radar/token_gate.py'), 'utf8');
const fn = n => src.match(new RegExp('^function ' + n + '\\([\\s\\S]*?^}', 'm'))[0];
const page = (first, quotes, top) => new Function('nxV3', 'quotes', 'top', `const nxV3PinOff = new Set(), nxV3Quote = t => quotes[t.full], nxV3Top = () => top.now; ${fn('nxV3Picked')} return nxV3Picked;`)({first, pinS: [86400, .3]}, quotes, top);
const now = Date.now() / 1000, T = {full: '0xa', chain: 'robinhood'}, ok = {priceUsd: 1, buys6h: 3};
const ask = (p, q, top, t = T) => page({'0xa': {at: now - 60, px: 1, ...p}}, {'0xa': q && {...ok, ...q}}, {now: top})(t);

test('the pick has a deadline and no protection', () => {
  assert.equal(ask({}, {}), true);
  assert.equal(ask({at: now - 86401}, {}), false, 'its time is over');
  assert.equal(ask({}, {buys6h: 0}), false, 'hours without a buy');
  assert.equal(ask({}, {priceUsd: .69}), false, 'fell hard since it was picked');
  assert.equal(ask({}, {priceUsd: .75}), true);
  assert.equal(ask({}, {}, null, {...T, hd: {lv: 'alert'}}), false, 'an alert');
  assert.equal(ask({}, {}, {pin: []}), false, 'the robot released it');
  assert.equal(ask({}, {}, {pin: ['0xa']}), true);
  assert.equal(ask({}, {}, {}), true, 'a list written before the robot knew the rule says nothing');
  assert.equal(page({}, {}, {})(T), false);
});
test('released once, it does not come back in the same visit', () => {
  const q = {'0xa': {...ok, buys6h: 0}}, picked = page({'0xa': {at: now, px: 1}}, q, {});
  assert.equal(picked(T), false);
  q['0xa'] = ok;
  assert.equal(picked(T), false);
});
test('one with little trading goes after the others, picked or not, and the numbers are the ones of the robot', () => {
  assert.match(fn('nxV3RadarAll'), /slow \|\| !nxV3Picked/);
  assert.match(py, /PIN_S = 24 \* 3600\nPIN_FALL = 0\.30/);
  assert.match(fs.readFileSync(path.join(__dirname, '../scripts/wallets_v3.py'), 'utf8'), /'pinS': \[PIN_S, PIN_FALL\]/);
});
