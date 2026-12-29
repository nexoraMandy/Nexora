"""The wallets behind a rejected token (behind.py): who is told, with what role, and what is kept."""
import json
import tempfile
import unittest
from pathlib import Path

import behind

A = lambda n: '0x' + f'{n:040x}'.replace('0', 'a', 5)          # noqa: E731
DEV, SIDE, SELL, PAYS, FUND = (A(n) for n in (0x11111, 0x22222, 0x33333, 0x44444, 0x55555))
TOK, TOK2 = '0x' + 'c1' * 20, '0x' + 'c2' * 20


def token(**k):
    return {'why': ['DEV_SIDE_WALLET_SOLD'], 'map': {'dev': DEV, 'now': {'pct': 4.257}, 'side': [{'a': SIDE, 'via': 'eth', 'pct': 0.5}, {'a': FUND, 'via': 'funder'}], 'events': []},
            'e': {'deep': {'members': {DEV: {'via': 'seed'}, SELL: {'via': 'eth'}}, 'sold': [{'wallet': SELL, 'tx': '0x1'}]}}, **k}


class Wallets(unittest.TestCase):
    def test_roles_and_who_sold(self):
        L = {x[0]: x[1:] for x in behind.wallets(token())}
        self.assertEqual(L, {DEV: ['d', 4.26, 0], SELL: ['s', None, 1], SIDE: ['s', 0.5, 0], FUND: ['f', None, 0]})

    def test_the_dev_that_sold_and_a_seller_missing_from_the_map(self):
        w = token(); w['map']['events'] = [{'k': 'sell', 'a': '0x' + 'ee' * 20}, {'k': 'side_sell', 'a': FUND}]
        L = {x[0]: x[1:] for x in behind.wallets(w)}
        self.assertEqual((L[DEV][2], L[FUND]), (1, ['f', None, 1]))
        self.assertNotIn('0x' + 'ee' * 20, L)                    # the pool on the other side of the dev's sale is not one of his wallets

    def test_group_and_who_paid_it(self):
        G = [A(0x700000 + n) for n in range(6)]
        hd = {'lv': 'refuse', 'w': G + [DEV], 'it': [{'k': 'GROUP', 'n': 6, 'now': 27, 'how': ['payer'], 'ix': [0, 1, 2, 3, 4, 5]}, {'k': 'DEV_GROUP', 'n': 1, 'now': 4, 'ix': [6]}]}
        pay = {**{g: PAYS for g in G[:5]}, G[5]: 0}
        L = {x[0]: x[1] for x in behind.wallets(token(hd=hd), pay)}
        self.assertEqual([L[g] for g in G], ['g'] * 6); self.assertEqual((L[PAYS], L[DEV]), ('p', 'd'))
        self.assertEqual(behind.wallets(token(hd=hd), pay)[0][0], PAYS)

    def test_a_common_suspicion_stays_in_the_robot(self):
        G = [A(0x700000 + n) for n in range(6)]
        for hd in ({'lv': None, 'w': G, 'it': [{'k': 'GROUP', 'ix': [0, 1]}]}, {'w': G, 'it': [{'k': 'GROUP', 'ix': [0]}]}):
            self.assertFalse(set(G) & {x[0] for x in behind.wallets(token(hd=hd))})

    def test_nothing_read(self):
        self.assertEqual(behind.wallets({}), []); self.assertEqual(behind.wallets({'map': None, 'e': None, 'hd': None}), [])


class WhoSold(unittest.TestCase):
    def test_a_sale_of_the_dev_is_not_a_side_wallet(self):
        w = token(e={'deep': {'sold': [{'wallet': DEV, 'via': 'eth', 'tx': '0x1'}]}})
        self.assertTrue(behind.right(w)); self.assertEqual(w['why'], ['DEV_SOLD']); self.assertFalse(behind.right(w))
        w = token(why=['DEV_SIDE_WALLET_SOLD', 'DEV_SOLD', 'X_GONE'], e={}); w['map']['events'] = [{'k': 'sell', 'a': '0x' + 'ee' * 20}]
        behind.right(w); self.assertEqual(w['why'], ['DEV_SOLD', 'X_GONE'])

    def test_another_wallet_sold_or_nobody_knows_who(self):
        for w in (token(), token(e={}), token(map={}), token(e={'deep': {'sold': [{'wallet': DEV, 'via': 'eth'}, {'wallet': SIDE, 'via': 'eth'}]}})):
            self.assertFalse(behind.right(w)); self.assertEqual(w['why'], ['DEV_SIDE_WALLET_SOLD'])

    def test_what_the_watch_saw_and_what_was_already_told(self):
        w = token()
        self.assertEqual([behind.sale({'wallet': a}, w) for a in (DEV, SIDE)] + [behind.sale({'wallet': DEV, 'reason': 'DEV_REMOVED_LIQUIDITY'}, w), behind.sale({'wallet': DEV}, {})],
                         ['DEV_SOLD', 'DEV_SIDE_WALLET_SOLD', 'DEV_REMOVED_LIQUIDITY', 'DEV_SIDE_WALLET_SOLD'])
        work = {'tokens': {TOK: token(e={'deep': {'sold': [{'wallet': DEV, 'via': 'eth'}]}}), TOK2: token()}, 'events': [{'token': TOK, 'why': ['DEV_SIDE_WALLET_SOLD']}, {'token': TOK2, 'why': ['DEV_SIDE_WALLET_SOLD']}]}
        self.assertEqual(behind.right_all(work), {TOK}); self.assertEqual([e['why'] for e in work['events']], [['DEV_SOLD'], ['DEV_SIDE_WALLET_SOLD']])


class Book(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def write(self, robot, book):
        (Path(self.d) / f'behind_{robot}.json').write_text(json.dumps({'version': 1, 'tokens': book}))

    def test_the_same_wallet_behind_another_token_is_told(self):
        self.write('top10', behind.add('top10', self.d, [{'token': TOK, 'sym': '$ONE', 'rk': 'perm', 'why': ['DEV_SIDE_WALLET_SOLD'], 'rj': 100}], {'tokens': {TOK: token()}}))
        row = {'token': TOK2, 'sym': '$TWO', 'rk': 'perm', 'why': ['DEV_SOLD'], 'rj': 200}
        w = token(why=['DEV_SOLD']); w['map']['dev'] = A(0x99999); del w['e']['deep']['members'][DEV]
        behind.add('ink', self.d, [row], {'tokens': {TOK2: w}})
        self.assertEqual({x[0]: x[4] for x in row['wl'] if len(x) > 4}, {SELL: ['$ONE']})      # the one that sold there is here too

    def test_only_what_wallets_did_goes_to_the_book(self):
        rows = [{'token': TOK, 'sym': '$ONE', 'rk': 'mkt', 'why': ['PRICE_COLLAPSE'], 'rj': 100}, {'token': TOK2, 'sym': '$TWO', 'rk': 'obs', 'why': ['NO_BUYS_LAST_60_MIN'], 'rj': 100}]
        self.assertEqual(behind.add('base', self.d, rows, {'tokens': {TOK: token(why=['PRICE_COLLAPSE']), TOK2: token(why=['NO_BUYS_LAST_60_MIN'])}}), {})
        self.assertTrue(rows[0]['wl']); self.assertNotIn('wl', rows[1])             # one under observation has nothing against it

    def test_kept_after_the_token_left_the_page_and_never_taken_back(self):
        row = lambda: [{'token': TOK, 'sym': '$ONE', 'rk': 'perm', 'why': ['DEV_SIDE_WALLET_SOLD'], 'rj': 100}]          # noqa: E731
        self.write('top10', behind.add('top10', self.d, row(), {'tokens': {TOK: token()}}))
        w = token(); w['e'] = {}
        b = behind.add('top10', self.d, row(), {'tokens': {TOK: w}})
        self.assertEqual({x[0]: x[2] for x in b[TOK]['w']}, {SELL: 1, DEV: 0}); self.write('top10', b)
        self.assertIn(TOK, behind.add('top10', self.d, [], {'tokens': {}}))

    def test_refused_by_mistake_is_forgotten(self):
        # $INKAT, $EQUI, $QWO and $BV (28/12/2026): refused by a wrong count, back on the list, and their devs were still told as wallets of a refused token
        row = lambda t, s: {'token': t, 'sym': s, 'rk': 'mkt', 'why': ['GROUP_HOLDS_SUPPLY'], 'rj': 100}          # noqa: E731
        held = lambda **k: token(why=['GROUP_HOLDS_SUPPLY'], e={}, **k)          # noqa: E731
        self.write('ink', behind.add('ink', self.d, [row(TOK, '$ONE')], {'tokens': {TOK: held()}}))
        two = row(TOK2, '$TWO'); behind.add('base', self.d, [two], {'tokens': {TOK2: held()}})
        self.assertEqual({x[0]: x[4] for x in two['wl'] if len(x) > 4}, {DEV: ['$ONE']})
        for w in (held(st='REJECTED'), held(st='CLEAN', hd={'lv': 'refuse', 'w': [], 'it': []})):      # not back yet
            self.assertIn(TOK, behind.add('ink', self.d, [], {'tokens': {TOK: w}}))
        self.assertIn(TOK, behind.add('ink', self.d, [], {'tokens': {}}))                              # too old for the robot to keep: nothing says it was a mistake
        for w in (held(st='CLEAN'), held(st='CLEAN', hl=0), held(st='CLEAN', hd={'lv': 'alert', 'w': [SIDE], 'it': [{'k': 'GROUP', 'ix': [0]}]})):
            self.assertEqual(behind.add('ink', self.d, [], {'tokens': {TOK: w}}), {})
        self.write('ink', {})
        two = row(TOK2, '$TWO'); behind.add('base', self.d, [two], {'tokens': {TOK2: held()}})
        self.assertFalse([x for x in two['wl'] if len(x) > 4])

    def test_the_group_that_held_it_and_left_is_remembered_and_the_dev_is_not(self):
        G = [A(0x700000 + n) for n in range(4)]
        row = lambda: {'token': TOK, 'sym': '$ONE', 'rk': 'mkt', 'why': ['GROUP_HOLDS_SUPPLY'], 'rj': 100}          # noqa: E731
        bad = token(why=['GROUP_HOLDS_SUPPLY'], e={}, st='REJECTED', hd={'lv': 'refuse', 'w': G, 'it': [{'k': 'GROUP', 'how': ['payer'], 'ix': [0, 1, 2, 3]}]})
        self.write('ink', behind.add('ink', self.d, [row()], {'tokens': {TOK: bad}, 'pay': dict.fromkeys(G, PAYS)}))
        back = {'tokens': {TOK: {**bad, 'st': 'CLEAN', 'why': [], 'hl': 1, 'hd': {'lv': None}}}}
        for _ in range(2):                                       # and it stays that way
            b = behind.add('ink', self.d, [], back); self.write('ink', b)
            self.assertEqual(({x[0]: x[1] for x in b[TOK]['w']}, b[TOK]['ok']), ({**dict.fromkeys(G, 'g'), PAYS: 'p'}, 1))
        self.assertEqual(behind.also(behind.read(self.d), TOK2), {})          # the page does not call it a refused token any more
        b = behind.add('ink', self.d, [row()], {'tokens': {TOK: bad}})         # refused again: told again, with the dev
        self.assertNotIn('ok', b[TOK]); self.assertIn(DEV, behind.also({'ink': b}, TOK2))
        # a dev that sold is never saved by the group leaving: if that was wrong, the whole line was
        self.write('ink', {TOK: {**b[TOK], 'why': ['DEV_SOLD', 'GROUP_HOLDS_SUPPLY']}})
        self.assertEqual(behind.add('ink', self.d, [], back), {})

    def test_large_group_and_broken_book(self):
        G = [A(0x700000 + n) for n in range(60)]
        (Path(self.d) / 'behind_base.json').write_text('{broken')
        row = {'token': TOK, 'sym': '$ONE', 'rk': 'mkt', 'why': ['GROUP_HOLDS_SUPPLY'], 'rj': 100}
        b = behind.add('base', self.d, [row], {'tokens': {TOK: token(why=['GROUP_HOLDS_SUPPLY'], hd={'lv': 'refuse', 'w': G, 'it': [{'k': 'GROUP', 'ix': list(range(60))}]})}})
        self.assertEqual((len(row['wl']), row['wn'], len(b[TOK]['w'])), (24, 64, 40))


if __name__ == '__main__':
    unittest.main()
