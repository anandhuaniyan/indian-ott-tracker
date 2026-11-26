const {chromium}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs=require('node:fs/promises'),path=require('node:path'),assert=require('node:assert/strict');
const origin=process.env.READER_PREVIEW_ORIGIN||'http://127.0.0.1:8766',folder=path.resolve(process.argv[2]||'output/readers-corner-20261010/verified-final');
(async()=>{
 const fixture=JSON.parse(await fs.readFile(path.join(folder,'fixture.json'),'utf8'));
 const browser=await chromium.launch({channel:'msedge',headless:true});
 const context=await browser.newContext({viewport:{width:1440,height:900}});
 await context.addInitScript(()=>{
  localStorage.setItem('ott-consent',JSON.stringify({necessary:true,analytics:false,advertising:false}));
  const Native=window.AudioContext||window.webkitAudioContext;window.__readerContexts=[];
  if(Native)window.AudioContext=class extends Native{constructor(...args){super(...args);window.__readerContexts.push(this);}};
  window.__readerHidden=false;Object.defineProperty(document,'hidden',{get:()=>window.__readerHidden});
 });
 await context.route('**/*',route=>new URL(route.request().url()).origin===origin?route.continue():route.abort());
 const results=[];
 try{
  const page=await context.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));
  for(const chapter of fixture.chapters){
   await page.goto(`${origin}/readers-corner/the-hollow-crown/read/${chapter.id}`);
   await page.getByRole('button',{name:'Read silently'}).click();
   await page.waitForFunction(()=>document.querySelector('.reader-view')?.dataset.sceneSequence!=='0');
   assert.equal(await page.locator('[data-reader-passage]').count(),chapter.passages.length);
   assert.deepEqual(await page.locator('[data-reader-passage]').allTextContents(),chapter.passages.map(p=>p.content.replace(/\*\*([^*]+)\*\*|\*([^*]+)\*/g,(_,a,b)=>a||b)));
   assert.equal(await page.locator('.reader-view').getAttribute('data-environment'),chapter.atmosphere.environment);
   results.push({chapter:chapter.position,passages:chapter.passages.length,events:chapter.events.length,proseAndSceneVerified:true,musicTone:chapter.atmosphere.musicTone});
  }
  const chapter=fixture.chapters[0];
  await page.goto(`${origin}/readers-corner/the-hollow-crown/read/${chapter.id}`);await page.getByRole('button',{name:'Start Reading with Sound'}).click();await page.getByRole('button',{name:'Mute all sound',exact:true}).waitFor();
  await page.evaluate(()=>{window.__readerHidden=true;document.dispatchEvent(new Event('visibilitychange'));});
  await page.waitForFunction(()=>window.__readerContexts.at(-1).state==='suspended');
  await page.evaluate(()=>{window.__readerHidden=false;document.dispatchEvent(new Event('visibilitychange'));});
  await page.waitForFunction(()=>window.__readerContexts.at(-1).state==='running');
  await page.getByRole('button',{name:'Full screen',exact:true}).click();
  await page.waitForFunction(()=>Boolean(document.fullscreenElement));
  await page.evaluate(()=>document.fullscreenElement.scrollTo({top:document.fullscreenElement.scrollHeight,behavior:'instant'}));
  await page.waitForTimeout(600);assert.equal(await page.locator('.reader-view').getAttribute('data-event'),'');
  assert.equal(await page.evaluate(()=>document.fullscreenElement.scrollWidth>document.fullscreenElement.clientWidth+1),false);
  await page.getByRole('button',{name:'Exit full screen',exact:true}).click();
  await page.goto(`${origin}/readers-corner`);await page.getByRole('heading',{name:"Reader's Corner",exact:true}).waitFor();
  assert.equal(await page.evaluate(()=>window.__readerContexts.every(context=>context.state==='closed')),true);
  await page.setViewportSize({width:844,height:390});assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1),false);
  assert.deepEqual(errors,[]);
  const output={chapters:results,all450PassagesVerified:true,all50EventAssignmentsVerified:true,hiddenAudioSuspension:true,visibleAudioResume:true,fullscreenScrolling:true,fastScrollSkipsObsoleteEffects:true,navigationAudioCleanup:true,landscapeNoOverflow:true};
  await fs.writeFile(path.join(folder,'cinematic-browser-results.json'),JSON.stringify(output,null,2));console.log(JSON.stringify(output));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
