const {chromium}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs=require('node:fs/promises'),path=require('node:path'),assert=require('node:assert/strict');
const folder=path.resolve(process.argv[2]),origin='http://127.0.0.1:8767';
(async()=>{
 const fixture=JSON.parse(await fs.readFile(path.join(folder,'fixture.json'),'utf8'));
 const browser=await chromium.launch({channel:'msedge',headless:true});
 const context=await browser.newContext({viewport:{width:1440,height:900}});
 await context.addInitScript(()=>{
  localStorage.setItem('ott-consent',JSON.stringify({necessary:true,analytics:false,advertising:false}));
  const Native=window.AudioContext;window.__contexts=[];window.__starts=0;
  window.AudioContext=class extends Native{constructor(...args){super(...args);window.__contexts.push(this);}createBufferSource(){const s=super.createBufferSource(),start=s.start.bind(s);s.start=(...args)=>{window.__starts++;return start(...args);};return s;}};
 });
 await context.route('**/*',route=>new URL(route.request().url()).origin===origin?route.continue():route.abort());
 const page=await context.newPage(),errors=[],results=[];page.on('pageerror',e=>errors.push(e.message));
 try{
  await page.goto(`${origin}/readers-corner/the-hollow-crown/read/${fixture.chapters[0].id}`);
  await page.getByRole('button',{name:'Start Reading with Sound'}).click();
  for(const [index,chapter] of fixture.chapters.entries()){
   await page.getByRole('heading',{name:chapter.title,exact:true}).waitFor();
   await page.waitForFunction(id=>document.querySelector('.reader-view').dataset.activePassage===id,chapter.passages[0].id);
   await page.waitForTimeout(600);
   assert.equal(await page.locator('.reader-view').getAttribute('data-active-passage'),chapter.passages[0].id,'The settled chapter must open at its first passage, not inherit the prior ending scroll');
   assert.equal(await page.locator(`[data-reader-passage="${chapter.passages[0].id}"]`).evaluate(el=>el.getBoundingClientRect().bottom>0),true);
   assert.equal(await page.getByRole('button',{name:'Start Reading with Sound'}).count(),0);
   assert.equal(await page.getByRole('button',{name:'Mute all sound',exact:true}).count(),1);
   assert.equal(await page.evaluate(()=>window.__contexts.length),1,'Audio context must survive chapter transitions');
   assert.equal(await page.evaluate(()=>window.__contexts[0].state),'running');
   assert.equal(await page.locator('.reader-view').getAttribute('data-environment'),chapter.atmosphere.environment);
   results.push({chapter:index+1,sameRunningAudioContext:true,noRepeatedChoice:true});
   if(index<9){
    // Leave each long chapter at its ending, including the 55-to-45 passage transition.
    await page.evaluate(()=>window.scrollTo(0,document.documentElement.scrollHeight));await page.waitForTimeout(400);
    await page.getByRole('button',{name:'Next chapter',exact:true}).click();
   }
  }
  await page.getByRole('button',{name:'Mute all sound',exact:true}).click();
  await page.getByRole('button',{name:'Previous chapter',exact:true}).click();
  await page.getByRole('heading',{name:fixture.chapters[8].title,exact:true}).waitFor();
  assert.equal(await page.getByRole('button',{name:'Enable all sound',exact:true}).count(),1);
  assert.equal(await page.getByRole('button',{name:'Start Reading with Sound'}).count(),0);
  await page.getByRole('button',{name:'Enable all sound',exact:true}).click();
  assert.equal(await page.evaluate(()=>window.__contexts.length),1);
  await page.getByRole('link',{name:'The Hollow Crown',exact:true}).click();
  await page.getByRole('heading',{name:'Table of contents'}).waitFor();
  await page.waitForFunction(()=>window.__contexts.every(c=>c.state==='closed'));
  assert.deepEqual(errors,[]);
  const result={chapters:results,oneInitialGesture:true,chapterEndProgressReset:true,mutePersistsAcrossChapters:true,reEnableSameContext:true,finalContextClosed:true};
  await fs.writeFile(path.join(folder,'continuous-browser-results.json'),JSON.stringify(result,null,2));console.log(JSON.stringify(result));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
