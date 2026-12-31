"""Tests of the plan of the live top 10 (top10.py): who is in it, what is scanned and in which order.
Uso: python3 -m unittest scripts/radar/test_top10.py"""
import json
import sys
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import top10  # noqa: E402

POLICY = json.loads((top10.ROOT / 'risk-intelligence/policy.json').read_text())
NOW = 1_800_000_000


def tok(i):
    return '0x' + f'{i:040x}'


def good(i, **kw):
    """A market row that passes token_gate.market_reasons."""
    r = {'token': tok(i), 'symbol': f'T{i}', 'priceUsd': 0.001, 'fdv': 50_000, 'liquidity': 10_000,
         'volume': {'h1': 500, 'h6': 3000, 'h24': 12_000}, 'txns': {'h1': {'buys': 4, 'sells': 2}, 'h6': {'buys': 20, 'sells': 10}, 'h24': {'buys': 60, 'sells': 40}},
         'change': {'m5': 0, 'h1': 1, 'h6': 2, 'h24': 3}, 'drawdownPct': 10}
    r.update(kw)
    return r


class Plan(unittest.TestCase):
    def setUp(self):
        self.rows = [{'token': tok(i), 'symbol': f'T{i}', 'gateReasons': []} for i in range(30)]

    def run_plan(self, work, market, veto=None):
        return top10.plan(self.rows, {'tokens': work}, market, veto or {}, POLICY, NOW)

    def test_new_tokens_are_scanned_in_relevance_order(self):
        market = {tok(i): good(i) for i in range(30)}
        todo, live = self.run_plan({}, market)
        self.assertEqual([t for k, t, s in todo], [tok(i) for i in range(top10.TOP + top10.RESERVE)])
        self.assertTrue(all(k == 'scan' for k, t, s in todo))

    def test_market_fail_veto_and_permanent_rejects_are_skipped(self):
        market = {tok(i): good(i) for i in range(30)}
        market[tok(0)] = good(0, txns={'h1': {'buys': 0, 'sells': 3}, 'h6': {'buys': 20, 'sells': 10}})   # no buys last hour
        work = {tok(1): {'st': 'REJECTED', 'why': ['DEV_SIDE_WALLET_SOLD'], 'sc': NOW - 10 * 86400},
                tok(2): {'st': 'REJECTED', 'why': ['VOLUME_6H_LOW'], 'sc': NOW - 60}}
        self.rows[4]['gateReasons'] = ['HONEYPOT']
        todo, live = self.run_plan(work, market, veto={tok(3): {}})
        got = [t for k, t, s in todo]
        for i in (0, 1, 2, 3, 4):
            self.assertNotIn(tok(i), got)
        self.assertEqual(got[0], tok(5))

    def test_retry_after_the_wait(self):
        market = {tok(i): good(i) for i in range(30)}
        work = {tok(0): {'st': 'REJECTED', 'why': ['VOLUME_6H_LOW'], 'sc': NOW - top10.RETRY_S - 1}}
        todo, live = self.run_plan(work, market)
        self.assertEqual(todo[0][1], tok(0))

    def test_top_refresh_first_then_entrants_then_reserve(self):
        market = {tok(i): good(i) for i in range(30)}
        work = {tok(i): {'st': 'CLEAN', 'sc': NOW - 3600, 'rf': NOW - 3600} for i in range(0, 12) if i != 5}
        work[tok(1)]['rf'] = NOW - 60                       # refreshed a minute ago: nothing to do
        todo, live = self.run_plan(work, market)
        refresh = [t for k, t, s in todo if k == 'refresh' and s < top10.TOP]
        self.assertNotIn(tok(1), refresh)
        self.assertEqual([k for k, t, s in todo[:len(refresh)]], ['refresh'] * len(refresh))
        self.assertEqual(todo[len(refresh)], ('scan', tok(5), 5))
        slots = [s for k, t, s in todo]
        self.assertEqual([s for s in slots if s >= top10.TOP], sorted(s for s in slots if s >= top10.TOP))
        self.assertEqual(len(live), top10.TOP + top10.RESERVE)

    def test_error_waits_before_trying_again(self):
        market = {tok(i): good(i) for i in range(30)}
        work = {tok(0): {'st': 'ERROR', 'why': ['DEEP_RPC'], 'sc': NOW - 60}}
        todo, live = self.run_plan(work, market)
        self.assertNotIn(tok(0), [t for k, t, s in todo])
        work[tok(0)]['sc'] = NOW - 6 * 60
        todo, live = self.run_plan(work, market)
        self.assertEqual(todo[0][1], tok(0))

    def test_rows_from_map(self):
        dev = tok(99)
        m = {'dev': dev, 'win': {'lo': 100, 'hi': 200}, 'events': [
            {'k': 'eth_in', 'b': 120, 'a': tok(7), 'eth': 0.5, 'tx': '0x1'},
            {'k': 'fund', 'b': 150, 'a': tok(8), 'eth': 0.2, 'tx': '0x2'},
            {'k': 'fund', 'b': 250, 'a': tok(9), 'eth': 0.2, 'tx': '0x3'},     # outside the window
            {'k': 'burn', 'b': 160, 'a': tok(0), 'eth': 0, 'tx': '0x4'},
            {'k': 'launch', 'b': 130, 'a': tok(1), 'eth': 0, 'tx': '0x5'}]}   # paid with no ETH: not a transfer
        rows = top10.rows_from_map(m)
        self.assertEqual(rows, [[120, tok(7), dev, hex(5 * 10 ** 17), '0x1'], [150, dev, tok(8), hex(2 * 10 ** 17), '0x2']])



class Round(unittest.TestCase):
    """Owner, 23/12/2026: quick tokens with no limit, at most 5 slow ones per round."""

    def test_quick_first_with_no_limit_then_five_slow(self):
        work = {'tokens': {tok(i): {'st': 'CLEAN', 'rf': NOW - 600 - i, 'tm': 500 if i < 3 else 20} for i in range(10)}}
        work['tokens'].update({tok(20 + i): {'st': 'ERROR', 'go': 1, 'sc': NOW - i} for i in range(4)})
        todo = [('refresh', tok(i), i) for i in range(10)] + [('scan', tok(20 + i), 5) for i in range(4)] + \
               [('scan', tok(30 + i), 6) for i in range(6)] + [('follow', tok(40), 12)]
        got = [t for k, t, s in top10.round_of(todo, work, NOW)]
        self.assertEqual(got[0], tok(30))                                          # the top 10 is on time: a new token opens
        got = got[1:]
        self.assertEqual(got[:7], [tok(i) for i in range(9, 2, -1)])               # quick refreshes, the oldest first
        self.assertEqual(got[7:12], [tok(31 + i) for i in range(5)])               # every new token, more than 5 with the first
        self.assertEqual(got[12:], [tok(2), tok(1), tok(0), tok(23), tok(22), tok(40)])      # 5 slow: the list first, then the oldest; and the follow-up

    def test_a_new_token_whose_place_is_inside_the_top_10_has_its_turn(self):
        # $DECLAWDE (31/12/2026): 4th by relevance, its first reading stopped half way, and five hours later nobody had looked at it again
        tokens = {tok(i): {'st': 'CLEAN', 'rf': NOW - 700, 'tm': 20} for i in range(9)}
        tokens[tok(20)] = {'st': 'ERROR', 'go': 1, 'sc': NOW - 5 * 3600}
        todo = [('refresh', tok(i), i) for i in range(9)] + [('scan', tok(20), 3), ('scan', tok(21), top10.TOP)]
        self.assertEqual(self.order(tokens, todo)[0], tok(20))
        tokens[tok(20)]['sc'] = NOW - 60                                           # read a minute ago, in turns: the other new one
        self.assertEqual(self.order(tokens, todo)[0], tok(21))
        tokens[tok(20)]['sc'], tokens[tok(0)]['rf'] = NOW - 5 * 3600, NOW - top10.LATE_S
        self.assertEqual(self.order(tokens, todo)[0], tok(0))                      # never before a token of the page that is late

    def test_a_late_token_of_the_list_goes_first_even_if_slow(self):
        work = {'tokens': {tok(0): {'st': 'CLEAN', 'rf': NOW - 1300, 'tm': 600}, tok(1): {'st': 'CLEAN', 'rf': NOW - 500, 'tm': 5}}}
        todo = [('refresh', tok(1), 0), ('refresh', tok(0), 1)]
        self.assertEqual([x[1] for x in top10.round_of(todo, work, NOW)], [tok(0), tok(1)])

    def order(self, tokens, todo):
        return [t for k, t, s in top10.round_of(todo, {'tokens': tokens}, NOW)]

    def test_who_waited_too_long_outside_the_top_opens_the_round(self):
        # $ROOQ and $OFFROUTER (29/12/2026): last in the line, never read, out of the page after two hours with nothing against them
        tokens = {tok(i): {'st': 'CLEAN', 'rf': NOW - 1300, 'tm': 20} for i in range(10)}                       # the whole top 10 is late
        tokens.update({tok(11): {'rf': NOW - 3100}, tok(12): {'rf': NOW - top10.OLD_S - 60}, tok(13): {'rf': NOW - 4 * 3600, 'tm': 500}})
        todo = [('refresh', tok(i), i) for i in range(10)] + [('refresh', tok(i), 12) for i in (11, 12, 13)] + [('follow', tok(40), 12)]
        got = self.order(tokens, todo)
        self.assertEqual(got[0], tok(13))                                          # the oldest one, even slow
        self.assertEqual(got[1:11], [tok(i) for i in range(10)])                   # only one: then the top 10
        self.assertEqual(got[11:], [tok(12), tok(11), tok(40)])                    # and the others, the oldest first
        self.assertEqual(sorted(got), sorted(t for k, t, s in todo))               # nobody twice, nobody forgotten

    def test_a_reading_that_fails_does_not_keep_the_first_place(self):
        tokens = {tok(0): {'st': 'CLEAN', 'rf': NOW - 1300}, tok(11): {'rf': NOW - 9 * 3600, 'ff': NOW - 300}, tok(12): {'rf': NOW - top10.OLD_S}}
        todo = [('refresh', tok(0), 0), ('refresh', tok(11), 12), ('refresh', tok(12), 12)]
        self.assertEqual(self.order(tokens, todo)[0], tok(12))
        tokens[tok(12)]['go'] = 1                                                  # read in turns: not before a late token of the top 10
        self.assertEqual(self.order(tokens, todo)[0], tok(0))

    def test_the_first_place_goes_to_a_new_token_then_to_the_oldest_follow_up(self):
        tokens = {tok(0): {'st': 'CLEAN', 'rf': NOW - 600}, tok(41): {'st': 'REJECTED', 'sc': NOW - 9 * 3600}, tok(40): {'st': 'REJECTED', 'sc': NOW - 7 * 3600}}
        todo = [('refresh', tok(0), 0), ('scan', tok(20), top10.TOP), ('follow', tok(40), 12), ('follow', tok(41), 12)]
        self.assertEqual(self.order(tokens, todo), [tok(20), tok(0), tok(41), tok(40)])
        self.assertEqual(self.order(tokens, todo[:1] + todo[2:]), [tok(41), tok(0), tok(40)])
        tokens[tok(0)]['rf'] = NOW - 1300                                          # the top 10 is late: it goes before them
        self.assertEqual(self.order(tokens, todo)[0], tok(0))

    def test_the_reserve_keeps_its_turn(self):
        # $TGRD (30/12/2026): 10th on the page and first of the reserve while a new token was read, 35 minutes without a reading
        tokens = {tok(0): {'st': 'CLEAN', 'rf': NOW - 600}, tok(10): {'rf': NOW - 700}, tok(12): {'rf': NOW - 3500}, tok(13): {'rf': NOW - 3200}}
        todo = [('refresh', tok(0), 0), ('refresh', tok(10), top10.TOP), ('refresh', tok(12), 12), ('refresh', tok(13), 12)]
        self.assertEqual(self.order(tokens, todo), [tok(0), tok(10), tok(12), tok(13)])
        tokens[tok(10)]['rf'] = NOW - 1300                                         # late, like one of the top 10
        self.assertEqual(self.order(tokens, todo)[0], tok(10))

    def test_a_new_token_read_in_turns_lets_the_others_in_between(self):
        tokens = {tok(0): {'st': 'CLEAN', 'rf': NOW - 600}, tok(20): {'st': 'ERROR', 'go': 1, 'sc': NOW - 300}}
        todo = [('refresh', tok(0), 0), ('scan', tok(20), top10.TOP)]
        self.assertEqual(self.order(tokens, todo), [tok(0), tok(20)])
        tokens[tok(20)]['sc'] = NOW - top10.LATE_S
        self.assertEqual(self.order(tokens, todo), [tok(20), tok(0)])

    def test_nobody_is_left_behind_in_a_whole_day(self):
        # the reading times of 29/12/2026 on a slow day: the top 10 alone (one token of it takes minutes) fills the time of the robot.
        # The old order left one of them the whole day without a reading, and gave a look to 1 of the 18 that had left.
        top = [12, 15, 14, 33, 28, 16, 55, 300, 68, 38]
        out = [34, 70, 129, 55, 98, 9, 25, 35, 12, 27, 18, 28, 43, 30, 40, 28, 90]
        w = {tok(i): {'st': 'CLEAN', 'rf': NOW - 60 * i, 'tm': 1.5 * s} for i, s in enumerate(top + out)}
        w.update({tok(50 + i): {'st': 'REJECTED', 'rf': NOW - 40 * 3600, 'tm': 25} for i in range(18)})
        now, seen, worst = NOW, set(), {'top': 0, 'out': 0}
        while now < NOW + 86400:
            todo = [('refresh', tok(i), i) for i in range(10) if now - w[tok(i)]['rf'] >= top10.REFRESH_S]
            todo += [('refresh', tok(i), 12) for i in range(10, 27) if now - w[tok(i)]['rf'] >= top10.ACC_REFRESH_S]
            todo += [('follow', tok(i), 12) for i in range(50, 68) if now >= top10.follow_due(w[tok(i)])]
            now, start = now + 17, now
            for kind, t, slot in top10.round_of(todo, {'tokens': w}, now):
                if now - start > top10.STEP_S + 17:
                    break
                now += w[t]['tm']
                if kind == 'follow':
                    seen.add(t)
                else:
                    k = 'top' if slot < top10.TOP else 'out'
                    worst[k] = max(worst[k], now - w[t]['rf'])
                w[t]['rf'] = now
        self.assertLess(worst['out'], 2 * 3600)                                    # the page takes off the list what was not read for 2 h
        self.assertLess(max(now - w[tok(i)]['rf'] for i in range(27)), 2 * 3600)
        self.assertLess(worst['top'], 45 * 60)
        self.assertEqual(len(seen), 18)                                            # and the tokens that left get their looks

    def item(self, work, kind, st, why):
        market = {tok(1): good(1)}
        with mock.patch.object(top10, 'scan_token', return_value=(st, why)), mock.patch.object(top10, 'log'):
            top10.run_item((kind, tok(1), 0), work, market, {}, POLICY, 1, {}, {})
        return work['tokens'][tok(1)]

    def test_turn_that_ended_goes_on_and_failures_wait_longer(self):
        w = self.item({'tokens': {tok(1): {}}}, 'scan', 'ERROR', ['DEEP_time budget: 40 chunks'])
        self.assertEqual((w['st'], w['go'], w.get('er')), ('ERROR', 1, None))
        rows = [{'token': tok(1), 'gateReasons': []}]
        plan = lambda work, now: top10.plan(rows, work, {tok(1): good(1)}, {}, POLICY, now)[0]   # noqa: E731
        self.assertEqual(plan({'tokens': {tok(1): w}}, w['sc'] + 1), [('scan', tok(1), 0)])     # no wait
        work = {'tokens': {tok(1): w}}
        for n in (1, 2, 3):
            w = self.item(work, 'scan', 'ERROR', ['POOL_UNREAD'])
            self.assertEqual((w['er'], w.get('go')), (n, None))
        self.assertEqual(plan(work, w['sc'] + 1100), [])
        self.assertEqual(len(plan(work, w['sc'] + 1201)), 1)

    def test_failed_refresh_keeps_the_scan_and_lets_the_others_pass(self):
        import time
        work = {'tokens': {tok(1): {'st': 'CLEAN', 'sc': 100, 'rf': 200}}}
        w = self.item(work, 'refresh', 'ERROR', ['POOL_UNREAD'])
        self.assertEqual((w['st'], w['rf']), ('CLEAN', 200))
        rows = [{'token': tok(1), 'gateReasons': []}]
        now = time.time()
        self.assertEqual(top10.plan(rows, work, {tok(1): good(1)}, {}, POLICY, now)[0], [])
        self.assertEqual(len(top10.plan(rows, work, {tok(1): good(1)}, {}, POLICY, now + top10.FAIL_S + 5)[0]), 1)
        self.assertNotIn('er', self.item(work, 'refresh', 'CLEAN', []))


class Phase2(unittest.TestCase):
    """Owner, 24/12/2026: every token the scan queue accepts goes on the list outside the top 10, is scanned in full, gets
    its dev map and then its place."""
    SITE = {tok(900): 90.0, tok(901): 60.0}

    def got(self, i, **kw):
        return dict({'token': tok(i), 'sym': f'A{i}', 'at': NOW - 60, 'id': 'abc123', 'links': []}, **kw)

    def link(self, a, **kw):
        return dict({'a': a, 'u': 120.5, 's': 10, 'h': 0, 'at': NOW - 7200, 'n': 1, 'tx': '0x' + 'a' * 64}, **kw)

    def merge(self, work, got, now=NOW):
        top10.merge_accepted(work, got, self.SITE, now)
        return work

    def test_only_wallets_of_the_map_that_really_traded_it(self):
        L = self.link
        out = top10.clean_links([L(tok(900)), L(tok(5)), L(tok(901), u=3, h=5), L(tok(901), u=0, h=45, tx='<b>'), L(tok(900), u='9e9'), None, 7], self.SITE)
        self.assertEqual([x['a'] for x in out], [tok(901), tok(900)])
        self.assertNotIn('tx', out[0])
        self.assertEqual(out[1]['u'], 120.5)

    def test_what_the_site_sends_is_checked_and_an_answer_missing_changes_nothing(self):
        work = self.merge({'tokens': {}, 'events': []}, [self.got(40, links=[self.link(tok(900))]), self.got(41, token='0xZZ'), 'x', self.got(42, at=NOW + 9999),
                                                         self.got(43, at=NOW - 8 * 86400), self.got(44, sym='x' * 500, id='<script>')])
        self.assertEqual(sorted(work['tokens']), [tok(40), tok(44)])
        self.assertEqual(len(work['tokens'][tok(44)]['sym']), 20)
        self.assertIsNone(work['tokens'][tok(44)]['cm']['id'])
        self.assertEqual([e['k'] for e in work['events']], ['acc', 'acc'])
        before = json.dumps(work)
        self.assertEqual(json.dumps(self.merge(work, None)), before)
        self.assertEqual(json.dumps(self.merge(work, [self.got(40, links=[self.link(tok(900))])])), before)      # the same news twice
        self.merge(work, None, NOW + top10.ACC_KEEP_S)
        self.assertEqual(top10.accepted(work), [])

    def plan(self, work, extra=()):
        rows = [{'token': tok(i), 'symbol': f'T{i}', 'gateReasons': []} for i in range(30)]
        market = {tok(i): good(i) for i in [*range(30), *extra]}
        return top10.plan(rows, work, market, {}, POLICY, NOW), market

    def clean(self, n):
        return {tok(i): {'st': 'CLEAN', 'sc': NOW - 60, 'rf': NOW - 60} for i in range(n)}

    def test_scanned_wherever_it_stands_and_then_kept_below_the_top(self):
        work = {'tokens': dict(self.clean(12), **{tok(40): {'cm': {'at': NOW - 60, 'o': 25.5}}}), 'events': []}
        (todo, live), _ = self.plan(work, [40])
        self.assertEqual([x[:2] for x in todo], [('scan', tok(40))])
        self.assertEqual(live[-1], tok(40))
        self.assertEqual(len(live), 13)                                  # the others below the reserve stay out as before
        work['tokens'][tok(40)].update(st='CLEAN', sc=NOW - 60, rf=NOW - 60)
        self.assertEqual(self.plan(work, [40])[0][0], [])
        work['tokens'][tok(40)]['rf'] = NOW - top10.ACC_REFRESH_S
        self.assertEqual(self.plan(work, [40])[0][0], [('refresh', tok(40), top10.TOP + top10.RESERVE)])

    def test_accepted_after_a_rejection_that_can_change_is_read_at_once_but_never_after_a_sale(self):
        for why, sc, n in ((['VOLUME_6H_LOW'], NOW - 600, 1), (['VOLUME_6H_LOW'], NOW - 30, 0), (['DEV_SOLD'], NOW - 600, 0)):
            work = {'tokens': dict(self.clean(12), **{tok(40): {'st': 'REJECTED', 'why': why, 'sc': sc, 'cm': {'at': NOW - 60, 'o': 25.5}}})}
            self.assertEqual(len(self.plan(work, [40])[0][0]), n, why)

    def test_a_place_among_the_first_makes_it_enter_the_top(self):
        work = {'tokens': dict(self.clean(12), **{tok(40): {'cm': {'at': NOW - 60, 'o': 2.5}}})}
        (todo, live), _ = self.plan(work, [40])
        self.assertEqual(todo[0], ('scan', tok(40), 3))
        self.assertEqual(live[3], tok(40))

    def test_place_counts_the_wallets_of_the_site_and_does_not_move_on_every_step(self):
        radar = {'observedAt': '2026-12-20T00:00:00+00:00', 'tokens': [{'token': tok(i), 'buyers': [{'at': 1.8e9, 'score': 80}] * (10 - i), 'holders': []} for i in range(10)]}
        def place(links, **kw):
            work = {'tokens': {tok(40): {'cm': {'at': NOW}, 'lk': links, **kw}}}
            top10.place_accepted(work, {tok(40): good(40)}, radar, self.SITE, POLICY, NOW)
            return work['tokens'][tok(40)]['cm']['o']
        alone, two = place([]), place([self.link(tok(900), h=50), self.link(tok(901), h=50)])
        self.assertLess(two, alone)
        work = {'tokens': {tok(40): {'cm': {'at': NOW, 'o': 7.5, 'oAt': NOW - 60}}}}
        top10.place_accepted(work, {tok(40): good(40)}, radar, self.SITE, POLICY, NOW)
        self.assertEqual(work['tokens'][tok(40)]['cm']['o'], 7.5)
        self.assertEqual(top10.place_of(tok(3), {tok(3): 3}, {'tokens': {tok(3): {'cm': {'o': 9.5}}}}), 3)      # never loses its place

    def found(self, i, **kw):
        return dict({'token': tok(i), 'sym': f'F{i}', 'at': NOW - 600 + i, 'links': []}, **kw)

    def test_what_the_search_found_waits_its_turn_a_few_at_a_time(self):
        """30/12/2026: "não deixe a lista parada". The search of the server finds tokens; this robot reads each one whole before it is on the list."""
        work = {'tokens': dict(self.clean(12), **{tok(50): {'st': 'REJECTED', 'why': ['DEV_SOLD'], 'sc': 1}, tok(51): {'st': 'REJECTED', 'why': ['VOLUME_24H_LOW'], 'sc': NOW}}), 'events': []}
        got = [self.found(i) for i in (3, 45, 41, 42, 43, 44, 50, 51)] + [self.found(46, at=NOW - top10.FOUND_KEEP_S), self.found(47, token='0xZZ'), 'x']
        got[2]['links'] = [self.link(tok(900)), self.link(tok(5))]
        top10.merge_found(work, got, self.SITE, NOW)
        mine = [t for t, w in work['tokens'].items() if w.get('fd')]
        self.assertEqual(mine, [tok(i) for i in (41, 42, 43, 44, 45)])       # never one on the list, out for good or just refused
        self.assertEqual([x['a'] for x in work['tokens'][tok(41)]['lk']], [tok(900)])
        top10.merge_found(work, got, self.SITE, NOW)
        self.assertEqual([t for t, w in work['tokens'].items() if w.get('fd')], mine)
        self.assertEqual((top10.accepted(work), work['events']), ([], []))    # nobody sent them: not on the FASE 2 board
        for i, o in ((41, 25.5), (42, 26.5), (43, 2.5), (44, 27.5), (45, 28.5)):
            work['tokens'][tok(i)]['fd']['o'] = o
        everybody = [41, 42, 43, 44, 45]
        self.assertEqual([x[1] for x in self.plan(work, everybody)[0][0]], [tok(i) for i in (43, 41, 42, 44)])         # one for the top 10, then FOUND_OPEN below it
        self.assertEqual([x[1] for x in self.plan(work, [42, 43, 44, 45])[0][0]], [tok(i) for i in (43, 42, 44, 45)])   # one without a market takes the turn of nobody
        work['tokens'][tok(41)].update(st='CLEAN', sc=NOW, rf=NOW)
        work['tokens'][tok(42)].update(st='REJECTED', why=['TOO_FEW_SELLERS'], sc=NOW)
        top10.merge_found(work, got, self.SITE, NOW)
        todo, live = self.plan(work, everybody)[0]
        self.assertEqual([x[1] for x in todo], [tok(i) for i in (43, 44, 45)])                                       # one is on the list, the other waits an hour
        self.assertIn(tok(41), live)
        top10.merge_found(work, None, self.SITE, NOW + top10.FOUND_KEEP_S + 60)
        self.assertEqual([t for t, w in work['tokens'].items() if w.get('fd')], [])
        self.assertEqual(top10.place_of(tok(41), {}, {'tokens': {tok(41): {'o': 25.5, 'st': 'CLEAN'}}}), 25.5)       # clean, it keeps its place without the mark

    def test_a_token_of_the_search_gets_a_place_by_its_market(self):
        radar = {'observedAt': '2026-12-20T00:00:00+00:00', 'tokens': [{'token': tok(i), 'buyers': [{'at': 1.8e9, 'score': 80}] * (10 - i), 'holders': []} for i in range(10)]}
        work = {'tokens': {tok(40): {'fd': {'at': NOW}}, tok(41): {'st': 'CLEAN'}}}
        top10.place_accepted(work, {tok(40): good(40), tok(41): good(41)}, radar, self.SITE, POLICY, NOW)
        self.assertGreater(work['tokens'][tok(40)]['fd']['o'], 0)
        self.assertNotIn('o', work['tokens'][tok(41)])

    def test_board_and_events(self):
        import tempfile
        work = {'tokens': dict(self.clean(12)), 'events': []}
        for i, o in ((40, 25.5), (41, 26.5), (42, 27.5), (43, 28.5), (44, 2.5)):
            work['tokens'][tok(i)] = {'sym': f'A{i}', 'cm': {'at': NOW - 60 - i, 'first': NOW - 60, 'o': o, 'oAt': NOW}, 'lk': [self.link(tok(900))]}
        work['tokens'][tok(40)].update(st='CLEAN', sc=NOW - 60, rf=NOW - 60, map={'dev': tok(77), 'builtAt': 1})
        work['tokens'][tok(41)].update(st='REJECTED', why=['DEV_SOLD'], sc=NOW - 30)
        work['tokens'][tok(44)].update(st='CLEAN', sc=NOW - 60, rf=NOW - 60)
        (todo, live), market = self.plan(work, [40, 41, 42, 44])
        with tempfile.TemporaryDirectory() as d, mock.patch.object(top10, 'case_files', return_value=[]):
            (Path(d) / 'radar').mkdir()
            top10.write_json(Path(d) / 'radar/top10.json', {'list': [{'token': tok(i), 'mk': 1} for i in range(10)]})
            out = top10.write_outputs(d, {'observedAt': 'x'}, [{'token': tok(i)} for i in range(30)], work, market, live, todo, NOW, 1, None, POLICY, {})
            slim = json.loads((Path(d) / 'radar/top10_work.json').read_text())['tokens']
        got = {x['token']: x for x in out['phase2']}
        self.assertEqual({t[-2:]: x['st'] for t, x in got.items()}, {'28': 'below', '29': 'out', '2a': 'wait', '2b': 'weak', '2c': 'in'})
        self.assertEqual((got[tok(40)]['p'], got[tok(40)]['n'], got[tok(40)]['dv']), (13, 13, tok(77)))           # 11 of the radar (12 with 44, the reserve), then this one
        self.assertEqual(got[tok(44)]['p'], 4)
        self.assertEqual(got[tok(41)]['why'], ['DEV_SOLD'])
        self.assertEqual(got[tok(43)]['why'], ['NO_QUOTE'])
        self.assertEqual([(e['k'], e['token']) for e in out['events'] if e['k'] in ('in', 'below')], [('below', tok(40)), ('in', tok(44))])
        self.assertIn(tok(40), [x['token'] for x in out['list']])
        self.assertEqual([x['lk'][0]['a'] for x in out['list'] if x['token'] == tok(40)], [tok(900)])
        self.assertTrue(all(slim[tok(i)].get('cm') and slim[tok(i)].get('lk') for i in (40, 41, 42, 43, 44)))
        self.assertNotIn(tok(41), [x['token'] for x in out['rejected']])            # never shown on the site before: not a rejected token


class Funding(unittest.TestCase):
    """deep_dev.erc20_funding: only what was not read yet, wallet by wallet when that is fewer queries."""

    def test_queries(self):
        q = top10.deep_dev.fund_queries
        self.assertEqual(q({'a': 1, 'b': 1}, 1, 64_000_000, {}), [(['a'], 1, 10_000_000), (['b'], 1, 10_000_000)])
        self.assertEqual(q({'a': 1, 'b': 1}, 1, 1000, {'a': 900}), [(['b'], 1, 10_000_000), (['a'], 901, 10_000_000)])
        self.assertEqual(q({'a': 1}, 1, 1000, {'a': 1000}), [])
        many = {str(i): 1 for i in range(100)}
        self.assertEqual(q(many, 1, 50_000, {}), [(list(many), 1, 100_000)])           # a young token: one list


class Spread(unittest.TestCase):
    """A dev that sent the token to hundreds of wallets is out without reading every receipt; contracts are still read."""

    def scan(self, kind):
        G = top10.token_gate
        lgs = [{'transactionHash': hex(i), 'logIndex': '0x0', 'blockNumber': '0x5', 'data': '0x1',
                'topics': [top10.rpc.TRANSFER, top10.rpc.pad(tok(1)), top10.rpc.pad(tok(100 + i))]} for i in range(300)]
        with mock.patch.object(G.rpc, 'logs', return_value=lgs), mock.patch.object(G, '_code_kind', side_effect=lambda a: {x: kind for x in a}), \
                mock.patch.object(G.rpc, 'batch', return_value=[{'logs': []}] * 300) as b:
            return G.dev_scan(tok(9), 1, 10, {tok(1)}), b.call_count

    def test_many_wallets_or_many_contracts(self):
        r, reads = self.scan('eoa')
        self.assertEqual((r['spread'], reads, r['scannedTo']), (True, 0, {}))
        r, reads = self.scan('contract')
        self.assertEqual((r['spread'], reads, len(r['moved'])), (False, 1, 40))


class LaunchRobot(unittest.TestCase):
    """A signer that launched many tokens is out even when only one of them is a candidate of this run."""

    def test_counts_every_launch_and_reads_only_new_blocks(self):
        G, cache = top10.token_gate, {'tokens': {tok(9): {'mint': {'signer': tok(1), 'block': 5, 'tx': '0x1', 'to': None}}}}
        with mock.patch.object(G.rpc, 'logs', return_value=[{}] * 3) as logs:
            self.assertEqual(G.launches(tok(1), G.PONS_START + 10, cache), 3)
            self.assertEqual(G.launches(tok(1), G.PONS_START + 10, cache), 3)
            self.assertEqual(logs.call_count, 1)
            self.assertEqual(G.dev_check(tok(9), {}, G.PONS_START + 20, cache, {tok(1): 1})[0], ['DEV_SHARED_DEPLOYER'])      # 3 + 3
            self.assertEqual(logs.call_args[0][1], G.PONS_START + 11)


class SinceItEntered(unittest.TestCase):
    """The chart of the page: the price when a token entered the list and the highest one after that."""

    def test_price_kept_from_the_real_moment(self):
        w = {'in': NOW}
        top10.track_price(w, 2.0, NOW)
        top10.track_price(w, 5.0, NOW + 600)
        top10.track_price(w, 3.0, NOW + 1200)
        self.assertEqual((w['ip'], w['mp'], w['ma']), (2.0, 5.0, NOW + 600))
        old = {'in': NOW - 86400}                                      # entered before the robot kept it: never made up later
        top10.track_price(old, 2.0, NOW)
        self.assertNotIn('ip', old)
        for px in (None, 0, float('nan'), '2'):
            w = {'in': NOW}
            top10.track_price(w, px, NOW)
            self.assertNotIn('ip', w)
        w = {}
        top10.track_price(w, 2.0, NOW)                                 # not on the top yet
        self.assertEqual(w, {})

    def test_goes_out_with_the_list(self):
        import tempfile
        work = {'tokens': {tok(4): {'st': 'CLEAN', 'sym': 'D', 'o': 4, 'sc': NOW - 60}}, 'events': []}
        with tempfile.TemporaryDirectory() as d:
            out = top10.write_outputs(d, {}, [], work, {tok(4): good(4)}, [tok(4)], [], NOW, 1, None, POLICY, {})
        x = out['list'][0]
        self.assertEqual((x['in'], x['ip'], x['mp']), (NOW, good(4)['priceUsd'], good(4)['priceUsd']))


class Rejected(unittest.TestCase):
    """TOKENS REJEITADOS: only tokens that were on the list; perm (out for good) and mkt (weak market, comes back)."""

    def test_rejected_list(self):
        import tempfile
        bad = good(1, txns={'h24': {'buys': 0, 'sells': 30}})
        market = {tok(1): bad, tok(4): good(4), tok(5): good(5), tok(7): good(7)}
        work = {'tokens': {
            tok(1): {'st': 'CLEAN', 'was': 1, 'sym': 'A', 'o': 1, 'sc': NOW - 60},            # a whole day without a buy
            tok(2): {'st': 'REJECTED', 'was': 1, 'sym': 'B', 'why': ['DEV_SIDE_WALLET_SOLD'], 'sc': NOW - 30, 'rj': NOW - 30, 'rk': 'perm'},
            tok(3): {'st': 'REJECTED', 'sym': 'C', 'why': ['DEV_SOLD'], 'sc': NOW - 30},       # never on the site
            tok(4): {'st': 'CLEAN', 'sym': 'D', 'o': 4, 'sc': NOW - 60},                       # in the top now
            tok(5): {'st': 'CLEAN', 'was': 1, 'sym': 'E', 'o': 5, 'sc': NOW - 9 * 3600},     # passes, below the top
            tok(6): {'st': 'REJECTED', 'was': 1, 'sym': 'F', 'why': ['HONEYPOT'], 'sc': 0, 'rj': NOW - 15 * 86400, 'rk': 'perm'},
            tok(7): {'st': 'REJECTED', 'was': 1, 'sym': 'G', 'why': ['FEW_INDEPENDENT_SELLERS'], 'sc': NOW - 100},
        }, 'events': []}
        with tempfile.TemporaryDirectory() as d:
            out = top10.write_outputs(d, {}, [], work, market, [tok(4)], [], NOW, 1, None, POLICY, {})
        rej = {x['token']: x for x in out['rejected']}
        self.assertEqual(set(rej), {tok(1), tok(2), tok(7)})
        self.assertEqual(rej[tok(1)]['rk'], 'obs')
        self.assertIn('NO_BUYS_LAST_60_MIN', rej[tok(1)]['why'])
        self.assertEqual(rej[tok(2)]['rk'], 'perm')
        self.assertEqual(rej[tok(7)]['rk'], 'mkt')                      # only a day without a buy is observation
        self.assertEqual([x['token'] for x in out['list']][:1], [tok(4)])
        self.assertEqual(work['tokens'][tok(4)].get('was'), 1)          # shown now: may be rejected later
        self.assertNotIn(tok(4), rej)

    def test_too_much_in_one_hand(self):
        """hands.py: out while they hold it, the reason and the numbers on the page; when they leave, the whole scan again."""
        import tempfile
        from unittest import mock
        T = tok(1)
        mint = {'mint': {'block': 5, 'signer': tok(9)}, 'deep': {'status': 'CLEAN', 'members': {tok(8): {}}}}
        work = {'tokens': {T: {'st': 'CLEAN', 'was': 1, 'sym': 'A', 'o': 1, 'sc': NOW - 60, 'rf': NOW - 60, 'e': mint}}, 'events': []}
        big = {'lv': 'refuse', 'at': NOW, 'w': [tok(9)], 'it': [{'k': 'DEV_GROUP', 'n': 1, 'now': 70.1, 'peak': 70.1, 'ix': [0]}]}

        def run(items, chain, now, pay, budget, log, pay_s):
            self.assertEqual(items[T][1:], (5, {tok(8), tok(9)}, 'the pool', 90000))
            items[T][0]['hd'] = big
            return {T: ['DEV_HOLDS_SUPPLY']}, set()
        with mock.patch.object(top10.hands, 'run', run):
            top10.check_hands(work, NOW, market={T: {'pool': 'the pool', 'fdv': 90000}})
        market = {T: good(1)}
        plan = lambda: top10.plan([{'token': T, 'symbol': 'A'}], work, market, {}, POLICY, NOW + 2 * 3600)      # noqa: E731
        self.assertEqual(plan()[1], [])                                 # not even an hour later: they still hold it
        with tempfile.TemporaryDirectory() as d:
            out = top10.write_outputs(d, {}, [], work, market, [], [], NOW, 1, None, POLICY, {})
        r = out['rejected'][0]
        self.assertEqual((out['list'], r['why'], r['rk'], r['hd']['it'][0]['now']), ([], ['DEV_HOLDS_SUPPLY'], 'mkt', 70.1))
        self.assertNotIn('w', r['hd'])                                  # the addresses do not go to the page, nor which ones they were
        self.assertEqual(set(r['hd']['it'][0]), {'k', 'n', 'now', 'peak'})
        with mock.patch.object(top10.hands, 'run', lambda items, *a, **k: (items[T][0].pop('hd'), ({}, {T}))[1]):
            top10.check_hands(work, NOW)
        self.assertEqual([x[:2] for x in plan()[0] if x[0] == 'scan'], [('scan', T)])

    def test_kind(self):
        self.assertEqual(top10.rej_kind(['DEV_SOLD']), 'perm')
        self.assertEqual(top10.rej_kind(['TRANSFER_PAUSABLE']), 'perm')        # a contract problem
        self.assertEqual(top10.rej_kind(['VOLUME_24H_LOW', 'NO_BUYS_LAST_60_MIN']), 'obs')
        self.assertEqual(top10.rej_kind(['VOLUME_24H_LOW', 'POOL_MONEY_LOW']), 'mkt')

    def test_large_group_read_again_and_small(self):
        """$MOTH and $ATTESTA (28/12/2026): out for good by a wrong count; the follow-up read the group whole, small and clean."""
        def go(market=None, why=('DEEP_TOO_WIDE',), deep=None):
            w = {'st': 'REJECTED', 'was': 1, 'sym': 'M', 'why': list(why), 'sc': NOW - 9, 'rj': 5, 'rk': 'perm', 'case': 5, 'o': 1,
                 'e': {'deep': dict({'status': 'CLEAN', 'in': 1, 'members': {'a': 1}}, **(deep or {}))}}
            with mock.patch.object(top10, 'log', lambda *a: None):
                top10.wide_again({'tokens': {tok(1): w}}, market or {}, POLICY)
            return w
        w = go({tok(1): good(1)})
        self.assertEqual((w['st'], w['why'], 'case' in w), ('ERROR', [], False))          # never clean by itself: the whole scan comes first
        self.assertEqual(top10.plan([good(1)], {'tokens': {tok(1): w}}, {tok(1): good(1)}, {}, POLICY, NOW)[0][0][:2], ('scan', tok(1)))
        weak = go({tok(1): good(1, liquidity=100)})
        self.assertEqual((weak['st'], top10.rej_kind(weak['why'])), ('REJECTED', 'mkt'))
        self.assertEqual(go()['why'], ['NO_QUOTE'])
        for kept in (go(why=('DEV_SOLD', 'DEEP_TOO_WIDE')), go(deep={'status': 'TOO_WIDE'}), go(deep={'status': 'SOLD'}), go(deep={'in': None})):
            self.assertEqual((kept['rk'], top10.rej_kind(kept['why'])), ('perm', 'perm'))

    def test_remap_after_a_sale(self):
        work = {tok(2): {'st': 'REJECTED', 'was': 1, 'why': ['DEV_SOLD'], 'sc': NOW, 'rj': NOW, 'e': {'mint': {'block': 1}},
                         'map': {'builtAt': NOW - 100}}}
        todo, _ = top10.plan([], {'tokens': work}, {}, {}, POLICY, NOW)
        self.assertEqual(todo, [('remap', tok(2), top10.TOP - 1)])
        work[tok(2)]['map']['builtAt'] = NOW + 1
        self.assertEqual(top10.plan([], {'tokens': work}, {}, {}, POLICY, NOW)[0], [])


class Observation(unittest.TestCase):
    """Owner, 23 and 24/12/2026: a day without a buy = 48 h under observation, a check every ~12 h, then back or discarded."""
    KEPT = tok(77)

    def dead(self, i, **kw):
        return good(i, **dict({'volume': {'h1': 0, 'h6': 10, 'h24': 900}, 'txns': {'h1': {'buys': 0, 'sells': 0}, 'h6': {'buys': 0, 'sells': 1}, 'h24': {'buys': 0, 'sells': 5}}}, **kw))

    def out(self, work, market, live=()):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            return top10.write_outputs(d, {}, [], {'tokens': work, 'events': []}, market, list(live), [], NOW, 1, None, POLICY, {})

    def w(self, **kw):
        return dict({'st': 'CLEAN', 'was': 1, 'sym': 'A', 'sc': NOW - 60, 'rf': NOW - 60, 'e': {'mint': {'signer': tok(500)}}}, **kw)

    def test_starts_and_keeps_its_clock(self):
        work = {tok(1): self.w(rj=NOW - 70 * 3600, rk='mkt', fn=4), tok(2): self.w(rj=NOW - 40 * 3600, rk='obs', ob=NOW - 40 * 3600, fn=3)}
        out = self.out(work, {tok(1): self.dead(1), tok(2): self.dead(2)})
        r = {x['token']: x for x in out['rejected']}
        self.assertEqual((r[tok(1)]['rk'], r[tok(1)]['ob'], r[tok(1)]['fn']), ('obs', NOW, 0))
        self.assertEqual((r[tok(2)]['ob'], r[tok(2)]['fn']), (NOW - 40 * 3600, 3))
        self.assertEqual(r[tok(1)]['nx'], NOW - 60 + 12 * 3600)

    def test_discarded_after_48h(self):
        work = {tok(1): self.w(rj=NOW - 49 * 3600, rk='obs', ob=NOW - 49 * 3600)}
        out = self.out(work, {tok(1): self.dead(1)})
        self.assertEqual((out['rejected'], out['list']), ([], []))
        self.assertEqual(out['events'][0]['why'], ['NO_VOLUME_48H'])
        self.assertNotIn('was', work[tok(1)])
        self.assertEqual(work[tok(1)]['st'], 'REJECTED')                    # only a new full scan brings it back
        self.assertEqual(self.out(work, {tok(1): self.dead(1)})['rejected'], [])

    def test_volume_back(self):
        work = {tok(1): self.w(rj=NOW - 9000, rk='obs', ob=NOW - 9000, fn=1)}
        out = self.out(work, {tok(1): good(1)}, [tok(1)])
        self.assertEqual([x['token'] for x in out['list']], [tok(1)])
        self.assertFalse({'rj', 'ob', 'fn'} & set(work[tok(1)]))

    def test_checked_every_12h(self):
        for ago, want in ((11, []), (13, ['follow'])):
            w = self.w(rj=NOW - 90000, ob=NOW - 90000, sc=NOW - ago * 3600, rf=NOW - ago * 3600)
            todo, _ = top10.plan([], {'tokens': {tok(1): w}}, {tok(1): self.dead(1)}, {}, POLICY, NOW)
            self.assertEqual([k for k, _, _ in todo], want)

    def test_kept_token(self):
        k = self.KEPT
        top10.token_gate.KEEP.add(k)
        self.addCleanup(top10.token_gate.KEEP.discard, k)
        rows, work = [{'token': k, 'symbol': 'KEPT', 'gateReasons': []}], {'tokens': {k: self.w()}}
        plan = lambda **kw: top10.plan(rows, work, {k: self.dead(1, token=k, **kw)}, {}, POLICY, NOW)[1]
        self.assertEqual(plan(), [k])                                       # quiet: stays in the top
        self.assertEqual(plan(liquidity=500), [])                           # a real problem still takes it out
        self.assertEqual(top10.token_gate.excused({'token': k}, ['FEW_TRADERS', 'DEV_SOLD']), ['DEV_SOLD'])


class Flagged(unittest.TestCase):
    """Owner, 24/12/2026: "overdrive desativou o x e sumiu, remova o agora e coloque em red flag"."""
    T = next(iter(top10.token_gate.FLAGGED))
    F = {t: f['why'] for t, f in top10.token_gate.FLAGGED.items()}

    def test_out_for_good_whatever_the_market_says(self):
        w = {'st': 'CLEAN', 'was': 1, 'sym': 'OVRD', 'sc': NOW - 60, 'rf': NOW - 60, 'paid': [NOW, True], 'info': {'x': 'https://x.com/UseOverdrive'},
             'e': {'mint': {'signer': tok(500)}}, 'map': {'dev': tok(500), 'builtAt': NOW}, 'cm': {'at': NOW - 10}}
        work = {'tokens': {self.T: w}, 'events': []}
        market = {self.T: good(1, token=self.T, on=1)}
        top10.flag_tokens(work, self.F, NOW)
        todo, live = top10.plan([{'token': self.T, 'symbol': 'OVRD', 'gateReasons': []}], work, market, {}, POLICY, NOW + 9000)
        self.assertEqual((todo, live), ([], []))                            # never scanned to come back, accepted by the queue or not
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            out = top10.write_outputs(d, {}, [], work, market, live, todo, NOW, 1, None, POLICY, {})
        self.assertEqual(out['list'], [])
        r = out['rejected'][0]
        self.assertEqual((r['token'], r['rk'], r['why']), (self.T, 'perm', ['X_GONE', 'SITE_GONE']))
        self.assertNotIn('xu', r)                                           # no link to a dead account
        self.assertEqual((out['cases'][0]['k'], out['events'][0]['k'], out['events'][0]['why']), ('gone', 'out', ['X_GONE', 'SITE_GONE']))
        n = len(work['events'])
        top10.flag_tokens(work, self.F, NOW + 60)                                   # once
        self.assertEqual((len(work['events']), w['rj']), (n, NOW))

    def test_out_already_for_something_that_may_change(self):
        t = [x for x, f in self.F.items() if 'HOUSE_SOLD' in f][0]                  # $RUNNER, 29/12/2026: out for its robots, and it could come back
        w = {'st': 'REJECTED', 'was': 1, 'rk': 'mkt', 'rj': NOW - 5000, 'why': ['HOUSE_BOTS'], 'sym': 'RUNNER', 'e': {'mint': {'signer': tok(500), 'tx': '0x1', 'block': 1}, 'lp': {'pool': '0x' + '6' * 64}},
             'map': {'dev': tok(500), 'builtAt': NOW - 5000}}
        work = {'tokens': {t: w}, 'events': []}
        top10.flag_tokens(work, self.F, NOW); top10.flag_tokens(work, self.F, NOW + 60)
        self.assertEqual((w['rk'], w['rj'], w['why']), ('perm', NOW, ['HOUSE_SOLD', 'HOUSE_BOTS']))
        todo, _ = top10.plan([], work, {}, {}, POLICY, NOW + 90)
        self.assertIn(('remap', t), [x[:2] for x in todo])                          # its map shows what the robots sold
        own = {'own': {tok(9): [.1, .3, '0x2', 3]}, 'got': .2, 'buy': .1, 'sell': .3}
        with mock.patch.object(top10.pool_lp, 'own_trades', lambda *a: own), mock.patch.object(top10.dev_map, 'build', lambda t, s, e, h, **k: {'_rows': [], 'own': e['lp']['own']}):
            top10.remap_token(t, w, 99, {})
        self.assertEqual(w['map']['own'], own)

    def test_a_sale_stays_next_to_it(self):
        work = {'tokens': {self.T: {'st': 'REJECTED', 'was': 1, 'why': ['DEV_SOLD', 'VOLUME_24H_LOW'], 'sym': 'OVRD'}}}
        top10.flag_tokens(work, self.F, NOW)
        self.assertEqual(work['tokens'][self.T]['why'], ['X_GONE', 'SITE_GONE', 'DEV_SOLD'])
        self.assertEqual(top10.case_kind(work['tokens'][self.T]['why']), 'sold')


class ProjectCheck(unittest.TestCase):
    """Owner, 24/12/2026: "faca analises a cada 24 horas em todos os tokens, se o x ou site sumir rejeite o imediatamente"."""
    pc = top10.project_check

    def read(self, items, now, x=None, web=None, control=True):
        """One pass with the answers given: x = {handle: state}, web = {url: state}; the others are there."""
        from unittest import mock
        with mock.patch.object(self.pc, 'x_state', lambda h: (x or {}).get(h, 1)), mock.patch.object(self.pc, 'x_answers', lambda: control), \
                mock.patch.object(self.pc, 'site_state', lambda u, seen=False: (web or {}).get(u, 1)):
            return self.pc.run(items, now, log=lambda *a: None)

    def item(self, x='proj', web='https://proj.app'):
        return {}, {'x': x and 'https://x.com/' + x, 'web': web}

    def test_once_a_day(self):
        it = {tok(1): self.item()}
        self.assertEqual(self.read(it, NOW), {})
        p = it[tok(1)][0]['pj']
        self.assertEqual((p['x'], p['web'], p['at'], p['nx']), ('proj', 'https://proj.app', NOW, NOW + 24 * 3600))
        self.assertEqual(self.read(it, NOW + 3600, x={'proj': 0}), {})      # not due yet: not read
        self.assertFalse(self.pc.suspect(it[tok(1)][0]))

    def test_x_or_site_gone_is_read_twice_minutes_apart(self):
        for ans, code in (({'x': {'proj': 0}}, 'X_GONE'), ({'web': {'https://proj.app': 0}}, 'SITE_GONE')):
            it = {tok(1): self.item()}
            self.assertEqual(self.read(it, NOW, **ans), {})
            self.assertTrue(self.pc.suspect(it[tok(1)][0]))                 # off the list already
            self.assertEqual(self.read(it, NOW + 300, **ans), {tok(1): [code]})

    def test_back_at_the_second_reading(self):
        it = {tok(1): self.item()}
        self.read(it, NOW, x={'proj': 0})
        self.assertEqual(self.read(it, NOW + 300), {})
        self.assertFalse(self.pc.suspect(it[tok(1)][0]))

    def test_no_answer_says_nothing(self):
        it = {tok(1): self.item()}
        for i in range(5):
            self.assertEqual(self.read(it, NOW + i * 3700, x={'proj': None}), {})
        self.assertFalse(self.pc.suspect(it[tok(1)][0]))
        self.assertEqual(self.read(it, NOW + 90000, x={'proj': 0}, control=False), {})      # X does not know real accounts: ignored
        self.assertFalse(self.pc.suspect(it[tok(1)][0]))

    def test_server_silent_for_a_day(self):
        it, no = {tok(1): self.item()}, {'https://proj.app': None}
        self.assertEqual(self.read(it, NOW, web=no), {})
        self.assertEqual(self.read(it, NOW + 23 * 3600, web=no), {})
        self.assertEqual(self.read(it, NOW + 24 * 3600, web=no), {})        # a day: first reading as gone
        self.assertEqual(self.read(it, NOW + 24 * 3600 + 300, web=no), {tok(1): ['SITE_GONE']})

    def test_many_at_once_need_more_readings(self):
        it = {tok(i): self.item(x=f'p{i}', web=None) for i in range(5)}
        bad = {f'p{i}': 0 for i in range(5)}
        got = [len(self.read(it, NOW + i * 300, x=bad)) for i in range(4)]
        self.assertEqual(got, [0, 0, 0, 5])

    def test_link_taken_off_the_profile_is_still_read(self):
        w, info = self.item()
        self.read({tok(1): (w, info)}, NOW)
        gone = {tok(1): (w, {'x': None, 'web': None})}
        self.read(gone, NOW + 90000, x={'proj': 0})
        self.assertEqual(self.read(gone, NOW + 90300, x={'proj': 0}), {tok(1): ['X_GONE']})

    def test_no_links_no_rejection(self):
        it = {tok(1): ({}, {'x': None, 'web': 'https://t.me/group'}), tok(2): ({}, None)}
        self.assertEqual(self.read(it, NOW), {})
        self.assertNotIn('at', it[tok(1)][0]['pj'])

    def test_what_a_site_answers(self):
        from unittest import mock
        def st(codes, url='https://a.app/', seen=False, dns=False):
            with mock.patch.object(self.pc, 'status', lambda u: codes.get(u)), mock.patch.object(self.pc, 'no_domain', lambda h: dns):
                return self.pc.site_state(url, seen)
        self.assertEqual([st({'https://a.app/': c}) for c in (200, 403, 429, 404, 410, 500, 503)], [1, 1, 1, 0, 0, None, None])
        self.assertEqual((st({}), st({}, dns=True)), (None, 0))
        inner = {'https://a.app/x': 404, 'https://a.app/': 200}
        self.assertEqual((st(inner, 'https://a.app/x'), st(inner, 'https://a.app/x', seen=True)), (1, 0))
        for u in ('http://127.0.0.1/', 'http://169.254.169.254/x', 'http://10.0.0.1/', 'file:///etc/passwd'):
            self.assertFalse(self.pc._public(u))

    def test_out_of_the_list_and_of_the_galaxies(self):
        w = lambda: {'st': 'CLEAN', 'was': 1, 'sym': 'A', 'sc': NOW, 'rf': NOW, 'info': {'x': 'https://x.com/a1'}}
        work = {'tokens': {tok(1): w(), tok(2): dict(w(), info={'x': 'https://x.com/a2'})}, 'events': []}
        market = {tok(i): good(i, on=1) for i in (1, 2, 3)}
        rows = [{'token': tok(3), 'symbol': 'GAL', 'gateReasons': [], 'info': {'x': 'https://x.com/a3'}}, {'token': tok(4), 'gateReasons': ['VOLUME_24H_LOW'], 'info': {'x': 'https://x.com/a4'}}]
        from unittest import mock
        with mock.patch.object(self.pc, 'x_state', lambda h: {'a1': 0, 'a3': 0, 'a4': 0}.get(h, 1)), mock.patch.object(self.pc, 'x_answers', lambda: True):
            top10.check_projects(work, market, rows, NOW)
            self.assertEqual(top10.plan([{'token': tok(i), 'gateReasons': []} for i in (1, 2)], work, market, {}, POLICY, NOW)[1], [tok(2)])      # off at the first reading
            top10.check_projects(work, market, rows, NOW + 300)
        a, b, g = (work['tokens'].get(tok(i)) for i in (1, 2, 3))
        self.assertEqual((a['st'], a['why'], a['rk'], b['st']), ('REJECTED', ['X_GONE'], 'perm', 'CLEAN'))
        self.assertEqual((g['st'], g['why'], g.get('was')), ('REJECTED', ['X_GONE'], None))
        self.assertNotIn(tok(4), work['tokens'])                            # never on the site: not read
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            out = top10.write_outputs(d, {}, rows, work, market, [tok(2)], [], NOW + 300, 1, None, POLICY, {})
        self.assertEqual([x['token'] for x in out['list']], [tok(2)])
        self.assertEqual(out['list'][0]['pj'], {'at': NOW, 'x': 1, 'w': 0})
        self.assertEqual([x['token'] for x in out['rejected']], [tok(1)])
        self.assertEqual(out['gone'], [{'token': tok(3), 'why': ['X_GONE'], 'at': NOW + 300}])


class MarketStandard(unittest.TestCase):
    """Owner, 23/12/2026: the daily volume follows the strength of the market, and only goes down from the old US$ 5 thousand."""
    P = {'thresholds': {'min_liquidity_usd': 2000, 'min_liquidity_to_valuation_ratio': .05, 'rapid_drop_15m_pct': 50}}

    def setUp(self):
        tg = top10.token_gate
        self.addCleanup(tg.use_standard, {'low': tg.MIN_VOLUME_24H, 'high': tg.HIGH_VOLUME_24H})

    def rows(self, scale, n=60, **kw):
        return [dict({'token': tok(i), 'fdv': 5e4, 'liquidity': 1.5e4, 'volume': {'h24': scale * (i + 1)},
                      'txns': {'h24': {'buys': 30, 'sells': 20}}, 'categories': ['NEW', 'VOLUME']}, **kw) for i in range(n)]

    def std(self, *a, **kw):
        return top10.token_gate.market_standard(self.rows(*a, **kw), self.P)

    def test_volume_follows_the_market(self):
        self.assertEqual(self.std(100), {'low': 2100, 'high': 5000})       # the quietest third, the busiest fifth
        self.assertEqual(self.std(200), {'low': 4200, 'high': 9800})       # twice the market, twice the standard
        self.assertEqual(self.std(10)['low'], 1000)                                  # weak market: never below US$ 1 thousand
        self.assertEqual(self.std(9000)['low'], 5000)                                # strong: never above the old rule

    def test_only_live_tokens_of_the_size_count(self):
        for kw in ({'fdv': 5e7}, {'liquidity': 100}, {'txns': {'h24': {'buys': 2}}}):
            self.assertIsNone(self.std(200, **kw))
        self.assertIsNone(self.std(200, n=20))                                       # too few to tell

    def test_levels_and_tag(self):
        tg = top10.token_gate
        rows = self.rows(200)
        want = {'low': 4200, 'high': 9800}
        self.assertEqual(tg.mark_market(rows, self.P), want)
        self.assertEqual([rows[i]['vl'] for i in (0, 19, 20, 47, 48, 59)], [0, 0, 1, 1, 2, 2])
        self.assertEqual([rows[i]['categories'] for i in (20, 59)], [['NEW'], ['NEW', 'VOLUME']])
        self.assertEqual(tg.mark_market(self.rows(9000, n=5), self.P), want)         # a small sample keeps the last standard
        self.assertEqual(tg.mark_market(self.rows(9000), self.P, measure=False), want)
        r = dict(rows[19], priceUsd=1)
        self.assertEqual(tg.market_reasons(r, self.P), ['VOLUME_24H_LOW'])
        self.assertEqual(tg.market_reasons(dict(r, volume={'h24': 4300}), self.P), [])
        for bad in (None, 7000, {'low': 1}, {'low': 'x', 'high': 1}):
            self.assertEqual(tg.use_standard(bad), want)
        self.assertEqual(tg.use_standard({'low': 1, 'high': 1}), {'low': 1000, 'high': 5000})


class DayRule(unittest.TestCase):
    """Owner, 24/12/2026: "somente tokens com mais de 24 horas sem compras entram pra observacao" ($VERIQ had 43 buys in the day
    and was taken out for having none in the last hour)."""
    P = {'thresholds': {'min_liquidity_usd': 2000, 'min_liquidity_to_valuation_ratio': .05, 'rapid_drop_15m_pct': 50}}

    def row(self, i=1, buys=43, sells=33, vol=5237, **kw):
        return dict({'token': tok(i), 'priceUsd': 1, 'fdv': 23484, 'liquidity': 13658, 'quoteUsd': 6000, 'volume': {'h6': 0, 'h24': vol},
                     'txns': {'h1': {'buys': 0, 'sells': 0}, 'h6': {'buys': 0, 'sells': 0}, 'h24': {'buys': buys, 'sells': sells}}}, **kw)

    def test_hours_without_a_buy_do_not_count(self):
        why = lambda **kw: top10.token_gate.market_reasons(self.row(**kw), self.P)
        self.assertEqual(why(), [])
        self.assertEqual(why(buys=0), ['NO_BUYS_LAST_60_MIN'])
        self.assertEqual(why(buys=0, on=1), ['NO_BUYS_LAST_60_MIN'])
        self.assertEqual(why(buys=2, sells=1, vol=300), ['VOLUME_24H_LOW', 'LOW_ACTIVITY_6H'])       # a new one does not enter
        self.assertEqual(why(buys=2, sells=1, vol=300, on=1), [])                                      # one of the site stays
        self.assertEqual(why(buys=2, sells=1, vol=300, on=1, liquidity=500), ['LIQUIDITY_BELOW_MIN', 'LIQUIDITY_TO_VALUATION_LOW'])

    def test_kinds(self):
        self.assertEqual([top10.rej_kind(x) for x in (['NO_BUYS_LAST_60_MIN'], ['NO_BUYS_LAST_60_MIN', 'VOLUME_24H_LOW'], ['VOLUME_24H_LOW'], ['FEW_TRADERS'])],
                         ['obs', 'obs', 'mkt', 'mkt'])

    def test_little_trading_goes_after_the_others_and_nothing_vanishes(self):
        import tempfile
        old = {'st': 'CLEAN', 'was': 1, 'sc': NOW - 3 * 3600, 'rf': NOW - 3 * 3600, 'g': {'sellers24h': 20, 'traders24h': 40}}
        work = {'tokens': {tok(i): dict(old, sym=f'T{i}', o=i) for i in range(1, 16)},
                'events': [{'at': NOW - 60, 'k': 'out', 'token': tok(15), 'why': ['NO_BUYS_LAST_60_MIN']}, {'at': NOW - 60, 'k': 'out', 'token': tok(14), 'why': ['BELOW_THE_TOP']}]}
        market = {tok(i): self.row(i) for i in range(1, 16)}
        market[tok(1)] = self.row(1, buys=3, sells=1, vol=200)          # best place, almost no trading
        work['tokens'][tok(2)]['g'] = {'sellers24h': 3, 'traders24h': 40}
        market[tok(3)] = self.row(3, buys=0, sells=9)                   # a whole day without a buy
        top10.mark_on(market, work)
        todo, live = top10.plan([], work, market, {}, self.P, NOW)
        order = [tok(i) for i in (*range(4, 16), 1, 2)]
        self.assertEqual(live, order)
        self.assertEqual({t for k, t, _ in todo if k == 'refresh'}, set(order))      # the ones below the top 10 are read again too
        with tempfile.TemporaryDirectory() as d:
            out = top10.write_outputs(d, {}, [], work, market, live, [], NOW, 1, None, self.P, {})
        self.assertEqual([x['token'] for x in out['list']], order)
        self.assertEqual([x['token'] for x in out['list'] if x['th']], [tok(1), tok(2)])
        self.assertEqual([(x['token'], x['rk']) for x in out['rejected']], [(tok(3), 'obs')])
        self.assertEqual([e['why'] for e in out['events']], [['BELOW_THE_TOP']])       # "no buys" is no longer true for 15


class Watched(unittest.TestCase):
    """Owner, 29/12/2026: "Mude o 2 deixando os tokens em observação", "deixe 10% em observação". A token that passed the whole filter."""
    P, row = DayRule.P, DayRule.row

    def w(self, i, people=60, whole=1, held=None, **kw):
        hd = {'hd': {'lv': 'alert', 'at': NOW, 'w': [], 'it': [{'k': 'GROUP', 'n': 5, 'now': held, 'peak': held, 'ix': []}]}} if held else {}
        return {'st': 'CLEAN', 'was': 1, 'in': NOW - 9 * 86400, 'sc': NOW - 3 * 3600, 'rf': NOW - 3 * 3600, 'g': {'sellers24h': 20, 'traders24h': 40}, 'sym': f'T{i}', 'o': i,
                'e': {'mint': {'signer': tok(500), 'block': 1}, 'lp': {'crowd': {'n': 90, 'p': people, 'w': whole, 'a': None, 'h': 0, 'hb': 0}}}, **hd, **kw}

    def turn(self, work, market, now=NOW):
        import tempfile
        top10.mark_on(market, work)
        todo, live = top10.plan([], work, market, {}, self.P, now)
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / 'radar').mkdir()
            (Path(d) / 'radar/top10.json').write_text(json.dumps({'list': [{'token': tok(1), 'mk': 1}, {'token': tok(4), 'mk': 1}]}))
            return top10.write_outputs(d, {}, [], work, market, live, [], now, 1, None, self.P, {}), todo

    def test_why(self):
        self.assertEqual([top10.watched(x) for x in (self.w(1), self.w(1, 24), self.w(1, 25), self.w(1, 3, whole=0), self.w(1, held=10), self.w(1, held=9.9), self.w(1, 4, held=18.7), {})],
                         [[], ['FEW_PEOPLE'], [], [], ['SUPPLY_WATCH'], [], ['SUPPLY_WATCH', 'FEW_PEOPLE'], []])
        self.assertEqual([top10.rej_kind(x) for x in (['SUPPLY_WATCH'], ['FEW_PEOPLE', 'NO_BUYS_LAST_60_MIN'], ['SUPPLY_WATCH', 'PRICE_COLLAPSE'], ['FEW_PEOPLE', 'DEV_SOLD'])], ['obs', 'obs', 'mkt', 'perm'])

    def test_off_the_list_read_like_the_others_and_back(self):
        work = {'tokens': {tok(1): self.w(1, held=12), tok(2): self.w(2, 13), tok(3): self.w(3), tok(4): self.w(4)}, 'events': []}
        market = {tok(i): self.row(i) for i in range(1, 5)}
        out, todo = self.turn(work, market)
        self.assertEqual([x['token'] for x in out['list']], [tok(3), tok(4)])
        self.assertEqual({x['token']: (x['rk'], x['why'], 'ob' in x) for x in out['rejected']}, {tok(1): ('obs', ['SUPPLY_WATCH'], False), tok(2): ('obs', ['FEW_PEOPLE'], False)})
        self.assertEqual({t: k for k, t, _ in todo}, {tok(i): 'refresh' for i in range(1, 5)})             # the dev of a token under observation is still read
        self.assertEqual([(e['token'], e['k'], e['why']) for e in out['events'] if e['k'] == 'out'], [(tok(1), 'out', ['SUPPLY_WATCH'])])
        self.assertNotIn('wl', out['rejected'][0])                                                           # nobody is told as being behind a rejected token
        # no deadline: ten days later it is still there; and when more people come, it is back with the day it was found
        out, _ = self.turn(work, market, NOW + 10 * 86400)
        self.assertEqual({x['token'] for x in out['rejected']}, {tok(1), tok(2)})
        work['tokens'][tok(2)]['e']['lp']['crowd']['p'] = 25
        work['tokens'][tok(2)]['rf'] = NOW + 10 * 86400
        out, _ = self.turn(work, market, NOW + 10 * 86400)
        self.assertIn(tok(2), [x['token'] for x in out['list']])
        self.assertEqual((work['tokens'][tok(2)]['in'], 'ob' in work['tokens'][tok(2)]), (NOW - 9 * 86400, False))

    def test_a_day_without_a_buy_starts_its_own_48_hours(self):
        work, market = {'tokens': {tok(2): self.w(2, 13)}, 'events': []}, {tok(2): self.row(2)}
        self.turn(work, market)
        later = NOW + 5 * 86400
        market[tok(2)] = self.row(2, buys=0, sells=3)
        out, _ = self.turn(work, market, later)
        self.assertEqual([(x['why'], x['ob']) for x in out['rejected']], [(['FEW_PEOPLE', 'NO_BUYS_LAST_60_MIN', 'LOW_ACTIVITY_6H'], later)])      # not discarded for the days it was watched
        out, _ = self.turn(work, market, later + top10.OBS_S + 60)
        self.assertEqual((out['rejected'], work['tokens'][tok(2)]['why']), ([], ['NO_VOLUME_48H']))

    def test_one_refused_before_is_read_again_and_not_left_aside(self):
        work = {'tokens': {tok(2): self.w(2, 13, st='REJECTED', why=['PRICE_COLLAPSE'], sc=NOW - 2 * 3600)}, 'events': []}
        market = {tok(2): self.row(2)}
        top10.mark_on(market, work)
        self.assertEqual([x[:2] for x in top10.plan([{'token': tok(2), 'symbol': 'T2', 'gateReasons': []}], work, market, {}, self.P, NOW)[0]], [('scan', tok(2))])

    def test_phase2_says_it(self):
        work = {'tokens': {tok(1): self.w(1, held=12, cm={'at': NOW - 60, 'o': 1})}, 'events': []}
        out, _ = self.turn(work, {tok(1): self.row(1)})
        self.assertEqual([(x['st'], x['why']) for x in out['phase2']], [('obs', ['SUPPLY_WATCH'])])


class Unread(unittest.TestCase):
    def run_scan(self, why):
        def gate(rows, *a, **k):
            rows[0]['gateReasons'] = why
        w = {'st': 'CLEAN', 'g': {'old': 1}}
        with mock.patch.object(top10.token_radar, 'candles', return_value=[]), \
                mock.patch.object(top10.token_gate, 'gate', gate), \
                mock.patch.object(top10.token_gate, 'save_cache'), \
                mock.patch.object(top10.token_gate, 'load_cache', return_value={'tokens': {}}):
            out = top10.scan_token(tok(0), {'symbol': 'A', 'pool': 'p'}, {'tokens': {tok(0): w}}, POLICY, NOW, 1, {'tokens': {}})
        return out, w

    def test_source_without_answer_is_not_a_rejection(self):
        (st, _), w = self.run_scan(['TRADES_UNAVAILABLE'])
        self.assertEqual(st, 'ERROR')
        self.assertEqual(w['g'], {'old': 1})

    def test_price_history_that_did_not_load(self):
        self.assertEqual(self.run_scan([])[0], ('ERROR', ['DRAWDOWN_UNREAD']))

    def test_other_reason_still_rejects(self):
        self.assertEqual(self.run_scan(['DEV_SOLD', 'TRADES_UNAVAILABLE'])[0][0], 'REJECTED')


class CaseFiles(unittest.TestCase):
    def setUp(self):
        self.rows = [{'token': tok(i), 'symbol': f'T{i}', 'gateReasons': []} for i in range(3)]

    def left(self, **kw):
        w = {'was': 1, 'st': 'REJECTED', 'why': ['VOLUME_24H_LOW'], 'rj': NOW - 9 * 3600, 'sc': NOW - 7 * 3600, 'e': {'mint': {'signer': tok(500)}}}
        w.update(kw)
        return w

    def follows(self, w):
        todo, _ = top10.plan(self.rows, {'tokens': {tok(99): w}}, {}, {}, POLICY, NOW)
        return [k for k, t, s in todo if t == tok(99)]

    def test_follow_up_every_6h_a_few_times(self):
        self.assertEqual(self.follows(self.left()), ['follow'])
        self.assertEqual(self.follows(self.left(why=['DEV_SHARED_DEPLOYER'])), ['follow'])       # out for good: still followed
        self.assertEqual(self.follows(self.left(sc=NOW - 3600)), [])
        self.assertEqual(self.follows(self.left(fa=NOW - 5 * 3600, fn=1)), [])
        self.assertEqual(self.follows(self.left(fa=NOW - 6 * 3600, fn=3)), ['follow'])
        self.assertEqual(self.follows(self.left(fn=top10.FOLLOW_N)), [])
        self.assertEqual(self.follows(self.left(was=0)), [])                                     # never on the site
        self.assertEqual(self.follows(self.left(fe=1, ft=NOW - 60)), [])                         # failed a moment ago

    def test_follow_up_comes_last(self):
        rows = [{'token': tok(i), 'symbol': f'T{i}', 'gateReasons': []} for i in range(30)]
        todo, _ = top10.plan(rows, {'tokens': {tok(99): self.left()}}, {tok(i): good(i) for i in range(30)}, {}, POLICY, NOW)
        self.assertEqual(todo[-1][0], 'follow')

    def test_files_and_links(self):
        side, svc = tok(700), tok(701)
        m = lambda t, dev, side_=(), fund=(), **kw: {'token': t, 'sym': 'M', 'dev': dev, 'builtAt': 5, 'side': [{'a': a, 'via': 'eth'} for a in side_],
                                                'events': [{'k': 'eth_in', 'a': a} for a in fund], 'nodes': {svc: {'k': 'service'}, **kw}}
        work = {'tokens': {
            tok(1): self.left(why=['DEV_SIDE_WALLET_SOLD'], sym='AAA', map=m(tok(1), tok(600), [side], [svc])),
            tok(2): {'st': 'CLEAN', 'was': 1, 'sym': 'BBB', 'map': m(tok(2), side, [], [svc])},
            tok(3): self.left(sym='CCC', map=m(tok(3), tok(601))),                               # weak market: no file
            tok(4): self.left(was=0, why=['DEV_SOLD'], map=m(tok(4), tok(600)))}}                # never on the site: no file
        files = top10.case_files(work, NOW)
        self.assertEqual([(c['token'], c['k']) for c in files], [(tok(1), 'side')])
        links = {l['a']: [(o['token'], o['r']) for o in l['with']] for l in files[0]['links']}
        self.assertEqual(links, {side: [(tok(2), 'dev')], tok(600): [(tok(4), 'dev')]})          # a service is never a link


class FoundAndFirst(unittest.TestCase):
    """Owner, 28/12/2026: every token says when the site found it and at what value, also below the top 10; and one place can be given by hand."""

    def pick(self, **k):
        """tok(4) picked by hand an hour ago at US$ 1; what the robot thinks of it after one look at the market"""
        rows, market, work = [{'token': tok(i), 'gateReasons': []} for i in range(1, 5)], {tok(i): good(i) for i in range(1, 5)}, k.pop('work', None) or {'tokens': {}}
        at, now = k.pop('at', NOW - 3600), k.pop('now', NOW)
        market[tok(4)] = good(4, **{'priceUsd': 1.0, **k})
        with mock.patch.object(top10.token_gate, 'FIRST', {tok(4): {'at': at, 'px': 1.0}}):
            top10.pins(work, market, now)
            return work, top10.plan(rows, work, market, {}, POLICY, now)[1]

    def test_the_first_place_is_given_by_hand_but_the_filter_still_rules(self):
        work, order = self.pick()
        self.assertEqual((work['pin'], order[0]), ([tok(4)], tok(4)))
        self.assertNotIn(tok(4), self.pick(liquidity=100)[1])                             # no money in the pool: it leaves like any other
        with mock.patch.object(top10.token_gate, 'FIRST', {tok(4): {'at': NOW, 'px': 1}}):
            self.assertNotIn(tok(4), top10.plan([{'token': tok(4), 'gateReasons': []}], {'tokens': {}, 'pin': [tok(4)]}, {tok(4): good(4)}, {tok(4): {}}, POLICY, NOW)[1])      # nor after a veto

    def test_the_pick_has_a_deadline_and_no_protection(self):
        """Owner, 30/12/2026: "você fixa durante um curto período de tempo… se der merda, você tira"."""
        day = top10.token_gate.PIN_S
        quiet = {'txns': {'h1': {'buys': 0, 'sells': 1}, 'h6': {'buys': 0, 'sells': 3}, 'h24': {'buys': 40, 'sells': 40}}}
        for why, k in (('TIME', {'at': NOW - day}), ('NO_BUYS', quiet), ('FELL', {'priceUsd': 0.6}), ('ALERT', {'work': {'tokens': {tok(4): {'hd': {'lv': 'alert'}}}}})):
            work, order = self.pick(**k)
            self.assertEqual((work['pin'], work['pinOff'][tok(4)][1]), ([], why))
            self.assertNotEqual(order[:1], [tok(4)], why)
        self.assertEqual(self.pick(priceUsd=0.8)[0]['pin'], [tok(4)], 'a small fall is not a reason')
        work = self.pick(**quiet)[0]
        self.assertEqual(self.pick(work=work)[0]['pin'], [], 'released once: it does not come back when somebody buys')
        self.assertEqual(self.pick(work=work, at=NOW - 60)[0]['pin'], [tok(4)], 'picked again by the owner: a new pick')

    def test_a_pick_with_little_trading_goes_after_the_others(self):
        m = good(4, volume={'h1': 1, 'h6': 5, 'h24': 40})
        m['on'] = 1
        self.assertTrue(top10.thin(tok(4), {'tokens': {}, 'pin': [tok(4)]}, {tok(4): m}))

    def test_what_is_moving_now_comes_first(self):
        """Owner, 30/12/2026: a token stayed in the first place for days with nobody buying it."""
        rows, market = [{'token': tok(i), 'gateReasons': []} for i in range(1, 4)], {tok(i): good(i) for i in range(1, 4)}
        market[tok(1)]['txns']['h6'] = {'buys': 0, 'sells': 4}
        self.assertEqual(top10.plan(rows, {'tokens': {}}, market, {}, POLICY, NOW)[1], [tok(2), tok(3), tok(1)])

    def test_a_token_that_left_in_a_renewal_comes_back_only_as_a_new_one(self):
        G = top10.token_gate
        slow = good(3, volume={'h1': 0, 'h6': 50, 'h24': 400}, txns={'h1': {'buys': 0, 'sells': 0}, 'h6': {'buys': 1, 'sells': 0}, 'h24': {'buys': 6, 'sells': 5}})
        slow['on'] = 1
        self.assertEqual(G.market_reasons(slow, POLICY), [], 'on the site, and somebody bought it today: it stays')
        with mock.patch.object(G, 'LEFT', {tok(3): 'too little trading'}):
            self.assertIn('VOLUME_24H_LOW', G.market_reasons(slow, POLICY))
            busy = good(3)
            busy['on'] = 1
            self.assertEqual(G.market_reasons(busy, POLICY), [], 'it trades again: it passes like any other')

    def test_nobody_is_held_there_today(self):
        for t, p in top10.token_gate.FIRST.items():
            self.assertTrue(isinstance(p.get('at'), (int, float)) and p.get('px'), 'a pick needs its hour and its price')

    def test_found_before_the_robot_kept_the_price(self):
        q = '0x480400115cd265dea4f2e692537dcc3dc6378c27'
        at, px = top10.FOUND[q][:2]
        w = {'st': 'CLEAN'}
        top10.mark_found(q, w)
        self.assertEqual((w['in'], w['ip']), (at, px))
        self.assertGreaterEqual(w['mp'], px)
        kept = {'in': at, 'ip': 9.0, 'mp': 9.5, 'ma': at + 5}                             # what the robot saw itself is never written over
        top10.mark_found(q, kept)
        self.assertEqual(kept['ip'], 9.0)
        other = {'in': at + 999}                                                        # another moment: not the one of the file
        top10.mark_found(q, other)
        self.assertNotIn('ip', other)
        top10.mark_found(tok(1), other)
        self.assertNotIn('ip', other)

    def test_the_file_of_the_found_tokens_is_sound(self):
        for t, f in top10.FOUND.items():
            self.assertRegex(t, r'^0x[0-9a-f]{40}$')
            self.assertTrue(f[0] > 1797800000 and f[1] > 0 and (len(f) == 2 or f[2] >= f[1] and f[3] >= f[0]), t)


if __name__ == '__main__':
    unittest.main()
