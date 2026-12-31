# I WAS WRONG: a Mandy admite que não conferiu o nome (31/12/2026)

O dono, depois do vídeo THIRTEEN WALLETS (`../ooze-video/`): "O vídeo vai ser só da Mandy falando que, apesar do site achar esse token… vai fazer um mapa 3D e tudo mais, mas no final você vai finalizar o vídeo falando que esse token é imitação. Pesquisa aí e faz o vídeo".

`NEXORA-I-Was-Wrong.mp4`: 34 s, em pé (1008×1792, 30 quadros por segundo), inglês, com a voz dela. O arquivo daqui é a cópia leve; o inteiro foi mandado no chat. **Fora do site.** O vídeo diz "new in the filter": **postar só depois que o filtro estiver no `main`.**

| Segundo | O que ela diz | O que o mapa mostra |
|---|---|---|
| 0 | I was wrong. | A logo do $OOZE espia por cima da cabeça dela. "I showed you $OOZE. I never checked its name." |
| 2,5 | Look at who was already at the table. | As 13 carteiras do nosso mapa que negociaram ele |
| 5,75 | Same name, same day, different owners. A name is free. Anybody can use it. | Os 44 tokens chamados OOZE, um por um, na ordem em que abriram (5 horas); 34 antes deste |
| 11 | They all swear they are the real one. Don't look at the name, look at the address. | A câmera passa por dentro da fila, cada um com o seu endereço, até o nosso, o 35º |
| 16,5 | Let me check this dev's wallet. | A carteira, o launchpad que ela criou (está no código do ooze.ink) e o token lançado 21 minutos depois: IT IS THE ORIGINAL |
| 20,5 | Being the real one is not a certificate. | O preço, de dez em dez minutos: −61% em duas horas em 22/12, 46 venderam, 32 compraram. "The original. And still 84% below its top" |
| 24,5 | Always check a token yourself before anything. | |
| 27,5 | I learned, and I changed my filters. | As duas perguntas novas do filtro |
| 30,5 | Names can be faked. Addresses can't. | A piscada; SEE YOU IN 2027 |

## POR QUE ELE NÃO TERMINA DIZENDO QUE É IMITAÇÃO
Era o pedido, e a leitura provou o contrário (tudo na blockchain da Ink e no site do projeto, 31/12/2026):
- a carteira `0x847be924f282131920cf2acac81a5699e10f6543` criou e é dona do launchpad `0xc9bdd9ae2f2ea48683630408dc2c228e5eddacd4` (21/12, 20:18:44 UTC), que está escrito no código do ooze.ink; às 20:39:51 lançou por ele o $OOZE, o primeiro token dali;
- o CA aparece no site e no canal do Telegram que o site linka;
- os outros 43 foram abertos por outras carteiras. O nome tinha sido anunciado em 18/12, por isso muitos chegaram antes.

Dizer que ele é imitação seria acusar um projeto de verdade de uma coisa que não aconteceu. O que era verdade no puxão de orelha: o token caiu muito, e a Mandy tinha mostrado ele sem conferir o nome nem dizer por que caiu. É isso que ela admite.
**Nunca chamar os outros 43 de golpe:** só se sabe que não são do projeto. **Conferir no dia de postar:** o "84% abaixo do topo" muda com o preço.

## Refazer
1. `data.json`: os 44 endereços e a hora de cada um (`swarm` no `api/_scan_name.cjs`), o preço de cada dez minutos (as trocas do pool), as contas da queda (`api/_scan_fell.cjs`) e as 13 carteiras (`../ooze-video/data.json`).
2. O lugar: `node rec.js still FOLHA.jpg 1.2 5 9` para olhar; `SUB=12 node rec.js part i n BG` para gravar. `film.js` = o espaço e a câmera (o motor é o do `../ooze-video`); `hud.js` = o que está escrito dentro dele.
3. Ela: o motor da série (`out/mandy-series`, `mandy-presents`, `mandy-room`, no branch `claude/brave-wozniak-lb3za0`), com `ACT` = esta pasta e `EVEN=1`: `move.py` em cada gravação, `keys.py 3`, `faces.py gen`, `mend.py`, `film.py part` e `track`. Depois `her.py WORK BG part i n PASTA`, que põe ela na frente e escreve as palavras na hora em que são ouvidas.
4. O som: `mix.py`. Juntar: `../ooze-video/join.sh PASTA mix.wav SAIDA.mp4`.

## O que ensinou
- **Ela na frente do lugar, o tempo todo:** o rosto no meio do quadro em pé, o mapa nos 800 pixels de cima. A luz nela muda com o lugar (roxo da Ink, brasa na multidão, vermelho na queda), e é isso que a cola no cenário.
- **`smile` negativo no `act.py`:** a cara de repouso dela já sorri; para falar sério, de −0,3 a −0,8.
- **Nenhuma fala nova:** a frase que faltava estava dentro de outra. "I was wrong, I learned, and I changed my filters." é do caso 013; o corte é no silêncio dela mesma (`VO` no `act.py`).
- Bordões: "Names can be faked. Addresses can't." e "Let me check this dev's wallet.".
