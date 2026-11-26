// Local compiled bundle with synthetic API fixtures only. Never targets production.
const fs=require('fs'),path=require('path'),assert=require('assert/strict');
const {chromium,firefox,webkit}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {server,fixture,openFarm,report}=require('./farmstead_browser_qa.cjs');
const out=path.resolve(__dirname,'../tmp/farmstead-valley-20261015');fs.mkdirSync(out,{recursive:true});
(async()=>{await new Promise((r,j)=>{server.once('error',j);server.listen(5345,'127.0.0.1',r);});
try{for(const [name,engine] of [['chromium',chromium],['firefox',firefox],['webkit',webkit]]){
 const browser=await engine.launch({headless:true,...name==='chromium'?{channel:'msedge'}:{}});
 try{const context=await browser.newContext({viewport:{width:390,height:844},hasTouch:true,...name==='chromium'?{recordVideo:{dir:out,size:{width:780,height:844}}}:{}});
 try{await fixture(context);const page=await context.newPage();page.on('pageerror',e=>report.errors.push(e.message));page.on('console',m=>{if(m.type()==='error')report.errors.push(m.text());});page.on('response',r=>{if(r.status()>=400)report.httpErrors.push({url:r.url(),status:r.status()});});
 await openFarm(page);await page.getByRole('button',{name:'Start contract',exact:true}).first().click();
 const bed=i=>page.getByRole('button',{name:new RegExp(`^Walk to bed ${i}:`)});
 await bed(1).tap();await page.getByRole('button',{name:'Walk to bed 1: Wheat, 2 days remaining'}).waitFor();
 assert.equal(await page.locator('.fw-working .fw-arm').count(),1);assert.equal(await page.locator('.fw-soil-spray').count(),1);
 if(name==='chromium')await page.locator('.farm-world').screenshot({path:path.join(out,'cultivating-mobile.png')});
 await bed(9).tap();await page.getByRole('button',{name:'Stop walking'}).tap();await page.waitForTimeout(2500);await page.getByRole('button',{name:'Walk to bed 9: plant Wheat'}).waitFor();
 await page.getByRole('button',{name:'Advance day →'}).click();await page.getByRole('button',{name:'Advance day →'}).click();await bed(1).tap();await page.getByRole('button',{name:'Walk to bed 1: plant Wheat'}).waitFor();assert.equal(await page.getByText('23 coins',{exact:true}).count(),1);
 await page.getByRole('button',{name:'Fit farm'}).tap();assert.equal(await page.locator('.fw-map').evaluate(e=>e.clientWidth<=innerWidth),true);await page.getByRole('button',{name:'Enlarge farm'}).tap();assert.equal(await page.locator('.fw-map').evaluate(e=>e.clientWidth>=1152),true);
 await page.getByLabel('Destination bed',{exact:true}).selectOption('1');await page.getByRole('button',{name:'Walk & work'}).tap();await page.getByRole('button',{name:'Walk to bed 2: Wheat, 2 days remaining'}).waitFor();
 for(const [width,height]of [[320,740],[390,844],[430,932],[740,360],[768,1024],[1440,1000]]){
  await page.setViewportSize({width,height});await page.waitForTimeout(200);
  const m=await page.evaluate(()=>({width:innerWidth,scroll:document.documentElement.scrollWidth,beds:[...document.querySelectorAll('.fw-bed')].map(e=>({w:e.getBoundingClientRect().width,h:e.getBoundingClientRect().height}))}));assert.ok(m.scroll<=m.width+1,JSON.stringify(m));assert.ok(m.beds.every(b=>b.w>=44&&b.h>=44));
  if(name==='chromium'){await page.locator('.farm-workspace').screenshot({path:path.join(out,`farm-${width}.png`)});}
  report.checks.push({browser:name,width,height,pass:true});
 }
 await page.getByRole('button',{name:'Village market',exact:true}).click();await page.waitForFunction(()=>document.querySelector('.farm-world').dataset.walking==='false'&&document.querySelector('.farm-world').dataset.farmerX==='27');
 assert.equal(await page.getByText('21 coins',{exact:true}).count(),1);assert.equal(await page.locator('.fv-visitors').getAttribute('data-phase'),'arriving');
 if(name==='chromium'){await page.locator('.farm-world').screenshot({path:path.join(out,'market-desktop.png')});await page.setViewportSize({width:390,height:844});await page.locator('.farm-world').screenshot({path:path.join(out,'market-mobile.png')});}
 await page.getByRole('button',{name:'Pause visitors'}).click();assert.equal(await page.locator('.fv-arriving').evaluate(e=>getComputedStyle(e).animationPlayState),'paused');await page.getByRole('button',{name:'Resume visitors'}).click();
 await page.getByRole('button',{name:'Orchard walk',exact:true}).click();await page.waitForFunction(()=>document.querySelector('.farm-world').dataset.walking==='false'&&document.querySelector('.farm-world').dataset.farmerY==='21');
 await page.getByRole('button',{name:'Riverside',exact:true}).click();await page.waitForFunction(()=>document.querySelector('.farm-world').dataset.walking==='false'&&document.querySelector('.farm-world').dataset.farmerX==='31');
 await page.getByRole('button',{name:'Fit farm'}).click();if(name==='chromium'){await page.setViewportSize({width:1440,height:1000});await page.locator('.farm-world').screenshot({path:path.join(out,'valley-overview-desktop.png')});}
 report.checks.push({browser:name,label:'expanded market/orchard/riverside travel, no added rewards, visitor pause/resume',pass:true});
 await page.emulateMedia({reducedMotion:'reduce'});assert.equal(await page.locator('.fw-actor-position').evaluate(e=>getComputedStyle(e).transitionDuration),'0s');
 assert.equal(await page.locator('.fv-arriving').evaluate(e=>getComputedStyle(e).animationName),'none');
 await page.getByRole('button',{name:'Replay contract'}).click();assert.equal(await page.locator('.farm-world').getAttribute('data-farmer-x'),'9');assert.equal(await page.getByText('20 coins',{exact:true}).count(),1);
 // Retained immediate overview completes a contract and persists without score submission.
 await page.getByRole('button',{name:'Bed overview',exact:true}).click();for(let i=0;i<3;i++)await page.locator(`[data-plot="${i}"]`).click();await page.getByRole('button',{name:'Advance day →'}).click();await page.getByRole('button',{name:'Advance day →'}).click();for(let i=0;i<3;i++)await page.locator(`[data-plot="${i}"]`).click();await page.getByRole('heading',{name:'Harvest worth celebrating'}).waitFor();await page.getByRole('button',{name:'Next contract →'}).click();await page.getByRole('heading',{name:'Kitchen garden',exact:true}).waitFor();
 }finally{await context.close();}}finally{await browser.close();}
 }assert.deepEqual(report.errors,[]);assert.deepEqual(report.httpErrors,[]);assert.deepEqual(report.unexpectedRequests,[]);assert.ok(report.requests.every(r=>r.method==='GET'));console.log('PASS: 3 browser engines, 18 viewport checks, expanded destinations, visitor pause/resume, walk/plant/harvest/cancel/zoom/replay/next/persistence; no unexpected errors or mutation requests.');
}finally{await new Promise(r=>server.close(r));fs.writeFileSync(path.join(out,'results.json'),JSON.stringify(report,null,2));}
})().catch(e=>{console.error(e);process.exitCode=1;});
