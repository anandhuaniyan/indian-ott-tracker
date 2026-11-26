// Exercise every exact-passage event through the real local reader and Web Audio.
const {chromium}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs=require('node:fs/promises'),path=require('node:path'),assert=require('node:assert/strict');
const folder=path.resolve(process.argv[2]),origin=process.env.READER_PREVIEW_ORIGIN||'http://127.0.0.1:8767';
(async()=>{
 const fixture=JSON.parse(await fs.readFile(path.join(folder,'fixture.json'),'utf8'));
 const browser=await chromium.launch({channel:'msedge',headless:true});
 const context=await browser.newContext({viewport:{width:1440,height:900}});
 await context.route('**/*',route=>new URL(route.request().url()).origin===origin?route.continue():route.abort());
 await context.addInitScript(()=>{
  localStorage.setItem('ott-consent',JSON.stringify({necessary:true,analytics:false,advertising:false}));
  window.__sounds=[];
  const Native=window.AudioContext;
  window.AudioContext=class extends Native {
   createBufferSource(){const node=super.createBufferSource(),start=node.start.bind(node);node.start=(...args)=>{window.__sounds.push({at:performance.now(),kind:'buffer',loop:node.loop});return start(...args);};return node;}
   createOscillator(){const node=super.createOscillator(),start=node.start.bind(node);node.start=(...args)=>{window.__sounds.push({at:performance.now(),kind:'oscillator',frequency:node.frequency.value});return start(...args);};return node;}
  };
 });
 const page=await context.newPage(),errors=[],results=[];page.on('pageerror',e=>errors.push(e.message));
 async function open(chapter,index){
  const previous=chapter.passages[Math.max(0,index-1)];
  await page.goto(`${origin}/readers-corner/the-hollow-crown/read/${chapter.id}?passage=${previous.id}`);
  await page.getByRole('button',{name:'Start Reading with Sound'}).click();
  await page.waitForFunction(id=>document.querySelector('.reader-view')?.dataset.activePassage===id,previous.id);
  await page.waitForTimeout(600);
 }
 async function reach(id,slow=false){
  // Solve the same descending reading line used near the chapter ending.
  const top=await page.locator(`[data-reader-passage="${id}"]`).evaluate(el=>{
   const absolute=scrollY+el.getBoundingClientRect().top,H=innerHeight,max=document.documentElement.scrollHeight-H;
   const ordinary=absolute-Math.min(H*.3,220);
   const ending=(absolute-Math.min(H*.3,220)-H*.5+max)/2;
   return Math.min(max,Math.max(0,max-ordinary<H*.5?ending:ordinary));
  });
  await page.evaluate(async({top,step})=>{
   while(Math.abs(scrollY-top)>1){window.scrollTo(0,scrollY+Math.sign(top-scrollY)*Math.min(step,Math.abs(top-scrollY)));await new Promise(resolve=>setTimeout(resolve,24));}
  },{top,step:slow?6:20});
  await page.waitForFunction(id=>document.querySelector('.reader-view').dataset.activePassage===id,id,{timeout:4000});
 }
 try{
  for(const chapter of fixture.chapters){
   const events=[];
   for(const event of chapter.events){
    const index=chapter.passages.findIndex(p=>p.id===event.passage_id);
    if(index===0){await open(chapter,0);assert.equal(await page.locator('.reader-view').getAttribute('data-environment'),event.environment);events.push({id:event.id,passage:event.passage_id,persistent:true,openingVerified:true});continue;}
    await open(chapter,index);const before=await page.evaluate(()=>window.__sounds.length);
    await reach(event.passage_id);
    if(event.persistent||event.type==='scene'){
     assert.equal(await page.locator('.reader-view').getAttribute('data-environment'),event.environment||chapter.atmosphere.environment);
    }else{
     assert.equal(await page.locator('.reader-view').getAttribute('data-event'),event.type);
     await page.waitForTimeout(event.delay*1000+100);
     assert.ok(await page.evaluate(()=>window.__sounds.length)>before,`No automatic sound: chapter ${chapter.position}, ${event.id}`);
    }
    for(const visual of event.visuals.filter(v=>v!=='lightning'))assert.equal(await page.locator(`.reader-effect-${visual}`).count(),1);
    if(chapter.position===9&&event.visuals.includes('lightning'))assert.equal(await page.locator('.reader-effect-lightning').count(),0,'Flashing must remain opt-in');
    events.push({id:event.id,passage:event.passage_id,type:event.type,normalScroll:true,automaticSound:Boolean(event.sound),visualsVerified:true,persistent:Boolean(event.persistent)});
   }
   const event=chapter.events.find(e=>!e.persistent&&e.type!=='scene'),index=chapter.passages.findIndex(p=>p.id===event.passage_id);
   await open(chapter,index);await reach(event.passage_id,true);assert.equal(await page.locator('.reader-view').getAttribute('data-event'),event.type);
   await reach(chapter.passages[index-1].id,true);assert.equal(await page.locator('.reader-view').getAttribute('data-event'),'');
   await reach(event.passage_id,true);assert.equal(await page.locator('.reader-view').getAttribute('data-event'),'','Reverse re-entry must not replay');
   await open(chapter,0);
   await page.evaluate(()=>window.scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'}));await page.waitForTimeout(600);
   assert.equal(await page.locator('.reader-view').getAttribute('data-event'),'','Fast jump must suppress obsolete events');
   await page.locator(`[data-reader-passage="${chapter.passages[0].id}"]`).evaluate(el=>window.scrollTo({top:scrollY+el.getBoundingClientRect().top-220,behavior:'instant'}));
   await page.waitForFunction(id=>document.querySelector('.reader-view').dataset.activePassage===id,chapter.passages[0].id);
   assert.equal(await page.locator('.reader-view').getAttribute('data-environment'),chapter.atmosphere.environment);
   results.push({chapter:chapter.position,events,slowScroll:true,fastScroll:true,reverseSceneRestore:true,noReplay:true});
   console.log(`Chapter ${chapter.position}: ${events.length} events and four scrolling modes passed`);
  }
  assert.deepEqual(errors,[]);await fs.writeFile(path.join(folder,'event-release-results.json'),JSON.stringify({chapters:results,physicalDevices:false,browser:'desktop Edge',allEvents:results.reduce((sum,c)=>sum+c.events.length,0)},null,2));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
