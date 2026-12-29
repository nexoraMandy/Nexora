// The pieces of the real site used by the film: the page of $STAFFA
const STAFFA = '0xa27fcf47e2fbf82c342f10ce57de7dee3c6bcccc';
const tab = n => X => X.js(n => { const b = [...document.querySelectorAll('.fig button')].find(e => e.textContent.trim() === n && e.offsetParent); if (!b) throw Error('no tab ' + n); b.click(); }, n);
module.exports = {
  sth: {dur: 1.2, url: '/t/' + STAFFA, open: async X => { await tab('THESIS')(X); await X.adv(2500); }},
  spr: {dur: 1.2, url: '/t/' + STAFFA, open: async X => { await tab('PRICE')(X); await X.adv(2500); }},
  srf: {dur: 1.2, url: '/t/' + STAFFA, open: async X => { await tab('RED FLAG')(X); await X.adv(2500); }},
};
