const { chromium }=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs=require('node:fs/promises');const path=require('node:path');const assert=require('node:assert/strict');
const folder=path.resolve(process.argv[2]||'output/readers-corner-20261010');
const origin=process.env.READER_PREVIEW_ORIGIN||'http://127.0.0.1:8766';
const results=[];
(async()=>{
 const fixture=JSON.parse(await fs.readFile(path.join(folder,'fixture.json'),'utf8'));
 const browser=await chromium.launch({channel:'msedge',headless:true});
 try {
  for(const width of [320,390,768,1440]) {
   const context=await browser.newContext({viewport:{width,height:900},reducedMotion:width===320?'reduce':'no-preference'});
   await context.addInitScript(()=>localStorage.setItem('ott-consent',JSON.stringify({necessary:true,analytics:false,advertising:false})));
   // Backend reads use the real isolated SQLite API. Abort all non-local traffic.
   await context.route('**/*',route=>new URL(route.request().url()).origin===origin?route.continue():route.abort());
   const page=await context.newPage(),errors=[];page.on('pageerror',error=>errors.push(error.message));
   await page.goto(origin+'/readers-corner');await page.getByRole('heading',{name:"Reader's Corner",exact:true}).waitFor();
   await page.getByRole('link',{name:'Enter the story'}).waitFor();
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1),false);
   await page.screenshot({path:path.join(folder,`library-${width}.png`),fullPage:true});
   await page.getByRole('searchbox',{name:'Search novels'}).fill('No such novel');await page.getByText('No novels match your search. Try another title or genre.').waitFor();
   await page.getByRole('searchbox',{name:'Search novels'}).fill('Hollow');await page.getByRole('heading',{name:'Search results'}).waitFor();
   await page.goto(origin+'/readers-corner/the-hollow-crown');await page.getByRole('heading',{name:'Table of contents'}).waitFor();
   assert.equal(await page.locator('.reader-chapter-list li').count(),10);assert.equal(await page.locator('script[data-page-jsonld]').evaluate(el=>JSON.parse(el.textContent)['@type']),'Book');
   await page.getByRole('link',{name:'Start Reading',exact:true}).click();
   const root=page.locator('.reader-view');await root.waitFor();
   await page.getByRole('button',{name:'Read silently'}).click();
   await page.waitForFunction(()=>document.querySelector('.reader-view').dataset.sceneSequence!=='0');
   const first=fixture.chapters[0];
   assert.equal(await page.locator('[data-reader-passage]').count(),first.passages.length);
   assert.deepEqual(await page.locator('[data-reader-passage]').allTextContents(),first.passages.map(p=>p.content.replace(/\*\*([^*]+)\*\*|\*([^*]+)\*/g,(_,a,b)=>a||b)));
   await page.locator('.reader-settings summary').click();await page.getByRole('combobox',{name:'Reading theme'}).selectOption('light');
   await page.getByRole('slider',{name:'Font size'}).fill('24');assert.ok((await root.getAttribute('class')).includes('reader-theme-light'));
   await page.getByRole('combobox',{name:'Reading theme'}).selectOption('plain');assert.equal(await page.locator('.reader-effect').count(),0);
   await page.getByRole('combobox',{name:'Reading theme'}).selectOption('cinematic');await page.locator('.reader-settings summary').click();
   if(width===320)assert.equal(await root.getAttribute('data-motion'),'reduced');
   const event=first.events.find(e=>e.type==='suspense'),index=first.passages.findIndex(p=>p.id===event.passage_id);
   // Restore just before the event, then advance one passage at normal reading pace.
   await page.goto(origin+`/readers-corner/the-hollow-crown/read/${first.id}?passage=${first.passages[index-1].id}`);
   await root.waitFor();await page.getByRole('button',{name:'Read silently'}).click();
   await page.waitForFunction(id=>document.querySelector('.reader-view').dataset.activePassage===id,first.passages[index-1].id);
   await page.waitForTimeout(750);
   await page.locator(`[data-reader-passage="${event.passage_id}"]`).evaluate(async el=>{
    const top=scrollY+el.getBoundingClientRect().top-Math.min(innerHeight*.85,Math.max(Math.min(innerHeight*.3,220),document.querySelector('.reader-toolbar').getBoundingClientRect().bottom+32));
    while(Math.abs(scrollY-top)>1){scrollTo(0,scrollY+Math.sign(top-scrollY)*Math.min(20,Math.abs(top-scrollY)));await new Promise(resolve=>setTimeout(resolve,24));}
   });
   await page.waitForFunction(()=>document.querySelector('.reader-view').dataset.event==='suspense');
   const sequence=await root.getAttribute('data-scene-sequence');
   await page.locator(`[data-reader-passage="${first.passages[index-1].id}"]`).evaluate(el=>window.scrollTo({top:scrollY+el.getBoundingClientRect().top-Math.min(innerHeight*.85,Math.max(Math.min(innerHeight*.3,220),document.querySelector('.reader-toolbar').getBoundingClientRect().bottom+32)),behavior:'instant'}));
   await page.waitForTimeout(400);assert.equal(await root.getAttribute('data-event'),'');
   await page.waitForTimeout(750);await page.locator(`[data-reader-passage="${event.passage_id}"]`).evaluate(el=>window.scrollTo({top:scrollY+el.getBoundingClientRect().top-Math.min(innerHeight*.85,Math.max(Math.min(innerHeight*.3,220),document.querySelector('.reader-toolbar').getBoundingClientRect().bottom+32)),behavior:'instant'}));
   await page.waitForTimeout(450);assert.equal(await root.getAttribute('data-event'),'');
   await page.waitForTimeout(2100);
   const stored=await page.evaluate(()=>JSON.parse(localStorage.getItem('ott-reader-anonymous-v1')));assert.ok(stored.progress[0].passage_id);
   const saved=stored.progress[0];
   await page.goto(origin+`/readers-corner/the-hollow-crown/read/${saved.chapter_id}?passage=${saved.passage_id}`);await root.waitFor();
   await page.getByRole('button',{name:'Read silently'}).click();
   await page.waitForFunction(id=>document.querySelector('.reader-view').dataset.activePassage===id,saved.passage_id);assert.equal(await root.getAttribute('data-event'),'');
   await page.getByRole('button',{name:'Bookmark passage',exact:true}).click();
   const bookmarks=await page.evaluate(()=>JSON.parse(localStorage.getItem('ott-reader-anonymous-v1')).bookmarks);assert.equal(bookmarks.length,1);
   await page.getByRole('button',{name:'Remove bookmark',exact:true}).click();
   await page.getByRole('button',{name:'Next chapter'}).click();await page.getByRole('heading',{name:fixture.chapters[1].title,exact:true}).waitFor();
   assert.equal(await root.getAttribute('data-environment'),fixture.chapters[1].atmosphere.environment);
   if(width===390) {
    await page.getByRole('button',{name:'Enable all sound',exact:true}).click();
    await page.getByRole('button',{name:'Mute all sound',exact:true}).waitFor();await page.getByRole('button',{name:'Mute all sound',exact:true}).click();
   } else assert.equal(await page.getByRole('button',{name:'Read silently'}).count(),0,'The silent choice must persist across chapter navigation');
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1),false);
   await page.screenshot({path:path.join(folder,`reader-${width}.png`)});
   await page.goto(origin+'/admin/readers-corner');await page.getByRole('link',{name:'Sign in as an administrator'}).waitFor();assert.equal(await page.getByRole('button',{name:'Publish current drafts'}).count(),0);
   assert.deepEqual(errors,[]);results.push({width,realSQLiteApi:true,allTenChapters:true,prosePreserved:true,normalTrigger:true,replayGuard:true,bookmarkRestore:true,chapterTransition:true,plainMode:true,noOverflow:true});
   await context.close();
  }
  await fs.writeFile(path.join(folder,'browser-results.json'),JSON.stringify(results,null,2));console.log(JSON.stringify(results));
 } finally {await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1});
