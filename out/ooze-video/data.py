"""Os números do vídeo, lidos do site e da blockchain na hora → data.json.   python3 data.py
O site: /api/activity (lista da Ink e as operações das carteiras do mapa), /api/market (cotação); as notas: ../../api/_share_wallets.json (as mesmas das fichas). A blockchain: quanto $OOZE cada uma das 13 tem agora."""
import concurrent.futures as cf, io, json, os, time, urllib.request
D = os.path.dirname(os.path.abspath(__file__)); R = D + '/../../'; CA = '0x6e42898f2a7d948f53c284ccf8d7c29bb795002e'; SITE = 'https://nexorapons.app'
MINE = '0x54c78507 0x0ee0897b 0xac5e65e0 0x8731836e 0x073d7c95 0xc7d9d41a 0x05d3ba37 0x1837e2cf 0xd6ab7eab 0x28f29ea7 0x6ac13af3 0x9a643822 0x371903ab'.split()        # as 13 que a ficha do token mostra
RPC = ['https://ink-rpc.publicnode.com', 'https://rpc-qnd.inkonchain.com']


def get(u, raw=False):
    b = urllib.request.urlopen(urllib.request.Request(u, headers={'user-agent': 'Mozilla/5.0'}), timeout=25).read(); return b if raw else json.loads(b)


def rpc(calls):
    for u in RPC * 2:
        try:
            r = json.loads(urllib.request.urlopen(urllib.request.Request(u, json.dumps([dict(jsonrpc='2.0', id=i, method=m, params=p) for i, (m, p) in enumerate(calls)]).encode(), {'content-type': 'application/json', 'user-agent': 'nexora-research/0.1'}), timeout=15).read()); r = {x['id']: x['result'] for x in r}; return [r[i] for i in range(len(calls))]
        except Exception as e: err = e; time.sleep(.5)
    raise err


if __name__ == '__main__':
    with cf.ThreadPoolExecutor(3) as ex: act, mk, ch = [f.result() for f in (ex.submit(get, SITE + '/api/activity'), ex.submit(get, SITE + '/api/market'), ex.submit(get, f'{SITE}/api/activity?dv={CA}'))]
    q = {k.split(':')[-1]: v for k, v in mk['quotes'].items()}; me = next(t for t in act['ink']['list'] if t['token'] == CA); L = [r for r in json.load(open(R + 'api/_share_wallets.json'))['list'] if r[0][:10] in MINE]; assert len(L) == 13
    lk = {l['a']: l for l in me['lk']}; ok = {t['token']: (n, t) for n, k in (('ink', 'ink'), ('base', 'base'), ('robinhood', 'top')) for t in act[k]['list']}
    b = rpc([('eth_blockNumber', []), *[('eth_call', [{'to': CA, 'data': '0x70a08231' + '0' * 24 + r[0][2:]}, 'latest']) for r in L]]); have = {r[0]: int(v, 16) / 1e18 for r, v in zip(L, b[1:])}; px = q[CA]['priceUsd']
    W = [dict(a=r[0], score=r[1], net=r[2], closed=r[4], wins=round(r[4] * r[5]), rate=r[5], pnl=r[6], have=round(have[r[0]]), haveUsd=round(have[r[0]] * px, 2), u=lk.get(r[0], {}).get('u'), s=lk.get(r[0], {}).get('s')) for r in L]; W.sort(key=lambda w: -w['score'])
    T = [dict(t=t, sym=x['sym'], net=n, w=[l['a'] for l in x.get('lk') or [] if any(l['a'] == w['a'] for w in W)]) for t, (n, x) in ok.items() if t != CA]; T = [x for x in T if x['w']]
    o = dict(at=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), block=int(b[0], 16), token=dict(ca=CA, sym=me['sym'], mcap=q[CA]['marketCap'], liq=q[CA]['liquidityUsd'], vol24=q[CA]['volume24h'], below=me['dd'][1], dev=me['g']['dev']), dev=dict(sold=ch['sold'], side=ch['sideSold'], pct=ch['now']['pct'], burn=sum(e.get('pct') or 0 for e in ch['events'] if e['k'] == 'burn'), got=sum(e.get('pct') or 0 for e in ch['events'] if e['k'] == 'tok_in')), map=len(json.load(open(R + 'api/_share_wallets.json'))['list']), wallets=W, tokens=T)
    from PIL import Image
    for x in T:
        lg = (q.get(x['t']) or {}).get('logo'); p = f"{D}/img/{x['sym'][1:]}.jpg"; x['img'] = 0
        if lg:
            try: Image.open(io.BytesIO(get(f"{SITE}/api/logo?t={x['t']}&v={lg}", True))).convert('RGB').resize((256, 256), 3).save(p, quality=90); x['img'] = 1
            except Exception as e: print(x['sym'], e)
    json.dump(o, open(D + '/data.json', 'w'), indent=1); print(json.dumps({k: o[k] for k in ('at', 'block', 'token', 'dev', 'map')})); [print(w['a'][:6], w['net'], w['score'], f"{w['wins']}/{w['closed']}", w['pnl'], 'tem', w['have'], w['haveUsd'], 'entrou', w['u'], 'saiu', w['s']) for w in W]; print([(x['sym'], len(x['w']), x['img']) for x in T])
