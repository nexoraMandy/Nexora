# HOW I SCORE A WALLET: o vídeo que explica a nota das carteiras (01/01/2027)

O dono: "estão me pedindo aqui um vídeo para esclarecer como que funciona a pontuação das wallets. Não precisa ser 100% técnico, nem expor algo que seja para roubar minha fórmula… formato 3D, mostrando as carteiras sendo analisadas… um pouco da Mandy, um pouco do site, elas entrando, saindo, mostrando o grupo de wallet sendo formado… faz algo bem completo". Depois de ver o desenho das cenas: "Faz o vídeo do jeito que tá".

`NEXORA-How-I-Score-A-Wallet.mp4`: 77,5 s, em pé (1008×1792, 30 quadros por segundo), inglês, com a voz dela. O arquivo daqui é a cópia leve; o inteiro foi mandado no chat. **Fora do site.**

| Segundo | O que ela diz | O que se vê |
|---|---|---|
| 0 | These ten wallets made nine hundred and fifty thousand dollars in thirty days. And none of them is on my map. | Dez carteiras de vidro e a soma do lucro delas |
| 7,5 | You keep asking how I score a wallet. So, here's every wallet I read. Almost seven thousand. Let's find something interesting. | A Mandy na frente das 6.996 (a bolinha de cada uma tem a cor da rede) |
| 15 | I open one, and I look at every trade it closed. Here's what I found. It won. It lost. The losses stay on the record. | A câmera mergulha e abre a `0xF7B8…483A`: 44 posições fechadas, 27 no lucro e 17 no prejuízo |
| 24 | Then, five questions. The same five for everybody. | DID IT CLOSE? · DID IT PAY? · DOES IT REPEAT? · WAS IT EARLY? · HOW DOES IT LOSE? |
| 37,5 | The answers go in. A score comes out. How much does each one weigh? Oh, that part is mine. | A caixa fechada, a nota 77,1, e ela pisca |
| 44,5 | Now, back to the ten. Great scores. All of them. But look at the second they buy. Same token. Same second. All ten. That's not ten signals. It's one. | As notas das dez (84,5 a 88,4; a nº 1 do mapa tem 85,9). O relógio anda até 08:16:32 UTC de 25/12 e as dez compram juntas |
| 57 | Whoever is left, I check one by one. Sixty nine wallets. This is the map. | 6.996 › 135 › 69, e as 69 pousam no mapa de verdade do site, num telefone |
| 65,5 | And nobody has a fixed chair. Go quiet, and you're out. Prove it, and you're in. | 54 ativas e 15 fora por enquanto; uma sai (estava em 4º, 3 dias parada), outra entra (30/12, hoje a nº 1) |
| 72 | A score is a record. Not a promise. | A Mandy e o nome |

## O que o vídeo não diz
- Nenhum peso, corte, mínimo ou conta; nem quantas compras juntas fazem um grupo.
- De quem são as dez carteiras: endereço não é pessoa. Só que elas se movem juntas (em três tokens, as dez compraram no mesmo segundo).
- Nada que convide a copiar uma carteira: seguir as compras delas deu prejuízo na nossa medição. NOT A BUY SIGNAL fica no pé o tempo todo.

**Conferir no dia de postar:** os números são das leituras de 30/12 e 01/01 (escrito no pé da tela). `python3 data.py check` lê de novo sem mexer no arquivo do filme, mostra os números de agora e para se algo que o vídeo diz deixar de ser verdade. A lista anda de hora em hora: o filme diz 54 ativas e 15 fora; 50 minutos depois já eram 52 e 17.

## Refazer
1. `python3 data.py` → `data.json`. `seats.json`, `site-empty.webp` e `site-full.webp` = a página do site num iPhone, sem e com as bolhas, e onde cada bolha está.
2. O lugar: `node rec.js still FOLHA.jpg 1.2 5 …` para olhar; `SUB=8 node rec.js place i 3 PLACE` (três ao mesmo tempo, ~15 min). `film.js` = tudo o que se vê (`__frame`) e o que está escrito (`__hud`).
3. Ela: o motor da série (`out/mandy-series`, `mandy-presents`, `mandy-room`, no branch `claude/brave-wozniak-lb3za0`), com `ACT` = esta pasta, `PIC=b07` e `EVEN=1`: `move.py` em cada gravação, `keys.py 6`, `faces.py gen`, `mend.py base` e `part`, `film.py track` e `part`. Depois `python3 her.py WORK PLACE part i n HER`.
4. As palavras por cima: `node rec.js words i n FINAL PLACE HER` (as legendas acendem na hora em que cada palavra é ouvida, `heard.json`).
5. O som: `python3 mix.py AUDIO` (a estação DEEP HOUSE do site a 120 batidas por minuto, os ruídos do site e a voz). Juntar: `../ooze-video/join.sh FINAL AUDIO/mix.wav NOME.mp4` (com `-crf 20` no lugar de 16: 35 MB em vez de 104, sem diferença que se veja).
6. O desenho das cenas que ele aprovou: `node rec.js board PASTA 1 2 3 4 5 6 7 8` → `node sheet.js PASTA FOLHA.jpg`.

## O que ensinou
- **Três passadas separadas: lugar, ela, palavras.** Trocar uma legenda ou um número não pede gravar de novo nem o lugar nem ela.
- **A luz dos lados pintava o maxilar dela de roxo e verde:** o vão entre o cabelo e o ombro contava como borda. `whole()` no `her.py` fecha o vão só para a luz. A forma fechada tem de ser um pouco menor que ela e passar por baixo: só preenchendo o vão sobrava uma emenda fina, e a mancha voltava em alguns quadros. Vale copiar para todo filme com ela na frente de um lugar colorido.
- **A lista curta de rostos basta** (`keys.py 6`: 227 no lugar de 525): o resto o `mend.py` preenche, e a boca continua certa.
- Ela aparece só em três momentos, sempre em close (uns 17 segundos); no resto, só a voz.
- Bordões: "Let's find something interesting." e "Here's what I found.". As 24 falas novas são só em inglês.
