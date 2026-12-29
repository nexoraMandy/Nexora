# THE LAST SHOW: como refazer

Filme de fechamento do caso 013 (75,4 s, 1920×1080, 30 quadros por segundo, inglês). O roteiro cena por cena: `ROTEIRO.md`. `NEXORA-The-Last-Show-en.mp4` é a versão compactada; a inteira vai para o dono e não entra no repositório.

- **`music.py`** é a música nova, THE LAST WALTZ: uma caixinha de música feita aqui, lâmina por lâmina, e instrumentos gravados de verdade (`band.py`, `stage.py`; `NXV_BAND`). A corda acaba no meio de um compasso, e a última nota só vem com o letreiro.
- **`film.js`** é o filme. Reaproveita os robôs e o teatro de `../strings-attached` (`robots.js`, `house.js`), as luvas de `../the-suitcase/theatre.js`, a pasta e as moedas de `../fastest-hand/table.js` e a Mandy de `../mandy-3d`. Novos aqui: a lâmpada do palco (`Gh`), os robôs caídos (`fallen`), a plateia que bate palma na batida (`auditorium`), o ingresso (`Tk`) e a queda em cadeia.
- **`acting.py`** é a atuação do rosto; **`say.py`** e `vo/`, as falas gravadas (duas tomadas de cada; ~200 letras no total); **`tinvoice.py`**, as vozes de lata (sem custo).

```
. env.sh                                   # como em ../mandy-3d/README.md: NXV_OV, NXV_MODELS, NODE_PATH
NXV_WORK=<rostos> BENCH=<poses> ./faces.sh          # ~15 min, três processos de 3 GB. Nunca junto com o render
NXV_WORK=<rostos> BENCH=<poses> NXV_VO=vo python3 acting.py sync      # a boca contra cada letra; `mouth` no lugar de `sync` mede abertura, dentes e brilho com as falas deste filme
NXV_WORK=<filme> python3 tinvoice.py && python3 lines.py && NXV_BAND=<band> python3 music.py && python3 mix.py
NXV_WORK=<filme> OVER=<poses> ./sheet.sh folha.jpg 3.5,12.95,41.8167        # quadros soltos; cena com ela: segundos (n + .5) / 30
NXV_WORK=<filme> OVER=<poses> ./render.sh 4          # 45 pedaços
NXV_WORK=<filme> node rec.js join && python3 ../../scripts/pack_video.py NEXORA-The-Last-Show-en.mp4
```

`<filme>/tex` é um link para `<rostos>/tex`, e `<filme>/skin.png` para o de lá.

**O que ensinou:** conferir o pico do som no arquivo pronto, não só na mixagem (a compressão do áudio criou um de −0,1 dB no tombo dos robôs, e `-aac_coder fast` resolveu); num grupo de robôs `lamp` escurece o robô inteiro, não só o olho; numa poltrona vazia o assento fica em pé, e é ali que cabe um ingresso; quatro geradores de rosto ao mesmo tempo não cabem na memória quando outra coisa roda junto (são três agora, e o `faces.sh` para se um deles morrer).
