# NEXORA, One Hand (28/12/2026)

`NEXORA-One-Hand.mp4`: 25 s, 1920×1080, 60 quadros por segundo, inglês, sem voz, música original e calma. Como a robô viu que uma multidão era uma carteira só.

| Segundos | O que aparece |
|---|---|
| 0–2,9 | +1,593% · A token was flying. |
| 2,9–7,2 | 1,082 wallets in 10 hours. · It looked like a crowd. (um ponto por carteira real) |
| 7,2–10,4 | So the robot asked one thing. Who paid each wallet first? |
| 10,4–15,2 | as linhas chegam: 1,064 of 1,082 paid by the same wallet |
| 15,2–20,7 | One wallet paid 1,064 of them. · Not a crowd. One hand. |
| 20,7–25 | Rejected. $MIM on Ink · NEXORA |

- **Dados** (`data.json`, lidos na blockchain da Ink em 28/12/2026, 09:26 UTC): quem recebeu o $MIM (`0x2002…7746`, "Magic Ink Money") desde o lançamento e quem pagou cada carteira. Preço da DEX Screener.
- **O exemplo não é o $SUMI,** que tinha sido reprovado por engano (ver `CLAUDE.md`). O vídeo não diz de quem é a carteira.
- Refazer: `python3 score.py`, `node rec.js preview 1.6,8.9` (quadros em `$WORK/prev`), `node rec.js video SEM-SOM.mp4` e juntar com o `audio/mix.wav` no ffmpeg. Precisa de `fluidsynth`, `musescore-general-soundfont-small`, `scipy` e `soundfile`. Fonte: Inter (OFL).
