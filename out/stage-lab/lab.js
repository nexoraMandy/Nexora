// node lab.js spec.json : the real page (index.html of the repository, served here) with a rendered plate behind her; all shots at once
const {chromium}=require('playwright');const fs=require('fs');const spec=JSON.parse(fs.readFileSync(process.argv[2]));
const uri=f=>'data:image/'+(f.endsWith('webp')?'webp':f.endsWith('jpg')?'jpeg':'png')+';base64,'+fs.readFileSync(f).toString('base64');
function put(o){const de=document.documentElement,st=document.createElement('style');st.textContent=`
#scene .nxbg,#nxstg,#dust{display:none!important}#mandy::before,#mandy .m-p::before,#mandy .m-p::after,#mandy .m-in::after,#mandy .m-in::before{display:none!important}
#mandy .m-p{transform:none!important}
#mandy .m-in{animation:nxbr 4.4s ease-in-out infinite!important;transform-origin:45% 98.4%;scale:${o.sc};translate:${o.tx}px ${o.ty}px}@keyframes nxbr{50%{transform:scaleY(1.004)}}
html #mandy picture img,html #mandy.lit picture img,html #mandy.tok picture img{filter:none!important}
#nxpl{position:absolute;max-width:none!important;width:auto;height:auto;object-fit:fill!important;will-change:auto!important}
#scene{background:${o.bg}}#nxsc{position:absolute;inset:0;background:linear-gradient(90deg,transparent var(--lw),rgba(3,5,13,.82) calc(var(--lw) + 40px)),linear-gradient(90deg,rgba(3,5,13,${o.scr}) 0,rgba(3,5,13,${o.scr*.55}) 200px,rgba(3,5,13,0) 330px),linear-gradient(180deg,rgba(3,5,13,.72),rgba(3,5,13,0) 34%)}
html.nxbg #vig{opacity:.35!important}#grain{opacity:0!important}`;document.head.appendChild(st);
const im=document.querySelector('#mimg');im.parentNode.querySelectorAll('source').forEach(e=>e.remove());im.src=o.fig;im.removeAttribute('srcset');
const pl=new Image();pl.id='nxpl';pl.src=o.plate;const sc=document.getElementById('scene');sc.appendChild(pl);const s2=document.createElement('div');s2.id='nxsc';sc.appendChild(s2);
const fit=()=>{const r=im.getBoundingClientRect(),k=r.height/1100;const[x0,x1,y0,y1]=o.win;pl.style.left=r.left+x0*k+'px';pl.style.top=r.top+y0*k+'px';pl.style.width=(x1-x0)*k+'px';pl.style.height=(y1-y0)*k+'px';return{k,l:r.left,t:r.top,b:r.bottom}};
return Promise.all([im.decode(),pl.decode()]).then(()=>new Promise(r=>setTimeout(()=>r(fit()),200)))}
(async()=>{const b=await chromium.launch();async function one(s){const c=await b.newContext({viewport:{width:s.w||1440,height:s.h||900},deviceScaleFactor:s.d||1,locale:'pt-BR'});const p=await c.newPage();p.on('pageerror',e=>console.log(s.out,'ERR',e.message));
if(s.live)await p.route('**/api/**',r=>{const u=new URL(r.request().url()),f='live/'+u.pathname.split('/').pop()+(u.search?'.q':'')+'.json';fs.existsSync(f)?r.fulfill({path:f,contentType:'application/json'}):r.fulfill({status:404,body:''})});
await p.addInitScript(()=>{localStorage.setItem('nx_fx2','high');localStorage.setItem('nx_lang','pt')});await p.goto('http://127.0.0.1:8765/index.html');await p.waitForTimeout(1000);await p.keyboard.press('Enter');
await p.waitForFunction(()=>!document.documentElement.classList.contains('intro-on'),{timeout:20000});await p.waitForTimeout(s.wait||3000);
if(s.plate)console.log(s.out,JSON.stringify(await p.evaluate(put,{sc:s.sc||.92,tx:s.tx??-8,ty:s.ty??-40,scr:s.scr??.55,bg:s.bg||'#03050d',win:s.win,plate:uri(s.plate),fig:uri(s.fig)})));
await p.waitForTimeout(500);await p.screenshot({path:s.out,clip:s.clip});await c.close()}
const q=[...spec];await Promise.all([0,1,2,3].map(async()=>{while(q.length){const s=q.shift();await one(s).catch(e=>console.log('FAIL',s.out,e.message))}}));await b.close()})();
