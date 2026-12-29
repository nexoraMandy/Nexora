# $STAFFA (29/12/2026)
48 s, 1920×1080, 60 quadros por segundo, inglês, sem voz, 120 BPM. Pedido do dono, depois do vídeo dos que mais subiram: "Faz um só do staf, veja mais da tese e tudo mais".

O mundo é o do projeto: Staffa é uma ilha da Escócia feita de colunas de basalto, e o logo deles são três delas. Tudo aqui são essas colunas, em 3D, nas três cores do logo.

| Batida (0,5 s) | O que acontece |
|---|---|
| 0 a 14 | a moeda pula de coluna em coluna, uma por batida: o preço de verdade, do achado (US$ 21 mil) ao topo (US$ 103 mil, +391%) |
| 14 a 25 | a tese: um token com um cofre de ETH embaixo; para onde vai a taxa de cada 100 ETH negociados |
| 25 a 41 | o preço cai 45% · And the floor? · o piso, coluna por coluna: 154 leituras, nenhuma queda |
| 41 a 49 | o tamanho de verdade: o preço é 78 vezes o piso, e no meio não há nada segurando |
| 49 a 57 | travar (o que cada pagamento de 8 em 8 horas deu) ou queimar e levar 95% da parte no piso |
| 57 a 69 | o dev, visto de cima (cada peça é 0,25% do supply): comprou 11,5%, queimou 6,3%, recomprou 2,4%, vendeu zero; 7,5% estão hoje em seis carteiras |
| 69 a 77 | o que pode dar errado, nas palavras do próprio projeto |
| 77 a 96 | a NEXORA achou 3 h 27 min depois do lançamento · a página do token e a carta · o nome |

- **Todos os números saem do `data.py`** (`data/film.json`, 29/12, 00:02 UTC): preço da DEX Screener e da GeckoTerminal; o resto, lido na blockchain da Base. Nada foi digitado no `film.js`, menos as taxas e os riscos, que são do site do projeto (staffaohm.com).
- **O piso** = ETH no cofre ÷ tokens em circulação, perguntado ao contrato de meia em meia hora desde que ele existe. É a promessa principal do projeto, e se confirmou.
- **O dev nunca vendeu**, mas passou 6,8% do supply para três carteiras, e uma delas passou 2,4% para outras duas, novas e sem ETH (a última às 23:11 UTC de 28/12). Nenhuma vendeu até a leitura. O vídeo mostra isso e diz "Worth keeping an eye on". Endereço não é pessoa: não se diz de quem são. São as mesmas seis que o robô da Base já segue, também sem venda. O `data.py` avisa (`SOLD?`) se algum desses tokens for para um contrato.
- **Valor de mercado:** o da DEX Screener, que desconta o que foi queimado (é o mesmo que o site mostra). Multiplicar o preço por 1 bilhão dá 7% a mais.
- `world.js`: as colunas, o mar, a moeda e os cristais de ETH (three.js, o de `../nexora-cinco/w10-apple/vendor`), pintados sem placa de vídeo. `film.js`: tudo calculado a partir do tempo.
- `score.py`: a música, com um som de pedra afinada. Da batida 32,5 em diante cada nota é o piso daquela hora; na queda, ela desce os degraus que tinha subido.
- Refazer: `python3 data.py`, `python3 card.py`, `NXV_WORK=PASTA node site.js rec sth` (e `srf`, `spr`), `node render_sfx.js swoosh tick token wallet chime`, `python3 score.py`, `node rec.js preview 8,23,40`, `node rec.js video 0 180` … em pedaços, quatro ao mesmo tempo, `node rec.js join SAIDA.mp4`.
