"""The Solana side (sol_rpc.py, sol_tokens.py, sol_live.py), without the network. Alone, like test_ink.py: importing the robot sets the constants of its engines.

    cd scripts/radar && python3 -m unittest test_sol"""
import os
import tempfile
import time
import unittest

os.environ['NEXORA_CACHE'] = tempfile.mkdtemp(prefix='nx-sol-')
import sol_live as L  # noqa: E402
import sol_rpc as S  # noqa: E402
import sol_tokens as T  # noqa: E402
import sol_wallets as W  # noqa: E402

A = lambda n: S.b58(bytes([n]) * 32)      # noqa: E731
DEV, MINT, OTHER, POOL = A(7), A(9), A(11), A(13)


def tx(t=100, b=10, g=(DEV,), d=None, k=None, x=(), p=(), q=(), a=None, e=0, f=5000):
    return {'t': t, 'b': b, 'f': f, 'e': e, 'g': list(g), 'k': k or {}, 'a': a or {}, 'd': d or {}, 'x': [list(i) for i in x], 'p': list(p), 'q': [list(i) for i in q]}


class Reader(unittest.TestCase):
    def setUp(self):
        self.old = S.call, S.read

    def tearDown(self):
        S.call, S.read = self.old

    def go(self, pocket, main, first):
        """pocket and main = the signatures each server knows of the address, newest first; first = the transaction that made it"""
        def call(method, params, names=None, **_):
            have = main if names == ('main',) else pocket
            before = params[1].get('before')
            i = have.index(before) + 1 if before in have else 0 if not before else len(have)
            return [{'signature': s, 'slot': 1000 - n, 'blockTime': 5000 - n, 'err': None} for n, s in enumerate(have[i:i + 1000], i)]
        S.call = call
        S.read = lambda L_, **_: {s: tx(k={DEV: [0 if s == first else 5, 9]}) for s in L_}
        return [x[0] for x in S.sigs(DEV)]

    def test_a_server_that_forgot_the_past_is_not_believed(self):
        """01/01/2027: one of them keeps twelve hours and does not say so. A dev who sold before that looked clean"""
        whole = [f's{i}' for i in range(40)]
        self.assertEqual(self.go(whole[:12], whole, 's39'), whole)

    def test_a_short_list_that_reaches_the_birth_of_the_address_is_whole(self):
        whole = [f's{i}' for i in range(40)]
        self.assertEqual(self.go(whole, ['nobody asks this one'], 's39'), whole)

    def test_born_here(self):
        self.assertTrue(S.born_here(DEV, tx(k={DEV: [0, 5]})))
        self.assertFalse(S.born_here(DEV, tx(k={DEV: [3, 5]})))
        self.assertFalse(S.born_here(DEV, tx()))
        self.assertFalse(S.born_here(DEV, None))


class Dev(unittest.TestCase):
    def test_a_sale_is_a_sale_whoever_gets_the_money(self):
        r = tx(d={DEV: {MINT: -100}, POOL: {MINT: 100, S.SOL: -2}}, k={OTHER: [0, 2_000_000_000]})
        self.assertEqual([e['k'] for e in T.steps(DEV, MINT, [('h', r)], lambda t: 60)], ['sell'])

    def test_token_handed_over_is_not_a_sale(self):
        r = tx(d={DEV: {MINT: -100}, OTHER: {MINT: 100}})
        self.assertEqual([(e['k'], e['to']) for e in T.steps(DEV, MINT, [('h', r)], lambda t: 60)], [('out', [OTHER])])

    def test_burn(self):
        r = tx(d={DEV: {MINT: -100}}, q=[['burnChecked', MINT, DEV, '100']])
        self.assertEqual([e['k'] for e in T.steps(DEV, MINT, [('h', r)], lambda t: 60)], ['burn'])

    def test_a_history_without_its_first_movement_says_nothing(self):
        old = S.call, S.read, S.sigs
        acc = T.ata(DEV, MINT, T.TOKEN)
        try:
            S.call = lambda *a, **k: {'value': []}
            S.sigs = lambda a, **k: [('h', 10, 100, False)] if a == acc else []
            S.read = lambda L_, **_: {'h': tx(k={acc: [2, 2]}, d={DEV: {MINT: 1}})}
            with self.assertRaises(RuntimeError):
                T.token_history(DEV, MINT, T.TOKEN, 50)
            S.read = lambda L_, **_: {'h': tx(k={acc: [0, 2]}, d={DEV: {MINT: 1}})}
            self.assertEqual(len(T.token_history(DEV, MINT, T.TOKEN, 50)), 1)
        finally:
            S.call, S.read, S.sigs = old

    def test_an_account_named_in_thousands_of_failed_transactions(self):
        """$AINN: a robot names the account of the dev in transactions that fail. The list of the wallet itself is read, and the balance of now says whether an exit is missing"""
        old = S.call, S.read, S.sigs
        acc = T.ata(DEV, MINT, T.TOKEN)
        have = {'v': '70'}
        try:
            S.call = lambda *a, **k: {'value': [{'pubkey': acc, 'account': {'data': {'parsed': {'info': {'tokenAmount': {'uiAmountString': have['v']}}}}}}]}
            S.sigs = lambda a, **k: [(f'f{i}', 10, 100, True) for i in range(T.LIST)] if a == acc else [('b', 12, 120, False), ('a', 11, 110, False)]
            S.read = lambda L_, **_: {h: {'a': tx(d={DEV: {MINT: 100}}, b=11), 'b': tx(d={DEV: {MINT: -30}}, b=12)}[h] for h in L_}
            self.assertEqual([h for h, _ in T.token_history(DEV, MINT, T.TOKEN, 50)], ['a', 'b'])
            have['v'] = '5'                                  # it holds less than its list explains: something left and was not seen
            with self.assertRaises(RuntimeError):
                T.token_history(DEV, MINT, T.TOKEN, 50)
        finally:
            S.call, S.read, S.sigs = old

    def test_failed_transactions_do_not_make_a_service(self):
        old = S.sigs
        try:
            S.sigs = lambda a, **k: [(str(i), 10, 10_000 - i, i % 100 > 0) for i in range(1000)]
            T._busy.clear()
            self.assertFalse(T.service(DEV))
            S.sigs = lambda a, **k: [(str(i), 10, 10_000 - i, False) for i in range(1000)]
            T._busy.clear()
            self.assertTrue(T.service(DEV))
        finally:
            S.sigs = old
            T._busy.clear()

    def test_a_wallet_has_a_key_and_an_account_of_a_program_does_not(self):
        self.assertFalse(T.on_curve(T.raw(T.ata(DEV, MINT, T.TOKEN))))


def row(tok, sym='AAA', why=(), **k):
    now = time.time()
    return {'token': tok, 'symbol': sym, 'name': sym, 'chain': 'solana', 'pool': POOL, 'dex': 'pumpswap', 'url': 'https://dexscreener.com/solana/x', 'quote': S.SOL, 'priceUsd': .001, 'fdv': 50_000, 'marketCap': 50_000,
            'liquidity': 20_000, 'volume': {'h24': 30_000}, 'change': {}, 'txns': {'h24': {'buys': 50, 'sells': 40}, 'h1': {'buys': 5, 'sells': 3}}, 'createdAt': now - 86400, 'categories': [], 'info': {}, 'vl': 1,
            'gateReasons': list(why), 'gate': {'devStatus': 'CLEAN', 'sellers24h': 20, 'traders24h': 40, 'lastTradeAt': now}, 'deep': {'status': 'CLEAN', 'linked': 0, 'holdPct': 1}, 'hd': {'lv': None, 'at': now},
            'nm': {'v': 'only', 'n': 1, 'b': 0, 'at': now}, 'entry': {'mint': {'block': 5, 'tx': 't', 'signer': DEV}, 'dev': DEV, 'deep': {'status': 'CLEAN', 'members': {DEV: {'via': 'dev'}}, 'sold': []}}, 'devmap': None, **k}


class Noise(unittest.TestCase):
    """The transactions of 4UdT8G (29/12/2026): 76 sales of a thousand tokens in two minutes, each one worth less than a cent. They are trades, not presents, and nobody does that by hand."""
    def tx(self, who, pool, q, got, signer=None):
        return {'t': 1, 'b': 1, 'f': 5000, 'e': 0, 'g': [signer or who], 'k': {who: [10 ** 9, 10 ** 9 - 5000], pool: [10 ** 9, 10 ** 9 + got]}, 'a': {}, 'd': {who: {'M': q}, pool: {'M': -q}}, 'x': [], 'p': [], 'q': []}

    def test_a_sale_of_nothing_to_a_pool_is_counted(self):
        w, pool = A(31), A(32)
        R = {str(i): self.tx(w, pool, -1050.0, -91000) for i in range(3)} | {'b': self.tx(w, pool, 300.0, 34000)}
        self.assertEqual(W.crumbs(w, R), {'M': 4})

    def test_a_present_and_a_trade_of_another_are_not(self):
        w, friend = A(31), A(33)
        self.assertEqual(W.crumbs(w, {'a': self.tx(w, friend, -1050.0, 0), 'b': self.tx(w, friend, 1050.0, 34000, signer=friend)}), {})

    def test_tokens_handed_over_to_be_sold(self):
        w, hand, other = A(31), A(33), A(34)
        gift = lambda tok, to: {'g': [hand], 'd': {hand: {tok: -5.0 * len(to)}, **{o: {tok: 5.0} for o in to}}}      # noqa: E731
        ev = [(100, 1, 'a', 'M', 5.0, 'tin', None, 0), (106, 1, 'x', 'M', -5.0, 'sell', 3.0, 0), (900, 1, 'b', 'N', 5.0, 'tin', None, 0), (910, 1, 'y', 'N', -5.0, 'sell', 3.0, 0)]
        self.assertEqual(W.other_hand(w, ev, {'a': gift('M', [w]), 'b': gift('N', [w])}), hand)
        self.assertIsNone(W.other_hand(w, ev, {'a': gift('M', [w])}), 'once is not a habit')
        self.assertIsNone(W.other_hand(w, ev, {'a': gift('M', [w, other]), 'b': gift('N', [w, other])}), 'thrown at many: advertising')
        self.assertIsNone(W.other_hand(w, [ev[0], ev[2]], {'a': gift('M', [w]), 'b': gift('N', [w])}), 'kept, not sold')

    def test_many_wallets_of_one_hand(self):
        h, buy = 3600, lambda t, b, usd, tok='M': (t, b, 'h', tok, 1.0, 'buy', usd, 0)      # noqa: E731
        sell = lambda t, tok='M': (t, t, 's', tok, -1.0, 'sell', 50.0, 0)      # noqa: E731
        born = {'a': {'made': 1000, 'ev': [buy(9000, 1, 40)]}, 'b': {'made': 1060, 'ev': [buy(9900, 7, 90)]}, 'c': {'made': 5000, 'ev': [buy(9500, 4, 70)]}}
        self.assertEqual(W.one_hand(born), {'a': {'b'}, 'b': {'a'}}, 'made in the same minute')
        out = {w: {'made': i * 9999, 'ev': [buy(100 + 90 * i, 10 + 90 * i, 30 + 40 * i), sell(73 * h + 200 * i)]} for i, w in enumerate('abc')}
        self.assertEqual(set(W.one_hand(out)), {'a', 'b', 'c'}, 'in together, out together, three days later')
        fast = {w: {'made': i * 9999, 'ev': [buy(100 + 90 * i, 10 + 90 * i, 30 + 40 * i), sell(400 + 90 * i)]} for i, w in enumerate('abc')}
        self.assertEqual(W.one_hand(fast), {}, 'who buys and sells a launch in minutes meets everybody there')
        slot = {w: {'made': i * 9999, 'ev': [buy(100, 5, u)]} for i, (w, u) in enumerate((('a', 63), ('b', 70), ('c', 68), ('d', 300)))}
        self.assertEqual(set(W.one_hand(slot)), {'a', 'b', 'c'}, 'the same instant for the same money')
        book = lambda toks, i: {'made': None, 'ev': [buy(5000 * k + 77 * i, 5000 * k + 77 * i, 30 + 9 * i, t) for k, t in enumerate(toks)]}      # noqa: E731
        self.assertEqual(set(W.one_hand({'a': book('ABCDEF', 1), 'b': book('ABCDEFG', 2), 'c': book('AXYZWV', 3)})), {'a', 'b'}, 'the same list of tokens')

    def test_who_touched_the_tokens_of_the_map_is_opened_first(self):
        C = {'a': {'early': {}, 'holds': {}}, 'b': {'early': {}, 'holds': {}, 'near': {'x': 'trades'}}, 'c': {'early': {}, 'holds': {}, 'near': {'x': 'early'}}, 'd': {'early': {}, 'holds': {}, 'near': {'x': 'holds', 'y': 'holds', 'z': 'holds'}}}
        self.assertEqual(W.order(C), ['d', 'c', 'b', 'a'])

    def test_who_never_stops_is_a_machine(self):
        h = 3600
        self.assertEqual(W.awake([]), 0)
        self.assertGreaterEqual(W.awake(range(0, 60 * h, 2 * h)), W.AWAKE)                                      # CxsTfr: sixty hours, never more than 2.6 without a trade
        self.assertLess(W.awake([d * 24 * h + k * h for d in range(9) for k in range(16)]), W.AWAKE)            # a person: sixteen hours a day, and sleeps


class List(unittest.TestCase):
    def work(self):
        return {'version': 1, 'tokens': {}, 'events': [], 'seen': {}}

    def test_new_ones_enter_while_there_is_room_the_best_first(self):
        w, now = self.work(), time.time()
        L.take(w, {A(21): row(A(21), 'LOW'), A(22): row(A(22), 'BEST'), A(23): row(A(23), 'MID')}, now, {A(21): 9, A(22): 1, A(23): 5}, 2)
        self.assertEqual({x['row']['symbol'] for x in w['tokens'].values()}, {'BEST', 'MID'})
        self.assertEqual(w['seen'][A(21)]['k'], 'no')        # good, and looked at again when there is a place

    def test_a_better_one_does_not_take_the_place_of_one_the_page_shows(self):
        """02/01/2027, the first real turn: $486 had just been found and pushed $HATCHROOM out"""
        w, now = self.work(), time.time()
        L.take(w, {A(21): row(A(21), 'SHOWN'), A(22): row(A(22), 'NEWER')}, now, {A(21): 9, A(22): 1}, 1, {A(21)})
        self.assertEqual({x['row']['symbol'] for x in w['tokens'].values()}, {'SHOWN'})

    def test_one_of_the_list_that_fails_goes_to_the_refused_ones(self):
        w, now = self.work(), time.time()
        L.take(w, {A(21): row(A(21))}, now, {}, 5)
        L.take(w, {A(21): row(A(21), why=['DEV_SOLD'])}, now + 60, {}, 5)
        x = w['tokens'][A(21)]
        self.assertEqual((x['st'], x['why'], L.B.kind(x['why'])), ('REJECTED', ['DEV_SOLD'], 'perm'))

    def test_a_reading_that_did_not_come_changes_nothing(self):
        w, now = self.work(), time.time()
        L.take(w, {A(21): row(A(21))}, now, {}, 5)
        L.take(w, {A(21): row(A(21), why=['UNREAD'])}, now + 60, {}, 5)
        self.assertEqual(w['tokens'][A(21)]['st'], 'CLEAN')
        L.take(w, {A(22): row(A(22), why=['UNREAD'])}, now + 60, {}, 5)
        self.assertNotIn(A(22), w['tokens'])

    def test_a_name_nobody_proved(self):
        """new: it does not enter. On the list already: under observation, off the list and without a buy button"""
        w, now = self.work(), time.time()
        L.take(w, {A(21): row(A(21), why=['NAME_UNPROVEN'], nm={'v': 'open', 'n': 4, 'b': 3, 'at': now})}, now, {}, 5)
        self.assertEqual(w['tokens'], {})
        L.take(w, {A(22): row(A(22))}, now, {}, 5)
        L.take(w, {A(22): row(A(22), why=['NAME_UNPROVEN'], nm={'v': 'open', 'n': 4, 'b': 3, 'at': now})}, now + 60, {}, 5)
        w['tokens'][A(22)]['pj'] = {'at': now, 'n': 0}
        L.B.observe(w, now + 61)
        self.assertTrue(w['tokens'][A(22)].get('ob'))
        self.assertEqual([x['why'] for x in L.B.off_list(w['tokens'], L.public)], [['NAME_UNPROVEN']])

    def test_one_the_page_shows_and_that_fails_is_told_as_refused(self):
        w = self.work()
        L.take(w, {A(21): row(A(21), why=['DEV_SIDE_WALLET_SOLD'])}, time.time(), {}, 5, {A(21)})
        self.assertEqual(w['tokens'][A(21)]['st'], 'REJECTED')

    def test_what_the_page_gets(self):
        d, w, now = tempfile.mkdtemp(), self.work(), time.time()
        L.take(w, {A(21): row(A(21), devmap={'dev': DEV, 'events': [], 'builtAt': now})}, now, {}, 5)
        w['tokens'][A(21)]['pj'] = {'at': now, 'n': 0}
        p = L.write(w, d, now, L.Path(d) / 'nothing')
        self.assertEqual([(x['token'], x['dv']) for x in p['list']], [(A(21), DEV)])
        self.assertTrue((L.Path(d) / 'dvs' / f'{A(21)}.json').exists())

    def test_the_place_is_on_the_scale_all_the_lists_share(self):
        """02/01/2027, one map: `o` counts how many tokens of the radar of the build rank above, as on Base and Ink, so a token of Solana takes its place among the others"""
        at = '2027-01-01T00:00:00+00:00'
        radar = {'observedAt': at, 'tokens': [{'token': '0x' + c * 40, 'status': 'QUARANTINE', 'gate': {'checkedAt': 1}, 'gateReasons': [], 'deep': {'status': 'CLEAN'}, 'volume': {'h24': v}, 'band': 'GROWTH'}
                                              for c, v in (('a', 1e6), ('b', 1e4), ('c', 1e2))]}
        now = L.datetime.fromisoformat(at).timestamp()
        rows = {A(31): {'volume': {'h24': 1e5}, 'fdv': 9e5}, A(32): {'volume': {'h24': 1e3}, 'fdv': 9e5}, A(33): {'volume': {'h24': 1e7}, 'fdv': 9e5}}
        p = L.places_of(rows, now, radar)
        self.assertEqual(sorted(p, key=p.get), [A(33), A(31), A(32)])
        self.assertTrue(-1 < p[A(33)] < 0 < p[A(31)] < 1 < p[A(32)] < 2)      # before the first of the radar, between the first and the second, between the second and the third

    def test_the_record_of_the_signals_goes_with_the_list(self):
        """the page SIGNALS: the turn works outside the state branch, so the record of before comes along and goes back with the list of now in it"""
        d, st, w, now = tempfile.mkdtemp(), tempfile.mkdtemp(), self.work(), time.time()
        old = A(25)
        (L.Path(st) / 'record_sol.json').write_text(L.json.dumps({'version': 1, 'chain': 'solana', 'tokens': {old: {'c': 'solana', 'i': int(now) - 900, 'ip': 1e-6, 'n': 1, 'on': 0, 'o': int(now) - 300}}}))
        L.take(w, {A(21): row(A(21))}, now, {}, 5)
        w['tokens'][A(21)]['pj'] = {'at': now, 'n': 0}
        L.write(w, d, now, L.Path(st))
        rec = L.json.loads((L.Path(d) / 'record_sol.json').read_text())
        self.assertEqual(rec['chain'], 'solana')
        self.assertEqual(sorted(rec['tokens']), sorted([old, A(21)]))
        self.assertEqual(rec['tokens'][A(21)]['on'], 1)

    def test_who_appears_under_observation(self):
        """OBS: clean, in profit, a few positions closed, and it bought a token of the map. Nobody of a group, no robot, nobody losing, and nobody tied to a token by what others sent to it"""
        def w(n, **k):
            x = {'address': A(n), 'status': 'WATCHLIST', 'reasons': [], 'syncWith': [], 'stats': {'closed': 4, 'realized_pnl_usd': 50}, 'positions': [{'token': A(40), 'buyUsd': 90, 'openUsd': 0}]}
            return {**x, **k}
        W = [w(1), w(2, syncWith=[A(3)]), w(3, status='REJECTED', reasons=['BOT_HIGH_FREQUENCY']), w(4, stats={'closed': 4, 'realized_pnl_usd': -5}), w(5, stats={'closed': 1, 'realized_pnl_usd': 50}),
             w(6, positions=[{'token': A(41), 'buyUsd': 90}]), w(7, positions=[{'token': A(40), 'buyUsd': 0, 'openUsd': 500}]), w(8), w(9, positions=[{'token': A(40), 'buyUsd': 90, 'openUsd': 80}])]
        self.assertEqual([x['address'] for x in L.solana.near({'wallets': W}, [W[7]], {A(40)}, 20)], [A(9), A(1)])

    def test_one_map_one_order(self):
        """02/01/2027 (the owner: "não precisa deixar Solana separado já que tem filtros"): the wallets of Solana take their places among the others by score, the ones under
        observation come after everybody, and a symbol two networks use is told apart by the start of the address"""
        ring = lambda n, rx=0, ry=0: [(i, i) for i in range(n)]      # noqa: E731
        w = lambda i, s, **k: {'id': i, 's': s, 'early': 1, **k}      # noqa: E731
        ee, te = [w('w1', 90), w('w2', 70)], [{'id': 't1', 'sym': '$PIXEL', 'full': '0x' + 'a' * 40}]
        g = {'w': [w('sw1', 80, net='solana'), w('sw2', 99, net='solana', off='few')], 't': [{'id': 'st1', 'sym': '$PIXEL', 'full': A(5)}, {'id': 'st2', 'sym': '$NEW', 'full': A(6)}],
             'n': [['sw1', 'st1']], 'detail': {'sw1': [['st1', 'x', '$PIXEL']]}, 'meta': {'read': 10}}
        meta = {'universe': 100}
        E, K, N, D = L.solana.join(ee, te, [['w1', 't1']], {'w1': []}, meta, g, ring)
        self.assertEqual([(x['id'], x['rank']) for x in E], [('w1', 1), ('sw1', 2), ('w2', 3), ('sw2', 4)])
        self.assertEqual([t['sym'] for t in K], ['$PIXEL', '$PIXEL·' + A(5)[:4], '$NEW'])
        self.assertEqual(D['sw1'][0][2], '$PIXEL·' + A(5)[:4])
        self.assertEqual((meta['universe'], meta['sol'], len(N), sorted(D)), (110, {'read': 10}, 2, ['sw1', 'w1']))

    def test_the_list_grows_little_by_little(self):
        day = 86400
        r = [L.solana.room(L.solana.DAY0 + k * day) for k in (-1, 0, 1, 10, 400)]
        self.assertEqual(r, sorted(r))
        self.assertLess(r[2], r[3])
        self.assertEqual(r[-1], 60)


if __name__ == '__main__':
    unittest.main()
