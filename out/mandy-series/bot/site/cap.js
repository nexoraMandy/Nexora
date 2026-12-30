const {chromium}=require('playwright');
const S='0xa27fcf47e2fbf82c342f10ce57de7dee3c6bcccc',Q='0x480400115cd265dea4f2e692537dcc3dc6378c27',K='0xc9ac8abb30a5b390433df02f285bb771fb2fcccc';
(async()=>{const b=await chromium.launch();
 const one=async(n,url,fn)=>{const c=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:3,isMobile:true,hasTouch:true,locale:'en-US',userAgent:'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1'});const p=await c.newPage();try{await p.goto(url,{waitUntil:'domcontentloaded',timeout:45000});await p.waitForTimeout(5500);await fn(p,n)}catch(e){console.log(n,String(e).slice(0,200))}await c.close()};
 const shot=(p,n)=>p.screenshot({path:`cap/${n}.png`});
 const tab=async(p,t)=>{await p.evaluate(t=>{const e=[...document.querySelectorAll('button')].find(x=>x.innerText.trim()===t&&x.offsetWidth);e&&e.click()},t);await p.waitForTimeout(3500)};
 await Promise.all([
  one('q',`https://nexorapons.app/t/${Q}`,async(p)=>{await tab(p,'PRICE');await shot(p,'q_price');await tab(p,'ALL');await shot(p,'q_all');await tab(p,'THESIS');await shot(p,'q_thesis');await tab(p,'RED FLAG');await shot(p,'q_flag')}),
  one('s',`https://nexorapons.app/t/${S}`,async(p)=>{await tab(p,'PRICE');await shot(p,'s_price');await tab(p,'ALL');await shot(p,'s_all');await tab(p,'RED FLAG');await shot(p,'s_flag')}),
  one('home',`https://nexorapons.app/`,async(p)=>{await p.touchscreen.tap(195,600);await p.waitForTimeout(4500);await tab(p,'TOKENS');await shot(p,'tokens');await p.evaluate(()=>{const e=[...document.querySelectorAll('button,a,[role=tab]')].filter(x=>/^REJECTED/i.test(x.innerText.trim())&&x.offsetWidth);console.log(e.length);e[0]&&e[0].click()});await p.waitForTimeout(3500);await shot(p,'rej');await p.mouse.wheel(0,900);await p.waitForTimeout(1500);await shot(p,'list')})]);
 await b.close()})()
