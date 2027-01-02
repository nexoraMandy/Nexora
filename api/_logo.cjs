// The picture a project gave its token on DEX Screener (owner, 26/12/2026: "o logo de cada token dentro da bolha").
// The project chooses the picture, so three rules: only tokens of the site get one (api/logo.js), the browser always asks our
// own server (never a third party), and a bad picture is taken out by putting the token in _logo_block.json.
const {canon} = require('./_addr.cjs');
const BLOCK = new Set(require('./_logo_block.json').map(canon));
const ID = /^[A-Za-z0-9_-]{6,64}$/;
// https://cdn.dexscreener.com/cms/images/<id>?width=… → <id> (any other address: no picture)
function logoId(url, address) {
  if (typeof url !== 'string' || BLOCK.has(canon(address))) return null;
  const m = /^https:\/\/cdn\.dexscreener\.com\/cms\/images\/([^/?#]+)(?:[?#]|$)/.exec(url);
  return m && ID.test(m[1]) ? m[1] : null;
}
const logoUrl = (id, px, type) => 'https://cdn.dexscreener.com/cms/images/' + id + '?width=' + px + '&height=' + px + '&fit=crop&quality=90&format=' + type;
module.exports = {logoId, logoUrl, BLOCK, ID};
