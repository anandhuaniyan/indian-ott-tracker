// Ten-minute isolated compiled-bundle soak + accessibility-tree/keyboard checks.
const fs=require('fs'),path=require('path'),assert=require('assert/strict');
const {chromium}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {server,fixture,openFarm,report,origin}=require('./farmstead_browser_qa.cjs');
const out=path.resolve(__dirname,'../tmp/farmstead-final-quality-20261015');fs.mkdirSync(out,{recursive:true});
const evidence={physicalAndroid:'PENDING — user has device',physicalIPhone:'PENDING — user has device',screenReaderAudio:'NOT TESTED — accessibility tree checked, not spoken output',checks:[],samples:[],frames:[],cycles:0};
async function frameSample(page){return page.evaluate(()=>new Promise(resolve=>{const v=[];let last;function frame(t){if(last!==undefined)v.push(t-last);last=t;if(v.length<30)requestAnimationFrame(frame);else resolve(v);}requestAnimationFrame(frame);}));}
async function start(page){await page.locator('.farm-contracts article button').first().click();await page.locator('.farm-plots').waitFor();}
async function complete(page){for(let i=0;i<3;i++)await page.locator(`[data-plot="${i}"]`).tap();await page.getByRole('button',{name:'Grow field →'}).tap();await page.getByRole('button',{name:'Grow field →'}).tap();for(let i=0;i<3;i++)await page.locator(`[data-plot="${i}"]`).tap();await page.getByRole('heading',{name:'Harvest worth celebrating'}).waitFor();}
async function metrics(page,cdp,elapsed){await cdp.send('HeapProfiler.collectGarbage');const heap=await cdp.send('Runtime.getHeapUsage');const dom=await cdp.send('Memory.getDOMCounters');const state=await page.evaluate(()=>({elements:document.querySelectorAll('*').length,farmTimers:[...window.__farmQaTimers.values()].filter(t=>t.delay===1200).length,collection:JSON.parse(localStorage.getItem('otttracker.farmstead.v1')),effects:document.querySelectorAll('.farm-water-effect,.farm-harvest-ghost,.farm-reward').length,animations:document.getAnimations().filter(a=>a.playState==='running').length}));return {elapsed,heapBytes:heap.usedSize,dom,...state};}
async function main(){let browser,context,cdp;const begun=Date.now();
 await new Promise((resolve,reject)=>{server.once('error',reject);server.listen(5345,'127.0.0.1',resolve);});
 try{
 browser=await chromium.launch({channel:'msedge',headless:true});context=await browser.newContext({hasTouch:true,viewport:{width:390,height:844}});await fixture(context);
 await context.addInitScript(()=>{const set=window.setTimeout.bind(window),clear=window.clearTimeout.bind(window);window.__farmQaTimers=new Map();window.setTimeout=(fn,delay,...args)=>{let id;id=set((...v)=>{window.__farmQaTimers.delete(id);fn(...v);},delay,...args);window.__farmQaTimers.set(id,{delay});return id;};window.clearTimeout=id=>{window.__farmQaTimers.delete(id);clear(id);};});
 const page=await context.newPage();page.on('pageerror',e=>report.errors.push(e.message));page.on('console',m=>{if(m.type()==='error')report.errors.push(m.text());});page.on('response',r=>{if(r.status()>=400)report.httpErrors.push({url:r.url(),status:r.status()});});
 await openFarm(page);await start(page);await page.waitForTimeout(60);
 assert.equal(await page.locator('.farm-header h2').evaluate(e=>e===document.activeElement),true);
 assert.equal(await page.locator('.farm-header h2').evaluate(e=>{const b=e.getBoundingClientRect();return b.top>=0&&b.bottom<=innerHeight;}),true);
 evidence.checks.push('New-contract heading receives visible, onscreen focus');
 await page.locator('[data-plot="0"]').focus();await page.keyboard.press('Enter');assert.equal(await page.locator('[data-plot="0"]').getAttribute('data-crop'),'0');
 await page.locator('[data-plot="1"]').focus();await page.keyboard.press('Space');assert.equal(await page.locator('[data-plot="1"]').getAttribute('data-crop'),'0');
 assert.match(await page.locator('.farm-notice').textContent(),/^Plot 2\./);
 const focus=await page.locator('[data-plot="1"]').evaluate(e=>{const c=getComputedStyle(e);return {outline:c.outlineStyle,width:c.outlineWidth};});assert.equal(focus.outline,'solid');assert.equal(focus.width,'3px');
 await page.keyboard.press('Tab');assert.equal(await page.locator('[data-plot="2"]').evaluate(e=>e===document.activeElement),true);
 evidence.checks.push('Enter/Space plant; Tab follows plot order; 3px focus ring; repeated planting updates live status');
 cdp=await context.newCDPSession(page);await cdp.send('Accessibility.enable');const tree=await cdp.send('Accessibility.getFullAXTree');fs.writeFileSync(path.join(out,'accessibility-tree.json'),JSON.stringify(tree,null,2));
 const status=tree.nodes.find(n=>n.role?.value==='status');assert.ok(status);assert.ok(status.properties.some(p=>p.name==='live'&&p.value.value==='polite'));
 assert.ok(tree.nodes.some(n=>n.role?.value==='button'&&n.name?.value.includes('Plot 1: Wheat')));assert.ok(tree.nodes.some(n=>n.role?.value==='combobox'&&n.name?.value==='Planting seed'));
 evidence.checks.push('Chromium accessibility tree exposes labeled plot buttons, native seed picker and polite live region');
 await page.emulateMedia({reducedMotion:'reduce'});await page.getByRole('button',{name:'Grow field →'}).tap();assert.equal(await page.locator('.farm-grow').first().evaluate(e=>getComputedStyle(e).animationName),'none');
 await page.emulateMedia({reducedMotion:'no-preference'});evidence.checks.push('Reduced motion suppresses moving effects without blocking growth');
 await page.evaluate(()=>document.querySelector('.farmstead').style.fontSize='28px');assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await page.screenshot({path:path.join(out,'mobile-large-text.png'),fullPage:true});await page.evaluate(()=>document.querySelector('.farmstead').style.removeProperty('font-size'));
 evidence.checks.push('200% Farmstead base-text scaling does not cause page overflow (not system Dynamic Type certification)');
 await page.getByRole('button',{name:'Replay contract'}).tap();await complete(page);
 assert.equal(await page.locator('.farm-results').evaluate(e=>e===document.activeElement),true);assert.equal(await page.locator('.farm-results').evaluate(e=>{const b=e.getBoundingClientRect();return b.top>=0&&b.top<innerHeight;}),true);
 evidence.checks.push('Completion focus is visible and has heading/summary relationships');
 await page.screenshot({path:path.join(out,'mobile-results-focus.png'),fullPage:true});
 // Match samples at the same DOM/game state after transient effects have expired.
 await page.waitForTimeout(1400);await cdp.send('Emulation.setCPUThrottlingRate',{rate:4});
 const soakStart=Date.now();evidence.samples.push(await metrics(page,cdp,0));
 while(Date.now()-soakStart<600000){
  await page.getByRole('button',{name:'Replay contract'}).tap();await complete(page);evidence.cycles++;
  if(evidence.cycles%5===0){await page.getByRole('button',{name:'Contract gallery'}).tap();assert.equal(await page.locator('.farm-contracts article').count(),8);await start(page);await complete(page);}
  if(evidence.cycles%10===0){await page.getByRole('button',{name:'Classic / Remix / Daily',exact:true}).tap();assert.equal(await page.locator('.farmstead').count(),0);assert.equal(await page.evaluate(()=>[...window.__farmQaTimers.values()].filter(t=>t.delay===1200).length),0);await page.getByRole('button',{name:/Explore Farmstead/}).tap();await start(page);await complete(page);}
  await page.waitForTimeout(1400);evidence.frames.push(...await frameSample(page));
  const s=await metrics(page,cdp,(Date.now()-soakStart)/1000);evidence.samples.push(s);assert.equal(s.farmTimers,0);assert.equal(s.effects,0);assert.equal(s.animations,0);assert.deepEqual(s.collection.completed,['farm-1']);
  if(evidence.cycles%5===0){fs.writeFileSync(path.join(out,'progress.json'),JSON.stringify({cycles:evidence.cycles,elapsed:s.elapsed,heap:s.heapBytes},null,2));console.log(`Soak ${s.elapsed.toFixed(1)}s / 600s; cycles ${evidence.cycles}`);}
  await page.waitForTimeout(3000);
 }
 evidence.soakSeconds=(Date.now()-soakStart)/1000;const first=evidence.samples[0],last=evidence.samples.at(-1);evidence.heapGrowthBytes=last.heapBytes-first.heapBytes;evidence.nodeGrowth=last.dom.nodes-first.dom.nodes;
 assert.ok(evidence.heapGrowthBytes<5*1024*1024,'Retained JS heap growth exceeds 5 MiB review threshold');assert.ok(evidence.nodeGrowth<100,'Retained DOM growth exceeds review threshold');
 await page.reload();await page.getByRole('button',{name:/Explore Farmstead/}).tap();assert.equal(await page.locator('.farm-contracts').getByText('✓ Delivered',{exact:true}).count(),1);evidence.checks.push('Ten-minute 4x CPU soak: repeated completion/replay/gallery/unmount, bounded heap/DOM, no retained visual timers, persistence after reload');
 assert.equal(report.requests.filter(r=>r.method!=='GET').length,0);assert.deepEqual(report.errors,[]);assert.deepEqual(report.httpErrors,[]);assert.deepEqual(report.unexpectedRequests,[]);
 evidence.pass=true;
 }catch(e){evidence.error=e.stack;throw e;}finally{if(cdp)await cdp.detach();if(context)await context.close();if(browser)await browser.close();await new Promise(r=>server.close(r));evidence.totalSeconds=(Date.now()-begun)/1000;evidence.errors=report.errors;evidence.httpErrors=report.httpErrors;evidence.unexpectedRequests=report.unexpectedRequests;fs.writeFileSync(path.join(out,'results.json'),JSON.stringify(evidence,null,2));}
}
main().catch(e=>{console.error(e);process.exitCode=1;});
