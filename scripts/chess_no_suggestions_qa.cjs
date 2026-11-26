// Production-bundle browser regression, local isolated fixtures only.
const fs=require('fs'),path=require('path'),assert=require('assert/strict');
process.env.PLAYWRIGHT_BROWSERS_PATH=path.resolve('tmp/games-controls-20261013/browsers');
const {chromium,webkit}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const engine=process.argv[2]||'chromium',origin='http://127.0.0.1:5389',out=path.resolve('tmp/chess-no-suggestions-20261018'),checks=[],errors=[],blocked=[],consoleErrors=[];
async function main(){let browser,context;try{
 browser=await ({chromium,webkit}[engine]).launch({headless:true,...(engine==='chromium'?{channel:'msedge'}:{})});
 context=await browser.newContext({hasTouch:true,viewport:{width:390,height:844}});
 await context.route('**/*',r=>{if(new URL(r.request().url()).origin===origin)return r.continue();blocked.push(r.request().url());return r.abort();});
 await context.addInitScript(()=>localStorage.setItem('ott-consent',JSON.stringify({necessary:true,analytics:false,advertising:false})));
 assert.equal((await context.request.post(origin+'/__games_test__/identity/player')).status(),200);
 const page=await context.newPage();page.on('pageerror',e=>errors.push(e.message));page.on('console',m=>{if(m.type()==='error')consoleErrors.push({text:m.text(),url:m.location().url});});page.on('response',r=>{if(r.status()>=500)errors.push(`HTTP ${r.status()} ${r.url()}`);});
 async function opening(){const response=await context.request.post(origin+'/__chess_selection__/opening');assert.equal(response.status(),200);const {code}=await response.json();await page.goto(origin+'/games/chess?room='+code);await page.locator('.chess-board').waitFor();await page.locator('[data-chess-square="e2"]').waitFor();}
 const sq=name=>page.locator(`[data-chess-square="${name}"]`);
 async function noSuggestions(){assert.equal(await page.getByRole('button',{name:/^Move to /}).count(),0);assert.equal(await page.getByRole('button',{name:'Cancel selection',exact:true}).count(),0);assert.equal(await page.locator('.chess-destinations').count(),0);}
 for(const [width,height]of [[320,844],[390,844],[430,932],[740,360],[768,1024],[1024,768],[1440,900]]){
  await page.setViewportSize({width,height});await opening();const before=await page.locator('.chess-layout').evaluate(e=>e.getBoundingClientRect().top+scrollY);
  await sq('g2').tap();await noSuggestions();assert.equal(await sq('g3').locator('.chess-target').count(),1);assert.equal(await sq('g4').locator('.chess-target').count(),1);
  const after=await page.locator('.chess-layout').evaluate(e=>e.getBoundingClientRect().top+scrollY);assert(Math.abs(before-after)<1,'Selection must not insert vertical space');
  assert.equal(await page.getByRole('combobox',{name:'Board finish'}).inputValue(),'classic');
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'No page overflow');
  const box=await page.locator('.chess-board').boundingBox();assert(box.x>=0&&box.x+box.width<=width+1);assert(Math.abs(box.width-box.height)<1);
  await page.screenshot({path:path.join(out,`${engine}-${width}x${height}.png`),fullPage:true});
  await sq('g4').tap();await page.locator('[data-chess-piece="g4"]').waitFor();checks.push(`${width}x${height}: targets, no row/spacing shift, board fit, direct touch move`);
 }
 await page.setViewportSize({width:1440,height:900});await opening();await sq('e2').scrollIntoViewIfNeeded();
 const a=await sq('e2').boundingBox(),b=await sq('e4').boundingBox();await page.mouse.move(a.x+a.width/2,a.y+a.height/2);await page.mouse.down();await page.mouse.move(b.x+b.width/2,b.y+b.height/2,{steps:8});await page.locator('[data-drag-ghost]').waitFor();await page.mouse.up();await page.locator('[data-chess-piece="e4"]').waitFor();await noSuggestions();checks.push('Real pointer drag e2→e4');
 await opening();await sq('e2').focus();await page.keyboard.press('Enter');await page.keyboard.press('Escape');assert.equal(await sq('e2').getAttribute('aria-pressed'),'false');await page.keyboard.press('Space');assert.equal(await sq('e2').getAttribute('aria-pressed'),'true');await page.keyboard.press('ArrowUp');await page.keyboard.press('ArrowUp');assert(await sq('e4').evaluate(e=>e===document.activeElement));await page.keyboard.press('Enter');await page.locator('[data-chess-piece="e4"]').waitFor();checks.push('Keyboard Space/Enter, arrows, Escape and direct move');
 errors.push(...consoleErrors.filter(e=>!blocked.includes(e.url)));assert.equal(errors.length,0,JSON.stringify(errors));
 }finally{await context?.close();await browser?.close();fs.writeFileSync(path.join(out,`${engine}-results.json`),JSON.stringify({checks,errors,consoleErrors,blocked,productionModified:false,physicalDevices:'NOT TESTED'},null,2));}console.log(JSON.stringify({engine,checks,errors,blocked},null,2));}
main().catch(e=>{console.error(e);process.exitCode=1;});
