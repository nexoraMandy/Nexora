// The real cards and the map, from the published site, four times their size:   HTTPS_PROXY=… node cap.js FOLDER      then   python3 assets.py FOLDER
// The Base and Ink tokens are on the map only with a quote of the moment, so a local copy of the page does not do. Ask for few things at a time: the firewall of the site answers a crowd with a challenge page.
const {chromium}=require('playwright');process.chdir(process.argv[2]);const go={proxy:process.env.HTTPS_PROXY?{server:process.env.HTTPS_PROXY}:undefined};
// the cards of the token, tab by tab
const cards=async()=>{const b=await chromium.launch(go);const c=await b.newContext({viewport:{width:390,height:1100},deviceScaleFactor:4,isMobile:true,hasTouch:true,locale:'en-US'});
const st=p=>p.addStyleTag({content:'#nxap,.nxap,[id^=nxap]{visibility:hidden!important}'});
const P=await c.newPage();const p=P;
const one=async()=>{await p.goto('https://nexorapons.app/t/0x0337f759e33609bcc488aa0ebaec8c8409827ab8');await p.waitForSelector('.fig',{timeout:60000,state:'attached'});await p.waitForTimeout(12000);await p.addStyleTag({content:'#nxap{display:none!important}'});
const fig=await p.evaluate(()=>{const r=document.querySelector('.fig').getBoundingClientRect();return [r.x,r.y,r.width,r.height]});console.log('fig',fig);
await p.screenshot({path:'c-tokmap.png',clip:{x:13,y:66,width:364,height:640}});
const tab=async t=>{await p.locator('button',{hasText:new RegExp('^'+t)}).first().tap();await p.waitForTimeout(1300)};
const shot=async(i,f)=>{const l=p.locator('#nxth .cd').nth(i);await l.screenshot({path:f})};
const head=async f=>{const r=await p.evaluate(()=>{const b=[...document.querySelectorAll('button')].find(x=>/^THESIS/.test(x.textContent.trim())).parentElement.getBoundingClientRect();return {x:b.x,y:b.y,width:b.width,height:b.height}});console.log(f,r);await p.screenshot({path:f,clip:r})};
await tab('THESIS');await head('h-thesis.png');for(let i=0;i<3;i++){await p.evaluate(i=>{const d=document.querySelector('#nxth .deck');d.style.scrollBehavior='auto';d.scrollLeft=i*325},i);await p.waitForTimeout(900);await shot(i,`c-th${i+1}.png`)}
await tab('DEV');await head('h-dev.png');await shot(0,'c-dev1.png');await shot(1,'c-dev2.png');const rows=await p.evaluate(()=>{const c=document.querySelectorAll('#nxth .cd')[1],q=c.getBoundingClientRect();return [...c.querySelectorAll('li')].map(l=>{const r=l.getBoundingClientRect();return [r.y-q.y,r.height]})});console.log('rows',JSON.stringify(rows));
await p.addStyleTag({content:'#nxth .cd li{visibility:hidden!important} #nxth .cd li *{visibility:hidden!important} #nxth .cd ul:before,#nxth .cd li:before,#nxth .cd li:after{visibility:hidden!important}'});await shot(1,'c-dev2-0.png');
await tab('CALLS');await head('h-calls.png');await shot(0,'c-call.png');console.log('stp',await p.evaluate(()=>{const c=document.querySelector('#nxth .cd'),q=c.getBoundingClientRect(),r=c.querySelector('.stp').getBoundingClientRect();return [r.x-q.x,r.y-q.y,r.width,r.height]}));await p.addStyleTag({content:'#nxth .stp{visibility:hidden!important}'});await shot(0,'c-call-0.png');
await tab('RED FLAG');await head('h-flag.png');await shot(0,'c-flag.png')};
await one();await b.close()};
// the whole map, and where each bubble is
const map=async()=>{const b=await chromium.launch(go);const c=await b.newContext({viewport:{width:390,height:1000},deviceScaleFactor:4,isMobile:true,hasTouch:true,locale:'en-US'});const p=await c.newPage();
const r=await p.goto('https://nexorapons.app/#tokens');console.log(r.status());await p.waitForSelector('.fig',{timeout:60000,state:'attached'});await p.waitForTimeout(12000);
await p.evaluate(()=>{const l=[...document.querySelectorAll('button,a')].find(x=>/^TOKENS$/i.test(x.textContent.trim()));l&&l.click()});await p.waitForTimeout(3500);await p.addStyleTag({content:'#nxap{display:none!important}'});await p.waitForTimeout(800);
const f=await p.evaluate(()=>{const r=document.querySelector('.fig').getBoundingClientRect();return [r.x,r.y,r.width,r.height]});
const g=await p.evaluate(()=>[...document.querySelectorAll('#nodes g')].filter(g=>getComputedStyle(g).display!='none'&&/\$/.test(g.textContent)).map(g=>{const c=g.querySelector('circle')||g,r=c.getBoundingClientRect();return [g.textContent.trim().split(/\s/)[0],r.x+r.width/2,r.y+r.height/2,r.width]}));
await p.screenshot({path:'map66.png',clip:{x:f[0],y:f[1],width:f[2],height:f[3]}});require('fs').writeFileSync('map66.json',JSON.stringify({f,g}));console.log(f,g.length,JSON.stringify(g.find(x=>x[0]=='$ROUTER')));
await b.close()};
cards().then(map);
