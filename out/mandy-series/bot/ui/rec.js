// the layer of the phone, the filters and the charts: one PNG with alpha a picture.   node rec.js WORK still SHEET_FOLDER t t …      node rec.js WORK part i n [from to]
// WORK/ui: the fonts, the captures (cap.js), glassb.png, prices.json; WORK/pip/NNNN.jpg: her face for the round messages (../scene.py)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');const [,,WK,cmd,...A]=process.argv,FPS=60;
(async()=>{const ui=path.resolve(WK,'ui');for(const f of ['stage.html','stage.js'])fs.copyFileSync(path.join(__dirname,f),path.join(ui,f));const b=await chromium.launch({args:['--allow-file-access-from-files']}),p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.log('error',String(e).slice(0,300))});await p.goto('file://'+ui+'/stage.html');await p.evaluate(q=>{self.PIP='../pip/';return __load(q)},JSON.parse(fs.readFileSync(ui+'/prices.json')));const T=await p.evaluate(()=>__times);
 const shot=async(t,f)=>{await p.evaluate(t=>__frame(t),t);await p.screenshot({path:f+'.tmp.png',omitBackground:true});fs.renameSync(f+'.tmp.png',f)};
 if(cmd==='still'){const o=A.shift();fs.mkdirSync(o,{recursive:true});for(const t of A)await shot(+t,`${o}/${(+t).toFixed(2)}.png`)}
 else{const [i,n,a=0,z=67]=A.map(Number);fs.mkdirSync(WK+'/ov',{recursive:true});for(let f=i;f<67*FPS;f+=n){if(f<a*FPS-1e-6||f>=z*FPS-1e-6)continue;const g=`${WK}/ov/${String(f).padStart(4,'0')}.png`;if(!fs.existsSync(g))await shot(f/FPS,g)}}
 await b.close()})()
