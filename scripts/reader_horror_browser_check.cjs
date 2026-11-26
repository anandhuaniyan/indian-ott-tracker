const {chromium}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs=require('fs'),path=require('path'),assert=require('assert/strict');
const folder=path.resolve(process.argv[2]),origin=process.env.READER_PREVIEW_ORIGIN||'http://127.0.0.1:8768';
const fixture=JSON.parse(fs.readFileSync(path.join(folder,'fixture.json'),'utf8'));
const chapter=fixture.chapters[0],event=chapter.events.find(e=>e.cinematic),index=chapter.passages.findIndex(p=>p.id===event.passage_id);
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true}),results=[],errors=[];
 async function open(width=1440,options={}){
  const context=await browser.newContext({viewport:{width,height:width<641?844:900},...options});
  await context.route('**/*',route=>new URL(route.request().url()).origin===origin?route.continue():route.abort());
  await context.addInitScript(()=>{
   localStorage.setItem('ott-consent',JSON.stringify({necessary:true,analytics:false,advertising:false}));window.__recordings=[];window.__contexts=[];
   const Native=window.AudioContext;
   window.AudioContext=class extends Native{
    constructor(...args){super(...args);window.__contexts.push(this);}
    createBufferSource(){const source=super.createBufferSource(),start=source.start.bind(source);source.start=(when=0,...args)=>{
      if(source.buffer?.duration===6){let peak=0;for(const value of source.buffer.getChannelData(0))peak=Math.max(peak,Math.abs(value));window.__recordings.push({scheduled:performance.now()+(when-this.currentTime)*1000,duration:source.buffer.duration,peak,sampleRate:source.buffer.sampleRate});}
      return start(when,...args);
    };return source;}
   };
  });
  const page=await context.newPage();page.on('pageerror',e=>errors.push(e.message));
  await page.goto(`${origin}/readers-corner/the-hollow-crown/read/${chapter.id}?passage=${chapter.passages[index-1].id}`);
  return {context,page};
 }
 async function settings(page,{horror=true,jump=true,reduced=false,theme='cinematic'}={}){
  await page.getByText('Reading settings',{exact:true}).click();
  await page.getByLabel('Cinematic Horror Mode',{exact:true}).setChecked(horror);
  await page.getByLabel('Enable jump scares',{exact:true}).setChecked(jump);
  await page.getByLabel('Reduce motion',{exact:true}).setChecked(reduced);
  await page.getByLabel('Reading theme',{exact:true}).selectOption(theme);
  await page.getByText('Reading settings',{exact:true}).click();
 }
 async function start(page,silent=false){
  await page.getByRole('button',{name:silent?'Read silently':'Start Reading with Sound',exact:true}).click();
  await page.waitForFunction(id=>document.querySelector('.reader-view')?.dataset.activePassage===id,chapter.passages[index-1].id);
  await page.waitForTimeout(650);
 }
 async function reach(page,id,step=20){
  const top=await page.locator(`[data-reader-passage="${id}"]`).evaluate(el=>scrollY+el.getBoundingClientRect().top-Math.min(innerHeight*.3,220));
  await page.evaluate(async({top,step})=>{while(Math.abs(scrollY-top)>1){scrollTo(0,scrollY+Math.sign(top-scrollY)*Math.min(step,Math.abs(top-scrollY)));await new Promise(r=>setTimeout(r,24));}},{top,step});
  await page.waitForFunction(id=>document.querySelector('.reader-view').dataset.activePassage===id,id);
 }
 try{
  for(const width of [1440,768,390,320]){
   const {context,page}=await open(width);await settings(page);await start(page);await reach(page,event.passage_id);
   await page.locator('.reader-horror-creature').waitFor();
   const ready=await page.locator('.reader-horror-creature').evaluate(el=>({loaded:el.complete&&el.naturalWidth>0,width:el.naturalWidth}));assert.ok(ready.loaded);
   await page.screenshot({path:path.join(folder,`horror-${width}-buildup.png`)});
   await page.waitForFunction(()=>Number(getComputedStyle(document.querySelector('.reader-horror-creature')).opacity)>.98);
   const timings=await page.evaluate(()=>({recording:window.__recordings.at(-1),reveal:Number(document.querySelector('.reader-horror-overlay').dataset.horrorReveal),overflow:document.documentElement.scrollWidth>innerWidth}));
   assert.ok(timings.recording,'Real recorded buffer did not start');assert.ok(Math.abs(timings.recording.scheduled-timings.reveal)<30,JSON.stringify(timings));assert.equal(timings.overflow,false);
   await page.screenshot({path:path.join(folder,`horror-${width}-reveal.png`)});
   await page.waitForTimeout(1300);await page.screenshot({path:path.join(folder,`horror-${width}-approach.png`)});
   await page.locator('.reader-horror-overlay').waitFor({state:'detached',timeout:6000});
   await page.screenshot({path:path.join(folder,`horror-${width}-normal.png`)});
   await reach(page,chapter.passages[index-1].id,6);await reach(page,event.passage_id,6);
   assert.equal(await page.locator('.reader-horror-overlay').count(),0);assert.equal(await page.evaluate(()=>window.__recordings.length),1);
   results.push({width,normal:true,slowReverseNoReplay:true,image:ready,syncMs:Math.abs(timings.recording.scheduled-timings.reveal),recording:timings.recording,noOverflow:true});await context.close();
  }
  for(const test of ['default-opt-out','plain','fast','silent','reduced-motion','navigation','mute','missing-image','missing-audio']){
   console.log(`Checking ${test}`);
   const {context,page}=await open(390,{reducedMotion:test==='reduced-motion'?'reduce':'no-preference'});
   if(test==='missing-image')await page.route(`**/readers-corner/assets/${event.visual_asset_id}`,route=>route.fulfill({status:404,body:'Missing'}));
   if(test==='missing-audio')await page.route(`**/readers-corner/assets/${event.asset_id}`,route=>route.fulfill({status:404,body:'Missing'}));
   if(test!=='default-opt-out')await settings(page,{theme:test==='plain'?'plain':'cinematic'});
   await start(page,test==='silent');
   if(test==='fast'){await page.evaluate(()=>scrollTo(0,document.documentElement.scrollHeight));await page.waitForTimeout(700);}
   else await reach(page,event.passage_id,test==='reduced-motion'?6:20);
   if(['default-opt-out','plain','fast','missing-image','missing-audio'].includes(test)){
    await page.waitForTimeout(1500);assert.equal(await page.locator('.reader-horror-overlay').count(),0);assert.equal(await page.evaluate(()=>window.__recordings.length),0);
   }else{
    await page.locator('.reader-horror-overlay').waitFor();
    if(test==='silent'){await page.waitForTimeout(1400);assert.equal(await page.evaluate(()=>window.__recordings.length),0);}
    if(test==='reduced-motion'){
     const transforms=await page.locator('.reader-horror-creature').evaluate(el=>el.getAnimations()[0].effect.getKeyframes().map(frame=>frame.transform));assert.equal(new Set(transforms).size,1);
    }
    if(test==='mute'){await page.getByRole('button',{name:'Mute all sound',exact:true}).click();await page.locator('.reader-horror-overlay').waitFor({state:'detached',timeout:1000});}
    if(test==='navigation'){await page.getByRole('link',{name:'The Hollow Crown',exact:true}).click();await page.waitForTimeout(400);assert.equal(await page.locator('.reader-horror-overlay').count(),0);assert.equal(await page.evaluate(()=>window.__contexts.every(ctx=>ctx.state==='closed')),true);}
   }
   results.push({test,passed:true});await context.close();
  }
  assert.deepEqual(errors,[]);fs.writeFileSync(path.join(folder,'horror-browser-results.json'),JSON.stringify({browser:'Desktop Edge with real Web Audio',physicalDevices:false,results},null,2));console.log(JSON.stringify(results));
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
