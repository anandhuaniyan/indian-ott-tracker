// Pixel-only isolated production-build QA; no production requests or scores.
const {chromium}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs=require('node:fs/promises'),path=require('node:path'),assert=require('node:assert/strict');
const origin='http://127.0.0.1:5192',out=path.resolve(__dirname,'../tmp/pixel-art-20261009/evidence');
const phase=process.argv[2]||'before',sizes=phase==='tiers'?[[390,844]]:[[320,844],[390,844],[430,900],[667,375],[1440,900]];
assert(['before','after','tiers'].includes(phase));
const delay=ms=>new Promise(r=>setTimeout(r,ms));
const {pathToFileURL}=require('node:url');
async function touches(cdp,type,points){await cdp.send('Input.dispatchTouchEvent',{type,touchPoints:points.map((p,i)=>({...p,id:i+1,radiusX:2,radiusY:2,force:1}))});}
async function world(page,x,y){
 const canvas=page.locator('.arcade-canvas');let b=await canvas.boundingBox(),target=b.y+y*b.height/600;
 const height=await page.evaluate(()=>innerHeight);
 if(target<12||target>height-12){await page.evaluate(offset=>window.scrollTo({top:scrollY+offset,behavior:'instant'}),target-height/2);await delay(60);b=await canvas.boundingBox();}
 return {x:b.x+x*b.width/480,y:b.y+y*b.height/600};
}
const filled=page=>page.getByRole('progressbar',{name:'Artwork completion'}).evaluate(e=>+e.value);
async function tapCell(page,cdp,art,i,mobile){const size=400/art.width,p=await world(page,40+(i%art.width+.5)*size,100+(Math.floor(i/art.width)+.5)*size);const hit=await page.evaluate(p=>{const e=document.elementFromPoint(p.x,p.y);return {tag:e?.tagName,class:e?.className,p,scrollY,height:innerHeight,mode:document.querySelector('.game-mode')?.textContent};},p);if(hit.tag!=='CANVAS')await page.screenshot({path:path.join(out,'failed-hit.png')});assert.equal(hit.tag,'CANVAS','Cell hit target: '+JSON.stringify(hit));if(mobile){await touches(cdp,'touchStart',[p]);await touches(cdp,'touchEnd',[]);}else await page.mouse.click(p.x,p.y);await delay(25);}
async function control(page,name,mobile){const button=page.getByRole('button',{name,exact:typeof name==='string'});if(mobile)await button.tap();else await button.click();}
async function drag(cdp,p,dx,dy){await touches(cdp,'touchStart',[p]);for(let i=1;i<=8;i++){await touches(cdp,'touchMove',[{x:p.x+dx*i/8,y:p.y+dy*i/8}]);await delay(25);}await touches(cdp,'touchEnd',[]);await delay(150);}
async function studioChecks(page,ctx,report,width,height){
 const {PIXEL_COLLECTION,PIXEL_STORAGE_KEY}=await import(pathToFileURL(path.resolve(__dirname,'../frontend/src/games/pixelCollection.js')).href);
 const art=PIXEL_COLLECTION[0],mobile=width!==1440,cdp=await ctx.newCDPSession(page);
 try{
  await page.goto(origin+'/games/pixel-art');await page.getByRole('heading',{name:'Pixel Art Puzzle',exact:true}).waitFor();if(await page.getByRole('button',{name:'Reject optional',exact:true}).count())await control(page,'Reject optional',mobile);await control(page,'Got it',mobile);
  await control(page,'Advanced',mobile);assert.equal(await page.locator('.pixel-gallery-item:not([disabled])').count(),1);
  await page.locator('.pixel-studio').screenshot({path:path.join(out,`after-gallery-${width}x${height}.png`)});
  await control(page,'Easy',mobile);await control(page,/Sunrise Bloom, Easy, available/,mobile);
  assert.equal(await filled(page),0);await control(page,/^Paint 1 ·/,mobile);
  await page.locator('canvas').focus();await page.keyboard.press('Space');assert.equal(await filled(page),1,'Keyboard selected cell paints');
  await control(page,/^Paint 2 ·/,mobile);const index=art.cells.indexOf(1);await tapCell(page,cdp,art,index,mobile);assert(await filled(page)>=2,'Genuine tile tap paints');
  await control(page,'Move right',mobile);await control(page,'Paint selected cell',mobile); // wrong numbered cell gives readable guidance, no filled credit.
  assert(await page.locator('.pixel-feedback').innerText(),'Paint feedback visible');
  await control(page,/^Paint 1 ·/,mobile);const preFlood=await filled(page);await control(page,/^Flood paint/,mobile);assert(await filled(page)>preFlood,'Flood fill changes real cells');
  await control(page,'Zoom artwork',mobile);await control(page,'Pan zoomed artwork',mobile);await page.locator('.game-viewport').scrollIntoViewIfNeeded();
  const v=page.locator('.game-viewport'),b=await v.boundingBox(),screen=await page.evaluate(()=>({height:innerHeight}));
  const p={x:b.x+b.width*.65,y:Math.max(30,Math.min(screen.height-40,b.y+100))},prePan=await filled(page),pageScroll=await page.evaluate(()=>scrollY);
  if(mobile)await drag(cdp,p,-80,-20);else{await page.mouse.move(p.x,p.y);await page.mouse.wheel(160,70);await delay(150);}
  assert.equal(await filled(page),prePan,'Pan must not paint');assert(await v.evaluate(e=>e.scrollLeft>0||e.scrollTop>0),'Zoomed artwork actually pans');
  if(mobile)assert.equal(await page.evaluate(()=>scrollY),pageScroll,'Pan stays inside artwork');
  await control(page,'Pan zoomed artwork',mobile);await control(page,'Fit artwork',mobile);
  await control(page,/^Paint 3 ·/,mobile);const paintIndex=art.cells.findIndex(c=>c===2);await tapCell(page,cdp,art,paintIndex,mobile);
  const cancelPoint=await world(page,65,125);if(mobile){await touches(cdp,'touchStart',[cancelPoint]);await touches(cdp,'touchCancel',[]);const n=await filled(page);await touches(cdp,'touchStart',[cancelPoint]);await page.setViewportSize({width:height,height:width});await touches(cdp,'touchCancel',[]);await page.setViewportSize({width,height});assert.equal(await filled(page),n,'Rotation/cancel retains painting progress');}
  if(width===320)await page.emulateMedia({reducedMotion:'reduce'});
  for(let colour=0;colour<5;colour++){
   await control(page,new RegExp('^Paint '+(colour+1)+' ·'),mobile);
   for(let i=0;i<art.cells.length;i++)if(art.cells[i]===colour)await tapCell(page,cdp,art,i,mobile);
  }
  await page.getByRole('region',{name:'Artwork results'}).waitFor();assert.equal(await filled(page),64);assert.equal(await page.locator('.pixel-studio h2').first().innerText(),art.name,'Completion never accidentally advances artwork');
  assert(await page.locator('.pixel-complete canvas').isVisible(),'Full artwork remains visible without blocking overlay');
  if(width===320)assert.equal(await page.locator('.pixel-reveal').evaluate(e=>getComputedStyle(e).animationName),'none');
  await page.getByRole('region',{name:'Artwork results'}).screenshot({path:path.join(out,`after-complete-${width}x${height}.png`)});
  const stored=await page.evaluate(key=>JSON.parse(localStorage.getItem(key)),PIXEL_STORAGE_KEY);assert.equal(stored.completed[art.id].plays,1);
  await control(page,'Replay this artwork',mobile);assert.equal(await filled(page),0);assert.equal(await page.locator('.pixel-studio h2').innerText(),art.name);
  // Complete replay using real keyboard inputs, not engine calls/state mutation.
  const canvas=page.locator('canvas');await canvas.focus();
  for(const colour of art.cells){await page.keyboard.press(String(colour+1));await page.keyboard.press('Space');await page.keyboard.press('ArrowRight');}
  await page.getByRole('region',{name:'Artwork results'}).waitFor();await control(page,'Next artwork',mobile);
  assert.equal(await page.locator('.pixel-studio h2').innerText(),'Little Kite');assert.equal(await filled(page),0);
  await page.reload();assert.equal(await page.locator('.pixel-gallery summary').innerText(),'Art collection · 1 / 15 complete');
  assert.equal(await page.getByRole('button',{name:'Painting guide'}).getAttribute('aria-expanded'),'false');
  assert.equal(await page.evaluate(()=>localStorage.getItem('otttracker.arcade.progress.v1')),null,'No competitive/local arcade score inflation');
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'No page overflow after rotation/replay');
  for(const edition of ['Classic','Remix','Daily']){
   await page.reload();await control(page,new RegExp('^'+edition+' '),mobile);await control(page,'Play Pixel Art Puzzle',mobile);
   assert.equal(+await page.getByRole('progressbar',{name:'Artwork completion'}).getAttribute('max'),edition==='Classic'?64:256);
   if(edition!=='Classic'){await control(page,/^Paint 1 ·/,mobile);await control(page,/^Flood paint/,mobile);assert(await filled(page)>0);}
   else{await page.locator('canvas').focus();await page.keyboard.press('5');await page.keyboard.press('Space');}
   if(edition==='Classic'){await page.locator('canvas').scrollIntoViewIfNeeded();await page.screenshot({path:path.join(out,`after-${width}x${height}.png`)});}
  }
  report.checks.push({width,height,collection:true,painting:true,keyboardAndDirections:true,floodFill:true,zoomPan:true,safePan:true,cancellation:mobile,rotation:mobile,completion:true,replay:true,next:true,persistence:true,editions:['classic','remix','daily'],reducedMotion:width===320});
 }finally{await cdp.detach();}
}
async function tierChecks(page,ctx,report){
 const {PIXEL_COLLECTION}=await import(pathToFileURL(path.resolve(__dirname,'../frontend/src/games/pixelCollection.js')).href),cdp=await ctx.newCDPSession(page);
 try{for(const art of [PIXEL_COLLECTION[5],PIXEL_COLLECTION[10]]){
  await page.goto(origin+'/games/pixel-art');await page.getByRole('heading',{name:'Pixel Art Puzzle',exact:true}).waitFor();
  if(await page.getByRole('button',{name:'Reject optional',exact:true}).count())await control(page,'Reject optional',true);
  if(await page.getByRole('button',{name:'Got it',exact:true}).count())await control(page,'Got it',true);
  await control(page,art.tier,true);await control(page,new RegExp('^'+art.name+', '+art.tier+', available'),true);
  const i=art.cells.indexOf(1);await control(page,/^Paint 2 ·/,true);await tapCell(page,cdp,art,i,true);assert(await filled(page)>0);
  await control(page,/^Paint 1 ·/,true);await control(page,/^Flood paint/,true);assert(await filled(page)>1);
  await page.locator('canvas').focus();for(const colour of art.cells){await page.keyboard.press(String(colour+1));await page.keyboard.press('Space');await page.keyboard.press('ArrowRight');}
  await page.getByRole('region',{name:'Artwork results'}).waitFor();assert.equal(await filled(page),art.width**2);
  await page.getByRole('region',{name:'Artwork results'}).screenshot({path:path.join(out,'after-'+art.id+'-complete.png')});
  const layout=await page.evaluate(()=>{const width=document.documentElement.clientWidth;return [...document.querySelectorAll('.game-stage-card button')].filter(e=>e.getClientRects().length&&getComputedStyle(e).visibility!=='hidden').map(e=>({label:e.getAttribute('aria-label')||e.textContent.trim(),rect:e.getBoundingClientRect()})).filter(({rect:r})=>r.width<44||r.height<44||r.left<-.5||r.right>width+.5).map(({label})=>label);});
  assert.deepEqual(layout,[],'Readable 44px primary controls within page width');
  report.checks.push({name:art.name,tier:art.tier,width:390,height:844,touchPainting:true,floodFill:true,keyboardFullCompletion:true,cells:art.width**2,targets44px:true,clippedControls:[]});
 }}finally{await cdp.detach();}
}
(async()=>{
 await fs.mkdir(out,{recursive:true});const browser=await chromium.launch({channel:'msedge',headless:true});
 const report={phase,startedAt:new Date().toISOString(),checks:[],errors:[],productionWrites:0};let contextsClosed=0;
 try{for(const [width,height]of sizes){
  const ctx=await browser.newContext({viewport:{width,height},hasTouch:width!==1440,isMobile:width!==1440,...(phase==='after'&&width===390?{recordVideo:{dir:out,size:{width,height}}}:{})});let queue=Promise.resolve(),closing=false,page;
  try{
   await ctx.grantPermissions(['local-network-access'],{origin});
   await ctx.request.post(origin+'/__games_test__/identity/player',{maxRedirects:0});
   await ctx.route('**/*',route=>{
    const u=new URL(route.request().url());assert.equal(u.origin,origin,'Isolated requests only');assert(!u.pathname.endsWith('/score'),'Never submit scores');
    const job=queue.then(async()=>{let response;try{await delay(80);response=await route.fetch({maxRetries:0});assert(response.status()<500,'HTTP '+response.status()+' '+u.pathname);await route.fulfill({response});}catch(e){if(!closing)report.errors.push(e.message);await route.abort().catch(()=>{});}finally{await response?.dispose();}});queue=job;return job;
   });
   page=await ctx.newPage();page.on('pageerror',e=>report.errors.push(e.message));page.on('console',m=>{if(m.type()==='error')report.errors.push(m.text());});
   if(phase==='tiers'){await tierChecks(page,ctx,report);continue;}
   if(phase==='after'){await studioChecks(page,ctx,report,width,height);console.log('PASS Pixel studio '+width+'x'+height);continue;}
   await page.goto(origin+'/games/pixel-art');await page.getByRole('heading',{name:'Pixel Art Puzzle',exact:true}).waitFor();if(await page.getByRole('button',{name:'Reject optional',exact:true}).count())await page.getByRole('button',{name:'Reject optional',exact:true}).click();await page.getByRole('button',{name:'Play Pixel Art Puzzle',exact:true}).click();
   await page.locator('.game-mode[data-state="PLAYING"]').waitFor();await page.locator('canvas').scrollIntoViewIfNeeded();await delay(150);
   await page.screenshot({path:path.join(out,`${phase}-${width}x${height}.png`)});
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'No page overflow');
   report.checks.push({width,height,start:true,overflow:false});
  }catch(e){if(page){await page.screenshot({path:path.join(out,`failed-${width}x${height}.png`)});if(await page.locator('.pixel-studio').count())console.error(await page.locator('.pixel-studio').first().innerText());}throw e;}finally{closing=true;const video=page?.video();await queue;await ctx.request.dispose();await ctx.close();contextsClosed++;if(video)await fs.copyFile(await video.path(),path.join(out,'pixel-art-gameplay.webm'));}
 }}catch(e){report.errors.push(e.stack||e.message);throw e;}finally{await browser.close();report.passed=!report.errors.length;report.finishedAt=new Date().toISOString();report.cleanup={contextsClosed,remainingContexts:browser.contexts().length,browserClosed:true,peakContexts:1,peakHttp:1};await fs.writeFile(path.join(out,phase+'-results.json'),JSON.stringify(report,null,2));}
 assert.deepEqual(report.errors,[]);console.log(JSON.stringify(report));
})().catch(e=>{console.error(e);process.exitCode=1;});
