const {chromium}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs=require('fs'),assert=require('assert/strict');
const origin='http://127.0.0.1:8768',folder='output/readers-visibility-fix';
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true}),results=[],errors=[];fs.mkdirSync(folder,{recursive:true});
 async function open(width){
  const context=await browser.newContext({viewport:{width,height:900},recordVideo:{dir:folder+'/video',size:{width:Math.min(width,1440),height:900}}});
  await context.route('**/*',route=>new URL(route.request().url()).origin===origin?route.continue():route.abort());
  await context.addInitScript(()=>{
   localStorage.setItem('ott-consent',JSON.stringify({necessary:true,analytics:false,advertising:false}));window.__sources=[];
   const Native=window.AudioContext;window.AudioContext=class extends Native{createGain(){const gain=super.createGain(),set=gain.gain.setTargetAtTime.bind(gain.gain);gain.gain.setTargetAtTime=(value,...args)=>{gain.target=value;return set(value,...args);};return gain;}createBufferSource(){const source=super.createBufferSource(),start=source.start.bind(source),stop=source.stop.bind(source),connect=source.connect.bind(source);source.connect=(node,...args)=>{source.output=node;return connect(node,...args);};source.start=(...args)=>{source.started=true;window.__sources.push(source);return start(...args);};source.stop=(...args)=>{source.stopped=true;return stop(...args);};return source;}};
  });
  const page=await context.newPage();page.on('pageerror',e=>errors.push(e.message));
  const chapter=await(await context.request.get(origin+'/api/v1/readers-corner/novels/the-hollow-crown/chapters/1')).json();
  const event=chapter.events.find(e=>e.cinematic),index=chapter.passages.findIndex(p=>p.id===event.passage_id);
  await page.goto(origin+'/readers-corner/the-hollow-crown/read/1?passage='+chapter.passages[index-1].id);await page.waitForTimeout(350);
  return {page,context,chapter,event,index};
 }
 async function reach(page,id){
  const top=await page.locator(`[data-reader-passage="${id}"]`).evaluate(el=>scrollY+el.getBoundingClientRect().top-220);
  for(let i=0;i<60;i++){const current=await page.evaluate(()=>scrollY);if(Math.abs(current-top)<2)break;await page.mouse.wheel(0,Math.sign(top-current)*Math.min(100,Math.abs(top-current)));await page.waitForTimeout(180);}
  await page.waitForFunction(id=>document.querySelector('.reader-view').dataset.activePassage===id,id);await page.waitForTimeout(60);
 }
 const loops=page=>page.evaluate(()=>window.__sources.filter(s=>s.started&&!s.stopped&&s.loop&&s.output?.target!==0).map(s=>s.buffer?.duration));
 try{
  for(const width of [1440,768,390,320]){
   const {page,context,chapter,event,index}=await open(width);
   assert.equal(await page.locator('.reader-horror-overlay').count(),0);
   await page.getByRole('button',{name:'Enable Cinematic Horror',exact:true}).click();await page.waitForFunction(()=>document.querySelector('.reader-view').dataset.activePassage!=='');await page.waitForTimeout(600);
   assert.ok((await loops(page)).includes(8),'Chapter music did not start');
   await page.getByRole('button',{name:'Background Music: ON',exact:true}).click();await page.waitForTimeout(500);assert.ok(!(await loops(page)).includes(8),'Music did not stop');
   await page.getByRole('button',{name:'Ambient Sounds: ON',exact:true}).click();await page.waitForTimeout(300);assert.deepEqual(await loops(page),[]);
   await reach(page,event.passage_id);await page.locator('.reader-horror-overlay').waitFor();
   await reach(page,chapter.passages[index+1].id);
   await page.waitForFunction(()=>Number(getComputedStyle(document.querySelector('.reader-horror-creature')).opacity)>.98);
   const visual=await page.locator('.reader-horror-creature').evaluate(el=>({opacity:Number(getComputedStyle(el).opacity),width:el.getBoundingClientRect().width,height:el.getBoundingClientRect().height,loaded:el.complete&&el.naturalWidth===1024,zIndex:getComputedStyle(el.parentElement).zIndex}));
   assert.ok(visual.loaded&&visual.width>200&&visual.height>300&&visual.opacity>.98);assert.equal(visual.zIndex,'2');
   const recorded=await page.evaluate(()=>window.__sources.some(s=>s.buffer?.duration===6&&s.started&&!s.stopped));assert.equal(recorded,true);assert.deepEqual(await loops(page),[]);
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
   await page.screenshot({path:folder+`/ghost-maximum-${width}.png`});
   await page.locator('.reader-horror-overlay').waitFor({state:'detached',timeout:6000});
   await page.getByRole('button',{name:'Next chapter',exact:true}).click();await page.getByRole('heading',{name:'THE FOREST OF WHISPERING BONES',exact:true}).waitFor();await page.waitForTimeout(350);
   assert.equal(await page.getByRole('button',{name:'Background Music: OFF',exact:true}).count(),1);assert.deepEqual(await loops(page),[]);
   await page.reload();await page.getByRole('button',{name:'Background Music: OFF',exact:true}).waitFor();assert.equal(await page.getByRole('button',{name:'Ambient Sounds: OFF',exact:true}).count(),1);
   await page.getByRole('button',{name:'Start Reading with Sound',exact:true}).click();await page.waitForTimeout(350);assert.deepEqual(await loops(page),[]);
   await page.getByRole('button',{name:'Background Music: OFF',exact:true}).click();await page.waitForTimeout(300);assert.ok((await loops(page)).includes(8));
   results.push({width,manualWheelScrolling:true,continuesIntoNextPassage:true,visual,recordedWithMusicAndAmbienceOff:recorded,persistedAcrossChapterAndReload:true,backgroundResume:true});const video=await page.video().path();await context.close();fs.copyFileSync(video,folder+`/sequence-${width}.webm`);
  }
  const {page,context}=await open(1440);
  await page.goto(origin+'/login');await page.getByLabel('Email address',{exact:true}).fill('admin@reader-preview.invalid');await page.locator('input[name="password"]').fill('Local-reader-preview-2026!');await page.getByRole('button',{name:'Login',exact:true}).click();await page.waitForURL(origin+'/admin');
  await page.goto(origin+'/admin/readers-corner');await page.getByRole('button',{name:'The Hollow Crown · published',exact:true}).click();await page.getByRole('button',{name:'1. THE NIGHT THE MOON CRACKED',exact:true}).click();await page.getByRole('button',{name:/Passage 18 · jump-scare/}).click();
  await page.getByRole('button',{name:'Preview cinematic chapter',exact:true}).click();await page.getByRole('button',{name:'Preview Jump Scare',exact:true}).click();await page.locator('.reader-horror-creature').waitFor();await page.waitForFunction(()=>Number(getComputedStyle(document.querySelector('.reader-horror-creature')).opacity)>.98);
  assert.equal(await page.evaluate(()=>window.__sources.some(s=>s.buffer?.duration===6&&s.started&&!s.stopped)),true);await page.screenshot({path:folder+'/admin-preview.png'});results.push({adminRealTimelinePreview:true});await context.close();
  assert.deepEqual(errors,[]);fs.writeFileSync(folder+'/acceptance.json',JSON.stringify({origin,results,consoleErrors:errors,physicalDevices:false},null,2));console.log(JSON.stringify(results));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
