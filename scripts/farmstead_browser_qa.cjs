// Local compiled-bundle QA only. No API backend, Docker or production connections.
const fs=require('fs'),path=require('path'),http=require('http'),assert=require('assert/strict'),crypto=require('crypto');
const {chromium,webkit,firefox}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root=path.resolve(__dirname,'..'),dir=path.join(root,'tmp/farmstead-polish-20261015'),before=process.argv.includes('--before'),extras=process.argv.includes('--extras');
const dist=path.join(root,before?'tmp/farmstead-20261015/dist':'tmp/farmstead-polish-20261015/dist'),origin='http://127.0.0.1:5345';
fs.mkdirSync(dir,{recursive:true});
function manifest(){const result={};function walk(d){for(const e of fs.readdirSync(d,{withFileTypes:true})){const p=path.join(d,e.name);if(e.isDirectory())walk(p);else result[path.relative(root,p).replaceAll('\\','/')]=crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');}}walk(path.join(root,'frontend/src'));walk(path.join(root,'frontend/public/games'));return result;}
if(process.argv.includes('--baseline')){fs.writeFileSync(path.join(dir,'source-before.json'),JSON.stringify(manifest(),null,2));process.exit(0);}
const report={checks:[],errors:[],httpErrors:[],unexpectedRequests:[],requests:[],fixtureNotes:['API responses are synthetic; no backend is connected. Existing Google Fonts CSS is replaced by empty fixture CSS; screenshots use system fallback fonts.'],physicalDevices:'PENDING'};
const server=http.createServer((req,res)=>{let p=path.join(dist,decodeURIComponent(req.url.split('?')[0]));if(!p.startsWith(dist+path.sep)){res.writeHead(403).end();return;}if(!fs.existsSync(p)||fs.statSync(p).isDirectory())p=path.join(dist,'index.html');res.setHeader('Content-Type',({'.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.png':'image/png','.html':'text/html'})[path.extname(p)]||'application/octet-stream');fs.createReadStream(p).pipe(res);});
async function fixture(context){
 await context.route('**/*',async r=>{const req=r.request(),url=new URL(req.url());if(url.origin==='https://fonts.googleapis.com'&&url.pathname==='/css2')return r.fulfill({status:200,contentType:'text/css',body:'/* Offline QA: system fallback fonts */'});if(url.origin!==origin){report.unexpectedRequests.push(req.url());return r.abort();}if(!url.pathname.startsWith('/api/'))return r.continue();report.requests.push({method:req.method(),path:url.pathname});let body;
 if(url.pathname.endsWith('/leaderboard'))body={leaders:[]};
 else if(url.pathname.endsWith('/session'))body={can_submit:true,session_token:'FAKE-LOCAL-TOKEN'};
 else if(url.pathname.endsWith('/score')){const score=JSON.parse(req.postData()).score;report.requests[report.requests.length-1].score=score;body={score,personal_best:0,leaders:[]};}
 else if(url.pathname.endsWith('/me'))body=url.pathname.includes('/games/')?{personal_best:0}:{id:999,username:'Local QA',is_admin:false};
 else if(url.pathname==='/api/v1/public/settings')body={};
 else {report.unexpectedRequests.push(url.pathname);body={};}
 await r.fulfill({status:200,contentType:'application/json',body:JSON.stringify(body)});
 });
 await context.addInitScript(()=>localStorage.setItem('ott-consent',JSON.stringify({necessary:true,analytics:false,advertising:false})));
}
async function openFarm(page){await page.goto(origin+'/games/farm-build');await page.getByRole('button',{name:/Explore Farmstead/}).click();await page.locator('.farm-contracts').waitFor();}
async function shot(page,name){await page.waitForTimeout(750);await page.screenshot({path:path.join(dir,name+'.png'),fullPage:true});if(name.startsWith('after-playing')){await page.locator('.farm-workspace').screenshot({path:path.join(dir,name+'-detail.png')});if(name.includes('390'))await page.locator('.farm-field').screenshot({path:path.join(dir,'after-mobile-field.png')});}}
async function main(){await new Promise((resolve,reject)=>{server.once('error',reject);server.listen(5345,'127.0.0.1',resolve);});let browser,context;
 try{
 browser=await chromium.launch({channel:'msedge',headless:true});context=await browser.newContext({viewport:{width:1440,height:1000},hasTouch:true,...extras?{recordVideo:{dir:path.join(dir,'recordings'),size:{width:1280,height:900}}}:{}});await fixture(context);const page=await context.newPage();page.on('pageerror',e=>report.errors.push(e.message));page.on('console',m=>{if(m.type()==='error')report.errors.push(m.text());});page.on('response',r=>{if(r.status()>=400)report.httpErrors.push({url:r.url(),status:r.status()});});
 await openFarm(page);await page.getByRole('button',{name:'Start contract',exact:true}).first().click();await page.getByRole('button',{name:'Plot 1: empty, plant selected seed'}).click();await page.getByRole('button',{name:'Advance day →'}).click();
 if(before){await shot(page,'before-desktop');await page.setViewportSize({width:390,height:844});await shot(page,'before-mobile');}
 else if(extras){await verifyExtras(page,context);report.recording=await page.video().path();}
 else await verify(page,context,browser);
 }catch(e){report.errors.push(e.stack);throw e;}finally{if(context)await context.close();if(browser)await browser.close();await new Promise(r=>server.close(r));fs.writeFileSync(path.join(dir,before?'before-results.json':extras?'extra-results.json':'browser-results.json'),JSON.stringify(report,null,2));}
}
async function audit(page,label){
 await page.waitForTimeout(180);
 const metrics=await page.evaluate(()=>({width:innerWidth,scrollWidth:document.documentElement.scrollWidth,controls:[...document.querySelectorAll('.farmstead button,.farmstead summary,.farmstead select')].filter(e=>e.getBoundingClientRect().width).map(e=>{const r=e.getBoundingClientRect();return {name:e.getAttribute('aria-label')||e.textContent.trim(),width:r.width,height:r.height,clipped:e.scrollWidth>e.clientWidth+2||e.scrollHeight>e.clientHeight+2,right:r.right,left:r.left};})}));
 const failures=metrics.controls.filter(c=>c.width<43.8||c.height<47.8||c.clipped||c.left<0||c.right>metrics.width+1);
 assert.ok(metrics.scrollWidth<=metrics.width+1,`${label}: page overflow ${metrics.scrollWidth}`);
 assert.deepEqual(failures,[],`${label}: bad controls`);
 report.checks.push({label,pass:true,...metrics});
}
async function verify(page,context,browser){
 const viewports=[[320,740],[360,800],[390,844],[430,932],[667,375],[740,360],[768,1024],[1440,1000]];
 for(const [width,height]of viewports){
  await page.setViewportSize({width,height});await openFarm(page);await audit(page,`chromium gallery ${width}x${height}`);
  if(width===1440)await shot(page,'after-gallery-desktop');
  await page.getByRole('button',{name:'Start contract',exact:true}).nth(3).tap();
  await page.getByRole('button',{name:/^Carrot/}).tap();
  for(let i=1;i<=3;i++)await page.getByRole('button',{name:`Plot ${i}: empty, plant selected seed`}).tap();
  await page.getByRole('button',{name:/^Corn/}).tap();await page.getByRole('button',{name:'Plot 4: empty, plant selected seed'}).tap();
  await page.getByRole('button',{name:'Advance day →'}).tap();await page.getByRole('button',{name:'Advance day →'}).tap();
  await audit(page,`chromium active ${width}x${height}`);
  if([320,390,430,740,768,1440].includes(width)){await page.waitForTimeout(1250);await shot(page,`after-playing-${width}`);}
  // Cancellation on a native button must not plant, and orientation must retain the field.
  const old=await page.locator('.farmstead').getAttribute('data-farm-day');
  await page.locator('[data-plot="8"]').dispatchEvent('pointerdown',{pointerId:8,pointerType:'touch'});await page.locator('[data-plot="8"]').dispatchEvent('pointercancel',{pointerId:8,pointerType:'touch'});
  assert.equal(await page.locator('[data-plot="8"]').getAttribute('data-crop'),'');
  await page.setViewportSize({width:height,height:width});assert.equal(await page.locator('.farmstead').getAttribute('data-farm-day'),old);assert.equal(await page.locator('[data-plot="0"]').getAttribute('data-crop'),'1');await audit(page,`chromium rotated ${height}x${width}`);
 }
 // Full, legal UI playthrough of all eight contracts. No direct model mutation.
 await page.setViewportSize({width:390,height:844});
 const goals=[[3,0,0,0],[2,3,0,0],[3,3,2,0],[0,3,3,2],[2,2,2,3],[4,4,3,3],[6,4,4,3],[5,5,5,5]],names=['Wheat','Carrot','Corn','Strawberry'],days=[2,3,4,5];
 for(let t=0;t<8;t++){
  await openFarm(page);await page.locator('.farm-contracts article button').nth(t).tap();
  for(let turn=0;turn<25;turn++){
   let plots=await page.locator('.farm-plot').evaluateAll(es=>es.map(e=>({crop:e.dataset.crop===''?null:+e.dataset.crop,age:+e.dataset.age})));
   for(let i=0;i<9;i++)if(plots[i].crop!==null&&plots[i].age>=days[plots[i].crop])await page.locator(`[data-plot="${i}"]`).tap();
   if(await page.locator('.farm-results').count())break;
   plots=await page.locator('.farm-plot').evaluateAll(es=>es.map(e=>({crop:e.dataset.crop===''?null:+e.dataset.crop})));
   const harvested=await page.locator('.farm-goals progress').evaluateAll(es=>es.map(e=>({name:e.getAttribute('aria-label').split(' delivery')[0],value:+e.value})));
   const counts=names.map(n=>harvested.find(h=>h.name===n)?.value||0);
   for(let i=0;i<9;i++)if(plots[i].crop===null){const c=goals[t].findIndex((n,c)=>n>counts[c]+plots.filter(p=>p.crop===c).length);if(c<0)break;await page.getByRole('button',{name:new RegExp(`^(✓ )?${names[c]}`)}).tap();await page.locator(`[data-plot="${i}"]`).tap();const planted=await page.locator(`[data-plot="${i}"]`).getAttribute('data-crop');if(planted!=='')plots[i].crop=+planted;}
   await page.getByRole('button',{name:'Advance day →'}).tap();
  }
  await page.getByRole('heading',{name:'Harvest worth celebrating'}).waitFor();assert.equal(await page.locator('.farm-results').evaluate(e=>e===document.activeElement),true);
  await audit(page,`contract ${t+1} completed`);report.checks.push({label:`contract ${t+1} legal UI solvability`,pass:true});
  if(t===0)await shot(page,'after-completion-mobile');
  if(t<7){await page.getByRole('button',{name:'Next contract →'}).tap();assert.equal(await page.locator('.farmstead').getAttribute('data-farm-day'),'1');}
  await page.getByRole('button',{name:'Replay contract'}).tap();assert.equal(await page.locator('.farmstead').getAttribute('data-farm-day'),'1');
 }
 assert.equal(await page.evaluate(()=>JSON.parse(localStorage.getItem('otttracker.farmstead.v1')).completed.length),8);
 await page.reload();await page.getByRole('button',{name:/Explore Farmstead/}).tap();assert.equal(await page.locator('.farm-contracts').getByText('✓ Delivered',{exact:true}).count(),8);
 assert.equal(report.requests.filter(r=>r.method!=='GET').length,0,'Farmstead made a mutating API request');
 report.checks.push({label:'all completed contracts persist after reload; Farmstead makes GET requests only',pass:true});
 // Keyboard input and rapid commands remain independent of animation completion.
 await page.locator('.farm-contracts article button').first().click();const plot=page.locator('[data-plot="0"]');await plot.focus();await page.keyboard.press('Enter');await page.keyboard.press('Enter');assert.equal(await plot.getAttribute('data-age'),'0');
 await page.getByRole('button',{name:'Advance day →'}).click();await page.setViewportSize({width:740,height:360});await page.getByRole('button',{name:'Advance day →'}).click();assert.equal(await plot.getAttribute('data-age'),'2');
 await plot.click();assert.equal(await plot.getAttribute('data-crop'),'');assert.ok(await page.locator('.farm-harvest-ghost').count());
 await page.getByRole('button',{name:/^Carrot/}).click();await plot.click();assert.equal(await plot.getAttribute('data-age'),'1');assert.equal(await page.locator('.farm-resources').getByText('1 rotations',{exact:true}).count(),1);
 await page.getByRole('button',{name:'Build irrigation · 15 coins'}).click();await page.getByRole('button',{name:'Advance day →'}).click();assert.equal(await page.locator('.farm-resources').getByText('12 water',{exact:true}).count(),1);
 await page.emulateMedia({reducedMotion:'reduce'});await page.getByRole('button',{name:'Advance day →'}).click();assert.equal(await page.locator('.farm-water-effect').first().evaluate(e=>getComputedStyle(e).display),'none');assert.equal(await page.locator('.farm-grow').first().evaluate(e=>getComputedStyle(e).animationName),'none');await audit(page,'reduced-motion landscape');
 await page.emulateMedia({reducedMotion:'no-preference'});
 // Original editions: legitimate isolated session/score fixtures only.
 await page.setViewportSize({width:390,height:844});
 for(const edition of ['Classic','Remix','Daily']){
  await page.goto(origin+'/games/farm-build');await page.getByRole('button',{name:new RegExp('^'+edition)}).click();const beforePost=report.requests.filter(r=>r.method==='POST').length;
  await page.getByRole('button',{name:'Play Farm & Build',exact:true}).tap();await page.locator('.arcade-canvas').waitFor();
  const canvas=page.locator('.arcade-canvas');await canvas.scrollIntoViewIfNeeded();let rect=await canvas.boundingBox();await page.touchscreen.tap(rect.x+rect.width*112/480,rect.y+rect.height*255/600);await page.waitForTimeout(8700);rect=await canvas.boundingBox();await page.touchscreen.tap(rect.x+rect.width*112/480,rect.y+rect.height*255/600);await page.waitForFunction(()=>document.querySelector('.game-hud')?.textContent.includes('8 coins'));assert.match(await page.locator('.game-scoreboard').innerText(),/80/);
  await page.getByRole('button',{name:'Pause',exact:true}).click();await page.getByRole('button',{name:edition==='Classic'?'End run & save':'End challenge',exact:true}).click();await page.waitForTimeout(100);
  const posts=report.requests.filter(r=>r.method==='POST').slice(beforePost);
  assert.equal(posts.length,edition==='Classic'?2:0,JSON.stringify(posts));if(edition==='Classic')assert.equal(posts.find(p=>p.path.endsWith('/score')).score,80);report.checks.push({label:`${edition}: start, touch plant/grow/harvest (80 points), finish and correct score submission isolation`,pass:true,posts});
 }
 // Other browser engines, sequential contexts with explicit closure.
 for(const [name,engine]of [['webkit',webkit],['firefox',firefox]]){
  let b,c;try{b=await engine.launch({headless:true});c=await b.newContext({hasTouch:true,viewport:{width:390,height:844}});await fixture(c);const p=await c.newPage();p.on('pageerror',e=>report.errors.push(`${name}: ${e.message}`));p.on('console',m=>{if(m.type()==='error')report.errors.push(`${name}: ${m.text()}`);});p.on('response',r=>{if(r.status()>=400)report.httpErrors.push({url:r.url(),status:r.status()});});
   for(const [width,height]of viewports){await p.setViewportSize({width,height});await openFarm(p);await audit(p,`${name} gallery ${width}x${height}`);await p.locator('.farm-contracts article button').first().tap();await p.locator('[data-plot="0"]').tap();await p.getByRole('button',{name:'Advance day →'}).tap();await audit(p,`${name} active ${width}x${height}`);await p.getByRole('button',{name:'Advance day →'}).tap();await p.locator('[data-plot="0"]').tap();assert.equal(await p.locator('[data-plot="0"]').getAttribute('data-crop'),'');}
  }finally{if(c)await c.close();if(b)await b.close();}
 }
 const after=manifest(),baseline=JSON.parse(fs.readFileSync(path.join(dir,'source-before.json'))),changed=Object.keys({...baseline,...after}).filter(k=>baseline[k]!==after[k]);report.changedSourceFiles=changed;
 assert.ok(changed.every(k=>/^frontend\/src\/games\/(Farmstead\.jsx|FarmArt\.jsx|farmstead\.css|Farmstead\.test\.jsx|farmstead\.test\.js|farmScoring\.test\.js)$/.test(k)),`Unrelated source changed: ${changed}`);
 assert.deepEqual(report.errors,[],'Unexpected browser console/page errors');assert.deepEqual(report.httpErrors,[],'Unexpected HTTP errors');assert.deepEqual(report.unexpectedRequests,[],'Unexpected/remote requests');
}
async function verifyExtras(page,context){
 await page.getByRole('button',{name:'Replay contract'}).click();await page.locator('.farm-workspace').scrollIntoViewIfNeeded();await page.waitForTimeout(600);
 for(let i=0;i<3;i++){await page.locator(`[data-plot="${i}"]`).tap();await page.waitForTimeout(500);}
 await page.getByRole('button',{name:'Advance day →'}).tap();await page.waitForTimeout(700);await page.getByRole('button',{name:'Advance day →'}).tap();await page.waitForTimeout(700);
 for(let i=0;i<3;i++){await page.locator(`[data-plot="${i}"]`).tap();await page.waitForTimeout(800);}
 await page.locator('.farm-results').scrollIntoViewIfNeeded();await page.waitForTimeout(1200);await page.getByRole('button',{name:'Next contract →'}).click();await page.waitForTimeout(800);
 report.checks.push({label:'recorded planting → watering/growth → harvesting/rewards → completion → next contract',pass:true});
 await page.setViewportSize({width:390,height:844});
 const cdp=await context.newCDPSession(page);
 try{
  const target=page.locator('[data-plot="0"]');await target.scrollIntoViewIfNeeded();const b=await target.boundingBox(),touch={x:b.x+b.width/2,y:b.y+b.height/2};
  await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[touch]});await cdp.send('Input.dispatchTouchEvent',{type:'touchCancel',touchPoints:[]});assert.equal(await target.getAttribute('data-crop'),'');
  await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[touch]});await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{...touch,y:touch.y-95}]});await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});assert.equal(await target.getAttribute('data-crop'),'');
  report.checks.push({label:'CDP emulated touch cancellation and scrolling from a plot do not plant',pass:true});
  await target.tap();await page.getByRole('button',{name:'Grow field →'}).tap();
  await cdp.send('Emulation.setCPUThrottlingRate',{rate:4});
  const intervals=await page.evaluate(()=>new Promise(resolve=>{const samples=[];let previous;function frame(t){if(previous!==undefined)samples.push(t-previous);previous=t;if(samples.length<120)requestAnimationFrame(frame);else resolve(samples);}requestAnimationFrame(frame);}));
  await page.getByRole('button',{name:'Grow field →'}).tap();assert.equal(await target.getAttribute('data-age'),'2');
  const sorted=intervals.slice().sort((a,b)=>a-b);report.performance={environment:'Headless Edge on this Windows PC, 4x CPU throttle; not a physical low-end device',samples:120,medianMs:sorted[60],p95Ms:sorted[114],maxMs:Math.max(...intervals)};
  report.checks.push({label:'4x CPU-throttled touch commands preserve growth and responsive controls',pass:true});
  await cdp.send('Emulation.setCPUThrottlingRate',{rate:1});
 }finally{await cdp.detach();}
 await page.evaluate(()=>localStorage.setItem('otttracker.farmstead.v1','{corrupt'));await page.reload();await page.getByRole('button',{name:/Explore Farmstead/}).tap();assert.equal(await page.locator('.farm-contracts article').count(),8);assert.equal(await page.locator('.farm-contracts').getByText('New contract',{exact:true}).count(),8);
 report.checks.push({label:'corrupt browser collection data safely returns to eight playable contracts',pass:true});
 await page.locator('.farm-contracts article button').first().tap();
 await page.evaluate(()=>{Storage.prototype.setItem=function(){throw new Error('Synthetic blocked storage');};});
 for(let i=0;i<3;i++)await page.locator(`[data-plot="${i}"]`).tap();await page.getByRole('button',{name:'Grow field →'}).tap();await page.getByRole('button',{name:'Grow field →'}).tap();for(let i=0;i<3;i++)await page.locator(`[data-plot="${i}"]`).tap();
 await page.getByText('Storage unavailable: progress lasts for this visit.').waitFor();await page.getByRole('button',{name:'Next contract →'}).tap();
 report.checks.push({label:'blocked browser storage explains limitation; completion and next remain playable',pass:true});
 assert.deepEqual(report.errors,[]);assert.deepEqual(report.httpErrors,[]);assert.deepEqual(report.unexpectedRequests,[]);assert.equal(report.requests.filter(r=>r.method!=='GET').length,0);
}
module.exports={server,fixture,openFarm,report,manifest,origin};
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
