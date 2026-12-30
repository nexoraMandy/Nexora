"""Tests of the search of new Robinhood tokens (search.py): who is looked at, in which order, and what goes to the keeper of the top 10.
Uso: python3 -m unittest scripts/radar/test_search.py"""
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))
import search  # noqa: E402
import top10  # noqa: E402
from test_top10 import NOW, good, tok  # noqa: E402


class Search(unittest.TestCase):
    def test_what_is_on_the_list_or_out_for_good_is_not_looked_at(self):
        work = {'tokens': {tok(1): {'st': 'CLEAN'}, tok(2): {'st': 'REJECTED', 'why': ['DEV_SOLD']}, tok(3): {'st': 'REJECTED', 'why': ['VOLUME_24H_LOW']}, tok(4): {'cm': {'at': NOW}}, tok(5): {'st': 'REJECTED', 'why': ['NO_VOLUME_48H']}}}
        rows = [{'token': tok(6), 'gateReasons': ['HONEYPOT']}, {'token': tok(7), 'gateReasons': ['VOLUME_24H_LOW']}, {'token': tok(3), 'gateReasons': ['HONEYPOT']}]
        out = search.closed({'list': [{'token': tok(8)}]}, work, rows, {'veto': [{'token': tok(9)}]})
        self.assertLessEqual({tok(i) for i in (1, 2, 4, 6, 8, 9)}, out)
        self.assertFalse(out & {tok(i) for i in (3, 5, 7)})                 # a weak market can change: the keeper knows better than the old run (3)

    def test_wallets_of_the_map_that_bought_it_in_the_last_day(self):
        e = lambda i, w, **kw: dict({'side': 'buy', 'token': tok(i), 'wallet': w, 'at': NOW - 60}, **kw)       # noqa: E731
        self.assertEqual(search.bought({'events': [e(1, 'a'), e(1, 'a'), e(1, 'b'), e(2, 'a', side='sell'), e(3, 'a', at=NOW - 90000), e(4, 'a', token='x')]}, NOW), {tok(1): 2})

    def test_order(self):
        rows = {tok(i): good(i, volume={'h24': v}) for i, v in ((1, 9e4), (2, 1e4), (3, 5e4), (4, 6e4), (5, 7e4))}
        self.assertEqual(search.order(rows, {tok(1): {}}, {tok(2): 3}, {tok(5)}), [tok(i) for i in (2, 4, 3, 5, 1)])

    def test_only_a_whole_reading_with_nothing_against_it_passes(self):
        self.assertEqual(search.judge({'result': {'passed': True, 'reasons': []}}), [])
        self.assertEqual(search.judge({'result': {'passed': False, 'reasons': []}}), ['DEEP_INCOMPLETE'])
        self.assertEqual(search.judge({'result': {'passed': True, 'reasons': ['DEV_SOLD']}}), ['DEV_SOLD'])
        self.assertIsNone(search.judge({'error': 'x'}))
        self.assertIsNone(search.judge({}))

    def test_a_source_that_did_not_answer_is_read_again_sooner_than_a_refusal(self):
        for why, k, wait in ((['TRADES_UNAVAILABLE'], 'unread', 3600), (['SCAN_TIMEOUT'], 'unread', 3600), (['TOO_FEW_SELLERS'], 'no', 5 * 3600), (['DEV_SOLD', 'POOL_UNREAD'], 'veto', 30 * 86400)):
            self.assertEqual(search.outcome(why), k)
            self.assertFalse(search.due({tok(1): {'at': NOW - wait + 1, 'k': k}}, tok(1), NOW))
            self.assertTrue(search.due({tok(1): {'at': NOW - wait, 'k': k}}, tok(1), NOW))
        self.assertTrue(search.due({}, tok(1), NOW))

    def test_what_goes_to_the_keeper(self):
        rows = {tok(i): good(i) for i in range(1, 6)}
        prev = {'tokens': [{'token': tok(2), 'sym': 'T2', 'at': NOW - 60}, {'token': tok(9), 'sym': 'T9', 'at': NOW - top10.FOUND_KEEP_S}, {'token': tok(8), 'sym': 'T8', 'at': NOW - 90}],
                'seen': {tok(1): {'at': NOW - 9999, 'k': 'no', 'why': ['x'], 's': 'T1'}, tok(7): {'at': NOW - 31 * 86400, 'k': 'veto', 'why': ['DEV_SOLD'], 's': 'T7'}}}
        got = {tok(1): {'result': {'passed': True, 'reasons': []}, 'links': [{'a': tok(900), 'u': 50, 's': 0, 'h': 40, 'n': 1, 'at': 5, 'last': 9, 'b': 1}]},
               tok(2): {'result': {'passed': False, 'reasons': ['DEV_SOLD']}}, tok(3): {'error': 'x'}}
        tokens, book = search.settle(prev, got, rows, NOW)
        self.assertEqual([x['token'] for x in tokens], [tok(1), tok(8)])
        self.assertEqual(tokens[0]['links'], [{'a': tok(900), 'u': 50, 's': 0, 'h': 40, 'n': 1, 'at': 5}])
        self.assertEqual({t: s['k'] for t, s in book.items()}, {tok(2): 'veto'})
        work = {'tokens': {}, 'events': []}
        top10.merge_found(work, json.loads(json.dumps(tokens)), {tok(900): 80.0}, NOW)
        self.assertEqual(sorted(work['tokens']), [tok(1), tok(8)])
        self.assertEqual(work['tokens'][tok(1)]['lk'][0]['a'], tok(900))

    def test_without_the_lists_nothing_is_searched(self):
        """What is out for good is written there: a search that did not read them could bring it back."""
        with tempfile.TemporaryDirectory() as d, mock.patch.object(search, 'trading_now', side_effect=AssertionError('asked')):
            with self.assertRaises(RuntimeError):
                search.main(d, d)
            (Path(d) / 'search.json').write_text(json.dumps({'at': search.time.time() - 60}))
            search.main(d, d)                                              # a minute after the last one: nothing to do

    def test_the_workflow(self):
        root = top10.ROOT
        y, keep = (root / '.github/workflows/radar-search.yml').read_text(), (root / 'scripts/radar/keepers.sh').read_text()
        self.assertIn('radar-search', keep)
        for f in ('top10.json', 'top10_work.json', 'activity.json', 'search.json'):
            self.assertIn(f, re.search(r'for f in (.*?); do', y).group(1).split())


if __name__ == '__main__':
    unittest.main()
