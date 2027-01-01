const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();await Promise.all([['square',1200,1200,1],['banner',1400,100,2]].map(async([s,w,h,d])=>{const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:d});p.on('pageerror',e=>console.log(s,e.message));
await p.goto('file://'+__dirname+'/scene.html?s='+s);await p.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()))});
console.log(s,await p.evaluate(()=>{const r=document.createRange();r.selectNodeContents(document.getElementById('h'));const b=r.getBoundingClientRect();return [b.left,b.right,b.top,b.bottom].map(Math.round)}));
await p.screenshot({path:__dirname+`/w/${s}.png`})}));await b.close()})();
