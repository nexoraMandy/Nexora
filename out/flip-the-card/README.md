# FLIP THE CARD: como escanear um token, e a carta dele virando (01/01/2027)

O dono: "Faz um vídeo mostrando como escanear token e depois da carta sendo revelada use de exemplo tokens escaneados que subiu muito".

`NEXORA-Flip-the-Card.mp4`: 35 s, em pé (1008×1792, 30 quadros por segundo), inglês, com a voz dela. O arquivo daqui é a cópia leve; o inteiro foi mandado no chat. **Fora do site.**
**Postar só depois que as correções estiverem no `main`** (a fila recusava o $KIT por engano, e a carta dele dizia que o projeto não tem site).

| Segundo | O que acontece | O que ela diz |
|---|---|---|
| 0 | O quarto dela. Uma carta fechada: FOUND AT $7,124, and then? | Let's find something interesting. |
| 2,75 | A carta vira o celular, com o site de verdade. 1: o CA do $KIT voa para o campo | For a token, paste its contract address. |
| 5 | Enviado. "To scan: hold 250,000 $NEXORA in your wallet" | |
| 6,5 | 2: o scan lendo, 39 segundos em 5. Seis checagens caem na batida | Scanning the dev's moves. · The dev never sold. Not one cent. |
| 11,75 | PASSED THE FILTER | |
| 12,5 | 3: o botão SHARE. No toque, as luzes apagam e a carta sai do celular | |
| 14,5 | Só ela e a carta acesa. O coração bate três vezes | Here's what I found. |
| 17 | A carta vira: $KIT, achado a US$ 7.124, +1.390% no topo (US$ 106 mil), US$ 96,9 mil agora | Take a look at this token's numbers on the screen. |
| 20,5 | O verso: o que é, a aposta, o que falta, a red flag | |
| 23 | $QYRON (verde, Robinhood), $WHORL (roxo, Ink), $YB (azul, Base), uma a cada um segundo e meio, com achado → topo → agora | |
| 27,5 | As quatro juntas | |
| 28,4 | As luzes acendem. "14 of 124 doubled. Most did not." | Use them as a map, not as a promise. |
| 31,5 | Três cartas fechadas: YOUR TOKEN. A piscada; só o letreiro fica aceso | Go on, open any of them. |

## O que é verdade na tela
- **Os quatro tokens** saíram das três listas do site em 01/01/2027, 02:25 UTC. Os quatro passaram pela análise da fila naquela hora ($KIT 33 s, $QYRON 32 s, $WHORL 69 s, $YB 91 s), e em nenhum o dev vendeu. $KIT, $QYRON, $WHORL e $YB são os originais: o site de cada projeto mostra o contrato.
- **Ficaram fora de propósito** os que também subiram muito e saíram da lista: $STAFFA e $MNTA (o dev vendeu) e $PRISM (o nome não foi provado).
- **14 de 124:** quantos tokens chegaram a valer o dobro ou mais de quando a NEXORA achou eles, contando os rejeitados que ainda estão na página. 39 dos 124 valiam, na última cotação de cada um, mais do que quando foram achados.
- **O scan** é uma execução de verdade da fila (`scan_run.cjs`), tocada na página de verdade; só o tempo é encurtado, e a tela diz isso. A carteira premium da gravação é de mentira.
- As cartas são as do site, sem nada mudado (`img/`). O lado fechado, com o "?", só existe no filme.
- **Os preços mudam:** no dia de postar, conferir se os quatro continuam na lista.

## Refazer
1. `node scan_run.cjs base 0xCA RUN.json SÍMBOLO`; as listas do site guardadas (`/api/activity` e `/api/market`); `NODE_PATH=… node serve.cjs ACT.json MARKET.json RUN.json 8811` (precisa do `@resvg/resvg-wasm`); `node cap.js PH scan` e `node cap.js PH card`.
2. As cartas: `/api/card?k=t&a=0x…&s=front` e `back` → `img/SÍMBOLO-front.webp`. Os números das etiquetas e do lado fechado ficam no `build()` do `front.js`.
3. O que está na frente dela: `PHONE=PH node rec.js still FOLHA.jpg 1.2 9.7 18` para olhar; `SUB=8 node rec.js part i n FRONT` para gravar (cor e cobertura separadas, porque a luz passa do branco).
4. Ela: o motor da série, com `ACT` = esta pasta e `EVEN=1` (ver `../i-was-wrong/README.md`); `align.py` e `move.py` em cada gravação, `keys.py 3`, `faces.py gen`, `mend.py`, `film.py part` e `track`. Só nos trechos em que ela aparece: 13 dos 35 segundos.
5. O quarto: `out/mandy-room/room.py` (branch `claude/brave-wozniak-lb3za0`): `room-day`, `room-sign`, `room-neon`, `st-key`, `st-ring`, uns 3 minutos cada. `scene.py WORK FRONT part i n PASTA` junta tudo.
6. `mix.py`, `../ooze-video/join.sh PASTA mix.wav SAIDA.mp4`, `python3 scripts/pack_video.py`.

## O que ensinou
- **Preparar o vídeo testou o site:** ler o token por dois programas achou um engano da fila. Antes de usar um token num vídeo, passar ele pela fila.
- A frente (cartas e celular) é gravada à parte, com a cobertura em outro arquivo: refazer uma etiqueta não refaz a Mandy.
- Sombra e brilho entram na ordem de desenho: peça opaca com sombra transparente por cima fica cinza.
- Bordões: "Here's what I found.", "The dev never sold. Not one cent." e "Let's find something interesting.".
