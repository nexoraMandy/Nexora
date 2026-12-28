"""The web between the refused tokens (cross.py): who counts as a buyer of the first minute, and what a robot keeps in its book."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import cross

A = lambda n: '0x' + f'{n:040x}'.replace('0', 'b', 5)          # noqa: E731
ZERO, POOL, DEV, W1, W2, W3 = '0x' + '0' * 40, A(0x99999), A(0x11111), A(0x22222), A(0x33333), A(0x44444)
T1, T2, T3 = ('0x' + c * 20 for c in ('c1', 'c2', 'c3'))


class Buyers(unittest.TestCase):
    def test_only_a_purchase_the_wallet_signed_counts(self):
        M = [(ZERO, POOL, 0, 'mint'), (POOL, DEV, 0, 'dev'), (POOL, W1, 3, 'own'), (POOL, W2, 4, 'given'), (POOL, W1, 9, 'again')]
        self.assertEqual(cross.buyers(M, {'mint': DEV, 'dev': DEV, 'own': W1, 'given': DEV, 'again': W1}, DEV), [[W1, 3]])       # the first time is the one that counts; W2 was sent the token

    def test_a_delivery_to_many_and_a_mint_are_not_purchases(self):
        many = [(POOL, A(0x50000 + i), 2, 'drop') for i in range(cross.MANY + 1)]
        self.assertEqual(cross.buyers(many + [(ZERO, W3, 1, 'm')], {'drop': many[0][1], 'm': W3}), [])

    def test_the_fastest_first(self):
        self.assertEqual([a for a, _ in cross.buyers([(POOL, W1, 7, 'a'), (POOL, W2, 1, 'b')], {'a': W1, 'b': W2})], [W2, W1])

    def test_the_launch_as_the_map_of_the_dev_knows_it(self):
        self.assertEqual([cross.born(w) for w in ({'map': {'launch': {'b': 5}}}, {'map': {'launch': {'block': 6}}}, {'e': {'mint': {'block': 7}}}, {}, {'map': None})], [5, 6, 7, None, None])


class Book(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory(); self.addCleanup(self.d.cleanup)
        self.work = {'tokens': {t: {'map': {'launch': {'b': 9}, 'dev': DEV}} for t in (T1, T2, T3)}}

    def go(self, rejected, now=1e6, read=lambda *a: [[W1, 0.4]]):
        with mock.patch.object(cross, 'early', side_effect=read) as e:
            b = cross.run('ink', 'ink', self.d.name, rejected, self.work, now, log=lambda *a, **k: None)
        (Path(self.d.name) / 'cross_ink.json').write_text(json.dumps(b))
        return b['tokens'], e.call_count

    def test_each_token_is_read_once(self):
        R = [{'token': T1, 'sym': '$A', 'rk': 'perm'}, {'token': T2, 'sym': '$B', 'rk': 'obs'}]
        b, n = self.go(R); self.assertEqual((list(b), b[T1]['w'], n), ([T1], [[W1, 0.4]], 1))                       # a token only waiting for buyers is not a refused one
        self.assertEqual(self.go(R, 1e6 + 600)[1], 0)
        self.assertEqual(self.go([], 1e6 + 600 + cross.KEEP_S - 1)[0].keys(), {T1}); self.assertEqual(self.go([], 1e6 + 600 + cross.KEEP_S)[0], {})

    def test_a_failure_costs_only_the_lines(self):
        def bad(chain, t, *a):
            if t == T1:
                raise RuntimeError('rate limit')
            return []
        R = [{'token': t, 'sym': '$X'} for t in (T1, T2)]
        self.assertEqual(list(self.go(R, read=bad)[0]), [T2]); self.assertEqual(self.go(R)[1], 1)                  # the one that failed is asked for again at the next turn
        for work in ({}, {'tokens': None}):
            self.work = work; self.go([{'token': T3}])
        (Path(self.d.name) / 'cross_ink.json').write_text('{'); self.assertEqual(self.go(None)[0], {})

    def test_few_at_each_turn(self):
        T = ['0x' + f'{i:040x}' for i in range(20)]; self.work = {'tokens': {t: {'map': {'launch': {'b': 1}}} for t in T}}
        self.assertEqual(self.go([{'token': t, 'sym': 'x'} for t in T])[1], cross.TURN)

    def test_the_seed_keeps_only_who_is_in_two(self):
        b = {T1: {'w': [[W1, 1], [W2, 2]]}, T2: {'w': [[W1, 5]]}, T3: {'w': [[W3, 5]]}}
        self.assertEqual(cross.both(b, [T1, T2, T3]), {T1: [[W1, 1]], T2: [[W1, 5]], T3: []})


if __name__ == '__main__':
    unittest.main()
