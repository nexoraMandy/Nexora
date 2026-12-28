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
        self.assertEqual(items['a'][0]['hd'], {'lv': None, 'at': 0})      # two of them were paid by the same wallet: judged again next

    def test_common_suspicion_leaves_no_trace(self):
        t = {}
        self.go(t, 0, [('GROUP', {'n': 2, 'now': 3.0, 'peak': 9.0, 'w': [w(1), w(2)]}), ('KNOWN', {'n': 1, 'now': 1.0, 'peak': 1.0, 'w': [w(3)]})])
        self.assertEqual(t['hd'], {'lv': None, 'at': 10000})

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
