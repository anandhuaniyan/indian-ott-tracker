const fs=require('fs'),path=require('path'),assert=require('assert/strict');
const {chromium}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {server,fixture,openFarm,report}=require('./farmstead_browser_qa.cjs');
const out=path.resolve(__dirname,'../tmp/farmstead-final-quality-20261015'),results=[];
async function sample(page,label,action){
 const pending=page.evaluate(()=>new Promise(resolve=>{let last,maxAnimations=0;const intervals=[];function frame(t){if(last!==undefined)intervals.push(t-last);last=t;maxAnimations=Math.max(maxAnimations,document.getAnimations().filter(a=>a.playState==='running').length);if(intervals.length<90)requestAnimationFrame(frame);else resolve({intervals,maxAnimations});}requestAnimationFrame(frame);}));
 await action();const data=await pending,sorted=data.intervals.slice().sort((a,b)=>a-b);assert.ok(data.maxAnimations>0,`${label}: transition was not observed`);results.push({label,...data,medianMs:sorted[45],p95Ms:sorted[85],maxMs:sorted.at(-1)});
}
async function main(){let browser,context,cdp;await new Promise((r,j)=>{server.once('error',j);server.listen(5345,'127.0.0.1',r);});try{
 browser=await chromium.launch({channel:'msedge',headless:true});context=await browser.newContext({hasTouch:true,viewport:{width:390,height:844}});await fixture(context);const page=await context.newPage();page.on('pageerror',e=>report.errors.push(e.message));page.on('console',m=>{if(m.type()==='error')report.errors.push(m.text());});page.on('response',r=>{if(r.status()>=400)report.httpErrors.push(r.status());});await openFarm(page);await page.locator('.farm-contracts article button').first().tap();cdp=await context.newCDPSession(page);await cdp.send('Emulation.setCPUThrottlingRate',{rate:4});
 await sample(page,'planting',()=>page.locator('[data-plot="0"]').tap());
 await sample(page,'watering / growth',()=>page.getByRole('button',{name:'Grow field →'}).tap());
 await page.getByRole('button',{name:'Grow field →'}).tap();await page.waitForTimeout(1400);
 await sample(page,'harvest / reward collection',()=>page.locator('[data-plot="0"]').tap());
 for(const i of [1,2])await page.locator(`[data-plot="${i}"]`).tap();for(let i=0;i<2;i++)await page.getByRole('button',{name:'Grow field →'}).tap();await page.locator('[data-plot="1"]').tap();await page.waitForTimeout(1400);
 await sample(page,'contract completion',()=>page.locator('[data-plot="2"]').tap());await page.getByRole('heading',{name:'Harvest worth celebrating'}).waitFor();
 assert.deepEqual(report.errors,[]);assert.deepEqual(report.httpErrors,[]);assert.deepEqual(report.unexpectedRequests,[]);
 }finally{if(cdp)await cdp.detach();if(context)await context.close();if(browser)await browser.close();await new Promise(r=>server.close(r));fs.mkdirSync(out,{recursive:true});fs.writeFileSync(path.join(out,'active-animation-results.json'),JSON.stringify({environment:'Headless Windows Edge, 390x844, 4x CPU throttle; not physical-device certification',results,errors:report.errors,httpErrors:report.httpErrors,unexpectedRequests:report.unexpectedRequests},null,2));}}
main().catch(e=>{console.error(e);process.exitCode=1;});
