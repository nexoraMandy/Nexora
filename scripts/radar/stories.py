"""The story of each token of the bubble map, always up to date (29/12/2026, the owner: "Todos os tokens do mapa de bolhas devem ter as outras coisas agora: dev, tese,
red flag se tiver, quem tá shilando", and right after: "Mas isso deve sempre ser atualizado").

Four things for every token on the three lists, the refused ones included, with nobody writing by hand:

  site   what the project says on its own website: the kind of project, and what it admits against itself (no audit, test network, simulated, not live, a tax…), each one
         with the sentence it was read from and the page. Read when the token arrives and every SITE_S.
  dev    what the wallet that launched it did on the chain, in numbers: taken from the map of the dev (radar/dv*/), which the other robots keep up to date.
  calls  who recommended it with the wallet signed (Hookit, Ink) and whether that wallet sold afterwards, read on the chain. Every CALLS_S.
  pay    what somebody paid to have it shown on DEX Screener. Every CALLS_S.

What people wrote is never copied (part of it is insults): only who, when, how much the token was worth and what the wallet did. X, Farcaster and FOMO ask robots not to read them, so
they are not read: the page has a button that opens the search of X. The texts written by us (data/nexora_theses.json) stay on top; this fills in the rest.

  python3 scripts/radar/stories.py STATE OUT       one turn: STATE = radar/ of the state branch, OUT gets stories.json and stories_work.json
  python3 scripts/radar/stories.py --seed STATE [CHAIN]    reads everything now (~1 min), or the tokens of one network, and writes api/_stories_seed.json, what the site answers before the robot has written
"""
import concurrent.futures as cf
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import urllib.robotparser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import project_check as pc  # noqa: E402
import rpc  # noqa: E402
import token_radar  # noqa: E402
import wallets_v3  # noqa: E402

SITE_S, CALLS_S, AGAIN_S = 6 * 3600, 1800, 1800
TURN_SITES, TURN_CALLS = 12, 40                      # tokens read in one turn (a new one always comes first)
KEEP_S = 3 * 86400                                   # a token that left the lists keeps its story this long
PAGES = 5                                            # pages of a website besides the first one
LISTS = {'top10': ('robinhood', 'dv'), 'base': ('base', 'dvb'), 'ink': ('ink', 'dvi'), 'sol': ('solana', 'dvs')}
DIRS = dict(LISTS.values())
MAP = Path(__file__).resolve().parents[2] / 'data' / 'nexora_map_tokens.json'      # written by the build
SEED = Path(__file__).resolve().parents[2] / 'api' / '_stories_seed.json'

ADDR = re.compile(r'0x[0-9a-f]{40}|[1-9A-HJ-NP-Za-km-z]{32,44}')                   # of the EVM networks, in small letters, or of Solana, where a capital letter is another address


def canon(a):
    """an address in the one way it is written here"""
    a = str(a or '')
    return a.lower() if a[:2].lower() == '0x' else a


# ------------------------------------------------------------------ the kind of project, by the words of its site. The texts of each kind are in token_thesis.js (NXTHK)
KINDS = {
    'gpu': r'\bGPUs?\b|\bH100\b|compute (?:market|cloud|provider)|\brent (?:a |real )?(?:GPU|machine)',
    'stocks': r'stock tokens?|tokeni[sz]ed stocks?|on-?chain stocks|\bNVDA\b|\bTSLA\b|equit(?:y|ies)\b',
    'privacy': r'\bprivacy\b|\bprivate(?:ly)?\b|stealth address|shielded|zero[- ]knowledge|encrypted|untraceable',
    'launchpad': r'launchpad|launch (?:a |your )(?:token|coin)|create (?:a |your )(?:token|coin)|bonding curve|launch and trade (?:tokens|coins)',
    'game': r'\bgames?\b|\bplay(?:ers?|ing)?\b|leaderboard|\bquests?\b|\bXP\b',
    'nft': r'\bNFTs?\b|\bcollection\b|\bmint(?:ed|ing)? (?:a|an|one|your)\b|pixel art|(?:generative|digital|on-?chain) art',
    'lend': r'\blend(?:ing|ers?)?\b|\bborrow(?:ing|ers?)?\b|\bvaults?\b|\byield\b|\bAPY\b|liquidity (?:provider|pool)',
    'trade': r'\bperps?\b|\bswap(?:s|ping)?\b|\btrad(?:e|ing) (?:terminal|desk|stocks|crypto)|\bDEX\b|\borderbook\b|\bquotes?\b',
    'wallet': r'\bneobank\b|\bdebit card\b|virtual card|crypto wallet|recovery phrase|pay with your phone',
    'security': r'\bscams?\b|phishing|honeypot|\bdrain(?:er|ed)?\b|\brug(?:s|ged| ?pull)?\b|token check|\bsecurity (?:scan|check|infrastructure)',
    'agents': r'\bAI agents?\b|\bagents?\b|\bMCP\b|x402|autonomous',
    'ai': r'\bAI models?\b|\bLLMs?\b|inference|\bmodels\b|neural|superintelligence|machine learning|artificial intelligence',
    'data': r'\bAPI\b|\bdata feeds?\b|\boracles?\b|\banalytics\b|\bdashboards?\b|\balerts?\b',
    'meme': r'\bmemes?\b|\bmemecoins?\b|mascot|\blore\b|to the moon|\bfrog\b|\bdoge?\b|\bpepe\b|\bcat\b|community[- ](?:owned|driven|powered)',
}
WEIGHT = {'agents': .75, 'ai': .75, 'data': .5, 'trade': .7, 'privacy': .8, 'nft': .9, 'game': .8, 'meme': 1.3, 'lend': .8, 'gpu': 1.2, 'stocks': .8}
KINDS = {k: re.compile(v, re.I) for k, v in KINDS.items()}
# pages of a launchpad: what they say is about the launchpad, never about the token
PADS = re.compile(r'(?i)(?:^|\.)(?:mosh\.trade|basemint\.trade|hookit\.fun|ponsfamily\.com|pump\.fun|bankr\.bot|clanker\.world|crimepad\.wtf|sentry\.trading|long\.xyz|orbio\.so|zora\.co|virtuals\.io)$')

# ------------------------------------------------------------------ what a project admits: {code: the sentence it takes}. The titles are in token_thesis.js (NXTHF)
FLAGS = {
    'AUDIT': re.compile(r"(?i)\b(?:not|never|n[’']t)(?: yet| been| an| independently| externally| fully)* audited\b|\bunaudited\b|\bno (?:independent |outside |external |third[- ]party |formal )?(?:security )?audits?\b(?! needed| required)"
                        r"|\bnot (?:yet )?had an? (?:independent |outside |external )?(?:security )?audit\b|\baudit (?:is |was )?(?:planned|pending|not started)\b|\baudit has not started\b"),
    'TESTNET': re.compile(r'(?i)\b(?:runs|running|works|available|is|are|lives) (?:only )?on (?:the )?(?:[\w-]+ ){0,3}testnets?\b|\btestnet only\b'),
    'PAPER': re.compile(r'(?i)\bpaper[- ](?:treasury|money|only)\b|\bpaper[- ]trading only\b|\bsimulated (?:trad\w+|fills?|money|portfolio|markets?|treasury)\b|\bwithout moving money\b'),
    'NOTLIVE': re.compile(r"(?i)\b(?:is|are)(?:n[’']t| not) (?:yet )?live(?: yet)?(?=\s*(?:[.,;:!)]|$)| on\b| here\b)|\bnot (?:yet )?live yet\b|\bnot released yet\b|\bremain disabled\b|\bnot enabled yet\b"),
    'ONEHAND': re.compile(r'(?i)\bsingle[- ](?:operator|relay(?:er)?|signer)\b|\brun by (?:one|a single) (?:person|operator|server)\b|\b(?:solo|one[- ]person) (?:dev|developer|founder|builder|team|project)\b'),
    'NORIGHT': re.compile(r"(?i)\bcarries no (?:promise|right|claim)|\b(?:does(?:n[’']t| not)|not) (?:give|grant|represent|confer|carry)\b.{0,60}\b(?:rights?|claims?|shares?|ownership|equity)\b|\bno (?:claim|rights?) (?:on|to|over) (?:the )?(?:project|company|revenue|profits?|treasury|fees)\b"),
    'TAX': re.compile(r'(?i)\b(?!0+(?:\.0+)?%)\d+(?:\.\d+)?% (?:swap |transfer |trading |buy and sell )?tax\b|\bswap tax\b'),
}
MAINNET = re.compile(r'(?i)\b(?:runs?|live|lives|running|deployed|works?)\b.{0,25} on (?:the )?.{0,30}\bmainnet\b')
PICK = [re.compile(p) for p in (r'(?i)secur|audit', r'(?i)risk|disclaim', r'(?i)token', r'(?i)status', r'(?i)faq', r'(?i)trust|about|roadmap', r'(?i)docs?(?:/|$)|^docs\.', r'(?i)terms')]


def text(page):
    """What a person reads on a page that came without running its scripts."""
    p = re.sub(r'(?is)<(script|style|noscript|svg|template)\b.*?</\1\s*>|<!--.*?-->', ' ', page)
    p = re.sub(r'(?i)</?(?:br|p|div|li|h\d|section|article|header|footer|td|tr|ul|ol|main|button|label|dt|dd|summary|details)\b[^>]*>', '\n', p)
    p = re.sub(r'(?<=[a-z0-9.!?:])(?:<[^>]+>)+(?=[A-Z$])', '\n', p)               # two labels side by side are not one word
    p = html.unescape(re.sub(r'<[^>]+>', '', p))
    return re.sub(r'\n\s*\n+', '\n', re.sub(r'[^\S\n]+', ' ', p)).strip()


def sentences(t):
    for x in re.split(r'\n|(?<=[.!?])\s+(?=[A-Z$“"(])', t):
        x = x.strip(' ·•-–—*')
        if 18 <= len(x) <= 420:
            yield x


def quote(s, m):
    """The sentence, cut around what matters when it is long. None = it carries a link or an address."""
    s = ''.join(c for c in s if c.isprintable() and c not in '<>"')
    if re.search(r'(?i)https?:|www\.|0x[0-9a-f]{6}|@\w|\b[1-9A-HJ-NP-Za-km-z]{32,44}\b', s):
        return None
    if len(s) <= 190:
        return s
    a = max(0, min(m.start() - 60, len(s) - 185))
    cut = s[a:a + 185]
    return ('…' if a else '') + (cut.split(' ', 1)[1] if a else cut).rsplit(' ', 1)[0].rstrip(',;:') + ('…' if a + 185 < len(s) else '')


def other(s, sym):
    """The sentence is about another token (a launchpad shows how to make one)."""
    names = {x.upper() for x in re.findall(r'\$([A-Za-z][A-Za-z0-9]{1,14})\b', s)}
    return bool(names) and (sym or '').upper() not in names


def own(s, sym):
    """The sentence names this very token: what a site says of tokens in general is not about it."""
    return bool(sym) and re.search(r'(?i)(?<![\w])\$?' + re.escape(sym) + r'(?![\w])', s) is not None


def flags(pages, sym=None):
    """[[code, sentence, page]], one per code. pages = [(address, text)]"""
    whole, out = '\n'.join(t for _, t in pages), {}
    for code, rx in FLAGS.items():
        if code == 'TESTNET' and MAINNET.search(whole):
            continue                                                            # it is live, and also has a test network
        best = None
        for u, t in pages:
            for s in sentences(t):
                m = rx.search(s)
                if not m or other(s, sym) or code in ('NORIGHT', 'TAX') and not own(s, sym) or code == 'NOTLIVE' and re.search(r'(?i)mock-?up|example|\b(?:coin|token) (?:is|isn)', s):
                    continue
                q = quote(s, m)
                if q and (best is None or abs(len(q) - 90) < abs(len(best[1]) - 90)):
                    best = [code, q, u]                                         # the sentence that reads best alone: neither a scrap nor a paragraph
        if best:
            out[code] = best
    return list(out.values())


def kinds(says, first):
    n = {}
    for k, rx in KINDS.items():
        n[k] = (3 * len({x.lower() for x in rx.findall(says or '')}) + min(6, len(rx.findall(first[:4000]))) * .6) * WEIGHT.get(k, 1)
    return sorted(((v, k) for k, v in n.items()), reverse=True)


def kind(says, first):
    """The kind that its own words point to; None when they point nowhere, or to two places at once: silence is better than the wrong drawer."""
    (a, k), (b, _) = kinds(says, first)[:2]
    return k if a >= 2.4 and a >= 1.3 * b else None


def host(u):
    return (urllib.parse.urlsplit(u).hostname or '').lower().removeprefix('www.')


def inner(page, url):
    """The pages of the same website worth reading, the ones that admit things first."""
    base, got = host(url), {}
    for h in re.findall(r'(?i)<a\b[^>]*?\bhref\s*=\s*["\']([^"\'#]+)', page)[:600]:
        u = urllib.parse.urljoin(url, html.unescape(h)).split('#')[0]
        if not (host(u) == base or host(u).endswith('.' + base)) or urllib.parse.urlsplit(u).scheme != 'https' or u.rstrip('/') == url.rstrip('/') or re.search(r'(?i)\.(?:png|jpe?g|svg|pdf|zip|json|xml|txt|md|mp4|css|js)$', u) or re.search(r'0x[0-9a-fA-F]{40}', u):
            continue
        s = urllib.parse.urlsplit(u)
        r = next((i for i, p in enumerate(PICK) if p.search(s.path) or p.search(s.netloc)), None)
        if r is not None:
            got.setdefault(u, (r, len(s.path)))
    out, kinds = [], {}
    for u in sorted(got, key=got.get):
        if kinds.get(got[u][0], 0) < 2:
            kinds[got[u][0]] = kinds.get(got[u][0], 0) + 1; out.append(u)
    return out[:PAGES]


def fetch(url, most=1_500_000):
    if not pc._public(url):
        return None
    try:
        with pc._open(urllib.request.Request(url, headers=pc.UA), timeout=14) as r:
            kind_ = r.headers.get('Content-Type') or ''
            return r.read(most).decode('utf-8', 'replace') if 'html' in kind_ or 'text/plain' in kind_ else None
    except Exception:  # noqa: BLE001   not read now
        return None


def allowed(url, seen):
    """What the site asks of robots (robots.txt). A site without one, or that does not answer, asks for nothing."""
    s = urllib.parse.urlsplit(url); k = s.netloc
    if k not in seen:
        t, rp = fetch(f'https://{k}/robots.txt', 60_000), urllib.robotparser.RobotFileParser()
        rp.parse(t.splitlines() if t and '<html' not in t[:500].lower() else [])
        seen[k] = rp
    return seen[k].can_fetch('nexora-research', url)


def site(url, says=None, sym=None):
    """One reading of a website, or None when its first page did not come."""
    seen = {}
    if not allowed(url, seen):
        return {'u': url, 'n': 0, 'f': []}
    first = fetch(url)
    if first is None:
        return None
    pad = bool(PADS.search(host(url)))                                          # a page of the launchpad says nothing of the token
    if pad:
        return {'u': url, 'n': 1, 'pad': 1, 'f': []}
    pages = [(url, text(first))]
    for u in inner(first, url):
        p = fetch(u) if allowed(u, seen) else None
        if p:
            pages.append((u, text(p)))
    says = says or pc.words(first)
    k = kind(says, pages[0][1])
    gh = re.search(r'(?i)https://github\.com/[A-Za-z0-9][\w.-]{0,38}(?:/[\w.-]{1,60})?', first)
    docs = next((u for u, _ in pages[1:] if re.search(r'(?i)/docs|//docs\.', u)), None)
    return {'u': url, 'n': len(pages), 'len': sum(len(t) for _, t in pages), **({'k': k} if k else {}), **({'d': says} if says else {}), **({'beta': 1} if re.search(r'(?i)\b(?:beta|alpha)\b', pages[0][1][:3000]) else {}),
            'f': flags(pages, sym), **({'gh': gh.group(0)} if gh else {}), **({'docs': docs} if docs else {})}


def keep_flags(new, old):
    """What was read before and is not on the site any more. Said only after two whole readings in a row without it: a page that came by half proves nothing."""
    if not old:
        return new
    have, away = {f[0] for f in new['f']}, dict(old.get('away') or {})
    whole = new.get('len', 0) >= .7 * old.get('len', 0)
    for f in old.get('f') or []:
        if f[0] not in have:
            n = away.get(f[0], 0) + (1 if whole else 0)
            if n < 2:
                new['f'].append(f)
            away[f[0]] = n
    new['away'] = {c: n for c, n in away.items() if c not in have}
    if not whole:
        new['len'] = old.get('len', 0)
    return new


# ------------------------------------------------------------------ the wallet that launched it, in numbers
def dev(m):
    """From the map of the dev (scripts/radar/dev_map.py, base_map.py, scan_tokens.cjs)."""
    if not m or not ADDR.fullmatch(m.get('dev') or ''):
        return None
    E, now, deep = m.get('events') or [], m.get('now') or {}, m.get('deep') or {}
    pct = lambda *k: round(sum(e.get('pct') or 0 for e in E if e.get('k') in k), 3)      # noqa: E731
    n = lambda *k: sum(1 for e in E if e.get('k') in k)                                    # noqa: E731
    out = {'a': m['dev'], 'ts': (m.get('launch') or {}).get('ts'), 'at': m.get('builtAt'), 'got': pct('launch') or None, 'buys': n('tok_buy', 'buy'), 'burn': pct('burn') or None,
           'lock': pct('tok_contract') or None, 'sent': n('tok_out'), 'fees': n('fee'), 'auto': sum(1 for e in E if e.get('k') == 'sell' and e.get('auto')), 'sold': max(n('sell'), int(m.get('sold') or 0)), 'side': max(n('side_sell'), int(m.get('sideSold') or 0)),
           'now': now.get('pct'), 'all': deep.get('holdPct'), 'links': deep.get('linked'), 'made': (m.get('devLaunches') or {}).get('n')}
    if not out['got']:                                                          # the purchase may come as its own event, in the very transaction of the launch
        tx = (m.get('launch') or {}).get('tx')
        out['got'] = round(sum(e.get('pct') or 0 for e in E if e.get('k') in ('tok_buy', 'buy', 'tok_in') and e.get('tx') == tx), 3) or None
        if out['got']:
            out['buys'] -= sum(1 for e in E if e.get('k') in ('tok_buy', 'buy') and e.get('tx') == tx)
    out = {k: v for k, v in out.items() if v not in (None, 0) or k in ('now', 'sold')}
    f = m.get('fac') or {}
    if f.get('bankr'):                                                           # a launch of Bankr: who asked for it and who gets the fees (api/_scan_factory.cjs)
        out['fac'] = {k: f[k] for k in ('era', 'by', 'byX', 'fees', 'feesX', 'relay', 'seal', 'n', 'more') if f.get(k)}
    return out


# ------------------------------------------------------------------ who talks about it, and who pays to have it shown
def _json(url):
    with pc._open(urllib.request.Request(url, headers={**pc.UA, 'Accept': 'application/json'}), timeout=15) as r:
        return json.loads(r.read(600_000))


def speakers(d):
    """{wallet: [first time, worth then, how many times]} of the theses of a token on Hookit. What they wrote is left out."""
    out = {}
    for t in sorted((d or {}).get('theses') or [], key=lambda t: t.get('ts') or 0):
        a, ts, v = str(t.get('wallet') or '').lower(), t.get('ts'), t.get('mcap')
        if re.fullmatch(r'0x[0-9a-f]{40}', a) and isinstance(ts, (int, float)) and ts > 1.6e9:
            if a in out:
                out[a][2] += 1
            else:
                out[a] = [int(ts), int(v) if isinstance(v, (int, float)) and v > 0 else None, 1]
    return out


def did(then, now):
    """What a wallet did after it spoke: s = sold all or nearly, p = sold a part, h = still holds what it had, n = had none when it spoke, u = not read"""
    if then is None or now is None:
        return 'u'
    if not then:
        return 'n'
    return 's' if now * 20 < then else 'p' if now * 100 < then * 97 else 'h'


def calls(chain, token, now):
    if chain != 'ink':
        return None                                                            # the only place found so far where the person signs with the wallet
    who = speakers(_json('https://www.hookit.fun/api/social/theses/' + token))
    if not who:
        return {'at': int(now), 'l': []}
    head = rpc.head('ink'); bal = lambda a, b: ('eth_call', [{'to': token, 'data': '0x70a08231' + a[2:].rjust(64, '0')}, b])      # noqa: E731
    L = sorted(who.items(), key=lambda x: -x[1][0])[:12]
    R = rpc.batch('ink', [bal(a, 'latest') for a, _ in L] + [bal(a, hex(max(1, head - int(now - x[0])))) for a, x in L], size=30)      # one block per second
    v = [int(r, 16) if isinstance(r, str) and r.startswith('0x') and len(r) > 2 else None for r in R]
    return {'at': int(now), 'l': [[a, x[0], x[1], x[2], did(v[len(L) + i], v[i])] for i, (a, x) in enumerate(L)]}


PAID = {'tokenProfile': 'P', 'tokenAd': 'A', 'trendingBarAd': 'T', 'communityTakeover': 'C'}


def paid(chain, token, now):
    d = _json(f'https://api.dexscreener.com/orders/v1/{chain}/{token}')
    orders = d.get('orders') if isinstance(d, dict) else d
    o = sorted([PAID[x['type']], int(x['paymentTimestamp'] / 1000)] for x in orders or [] if x.get('type') in PAID and x.get('status') == 'approved' and isinstance(x.get('paymentTimestamp'), (int, float)))
    boosts = sum(int(b.get('amount') or 0) for b in (d.get('boosts') if isinstance(d, dict) else None) or [] if isinstance(b, dict))
    return {'at': int(now), 'o': o[-8:], **({'b': boosts} if boosts else {})}


def profile(chain, tokens):
    """{token: {nm, web, x}} as DEX Screener lists them now, 30 tokens to a question. A token it did not answer about is not in it."""
    out, pairs = {}, {}
    for i in range(0, len(tokens), 30):
        for q in _json(f'https://api.dexscreener.com/tokens/v1/{chain}/' + ','.join(tokens[i:i + 30])) or []:
            pairs.setdefault(canon((q.get('baseToken') or {}).get('address')), []).append(q)
    for t in tokens:
        if pairs.get(t):
            x, web = pc.links(token_radar.project_links(pairs[t]))
            nm = ' '.join(re.sub(r"[^\w .,&'’()-]", '', str(pairs[t][0]['baseToken'].get('name') or '')).split())[:40]
            out[t] = {'nm': nm or None, 'web': wallets_v3.project_web(web), 'x': x}
    return out


# ------------------------------------------------------------------ one turn
def tokens(state):
    """{token: {chain, dir, web, says}} of the four lists, the refused and the accepted ones included"""
    out = {}
    for f, (chain, d) in LISTS.items():
        try:
            L = json.loads((state / f'{f}.json').read_text(encoding='utf-8'))
        except (OSError, ValueError):
            continue
        for i, x in enumerate((L.get('list') or []) + (L.get('phase2') or []) + (L.get('rejected') or [])):
            t = canon(x.get('token'))
            if ADDR.fullmatch(t):
                o = out.setdefault(t, {'chain': chain, 'dir': d, 'o': i, 'web': None, 'says': None, 'sym': str(x.get('sym') or '').lstrip('$')})
                o['web'] = o['web'] or pc.links({'web': x.get('web')})[1]; o['says'] = o['says'] or (x.get('pj') or {}).get('d')
    try:                                                                        # and the ones the site was published with: they show around the wallets that traded them
        built = json.loads(MAP.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        built = {}
    for t, (chain, sym, web) in built.items():
        if chain in DIRS:
            out.setdefault(t, {'chain': chain, 'dir': DIRS[chain], 'o': 99, 'web': pc.links({'web': web})[1], 'says': None, 'sym': sym})
    return out


def turn(state, now, log=print, sites=TURN_SITES, most=TURN_CALLS, read=site, talk=calls, pays=paid, profiles=profile):
    try:
        old = json.loads((state / 'stories.json').read_text(encoding='utf-8'))['tokens']
    except (OSError, ValueError, KeyError):
        old = {}
    try:
        work = json.loads((state / 'stories_work.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        work = {}
    T, S = tokens(state), {}
    if now >= (work.get('*') or {}).get('p', 0) or any(t not in old for t in T):
        try:
            who = {t: p for chain in DIRS for p_ in [profiles(chain, [t for t in T if T[t]['chain'] == chain])] for t, p in p_.items()}
            for t, p in who.items():
                old[t] = {**(old.get(t) or {}), 'lk': {'at': int(now), 'w': p['web'], 'x': p['x'], **({'nm': p['nm']} if p['nm'] else {})}}
            work['*'] = {'p': int(now) + CALLS_S}
        except Exception as e:  # noqa: BLE001
            log(f'stories: profiles not read ({str(e)[:80]})', flush=True)
    for t, x in T.items():
        s = S[t] = {**(old.get(t) or {}), 'c': x['chain'], 'seen': int(now)}
        x['web'] = x['web'] or (s.get('lk') or {}).get('w')
        try:
            s['dev'] = dev(json.loads((state / x['dir'] / f'{t}.json').read_text(encoding='utf-8'))) or s.get('dev')
        except (OSError, ValueError):
            pass
        if not s.get('dev'):
            s.pop('dev', None)
        if s.get('site') and s['site'].get('u') != x['web']:                    # another website: it starts again
            s.pop('site')
            (work.get(t) or {}).pop('s', None)
    nx = lambda t, k: (work.get(t) or {}).get(k, 0)                             # noqa: E731
    due = sorted((t for t, x in T.items() if x['web'] and now >= nx(t, 's')), key=lambda t: (nx(t, 's'), T[t]['o']))[:sites]
    talkers = sorted((t for t in T if now >= nx(t, 'c')), key=lambda t: (nx(t, 'c'), T[t]['o']))[:most]
    with cf.ThreadPoolExecutor(6) as ex:
        a = {t: ex.submit(read, T[t]['web'], T[t]['says'], T[t]['sym']) for t in due}
        b = {t: (ex.submit(talk, T[t]['chain'], t, now), ex.submit(pays, T[t]['chain'], t, now)) for t in talkers}
        for t, f in a.items():
            try:
                r = f.result()
            except Exception as e:  # noqa: BLE001
                log(f'stories: site of {t[:10]} not read ({str(e)[:80]})', flush=True); r = None
            if r:
                S[t]['site'] = {**keep_flags(r, S[t].get('site')), 'at': int(now)}
            work.setdefault(t, {})['s'] = int(now) + (SITE_S if r else AGAIN_S)
        for t, two in b.items():
            ok = 1
            for k, f in zip(('calls', 'pay'), two):
                try:
                    v = f.result()
                    if v:
                        S[t][k] = v
                except Exception as e:  # noqa: BLE001
                    ok = 0; log(f'stories: {k} of {t[:10]} not read ({str(e)[:80]})', flush=True)
            work.setdefault(t, {})['c'] = int(now) + (CALLS_S if ok else CALLS_S // 3)
    for t, s in old.items():
        if t not in S and now - s.get('seen', 0) < KEEP_S:
            S[t] = s
    log(f'stories: {len(T)} tokens; {len(due)} websites and {len(talkers)} conversations read; {sum(1 for t, x in T.items() if x["web"] and not S[t].get("site"))} websites still to read', flush=True)
    return {'version': 1, 'at': int(now), 'tokens': S}, {t: w for t, w in work.items() if t in S or t == '*'}


def main(state, out):
    state, out = Path(state), Path(out)
    S, W = turn(state, time.time())
    out.mkdir(parents=True, exist_ok=True)
    for name, d in (('stories.json', S), ('stories_work.json', W)):
        (out / name).write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':'), sort_keys=True) + '\n', encoding='utf-8')


def seed(state, chain=None):
    """chain: only the tokens of one network are read, and the others keep what the seed had"""
    global DIRS
    if chain:
        old = json.loads(SEED.read_text(encoding='utf-8'))
        DIRS = {chain: DIRS[chain]}
        S, _ = turn(Path(state), time.time(), sites=500, most=500)
        S['tokens'] = {**{t: s for t, s in old['tokens'].items() if s.get('c') != chain}, **S['tokens']}
    else:
        S, _ = turn(Path(state), time.time(), sites=500, most=500)
    for s in S['tokens'].values():
        s.pop('seen', None)
    SEED.write_text(json.dumps(S, ensure_ascii=False, separators=(',', ':'), sort_keys=True) + '\n', encoding='utf-8')


if __name__ == '__main__':
    seed(*sys.argv[2:4]) if sys.argv[1] == '--seed' else main(*sys.argv[1:3])
