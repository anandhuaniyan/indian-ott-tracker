const {chromium}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs=require('fs');
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true}),page=await browser.newPage({viewport:{width:390,height:844}});
 await page.addInitScript(()=>localStorage.setItem('ott-consent',JSON.stringify({necessary:true,analytics:false,advertising:false})));
 const origin='http://127.0.0.1:8768',data=await(await page.request.get(origin+'/api/v1/readers-corner/novels/the-hollow-crown/chapters/1')).json();
 const event=data.events.find(e=>e.cinematic),index=data.passages.findIndex(p=>p.id===event.passage_id);
 const assets=[];for(const id of [event.visual_asset_id,event.asset_id])assets.push({id,status:(await page.request.get(origin+'/api/v1/readers-corner/assets/'+id)).status()});
 await page.goto(origin+'/readers-corner/the-hollow-crown/read/1?passage='+data.passages[index-1].id);
 await page.getByText('Reading settings',{exact:true}).click();await page.getByLabel('Cinematic Horror Mode',{exact:true}).check();await page.getByLabel('Enable jump scares',{exact:true}).check();await page.getByText('Reading settings',{exact:true}).click();await page.getByRole('button',{name:'Start Reading with Sound',exact:true}).click();await page.waitForTimeout(800);
 async function reach(id){await page.locator(`[data-reader-passage="${id}"]`).evaluate(async el=>{const top=scrollY+el.getBoundingClientRect().top-220;while(Math.abs(scrollY-top)>1){scrollTo(0,scrollY+Math.sign(top-scrollY)*Math.min(20,Math.abs(top-scrollY)));await new Promise(r=>setTimeout(r,24));}});await page.waitForTimeout(350);}
 await reach(event.passage_id);const before=await page.locator('.reader-horror-overlay').count();await reach(data.passages[index+1].id);const after=await page.locator('.reader-horror-overlay').count();
 const report={origin,chapterVersion:data.version,eventType:event.type,assets,overlayAtAuthoredPassage:before,overlayAfterOrdinaryForwardScroll:after};fs.mkdirSync('output/readers-visibility-fix',{recursive:true});fs.writeFileSync('output/readers-visibility-fix/'+(process.argv[2]||'before')+'.json',JSON.stringify(report,null,2));console.log(report);await browser.close();
})().catch(e=>{console.error(e);process.exitCode=1;});
