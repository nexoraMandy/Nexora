const {chromium}=require('playwright');const L=process.argv.slice(2);
(async()=>{const b=await chromium.launch();await Promise.all(L.map(async s=>{const p=await b.newPage({viewport:{width:1200,height:630},deviceScaleFactor:2});p.on('pageerror',e=>console.log(s,e.message));
await p.goto('file://'+__dirname+'/scene.html?s='+s);await p.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode().catch(e=>console.log(i.src))))});await p.waitForTimeout(400);await p.screenshot({path:__dirname+`/r_${s}.png`})}));await b.close()})();
