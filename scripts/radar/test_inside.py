"""Money that travels inside a contract (27/12/2026). python3 -m unittest scripts/radar/test_inside.py"""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))
import deep_dev  # noqa: E402
import inside_pay as ip  # noqa: E402
import rpc  # noqa: E402

DEV, PAYER, SIDE, KID, SEEN, BOT, DROP, POOL, OTHER, SAFE, BABY = ('0x' + c * 40 for c in 'a1b2c3d4e56')
E = 10 ** 15


def word(a):
    return a[2:].rjust(64, '0')


def call(names):
    return '0x24856bc3' + word('0x40') + word(hex(len(names))) + ''.join(word(a) for a in names)


class Chain:
    """[block, from, to, ETH/1000, {paid inside: ETH/1000}, is it a trade]"""

    def __init__(self, txs, down=False, empty=()):
        self.txs, self.down, self.empty = txs, down, empty

    def state(self, chain, asks, nodes=None):
        if self.down:
            raise ip.Unread('old state unread')
        out = []
        for a, b, w in asks:
            n, bal = 0, 10 ** 21 if a not in self.empty and any(x[1] == a for x in self.txs) else 0      # whoever signs had money; the others start empty
            for k, f, t, v, got, _ in self.txs:
                if k <= b:
                    n += f == a
                    bal += (v if t == a else 0) * E + got.get(a, 0) * E - (v * E + 1 if f == a else 0)
            out.append((n if 'n' in w else None, bal if 'b' in w else None))
        return out

    def batch(self, chain, calls, **_):
        out = []
        for m, p in calls:
            if m == 'eth_getBlockByNumber':
                n = int(p[0], 16)
                out.append({'number': p[0], 'transactions': [{'from': f, 'to': t, 'value': hex(v * E), 'hash': hex(k), 'blockNumber': hex(k), 'input': call(list(got)) if got else '0x'}
                                             for k, f, t, v, got, _ in self.txs if k == n]})
            elif m == 'eth_getTransactionReceipt':
                out.append({'logs': [{'topics': [rpc.TRANSFER]}] if next(x[5] for x in self.txs if hex(x[0]) == p[0]) else []})
        return out

    def __enter__(self):
        self.p = [mock.patch.object(ip, 'state', self.state), mock.patch.object(rpc, 'batch', self.batch), mock.patch.object(deep_dev, '_nonces', lambda a: {x: 1 for x in a}),
                  mock.patch.object(deep_dev, '_kinds', lambda a: {x: 'contract' if x in (POOL, DROP) else 'eoa' for x in a})]
        [x.start() for x in self.p]

    def __exit__(self, *_):
        [x.stop() for x in self.p]


TXS = [(1010, OTHER, BOT, 9000, {}, 0), (1011, OTHER, SAFE, 9000, {}, 0), (1090, PAYER, DROP, 3170, {DEV: 10, SIDE: 3110}, 0), (1180, DEV, DROP, 40, {KID: 30, SEEN: 0, SAFE: 1}, 0), (1190, DEV, DROP, 1000, {BOT: 200, BABY: 20}, 1)]


class Inside(unittest.TestCase):
    def test_names(self):
        self.assertEqual(ip.named(call([DEV]) + word(hex(10 ** 18))), [DEV])                 # a number is not an address
        self.assertEqual(ip.named('0x12345678' + word('0x20') + 'aabbccdd' + word(SIDE)), [SIDE])      # a call inside the call

    def test_group(self):
        with Chain(TXS):
            members, _, signed = deep_dev.with_inside({DEV: 0}, DEV, [], set(), 1000, 1400)
        self.assertEqual({a: m['via'] for a, m in members.items()}, {DEV: 'seed', KID: 'eth', BABY: 'eth', PAYER: 'funder', SIDE: 'sibling'})      # BOT and SAFE got fees
        self.assertEqual(members[SIDE]['eth'], 3.11)
        self.assertEqual(signed[hex(1190)], DEV)

    def test_unread_is_not_clean(self):
        with Chain(TXS, down=True), self.assertRaises(ip.Unread):
            deep_dev.with_inside({DEV: 0}, DEV, [], set(), 1000, 1400)

    def test_bought_for(self):
        def log(h, f, t, v):
            return {'transactionHash': h, 'blockNumber': '0x1', 'topics': [rpc.TRANSFER, rpc.pad(f), rpc.pad(t)], 'data': hex(v)}
        logs = [log('0x1', POOL, SIDE, 60), log('0x1', POOL, KID, 39), log('0x1', POOL, BOT, 1), log('0x2', POOL, SEEN, 50), log('0x1', DROP, POOL, 900)]
        with Chain([]):
            got = deep_dev.bought_for({DEV: {'via': 'seed', 'hop': 0}}, logs, {'0x1': DEV}, set())
        self.assertEqual(set(got), {SIDE, KID})                # BOT got a commission; nobody of the group signed 0x2
        self.assertEqual(got[SIDE]['from'], DEV)

    def test_services_and_their_customers_leave(self):
        m = {DEV: {'via': 'seed', 'hop': 0}, SAFE: {'via': 'usdg', 'from': DEV, 'hop': 1}, KID: {'via': 'usdg', 'from': SAFE, 'hop': 2}, SEEN: {'via': 'token', 'from': KID, 'hop': 3},
             SIDE: {'via': 'weth', 'from': DEV, 'hop': 1}, BABY: {'via': 'usdg', 'from': SIDE, 'hop': 2}, BOT: {'via': 'token', 'from': SIDE, 'hop': 2}}
        with mock.patch.object(deep_dev, '_nonces', lambda a: {x: 5329 if x == SAFE else 3 for x in a}):
            self.assertEqual(set(deep_dev.pruned(m)), {DEV, SIDE, BOT})      # one hop of WETH / USDG, and no service


class Quick(unittest.TestCase):
    """31/12/2026: the launch window without reading every block of it (deep_dev.quick)."""
    TXS = [(10, PAYER, DEV, 500, {}, 0), (12, PAYER, OTHER, 90, {}, 0), (20, DEV, SIDE, 100, {}, 0), (25, SIDE, KID, 50, {}, 0), (30, DEV, DROP, 70, {BABY: 60}, 0), (40, SEEN, BOT, 5, {}, 0)]

    def whole(self, txs):
        rows = [[k, f, t, hex(v * E), hex(k)] for k, f, t, v, _, _ in txs]
        infra = {POOL}
        members, services = deep_dev.eth_cluster({DEV: 0}, DEV, rows, infra)
        more, services, signed = deep_dev.with_inside({DEV: 0}, DEV, rows, infra, 1, 100)
        return {**more, **members}, services, signed

    def test_the_same_as_reading_every_block(self):
        busy = self.TXS + [(50 + i, SIDE, '0x' + f'{i + 1:02x}' * 20, 3, {}, 0) for i in range(deep_dev.SERVICE_FANOUT + 1)]      # one that pays many is a service, and nobody after it counts
        for txs in (self.TXS, busy):
            with Chain(txs):
                got, want = deep_dev.quick({DEV: 0}, DEV, {POOL}, 1, 100), self.whole(txs)
            self.assertEqual({a: (m['via'], m['hop']) for a, m in got[0].items()}, {a: (m['via'], m['hop']) for a, m in want[0].items()})
            self.assertEqual((got[1], got[2]), (want[1], want[2]))
        self.assertNotIn(SIDE, got[0])

    def test_what_does_not_add_up_is_read_whole(self):
        entry = {'mint': {'signer': DEV, 'block': 50, 'tx': '0x9'}, 'scan': {'cluster': {DEV: 0}}}
        real = Chain.batch

        def hole(chain, c, calls, **k):                    # a block that comes without one of its transactions
            return [{**b, 'transactions': []} if m == 'eth_getBlockByNumber' and int(p[0], 16) == 20 else b for (m, p), b in zip(calls, real(chain, c, calls, **k))]
        with mock.patch.object(Chain, 'batch', hole), Chain(self.TXS):
            with self.assertRaises(ip.Unread):
                deep_dev.quick({DEV: 0}, DEV, {POOL}, 1, 100)
            with mock.patch.object(deep_dev, 'window', lambda *_: (1, 100)), mock.patch.object(deep_dev, 'scan', side_effect=deep_dev.Incomplete('every block')) as scan:
                self.assertEqual(deep_dev.check('0x' + '9' * 40, entry, 200)['why'], 'every block')
                self.assertEqual(scan.call_count, 1)

    def test_two_nodes_that_do_not_agree(self):
        with Chain(self.TXS) as _:
            mine = ip.state
            with mock.patch.object(ip, 'state', lambda c, asks, nodes=None: [(n + 1, b) for n, b in mine(c, asks)] if nodes == [ip.OLD[-1]] else mine(c, asks)):
                with self.assertRaises(ip.Unread):
                    ip.blocks('robinhood', [DEV], DEV, 1, 100, whole=True)


class HandBehindThePayer(unittest.TestCase):
    """$SKRIMP (29/12/2026): HAND paid PIPE, a new wallet; PIPE split it between the dev and two more, and these two gave theirs to the dev."""
    HAND, PIPE, KID1, KID2, PAL = ('0x' + c * 20 for c in ('19', '29', '39', '49', '59'))
    LO, HI, MINT = 100_000, 140_000, 107_000

    def txs(self):
        H, P, A, B = self.HAND, self.PIPE, self.KID1, self.KID2
        return [[90_000, H, self.PAL, 5, {}, 0], [101_000, H, P, 91, {}, 0], [101_300, P, DEV, 30, {}, 0], [101_400, P, A, 30, {}, 0], [101_500, P, B, 30, {}, 0],
                [103_000, A, DEV, 20, {}, 0], [104_000, B, DEV, 29, {}, 0], [109_000, H, self.PAL, 18, {}, 0]]

    def members(self):
        return {**{a: {'via': 'seed', 'hop': 1} for a in (DEV, self.KID1, self.KID2)}, self.PIPE: {'via': 'funder', 'from': DEV, 'hop': 1, 'block': 101_300}}

    def read(self, txs, members=None, empty=None):
        with Chain(txs, empty=(self.PIPE,) if empty is None else empty):
            return deep_dev.behind_payers(members or self.members(), DEV, self.MINT, self.LO, self.HI, set())

    def test_the_wallet_behind_joins_the_group(self):
        new, near = self.read(self.txs())
        self.assertEqual({a: (m['via'], m['from']) for a, m in new.items()}, {self.HAND: ('funder', self.PIPE), self.PAL: ('sibling', self.HAND)})
        self.assertEqual((new[self.HAND]['block'], new[self.HAND]['eth'], new[self.HAND]['up']), (101_000, .091, 1))
        self.assertEqual(set(near), {self.PIPE, self.KID1, self.KID2, self.PAL})

    def test_a_long_row_of_new_wallets_is_followed_to_its_end(self):
        """$CORHEALTH (30/12/2026): a pool was opened and emptied, and its money went through four new wallets, one after the other, before it launched the token."""
        row = ['0x' + f'{i + 40:02x}' * 20 for i in range(5)]             # row[0] took the money out; row[4] paid the dev
        txs = [[101_000 + 100 * i, a, b, 75, {}, 0] for i, (a, b) in enumerate(zip(row, row[1:]))] + [[101_500, row[4], DEV, 74, {}, 0]]
        mem = {DEV: {'via': 'seed', 'hop': 0}, row[4]: {'via': 'funder', 'from': DEV, 'hop': 1, 'block': 101_500}}
        new, _ = self.read(txs, mem, row[1:])
        self.assertEqual({a for a, m in new.items() if m['via'] == 'funder'}, set(row[:4]))
        with mock.patch.object(deep_dev, 'PIPES', 3):
            self.assertNotIn(row[0], self.read(txs, mem, row[1:])[0])     # where it stopped until then

    def test_a_payer_with_a_life_of_its_own(self):
        lived = [[101_010 + i, self.PIPE, OTHER, 0, {}, 0] for i in range(6)]
        self.assertNotIn(self.HAND, self.read(self.txs() + lived)[0])
        self.assertNotIn(self.HAND, self.read(self.txs(), empty=())[0])

    def test_a_drop_from_a_stranger_proves_nothing(self):
        new, _ = self.read([[100_900, SAFE, self.PIPE, 1, {}, 0]] + self.txs())
        self.assertNotIn(SAFE, new)
        self.assertIn(self.HAND, new)

    def test_a_service_is_nobody(self):
        many = [[105_000 + i, self.HAND, '0x' + f'{i + 700:040x}', 1, {}, 0] for i in range(12)]
        self.assertNotIn(self.HAND, self.read(self.txs() + many)[0])

    def log(self, frm, to, pct, tx='0x77'):
        return {'topics': [rpc.TRANSFER, rpc.pad(frm), rpc.pad(to)], 'data': hex(int(pct * 10 ** 16)), 'transactionHash': tx, 'blockNumber': hex(self.MINT + 9)}

    def test_the_token_stayed_in_the_same_hand(self):
        near, total = [self.KID1, self.KID2], 10 ** 18
        out = deep_dev.handed(near, DEV, [self.log(DEV, self.KID1, .8), self.log(DEV, self.KID2, 1.7)], total, '0x1')
        self.assertEqual([x['via'] for x in out], ['hand', 'hand'])
        self.assertEqual(deep_dev.reason({'status': 'SOLD', 'sold': out}), 'DEV_SAME_HAND')

    def test_a_friend_a_test_and_the_launch_itself_are_not(self):
        near, total = [self.KID1], 10 ** 18
        self.assertEqual(deep_dev.handed(near, DEV, [self.log(DEV, OTHER, 5)], total, '0x1'), [])            # not tied to the money
        self.assertEqual(deep_dev.handed(near, DEV, [self.log(DEV, self.KID1, .1)], total, '0x1'), [])       # too little
        self.assertEqual(deep_dev.handed(near, DEV, [self.log(DEV, self.KID1, 5, '0x1')], total, '0x1'), [])
        self.assertEqual(deep_dev.handed(near, OTHER, [self.log(DEV, self.KID1, 5)], total, '0x1'), [])

    def test_out_for_good_and_never_called_a_sale(self):
        import behind
        import top10
        self.assertEqual((top10.rej_kind(['DEV_SAME_HAND']), top10.case_kind(['DEV_SAME_HAND'])), ('perm', 'hand'))
        w = {'dev': DEV, 'e': {'deep': {'members': self.members(), 'sold': [{'wallet': self.KID1, 'via': 'hand', 'raw': '0'}]}}, 'why': ['DEV_SAME_HAND']}
        self.assertFalse(any(x[3] for x in behind.wallets(w)))

    def test_a_wallet_that_only_got_money_is_watched_and_not_shown(self):
        import behind
        up = {'via': 'sibling', 'from': self.HAND, 'hop': 3, 'up': 1}
        self.assertTrue(deep_dev.quiet(up))
        self.assertFalse(deep_dev.quiet({'via': 'sibling'}) or deep_dev.quiet({'via': 'funder', 'up': 1}) or deep_dev.quiet(None))
        w = {'dev': DEV, 'e': {'deep': {'members': {**self.members(), self.PAL: up}}}, 'map': {}}
        self.assertNotIn(self.PAL, [x[0] for x in behind.wallets(w)])
        w['map'] = {'side': [{'a': self.PAL, 'via': 'sibling', 'pct': 2.1}]}
        self.assertIn([self.PAL, 's', 2.1, 0], behind.wallets(w))

if __name__ == '__main__':
    unittest.main()
