// GET /api/live: the trades of the wallets of the map in the last minutes, read from the chain now (api/_live.cjs). Observation, not a signal.
// The CDN keeps an answer for 3 seconds, so many open pages cost one reading.
const {createStateReader} = require('./_state.cjs');
const {Live} = require('./_live.cjs');
const live = new Live(createStateReader(30000));
module.exports = async (req, res) => {
  if (req.method !== 'GET') { res.setHeader('Allow', 'GET'); return res.status(405).json({error: 'method'}); }
  try {
    const d = await live.read();
    res.setHeader('Cache-Control', 'public, max-age=0, s-maxage=3, stale-while-revalidate=4');
    return res.status(200).json(d);
  } catch (e) {
    res.setHeader('Cache-Control', 'no-store');
    return res.status(503).json({error: 'unread', at: live.last ? live.last.at : null});
  }
};
