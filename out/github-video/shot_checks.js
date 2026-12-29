const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:1000,height:900},deviceScaleFactor:3,colorScheme:'light',locale:'pt-BR'});const p=await c.newPage();
await p.goto('https://github.com/nexoraMandy/Nexora/commits/main',{waitUntil:'domcontentloaded'});await p.waitForTimeout(3000);
const l=p.getByText(/^\s*\d \/ \d\s*$/);console.log(await l.count());await l.nth(1).click({timeout:6000}).catch(e=>console.log(e.message.slice(0,200)));await p.waitForTimeout(2500);await p.screenshot({path:'shots/checks.png'});
const bb=await p.locator('[role=dialog]').first().boundingBox({timeout:3000}).catch(()=>null);console.log(JSON.stringify(bb));await b.close()})();
