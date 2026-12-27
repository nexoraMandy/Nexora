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

    def __init__(self, txs, down=False):
        self.txs, self.down = txs, down

    def state(self, chain, asks):
        if self.down:
            raise ip.Unread('old state unread')
        out = []
        for a, b, w in asks:
            n, bal = 0, 10 ** 21 if any(x[1] == a for x in self.txs) else 0      # whoever signs had money; the others start empty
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
                out.append({'transactions': [{'from': f, 'to': t, 'value': hex(v * E), 'hash': hex(k), 'blockNumber': hex(k), 'input': call(list(got)) if got else '0x'}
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


if __name__ == '__main__':
    unittest.main()
