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

    def test_a_slice_worth_a_lot_refuses_sooner_and_ten_percent_is_watched(self):
        """Owner, 29/12/2026: "deixe 10% em observação e abaixe de 20% pra 15% se o suply for de mais de 20k" """
        lv = lambda k, now, value=0: H.level({'items': [(k, H.worth({'now': now, 'peak': now}, value))]})[0]      # noqa: E731
        self.assertEqual([lv('GROUP', 18.7, 58956), lv('GROUP', 18.7, 140000), lv('DEV_GROUP', 15, 140000), lv('DEV_GROUP', 14.9, 900000), lv('GROUP', 20), lv('GROUP', 15, 133000)],
                         ['alert', 'refuse', 'refuse', 'alert', 'refuse', 'alert'])      # $WANK: 18.7% worth US$ 11 thousand
        self.assertEqual(lv('SNIPER', 15), 'refuse')
        heavy = lambda k, now, lv='alert': H.heavy({'hd': {'lv': lv, 'it': [{'k': k, 'now': now}]}})      # noqa: E731
        self.assertEqual([heavy('GROUP', 10), heavy('GROUP', 9.9), heavy('SNIPER', 5.5), heavy('SNIPER', 12), heavy('RISE', 40), heavy('GROUP', 30, 'refuse')], [True, False, False, True, False, False])
        self.assertFalse(H.heavy({}))
        self.assertEqual(H.codes({'it': [{'k': 'GROUP', 'now': 16, 'usd': 25000}]}), ['GROUP_HOLDS_SUPPLY'])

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
        two = world([(50_000, POOL, P[0], 36), (90_000, P[0], P[1], 20)], P)      # the same 3.6% in two wallets of one person ($BRAIN): nothing to say
        self.assertEqual(H.level(H.judge('robinhood', {**two, 'supply': 500}, 't', paid={P[1]: P[0]}))[0], 'watch')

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

    def test_one_payer_behind_the_largest_holders(self):
        """the farm of Ink: many wallets, little in each, the same first money. A payer nobody could name (0) ties nobody"""
        P = [w(i) for i in range(1, 21)]
        d = world([(50_000 + 977 * i, POOL, a, 30) for i, a in enumerate(P)], P, 20_000)      # 0.15% each: 3% all together
        lv = lambda n, of=20: H.level(H.judge('robinhood', d, 't', paid={a: w(99) if i < n else 0 for i, a in enumerate(P[:of])}))      # noqa: E731
        self.assertEqual([lv(10)[0], lv(9)[0], lv(5)[0], lv(4)[0], lv(0)[0]], ['refuse', 'alert', 'alert', None, None])
        self.assertEqual(lv(9, 9)[0], None)                 # nine read of twenty: too few to say
        k, f = lv(10)[1][0]
        self.assertEqual((k, f['n'], f['of'], f['now'], H.codes(H.verdict({'items': [(k, f)]}))), ('PAYER', 10, 20, 1.5, ['ONE_PAYER_HOLDS_SUPPLY']))

    def climb(self, buys):
        """a pool where the price goes from 1 to 9 while `buys` [(wallet, money)] go in, two swaps each"""
        P = sorted({a for a, _ in buys if a})
        moves, S, n = [], [], len(buys) * 6
        for i in range(n):
            a, q = buys[i % len(buys)]
            v = 1_000 + i
            moves.append((50_000 + 4_001 * i, POOL, a or '0x' + 'c' * 40, v))
            S.append((50_000 + 4_001 * i, i, f'h{50_000 + 4_001 * i}-{i}', v, -q, int((1 + 8 * i / n) ** .5 * 2 ** 96)))
        return {**world(moves, P, 100 * n * 1_000), 'S': S}

    def test_who_made_the_price_rise(self):
        rest = [(w(i), 10) for i in range(2, 9)]
        find = lambda d, **k: [f for x, f in H.judge('robinhood', d, 't', **k)['items'] if x == 'RISE']      # noqa: E731
        one = find({**self.climb([(w(1), 60), *rest]), 'supply': 60_000})
        self.assertEqual((len(one), one[0]['w'], one[0]['rise'] > H.RISEN, one[0]['up'] >= 2), (1, [w(1)], True, True))
        self.assertEqual(find({**self.climb([(None, 60), *rest]), 'supply': 60_000}), [])      # nobody knows who it was: nobody is accused
        self.assertEqual(find(self.climb([(w(1), 12), *rest])), [])
        self.assertTrue(find({**self.climb([(w(1), 60), *rest]), 'supply': 60_000}, dev={w(1)})[0]['dev'])
        j = {'items': [('RISE', {'n': 1, 'now': 60.0, 'peak': 60.0, 'rise': 90.0, 'up': 9.0, 'w': [w(1)]})]}
        self.assertEqual(H.level(j)[0], 'alert')            # however much: it is told, and never refuses by itself
        self.assertEqual(H.public({**H.verdict(j), 'at': 5}), {'lv': 'alert', 'at': 5, 'ck': 5, 'it': [{'k': 'RISE', 'n': 1, 'now': 60.0, 'peak': 60.0, 'rise': 90.0, 'up': 9.0}]})
        j['items'][0][1]['now'] = 1.0
        self.assertEqual(H.level(j)[0], None)               # it put the money and is out

    # ---- the robots
    def go(self, w, held, j=None, now=10_000.0, **k):
        """one turn with the network replaced: `held` = % the flagged wallets hold now, `j` = what a whole reading would say"""
        H.recount = lambda c, t, hd: [x.update(now=held) for x in hd['it']]
        H.read = lambda *a, **q: {'bal': __import__('collections').Counter(), 'people': set(), 'supply': 1, 'head': 1}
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
        other = [('SNIPER', {'n': 1, 'now': 40.0, 'peak': 40.0, 'w': [w(3)]})]
        self.assertEqual(self.go(t, 3, other, now=20_100.0), ({'t': ['SNIPER_HOLDS_SUPPLY']}, set()))      # they left, and somebody else has it now: still out
        self.assertEqual(self.go(t, 3, [], now=20_200.0), ({}, {'t'}))        # they left
        self.assertFalse(H.out(t))

    def test_what_an_older_rule_refused_is_read_again(self):
        """$INKAT was refused by a count that was wrong: counting the same wallets again would keep it out for ever"""
        big = [('GROUP', {'n': 2, 'now': 30.0, 'peak': 31.0, 'how': ['token'], 'dev': False, 'w': [w(1), w(2)]})]
        old = lambda: {'lv': 'refuse', 'it': [{'k': 'GROUP', 'n': 283, 'now': 48.0, 'peak': 50.0}], 'w': [w(1)], 'i': [[0]], 'at': 9_990, 'r': 2}      # noqa: E731
        t = {'hd': old()}
        self.assertEqual(self.go(t, 48), ({}, {'t'}))       # nothing there by the rule of today: the filter reads it again
        self.assertEqual((t['hd'], t['hl']), ({'lv': None, 'at': 10_000, 'r': H.RULE}, 0))      # a mistake, not somebody who left: the memory forgets it (behind.py)
        t = {'hd': old()}
        self.assertEqual(self.go(t, 48, big), ({}, set()))      # still too much by the rule of today: it stays out, and nothing is said twice
        self.assertEqual((H.out(t), t['hd']['r'], t['hd']['it'][0]['n']), (True, H.RULE, 2))
        self.assertEqual(self.go(t, 30, [], now=10_100.0), ({}, set()))      # read once, not at every turn

    def test_the_worth_of_the_slice_follows_the_price(self):
        """16% of a token of US$ 100 thousand is watched; when the token is worth 130 thousand the slice passes the limit, and falling back does not bring it back by itself"""
        t = {'hd': {'lv': 'alert', 'it': [{'k': 'GROUP', 'n': 2, 'now': 16.0, 'peak': 16.0, 'ix': [0]}], 'w': [w(1)], 'at': 9_990, 'r': H.RULE}}
        H.recount = lambda c, t, hd: [x.update(now=held) for x in hd['it']]
        H.read = None
        go = lambda value: H.run({'t': (t, 1, set(), None, value)}, 'robinhood', 10_000.0, log=lambda *a: None)      # noqa: E731
        held = 16.0
        self.assertEqual((go(100_000), H.heavy(t)), (({}, set()), True))
        self.assertEqual((go(130_000), H.out(t), H.heavy(t)), (({'t': ['GROUP_HOLDS_SUPPLY']}, set()), True, False))
        self.assertEqual((go(100_000), H.out(t)), (({}, set()), True))
        self.assertNotIn('usd', H.public({**t['hd'], 'it': [{**x, 'how': []} for x in t['hd']['it']]})['it'][0])

    def test_payers_come_after_every_token_was_read(self):
        """the dev with most of it first; who paid the large holders is asked in the same turn, and the token is judged with the answer"""
        import collections
        order, P = [], [w(1), w(2)]
        H.read = lambda c, t, b, pool, swaps: order.append(t) or {'bal': collections.Counter({P[0]: 30, P[1]: 30}), 'people': set(P), 'supply': 1000, 'head': 9}
        said = {}
        H.judge = lambda c, d, t, dev, paid=None, value=None: said.update({t: paid}) or {'items': []}
        keep, H.payers, H.rpc.head = (H.payers, H.rpc.head), lambda c, ws, h, end, first=None: {a: w(7) for a in ws}, lambda c: 100
        try:
            items = {t: ({'e': {'mint': {'block': 1}, 'deep': {'holdPct': p}}}, 1, set()) for t, p in (('a', 1), ('b', 70), ('c', 0))}
            pay = {}
            H.run(items, 'robinhood', 10_000.0, pay, log=lambda *a: None)
        finally:
            H.payers, H.rpc.head = keep
        self.assertEqual(order, ['b', 'a', 'c'])
        self.assertEqual(pay, dict.fromkeys(P, w(7)))
        self.assertEqual((said['b'], items['a'][0]['hd']), (dict.fromkeys(P, w(7)), {'lv': None, 'at': 10_000, 'r': H.RULE}))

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
        self.assertEqual(set(H.public({**hd, 'at': 1})['it'][0]), {'k', 'n', 'now', 'peak', 'how'})      # nothing of the count is public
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

    def group(self, now, k='GROUP', W=(1, 2)):
        return [(k, {'n': len(W), 'now': now, 'peak': 16.0, 'how': ['token'], 'dev': False, 'w': [w(i) for i in W]})]

    def test_a_group_on_its_way_out_is_told_until_it_is_out(self):
        t, say = {}, lambda: [(x['now'], x.get('was')) for x in H.public(t['hd'])['it']]      # noqa: E731
        self.go(t, 0, self.group(15.0))
        self.assertEqual(say(), [(15.0, None)])
        self.go(t, 14.0, now=10_100.0)
        self.assertEqual(say(), [(14.0, None)])             # a little less is not leaving
        self.go(t, 9.0, now=10_200.0)
        self.assertEqual(say(), [(9.0, 15.0)])
        self.go(t, 9.0, [], now=13_700.0)                   # the hourly reading: under the limit now, and the alert does not vanish halfway out
        self.assertEqual((t['hd']['lv'], say(), t['hd']['w']), ('alert', [(9.0, 15.0)], [w(1), w(2)]))
        self.go(t, 6.0, self.group(6.0), now=17_400.0)
        self.assertEqual(say(), [(6.0, 15.0)])
        self.go(t, .4, now=17_500.0)
        self.assertEqual((t['hd']['lv'], 'it' in t['hd']), (None, False))      # out

    def test_a_group_that_stopped_leaving_is_not_leaving_for_ever(self):
        for left, lv in ((12.0, 'alert'), (7.0, None)):     # still too much: the alert stays without the story; under the limit: nothing left to say
            t = {}
            self.go(t, 0, self.group(16.0))
            self.go(t, left, now=10_100.0)
            self.assertTrue(H.leaving(t['hd']['it'][0]))
            self.go(t, left, now=10_100.0 + H.STILL_S, j=self.group(left))
            self.assertEqual((t['hd']['lv'], [x.get('was') for x in H.public({'it': [], **t['hd']})['it']]), (lv, [None] if lv else []))

    def test_the_same_group_with_more_wallets_keeps_its_story(self):
        t = {}
        self.go(t, 0, self.group(18.0))
        self.go(t, 11.0, self.group(11.0, W=(1, 2, 3, 4)), now=13_700.0)
        self.assertEqual([(x['now'], x['was']) for x in H.public(t['hd'])['it']], [(11.0, 18.0)])
        self.go(t, 11.0, self.group(11.0, W=(7, 8, 9)), now=17_400.0)      # others: their story begins now
        self.assertEqual([(x['now'], x.get('was')) for x in H.public(t['hd'])['it']], [(11.0, None), (11.0, 18.0)])

    def test_refused_that_is_leaving_comes_back_with_the_alert(self):
        t = {'e': {'mint': {'block': 1}}}
        self.go(t, 0, self.group(39.0))
        self.assertEqual(self.go(t, 12.0, self.group(12.0), now=10_100.0), ({}, {'t'}))
        self.assertEqual(t['hl'], 1)                        # they held it and left: the memory keeps them (behind.py)
        self.assertEqual((t['hd']['lv'], [(x['now'], x['was']) for x in H.public(t['hd'])['it']]), ('alert', [(12.0, 39.0)]))

    def test_who_made_it_rise_stays_between_two_readings_of_the_trades(self):
        t, V4, asked = {}, '0x' + 'a' * 64, []
        rise = [('RISE', {'n': 1, 'now': 8.0, 'peak': 9.0, 'rise': 50.0, 'up': 4.0, 'w': [w(1)]})]
        H.recount = lambda c, t, hd: [x.update(now=7.0) for x in hd['it']]
        H.read = lambda c, t, b, pool, swaps: asked.append(swaps) or {'bal': __import__('collections').Counter(), 'people': set(), 'supply': 1, 'head': 1}
        H.judge = lambda *a, **q: {'items': rise if asked[-1] else []}
        for now in (1e6, 1e6 + 3_700, 1e6 + 7_400, 1e6 + H.SWAPS_S):
            H.run({'t': (t, 1, set(), V4)}, 'robinhood', now, log=lambda *a: None)
            self.assertEqual([(x['k'], x['rise']) for x in H.public(t['hd'])['it']], [('RISE', 50.0)])
        self.assertEqual(asked, [True, False, False, True])
        self.assertFalse(H.out(t))

    def test_a_new_token_waits_for_who_paid_its_holders(self):
        import collections
        P = [w(i) for i in range(1, 13)]
        H.read = lambda c, t, b, pool, swaps: {**world([(50_000 + 977 * i, POOL, a, 30) for i, a in enumerate(P)], P, 20_000)}
        keep, H.payers = H.payers, lambda c, ws, h, end, first=None: got
        try:
            t, on, got = {'e': {'mint': {'block': 1}}}, {'e': {'mint': {'block': 1}}, 'sh': 1}, {}
            for turn in range(3):
                H.run({'t': (t, 1, set()), 'on': (on, 1, set())}, 'robinhood', 10_000.0 + 60 * turn, {}, log=lambda *a: None)
                self.assertEqual((H.suspect(t), H.suspect(on), t['hd']['q'], t['hd']['pt']), (turn < 2, False, 12, turn + 1))      # three turns without an answer: it goes in
            t, got, pay = {'e': {'mint': {'block': 1}}}, dict.fromkeys(P, w(99)), {}
            self.assertEqual(H.run({'t': (t, 1, set())}, 'robinhood', 10_000.0, pay, log=lambda *a: None)[0], {'t': ['ONE_PAYER_HOLDS_SUPPLY']})      # said in the turn the answer came
            t = {'e': {'mint': {'block': 1}}}
            H.run({'t': (t, 1, set())}, 'robinhood', 10_000.0, {}, log=lambda *a: None, pay_s=0)
            self.assertEqual((H.suspect(t), t['hd']['q'], t['hd'].get('pt')), (True, 12, None))      # no time was left to ask: not a failure
        finally:
            H.payers = keep
        self.assertIsInstance(collections.Counter(), dict)

    def test_first_money_by_halves_and_never_from_who_only_delivers(self):
        born = {w(1): 700, w(2): 700, w(3): 40_000, w(4): 9}
        state = lambda a, b: int(b >= born[a])              # noqa: E731
        tx = {700: [{'to': w(1), 'value': '0x1', 'from': w(90), 'input': '0x'}, {'to': '0x' + 'd' * 40, 'value': '0x2', 'from': w(90), 'input': '0x' + w(2)[2:]}],
              40_000: [{'to': sorted(H.ENTRY)[0], 'value': '0x0', 'from': w(91), 'input': '0x' + w(3)[2:]}], 9: [{'to': w(4), 'value': '0x1', 'from': w(92), 'input': '0x'}]}
        keep = H._old, H.rpc.batch
        H._old = lambda c, calls, k, end: [hex(state(p[0], int(p[1], 16)) if m == 'eth_getBalance' else 0) for m, p in calls]
        H.rpc.batch = lambda c, calls, **k: [{'transactions': tx[int(p[0], 16)]} if m == 'eth_getBlockByNumber' else hex(5_000 if p[0] == w(92) else 3) for m, p in calls]
        try:
            far = __import__('time').time() + 60
            self.assertEqual(H.payers('robinhood', list(born), 50_000_000, far), {w(1): w(90), w(2): w(90), w(3): 0, w(4): 0})      # 4: a service
            self.assertEqual(H.payers('base', [w(3), w(4)], 50_000_000, far, {w(3): 2_000_000, w(4): 5}), {w(3): '', w(4): 0})      # Base: there long before the token is not the same as nobody told
        finally:
            H._old, H.rpc.batch = keep

    def test_a_token_with_too_many_transfers_is_not_read(self):
        """it would take the memory of the robot: a failure that is not repeated at every turn, and that holds nobody at the door"""
        rpc, asked = H.rpc, []
        keep, most = rpc.call, H.MOST
        log = lambda i: {'blockNumber': hex(200 + i), 'logIndex': '0x0', 'transactionHash': f'h{i}', 'topics': ['t', '0x' + w(1)[2:].zfill(64), '0x' + w(2)[2:].zfill(64)], 'data': '0x5'}      # noqa: E731
        rpc.call = lambda c, m, p, **k: asked.append(m) or [log(i) for i in range(10)]
        try:
            H.MOST = 25
            with self.assertRaises(rpc.TooMany):
                self.keep[1]('robinhood', 't', 0, head=60_000_000)
            self.assertLess(len(asked), 13)                 # it stops asking, and does not split the window
            H.read, t = self.keep[1], {'e': {'mint': {'block': 1}}}
            head, rpc.head = rpc.head, lambda c: 60_000_000
            H.run({'t': (t, 1, set())}, 'robinhood', 1e6, {}, log=lambda *a: None)
            n = len(asked)
            H.run({'t': (t, 1, set())}, 'robinhood', 1e6 + 7_200, {}, log=lambda *a: None)
            self.assertEqual((H.suspect(t), 'hd' in t, len(asked)), (False, False, n))
            H.run({'t': (t, 1, set())}, 'robinhood', 1e6 + 90_000, {}, log=lambda *a: None)
            self.assertGreater(len(asked), n)               # tomorrow it is tried again
            rpc.head = head
        finally:
            rpc.call, H.MOST = keep, most

    def test_not_read_three_times_does_not_hold_a_token_for_ever(self):
        t = {'e': {'mint': {'block': 1}}}
        for _ in range(3):
            self.assertTrue(H.suspect(t))
            H.recount, H.read = None, None                  # both fail
            H.run({'t': (t, 1, set())}, 'robinhood', 5.0e5, log=lambda *a: None)
        self.assertFalse(H.suspect(t))


if __name__ == '__main__':
    unittest.main()
