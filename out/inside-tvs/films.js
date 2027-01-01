// The three films. tv = which screen it enters; Tin / Tout = seconds of the flight in and of the way back; run = what the real server answered (data/); base = the real moment that the page is living.
const D = __dirname + '/data/', RUBBO = 'cb43842eb69e';
module.exports = {
  1: {tv: 1, Tin: 4, Tout: 3.5, run: D + 'now.json.gz', base: r => r.tv[0][0] + 12000},
  2: {tv: 2, Tin: 4, Tout: 3.5, pre: 7, run: __dirname + '/../live-tvs-video/data/run.json.gz', base: (r, e) => e === 'out' ? r.full[RUBBO].doneAt + 1500 : r.full[RUBBO].startedAt + 5200},
  3: {tv: 4, rob: 'base', Tin: 4, Tout: 3.5, run: D + 'now.json.gz', base: r => r.tv[0][0] + 12000},
};
