"""notify.py: the Telegram message when a token enters the site.  python3 -m unittest scripts/radar/test_notify.py"""
import contextlib
import io
import json
import os
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))
import notify  # noqa: E402

NOW = 1_798_600_000
SECRET = '123456:never-in-a-log'


def tok(n, found, **k):
    return {'token': f'0x{n:040x}', 'sym': f'$T{n}', 'mk': 1, 'in': found, 'fdv': 23506.0, 'liq': 18000.4, 'vol24': 1_250_000, 'url': 'https://dexscreener.com/ink/0xabc', **k}


def page(at, xs, out=()):
    return {'at': at, 'list': list(xs), 'rejected': [{'token': x['token']} for x in out]}


class Entered(unittest.TestCase):
    def names(self, old, new):
        return [x['sym'] for x in notify.entered(old, new)]

    def test_only_the_first_time(self):
        a, b, gone = tok(1, NOW - 90000), tok(2, NOW), tok(3, NOW - 90000)
        self.assertEqual(self.names(page(NOW - 300, [a], [gone]), page(NOW + 5, [a, b, gone])), ['$T2'])

    def test_written_twice_in_the_same_turn_is_one_message(self):
        a, b = tok(1, NOW - 90000), tok(2, NOW)
        self.assertEqual(self.names(page(NOW + 5, [a, b]), page(NOW + 90, [a, b])), [])

    def test_it_waited_for_the_rest_of_its_reading(self):
        a, b = tok(1, NOW - 90000), tok(2, NOW - 900)
        self.assertEqual(self.names(page(NOW - 300, [a]), page(NOW, [a, b])), ['$T2'])

    def test_left_and_back_within_the_hour(self):
        a, b = tok(1, NOW - 90000), tok(2, NOW - 3000)
        self.assertEqual(self.names(page(NOW - 300, [a], [b]), page(NOW, [a, b])), [])

    def test_no_list_before_never_sends_the_whole_list(self):
        b = tok(2, NOW)
        for old in (None, {}, page(NOW - 300, [])):
            self.assertEqual(self.names(old, page(NOW, [b])), [])

    def test_out_of_the_filter_now(self):
        a, b = tok(1, NOW - 90000), tok(2, NOW, mk=0)
        self.assertEqual(self.names(page(NOW - 300, [a]), page(NOW, [a, b])), [])


class Words(unittest.TestCase):
    def test_money(self):
        self.assertEqual([notify.usd(v) for v in (23506.0, 310305.0, 1_250_000, 999_700, 820, 5000, 0, None)],
                         ['US$ 23,5 mil', 'US$ 310 mil', 'US$ 1,2 mi', 'US$ 1 mi', 'US$ 820', 'US$ 5 mil', None, None])

    def test_the_name_of_a_token_never_breaks_the_message(self):
        text, buttons = notify.message(tok(7, NOW, sym='$<b>&', hd={'lv': 2}, fdv=None), 'Ink')
        self.assertIn('$&lt;b&gt;&amp;', text)
        self.assertNotIn('Valor agora', text)
        self.assertIn('⚠️', text)
        self.assertIn('Não é sinal de compra', text)
        self.assertEqual(buttons[0]['url'], 'https://nexorapons.app/t/0x' + '0' * 39 + '7')


class Send(unittest.TestCase):
    def run_with(self, answers):
        got = []

        class Fake(BaseHTTPRequestHandler):
            def do_POST(self):
                got.append((self.path, json.loads(self.rfile.read(int(self.headers['content-length'])))))
                code, body = answers[min(len(got), len(answers)) - 1]
                self.send_response(code)
                self.end_headers()
                self.wfile.write(json.dumps(body).encode())

            def log_message(self, *a):
                pass
        srv = HTTPServer(('127.0.0.1', 0), Fake)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        out = io.StringIO()
        try:
            with mock.patch.dict(os.environ, {'TELEGRAM_API': f'http://127.0.0.1:{srv.server_port}', 'TELEGRAM_TOKEN': SECRET + '\n', 'TELEGRAM_CHAT': ' 42 '}), \
                    mock.patch.object(notify.time, 'sleep'), contextlib.redirect_stdout(out):
                ok = notify.send(*notify.message(tok(1, NOW), 'Ink'))
        finally:
            srv.shutdown()
            srv.server_close()
        self.assertNotIn(SECRET, out.getvalue())
        return ok, got

    def test_sent(self):
        ok, got = self.run_with([(200, {'ok': True})])
        self.assertTrue(ok)
        self.assertEqual((got[0][0], got[0][1]['chat_id'], len(got)), (f'/bot{SECRET}/sendMessage', '42', 1))      # what was pasted with a space or a new line still works

    def test_too_many_requests_waits_and_goes(self):
        ok, got = self.run_with([(429, {'parameters': {'retry_after': 3}}), (200, {})])
        self.assertEqual((ok, len(got)), (True, 2))

    def test_wrong_secret_is_not_tried_again(self):
        ok, got = self.run_with([(401, {'description': 'Unauthorized'})])
        self.assertEqual((ok, len(got)), (False, 1))

    def test_no_answer_never_shows_the_address(self):
        out = io.StringIO()
        with mock.patch.dict(os.environ, {'TELEGRAM_API': 'http://127.0.0.1:1', 'TELEGRAM_TOKEN': SECRET + ' x', 'TELEGRAM_CHAT': '42'}), mock.patch.object(notify.time, 'sleep'), contextlib.redirect_stdout(out):
            self.assertFalse(notify.send('x'))
        self.assertNotIn(SECRET, out.getvalue())


if __name__ == '__main__':
    unittest.main()
