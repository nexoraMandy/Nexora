"""No wallet is linked to the dev without a proof (proof.py), with the real transactions of the attack on $HYDRA of 22/12/2026. python3 -m unittest scripts/radar/test_proof.py"""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))
import base_map  # noqa: E402   (first: it sets the engines for Base)
import deep_dev  # noqa: E402
import dev_map  # noqa: E402
import pool_lp  # noqa: E402
import proof  # noqa: E402
import rpc  # noqa: E402
import token_gate  # noqa: E402
import watch  # noqa: E402

bt = base_map.bt
REAL = json.loads((Path(__file__).parents[2] / 'risk-intelligence/poison-hydra.json').read_text())
DEV, TOKEN, ANTC = '0x148cabc4f32283f4e844d29dead2de4613db5b16', '0xb20000000000000000000065ed91aad9b9c8a833', '0xb20000000000000000000016e38fd364d271ba28'
SIDE, FAKE_SIDE = '0x4d6155e119415af4b61b4356c04d2befb13fe9e9', '0x4d61062862cfa6f5159108037df0f8e2eb38e9e9'      # the one he paid, and the copy
CASH, QCASH = '0xf8dc4f7cad2b8cf9b36e987fd9e3f789832d20ae', '0x075de1936ad633bd5139d8898e24584da43a1263'
USDC, FACTORY = bt.bw.USDC, '0x006da367654a487bb277fe25ff54f0fe0f741377'
LOGS = [lg for r in REAL.values() for lg in r['logs']]
SEED = {DEV: {'via': 'seed', 'hop': 0}}


def node(chain, method, params, **_):
    """The chain, with only the transactions of the example."""
    assert method == 'eth_getLogs', method
    q = params[0]
    fits = lambda lg: lg['address'].lower() == q['address'] and int(q['fromBlock'], 16) <= int(lg['blockNumber'], 16) <= int(q['toBlock'], 16) and all(      # noqa: E731
        w is None or i < len(lg['topics']) and lg['topics'][i] in (w if isinstance(w, list) else [w]) for i, w in enumerate(q['topics']))
    return [lg for lg in LOGS if fits(lg)]


def batch(chain, calls, **_):
    by = {r['transactionHash']: r for r in REAL.values()}
    return [by.get(p[0]) if m == 'eth_getTransactionReceipt' else None for m, p in calls]


def spoof(token, f, t, tx='0xbad', block=73_623_000):
    return {'address': token, 'topics': [rpc.TRANSFER, rpc.pad(f), rpc.pad(t)], 'data': '0x' + '0' * 64, 'blockNumber': hex(block), 'logIndex': '0x1', 'transactionHash': tx}


class Example(unittest.TestCase):
    def setUp(self):
        self.p = [mock.patch.object(rpc, 'call', node), mock.patch.object(rpc, 'batch', batch), mock.patch.object(bt, 'clock', lambda: {'head': 73_700_000, 'ts': 0, 'oldest': 0}),
                  mock.patch.object(deep_dev, '_kinds', lambda a: {x: 'eoa' for x in a}), mock.patch.object(deep_dev, '_nonces', lambda a: {x: 1 for x in a}), mock.patch.object(bt, 'KEEP_FROM', 10 ** 9)]
        [x.start() for x in self.p]
        self.addCleanup(lambda: [x.stop() for x in self.p])


class Empty(Example):
    def test_what_is_empty(self):
        zero = [lg for lg in REAL['poison']['logs'] if lg['address'].lower() == USDC][0]
        self.assertTrue(rpc.empty(zero))
        self.assertTrue(rpc.empty({**zero, 'data': '0x'}))
        self.assertFalse(rpc.empty(REAL['five']['logs'][0]))
        self.assertFalse(rpc.empty({**zero, 'topics': zero['topics'] + ['0x' + '0' * 64]}))      # an NFT: its number is a topic, and the data is always empty
        self.assertFalse(rpc.empty({**zero, 'topics': ['0xother'] + zero['topics'][1:]}))

    def test_never_comes_out_of_the_reader(self):
        got = rpc.logs('base', 72_821_000, 73_700_000, [rpc.TRANSFER, rpc.pad(DEV)], address=USDC)
        self.assertEqual({rpc.unpad(lg['topics'][2]) for lg in got}, {SIDE, CASH})
        slim = rpc.logs('base', 72_821_000, 73_700_000, [rpc.TRANSFER, rpc.pad(DEV)], address=USDC, slim=lambda lg: rpc.unpad(lg['topics'][2]))
        self.assertEqual(set(slim), {SIDE, CASH})

    def test_nor_out_of_what_was_kept_on_disk_before(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(bt, 'LOGS_DIR', Path(d)):
            topics = [rpc.TRANSFER, rpc.pad(DEV)]
            name = bt.hashlib.sha256(json.dumps([USDC, topics]).encode()).hexdigest()[:32]
            (Path(d) / f'{name}.json').write_text(json.dumps({'lo': 0, 'hi': 73_690_000, 'logs': [spoof(USDC, DEV, FAKE_SIDE)]}))
            self.assertEqual(bt.kept_logs(0, 73_700_000, topics, USDC, 50_000), [])


class Links(Example):
    def test_only_who_was_paid_is_linked(self):
        got = deep_dev.erc20_funding(dict(SEED), 72_821_000, 73_700_000, set(), quote=ANTC)
        self.assertEqual({a: m['via'] for a, m in got.items()}, {SIDE: 'usdg', CASH: 'usdg', QCASH: 'quote'})      # and the US$ 4 051 of the fees, paid in ANTc

    def test_a_link_kept_from_before_is_asked_for_its_proof(self):
        fake = {'via': 'usdg', 'from': DEV, 'hop': 1, 'tx': REAL['poison']['transactionHash'], 'block': 1}      # the fake token of that transaction gives it 5: it is not a known money
        kid = {'via': 'token', 'from': FAKE_SIDE, 'hop': 2, 'tx': REAL['side']['transactionHash'], 'block': 1}
        kept = {**SEED, FAKE_SIDE: fake, '0x' + '9' * 40: kid, CASH: {'via': 'usdg', 'from': DEV, 'hop': 1, 'tx': REAL['real']['transactionHash'], 'block': 1},
                SIDE: {'via': 'token', 'from': DEV, 'hop': 1, 'tx': REAL['side']['transactionHash'], 'block': 1}}
        got = deep_dev.pruned(kept, TOKEN)
        self.assertEqual(set(got), {DEV, CASH, SIDE})
        self.assertEqual((got[CASH]['ok'], got[SIDE]['ok']), (1, 1))
        with mock.patch.object(rpc, 'batch', side_effect=AssertionError('a proven link is not asked again')):
            self.assertEqual(proof.proven('base', TOKEN, got), got)

    def test_not_read_is_neither_true_nor_false(self):
        kept = {**SEED, CASH: {'via': 'usdg', 'from': DEV, 'hop': 1, 'tx': '0xunread'}}
        got = proof.proven('base', TOKEN, kept)
        self.assertEqual((set(got), got[CASH].get('ok')), ({DEV, CASH}, None))

    def test_money_of_another_wallet_is_no_proof(self):
        kept = {**SEED, CASH: {'via': 'usdg', 'from': SIDE, 'hop': 1, 'tx': REAL['real']['transactionHash']}}
        self.assertEqual(set(proof.proven('base', TOKEN, kept)), {DEV})

    def test_the_reading_of_every_robot(self):
        good = {CASH: {'via': 'usdg', 'from': DEV, 'tx': REAL['real']['transactionHash'], 'ok': 1}}
        bad = {FAKE_SIDE: {'via': 'usdg', 'from': DEV, 'tx': REAL['poison']['transactionHash'], 'ok': 1}}      # whatever it says of itself
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / 'radar').mkdir()
            (Path(d) / 'radar/base_work.json').write_text(json.dumps({'tokens': {TOKEN: {'row': {'symbol': 'HYDRA'}, 'e': {'deep': {'members': {**SEED, **good, **bad}}}}}}))
            self.assertEqual(proof.audit(d), ([('base', 'HYDRA', TOKEN, FAKE_SIDE, 'usdg', True)], 2))
            old = {FAKE_SIDE: {k: v for k, v in bad[FAKE_SIDE].items() if k != 'ok'}}      # left by a reading of before: said, and it does not turn the run red
            (Path(d) / 'radar/base_work.json').write_text(json.dumps({'tokens': {TOKEN: {'row': {'symbol': 'HYDRA'}, 'e': {'deep': {'members': {**SEED, **old}}}}}}))
            self.assertEqual(proof.audit(d), ([('base', 'HYDRA', TOKEN, FAKE_SIDE, 'usdg', False)], 1))

    def test_the_maps_that_go_out_with_the_site(self):
        for f in sorted((Path(__file__).parents[2] / 'data').glob('nexora_dev_maps*.json')):
            for m in json.loads(f.read_text())['tokens'].values():
                self.assertEqual(proof.shown(m), [], (f.name, m.get('sym')))

    def test_what_a_map_cannot_say(self):
        m = {'side': [{'a': SIDE}, {'a': FAKE_SIDE}, {'a': CASH}], 'events': [{'k': 'launch', 'a': FACTORY, 'pct': None}, {'k': 'usdg_out', 'a': FAKE_SIDE, 'amt': 0}, {'k': 'usdg_out', 'a': SIDE, 'amt': 5.0},
                                                                             {'k': 'fee', 'a': FACTORY, 'pct': 2.2}]}
        self.assertEqual(sorted(how for _, how in proof.shown(m)), ['copy of ' + min(SIDE, FAKE_SIDE), 'nothing went: usdg_out'])
        self.assertEqual(proof.shown({}), [])


class NobodySoldForHim(Example):
    """The worst of it: an empty transfer of the token "by the dev", put in a transaction with a swap, was a sale by the dev, and the token was out for good."""
    SWAP = {'transactionHash': '0xbad', 'logs': [{'address': token_gate.POOL_MANAGER, 'topics': [next(iter(token_gate.SWAPS))], 'data': '0x'}]}

    def setUp(self):
        super().setUp()
        for p in (mock.patch.object(sys.modules[__name__], 'LOGS', LOGS + [spoof(TOKEN, DEV, FAKE_SIDE), spoof(TOKEN, SIDE, FAKE_SIDE, block=73_640_000)]),
                  mock.patch.object(rpc, 'batch', lambda c, calls, **k: [self.SWAP if p[0] == '0xbad' else r for (m, p), r in zip(calls, batch(c, calls))])):
            p.start()
            self.addCleanup(p.stop)

    def test_the_filter(self):
        with mock.patch.object(token_gate, '_code_kind', lambda a: {x: 'eoa' for x in a}):
            got = token_gate.dev_scan(TOKEN, 72_821_000, 73_700_000, {DEV})
        self.assertEqual((got['sold'], set(got['cluster'])), ([], {DEV, SIDE}))

    def test_the_side_wallets(self):
        logs = bt.member_logs(TOKEN, {DEV, SIDE}, 72_821_000, 73_700_000)
        members = {**SEED, SIDE: {'via': 'usdg', 'from': DEV, 'hop': 1}}
        self.assertEqual(deep_dev.sales(members, logs, None, set()), [])
        self.assertEqual(deep_dev.follow_tokens(members, logs, set()), {})

    def test_the_live_watch(self):
        with mock.patch.object(watch.pool_lp, 'new_removals', lambda *a: []):
            self.assertEqual(watch.side_sales('base', [{'token': TOKEN, 'members': [DEV, SIDE], 'dev': DEV}], {}, set(), 72_821_000, 73_700_000, 50_000, watch.QUOTES['base']), [])

    def test_paid_with_nothing_is_not_paid(self):
        self.assertFalse(token_gate._sold_in({'logs': [spoof(USDC, CASH, DEV)]}, DEV))
        self.assertTrue(token_gate._sold_in({'logs': [{**spoof(USDC, CASH, DEV), 'data': '0x5'}]}, DEV))


class Copies(unittest.TestCase):
    def test_alike(self):
        self.assertTrue(proof.alike(SIDE, FAKE_SIDE))
        self.assertFalse(proof.alike(SIDE, SIDE))
        self.assertFalse(proof.alike(SIDE, CASH))
        self.assertEqual(proof.copies({SIDE: 5, FAKE_SIDE: .00005, CASH: 1}), {FAKE_SIDE})

    def test_who_drops_crumbs_did_not_fund_the_dev(self):
        payer, copy, kid = '0xabc1' + '1' * 32 + 'beef', '0xabc2' + '2' * 32 + 'beef', '0x' + '7' * 40
        rows = [[1, payer, DEV, hex(10 ** 16), '0x1'], [2, copy, DEV, hex(2 * 10 ** 13), '0x2'], [3, copy, kid, hex(10 ** 16), '0x3']]
        with mock.patch.object(deep_dev, '_kinds', lambda a: {x: 'eoa' for x in a}), mock.patch.object(deep_dev, '_nonces', lambda a: {x: 1 for x in a}):
            self.assertEqual({a: m['via'] for a, m in deep_dev.eth_cluster({DEV: 0}, DEV, rows, set())[0].items()}, {DEV: 'seed', payer: 'funder'})

    def test_crumbs_leave_the_map(self):
        ev = [{'k': 'usdg_out', 'a': SIDE, 'amt': 5.0, 'asset': 'USDC'}, {'k': 'usdg_in', 'a': FAKE_SIDE, 'amt': .00005, 'asset': 'USDC'}, {'k': 'usdg_in', 'a': FAKE_SIDE, 'amt': 1.0, 'asset': 'USDC'},
              {'k': 'usdg_in', 'a': CASH, 'amt': 1.0, 'asset': 'USDC'}, {'k': 'usdg_in', 'a': QCASH, 'amt': .001, 'asset': 'USDC'}, {'k': 'eth_in', 'a': CASH, 'eth': .02}, {'k': 'fee', 'a': FACTORY, 'amt': 26.7}]
        self.assertEqual(dev_map.drop_crumbs([{'k': 'swap_in', 'a': SIDE, 'amt': 0.0}, {'k': 'launch', 'a': SIDE, 'eth': 0.0, 'pct': None}]), ([{'k': 'launch', 'a': SIDE, 'eth': 0.0, 'pct': None}], 1))
        kept, n = dev_map.drop_crumbs(ev)
        self.assertEqual((n, kept), (3, [ev[0], ev[3], ev[5], ev[6]]))


class Money(unittest.TestCase):
    def test_the_coin_of_the_pool(self):
        self.assertEqual(deep_dev.quote_of({'lp': {'q': ANTC}}), ANTC)
        for q in (None, pool_lp.NATIVE, USDC, bt.bw.WETH):
            self.assertIsNone(deep_dev.quote_of({'lp': {'q': q}}))
        self.assertIsNone(deep_dev.quote_of({}))

    def test_fees_are_said(self):
        self.assertTrue(dev_map._fees(REAL['fee'], FACTORY, ANTC))
        self.assertTrue(dev_map._fees(REAL['fee'], FACTORY, TOKEN))
        self.assertFalse(dev_map._fees(REAL['real'], FACTORY, ANTC))
        out = {'topics': [pool_lp.MODIFY, '0x' + '1' * 64, rpc.pad(FACTORY)], 'data': '0x' + '0' * 128 + 'f' * 64 + '0' * 64, 'transactionHash': '0x1', 'blockNumber': '0x1', 'address': token_gate.POOL_MANAGER}
        self.assertFalse(dev_map._fees({'logs': [out] + REAL['fee']['logs']}, FACTORY, ANTC))      # liquidity taken out is not a fee


if __name__ == '__main__':
    unittest.main()
