# THE HOUSE — o leilão em que a casa dá os lances (em preparação desde 29/12/2026)

Pedido do dono: "vamos fazer um novo video, mude a musica se preciso, video bem sincronizado, antes de mostrar o video completo me mostre em 10 segundos a mandy falando". O tema foi proposto aqui; o filme inteiro só depois do OK dele.

**A ideia:** um leilão em que todas as mãos sobem. A Mandy segue as mangas e descobre que quem dá os lances é a própria casa: o filtro ROBÔS DA CASA (`HOUSE_BOTS`, no site desde 29/12/2026), o contrato que lançou o token e ele mesmo faz a maior parte das negociações.

`NEXORA-The-House-10s.mp4`: os primeiros dez segundos, em inglês, 1920×1080, 30 quadros por segundo.

| Segundo | O que acontece |
|---|---|
| 0,5 a 4 | uma mão com plaquinha sobe em cada batida; ela olha a sala. "So many hands in the air. Everybody wants this token." |
| 5 | corte. Os olhos descem por uma manga, e a harpa desce junto. "Then I followed the sleeves." |
| 7 | corte, mais perto. Na palavra "house" todas as plaquinhas viram e dizem HOUSE. "The house was bidding against itself." |
| 9,5 | o martelo: as luzes da sala se apagam, e ela pisca um olho com o sorriso de canto |

## O tempo
120 batidas por minuto: uma batida = meio segundo = 15 quadros. Os cortes, as mãos (`HANDS` no `roomset.js`, a mesma lista do `music.py`), "wants", "token", "sleeves", "house" e o martelo caem numa batida.

| Arquivo | O que é |
|---|---|
| `say.py`, `vo/` | a fala, uma gravação só com as quatro frases (três tomadas; usada a 1). `open1.letters.json`: as letras com a hora certa (o ouvido automático achou o "E" de "Everybody" 0,16 s atrasado, e a boca abria duas vezes) |
| `acting.py`, `faces.sh`, `lines.py` | a atuação, os rostos, o segundo de cada palavra |
| `auction.js`, `roomset.js` | as plaquinhas nas luvas, as mangas que somem no escuro, a parede; quando e onde cada mão sobe |
| `film.js`, `film.html` | as cenas. A sala atrás dela é desenhada em 3D a cada quadro e passada por uma lente aberta (`plate()` do `gfx.js`) |
| `plate.js`, `plate.html` | a bancada da sala, nítida e sem ela: `PAGE=plate.html node rec.js preview 1.2,8.2` |
| `music.py`, `band.py`, `stage.py` | a música nova, GOING, GOING, em ré menor, com instrumentos gravados de verdade (CC0; `NXV_BAND`), numa sala pequena calculada |
| `mix.py` | a música, a voz, a harpa da piscada e os ruídos feitos aqui (madeira, pano, martelo) |
| `rec.js`, `cut.json`, `render.sh` | a gravação em pedaços |

## Refazer
O ambiente é o de `../mandy-3d` (o `README.md` de lá). `python3 acting.py takes`, `./faces.sh`, `python3 acting.py sync`, `python3 lines.py`, `python3 music.py`, `python3 mix.py`, `./render.sh 4`, `NAME=NEXORA-The-House-10s node rec.js join`.

## O que ensinou
- **Frases da mesma gravação:** a janela de cada uma (o último par em `VO`) tem de começar um pouco antes da primeira letra dela e acabar antes da próxima frase; senão a boca de uma puxa a da outra. O `sync.py` acusa "before" e "after" quando a frase seguinte vem em menos de meio segundo: conferir o número, não só o aviso.
- **Close com chapéu:** cabeça a 0 ou 1 grau e a câmera um pouco mais baixa. Com 5 graus a aba esconde os olhos, e a piscada não aparece.
- **Número em objeto fora de foco:** letra grossa e lisa (Barlow 800). Na Limelight, desfocada, só sobravam os dois traços finos.

## O arquivo que fica aqui
`NEXORA-The-House-10s.mp4` está compactado (regra do dono, 29/12/2026: vídeo novo entra no repositório compactado ao máximo). O de qualidade total vai para ele no chat e sai do `rec.js join`; depois:
`ffmpeg -i ENTRADA.mp4 -c:v libx264 -preset veryslow -crf 30 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart SAIDA.mp4`

## Já consertado para o filme inteiro, não aparece nos dez segundos
A plaquinha do canto esquerdo (a 8) sobe branca, com o reflexo da lâmpada em cima do número. O material dela agora é fosco (`auction.js`): os números aparecem desde que a mão sobe.
