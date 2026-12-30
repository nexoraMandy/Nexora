"""A Telegram message to the owner at the moment a token enters the site (30/12/2026: "uma notificação sempre que um token entra no site no
mesmo instante").

commit_state.sh calls this right after a list was recorded on the state branch, which is when the page starts to show it: the list of now
(HEAD) is compared with the one before (HEAD~1). Only the FIRST time a token enters: on 28 to 30/12/2026, in 42 h, 33 tokens entered for the
first time and 62 times one that had left came back ($SIPHON 12 times); a phone that rings for those is a phone on silent.

    python3 scripts/radar/notify.py STATE_WORKTREE      (nothing happens without the two secrets)
    python3 scripts/radar/notify.py --hello             (one test message: the avisos-teste workflow)

TELEGRAM_TOKEN (the bot, from @BotFather) and TELEGRAM_CHAT (who receives) are secrets of the repository on GitHub. This repository is public
and so are its logs: the token is part of the address of every call, so no address and no raw error is ever printed."""
import html
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

LISTS = {'top10': 'Robinhood', 'base': 'Base', 'ink': 'Ink'}
SITE = 'https://nexorapons.app'
MANY = 6                # more than this in one go (a list made again) = one message with all the names
LATE_S = 7200           # found up to 2 h ago and never shown: it was waiting for the rest of its reading (hands.suspect)


def shown(page):
    return {x['token']: x for x in (page or {}).get('list') or [] if x.get('mk')}


def entered(old, new):
    """The tokens of `new` that are on the site for the first time. `in` is when the robot first put the token on the list, and it is kept
    when the token leaves and comes back. Without a list before there is nothing to compare with: silence, never the whole list."""
    before = shown(old)
    if not before:
        return []
    out = {x['token'] for x in old.get('rejected') or []}
    fresh = lambda t, x: x['in'] >= old['at'] - 1 or (t not in out and new['at'] - x['in'] < LATE_S)      # noqa: E731
    return [x for t, x in shown(new).items() if t not in before and isinstance(x.get('in'), (int, float)) and fresh(t, x)]


def usd(v):
    if not isinstance(v, (int, float)) or not v > 0:
        return None
    n, unit = (v / 1e6, ' mi') if v >= 999_500 else (v / 1e3, ' mil') if v >= 1000 else (v, '')
    return 'US$ ' + (f'{n:.1f}' if n < 100 and unit else f'{n:.0f}').replace('.0', '').replace('.', ',') + unit


def message(x, net):
    rows = [f"🟢 <b>{html.escape(x['sym'])}</b> entrou no site", '', f'Rede: {net}']
    rows += [f'{name}: <b>{v}</b>' for name, v in (('Valor agora', usd(x.get('mcap') or x.get('fdv'))), ('Liquidez', usd(x.get('liq'))), ('Volume 24 h', usd(x.get('vol24')))) if v]
    if x.get('hd'):
        rows.append('⚠️ Tem um alerta sobre quem segura o token: veja na ficha')
    rows += ['', f"<code>{x['token']}</code>", '', '<i>Passou no filtro da NEXORA. Não é sinal de compra.</i>']
    buttons = [{'text': 'Ver na NEXORA', 'url': f"{SITE}/t/{x['token']}"}]
    if x.get('url'):
        buttons.append({'text': 'DEX Screener', 'url': x['url']})
    return '\n'.join(rows), buttons


def together(xs, net):
    names = '\n'.join(f"• <b>{html.escape(x['sym'])}</b>" + (f" · {usd(x.get('mcap') or x.get('fdv'))}" if usd(x.get('mcap') or x.get('fdv')) else '') for x in xs[:40])
    return f'🟢 <b>{len(xs)} tokens</b> entraram no site de uma vez\nRede: {net}\n\n{names}\n\n<i>Passaram no filtro da NEXORA. Não é sinal de compra.</i>', [{'text': 'Ver na NEXORA', 'url': SITE}]


def send(text, buttons=()):
    """True when Telegram took it. What went wrong is told without the address."""
    api, token = os.environ.get('TELEGRAM_API') or 'https://api.telegram.org', os.environ['TELEGRAM_TOKEN'].strip()
    body = {'chat_id': os.environ['TELEGRAM_CHAT'].strip(), 'text': text, 'parse_mode': 'HTML', 'link_preview_options': {'is_disabled': True}}
    if buttons:
        body['reply_markup'] = {'inline_keyboard': [list(buttons)]}
    for i in range(4):
        wait = 2 * (i + 1)
        try:
            req = urllib.request.Request(f'{api}/bot{token}/sendMessage', data=json.dumps(body).encode(), headers={'content-type': 'application/json'})
            with urllib.request.urlopen(req, timeout=10):
                return True
        except urllib.error.HTTPError as e:
            try:
                said = json.loads(e.read())
            except ValueError:
                said = {}
            print(f"telegram: {e.code} {str(said.get('description'))[:120]}")
            if e.code == 429:
                wait = min(15, (said.get('parameters') or {}).get('retry_after') or wait)
            elif e.code < 500:
                return False                               # a wrong secret does not get better by trying again
        except Exception as e:  # noqa: BLE001   (http.client's InvalidURL would print the token with the address)
            print('telegram: no answer,', type(e).__name__)
        time.sleep(wait)
    return False


def at(state, ref, name):
    r = subprocess.run(['git', '-C', state, 'show', f'{ref}:radar/{name}.json'], capture_output=True, text=True)
    try:
        return json.loads(r.stdout) if r.returncode == 0 else None
    except ValueError:
        return None


def main(state):
    changed = subprocess.run(['git', '-C', state, 'diff', '--name-only', 'HEAD~1', 'HEAD', '--', 'radar'], capture_output=True, text=True).stdout.split()
    for name, net in LISTS.items():
        if f'radar/{name}.json' not in changed:
            continue
        old, new = at(state, 'HEAD~1', name), at(state, 'HEAD', name)
        xs = entered(old, new) if old and new else []
        for text, buttons in ([together(xs, net)] if len(xs) > MANY else [message(x, net) for x in xs]):
            print('notify:', name, 'sent' if send(text, buttons) else 'NOT sent')


if __name__ == '__main__':
    missing = [k for k in ('TELEGRAM_TOKEN', 'TELEGRAM_CHAT') if not (os.environ.get(k) or '').strip()]
    if sys.argv[1:] == ['--hello']:
        if missing:
            sys.exit('::error::Falta criar no GitHub: ' + ' e '.join(missing))
        sys.exit(0 if send('✅ <b>Avisos ligados.</b>\n\nQuando um token entrar no site pela primeira vez, ele chega aqui.', [{'text': 'Abrir a NEXORA', 'url': SITE}]) else
                 '::error::O Telegram recusou. Confira os dois segredos, e se você já apertou COMEÇAR no seu bot.')
    if not missing:
        main(sys.argv[1])
