"""EVM | SOLANA (01/01/2027, pedido do dono: "adicionar no site uma aba no mapa de tokens e no mapa de wallets chamada Solana e uma chamada EVM. EVM as carteiras que estão
agora, Solana serão carteiras da Solana… mesma coisa da EVM, só que com Solana… usar todo o filtro, adicionar poucas carteiras, poucos tokens e aumentando aos poucos").

Os dois mundos usam a mesma página: as listas que tudo lê (`ee` carteiras, `te` tokens, `ne` ligações) têm um mundo de cada vez, e a chave no alto do mapa troca um pelo outro
(scripts/solana.js). Um endereço da Solana é base58 e diferencia maiúsculas: nunca passar por lower().
Dados: data/nexora_token_radar_sol.json e nexora_dev_maps_sol.json (scripts/radar/sol_tokens.py), data/nexora_wallet_scores_sol.json (sol_wallets.py).
Chave `solana` (precisa da `carteiras_v3`, da `mapa_canvas` e da `mapa_podio`). Desligada, a página é a de antes."""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'radar'))
import hands  # noqa: E402
import wallets_v3 as V  # noqa: E402
from token_logo import css_source, js_source  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MARK = '/*nx-so*/'
ADDR = re.compile(r'[1-9A-HJ-NP-Za-km-z]{32,44}')
SIG = re.compile(r'[1-9A-HJ-NP-Za-km-z]{80,90}')
CHAIN = 'solana'
SCAN = 'https://explorer.solana.com'
MAX_WALLETS = 40
DAY0 = 1798848000                       # 02/01/2027, 00:00 UTC: the first day of Solana on the site
# o preço do SOL vem junto com as cotações: a ficha da carteira conta o caixa em dólar com ele
SOL = {'chain': CHAIN, 'address': 'So11111111111111111111111111111111111111112', 'pool': 'Czfq3xZZDmsdGdUyrNLtRhGc47cXcZtLG4crryfu44zE'}


def load(data):
    f = Path(data) / 'nexora_token_radar_sol.json'
    w = Path(data) / 'nexora_wallet_scores_sol.json'
    if not f.exists():
        return None
    m = Path(data) / 'nexora_dev_maps_sol.json'
    return {'radar': json.loads(f.read_text()), 'scores': json.loads(w.read_text()) if w.exists() else None, 'maps': json.loads(m.read_text())['tokens'] if m.exists() else {}}


def short(a):
    return a[:4] + '...' + a[-4:]


def room(now, start=(24, 2), most=60):
    """how many fit on the map now: it starts small and grows a few places a day (the owner, 01/01/2027: "poucas carteiras, poucos tokens, e aumentando aos poucos"; 02/01: "Adiciona mais", and the first day went from 12 to 24)"""
    return int(min(most, start[0] + start[1] * max(0, (now - DAY0) // 86400)))


def passed(radar):
    """passed everything, and no single hand holds so much of it that the token would be under observation (hands.heavy, the owner's rule of 29/12/2026)"""
    return [r for r in radar['tokens'] if not hands.heavy(r) and r['status'] == 'QUARANTINE' and r.get('gate') and r.get('gateReasons') == [] and (r.get('deep') or {}).get('status') == 'CLEAN' and ADDR.fullmatch(r['token'])]


NEAR_CLOSED, MAX_NEAR = 3, 90           # a wallet under observation: at least this many positions closed, and how many of them the page takes


def near(scores, on, here, min_usd):
    """OBS, as on the EVM side: wallets that are not on the map and have no place in it, shown only around the tokens they traded (the owner, 02/01/2027: "tente fazer ligações entre tokens e wallets"). Each one is
    clean (no machine, no group, no sniper), in profit, with a few positions closed, and bought a token of the map. The bar of the map does not move: these have no number and no score on the page."""
    out, there = [], {w['address'] for w in on}
    for w in scores['wallets']:
        st = w.get('stats') or {}
        if w['address'] in there or w['status'] != 'WATCHLIST' or w.get('reasons') or w.get('syncWith') or not ADDR.fullmatch(w['address']) or (st.get('closed') or 0) < NEAR_CLOSED or (st.get('realized_pnl_usd') or 0) <= 0:
            continue
        mine = [p for p in w['positions'] if p['token'] in here and p['buyUsd'] >= min_usd]
        if mine:
            out.append((len(mine) + sum((p.get('openUsd') or 0) >= min_usd for p in mine), st['realized_pnl_usd'], w))
    out.sort(key=lambda x: (-x[0], -x[1], x[2]['address']))
    return [w for _, _, w in out[:MAX_NEAR]]


def graph(d, ring_layout):
    """The same shapes as wallets_v3.graph: wallets, tokens, links, the trades of each wallet and what the page says of the study. Ids begin with s: they never meet the ones of the EVM world."""
    radar, scores = d['radar'], d['scores'] or {'wallets': [], 'observedAt': None, 'window': {'days': 30}}
    now = datetime.fromisoformat(radar['observedAt']).timestamp()
    V.cap_open(scores)
    wallets, ok = V.kept_wallets(scores)[:room(now, most=MAX_WALLETS)], passed(radar)
    here, had = {r['token']: r for r in ok}, {}
    good = lambda p: p['token'] in here and (p['buyUsd'] >= V.MIN_POSITION_USD or (p.get('openUsd') or 0) >= V.MIN_POSITION_USD)      # noqa: E731
    for w in wallets:
        for p in w['positions']:
            if good(p):
                had.setdefault(p['token'], []).append((w, p))
    # the order of the list: the same relevance as the others, with the wallets of this map that bought it
    for r in ok:
        r['buyers'] = [{'score': w['score'], 'at': p.get('firstBuyAt') or 0} for w, p in had.get(r['token'], [])]
        r['holders'] = [w['address'] for w, p in had.get(r['token'], []) if (p.get('openUsd') or 0) >= V.MIN_POSITION_USD]
    ok.sort(key=lambda r: -V.relevance(r, now))
    del ok[room(now):]
    obs = near(scores, wallets, {r['token'] for r in ok}, V.MIN_POSITION_USD)
    for w in obs:
        for p in w['positions']:
            if p['token'] in here and p['buyUsd'] >= V.MIN_POSITION_USD:
                had.setdefault(p['token'], []).append((w, p))
    high = V.volume_tags({CHAIN: radar['tokens']}) if len(radar['tokens']) >= 30 else set()
    num, tokens, ids, seen = V.num, [], {}, {}
    for i, r in enumerate(ok):
        tid, tok, h1 = f'st{i + 1}', r['token'], (r.get('txns') or {}).get('h1') or {}
        ids[tok] = tid
        vol, chg = r.get('volume') or {}, r.get('change') or {}
        g, deep, url = r.get('gate') or {}, r.get('deep') or {}, r.get('url') or ''
        sym = V.symbol(r['symbol'])
        seen[sym] = seen.get(sym, 0) + 1
        cats = [c for c in r.get('categories') or [] if c != 'VOLUME'] + (['VOLUME'] if (CHAIN, tok) in high else [])
        t = dict(id=tid, sym=sym, full=tok, chain=CHAIN, pool=r['pool'], s=0, nw=len(had.get(tok, [])), net=0, risk='UNREVIEWED', liq=num(r.get('liquidity')) or 0, sig='WATCHLIST', c=0, last='', cl=None,
                 px=num(r.get('priceUsd')) or 0, x=500, y=280, comp=[0] * 5, status='QUARANTINE', v3=1, fdv=num(r.get('fdv')), mcap=num(r.get('marketCap')), vol1=num(vol.get('h1')), vol24=num(vol.get('h24')),
                 chg1=num(chg.get('h1')), chg24=num(chg.get('h24')), buys1=num(h1.get('buys')), sells1=num(h1.get('sells')), born=r.get('createdAt'), cats=cats, band=r.get('band'),
                 reasons=['INDEPENDENCE_NOT_VERIFIED'], dd=num(r.get('drawdownPct')), dexId=r.get('dex'), rel=None, dpb=1, bo=i, br=i,
                 gate=dict(dev=g.get('devStatus'), sl=g.get('sellers24h'), tr=g.get('traders24h'), lt=g.get('lastTradeAt'), hc=g.get('holders'), bn=g.get('burns'), ck=g.get('checkedAt'), ts=g.get('saleTest'),
                           dl=deep.get('linked'), dh=deep.get('holdPct')),
                 dex=url if url.startswith('https://dexscreener.com/') else f'https://dexscreener.com/{CHAIN}/{r["pool"]}')
        for k, v in (('nm', r.get('nm')), ('kfl', r.get('floor')), ('ddl', num(r.get('lifeDropPct'))), ('in', None)):
            if v:
                t[k] = v
        if (r.get('hd') or {}).get('lv') == 'alert':
            t['hd'] = hands.public(r['hd'])
        web, xu = V.project_web((r.get('info') or {}).get('web')), V.project_x((r.get('info') or {}).get('x'))
        if web and r.get('dexPaid'):
            t['web'] = web
        if xu and r.get('dexPaid'):
            t['xu'] = xu
        if r.get('pad') or tok.endswith('pump'):
            t['lp'] = r.get('pad') or 'pumpfun'
        m = d['maps'].get(tok)
        if m and ADDR.fullmatch(m.get('dev') or ''):
            t['dv'] = m['dev']
        tokens.append(t)
    for t in tokens:
        if seen[t['sym']] > 1:
            t['sym'] += '·' + t['full'][:4]
    ee, ne, detail = [], [], {}
    for i, w in enumerate(wallets + obs):
        wid, st = f'sw{i + 1}', w['stats']
        ps = sorted((p for p in w['positions'] if p['buyUsd'] >= V.MIN_POSITION_USD or (p.get('openUsd') or 0) >= V.MIN_POSITION_USD), key=lambda p: -V.position_weight(p, now))
        whole, evidence, n = sum(p.get('openUsd') or 0 for p in ps if (p.get('openUsd') or 0) >= V.MIN_POSITION_USD), [], 0
        for p in ps:
            tid, op = ids.get(p['token']), p.get('openUsd') or 0
            if not tid or n >= V.EDGES_PER_WALLET:
                continue
            held, born = op >= V.MIN_POSITION_USD, here[p['token']].get('createdAt')
            ne.append([wid, tid, round(100 * op / whole, 1) if held and whole else 0.0, 1.0 if held else .15, -round((now - (p.get('firstBuyAt') or now)) / 86400, 1), round((p['multiple'] - 1) * 100, 1) if p.get('multiple') is not None else 0,
                       round(max(0, ((p.get('firstBuyAt') or 0) - born) / 3600), 2) if born and p.get('firstBuyAt') else 99, round(V.position_weight(p, now), 2)])
            n += 1
            e = {'tokenId': tid, 'at': p.get('firstBuyAt'), 'usd': round(p['buyUsd'], 2) if p['buyUsd'] else None}
            if p.get('multiple') is not None:
                e['multiple'] = round(p['multiple'], 3)
            if p['sells']:
                e['saleUsd'] = round(p['sellUsd'] or 0, 2)
            if held:
                e['open'] = round(op, 2)
            evidence.append(e)
        tx = lambda h: h if SIG.fullmatch(h or '') else None      # noqa: E731
        sym = {t['full']: t['sym'] for t in tokens}
        detail[wid] = [[ids.get(p['token'], ''), p['token'], sym.get(p['token']) or V.symbol(p['sym']), p['buys'], p['sells'], p['buyUsd'], p['sellUsd'], p.get('multiple'), p.get('realizedUsd'), p.get('openUsd'), p.get('firstBuyAt'), p.get('lastAt'),
                        tx(p.get('firstTx')), tx(p.get('lastTx')) if p['sells'] else None, 1 if p.get('closed') else 0, 1 if p.get('complete') else 0, 's'] for p in ps]
        best = max((p['multiple'] for p in ps if p.get('multiple') is not None), default=0)
        ee.append(dict(id=wid, a=short(w['address']), full=w['address'], s=round(w['score'], 1), c=0, win=round(best, 1), pnl=round(st.get('realized_pnl_usd') or 0), ae=0, risk='UNREVIEWED', early=n, age=f"{w.get('trades7d') or 0} TRADES 7D",
                       cat='Solana', net=CHAIN, status='WATCHLIST', v3=1, rank=i + 1, evidence=evidence, performanceScore=round(w['score']), pairedTrades=st.get('closed') or 0, closed=st.get('closed') or 0, wr=st.get('win_rate'), x2=st.get('x2') or 0,
                       rpnl=round(st.get('realized_pnl_usd') or 0), openUsd=round(whole), paid=st.get('positions_paid') or 0, delay=st.get('entry_delay_min'), hd=V.hold_minutes(w), lastAt=w.get('lastTradeAt'), t24=w.get('trades24h') or 0,
                       t7=w.get('trades7d') or 0, sync=0, meets=0, src=['solana'], npos=w.get('positionsTotal') or len(ps), explorer=f"{SCAN}/address/{w['address']}", ua=[x for x in w.get('usdAccounts') or [] if ADDR.fullmatch(x)], **({'off': 'few'} if i >= len(wallets) else {}), **({'ein': [V.symbol(x.get('sym')) for x in w['earlyIn'][:6]]} if w.get('earlyIn') else {})))
    for t, (x, y) in zip(tokens, ring_layout(len(tokens)) if tokens else []):
        t.update(x=x, y=y)
    for w in ee:
        w.update(x=500, y=280)
    if wallets:
        V.wallet_layout([w for w in ee if not w.get('off')], ring_layout)
    why = {}
    for r in radar['tokens']:
        for c in r.get('gateReasons') or []:
            why[c] = why.get(c, 0) + 1
    meta = {'at': radar['observedAt'], 'scoresAt': scores.get('observedAt'), 'checked': radar.get('checked') or len(radar['tokens']), 'deep': len(radar['tokens']), 'passed': len(tokens), 'read': len(scores['wallets']), 'kept': len(wallets), 'near': len(obs),
            'why': sorted(why.items(), key=lambda x: -x[1])[:8]}
    return {'w': ee, 't': tokens, 'n': ne, 'detail': detail, 'meta': meta}


def build(data, ring_layout):
    """what the build asks for: the Solana world, or None without a reading"""
    d = load(data)
    g = graph(d, ring_layout) if d else None
    if g:
        print(f"solana: {len(g['w'])} carteiras, {len(g['t'])} tokens, {len(g['n'])} ligações")
    return g


def apply(html, g):
    if MARK in html:
        return html

    def once(old, new, count=1):
        nonlocal html
        n = html.count(old)
        if n != count:
            raise SystemExit(f'solana: ponto de inserção inválido ({n}x): {old[:90]}')
        html = html.replace(old, new)

    J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))      # noqa: E731
    pos = {x['id']: [x['x'], x['y']] for x in g['w'] + g['t']}
    data = J({'w': g['w'], 't': g['t'], 'n': [dict(zip(('w', 't', 'al', 'rc', 'd', 'ch', 'hl', 'rv'), e)) for e in g['n']], 'm': g['meta']}).replace('</', '<\\/')
    # 1. the data: the lists everybody reads stay the ones of the EVM world; whoever looks for one id finds both worlds
    once(',ae=Object.fromEntries(ee.map(e=>[e.id,e])),se=Object.fromEntries(te.map(e=>[e.id,e]))', f',NXSOD={data},ae=Object.fromEntries(ee.concat(NXSOD.w).map(e=>[e.id,e])),se=Object.fromEntries(te.concat(NXSOD.t).map(e=>[e.id,e]))')
    once('e.elite=e.e.filter(e=>ae[e.w].s>=90).length,e.qual=e.e.filter(e=>ae[e.w].s>=80).length});',
         'e.elite=e.e.filter(e=>ae[e.w].s>=90).length,e.qual=e.e.filter(e=>ae[e.w].s>=80).length});NXSOD.w.forEach(w=>{w.comp=[0,0,0,0,0,0];w.e=NXSOD.n.filter(e=>e.w===w.id).sort((a,b)=>b.rv-a.rv)});'
         'NXSOD.t.forEach(t=>{t.e=NXSOD.n.filter(e=>e.t===t.id);t.e.forEach(e=>{e.tw=100/t.e.length});t.elite=t.e.filter(e=>ae[e.w].s>=90).length;t.qual=t.e.filter(e=>ae[e.w].s>=80).length});')
    once('const _e={w1:', 'const _e={' + ''.join(f'{k}:{J(v)},' for k, v in pos.items()) + 'w1:')
    # 2. the bubbles: both worlds are made when the page opens; the one that is not on the screen is hidden like any other
    once('ne.forEach(e=>{Xe.push({e:e,g:null', 'ne.concat(NXSOD.n).forEach(e=>{Xe.push({e:e,g:null')
    once('ee.forEach((t,nxk)=>{const n=fe(t)', 'ee.concat(NXSOD.w).forEach((t,nxk)=>{const n=fe(t)')
    once('te.forEach(t=>{const n=me(t)', 'te.concat(NXSOD.t).forEach(t=>{const n=me(t)')
    once('t.net==="ink"?"url(#gWk)":"url(#gWr)"', 't.net==="ink"?"url(#gWk)":t.net==="solana"?"url(#gWo)":"url(#gWr)"')
    grad = '<radialGradient id="gWo" cx="50%" cy="50%" r="50%" fx="32%" fy="30%"><stop offset="0" stop-color="#d9fff4"/><stop offset=".34" stop-color="#19e3a8"/><stop offset=".62" stop-color="#7a4bff"/><stop offset="1" stop-color="#1c0a4d"/></radialGradient>'
    once('<radialGradient id="gRj"', grad + '<radialGradient id="gRj"')
    once('</head>', '<style id="nxso-css">' + css_source('solana.css') + '</style></head>')
    at = 'function R(){const e=ut.view,t=ut.id,n=500,a=280;'
    once(at, js_source('solana.js') + '\n' + at)
    # 3. which world the page reads, and who changes it
    once('function P(e,t,n=!0,a){', 'function P(e,t,n=!0,a){nxSoFor(e,t);')                                      # a token or wallet of the other world that is opened brings its world
    once('const t=ut.stack.pop()||{view:ut.list,id:null};', 'const t=ut.stack.pop()||{view:ut.list,id:null};t.id&&nxSoFor("wallet"===t.view?"w":"t",t.id);')
    once('function W(){', 'function W(){nxSoTabs();')
    once('if(e.k===t&&("t"===t?nxV3MapPos(e.d):nxWiPos(e.d))){', 'if(e.k===t&&nxSoAt(e.d)&&("t"===t?nxV3MapPos(e.d):nxWiPos(e.d))){')
    once('R(),Object.values(je).forEach(e=>{e.x=e.tx', 'nxSoBoot(),R(),Object.values(je).forEach(e=>{e.x=e.tx')
    # 4. the live readings of the site are of the EVM networks: in the Solana world they wait, and are applied when the page goes back
    once('nxV3ApplyTop();\n    nxV3ApplyWallets();\n    typeof nxLvSync === "function" && nxLvSync();\n    typeof nxWiSync === "function" && nxWiSync();', 'nxSoLive();')
    once('function nxV3AccSync() {\n', 'function nxV3AccSync() {\n  if (nxSoIs()) return;\n')
    once('const top = nxV3Top(), own = NXV3OWN.map(c => [c, nxV3Base(c)]);', 'const top = nxSoIs() ? null : nxV3Top(), OWN = NXV3OWN.filter(c => (c === "solana") === nxSoIs()), own = OWN.map(c => [c, nxV3Base(c)]);')
    once('["top", ...NXV3OWN].filter(c => !(c === "top" ? top : nxV3Base(c)))', '[...(nxSoIs() ? [] : ["top"]), ...OWN].filter(c => !(c === "top" ? top : nxV3Base(c)))')
    once('function nxV3RotData() {\n', 'function nxV3RotData() {\n  if (nxSoIs()) return null;\n')
    once('function nxV3Inject(x, chain = "robinhood") {\n', 'function nxV3Inject(x, chain = "robinhood") {\n  if ((chain === "solana") !== nxSoIs()) return null;      // a token of the other world never enters this list\n')
    once('function nxRjSent() {\n', 'function nxRjSent() {\nif (nxSoIs()) return [];\n')
    once('function nxResearchNetworkLegend(dots) {\n', 'function nxResearchNetworkLegend(dots) {\n  if (nxSoIs()) return nxResearchText("GREEN AND VIOLET = SOLANA", "VERDE E VIOLETA = SOLANA");\n')
    # the two dots of the legend have the colours of the net too
    once(''',elite:\'<svg''', ''',sol:\'<svg viewBox="0 0 22 14"><circle cx="7" cy="7" r="4.6" fill="#14f195"/><circle cx="16" cy="7" r="3.4" fill="#9945ff"/></svg>\',elite:\'<svg''')
    html = html.replace('["elite",nxResearchNetworkLegend(nxV3)]', '[nxSoIs()?"sol":"elite",nxResearchNetworkLegend(nxV3)]')
    once('["arc","SPINNING ARCS = LAST SELECTED"]]:"tokens"===e', 'nxSoIs()&&NXSOD.m.near?["obsw","DASHED = UNDER OBSERVATION"]:["arc","SPINNING ARCS = LAST SELECTED"]]:"tokens"===e')
    once(',sol:\'<svg', ',obsw:\'<svg viewBox="0 0 22 14"><circle cx="11" cy="7" r="5" fill="#1c2450" stroke="#d6e0ff" stroke-width="1.2" stroke-dasharray="2.6 2"/></svg>\',sol:\'<svg')
    # around a token, a wallet under observation says what it is instead of a score
    once('"SCORE "+ae[e.w].s.toFixed(1),sz:Math.max(13,14+.9*(ae[e.w].s-60))', '(ae[e.w].off==="few"?(NXCV.gw||631)<520?"OBS":"OBS · "+nxV3S(ae[e.w]):"SCORE "+ae[e.w].s.toFixed(1)),sz:ae[e.w].off==="few"?14:Math.max(13,14+.9*(ae[e.w].s-60))')
    once('function nxV3P2List() {\n', 'function nxV3P2List() {\n  if (nxSoIs()) return [];\n')
    # the server's list of the EVM side says nothing about a Solana token
    once('const top = nxV3Top();\n  const list = top ? te.filter', 'const top = nxSoIs() ? null : nxV3Top();\n  const list = top ? te.filter')
    # 5. what the page says in each world
    once('function nxV3TopBar() {\n', 'function nxV3TopBar() {\n  if (nxSoIs()) return nxSoBar();\n')
    once('function nxV3Feed(wallet, token) {\n', 'function nxV3Feed(wallet, token) {\n  if (nxSoIs()) return nxSoFeed();\n')
    once('function nxV3Sections() {\n', 'function nxV3Sections() {\n  nxV3Sections0();\n  nxSoIs() && nxSoSections();\n}\nfunction nxV3Sections0() {\n')
    once('<h3>${nxV3T("NEXORA RADAR", "RADAR NEXORA")}</h3>', '<h3>${nxSoIs() ? nxV3T("SOLANA RADAR", "RADAR DA SOLANA") : nxV3T("NEXORA RADAR", "RADAR NEXORA")}</h3>')
    once('const radar = nxV3RadarList(100).length;\n  return `<h3>', 'const radar = nxV3RadarList(100).length;\n  if (nxSoIs()) return nxSoSide(radar);\n  return `<h3>')
    once('nxNet(ch === "b" ? "base" : ch === "k" ? "ink" : "").x', 'nxNet(ch === "s" ? "solana" : ch === "b" ? "base" : ch === "k" ? "ink" : "").x')
    once('token.chain === "ink" ? row(true, `Contract read on the chain', 'token.chain === "ink" || token.chain === "solana" ? row(true, `Contract read on the chain')
    once('by ETH or token transfers, none sold', 'by ${token.chain === "solana" ? "SOL" : "ETH"} or token transfers, none sold')
    once('por envios de ETH ou de token, nenhuma vendeu', 'por envios de ${token.chain === "solana" ? "SOL" : "ETH"} ou de token, nenhuma vendeu')
    once('const nxV3Why = {\n', 'const nxV3Why = {\n  ...NXSOW,\n')
    # Mandy answers an address or a symbol of Solana
    once('function nxMandyLookup(question, show) {\n', 'function nxMandyLookup(question, show) {\n  if (nxSoAsk(question, show)) return true;\n')
    once('case"lookup":return nxMandyLookupLinks(n.results);', 'case"lookup":return nxMandyLookupLinks(n.results);case"links":return n.links;')
    # 6. the TVs and the neurons go on with the robots of the EVM networks, whichever world is on the map
    for name in ('neurons.js', 'tv_live.js', 'scan_life.js'):
        own = js_source(name).strip().split('\n')          # other modules change lines inside the block: only its first and its last line are looked for
        if html.count(own[0]) != 1 or html.count(own[-1]) != 1:
            raise SystemExit(f'solana: {name} não encontrado ({html.count(own[0])}x, {html.count(own[-1])}x)')
        a, b = html.index(own[0]), html.index(own[-1]) + len(own[-1])
        src = html[a:b]
        once(src, re.sub(r'(?<![\w.$"\'])(ee|te)(?=\.(?:find|filter|map|length|some)\b)', lambda m: 'nxSoE("w")' if m[1] == 'ee' else 'nxSoE("t")', src).replace('nxSoE("w").length ? ee : []', 'nxSoE("w")'))
    return html
