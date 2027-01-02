# GOOD MORNING: o vlog de bom dia da Mandy, 10 segundos (02/01/2027)

O dono: "Faça aí o vídeo de bom dia da Mandy fazendo vlog de 10 segundos". **Fora do site.** Em inglês, em pé (1008×1792, 30 quadros por segundo, o que o X aceita), 10,0 s, com a voz dela, música e legendas. `NEXORA-Good-Morning.mp4` é a cópia leve; a inteira foi mandada no chat (`NEXORA-Good-Morning.full.mp4`, que o git ignora).
O formato é o do COFFEE FIRST: a Mandy do moletom azul com o celular na mão, bem perto, num lugar de verdade, e a hora na tela.

| Segundo | Onde | O que acontece |
|---|---|---|
| 0,0–1,9 | quarto, 6:58 AM | Ela ainda meio dormindo: "Good morning!" |
| 1,9–5,0 | quarto | A caneca sobe pelo canto. "I've been up since the first block." Ela olha para cima |
| 5,0–8,1 | terraço, 7:12 AM | O celular é jogado para cima e para no terraço, com o sol baixo. Papel RULE OF THE DAY: "check the dev first" |
| 8,1–10,0 | terraço | "Have a good one!" e a piscada com a leve abaixada de cabeça |

- **Nada de token, nada de promessa:** a regra do dia é conferir o dev, e o papel diz "not financial advice".
- **Quatro falas novas** (`lines.py`, `vo/`; duas tomadas de cada, ~45 créditos ao todo). Nenhum bordão: não há motivo na história.
- Música: a estação CHILLHOP do rádio do site a 96 batidas (uma batida = 0,625 s; os cortes caem nas batidas 3, 8 e 13).

## Refazer
O motor é o dos outros vlogs (`../mandy-vlogs/README.md`, branch `claude/gifted-feynman-mg7gm8`): `mandy-presents`, `mandy-series`, `mandy-room`, `mandy-set` do branch `claude/brave-wozniak-lb3za0`, `coffee-first` (os lugares e o `film.patch`) do `claude/relaxed-carson-quqjz7`, `mandy-vlogs` (`vlog.py`, `mix.py`) e esta pasta, todas lado a lado fora do repositório, com um link `mandy-3d` para o kit e `nexora-trio` para `out/nexora-trio`.
1. `PART=face bash out/mandy-3d/setup.sh PASTA`; `pip install bpy OpenEXR numexpr`; as fontes `bc400/bc600/bc700.ttf` (de `out/base-video/fonts`, convertidas) em `NXV_WORK/fonts`.
2. Ambiente: `KIT3` (cópia de `out/mandy-3d`), `NXV_WORK` = `NXV_OUT`, `NXV_VO` (os mp3 de `vo/`), `PIC=b07`, `EVEN=1`, `SITE`, `SERIES`, `ACT` = esta pasta, `PLACES`, `SETS` = `mandy-set`, `SCREEN` = uma imagem para o monitor do quarto.
3. A foto: `prep.py up 0..3 4`, `join`, `src`, `marks.py`. Palavras novas: `phones.py learn cmudict.dict morning been up since block rule day check`.
4. Os lugares (Blender, ~25 min): `places.py room-day|room-sun|room-sign|room-neon|roof SAÍDA.exr .55 48` e `places.py mug mug.png`, do `coffee-first`.
5. Ela: `move.py gm1|gblock2|grule2|gone1 happy:.5,neutral:.5 3`, `move.py silence 16 neutral 4`, `mandy-room/words.py`, `keys.py 4 > KEYS`, `KEYS=… faces.py gen i 4` (175 rostos, poucos minutos), `mend.py base | part i 4 | judge`, `film.py one 1`, `film.py track`, `film.py part i 4`.
6. O filme: `common.py ESTA_PASTA WORK still FOLHA.jpg 0.1 2.5 5.8 9.4` para olhar, `part i 4` para gravar; `mandy-vlogs/mix.py ESTA_PASTA WORK MÚSICAS` (`BPM=96 node out/scan-video/render_station.js CHILLHOP 24 chill96.f32 22` e os sons do site em `sfx/`); `join30.sh`; `python3 scripts/pack_video.py NOME.mp4`.

O céu do terraço é o mesmo do fim de tarde do COFFEE FIRST, clareado no `scene.py` para parecer manhã; as luzinhas continuam acesas.

## Legenda para postar
```
Good morning.

6:58 AM: coffee.
7:12 AM: rule of the day. Check the dev first.

Have a good one.

Not financial advice.

$NEXORA
0xe3dc40f3951b4a4079ec689e6e59e57be2707fd6
```
