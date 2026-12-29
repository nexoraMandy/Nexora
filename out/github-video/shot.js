const {chromium}=require('playwright');const fs=require('fs');
const B='https://github.com/nexoraMandy/Nexora';
const row=n=>`a[title="${n}"]`;
const P={
home:{w:1280,u:'',r:{pub:'text=/^Public$/',main:'#ref-picker-repos-header-ref-selector-wide, [id^=branch-picker], button:has-text("main")',branches:'a[href$="/branches"]',commits:'a:has-text("618 Commits")',x:'[aria-label*="checks"], [aria-label*="failure"], button:has(.octicon-x)',code:'a:has-text("Code")',actions:'nav a:has-text("Actions")',scripts:row('scripts'),data:row('data'),api:row('api'),assets:row('assets'),out:row('out'),risk:row('risk-intelligence'),wallet:row('wallet-rainbow'),wf:'a[title^="This path"]',claude:row('CLAUDE.md'),index:row('index.html'),readme:row('README.md'),vercel:row('vercel.json'),pkg:row('package.json'),ign:row('.gitignore'),cont:row('CONTINUAR.md'),mapd:row('map_desk.png'),mapi:row('map_iphone.png'),hr:row('home-radar.css'),obs:row('observation-map.css'),rad:row('radar.css'),radj:row('radar.js'),res:row('research-v3.html'),leia:row('LEIA-ME.txt'),rm:'article.markdown-body'}},
scripts:{u:'/tree/main/scripts',H:9000,r:{radar:row('radar'),feat:row('features.py'),map:row('map_canvas.js'),radio:row('radio.py'),files:row('mandy_files.js'),trade:row('trade.py'),build:row('build_site.py')}},
radar:{u:'/tree/main/scripts/radar',r:{hist:row('wallet_history.py'),gate:row('token_gate.py'),dev:row('deep_dev.py')}},
data:{u:'/tree/main/data',H:3200,r:{theses:row('nexora_theses.json'),scores:row('nexora_wallet_scores.json'),radar:row('nexora_token_radar.json')}},
theses:{u:'/blob/main/data/nexora_theses.json',r:{}},
assets:{u:'/tree/main/assets',r:{vo:row('vo'),noir:row('noir'),mandy:row('mandy')}},
api:{u:'/tree/main/api',H:3200,r:{market:row('market.js'),scan:row('scan.js'),chart:row('chart.js'),lib:row('_scan_lib.cjs')}},
wf:{u:'/tree/main/.github/workflows',r:{base:row('radar-base.yml'),quotes:row('radar-quotes.yml'),last:row('tv-round.yml')}},
yml:{u:'/blob/main/.github/workflows/scan-tick.yml',r:{}},
actions:{u:'/actions',r:{}},
risk:{u:'/tree/main/risk-intelligence',H:3200,r:{met:row('METHODOLOGY_V3.md'),pol:row('policy.json'),t1:row('poison.test.cjs'),t2:row('premium.test.cjs')}},
wallet:{u:'/tree/main/wallet-rainbow',r:{entry:row('entry.jsx'),slim:row('slim.mjs')}},
out:{u:'/tree/main/out',r:{suit:row('the-suitcase'),kit:row('fastest-hand')}},
suit:{u:'/tree/main/out/the-suitcase',H:3200,r:{mp4:'a[title$="-en.mp4"]',rot:row('ROTEIRO.md')}},
mp4:{u:'/blob/main/out/the-suitcase/NEXORA-The-Suitcase-en.mp4',r:{dl:'[data-testid="download-raw-button"], a[aria-label*="ownload"], button[aria-label*="ownload"]'}},
commits:{u:'/commits/main',r:{}},
feat:{u:'/blob/main/scripts/features.py',r:{}},
readme:{u:'/blob/main/README.md',r:{}},
readmeraw:{u:'/blob/main/README.md?plain=1',r:{}},
claude:{u:'/blob/main/CLAUDE.md',r:{}},
index:{u:'/blob/main/index.html',r:{}},
cont:{u:'/blob/main/CONTINUAR.md',r:{}},
branches:{u:'/branches',r:{}},
};
(async()=>{const b=await chromium.launch();const keys=process.argv[2]?process.argv[2].split(','):Object.keys(P);const out=fs.existsSync('rects.json')?JSON.parse(fs.readFileSync('rects.json')):{};
let i=0;await Promise.all([0,1,2,3].map(async()=>{while(i<keys.length){const k=keys[i++],o=P[k];const c=await b.newContext({viewport:{width:o.w||1000,height:1400},deviceScaleFactor:3,colorScheme:'light',locale:'pt-BR',timezoneId:'America/Sao_Paulo'});const p=await c.newPage();
try{const r=await p.goto(B+o.u,{waitUntil:'domcontentloaded',timeout:30000});await p.waitForTimeout(3000);const R={};
for(const [n,s] of Object.entries(o.r)){const bb=await p.evaluate(n=>0,0).then(async()=>{for(const l of await p.locator(s).all()){const x=await l.boundingBox();if(x&&x.width>2&&x.height>2)return x}return null});R[n]=bb&&[bb.x,bb.y,bb.width,bb.height].map(v=>+v.toFixed(1))}
const h=await p.evaluate(()=>document.documentElement.scrollHeight);const H=Math.min(h,2600);const T=[];for(let y=2600,n=1;y<Math.min(h,o.H||0);y+=2600,n++){const th=Math.min(h-y,2600);await p.screenshot({path:'shots/'+k+'_'+n+'.png',clip:{x:0,y,width:1000,height:th},fullPage:true});T.push([y,th])}
await p.screenshot({path:'shots/'+k+'.png',clip:{x:0,y:0,width:o.w||1000,height:H},fullPage:true});out[k]={w:o.w||1000,T,h:H,r:R,full:h};console.log(k,r.status(),h,Object.entries(R).filter(x=>!x[1]).map(x=>x[0]).join())}catch(e){console.log(k,'ERR',e.message.slice(0,140))}await c.close()}}));fs.writeFileSync('rects.json',JSON.stringify(out));await b.close()})();
