"""The renewal of the map's wallets (30/12/2026): who stays, who is left out and why; the bar does not go down and nobody comes back by the side door."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parents[1])]
import renew_map as R  # noqa: E402
import wallets_v3 as V  # noqa: E402


def W(i):
    return '0x' + f'{i:040x}'


def row(i, score=80, chain='robinhood', **k):
    return {'address': W(i), 'status': 'WATCHLIST', 'score': score, 'reasons': [], 'syncWith': [], 'stats': {'closed': 9, 'realized_pnl_usd': 900, 'without_best_usd': 300}, 'positions': [], **k}


class Choose(unittest.TestCase):
    cands = [(W(1), 90, 'robinhood'), (W(2), 85, 'ink'), (W(3), 80, 'robinhood'), (W(4), 75, 'base')]

    def test_the_best_stay_and_the_places_have_an_end(self):
        stay, off = R.choose(self.cands, {}, {}, want=3)
        self.assertEqual((stay, off), ([W(1), W(2), W(3)], {W(4): 'NO_ROOM'}))

    def test_one_that_is_out_leaves_its_place(self):
        stay, off = R.choose(self.cands, {W(1): 'EMPTIED'}, {}, want=3)
        self.assertEqual((stay, off), ([W(2), W(3), W(4)], {W(1): 'EMPTIED'}))

    def test_the_same_first_money_counts_once(self):
        src = {'f': W(77), 'svc': False}
        self.assertEqual(R.choose(self.cands, {}, {W(1): src, W(3): src})[1], {W(3): 'SHARED_FUNDER'})
        self.assertEqual(R.choose(self.cands, {}, {W(1): {**src, 'svc': True}, W(3): {**src, 'svc': True}})[1], {}, 'a bridge or an exchange pays everybody')
        self.assertEqual(R.choose(self.cands, {W(1): 'IDLE'}, {W(1): src, W(3): src})[1], {W(1): 'IDLE'}, 'the other one is not on the map')
        self.assertEqual(R.choose(self.cands, {}, {W(3): {'f': W(1), 'svc': False}})[1], {W(3): 'SAME_HAND'})
        self.assertEqual(R.choose(self.cands, {W(1): 'SIDE_WALLET'}, {W(3): {'f': W(1), 'svc': False}})[1][W(3)], 'BAD_MONEY')


class Together(unittest.TestCase):
    """The same second, again and again: who follows, who is followed, and who moves as one (measured on 30/12/2026: one wallet of the map was followed within a second in 19 of 20 tokens)."""

    def pair(self, gaps, both=None):
        T = [('robinhood', f't{i}') for i in range(both or len(gaps))]
        e = {W(1): {t: 1000 * i for i, t in enumerate(T)}, W(2): {t: 1000 * i + (.1 * gaps[i] // 1 if i < len(gaps) else 500) for i, t in enumerate(T)}}
        place = {(W(1), t): (10_000 * i, 5) for i, t in enumerate(T)} | {(W(2), t): (10_000 * i + (gaps[i] if i < len(gaps) else 5000), 6) for i, t in enumerate(T)}
        pairs = R.together([W(1), W(2)], e)
        return R.verdict(pairs, e, place)

    def test_the_one_that_follows_leaves_and_the_one_that_is_followed_stays(self):
        self.assertEqual(self.pair([3, 4, 5, 6, 3]), {W(2): 'COPIES_ANOTHER'})

    def test_now_one_now_the_other_is_a_group(self):
        T = [('ink', f't{i}') for i in range(4)]
        e = {w: {t: 1000 * i for i, t in enumerate(T)} for w in (W(1), W(2))}
        place = {(W(1), t): (100 * i + i % 2, 1) for i, t in enumerate(T)} | {(W(2), t): (100 * i + 1 - i % 2, 1) for i, t in enumerate(T)}
        self.assertEqual(R.verdict(R.together([W(1)], e), e, place), {W(1): 'SYNCHRONIZED_ENTRIES'})
        self.assertEqual(self.pair([0, 0, 0]), {W(1): 'SYNCHRONIZED_ENTRIES', W(2): 'SYNCHRONIZED_ENTRIES'}, 'the same block three times')

    def test_a_few_among_many_is_chance(self):
        self.assertEqual(self.pair([3, 4, 5], both=30), {})
        self.assertEqual(self.pair([3, 4]), {})


class Map(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        (Path(self.dir.name) / 'data').mkdir()
        self.addCleanup(self.dir.cleanup)
        p = mock.patch.object(V, 'ROOT', Path(self.dir.name))
        p.start()
        self.addCleanup(p.stop)

    def renewal(self, **k):
        (Path(self.dir.name) / 'data/nexora_map_renewal.json').write_text(json.dumps({'off': {W(1): 'EMPTIED'}, 'scoresAt': {'robinhood': 'A'}, **k}))

    def kept(self, at='A', **k):
        return [w['address'] for w in V.kept_wallets({'chain': 'robinhood', 'observedAt': at, 'wallets': [row(1), row(2, 70)]}, **k)]

    def test_who_was_left_out_is_not_on_the_map(self):
        self.assertEqual(self.kept(), [W(1), W(2)])
        self.renewal()
        self.assertEqual(self.kept(), [W(2)])
        self.assertEqual(self.kept(renewed=False), [W(1), W(2)], 'the renewal itself looks at everybody')
        self.assertEqual(self.kept(at='B'), [W(1), W(2)], 'a new full reading: the old renewal says nothing about it')

    def test_what_one_network_found_counts_on_all(self):
        scores = {'robinhood': {'wallets': [row(1)]}, 'ink': {'wallets': [row(1, syncWith=[W(5)]), row(2, reasons=['SHARED_FUNDING_GROUP:X']), row(3, reasons=['BOT_HIGH_FREQUENCY'])]}, 'base': {'wallets': []}}
        self.assertEqual(R.elsewhere(scores), {W(1): 'SYNCHRONIZED_ENTRIES', W(2): 'COORDINATED_GROUP', W(3): 'BOT'})

    def test_the_page_says_who_left_and_why_on_every_network(self):
        import export_watchlist as X
        self.renewal(scoresAt={'robinhood': 'B', 'ink': 'B'}, off={W(1): 'EMPTY'})
        # (a wallet of Solana is on the same map; this renewal does not read its network, so it did not "leave")
        before = {'scoresAt': 'A', 'list': [[W(1), 80, 'robinhood'], [W(2), 70, 'robinhood'], [W(3), 75, 'ink'], [W(4), 66, 'ink'], ['9duE21Pvu1j2fbnHB378encL9NtkaStkedLMGJiR52CJ', 65.1, 'solana']]}
        v3 = {'scores': {'chain': 'robinhood', 'observedAt': 'B', 'wallets': [row(1, 81), row(2, 71)]},
              'ink': {'scores': {'chain': 'ink', 'observedAt': 'B', 'wallets': [row(3, 40), row(5, 90), row(2, 88), {'address': W(4), 'status': 'NO_DATA', 'reasons': []}]}}}
        got = X.renewed(before, v3, V.renewal()['off'])
        self.assertEqual([(x['a'], x['c']) for x in got['in']], [(W(5), 'ink')])
        self.assertEqual([(x['a'], x['c'], x['why']) for x in got['out']], [(W(1), 'robinhood', 'EMPTY'), (W(3), 'ink', 'FAILED_REVIEW'), (W(4), 'ink', 'NO_DATA')])

    def test_one_line_for_each_address(self):
        for c in ('robinhood', 'ink'):
            self.assertIn(c, dict((c, f) for c, f in R.FILES))
        scores = {'robinhood': {'chain': 'robinhood', 'observedAt': 'A', 'wallets': [row(1, 70)]}, 'ink': {'chain': 'ink', 'observedAt': 'A', 'wallets': [row(1, 95), row(2, 80)]}}
        self.assertEqual(R.candidates(scores), [(W(2), 80, 'ink'), (W(1), 70, 'robinhood')])


if __name__ == '__main__':
    unittest.main()
