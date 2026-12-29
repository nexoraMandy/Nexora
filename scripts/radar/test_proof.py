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

    def test_every_reading_starts_from_a_proven_group(self):
        kept = {**SEED, FAKE_SIDE: {'via': 'usdg', 'from': DEV, 'hop': 1, 'tx': REAL['poison']['transactionHash']}, CASH: {'via': 'usdg', 'from': DEV, 'hop': 1, 'tx': REAL['real']['transactionHash']}}
        e = {'mint': {'signer': DEV, 'block': 1, 'tx': '0x1', 'to': None}, 'deep': {'status': 'CLEAN', 'members': kept, 'linked': 2}}
        with mock.patch.object(token_gate, 'dev_scan', side_effect=RuntimeError('stop')), mock.patch.object(token_gate, 'launches', lambda *a: 0), self.assertRaises(RuntimeError):
            token_gate.dev_check(TOKEN, {}, 9, {'tokens': {TOKEN: e}}, {})
        self.assertEqual((set(e['deep']['members']), e['deep']['linked']), ({DEV, CASH}, 1))
        sold = {'deep': {'status': 'SOLD', 'members': kept}}
        self.assertEqual(proof.clean('base', TOKEN, sold)['deep']['members'], kept)      # what a sale was judged by is not touched
        self.assertEqual(proof.clean('base', TOKEN, {}), {})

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


class SoldForTheDev(unittest.TestCase):
    """Rule 5 of pool_lp.py, with the shape of $MK90: the launch contract takes a sold range out of the pool and hands the money to the dev."""
    LAUNCH, POOL, PM = '0x91121b7c6af1ddeada04923200b5ec86b7ae28e4', '0x' + 'a7' * 32, token_gate.POOL_MANAGER
    WETH = bt.bw.WETH

    def ev(self, by, delta, tx, salt='1'):
        return {'pool': self.POOL, 'by': by, 'lo': 1, 'hi': 2, 'delta': delta, 'salt': salt, 'tx': tx, 'block': 5}

    def pay(self, f, to, tx, v=10 ** 17):
        return {**spoof(self.WETH, f, to, tx), 'data': hex(v)}

    def go(self, ev, logs, receipts=None, group=(DEV, SIDE)):
        ask = lambda chain, lo, head, topics, address=None, **k: [x for x in logs if x['address'] == address and x['topics'][1] == topics[1] and x['topics'][2] in (topics[2] if isinstance(topics[2], list) else [topics[2]])]      # noqa: E731
        with mock.patch.object(rpc, 'logs', ask), mock.patch.object(rpc, 'batch', lambda c, calls, **k: [(receipts or {}).get(p[0], {'logs': []}) for _, p in calls]):
            return pool_lp.auto_sales('base', {'events': ev, 'quote': self.WETH}, {'tx': '0xlaunch', 'signer': DEV, 'block': 1}, set(group), 1, 9, proof.ASSETS['base'])

    def test_counts(self):
        ev = [self.ev(self.LAUNCH, 9, '0xlaunch'), self.ev(self.LAUNCH, -9, '0x1'), self.ev(self.LAUNCH, 3, '0x2', '7'), self.ev(self.LAUNCH, -3, '0x3', '7')]
        got = self.go(ev, [self.pay(self.LAUNCH, DEV, '0x1'), self.pay(self.LAUNCH, DEV, '0x3')])
        self.assertEqual([(g['tx'], g['wallet'], g['by'], g['raw']) for g in got], [('0x1', DEV, self.LAUNCH, str(10 ** 17)), ('0x3', DEV, self.LAUNCH, str(10 ** 17))])

    def test_does_not_count(self):
        out = [self.ev(self.LAUNCH, 9, '0xlaunch'), self.ev(self.LAUNCH, -9, '0x1')]
        other = '0x' + '5' * 40
        self.assertEqual(self.go(out, [self.pay(self.LAUNCH, other, '0x1')]), [])                       # the money went to somebody else ($RUNNER)
        self.assertEqual(self.go(out, [self.pay(self.LAUNCH, DEV, '0x9')]), [])                         # paid in a transaction that took nothing out: fees, a prize
        self.assertEqual(self.go(out, [self.pay(other, DEV, '0x1')]), [])                               # somebody else sends the dev money in it, to make the token look bad
        strange = [self.ev(self.LAUNCH, 9, '0xlaunch'), self.ev(other, 9, '0x0'), self.ev(other, -9, '0x1')]
        self.assertEqual(self.go(strange, [self.pay(other, DEV, '0x1')]), [])                           # a position made by a stranger after the launch
        shared = [self.ev(pool_lp.POSM['base'], 9, '0xlaunch'), self.ev(pool_lp.POSM['base'], -9, '0x1')]
        self.assertEqual(self.go(shared, [self.pay(pool_lp.POSM['base'], DEV, '0x1')]), [])             # the position manager is of everybody
        back = {'0x1': {'logs': [{'topics': [pool_lp.MODIFY, self.POOL, rpc.pad(self.LAUNCH)], 'data': '0x' + '0' * 128 + '0' * 63 + '9' + '0' * 64, 'transactionHash': '0x1', 'blockNumber': '0x5'}]}}
        self.assertEqual(self.go(out, [self.pay(self.LAUNCH, DEV, '0x1')], back), [])                   # the liquidity went to another pool: a graduation

    def test_out_for_good(self):
        top10 = __import__('top10')
        self.assertEqual((top10.rej_kind(['DEV_AUTO_SALE']), top10.case_kind(['DEV_AUTO_SALE'])), ('perm', 'sold'))
        self.assertEqual(pool_lp.gate_check('base', TOKEN, self.POOL, 1, {'lp': {'auto': [1]}}, 9, self.PM, USDC), ['DEV_AUTO_SALE'])


class RobotsOfTheHouse(unittest.TestCase):
    """Rule 6 of pool_lp.py, 29/12/2026: $RUNNER, $FROSH and $MCAT, most of the trades made by the contract that launched the token."""
    LAUNCH, POOL, PM = '0x445fa7a1c9feb9ffc5cc11469b9f3e96f80ca6ca', '0x' + '63' * 32, '0x' + '9' * 40
    CODE = '0x' + '60' * 80

    def go(self, trades, born=True, code=None):
        """trades = [(who, bought?)]"""
        rows, swaps = [], []
        for i, (w, buy) in enumerate(trades):
            h = hex(i + 1)
            swaps.append({'transactionHash': h})
            rows.append({'transactionHash': h, 'topics': [rpc.TRANSFER, rpc.pad(self.PM if buy else w), rpc.pad(w if buy else self.PM)], 'data': hex(10 ** 18)})
        logs = lambda c, lo, hi, topics, address=None, **k: swaps if address == self.PM else rows      # noqa: E731
        launch = {'logs': [{'topics': [rpc.TRANSFER, rpc.pad(self.PM), rpc.pad(self.LAUNCH if born else DEV)], 'data': '0x1'}]}
        batch = lambda c, calls, **k: [launch if m == 'eth_getTransactionReceipt' else (code or {}).get(p[0], self.CODE) for m, p in calls]      # noqa: E731
        with mock.patch.object(rpc, 'logs', logs), mock.patch.object(rpc, 'batch', batch):
            c = pool_lp.crowd('robinhood', TOKEN, self.POOL, {'block': 1, 'tx': '0xlaunch'}, 10 ** 7, self.PM)
        return c, pool_lp.house(c)

    def test_house(self):
        people = [('0x' + f'{i:040x}', i % 2) for i in range(1, 11)]
        robot = [(self.LAUNCH, i % 2) for i in range(20)]
        c, out = self.go(robot + people)
        self.assertEqual((c['n'], c['h'], c['hb'], c['p'], c['a'], out), (30, 20, 10, 10, self.LAUNCH, True))
        self.assertFalse(self.go(robot + people, born=False)[1])                            # a robot of somebody else cannot take a token out
        self.assertFalse(self.go([(self.LAUNCH, 1)] * 20 + people)[1])                      # it only buys (a buyback): not a market made by itself
        self.assertFalse(self.go(robot[:9] + people)[1])                                    # too few trades to say
        self.assertFalse(self.go(robot + people, code={self.LAUNCH: '0xef0100' + '7' * 40})[1])      # a wallet, not a contract
        self.assertFalse(self.go(robot + people * 3)[1])                                    # less than half: people trade it
        self.assertEqual(c['w'], 1)                                                         # older than the three days that were counted

    def own(self, swaps, kept=None, code=None):
        """rule 7: swaps = {contract: [what it got (+) or gave (-) of the token]}; kept = {who: parts of a thousand of the supply after the launch}"""
        w = lambda v: f'{v % (1 << 256):064x}'      # noqa: E731
        kept = {self.LAUNCH: 170, **(kept or {})}
        launch = {'logs': [{'address': TOKEN, 'topics': [rpc.TRANSFER, rpc.pad(a), rpc.pad(b)], 'data': hex(v * 10 ** 18)} for a, b, v in
                           [(pool_lp.NATIVE, self.PM, 1000)] + [(self.PM, a, v) for a, v in kept.items()]]}
        logs = lambda c, lo, hi, topics, address=None, **k: [{'topics': topics, 'transactionHash': '0x' + str(i), 'blockNumber': hex(i + 1),      # noqa: E731
                                                              'data': '0x' + w(-1) + w(v * 10 ** 18)} for i, v in enumerate(swaps.get(rpc.unpad(topics[2]), []))]
        batch = lambda c, calls, **k: [launch if m == 'eth_getTransactionReceipt' else (code or {}).get(p[0], self.CODE) for m, p in calls]      # noqa: E731
        with mock.patch.object(rpc, 'logs', logs), mock.patch.object(rpc, 'batch', batch):
            c = pool_lp.own_trades('robinhood', TOKEN, pool_lp.NATIVE, self.POOL, {'block': 1, 'tx': '0xlaunch'}, 10 ** 7, self.PM)
        return c, pool_lp.sold_own(c)

    def test_sold_more_than_it_bought(self):
        top10, other = __import__('top10'), '0x' + '5' * 40
        c, out = self.own({self.LAUNCH: [100, -120, -60], other: [-40]}, {other: 30})
        self.assertEqual((c['got'], c['buy'], c['sell'], out), (.2, .1, .22, True))
        self.assertEqual((c['own'][self.LAUNCH], c['own'][other]), ([.1, .18, '0x2', 3], [0, .04, '0x0', 1]))
        self.assertFalse(self.own({self.LAUNCH: [100, -105]})[1])                            # as much as it bought: a market made, rule 6
        self.assertFalse(self.own({self.LAUNCH: [100, -40]})[1])
        self.assertEqual(self.own({other: [-300]}), ({}, False))                            # it got nothing in the launch: a stranger
        self.assertEqual(self.own({self.LAUNCH: [-90]}, code={self.LAUNCH: '0x'})[0], {})   # a wallet, not a contract
        self.assertEqual(pool_lp.own_trades('robinhood', TOKEN, pool_lp.NATIVE, '0x' + '1' * 40, {'block': 1, 'tx': '0x'}, 9, self.PM), {})
        self.assertEqual((top10.rej_kind(['HOUSE_SOLD', 'HOUSE_BOTS']), top10.case_kind(['HOUSE_SOLD'])), ('perm', 'side'))
        self.assertEqual(pool_lp.gate_check('robinhood', TOKEN, self.POOL, 1, {'lp': {'own': c}}, 9, self.PM, USDC), ['HOUSE_SOLD'])      # once is for good

    def test_may_come_back(self):
        top10 = __import__('top10')
        self.assertEqual((top10.rej_kind(['HOUSE_BOTS']), top10.rej_kind(['FELL_SINCE_FOUND'])), ('mkt', 'mkt'))


class FellSinceFound(unittest.TestCase):
    def test_fell(self):
        th = json.loads((Path(proof.__file__).resolve().parents[2] / 'risk-intelligence/policy.json').read_text())['thresholds']
        fell = lambda **k: token_gate.fell_since_found({'found': 4.063e-5, 'people': 35, **k}, th)      # noqa: E731
        self.assertTrue(fell(priceUsd=1.169e-5))                                              # $RUNNER on 29/12/2026: -71%, 35 people in three days
        self.assertFalse(fell(priceUsd=1.3e-5))                                             # -68%
        self.assertFalse(fell(priceUsd=1.169e-5, people=189))                               # $KOMP: as far down, and people are there
        self.assertFalse(fell(priceUsd=1.169e-5, people=None))                              # nobody counted them yet: not judged
        self.assertTrue(fell(priceUsd=1.5e-5, foundOut=True)); self.assertFalse(fell(priceUsd=1.7e-5, foundOut=True))      # it comes back when a part is recovered
        self.assertFalse(token_gate.fell_since_found({'priceUsd': 1}, th))
        w = {'ip': 2, 'why': ['FELL_SINCE_FOUND'], 'e': {'lp': {'crowd': {'p': 7}}}}
        self.assertEqual(token_gate.found_of(w), {'found': 2, 'foundOut': True, 'people': 7})
        self.assertEqual(token_gate.found_of({}), {'found': None, 'foundOut': False, 'people': None})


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
