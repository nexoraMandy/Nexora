# THIRTEEN WALLETS, ONE TOKEN: o $OOZE e a viagem pelas ligações (31/12/2026)

O dono: "Faça um vídeo desse token… mostrando que o mcap está baixo e tem muitas smart wallets segurando ele no site, e mostre o destaque das wallets, quais tem mais acertos e pnl… crie uma animação em 3d viajando entre as conexões. Use a identidade do site e no final coloque que Nexora tem rede ink com a identidade roxa e desejando feliz ano novo com a Mandy".

`NEXORA-Thirteen-Wallets.mp4`: 36 s, em pé (1008×1792, 30 quadros por segundo, o formato que o X aceita), inglês, com a voz dela. O arquivo daqui é a cópia leve; o inteiro foi mandado no chat. **Fora do site.**

| Segundo | O que acontece |
|---|---|
| 0 | O $OOZE numa bolha de vidro. LOW MARKET CAP, US$ 10,3 mil, 78,7% abaixo do maior preço |
| 3 | As 13 carteiras do mapa que negociaram ele saem de dentro, uma a cada quarto de segundo |
| 7 a 19 | A câmera corre por dentro das ligações e para em quatro: 0x54C7 (melhor nota, 5 de 5), 0xAC5E (×11,7 no $OOZE), 0x8731 (mais acertos, 69 de 91), 0x0EE0 (maior lucro, +US$ 10.260). Cada pontinho é uma operação fechada; aceso = lucro. Entre a 2ª e a 3ª ela passa pelo $WHORL, e entre a 3ª e a 4ª pelo $ARC: são tokens que as duas negociaram de verdade |
| 19 | Doze se apagam: já saíram. Uma linha fica dourada: a de maior lucro ainda segura |
| 23 | O dev nunca vendeu; 30% do supply queimado; e o outro lado: o mercado é fino (US$ 1,0 mil em 24 h) |
| 26,4 | A câmera entra no olho do $OOZE e tudo fica roxo |
| 27 | O estúdio da Mandy em roxo: "Purple for Ink." INK IS ON NEXORA |
| 30 | "Happy New Year! New calendar, same wallets." Fogos, 2027 e a piscada |

## O QUE NÃO SE PODE DIZER (lido na blockchain, bloco 65.250.380 da Ink)
**Das 13 carteiras, só uma ainda segura o $OOZE** (0x0EE0…48E8, 12,3 milhões, ~US$ 198). As outras doze estão com saldo zero. O pedido era "muitas segurando", e o vídeo conta o que aconteceu: treze entraram, doze saíram, uma ficou. A ficha do site dizia 2 segurando na mesma hora: a 0xC7D9…57DD ainda aparecia com o saldo da leitura de 30/12.
Todos os números saem de `data.json` (`data.py` lê de novo o site e a rede). **Conferir no dia de postar:** o preço muda, e o token pode sair da lista.

## Refazer
1. `python3 data.py` (números e fotos). `img/OOZE.jpg` é um quadro do logo animado do projeto, na DEX Screener.
2. O voo: `node rec.js still FOLHA.jpg 1.2 5 9` para olhar; `SUB=12 node rec.js part 0..3 4 PASTA` para gravar (as quatro partes juntas; o que já existe não é feito de novo). `film.js` = o espaço, a câmera e a lente; `hud.js` = as palavras.
3. Ela: o motor é o da série (`out/mandy-series`, `mandy-room`, `mandy-presents`, `mandy-3d`, no branch `claude/brave-wozniak-lb3za0`), com `ACT` = esta pasta e `EVEN=1`; o estúdio são só `st-key` e `st-ring` do `mandy-room/room.py`. Depois `her.py WORK part 0..2 3 PASTA`.
4. O som: `mix.py` (o começo do arquivo diz como tirar a música e os efeitos do site). Juntar: `join.sh PASTA mix.wav SAIDA.mp4`.

## O que ensinou
- **A câmera anda sempre do lado de fora da ligação e olha para o próximo nó antes de passar pelo atual;** sem isso ela virava 73 graus num quadro só. Medir a virada por quadro antes de gravar (`__path(t)` na página) sai mais barato que ver depois.
- Foco e rastro são feitos de amostras; ponto de luz pequeno não pode passar pela lente (vira um dadinho de pontos): estrelas e poeira são vistas do meio dela.
- Quando corre, a lente fecha e as amostras dobram: o rastro sai liso.
- Falas: tudo já estava gravado, menos "Happy New Year!" (`vo/happy.mp3`, 15 letras). Bordões: "Here's what I found.", "The dev never sold." e "He burned everything he kept.".
