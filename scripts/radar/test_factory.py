"""Os lançamentos da Bankr e os tokens cuja fábrica fica como dona (factory.py), com as respostas de verdade do $FYP (30/12/2026).
Rodar: python3 -m unittest scripts/radar/test_factory.py"""
import base64
import hashlib
import json
import sys
import tempfile
import unittest
import zlib
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))
import factory as F  # noqa: E402
import top10  # noqa: E402

X = json.loads((Path(__file__).resolve().parents[2] / 'risk-intelligence/factory-fyp.json').read_text())
FYP = X['token']


class Sealed(unittest.TestCase):
    def judge(self, asset=None, mint=None, move=None):
        return F.judge(F.AIRLOCK['base'], asset or X['asset'], mint or X['mint'], move or X['move'])

    def test_the_same_verdicts_as_the_server(self):
        word = lambda i, v: {'ok': X['asset']['ok'][:2 + 64 * i] + v.rjust(64, '0') + X['asset']['ok'][66 + 64 * i:]}      # noqa: E731
        self.assertEqual(self.judge(), '')
        self.assertEqual(self.judge(mint={'no': '0x'}), '')
        self.assertEqual(self.judge(mint={'no': '0x12345678'}), 'mint')
        self.assertEqual(self.judge(mint={'ok': '0x'}), 'mint')
        self.assertEqual(self.judge(move={'ok': '0x'}), 'pool')
        self.assertEqual(self.judge(move={'no': F.WRONG_STATUS + '1'.rjust(64, '0') * 2}), 'pool')
        self.assertEqual(self.judge(move={'no': F.NO_HEIR}), '')
        self.assertEqual(self.judge(asset=word(2, 'd0' * 20)), 'governance')
        self.assertEqual(self.judge(asset={'ok': '0x' + '0' * 640}), 'not of the factory')
        self.assertEqual(F.judge('', None, X['mint'], X['move']), 'unread')

    def test_only_the_two_false_alarms_go(self):
        gp = {'owner_address': F.AIRLOCK['base']}
        with mock.patch.object(F, 'sealed', return_value=True) as s:
            self.assertEqual(F.reasons('base', FYP, ['MINTABLE_BY_OWNER', 'HONEYPOT', 'TRANSFER_PAUSABLE'], gp), ['HONEYPOT'])
            self.assertEqual(F.reasons('base', FYP, ['HONEYPOT'], gp), ['HONEYPOT'])
            self.assertEqual(s.call_count, 1)
            self.assertEqual(F.reasons('base', FYP, ['MINTABLE_BY_OWNER'], {'owner_address': '0x' + '1' * 40}), ['MINTABLE_BY_OWNER'])
        with mock.patch.object(F, 'sealed', return_value=False):
            self.assertEqual(F.reasons('base', FYP, ['MINTABLE_BY_OWNER'], gp), ['MINTABLE_BY_OWNER'])


class Robots(unittest.TestCase):
    def test_which_tokens_go_to_the_analysis_of_the_queue(self):
        self.assertTrue(F.ours(FYP, {}, ['DEV_UNKNOWN']))
        self.assertTrue(F.ours(FYP, {}, ['DEV_SHARED_DEPLOYER']))
        self.assertFalse(F.ours(FYP, {}, ['DEV_SOLD']))
        self.assertFalse(F.ours('0x' + '1' * 40, {}, ['DEV_UNKNOWN']))
        self.assertTrue(F.ours('0x' + '1' * 40, {'fac': 1}))

    def test_a_reading_that_did_not_finish_never_passes(self):
        got = {'entry': {'fac': 1, 'mint': {'signer': '0xa'}, 'scan': {'cluster': {'0xa': 0}}, 'deep': {'status': 'ERROR'}}, 'gate': {}, 'row': {}, 'why': ['DEEP_INCOMPLETE']}
        row = F.put({'token': FYP}, got, top10.token_gate.excused)
        self.assertEqual(row['gateReasons'], ['DEEP_INCOMPLETE'])

    def test_refused_by_the_false_alarm_is_read_again_once(self):
        w = lambda *why, **k: {'st': 'REJECTED', 'why': list(why), 'sym': 'X', **k}      # noqa: E731
        other = '0x' + '1' * 37 + 'e18'
        self.assertTrue(top10.false_alarm(other, w('TRANSFER_PAUSABLE')))
        self.assertTrue(top10.false_alarm(FYP, w('TRANSFER_PAUSABLE', 'DEV_SHARED_DEPLOYER')))
        self.assertFalse(top10.false_alarm(other, w('TRANSFER_PAUSABLE', 'DEV_SHARED_DEPLOYER')))      # nobody says who asked for that one
        self.assertFalse(top10.false_alarm(other, w('TRANSFER_PAUSABLE', 'DEV_SOLD')))
        self.assertFalse(top10.false_alarm(other, w('TRANSFER_PAUSABLE', fz=1)))
        self.assertFalse(top10.false_alarm(other, w('VOLUME_24H_LOW')))
        work = {'tokens': {other: w('TRANSFER_PAUSABLE', case=1), FYP: w('MINTABLE_BY_OWNER')}}
        with mock.patch.object(F, 'sealed', side_effect=lambda c, t: t == other), mock.patch.object(top10.token_gate, 'market_reasons', return_value=[]):
            top10.alarm_again(work, {other: {}, FYP: {}}, {})
            top10.alarm_again(work, {other: {}, FYP: {}}, {})
        self.assertEqual((work['tokens'][other]['st'], work['tokens'][other]['why'], work['tokens'][other]['sc']), ('ERROR', [], 0))
        self.assertNotIn('case', work['tokens'][other])
        self.assertEqual((work['tokens'][FYP]['st'], work['tokens'][FYP]['why'], work['tokens'][FYP]['fz']), ('REJECTED', ['MINTABLE_BY_OWNER'], 1))


def old_rows_test():
    """base_tokens.py gives its numbers to the shared engines when it is imported, so it runs alone, in another process (as test_base.py)."""
    import base_tokens as bt
    T = bt.rpc.TRANSFER
    name = hashlib.sha1(json.dumps(['base', {'address': FYP, 'topics': [T]}], separators=(',', ':')).encode()).hexdigest()[:24]
    row = lambda b, v='0x1': [b, 1, '0x' + f'{b:064x}', FYP, [T, '0x' + '0' * 64, '0x' + '1' * 64], v]      # noqa: E731
    pack = lambda rows: (lambda c: base64.b64encode(c.compress(json.dumps(rows).encode()) + c.flush()).decode())(zlib.compressobj(wbits=-15))      # noqa: E731
    with tempfile.TemporaryDirectory() as d:
        bt.OLD_DIR = Path(d)
        bt._CLOCK.update(head=10_000_000, ts=0, oldest=1_400_000)
        assert bt.old_rows(1_000_005, FYP, [T]) is None
        for a, rows in ((1_000_000, [row(1_000_001), row(1_000_009), row(1_100_000, '0x0')]), (1_250_000, [row(1_300_000)])):
            (Path(d) / f'old_{name}_{a}').write_text(pack(rows))
        upto, rows = bt.old_rows(1_000_005, FYP, [T])
        assert (upto, [int(x['blockNumber'], 16) for x in rows]) == (1_500_000, [1_000_009, 1_300_000])
        assert bt.old_rows(1_000_005, FYP, [T, '0x1']) is None
        with mock.patch.object(bt, '_logs', return_value=[{'blockNumber': hex(1_600_000), 'topics': [T], 'data': '0x1'}]) as more:
            assert len(bt.base_logs('base', 1_000_005, 2_000_000, [T], address=FYP)) == 3
            assert more.call_args[0][1] == 1_500_000
        for broken in (lambda: (Path(d) / f'old_{name}_1000000').unlink(), lambda: bt._CLOCK.update(oldest=1_600_000)):
            broken()
            try:
                bt.old_rows(1_000_005, FYP, [T])
            except bt.Incomplete:
                (Path(d) / f'old_{name}_1000000').write_text(pack([]))
            else:
                raise AssertionError('half of the transfers was taken for all of them')


class OldRows(unittest.TestCase):
    def test_what_the_server_left_on_disk_is_read_whole_or_not_at_all(self):
        import subprocess
        r = subprocess.run([sys.executable, __file__, 'old'], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])


if __name__ == '__main__':
    old_rows_test() if sys.argv[1:] == ['old'] else unittest.main()
