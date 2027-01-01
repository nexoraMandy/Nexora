// WORK: her pictures in h/ (../README.md), the captures of the site, the fonts (node_modules).   node rec.js WORK still SHEET_FOLDER t t …      node rec.js WORK part i n      → WORK/v/0000.jpg (thirty a second, even numbers of sixty)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');const [,,WK,cmd,...A]=process.argv;
(async()=>{for(const f of ['stage.html','stage.js'])fs.copyFileSync(path.join(__dirname,f),path.join(WK,f));const b=await chromium.launch({args:['--allow-file-access-from-files']}),p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('error',String(e).slice(0,300)));await p.goto('file://'+path.resolve(WK)+'/stage.html');
const have=fs.readdirSync(WK+'/h').filter(f=>/^\d+\.jpg$/.test(f)).map(f=>+f.slice(0,-4));await p.evaluate(([c,h])=>__load(c,h),[JSON.parse(fs.readFileSync(path.join(__dirname,'../caps.json'))),process.env.NEAR?have:null]);
const shot=async(t,f)=>{await p.evaluate(t=>__frame(t),t);await p.screenshot({path:f+'.tmp.jpg',type:'jpeg',quality:95});fs.renameSync(f+'.tmp.jpg',f)};
if(cmd==='still'){const o=A.shift();fs.mkdirSync(o,{recursive:true});for(const t of A)await shot(+t,`${o}/${(+t).toFixed(2).padStart(5,'0')}.jpg`).catch(e=>console.log(t,e.message.slice(0,160)))}
else{const[i,n]=A.map(Number);fs.mkdirSync(WK+'/v',{recursive:true});for(let f=2*i;f<64*60;f+=2*n){const g=`${WK}/v/${String(f).padStart(4,'0')}.jpg`;if(!fs.existsSync(g))await shot(f/60,g)}}
await b.close()})().catch(e=>{console.log(e.message.slice(0,300));process.exit(1)});
