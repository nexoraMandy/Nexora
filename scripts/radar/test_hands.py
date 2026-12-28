"""python3 -m unittest scripts/radar/test_hands.py   (no network)"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hands as H      # noqa: E402

POOL = '0x' + 'f' * 40
w = lambda i: '0x' + f'{i:040x}'      # noqa: E731


def world(moves, people, supply=1000):
    bal = {}
    T = [(b, i, f'h{b}-{i}', x, y, v) for i, (b, x, y, v) in enumerate(moves)]
    for _, _, _, x, y, v in T:
        bal[x] = bal.get(x, 0) - v
        bal[y] = bal.get(y, 0) + v
    import collections
    return {'T': T, 'S': [], 'people': set(people), 'supply': supply, 'bal': collections.Counter(bal), 'birth': 100, 'head': 10 ** 6, 'near': 3000}


class Hands(unittest.TestCase):
    def test_same_block_once_is_chance_twice_is_a_group(self):
        P = [w(i) for i in range(1, 5)]
        once = world([(500, POOL, P[0], 60), (500, POOL, P[1], 60), (900, POOL, P[0], 5), (950, POOL, P[1], 5)], P)
        self.assertEqual(H.groups(once, 2)[0], [])
        two = world([(500, POOL, P[0], 60), (500, POOL, P[1], 60), (900, POOL, P[0], 60), (900, POOL, P[1], 60)], P)
        self.assertEqual(H.groups(two, 2)[0], [({P[0], P[1]}, ['together'])])
        lv, why = H.level(H.judge('robinhood', two, 't'))
        self.assertEqual((lv, why[0][0], why[0][1]['now']), ('refuse', 'GROUP', 24.0))

    def test_token_passed_on_ties_and_a_prize_does_not(self):
        P = [w(i) for i in range(1, 60)]
        d = world([(500, POOL, P[0], 120), (600, P[0], P[1], 40)], P)
        self.assertEqual(H.groups(d, 2)[0], [({P[0], P[1]}, ['token'])])
        self.assertEqual(H.level(H.judge('robinhood', d, 't'))[0], 'alert')
        prize = world([(500, POOL, P[0], 80)] + [(600 + i, P[0], P[i], 1) for i in range(1, 40)], P)
        self.assertEqual(H.groups(prize, 2)[0], [])

    def test_rewards_and_deliveries_are_not_trades(self):
        """$INKAT, 28/12/2026: a contract pays the holders, many in each transaction, and 283 wallets looked like one group with 48%"""
        P, R = [w(i) for i in range(1, 13)], '0x' + 'e' * 40
        d = world([(50_000 + 9_001 * i, POOL, a, 60) for i, a in enumerate(P)] + [(200_000 + 7_000 * k, R, a, 0) for k in range(9) for a in P], P)
        d['T'] = [(b, i, f'pay{b}' if x == R else h, x, y, v) for b, i, h, x, y, v in d['T']]
        self.assertEqual(H.groups(d, 2)[0], [])
        self.assertNotIn(H.level(H.judge('robinhood', d, 't'))[0], ('alert', 'refuse'))
        two = world([(b, POOL, a, 30) for b in (50_000, 90_000) for a in P[:3]], P)      # three wallets served by one deliverer, twice: the deliverer is what they share
        two['T'] = [(b, i, f'tx{b}', x, y, v) for b, i, _, x, y, v in two['T']]
        self.assertEqual(H.groups(two, 2)[0], [])

    def test_a_robot_in_every_block_ties_nobody(self):
        P, bot = [w(i) for i in range(1, 5)], w(30)
        moves = [m for i, a in enumerate(P) for k in range(3) for m in ((300_000 + 40_000 * i + 9_000 * k, POOL, a, 20), (300_000 + 40_000 * i + 9_000 * k, POOL, bot, 1))]
        self.assertEqual(H.groups(world(moves + [(600_000 + 9_000 * k, POOL, bot, 1) for k in range(40)], P + [bot]), 2)[0], [])

    def test_one_order_for_several_wallets_at_the_launch_is_a_group(self):
        P, R = [w(i) for i in range(1, 7)], '0x' + 'e' * 40
        def bought(at, n, first=POOL):
            d = {**world([(at, first, R, 48 * n)] + [(at, R, a, 48) for a in P[:n]], P), 'pools': {POOL}}
            d['T'] = [(b, i, 'one', x, y, v) for b, i, _, x, y, v in d['T']]
            return H.level(H.judge('robinhood', d, 't'))[0], [len(g) for g, _ in H.groups(d, 2)[0]]
        self.assertEqual(bought(150, 5), ('refuse', [5]))   # five wallets, one transaction, five seconds after the launch
        self.assertEqual(bought(150, 2)[1], [])             # two can be two customers of the same deliverer
        self.assertEqual(bought(90_000, 5)[1], [])          # and later it is a delivery
        self.assertEqual(bought(150, 5, w(77))[1], [])      # a contract that already had it: a sale made before the launch ($BRAIN)

    def test_who_takes_a_commission_ties_nobody(self):
        """$PRISM, 28/12/2026: a wallet gets a crumb of every buy made through one robot"""
        P, fee = [w(i) for i in range(1, 4)], w(50)
        d = world([m for i, a in enumerate(P) for k in range(3) for m in ((50_000 + 40_000 * i + 9_000 * k, POOL, a, 300), (50_000 + 40_000 * i + 9_000 * k, POOL, fee, 3))], P + [fee], 10_000)
        d['T'] = [(b, i, f'tx{b}', x, y, v) for b, i, _, x, y, v in d['T']]
        self.assertEqual(H.groups(d, 2)[0], [])

    def test_paid_by_the_same_wallet(self):
        P = [w(i) for i in range(1, 5)]
        d = world([(50000 + 777 * i, POOL, p, 18) for i, p in enumerate(P)], P)
        self.assertEqual(H.level(H.judge('robinhood', d, 't'))[0], 'watch' if any(x[1]['now'] >= 2 for x in H.judge('robinhood', d, 't')['items']) else None)
        j = H.judge('robinhood', d, 't', paid=dict.fromkeys(P, w(99)))
        self.assertEqual((j['items'][0][1]['how'], j['items'][0][1]['now'], H.level(j)[0]), (['payer'], 7.2, 'alert'))

    def test_sniper_inside_and_gone(self):
        s = w(1)
        inn = world([(110, POOL, s, 70)], [s])
        self.assertEqual(H.level(H.judge('robinhood', inn, 't'))[0], 'alert')
        out = world([(110, POOL, s, 170), (4000, s, POOL, 170)], [s])
        j = H.judge('robinhood', out, 't')
        self.assertEqual((H.level(j)[0], len(H.gone(j))), (None, 1))      # they left: the token can be read again

    def test_the_creator_with_most_of_it(self):
        d = world([(110, POOL, w(1), 701)], [w(1)])
        self.assertEqual(H.level(H.judge('robinhood', d, 't', dev={w(1)}))[0], 'refuse')

    def test_a_known_bad_wallet_only_raises_a_suspicion(self):
        d = world([(90000, POOL, w(1), 9)], [w(1)])
        j = H.judge('robinhood', d, 't', bad={w(1)})
        self.assertEqual(H.level(j)[0], 'watch')

    # ---- the robots
    def go(self, w, held, j=None, now=10_000.0, **k):
        """one turn with the network replaced: `held` = % the flagged wallets hold now, `j` = what a whole reading would say"""
        H.recount = lambda c, t, hd: [x.update(now=held) for x in hd['it']]
        H.read = lambda *a: {'bal': __import__('collections').Counter(), 'people': set(), 'supply': 1, 'head': 1}
        H.judge = lambda *a, **q: {'items': j or []}
        return H.run({'t': (w, 1, set())}, 'robinhood', now, log=lambda *a: None, **k)

    def setUp(self):
        self.keep = H.recount, H.read, H.judge

    def tearDown(self):
        H.recount, H.read, H.judge = self.keep

    def test_refused_and_read_again_when_they_leave(self):
        big = [('GROUP', {'n': 2, 'now': 30.0, 'peak': 31.0, 'how': ['token'], 'dev': False, 'w': [w(1), w(2)]})]
        t = {'e': {'mint': {'block': 1}}}
        self.assertFalse(H.suspect({}))                     # nothing to read it by: not held
        self.assertTrue(H.suspect(t))                       # a new token waits for this reading
        self.assertEqual(self.go(t, 30, big), ({'t': ['GROUP_HOLDS_SUPPLY']}, set()))
        self.assertTrue(H.out(t))
        self.assertEqual(self.go(t, 16, big, now=20_000.0), ({}, set()))      # still too much: nothing changes, and it is not read whole again
        self.assertTrue(H.out(t))
        self.assertEqual(self.go(t, 3, big, now=20_100.0), ({}, {'t'}))       # they left
        self.assertNotIn('hd', t)

    def test_what_an_older_rule_refused_is_read_again(self):
        """$INKAT was refused by a count that was wrong: counting the same wallets again would keep it out for ever"""
        big = [('GROUP', {'n': 2, 'now': 30.0, 'peak': 31.0, 'how': ['token'], 'dev': False, 'w': [w(1), w(2)]})]
        old = lambda: {'lv': 'refuse', 'it': [{'k': 'GROUP', 'n': 283, 'now': 48.0, 'peak': 50.0}], 'w': [w(1)], 'i': [[0]], 'at': 9_990}      # noqa: E731
        t = {'hd': old()}
        self.assertEqual(self.go(t, 48), ({}, {'t'}))       # nothing there by the rule of today: the filter reads it again
        self.assertEqual(t['hd'], {'lv': None, 'at': 10_000, 'r': H.RULE})
        t = {'hd': old()}
        self.assertEqual(self.go(t, 48, big), ({}, set()))      # still too much by the rule of today: it stays out, and nothing is said twice
        self.assertEqual((H.out(t), t['hd']['r'], t['hd']['it'][0]['n']), (True, H.RULE, 2))
        self.assertEqual(self.go(t, 30, [], now=10_100.0), ({}, set()))      # read once, not at every turn

    def test_payers_come_after_every_token_was_read(self):
        """the first turn reads them all, the dev with most of it first; who paid the big holders waits for the time that is left"""
        import collections
        order, P = [], [w(1), w(2)]
        H.read = lambda c, t, b: order.append(t) or {'bal': collections.Counter({P[0]: 30, P[1]: 30}), 'people': set(P), 'supply': 1000, 'head': 9}
        H.judge = lambda c, d, t, dev, paid=None: {'items': []}
        keep, H.payers, H.rpc.head = (H.payers, H.rpc.head), lambda c, ws, h, end: {a: w(7) for a in ws}, lambda c: 100
        try:
            items = {t: ({'e': {'mint': {'block': 1}, 'deep': {'holdPct': p}}}, 1, set()) for t, p in (('a', 1), ('b', 70), ('c', 0))}
            pay = {}
            H.run(items, 'robinhood', 10_000.0, pay, log=lambda *a: None)
        finally:
            H.payers, H.rpc.head = keep
        self.assertEqual(order, ['b', 'a', 'c'])
        self.assertEqual(pay, dict.fromkeys(P, w(7)))
        self.assertEqual(items['a'][0]['hd'], {'lv': None, 'at': 0, 'r': H.RULE})      # two of them were paid by the same wallet: judged again next

    def test_common_suspicion_leaves_no_trace(self):
        t = {}
        self.go(t, 0, [('GROUP', {'n': 2, 'now': 3.0, 'peak': 9.0, 'w': [w(1), w(2)]}), ('KNOWN', {'n': 1, 'now': 1.0, 'peak': 1.0, 'w': [w(3)]})])
        self.assertEqual(t['hd'], {'lv': None, 'at': 10000, 'r': H.RULE})

    def test_a_large_group_is_counted_again_by_its_biggest_wallets(self):
        """250 wallets with the same: only KEEP of them are kept, and while nobody leaves the group still holds the same"""
        P = [w(i) for i in range(1, 251)]
        d = world([(500 + 3 * i, POOL, a, 100 if i else 5_000) for i, a in enumerate(P)], P, 100_000)
        j = H.judge('robinhood', d, 't', paid=dict.fromkeys(P, w(999)))
        hd = H.verdict(j)
        self.assertEqual((hd['lv'], hd['it'][0]['now'], len(hd['w']), hd['w'][0]), ('refuse', 29.9, H.KEEP, P[0]))
        self.assertNotIn('b', hd['it'][0])                  # `it` is public: nothing of the count in it
        have = {a: d['bal'][a] for a in P}
        keep, H.rpc.multicall = H.rpc.multicall, lambda c, q: [hex(100_000), hex(0), hex(0)] + [hex(have['0x' + x[1][-40:]]) for x in q[3:]]
        try:
            self.keep[0]('robinhood', 't', hd)
            self.assertAlmostEqual(hd['it'][0]['now'], 29.9, 1)
            for a in P:
                have[a] //= 2
            self.keep[0]('robinhood', 't', hd)
            self.assertAlmostEqual(hd['it'][0]['now'], 14.95, 1)
        finally:
            H.rpc.multicall = keep

    def test_alert_that_grows_is_refused(self):
        t = {}
        self.assertEqual(self.go(t, 0, [('SNIPER', {'n': 1, 'now': 6.0, 'peak': 6.0, 'w': [w(1)]})]), ({}, set()))
        self.assertEqual((t['hd']['lv'], H.out(t)), ('alert', False))
        self.assertEqual(self.go(t, 22, now=10_060.0), ({'t': ['SNIPER_HOLDS_SUPPLY']}, set()))

    def test_not_read_three_times_does_not_hold_a_token_for_ever(self):
        t = {'e': {'mint': {'block': 1}}}
        for _ in range(3):
            self.assertTrue(H.suspect(t))
            H.recount, H.read = None, None                  # both fail
            H.run({'t': (t, 1, set())}, 'robinhood', 5.0e5, log=lambda *a: None)
        self.assertFalse(H.suspect(t))


if __name__ == '__main__':
    unittest.main()
