// node sheet.js FOLDER OUT.jpg   → the eight scenes in one image, with what each one is, in Portuguese, for the owner
const {chromium} = require('playwright'), fs = require('fs'), [, , D, OUT] = process.argv, F = f => 'data:font/woff2;base64,' + fs.readFileSync(__dirname + '/../base-video/fonts/' + f).toString('base64');
const C = [
  ['0 a 6 s', 'O gancho', 'Dez carteiras ganharam US$ 951 mil em 30 dias. Nenhuma está no nosso mapa. Por quê?'],
  ['6 a 13 s', 'A Mandy na frente de tudo', 'Atrás dela, as 6.996 carteiras que o robô leu, cada bolinha uma carteira de verdade.'],
  ['13 a 21 s', 'A câmera entra numa carteira', 'Cada bolinha é uma compra que ela já vendeu: verde ganhou, vermelha perdeu. As perdas contam.'],
  ['21 a 33 s', 'As cinco perguntas', 'Vendeu mesmo? Valeu a pena? Repete? Chegou cedo? Como ela perde? Só a pergunta, nunca o peso.'],
  ['33 a 39 s', 'A caixa fechada', 'As respostas entram, a nota sai. O quanto cada uma vale fica lá dentro: “essa parte é minha”.'],
  ['39 a 49 s', 'A resposta do gancho', 'As dez compram o mesmo token no mesmo segundo. Nota ótima, mas é um movimento só: fora.'],
  ['49 a 58 s', 'O grupo se forma', 'Quem sobrou voa e vira o mapa do site, no celular. A carteira que a gente abriu está lá, na 6.'],
  ['58 a 70 s', 'Entrando e saindo', 'Uma apaga e sai, outra entra. A Mandy fecha: a nota é um histórico, não uma promessa.'],
];
(async () => {
  const B = await chromium.launch(), p = await B.newPage({viewport: {width: 1600, height: 1000}});
  await p.setContent(`<style>@font-face{font-family:BC;font-weight:400;src:url(${F('bc400.woff2')})}@font-face{font-family:BC;font-weight:700;src:url(${F('bc700.woff2')})}@font-face{font-family:BC;font-weight:300;src:url(${F('bc300.woff2')})}
  body{margin:0;background:#070b1c;color:#fff;font-family:BC;padding:56px 50px 40px;width:1500px}h1{font:300 76px/1 BC;letter-spacing:.02em;margin:0 0 10px}h2{font:400 38px/1.3 BC;color:#a9b8ea;margin:0 0 44px}
  .g{display:grid;grid-template-columns:1fr 1fr;gap:56px 44px}.c img{width:100%;display:block;border-radius:26px}.c div{display:flex;align-items:baseline;gap:18px;margin:22px 4px 6px}.c b{font:700 50px/1.05 BC}.c i{font:400 34px BC;color:#f2c869;font-style:normal;margin-left:auto;white-space:nowrap}.c u{font:700 50px BC;color:#f2c869;text-decoration:none}.c p{font:400 40px/1.28 BC;color:#cdd7f6;margin:0 4px}</style>
  <h1>Como a Mandy dá nota a uma carteira</h1><h2>Oito cenas, uns 70 segundos. O texto de dentro do vídeo é em inglês.</h2><div class="g">${C.map(([t, a, b], i) => `<div class="c"><img src="data:image/png;base64,${fs.readFileSync(`${D}/${i + 1}.png`).toString('base64')}"><div><u>${i + 1}</u><b>${a}</b><i>${t}</i></div><p>${b}</p></div>`).join('')}</div>`);
  await p.evaluate(() => document.fonts.ready); await p.screenshot({path: OUT, fullPage: true, type: 'jpeg', quality: 88}); await B.close();
})();
