"""python3 -m unittest scripts/radar/test_base.py   (on its own: base_tokens.py sets the Base constants in the shared engines)"""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))
import base_active  # noqa: E402
import base_tokens as bt  # noqa: E402
import base_wallets as bw  # noqa: E402
import base_live  # noqa: E402
import base_map  # noqa: E402
import b20  # noqa: E402

POLICY = json.loads((bt.ROOT / 'risk-intelligence/policy.json').read_text())
A = '0x' + 'a' * 40


class Groups(unittest.TestCase):
    def test_same_tokens_is_one_group(self):
        same = {f't{i}' for i in range(10)}
        g = base_active.groups([{'address': a} for a in 'abc'], {'a': same, 'b': same | {'x'}, 'c': {f'u{i}' for i in range(10)}})
        self.assertEqual(g['a'], g['b'])
        self.assertNotEqual(g['a'], g['c'])

    def test_few_tokens_in_common_is_not_a_group(self):
        g = base_active.groups([{'address': a} for a in 'ab'], {'a': {'1', '2', '3'}, 'b': {'1', '2', '3'}})
        self.assertNotEqual(g['a'], g['b'])


class Nonce(unittest.TestCase):
    def ask(self, txs):
        def call(_c, method, params):
            return hex(5 if int(params[1], 16) >= 60 else 4) if method == 'eth_getTransactionCount' else {'transactions': txs}
        with mock.patch.object(bt.rpc, 'call', call):
            return bt.used_by_authorization(A, 4, 0, 100)

    def test_authorization(self):
        other = {'from': '0x' + 'b' * 40, 'nonce': '0x9', 'authorizationList': [{'nonce': '0x4'}]}
        self.assertTrue(self.ask([other]))
        self.assertFalse(self.ask([other, {'from': A, 'nonce': '0x4'}]))        # a real transaction the node did not give
        self.assertFalse(self.ask([{'from': '0x' + 'b' * 40, 'nonce': '0x9'}]))  # no proof


class DevFirst(unittest.TestCase):
    def run_one(self, dev=(), deep='CLEAN', gp=None, trades=None):
        now = 1_800_000_000
        row = {'token': A, 'symbol': 'T', 'pool': '0xp', 'priceUsd': 1, 'fdv': 50000}
        cache = {'tokens': {A: {'mint': {'signer': '0xd'}}}}
        rows = [{'at': now - 60, 'kind': 'sell', 'from': f'0x{i}', 'usd': 9, 'tx': str(i)} for i in range(20)]
        reads = mock.Mock(return_value=trades or {'last': now - 60, 'rows': rows})
        with mock.patch.multiple(bt.token_gate, load_cache=lambda: cache, save_cache=lambda c: None,
                                 market_reasons=lambda r, p: [], goplus=lambda t: gp, trades=reads,
                                 dev_check=lambda *a: (list(dev), cache['tokens'][A])), \
             mock.patch.object(bt.pool_lp, 'gate_check', lambda *a: []), \
             mock.patch.object(bt, 'deep_check', lambda *a: {'status': deep, 'members': {}}), \
             mock.patch.object(bt.deep_dev, 'summary', lambda d: {}), mock.patch.object(bt.deep_dev, 'log', lambda *a: None), \
             mock.patch.object(bt.token_radar, 'candles', lambda p: [[now, 1, 1, 1, 1, 1]] * 8):
            bt.dev_first([row], POLICY, now, 1)
        return row['gateReasons'], reads.called

    def test_all_good_passes(self):
        self.assertEqual(self.run_one(gp={'is_honeypot': '0'}), ([], True))

    def test_bad_dev_stops_there(self):
        self.assertEqual(self.run_one(dev=['DEV_SOLD'], gp={'is_honeypot': '0'}), (['DEV_SOLD'], False))

    def test_unread_never_passes(self):
        self.assertEqual(self.run_one(gp=None), (['GOPLUS_NO_DATA'], False))
        self.assertEqual(self.run_one(deep='ERROR', gp={'is_honeypot': '0'})[0], ['DEEP_CHECK_ERROR'])


class B20(unittest.TestCase):
    """The native tokens of Base: who can act on them is read on chain (b20.py)."""
    ADMIN = '0x' + '0' * 64

    def read(self, roles=(), lists=0, paused=0, born=100, made=1, entry=None):
        def logs(_c, lo, hi, topics, **_k):
            if topics[0] == b20.T_CREATED:
                return [{}] * made
            return [{'topics': [b20.T_GRANTED, r, bt.rpc.pad(w)], 'blockNumber': '0x64', 'logIndex': hex(i)} for i, (r, w) in enumerate(roles)]

        def batch(_c, calls, **_k):
            word = lambda n: f'{n:064x}'
            return ['0x' + word(32) + word(paused), '0x' + word(lists), '0x' + word(0), '0x' + word(0)] + ['0x' + word(1)] * (len(calls) - 4)
        entry = {} if entry is None else entry
        with mock.patch.object(b20, 'born', lambda *a: born), mock.patch.object(b20.rpc, 'logs', logs), mock.patch.object(b20.rpc, 'batch', batch), \
             mock.patch.object(b20.token_gate, '_get', lambda *a: {'code': 3, 'result': {A: {'holder_count': '380'}}}):
            return b20.check(A, entry, 0, 1000)

    def test_nobody_in_control_passes_and_is_kept(self):
        entry = {}
        gp, why = self.read(entry=entry)
        self.assertEqual((gp['holder_count'], why, entry['b20']['free']), ('380', [], 1))
        self.assertEqual(self.read(roles=[(self.ADMIN, A)], entry=entry)[1], [])       # no administrator at birth: none can ever come

    def test_any_power_is_out(self):
        self.assertEqual(self.read(roles=[(self.ADMIN, A)])[1], ['ISSUER_POWERS'])
        self.assertEqual(self.read(lists=5)[1], ['ISSUER_POWERS'])
        self.assertEqual(self.read(paused=1)[1], ['ISSUER_POWERS'])
        self.assertEqual(self.read(roles=[(next(iter(b20.HARMLESS)), A)])[1], [])
        self.assertIn('ISSUER_POWERS', base_live.PERMANENT)

    def test_not_read_whole_never_passes(self):
        self.assertEqual(self.read(born=None), (None, ['GOPLUS_NO_DATA']))
        self.assertEqual(self.read(made=0), (None, ['GOPLUS_NO_DATA']))


class Accepted(unittest.TestCase):
    """FASE 2 of Base: what the scan queue accepted is read whole by the robot before it goes on the list."""
    T = ['0x' + c * 40 for c in 'bcd']

    def test_turns(self):
        now, work = 1_000_000, {'tokens': {self.T[0]: {}}, 'events': []}
        got = [{'token': t, 'at': now - 60} for t in self.T] + [{'token': 'x', 'at': now}, {'token': A, 'at': now - 8 * 86400}, None]
        self.assertEqual(sorted(base_live.merge_accepted(work, got, now)), self.T[1:])          # one on the site already, one too old
        base_live.tried_accepted(work, [row(['VOLUME_24H_LOW'], self.T[1]), row(['DEV_SOLD'], self.T[2])], now)
        self.assertEqual(base_live.merge_accepted(work, got, now + 60), [])
        self.assertEqual(base_live.merge_accepted(work, got, now + 3700), [self.T[1]])          # a weak market is read again; a sale never
        again = [{'token': self.T[2], 'at': now + 3000}]
        self.assertEqual(base_live.merge_accepted(work, again, now + 3100), [self.T[2]])        # accepted again by the queue: its turn comes
        self.assertEqual(base_live.merge_accepted(work, None, now + 9 * 86400), [])

    def test_what_the_page_went_out_with_is_read_first(self):
        """30/12/2026: $FYP was on the page and the robot did not know it."""
        now = 1_798_662_076 + 9000
        good = {'gateReasons': [], 'deep': {'status': 'CLEAN'}}
        last = {'observedAt': '2026-12-30T20:21:16+00:00', 'tokens': [{'token': self.T[0], **good}, {'token': self.T[1], **good}, {'token': self.T[2], **good, 'gateReasons': ['DEV_SOLD']}]}
        work = {'tokens': {self.T[0]: {}}, 'events': []}
        self.assertEqual(base_live.merge_accepted(work, base_live.published(last), now), [self.T[1]])      # one is on the list already, one was refused
        base_live.tried_accepted(work, [row(['DEV_SOLD'], self.T[1])], now)
        self.assertEqual(base_live.merge_accepted(work, base_live.published(last), now + 9000), [])        # refused for good: the same build does not bring it back
        self.assertEqual(base_live.published({}), [])

    def test_the_wallets_the_queue_found_stay_with_the_token(self):
        """31/12/2026: the queue said which wallets of the map had traded a Base token, and the robot threw it away."""
        now, W = 1798000000, ['0x' + c * 40 for c in '1234']
        work = {'tokens': {self.T[0]: {'st': 'CLEAN'}}}
        found = [{'a': W[0], 'u': 120.5, 's': 0, 'h': 130, 'at': now - 900}, {'a': W[1], 'u': 6, 's': 0, 'h': 0, 'at': now - 900}, {'a': W[2], 'u': 500, 's': 0, 'h': 0, 'at': now - 900}]
        base_live.merge_accepted(work, [{'token': t, 'at': now - 50, 'links': found} for t in self.T[:2]], now, {W[0]: 70, W[1]: 80})
        base_live.link(work)
        self.assertEqual([x['a'] for x in work['tokens'][self.T[0]]['lk']], [W[0]])             # dust, and a wallet that is not on the map, never link
        self.assertNotIn(self.T[1], work['tokens'])                                             # not on the list yet: a link does not put it there
        self.assertEqual(work['acc'][self.T[1]]['lk'][0]['a'], W[0])

    def test_a_long_reading_stops_neither_the_list_nor_the_search(self):
        """An old launch of Bankr takes many turns: the list is still read every few minutes, and the search has its turns."""
        now, work, did = 1_000_000, {'full': 0, 'listAt': 0}, []
        for _ in range(12):
            does = base_live.turn(now, work, [A], [self.T[0]])
            did.append(does)
            now += {'list': 300, 'fresh': 480, 'search': 560}[does]
            work['listAt' if does == 'list' else 'last'] = now if does == 'list' else does
        self.assertEqual(did, ['list', 'fresh', 'list', 'search'] * 3)
        self.assertEqual(base_live.turn(now, {'full': now, 'listAt': now - 20}, [], [self.T[0]]), 'list')
        self.assertEqual(base_live.turn(now, {}, [], []), 'search')

    def test_a_long_reading_gets_its_own_turn_before_the_page_hides_the_token(self):
        now = 1_000_000
        work = {'full': now, 'listAt': now - 30, 'tokens': {A: {'ok': now - 3000, 'e': {'fac': 1}}, self.T[0]: {'ok': now - 3000, 'e': {}}}}
        own = base_live.long_ones(work, [A, self.T[0]], now)
        self.assertEqual((own, base_live.turn(now, work, own, [A, self.T[0]])), ([A], 'fresh'))
        work['tokens'][A]['try'] = now - 600
        self.assertEqual(base_live.long_ones(work, [A, self.T[0]], now), [])                               # read ten minutes ago
        self.assertLess(base_live.LONG_S + 3 * (base_live.TURN_S + 300), base_live.STALE_S)

    def test_the_old_logs_of_the_project_never_replace_what_was_read(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            first = sorted(bt.tarfile.open(bt.SEED).getnames())
            mine = Path(d) / first[0]
            mine.write_text('read by the robot')
            self.assertEqual(bt.seed_old_logs(folder=Path(d)), len(first) - 1)
            self.assertEqual(mine.read_text(), 'read by the robot')
            self.assertEqual(bt.seed_old_logs(folder=Path(d)), 0)
            self.assertEqual(bt.seed_old_logs(seed=Path(d) / 'none', folder=Path(d)), 0)

    def test_not_read_keeps_its_turn(self):
        now, work = 1_000_000, {'tokens': {}, 'events': []}
        base_live.merge_accepted(work, [{'token': A, 'at': now}], now)
        base_live.tried_accepted(work, [row([bt.NOT_READ])], now)
        self.assertEqual(base_live.merge_accepted(work, [], now + 10), [A])


def row(why=(), tok=A):
    return {'token': tok, 'symbol': 'T', 'pool': '0x' + 'c' * 40, 'gateReasons': list(why), 'gate': {'devStatus': 'CLEAN'}}


class Live(unittest.TestCase):
    def setUp(self):
        self.work = {'tokens': {}, 'events': []}

    def go(self, why=(), now=100):
        base_live.absorb(self.work, [row(why)], {A: {'deep': {'status': 'CLEAN', 'members': {A: {}}}}}, {A: 2.5}, now)
        return self.work['tokens'].get(A)

    def test_never_approved_never_shows(self):
        self.assertIsNone(self.go(['VOLUME_6H_LOW']))

    def test_weak_market_falls_at_once_and_comes_back(self):
        self.go()
        w = self.go(['VOLUME_6H_LOW'], 200)
        self.assertEqual((w['st'], w['rj'], base_live.kind(w['why'])), ('REJECTED', 200, 'mkt'))
        w = self.go(now=300)
        self.assertEqual((w['st'], w['ok']), ('CLEAN', 300))
        self.assertNotIn('rj', w)

    def test_dev_sale_is_for_good(self):
        self.go()
        self.go(['DEV_SOLD'], 200)
        w = self.go(now=300)
        self.assertEqual((w['st'], w['why']), ('REJECTED', ['DEV_SOLD']))

    def test_sale_after_a_weak_market(self):
        self.go()
        self.go(['VOLUME_6H_LOW'], 200)
        w = self.go(['DEV_SIDE_WALLET_SOLD'], 300)
        self.assertEqual((w['why'], w['rj']), (['DEV_SIDE_WALLET_SOLD'], 200))

    def test_not_read_keeps_the_last_reading(self):
        self.go()
        w = self.go(['DEEP_CHECK_ERROR', 'TRADES_UNAVAILABLE'], 200)
        self.assertEqual((w['st'], w['ok']), ('CLEAN', 100))

    def test_live_veto(self):
        self.go()
        base_live.veto(self.work, [{'token': A, 'wallet': A, 'tx': '0x1', 'block': 5, 'raw': '7'}], 200)
        w = self.work['tokens'][A]
        self.assertEqual((w['why'], w['e']['deep']['status']), (['DEV_SIDE_WALLET_SOLD'], 'SOLD'))


    def test_under_observation(self):
        """Owner, 29/12/2026: few people trading it, or 10% of it in one hand: off the list with the reason, read like the others, and back by itself."""
        w = self.go()
        w['sh'] = 1
        w['hd'] = {'lv': 'alert', 'at': 1, 'w': [A], 'it': [{'k': 'GROUP', 'n': 4, 'now': 12.5, 'peak': 14, 'ix': [0]}]}
        base_live.observe(self.work, 300)
        self.assertEqual((w['st'], w['why'], w['ob'], [(e['k'], e['why']) for e in self.work['events'][:1]]), ('CLEAN', [], 300, [('out', ['SUPPLY_WATCH'])]))
        x, = base_live.off_list(self.work['tokens'], base_live.public)
        self.assertEqual((x['token'], x['rk'], x['why'], x['rj'], 'ob' in x, x['hd']['lv']), (A, 'obs', ['SUPPLY_WATCH'], 300, False, 'alert'))
        base_live.prune(self.work, 300 + 30 * 86400)        # no deadline
        base_live.observe(self.work, 400)
        self.assertEqual((w['ob'], len(self.work['tokens'])), (300, 1))
        w['hd']['it'][0]['now'] = 9
        w['e']['lp'] = {'crowd': {'p': 24, 'w': 1}}
        base_live.observe(self.work, 500)
        self.assertEqual(base_live.off_list(self.work['tokens'], base_live.public)[0]['why'], ['FEW_PEOPLE'])
        w['e']['lp']['crowd']['p'] = 25
        base_live.observe(self.work, 600)
        self.assertEqual(('ob' in w, base_live.off_list(self.work['tokens'], base_live.public), self.work['events'][0]['k']), (False, [], 'in'))

    def test_held_by_one_group_stays_out_until_they_leave(self):
        from unittest import mock
        w, big = self.go(), {'lv': 'refuse', 'at': 1, 'w': [A], 'it': [{'k': 'DEV_GROUP', 'n': 1, 'now': 70.1, 'peak': 70.1, 'ix': [0]}]}
        w['e']['mint'] = {'block': 1, 'signer': A}
        seen = {}

        def run(items, chain, now, pay, budget, log, pay_s):
            seen.update(items)
            items[A][0]['hd'] = big
            return {A: ['DEV_HOLDS_SUPPLY']}, set()
        with mock.patch.object(base_live.hands, 'run', run):
            base_live.check_hands(self.work, 200)
        self.assertEqual((w['st'], w['why'], base_live.kind(w['why']), seen[A][1:]), ('REJECTED', ['DEV_HOLDS_SUPPLY'], 'mkt', (1, {A}, w['row'].get('pool'), w['row'].get('fdv'))))
        self.assertEqual(w['sh'], 1)                        # it was on the list before this was marked: never hidden to be read
        n = len(self.work['events'])
        w = self.go(now=300)                                # the filter passes it: nothing changes while they hold it
        self.assertEqual((w['st'], len(self.work['events'])), ('REJECTED', n))
        w['e']['mint'] = {'block': 1, 'signer': A}
        with mock.patch.object(base_live.hands, 'run', lambda items, *a, **k: (items[A][0].pop('hd'), ({}, {A}))[1]):
            base_live.check_hands(self.work, 400)
        self.assertEqual((w['st'], w['try']), ('REJECTED', 0))      # they left: its turn comes first, and that reading decides
        self.assertEqual(self.go(now=500)['st'], 'CLEAN')


class LogsKept(unittest.TestCase):
    """hands.py asks for the logs through the reader these robots put in the place of rpc.logs: the same questions must work in both (28/12/2026: the rehearsal found that they did not)."""

    def test_slim_and_ceiling_go_through(self):
        import inspect
        import tempfile
        from pathlib import Path
        self.assertIs(bt.rpc.logs, bt.base_logs)
        self.assertEqual(list(inspect.signature(bt.base_logs).parameters), list(inspect.signature(bt._logs).parameters))
        raw = [{'blockNumber': hex(1_000 + i), 'logIndex': '0x0'} for i in range(6)]
        slim = lambda x: int(x['blockNumber'], 16) if int(x['blockNumber'], 16) != 1_002 else None      # noqa: E731
        got = lambda *a, slim=None, most=None, **k: [y for y in map(slim, raw) if y is not None] if slim else list(raw)      # noqa: E731
        with tempfile.TemporaryDirectory() as d, mock.patch.object(bt, 'LOGS_DIR', Path(d)), mock.patch.object(bt, '_logs', got), mock.patch.object(bt, 'clock', lambda: {'oldest': 0, 'head': 1_000_000, 'ts': 0}):
            for end in (900, 900_000):                      # short: read at once; long: kept on disk
                r = bt.base_logs('base', 0, end, ['t'], address=A, slim=slim, most=100)
                self.assertEqual(sorted(r), [1_000, 1_001, 1_003, 1_004, 1_005], end)
            with self.assertRaises(bt.rpc.TooMany):
                bt.base_logs('base', 0, 900_000, ['other'], address=A, most=3)
            self.assertEqual(len(bt.base_logs('ink', 0, 900_000, ['t'], address=A, slim=slim)), 5)


class WideAgain(unittest.TestCase):
    """A group of the dev that was too large only by the old count (clients of a service) is read again once ($KELD, 28/12/2026)."""

    def go(self, group, why=('DEEP_CHECK_TOO_WIDE',), lo=50, status='TOO_WIDE'):
        deep = {'status': status, 'window': [lo, 90], 'members': {f'0x{i}': {'via': 'usdg'} for i in range(500)}}
        w = {'st': 'REJECTED', 'why': list(why), 'rj': 1, 'row': {'symbol': 'T'}, 'e': {'deep': deep}}
        with mock.patch.object(bt.deep_dev, 'pruned', group), mock.patch.object(base_live, 'log', lambda *a: None):
            base_live.wide_again({'tokens': {A: w}}, 10)
        return w

    def test_small_group_is_read_from_the_start(self):
        w = self.go(lambda m: {A: {'via': 'seed'}})
        self.assertEqual((base_live.kind(w['why']), w['st'], 'deep' in w['e'], w['wa']), ('mkt', 'REJECTED', False, 1))     # never clean without the reading
        old = self.go(lambda m: {A: {'via': 'seed'}}, lo=5)                       # the node no longer keeps the launch: the group that is left goes on
        self.assertEqual(old['e']['deep']['members'], {A: {'via': 'seed'}})

    def test_still_too_large_stays_out(self):
        w = self.go(lambda m: m)
        self.assertEqual((w['why'], w['wa']), (['DEEP_CHECK_TOO_WIDE'], 1))

    def test_what_the_dev_did_is_never_forgiven(self):
        w = self.go(lambda m: {A: {'via': 'seed'}}, why=('DEV_SOLD', 'DEEP_CHECK_TOO_WIDE'))
        self.assertEqual(w['why'], ['DEV_SOLD', 'DEEP_CHECK_TOO_WIDE'])

    def test_nonces_not_read_tries_again(self):
        def down(_m):
            raise RuntimeError('429')
        w = self.go(down)
        self.assertEqual((w['why'], 'wa' in w), (['DEEP_CHECK_TOO_WIDE'], False))


class WalletPrices(unittest.TestCase):
    """What the Base wallets paid, in US$ (base_wallets.py). The transaction is real: 0x41f7a30c... of 23/12/2026, US$ 693 in USDC that
    became 0.501 WETH and bought CLANK in a V4 pool against ETH. It was read as US$ 0.50."""
    POOL, CLANK, W = '0xc01c38cec8b3744dcf15fd1519fe86bb2335d40310484d90aa491c59d3cbea2b', '0xd08ff437a674571d7661a0d8ae9e324a6725cccc', '0x979f90f969b8925e4da364324745734defa11c0f'
    QTY = 4348775991391981235863770

    def data(self, *n):
        return '0x' + ''.join(f'{v % 2 ** 256:064x}' for v in n)

    def logs(self):
        t = lambda a, b, c, v: [a, [bw.T_TRANSFER, bw.rpc.pad(b), bw.rpc.pad(c)], self.data(v)]
        return [[bw.ETH_POOL, [bw.T_SWAP_V3], self.data(-501314484036823895, 693000000)],
                [bw.POOL_MANAGER, [bw.T_SWAP_V4, self.POOL], self.data(-496301339196455657, self.QTY)],
                t(self.CLANK, bw.POOL_MANAGER, self.W, self.QTY)]

    def coins(self, listed=(), posm=None, born=None, logs=None):
        rc = {'h': {'block': 900_000, 'logs': logs or self.logs()}}
        dx = {self.CLANK: [{'pairAddress': self.POOL, 'baseToken': {'address': self.CLANK}, 'quoteToken': {'address': bw.NATIVE}}]} if listed else {}
        with mock.patch.object(bw.rpc, 'batch', lambda *a, **k: [posm]), mock.patch.object(bw, 'log', lambda *a: None), \
             mock.patch.object(bw.rpc, 'call', lambda *a, **k: born or []):
            return bw.v4_coins(rc, dx, mock.Mock(oldest=0), {})

    def test_the_real_purchase(self):
        v4 = self.coins(listed=1)
        self.assertEqual(v4, {self.POOL: [bw.NATIVE, self.CLANK]})
        meta = {bw.NATIVE: {'sym': 'ETH', 'dec': 18}, bw.WETH: {'sym': 'WETH', 'dec': 18}, bw.USDC: {'sym': 'USDC', 'dec': 6}, self.CLANK: {'sym': 'CLANK', 'dec': 18}}
        p = bw.BasePricer(meta, {bw.ETH_POOL: [bw.WETH, bw.USDC]}, v4, lambda ts: 1382.4)
        self.assertAlmostEqual(p.usd_price(self.CLANK, p.legs(self.logs()), 0) * self.QTY / 1e18, 686.1, delta=1)
        self.assertIsNone(bw.BasePricer(meta, {}, {}, lambda ts: 1382.4).usd_price(self.CLANK, [], 0))

    def test_never_from_one_side(self):
        self.assertEqual(self.coins(), {})                                       # only CLANK moved with the manager: the other coin is not guessed
        two = self.logs() + [[bw.WETH, [bw.T_TRANSFER, bw.rpc.pad(self.W), bw.rpc.pad(bw.POOL_MANAGER)], self.data(496301339196455657)]]
        self.assertEqual(self.coins(logs=two), {self.POOL: [bw.WETH, self.CLANK]})

    def test_manager_and_birth(self):
        word = lambda a: a[2:].rjust(64, '0')
        self.assertEqual(self.coins(posm='0x' + word(bw.NATIVE) + word(self.CLANK) + '0' * 192), {self.POOL: [bw.NATIVE, self.CLANK]})
        self.assertEqual(self.coins(posm='0x' + '0' * 320), {})                 # a pool the manager does not know
        self.assertEqual(self.coins(born=[{'topics': [0, 0, bw.rpc.pad(bw.NATIVE), bw.rpc.pad(self.CLANK)]}]), {self.POOL: [bw.NATIVE, self.CLANK]})

    def test_the_price_is_the_one_of_eth(self):
        asked = []

        def get(url, **_):
            asked.append(url)
            return {'data': {'attributes': {'ohlcv_list': [[3600, 1, 1, 1, 1382.4, 9]]}}, 'meta': {'base': {'address': self.coin}}}
        with mock.patch.object(bw, 'get', get):
            self.coin = bw.WETH
            self.assertEqual(bw.eth_hourly()(4000), 1382.4)
            self.assertIn('token=' + bw.WETH, asked[0])
            self.coin = bw.USDC                                                  # what happened on 24/12: the dollar in the place of ETH
            with self.assertRaises(SystemExit):
                bw.eth_hourly()

    def test_known_coordinated_wallets_are_still_compared(self):
        """They are not read any more; who buys the same tokens in the same block as one of them stays off the map."""
        other, w, z = '0x' + 'c' * 40, '0x' + 'd' * 40, '0x' + 'e' * 40
        events = {w: [[0, 10 + i, 'h', f'0x{i}', 1, 'buy', 9, 0] for i in range(4)] + [[0, 90, 'h', '0x0', 1, 'buy', 9, 0]], z: [[0, 10, 'h', '0x0', 1, 'buy', 9, 0]]}

        def call(_c, _m, params, tries=0):
            q = params[0]
            hit = int(q['fromBlock'], 16) - 10 == int(q['address'], 16) and int(q['address'], 16) < 3      # the first purchase only
            return [{'topics': [0, 0, bw.rpc.pad(other)]}] if hit else []
        with mock.patch.object(bw, 'load', lambda *_: {'events': events}), mock.patch.object(bw.rpc, 'call', call), mock.patch.object(bw, 'log', lambda *a: None):
            self.assertEqual(bw.same_block_as([{'address': w}, {'address': z}], [other]), {w: {other}, z: set()})

    def test_the_same_address_is_the_same_hand_on_both_chains(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 's.json'
            p.write_text(json.dumps({'wallets': [{'address': A, 'syncWith': ['0xb'], 'reasons': ['SYNCHRONIZED_ENTRIES', 'SHARED_FUNDING_GROUP:X']}, {'address': '0xc'}]}))
            self.assertEqual(bw.other_chain(p), {A: ({'0xb'}, {'SHARED_FUNDING_GROUP:X'}), '0xc': (set(), set())})
            self.assertEqual(bw.other_chain(Path(d) / 'none.json'), {})

    def test_missing_transactions_give_no_score(self):
        state = {'hashes': {f'{w}{i}': w for w in 'ab' for i in range(94)}, 'gone': {'a': 6}, 'n': {'a': 100, 'b': 94, 'd': 900}, 'unread': ['c']}
        self.assertEqual(bw.holes(state, {h: 1 for h in state['hashes']}), ['a', 'c'])
        self.assertEqual(bw.holes(dict(state, gone={'d': 6}), {h: 1 for h in state['hashes'] if h != 'b1'}), ['c'])


class AskedByHand(unittest.TestCase):
    """base_wallets.study: who made one token rise (31/12/2026, $FYP). They enter the study with what was read, and the map does not change by itself."""
    W = ['0x' + c * 40 for c in '56789']

    def one(self, a, score=40.0, sync=(), **st):
        return {'address': a, 'chain': 'base', 'sources': ['base_early'], 'status': 'WATCHLIST', 'reasons': ['SYNCHRONIZED_ENTRIES'] if sync else [], 'score': score, 'syncWith': list(sync), 'positions': [],
                'stats': {'closed': 9, 'realized_pnl_usd': 900.0, 'without_best_usd': 300.0, **st}}

    def test_only_the_renewal_puts_a_wallet_on_the_map(self):
        a, b, c, d, e = self.W
        old = {'chain': 'base', 'observedAt': '2026-12-30T00:00:00+00:00', 'wallets': [self.one(a, 71.0)]}
        new = {'observedAt': '2026-12-31T00:00:00+00:00', 'wallets': [self.one(a, 20.0), self.one(b, 90.0), self.one(c), self.one(d, 95.0, sync=[c]), self.one(e, 92.0)]}
        off = {}
        self.assertEqual(bw.merged(old, new, {e: (set(), {'SHARED_FUNDING_GROUP:FUND-1'})}, {}, off), [b, c, d, e])
        by = {w['address']: w for w in old['wallets']}
        self.assertEqual((by[a]['score'], by[b]['readAt'], old['observedAt']), (71.0, new['observedAt'], '2026-12-30T00:00:00+00:00'))      # what was there stays as it was
        self.assertEqual(off, {b: 'UNREAD'})                                                    # it reaches the bar: nobody checked it yet
        self.assertEqual((by[e]['status'], by[d]['syncWith']), ('REJECTED', [c]))
        self.assertEqual(bw.merged(old, new, {}, {}, off), [])


class ProjectGone(unittest.TestCase):
    """The X or the website of a Base token disappeared (project_check.py): off the list, then out for good."""
    def test_out_for_good(self):
        pc = base_live.project_check
        w = lambda x: {'st': 'CLEAN', 'why': [], 'was': 1, 'row': {'symbol': 'T', 'info': {'x': 'https://x.com/' + x}}}
        work = {'tokens': {'0xa': w('gone1'), '0xb': w('here1')}, 'events': []}
        with mock.patch.object(pc, 'x_state', lambda h: 0 if h == 'gone1' else 1), mock.patch.object(pc, 'x_answers', lambda: True):
            base_live.check_projects(work, 1000)
            self.assertTrue(pc.suspect(work['tokens']['0xa']))
            self.assertEqual(work['tokens']['0xa']['st'], 'CLEAN')
            base_live.check_projects(work, 1000 + 300)
        a = work['tokens']['0xa']
        self.assertEqual((a['st'], a['why'], base_live.kind(a['why']), work['tokens']['0xb']['st']), ('REJECTED', ['X_GONE'], 'perm', 'CLEAN'))


class Moves(unittest.TestCase):
    def test_finds_every_block_where_eth_moved(self):
        at = {105: 3, 106: 9, 777: 1}                       # block -> what came in

        def ask(calls, size=50):
            return [hex(sum(v for b, v in at.items() if b <= int(p[1], 16))) if m == 'eth_getBalance' else '0x0' for m, p in calls]
        with mock.patch.object(base_map, 'ask', ask):
            self.assertEqual(base_map.moves(A, 100, 1000), [105, 106, 777])


class KeptLogs(unittest.TestCase):
    """A kept query gives the same answer as reading everything, and reads only the new blocks."""

    def test_same_answer_and_only_new_blocks(self):
        import tempfile
        from pathlib import Path
        from unittest import mock
        import base_live as L
        bt, asked = L.bt, []
        chain = [{'blockNumber': hex(b), 'transactionHash': hex(b), 'logIndex': '0x0'} for b in range(0, 900_000, 777)]

        def node(c, a, b, topics, address=None, **k):
            asked.append((a, b))
            return [x for x in chain if a <= int(x['blockNumber'], 16) <= b]
        with tempfile.TemporaryDirectory() as d, mock.patch.object(bt, 'LOGS_DIR', Path(d)), mock.patch.object(bt, '_logs', node), \
                mock.patch.object(bt, 'clock', lambda: {'oldest': 0}):
            for start, end in ((1000, 500_000), (1000, 700_000), (90_000, 880_000), (500, 880_000)):
                got = bt.base_logs('base', start, end, ['t'], address='0xa')
                self.assertEqual(got, node('base', start, end, ['t']))
        self.assertEqual(asked[2][0], 500_000 - bt.KEEP_BACK + 1)       # only what came after the first query
        self.assertEqual(asked[4][0], 700_000 - bt.KEEP_BACK + 1)
        self.assertEqual(asked[6][0], 500)                              # starts before what is kept: read whole


class Turns(unittest.TestCase):
    """A turn that runs out of time loses nothing: what was not read stays as it was and is read next."""

    def test_not_read_keeps_the_last_reading(self):
        import base_live as L
        w = {'st': 'CLEAN', 'why': [], 'row': {'symbol': 'A'}, 'e': {}, 'ok': 5}
        work = {'tokens': {'0xa': w}, 'events': []}
        L.absorb(work, [{'token': '0xa', 'symbol': 'A', 'gateReasons': [L.bt.NOT_READ]}, {'token': '0xb', 'symbol': 'B', 'gateReasons': [L.bt.NOT_READ]}], {}, {}, 9)
        self.assertEqual((w['st'], w['ok'], list(work['tokens'])), ('CLEAN', 5, ['0xa']))

    def test_a_day_without_a_buy_is_fine_on_base(self):
        tg = bt.token_gate
        r = {'token': A, 'priceUsd': 1, 'fdv': 5e4, 'liquidity': 1.5e4, 'quoteUsd': 5000, 'volume': {'h24': 61000},
             'txns': {'h1': {'buys': 0}, 'h6': {'buys': 0, 'sells': 1}, 'h24': {'buys': 40, 'sells': 30}}}
        self.assertEqual(tg.market_reasons(r, POLICY), [])
        self.assertIn('NO_BUYS_LAST_60_MIN', tg.market_reasons(dict(r, txns={'h24': {'buys': 0, 'sells': 70}}), POLICY))
        low = dict(r, volume={'h24': 500})
        self.assertIn('VOLUME_24H_LOW', tg.market_reasons(low, POLICY))                 # a new token still needs the volume
        self.assertEqual(tg.market_reasons(dict(low, on=True), POLICY), [])             # one of the site stays while somebody buys

    def test_only_a_day_without_a_buy_is_observation(self):
        import base_live as L
        w = lambda why, rj=0: {'st': 'REJECTED', 'why': why, 'row': {'symbol': 'A'}, 'e': {}, 'rj': rj}
        self.assertEqual([L.kind(x) for x in (['NO_BUYS_LAST_60_MIN', 'VOLUME_24H_LOW'], ['VOLUME_24H_LOW'], ['POOL_MONEY_LOW', 'NO_BUYS_LAST_60_MIN'], ['DEV_SOLD'])],
                         ['obs', 'mkt', 'mkt', 'perm'])
        work = {'tokens': {'0xa': w(['NO_BUYS_LAST_60_MIN']), '0xb': w(['POOL_MONEY_LOW'])}, 'events': []}
        L.prune(work, 49 * 3600)                                        # 48 h of observation, 72 h for a weak market
        self.assertEqual(list(work['tokens']), ['0xb'])

    def test_no_token_starts_after_the_deadline(self):
        import base_live as L
        from unittest import mock
        bt, tg = L.bt, L.bt.token_gate
        row = {'token': '0xa', 'symbol': 'A', 'pool': '0xp', 'priceUsd': 1}
        with mock.patch.object(tg, 'load_cache', lambda: {'tokens': {}}), mock.patch.object(tg, 'save_cache', lambda c: None), \
                mock.patch.object(tg, 'market_reasons', lambda r, p: []), \
                mock.patch.object(tg, 'summary', lambda *a: {}), mock.patch.object(tg, 'goplus') as gp, mock.patch.object(bt, 'first_mint') as mint, \
                mock.patch.object(tg, 'dev_check') as dev:
            bt.dev_first([row], {}, 0, 0, deadline=1)
        self.assertEqual(row['gateReasons'], [bt.NOT_READ])
        self.assertFalse(gp.called or mint.called or dev.called)


if __name__ == '__main__':
    unittest.main()
