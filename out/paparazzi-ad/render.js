const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();await Promise.all((process.argv[2]?process.argv.slice(2):['A1','B1','C1','A2','B2','C2']).map(async s=>{const q=s[1]=='1',p=await b.newPage({viewport:q?{width:1200,height:1200}:{width:1400,height:100},deviceScaleFactor:q?1:2});p.on('pageerror',e=>console.log(s,e.message));
await p.goto('file://'+__dirname+'/scene.html?s='+s);await p.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()))});
console.log(s,await p.evaluate(()=>{const r=document.createRange();r.selectNodeContents(document.getElementById('h'));const b=r.getBoundingClientRect();return [b.left,b.right,b.top,b.bottom].map(Math.round)}));
await p.screenshot({path:__dirname+`/w/${s}.png`})}));await b.close()})();
