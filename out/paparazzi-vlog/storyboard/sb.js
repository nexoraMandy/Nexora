const {chromium}=require('playwright'),fs=require('fs');const {execSync}=require('child_process');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:5640,height:4500},deviceScaleFactor:.5});
const city=fs.existsSync('city.jpg')?`<div style="position:absolute;inset:0;background:url(city.jpg) center/cover"></div>`:`<div style="position:absolute;inset:0;background:url(c0.jpg) center/cover"></div>`;
let h=fs.readFileSync('sb.html','utf8').replace(/CITY\)\}/,'CITY)}').replace('const P={};',`const CITY=${JSON.stringify(city)},BC=${process.env.BC||2450};`);fs.writeFileSync('sb2.html',h);
p.on('pageerror',e=>console.log(String(e)));await p.goto('file://'+process.cwd()+'/sb2.html');await p.waitForTimeout(1500);
const H=await p.evaluate(()=>document.body.scrollHeight);await p.setViewportSize({width:5640,height:H});await p.screenshot({path:'sheet.png'});await b.close()})();
