# A SÉRIE DA MANDY: um episódio novo é uma pasta (30/12/2026)

O dono: "Aprimore a boca dela e todo o resto e faça 3 vídeos com essa identidade sobre assuntos diversos". A identidade é a de `../mandy-room` (o quarto branco e azul, o estúdio que muda de cor, o filtro FILME VIVO) e a de `../mandy-bumper` (o corte seco). **Fora do site.** Em inglês, em pé (1080×1920), 60 quadros por segundo, com a voz dela e legendas.

| Episódio | Assunto | O que acontece |
|---|---|---|
| `asked/` YOU ASKED (25 s) | ela | Seis perguntas em papel e seis respostas. A cor preferida pinta o quarto inteiro, o encontro perfeito é no MANDY FILES, e "are you real?" ela responde só com os olhos |
| `names/` THE NAME GAME (21 s) | segurança | Nove tokens se chamam Nexora. De olhos fechados não dá para saber qual é o nosso; pelo endereço dá. Termina com o CA inteiro |
| `inout/` IN OR OUT (20 s) | o filtro | Cinco devs, uma carteira cada: o que ela fez decide. Parede vermelha ou verde |
| `bot/` MANDY ON TELEGRAM (70 s) | o bot | O que acontece antes, durante e depois de um sinal, com o celular e o site de verdade (`bot/README.md`) |

Os vídeos daqui (`pronto/`) são as cópias leves; os inteiros foram mandados no chat e se refazem com `join.sh`. **Nenhuma fala foi gravada para os três primeiros:** todas já estavam no site (0 crédito); o do bot tem 16 novas.

Bordões: YOU ASKED leva "Low lights, slow bass, nothing to worry about." e "Red flag: the dev sold."; THE NAME GAME, "Names can be faked. Addresses can't." e "Happy hunting, detective."; IN OR OUT, "He burned everything he kept.", "The dev sold through a side wallet. Out." e "The dev never sold. Not one cent."

## O que melhorou nela (vale para todo episódio novo: `V3 = 1` no `act.py`, que o `base.py` já põe)
- **A boca segue os sons, não as letras** (`../mandy-presents/phones.py`): "welcome", "to" e "room" arredondam o lábio; M, B e P fecham; F e V encostam. Palavra nova: `phones.py learn DICIONARIO palavra …` (o CMU, `cmudict.dict`); se ela faltar, a cena não roda.
- **Um jogo de dentes só**, o dela, preso ao crânio (`../mandy-presents/mend.py` e `teeth.png`): antes eles mudavam 17% de um quadro para o outro, agora 2 a 4%. O risco preto no canto da boca saiu.
- **O resto:** sombra do queixo e do cabelo no pescoço, pescoço mais curto, sem a linha clara na gola, dobras no moletom, fios soltos, e o azul do moletom não estoura mais na luz (`her`, em `common.py`).
- **Metade dos rostos, o mesmo filme:** `faces.py gen i 4 2` faz um sim, um não, e o `mend.py` calcula os do meio.

## O que é de todos
- `common.py`: os lugares (`room`, `studio`, `files`, `card` preta, `page` branca), a luz nela (`her`), o filtro (`film`), as legendas (`words`), os papéis (`sticker`), o carimbo (`stamp`), a bolha com um nome (`bubble`, `burst`), o confete.
- `fast.py`: a luz nela e o filtro, as mesmas contas, mais rápidas (`SLOW=1` desenha pelo caminho antigo, para comparar: diferença de no máximo 3 em 255).
- `base.py`: o que todo `act.py` divide. `eyes=[(de, até, 'lr')]` fecha os olhos, um ou os dois.
- `mix.py` + `sound.py` de cada um: uma música do rádio do site a 120 batidas (DEEP HOUSE, AKU AKU BEAT, TECHNO), onde ela abafa, para ou troca; só os sons do site.
- `facts.json`: de onde vem cada coisa escrita na tela, com a transação.

## REGRAS QUE FICARAM
- O papel cobre o pescoço e o peito: a pessoa olha o rosto, que é o que se mexe.
- O papel nunca encosta na boca: no corte para mais perto ele desce, e o rosto sobe (`CAM` com o rosto em ~740).
- Papel que entra num corte já entra inteiro, nunca transparente; nada cai na frente de um endereço.
- No primeiro quadro ela está de olhos abertos: é a capa do vídeo.
- Um corte para mais perto (`CAM`, dois tempos quase iguais) no meio de uma fala, sempre numa batida.
- Token mostrado leva a red flag dele no próprio papel, a data da leitura e "not advice". **Conferir as listas ao vivo no dia de postar.**
- Token com o mesmo nome não é "cópia" nem "falso": alguns são mais velhos que o nosso. Só se diz que não são nossos.
- "He locked tokens" só com a trava lida na blockchain: contrato, quantidade e até quando (no $TGRD ela acabava dois dias depois, e por isso ele ficou de fora).

## Refazer
`KIT3`, `NXV_WORK`, `NXV_VO`, `PIC`… como em `../mandy-presents/README.md`, com `ACT=out/mandy-series/EPISÓDIO`. Para cada foto (`b07`, `b04`, `b05`):
1. `../mandy-3d/move.py FALA happy:.5,neutral:.5 3` (o rosto que a voz pede), `../mandy-room/words.py` (legendas).
2. `faces.py gen 0..3 4 2` (3 GB cada programa e mais ainda ao abrir: numa máquina de 16 GB, quatro sozinhos ou três com o resto do trabalho ao lado; passando disso o sistema mata um deles, e é só rodar de novo, porque ele continua de onde parou), `mend.py base`, `mend.py part 0..3 4`, `mend.py judge`.
3. `film.py part 0..3 4`, `film.py track`.
4. `common.py EPISÓDIO WORK still FOLHA.jpg 0.5 3 9`, `common.py EPISÓDIO WORK part 0..3 4`; `mix.py EPISÓDIO WORK MUSICAS`; `join.sh WORK pronto/NOME.mp4`; `python3 ../../scripts/pack_video.py pronto/NOME.mp4`.
