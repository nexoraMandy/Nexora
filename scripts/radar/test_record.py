"""The record of every token that entered the list (record.py): python3 -m unittest scripts/radar/test_record.py"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import record  # noqa: E402

A, B, C = '0x' + 'a' * 40, '0x' + 'b' * 40, '0x' + 'c' * 40
POOL = '0x' + '1' * 64


def row(tok, px, **kw):
    return {'token': tok, 'sym': '$TKN', 'px': px, 'fdv': px * 1e9, 'pool': POOL, **kw}


class Fold(unittest.TestCase):
    def test_a_token_enters_goes_up_and_leaves_and_nothing_is_forgotten(self):
        rec = {}
        record.fold(rec, 'robinhood', {'list': [row(A, 1e-5, **{'in': 1000, 'ip': 1e-5, 'mp': 1e-5, 'ma': 1000})]}, 1010)
        self.assertEqual((rec[A]['i'], rec[A]['ip'], rec[A]['on'], rec[A]['n']), (1000, 1e-5, 1, 1))
        self.assertEqual(rec[A]['s'], 'TKN')
        self.assertAlmostEqual(rec[A]['sp'], 1e9)
        record.fold(rec, 'robinhood', {'list': [row(A, 3e-5, **{'in': 1000, 'ip': 1e-5, 'mp': 4e-5, 'ma': 1500})]}, 2000)
        self.assertEqual((rec[A]['mp'], rec[A]['ma'], rec[A]['p'], rec[A]['pa']), (4e-5, 1500, 3e-5, 2000))
        # it leaves: the refused list says when and why
        record.fold(rec, 'robinhood', {'list': [], 'rejected': [row(A, 2e-6, **{'in': 1000, 'ip': 1e-5, 'mp': 4e-5, 'ma': 1500, 'rj': 2500, 'why': ['DEV_SOLD'], 'rk': 'perm'})]}, 3000)
        self.assertEqual((rec[A]['on'], rec[A]['o'], rec[A]['w'], rec[A]['k'], rec[A]['p']), (0, 2500, ['DEV_SOLD'], 'perm', 2e-6))
        # the lists forget it: the record does not
        record.fold(rec, 'robinhood', {'list': [], 'rejected': []}, 9000)
        self.assertEqual((rec[A]['on'], rec[A]['o'], rec[A]['w'], rec[A]['mp']), (0, 2500, ['DEV_SOLD'], 4e-5))

    def test_the_highest_counts_only_while_it_was_on_the_list(self):
        rec = {}
        record.fold(rec, 'base', {'list': [row(A, 1e-5)]}, 100)
        record.fold(rec, 'base', {'list': [row(A, 2e-5)]}, 200)
        record.fold(rec, 'base', {'list': [], 'rejected': [row(A, 9e-5, rj=300, why=['VOLUME_24H_LOW'], rk='mkt')]}, 400)      # it ran after it left
        self.assertEqual((rec[A]['mp'], rec[A]['ma'], rec[A]['p']), (2e-5, 200, 9e-5))
        self.assertEqual(rec[A]['e'], 1)                           # the price at the entry came from the history, not from the robot at the minute

    def test_a_token_that_comes_back_is_on_the_list_again_with_the_same_entry(self):
        rec = {}
        record.fold(rec, 'ink', {'list': [row(A, 1e-5, **{'in': 50, 'ip': 1e-5})]}, 100)
        record.fold(rec, 'ink', {'list': [], 'rejected': [row(A, 5e-6, **{'in': 50, 'ip': 1e-5, 'rj': 150, 'why': ['NO_BUYS_LAST_60_MIN'], 'rk': 'obs'})]}, 200)
        record.fold(rec, 'ink', {'list': [row(A, 8e-6, **{'in': 50, 'ip': 1e-5})]}, 300)
        r = rec[A]
        self.assertEqual((r['on'], r['i'], r['ip'], r['n'], r['ri']), (1, 50, 1e-5, 2, 300))
        self.assertNotIn('o', r)
        self.assertNotIn('w', r)

    def test_a_robot_that_forgot_a_token_and_found_it_again_does_not_move_the_first_signal(self):
        rec = {}
        record.fold(rec, 'ink', {'list': [row(A, 1e-5, **{'in': 1000, 'ip': 1e-5, 'mp': 3e-5, 'ma': 1400})]}, 1500)
        record.fold(rec, 'ink', {'list': [], 'rejected': [row(A, 4e-6, **{'in': 1000, 'ip': 1e-5, 'mp': 3e-5, 'ma': 1400, 'rj': 2000, 'why': ['GROUP_HOLDS_SUPPLY'], 'rk': 'mkt'})]}, 2500)
        late = 1000 + 4 * 86400                                    # days later the robot, which had deleted it, gives it a new `in` and leaves it the same instant
        record.fold(rec, 'ink', {'list': [], 'rejected': [row(A, 2e-6, **{'in': late, 'ip': 2e-6, 'mp': 2e-6, 'ma': late, 'rj': late, 'why': ['GROUP_HOLDS_SUPPLY'], 'rk': 'mkt'})]}, late + 60)
        r = rec[A]
        self.assertEqual((r['i'], r['ip'], r['mp'], r['o'], r['on']), (1000, 1e-5, 3e-5, 2000, 0))
        # the robot's own moment still wins when it is the same entry (its `in` is exact, the history is hourly)
        rec = {}
        record.fold(rec, 'base', {'list': [row(B, 2e-5)]}, 5000)                                       # seen first in the history, with no `in`
        record.fold(rec, 'base', {'list': [row(B, 3e-5, **{'in': 4100, 'ip': 1.5e-5, 'mp': 3.5e-5, 'ma': 4800})]}, 8000)
        self.assertEqual((rec[B]['i'], rec[B]['ip'], rec[B]['mp']), (4100, 1.5e-5, 3.5e-5))
        self.assertNotIn('e', rec[B])

    def test_one_that_never_was_on_the_list_is_not_on_the_record(self):
        rec = {}
        record.fold(rec, 'robinhood', {'list': [], 'rejected': [row(B, 1e-5, rj=10, why=['DEV_SOLD'], rk='perm')]}, 100)      # no `in`: never shown
        self.assertEqual(rec, {})
        record.fold(rec, 'robinhood', {'list': [], 'rejected': [row(C, 1e-5, **{'in': 5, 'ip': 2e-5, 'mp': 3e-5, 'ma': 8, 'rj': 10, 'why': ['DEV_SOLD'], 'rk': 'perm'})]}, 100)
        self.assertEqual((rec[C]['i'], rec[C]['ip'], rec[C]['o'], rec[C]['on']), (5, 2e-5, 10, 0))

    def test_a_token_that_vanishes_from_every_list_left_then_with_the_reason_of_the_events(self):
        rec = {}
        record.fold(rec, 'base', {'list': [row(A, 1e-5, **{'in': 50, 'ip': 1e-5})]}, 100)
        record.fold(rec, 'base', {'list': [], 'rejected': [], 'events': [{'at': 170, 'k': 'out', 'token': A, 'why': ['PRICE_COLLAPSE']}]}, 200)
        self.assertEqual((rec[A]['on'], rec[A]['o'], rec[A]['w']), (0, 170, ['PRICE_COLLAPSE']))
        # leaving the top ten is not leaving the list
        rec = {}
        record.fold(rec, 'robinhood', {'list': [row(A, 1e-5, **{'in': 50, 'ip': 1e-5})], 'events': [{'at': 90, 'k': 'out', 'token': A, 'why': ['BELOW_THE_TOP']}]}, 100)
        self.assertEqual(rec[A]['on'], 1)

    def test_each_chain_only_touches_its_own_tokens(self):
        rec = {}
        record.fold(rec, 'base', {'list': [row(A, 1e-5)]}, 100)
        record.fold(rec, 'ink', {'list': [row(B, 1e-5)]}, 100)
        record.fold(rec, 'ink', {'list': []}, 200)
        self.assertEqual((rec[A]['on'], rec[B]['on']), (1, 0))

    def test_a_token_of_solana_keeps_the_letters_of_its_address(self):
        """02/01/2027, Solana on the same map: its addresses are base58, where A and a are two letters"""
        S, pool = '7yV9JzdVQoE5NA6A9fpU82kHoZhYJ5YV7ejuND6Kpump', 'Fm1zoHFhzSnvXxGzWq5dQRDWvbN1Jp1vNf4yp6G8pump'
        rec = record.fold({}, 'solana', {'list': [{'token': S, 'sym': '$PIXEL', 'px': 2e-5, 'fdv': 20000, 'pool': pool, 'in': 900, 'ip': 1e-5}]}, 1000)
        self.assertEqual(list(rec), [S])
        self.assertEqual((rec[S]['c'], rec[S]['u'], rec[S]['ip'], rec[S]['on']), ('solana', pool, 1e-5, 1))
        record.fold(rec, 'solana', {'list': [], 'rejected': [{'token': S, 'px': 1e-6, 'in': 900, 'rj': 1500, 'why': ['DEV_SOLD'], 'rk': 'perm'}]}, 2000)
        self.assertEqual((rec[S]['on'], rec[S]['o'], rec[S]['w']), (0, 1500, ['DEV_SOLD']))
        self.assertIn(('sol', 'solana'), record.LISTS)

    def test_bad_rows_do_not_break_it(self):
        rec = {}
        record.fold(rec, 'base', {'list': [None, {'token': 'x'}, {'token': A, 'px': 'nan', 'sym': None}, row(B, float('nan'))], 'rejected': [7], 'events': ['x']}, 100)
        self.assertEqual(set(rec), {A, B})
        self.assertNotIn('ip', rec[A])


class Keep(unittest.TestCase):
    def test_the_robot_starts_from_the_seed_and_keeps_its_own_file(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            seed = d / 'seed.json'
            seed.write_text(json.dumps({'version': 1, 'at': 50, 'tokens': {A: {'c': 'base', 'i': 10, 'ip': 1e-5, 'mp': 2e-5, 'on': 0, 'o': 40, 'n': 1},
                                                                       C: {'c': 'ink', 'i': 10, 'ip': 1e-5, 'on': 1, 'n': 1}}}))
            rec = record.keep(d, 'base', 'base', {'list': [row(B, 3e-5, **{'in': 90, 'ip': 3e-5})], 'rejected': []}, 100, seed=seed)
            self.assertEqual(set(rec), {A, B})                       # the seed's row of this chain, and the new one; not the other chain's
            saved = json.loads((d / 'record_base.json').read_text())
            self.assertEqual((saved['version'], saved['chain'], set(saved['tokens'])), (1, 'base', {A, B}))
            rec = record.keep(d, 'base', 'base', {'list': [], 'rejected': []}, 200, seed=seed)       # the second time: from its own file
            self.assertEqual((rec[B]['on'], rec[B]['o'], rec[A]['o']), (0, 200, 40))

    def test_it_never_stops_a_robot(self):
        said = []
        self.assertIsNone(record.keep('/nonexistent/dir/for/sure', 'base', 'base', {'list': [row(A, 1e-5)]}, 100, log=lambda *a: said.append(a)))
        self.assertTrue(said)
        self.assertIsNone(record.keep(tempfile.gettempdir(), 'base', 'base', 'not a document', 100, log=lambda *a: said.append(a)))

    def test_old_ones_go_after_the_time_and_the_ones_on_the_list_never(self):
        now = 10 ** 9
        rec = {A: {'c': 'base', 'i': 1, 'ip': 1, 'on': 1, 'n': 1}, B: {'c': 'base', 'i': 1, 'ip': 1, 'on': 0, 'o': now - record.KEEP_S - 5, 'n': 1},
               C: {'c': 'base', 'i': 1, 'ip': 1, 'on': 0, 'o': now - 100, 'n': 1}}
        self.assertEqual(set(record.trim(rec, now)), {A, C})


class Seed(unittest.TestCase):
    def test_the_seed_of_the_project_is_well_formed(self):
        d = json.loads(record.SEED.read_text())
        self.assertEqual(d['version'], 1)
        self.assertGreater(len(d['tokens']), 100)
        for t, r in d['tokens'].items():
            self.assertRegex(t, r'^0x[0-9a-f]{40}$')
            self.assertIn(r['c'], ('robinhood', 'base', 'ink'))
            self.assertGreater(r['ip'], 0)
            self.assertGreaterEqual(r['mp'], r['ip'] * 0.999999)
            self.assertGreaterEqual(r['i'], 1797000000)
            if not r.get('on'):
                self.assertGreaterEqual(r['o'], r['i'])
            for c in r.get('w', []):
                self.assertRegex(c, r'^[A-Z0-9_]{2,40}$')
            self.assertLessEqual(set(r), {'s', 'c', 'i', 'ip', 'mp', 'ma', 'sp', 'p', 'pa', 'u', 'on', 'o', 'w', 'k', 'n', 'ri', 'e'})     # nothing else goes out


if __name__ == '__main__':
    unittest.main()
