"""As redes do site num lugar só (28/12/2026, quando a Ink entrou): nome, explorador, cor e a moeda em dólar de cada uma. Tudo na
página pergunta aqui (`nxNet(rede)`); rede nova = uma linha no NETS, o robô dela e a leitura dela em api/_scan_lib.cjs."""
import json

import features

# n = nome inteiro, s = nome curto, x = explorador, e = nome dele, usd = dólar mais usado, c = cor nas telas escuras, own = tem lista própria no servidor
NETS = {
    'robinhood': {'n': 'Robinhood Chain', 's': 'Robinhood', 'x': 'https://robinhoodchain.blockscout.com', 'e': 'Blockscout', 'usd': 'USDG', 'c': '#31ce81'},
    'base': {'n': 'Base', 's': 'Base', 'x': 'https://basescan.org', 'e': 'Basescan', 'usd': 'USDC', 'c': '#4f6dff', 'own': 1},
    # Solana (01/01/2027): outro mundo, com os seus próprios endereços (base58) e a sua aba no mapa. w = o mundo; a fila do scan ainda não lê ela (fica fora do nxNetL)
    'solana': {'n': 'Solana', 's': 'Solana', 'x': 'https://explorer.solana.com', 'e': 'Solana Explorer', 'usd': 'USDC', 'c': '#19e3a8', 'own': 1, 'w': 'sol'},
    'ink': {'n': 'Ink', 's': 'Ink', 'x': 'https://explorer.inkonchain.com', 'e': 'Ink Explorer', 'usd': 'USDC', 'c': '#9a6bff', 'own': 1},
}
JS = r'''
/*nx-net*/self.NXNETS=__NETS__;self.nxNet=c=>NXNETS[c]||NXNETS.robinhood;self.nxNetL=pt=>{const n=Object.values(NXNETS).filter(x=>!x.w).map(x=>x.s);return n.slice(0,-1).join(", ")+(pt?" ou ":" or ")+n[n.length-1]};
self.nxAddr=a=>/^(?:0x[0-9a-f]{40}|[1-9A-HJ-NP-Za-km-z]{32,44})$/.test(a||"");self.nxLow=a=>/^0x/i.test(a||"")?a.toLowerCase():a||"";self.nxFolio=a=>/^0x/i.test(a||"")?{u:"https://debank.com/profile/"+a,n:"DEBANK"}:{u:"https://solscan.io/account/"+a,n:"SOLSCAN"};
'''.strip()
# Lançamento da Bankr (30/12/2026, o dono: "quem controla é o Deployer… você pode sim pôr essa informação, no caso do selo da Bankr, explicando a situação"): as mesmas frases na fila do
# scan, no mapa do dev e na aba DEV. Só o que foi lido (api/_scan_factory.cjs): f = {era, by, byX, fees, feesX, relay, seal, n, more}. Devolve texto puro, uma frase por item.
BANKR = r'''
self.nxBankr=(f,pt)=>{if(!f||!f.era)return[];const T=(p,e)=>pt?p:e,a=x=>x.slice(0,6)+"…"+x.slice(-4),w=(x,h)=>a(x)+(h?T(" (@"+h+" no X, segundo a Bankr)"," (@"+h+" on X, says Bankr)"):""),o=[];
o.push(f.relay?T("Lançado pela Bankr. Quem assina é o robô deles, que lança para todo mundo: ele não é o dev.","Launched through Bankr. Their robot signs it, as it does for everybody: it is not the dev."):T("Lançado pela Bankr.","Launched through Bankr."));
if(f.by)o.push(T("Quem pediu este lançamento foi "+w(f.by,f.byX)+".","The one who asked for this launch was "+w(f.by,f.byX)+".")+(f.more?T(" Essa carteira pede um lançamento atrás do outro."," That wallet asks for launch after launch."):f.n>1?T(" Essa carteira já pediu "+f.n+" lançamentos lá."," That wallet has asked for "+f.n+" launches there."):""));
const g=(f.fees||[]).filter(x=>x!==f.by);if(g.length)o.push(T("As taxas das negociações vão para ","The trading fees go to ")+g.slice(0,3).map((x,i)=>w(x,i?"":f.feesX)).join(", ")+".");
if(f.seal)o.push(T("O dono que aparece no contrato é a fábrica que fez o token, não o dev. Testamos em nome dela: não dá para criar mais tokens, e a liquidez do lançamento fica presa lá.","The owner written in the contract is the factory that made the token, not the dev. We tested it in its name: no more tokens can be made, and the liquidity of the launch is locked there."));
return o};
'''.strip().replace('\n', '')


def on():
    key = {'ink': 'rede_ink', 'solana': 'solana'}
    return {k: v for k, v in NETS.items() if k not in key or features.on(key[k])}


def apply(s):
    if s.count('</head>') != 1:
        raise SystemExit('networks: </head> não encontrado ou repetido')
    js = JS.replace('__NETS__', json.dumps(on(), ensure_ascii=False, separators=(',', ':')))
    return s.replace('</head>', f'<script id="nx-net">{js}{BANKR}</script></head>', 1)
