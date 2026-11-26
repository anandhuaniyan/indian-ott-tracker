const fs=require('fs'),path=require('path'),assert=require('assert/strict');
process.env.PLAYWRIGHT_BROWSERS_PATH=path.resolve('tmp/games-controls-20261013/browsers');
const pw=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const engine=process.argv[2]||'chromium',origin='http://127.0.0.1:5396',out=path.resolve('tmp/chess-ultimate-20261020');
let browser,context,page;const results=[],errors=[];
async function main(){try{
 browser=await pw[engine].launch({headless:true,...(engine==='chromium'?{channel:'msedge'}:{})});
 context=await browser.newContext({hasTouch:true,viewport:{width:1440,height:1000},recordVideo:{dir:path.join(out,engine+'-premium-video')}});
 // Existing site-wide Google font CSS is deliberately replaced with an empty
 // local-test response, so offline fallback-font QA does not create artificial
 // resource errors. Every other unexpected external request remains blocked.
 await context.route('**/*',r=>{const u=new URL(r.request().url());return u.origin===origin?r.continue():u.origin==='https://fonts.googleapis.com'&&u.pathname==='/css2'?r.fulfill({status:200,contentType:'text/css',body:'/* isolated QA: system-font fallback */'}):r.abort();});
 await context.addInitScript(()=>localStorage.setItem('ott-consent',JSON.stringify({necessary:true,analytics:false,advertising:false})));
 assert.equal((await context.request.post(origin+'/__games_test__/identity/player')).status(),200);
 page=await context.newPage();page.on('pageerror',e=>errors.push(e.message));page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});page.on('response',r=>{if(r.status()>=500)errors.push(`HTTP ${r.status()} ${r.url()}`);});
 const sq=s=>page.locator(`[data-chess-square="${s}"]`);
 async function scenario(name){const response=await context.request.post(origin+'/__chess_history__/position/'+name);assert.equal(response.status(),200);const {code}=await response.json();await page.goto(origin+'/games/chess?room='+code);await page.locator('.chess-board').waitFor();return code;}
 for(const [width,height] of [[360,800],[390,844],[412,915],[667,375],[740,360],[915,412],[768,1024],[1440,1000]]){
  await page.setViewportSize({width,height});const code=await scenario('history');
  await page.getByRole('button',{name:'View move 1: e4'}).tap();assert.equal(await page.locator('.chess-board').getAttribute('data-history'),'true');
  assert.equal(await page.getByRole('button',{name:'View move 1: e4'}).getAttribute('aria-current'),'step');
  await page.getByRole('button',{name:'Return to current chess position'}).tap();
  await page.getByRole('button',{name:'Flip board'}).tap();assert.equal(await page.locator('.chess-board').getAttribute('data-orientation'),'black');
  await page.getByRole('button',{name:'Flip board'}).tap();
  await sq('g1').tap();await sq('f3').tap();await page.locator('[data-chess-piece="f3"]').waitFor();await page.waitForTimeout(300);
  assert.equal(await page.getByRole('button',{name:/^(Move to |Cancel selection)/}).count(),0);
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'Page overflow');
  await page.locator('.chess-rating-info summary').tap();assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'Expanded rating info overflow');await page.locator('.chess-rating-info summary').tap();
  assert(await page.locator('[data-chess-piece]').evaluateAll(nodes=>nodes.every(n=>{const a=n.getBoundingClientRect(),b=document.querySelector(`[data-chess-square="${n.dataset.chessPiece}"]`).getBoundingClientRect();return Math.abs(a.x-b.x)<1&&Math.abs(a.y-b.y)<1;})),'Piece alignment');
  const targets=await page.locator('.chess-notation button,.chess-board-tools button,.chess-review button').evaluateAll(ns=>ns.filter(n=>!n.disabled).map(n=>({text:n.textContent,rect:{w:n.getBoundingClientRect().width,h:n.getBoundingClientRect().height}})));
  assert(targets.every(t=>t.rect.w>=43&&t.rect.h>=43),'Primary touch target below 44px');
  await page.locator('.chess-layout').screenshot({path:path.join(out,`${engine}-premium-${width}x${height}.png`)});
  results.push({viewport:`${width}x${height}`,history:true,flip:true,tap:true,alignment:true,overflow:false,touchTargets:true});
 }
 await page.setViewportSize({width:390,height:844});await scenario('live-promotion');await sq('a7').tap();await sq('b8').tap();
 await page.getByRole('dialog',{name:'Choose promotion'}).waitFor();assert.equal(await page.locator('.chess-promotion svg').count(),4);
 assert(await page.getByRole('dialog').evaluate(d=>{const r=d.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight;}));
 await page.getByRole('dialog').evaluate(async d=>{await Promise.all(d.getAnimations().map(a=>a.finished));});
 await page.screenshot({path:path.join(out,engine+'-premium-promotion.png')});await page.getByRole('button',{name:'Promote to knight'}).tap();await page.locator('[data-chess-piece="b8"] svg[data-piece="N"]').waitFor({timeout:3000});
 await scenario('mate');await page.getByRole('button',{name:'Review game'}).tap();assert(await page.getByText('Move 0 / 1',{exact:true}).isVisible());await page.getByRole('button',{name:'Return to current chess position'}).tap();
 await page.locator('.chess-match-status').screenshot({path:path.join(out,engine+'-premium-result.png')});
 await scenario('opening');assert.equal(await page.getByRole('button',{name:'Sound off'}).getAttribute('aria-pressed'),'false');
 await page.getByRole('button',{name:'Sound off'}).tap();
 await Promise.race([page.getByRole('button',{name:'Sound on'}).waitFor(),page.getByText('Sound is unavailable in this browser. Your match remains fully playable.').waitFor()]);
 if(await page.getByRole('button',{name:'Sound on'}).count()){
  assert.equal(await page.getByRole('button',{name:'Sound on'}).getAttribute('aria-pressed'),'true');await page.reload();await page.getByRole('button',{name:'Sound on'}).waitFor();
  await page.getByRole('button',{name:'Sound on'}).tap();assert.equal(await page.getByRole('button',{name:'Sound off'}).getAttribute('aria-pressed'),'false');results.push({soundPreference:true});
 }else{assert.equal(await page.getByRole('button',{name:'Sound off'}).getAttribute('aria-pressed'),'false');results.push({soundPreference:'audio-unavailable-fallback-verified',physicalPlayback:'unverified'});}
 results.push({promotion:true,postGameReview:true});
 const reconnectCode=await scenario('history');await page.getByRole('button',{name:'View move 1: e4'}).tap();
 // Server-confirmed close of THIS synthetic room connection, never production.
 assert.equal((await context.request.post(origin+`/__games_test__/disconnect/${reconnectCode}/1`)).status(),200);
 await page.getByRole('button',{name:'Reconnect',exact:true}).waitFor();await page.getByRole('button',{name:'View previous chess move'}).tap();assert(await page.getByText('Move 0 / 2',{exact:true}).isVisible());
 await page.getByRole('button',{name:'Reconnect',exact:true}).tap();await page.getByText('Reconnecting',{exact:true}).waitFor({state:'hidden'});assert(await page.getByText('Move 0 / 2',{exact:true}).isVisible());results.push({disconnectedReadOnlyHistory:true,reconnectPreservesHistory:true});
 await page.setViewportSize({width:1440,height:1000});await scenario('opening');await page.getByRole('button',{name:'Focus table'}).click();
 await page.waitForFunction(()=>!!document.fullscreenElement||document.querySelector('.mp-display-error')?.textContent.includes('Full screen is unavailable'),null,{timeout:5000});
 if(await page.evaluate(()=>!!document.fullscreenElement)){
  await page.getByRole('button',{name:'Exit full screen'}).click();await page.waitForFunction(()=>!document.fullscreenElement,null,{timeout:5000});results.push({fullscreen:'entered-and-exited'});
 }else{assert(await page.getByText('Full screen is unavailable here. Your match remains playable below.').isVisible());results.push({fullscreen:'unavailable-fallback-verified'});}
 assert.equal(errors.length,0,JSON.stringify(errors));
 }finally{await context?.close();await browser?.close();fs.writeFileSync(path.join(out,engine+'-premium-checks.json'),JSON.stringify({results,errors},null,2));}}
main().catch(e=>{console.error(e);process.exitCode=1;});
