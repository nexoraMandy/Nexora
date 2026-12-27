# NEXORA signals on Altcoinist (27/12/2026)

Pedido do dono: "Quero um vídeo curto de 10 segundos para as pessoas entrarem no altcoinist pelo meu link já que lá vou mandar sinais".
`NEXORA-Signals-On-Altcoinist-10s-en.mp4`: 10 s, 1920×1080, 60 qps, em inglês, sem voz. 120 por minuto: uma batida = 0,5 s.

| Segundo | O que aparece |
|---|---|
| 0 | THE NEXT SIGNAL → DROPS HERE. Uma luz verde cai |
| 2 | a luz bate no chão e vira o logo do Altcoinist em 3D (`inside Telegram, open to everyone`) |
| 4 | um celular: THE TOKEN. THE MARKET CAP. ON THE RECORD. |
| 6,5 | a Mandy do site (clipe `invite`): JOIN WITH MY LINK, LINK IN THIS POST ↓ e o QR code do link. Fica até o último quadro |

- **O link** é o de indicação que já está no site (`BOTS` em `scripts/trade.py`); o `prep.py` lê de lá e faz o QR. Trocou o link: rodar tudo de novo. A tela diz `Referral link`.
- **O que o vídeo afirma** vem de altcoinist.com/faq (lido em 27/12/2026): qualquer um entra, sem convite; um Scan marca o token e grava o market cap daquele momento, no histórico público de quem postou. Nada sobre lucro.
- **A tela do celular é desenho nosso,** com `$TOKEN` e o valor escondido: não é uma foto do app nem um sinal de verdade.
- **Som:** estações SYNTHWAVE e TECHNO (só o bumbo) do rádio do site e os efeitos do site; −14 LUFS.
- A legenda do post está em `LEGENDA.md`.

```
export NXV_WORK=PASTA
python3 prep.py; python3 mix.py            # QR, Mandy a 60 qps, som (pip: opencv-python-headless scipy soundfile segno pillow)
node rec.js preview 0.5,3,6,9.9            # quadros soltos em PASTA/prev
node rec.js video 4                        # o vídeo (~5 min com 4 núcleos)
```
