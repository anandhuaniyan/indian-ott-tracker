/* User-authorized local browser QA. No deployment, real accounts or production scores.
 * Run with the bundled Node runtime. Requires the existing loopback preview at 5191.
 * Engine observers only record real input/state; they never invoke actions or change rules.
 */
const {chromium} = require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const ROOT = path.resolve(__dirname, '..');
const PRODUCTION = process.env.GAMES_QA_PRODUCTION === '1';
const ORIGIN = PRODUCTION ? 'http://127.0.0.1:5192' : 'http://127.0.0.1:5191';
const SOURCE_ROOT = process.env.GAMES_QA_SOURCE_ROOT ? path.resolve(process.env.GAMES_QA_SOURCE_ROOT) : path.join(ROOT,'frontend');
assert(SOURCE_ROOT.startsWith(ROOT+path.sep),'QA source must stay inside the repository');
const OUT = process.env.GAMES_TOUCH_OUTPUT_DIR ? path.resolve(process.env.GAMES_TOUCH_OUTPUT_DIR) : path.join(ROOT, PRODUCTION ? 'tmp/games-release-20261008/evidence' : 'tmp/games-touch-20261008');
assert(OUT.startsWith(path.join(ROOT,'tmp')+path.sep),'QA evidence must stay inside repository tmp');
const REPORT_FILE=process.env.GAMES_TOUCH_REPORT || (process.argv.includes('--extended')&&process.argv.length===3?'extended-results.json':'results.json');
assert.equal(path.basename(REPORT_FILE),REPORT_FILE,'Report must stay inside the local artifact directory');
const PHONE = [320,360,375,390,412,430];
const OTHER = [{width:812,height:375},{width:768,height:1024},{width:1440,height:900}];
const report = {origin:ORIGIN,startedAt:new Date().toISOString(),browser:'Chromium / Microsoft Edge',
  touch:{hasTouch:true,isMobile:true,deviceScaleFactor:2,dispatch:'CDP Input.dispatchTouchEvent and Playwright touchscreen taps'},
  localFixture:{productionBuild:PRODUCTION,serializedHttpApi:!PRODUCTION,reason:PRODUCTION?'Independent SQLite WAL connections, real requests/responses; no HMR.':'Single-connection fixture uses serialized HTTP.'},
  documentCsp:process.env.GAMES_QA_CSP || null,
  arcade:[],cinema:[],multiplayer:[],failures:[],pageErrors:[],consoleMessages:[],networkFailures:[],blockedRequests:[],screenshots:[]};
let browser;
const liveContexts=new Set();
let maxContexts=0;
let localApiQueue=Promise.resolve();
// Bound fixture HTTP transport too: up to three contexts is not itself a bound
// on parallel assets. Forward real responses, with no retries/status exemptions.
const activeHttp=new Map(),pendingHttp=[];
let peakHttp=0,httpStarted=0,nextHttpStart=0,httpTimer;
function drainHttp(){
  clearTimeout(httpTimer);
  if(!pendingHttp.length||activeHttp.size>=2)return;
  const wait=Math.max(0,nextHttpStart-Date.now());
  if(wait){httpTimer=setTimeout(drainHttp,wait);return;}
  const entry=pendingHttp.shift();
  if(entry.ctx._qaClosing){entry.resolve(false);drainHttp();return;}
  activeHttp.set(entry.request,entry.ctx);peakHttp=Math.max(peakHttp,activeHttp.size);httpStarted++;
  nextHttpStart=Date.now()+60;entry.resolve(true);drainHttp();
}
function acquireHttp(request,ctx){return new Promise(resolve=>{pendingHttp.push({request,ctx,resolve});drainHttp();});}
function releaseHttp(request){
  const queued=pendingHttp.findIndex(entry=>entry.request===request);
  if(queued>=0){const [entry]=pendingHttp.splice(queued,1);entry.resolve(false);}
  activeHttp.delete(request);drainHttp();
}
const checkpoint = () => fs.writeFile(path.join(OUT,REPORT_FILE), JSON.stringify(report,null,2));
const delay = ms => new Promise(resolve=>setTimeout(resolve,ms));
async function until(read, predicate, label, timeout=8000) {
  const end=Date.now()+timeout;
  while(Date.now()<end){const value=await read();if(predicate(value))return value;await delay(35);}
  throw new Error('Timed out: '+label);
}
async function context(role,desktop=false) {
  const ctx=await browser.newContext(desktop?{viewport:{width:1440,height:900},hasTouch:false,isMobile:false,deviceScaleFactor:1}:{viewport:{width:390,height:844},hasTouch:true,isMobile:true,deviceScaleFactor:2});
  ctx._qaDesktop=desktop;
  // Fulfilled localhost documents lack Chromium's normal remote IP metadata;
  // allow only this disposable loopback origin to open its native room sockets.
  // No user profile/global browser flag or production permission is modified.
  if(PRODUCTION)await ctx.grantPermissions(['local-network-access'],{origin:ORIGIN});
  liveContexts.add(ctx);maxContexts=Math.max(maxContexts,liveContexts.size);
  assert(maxContexts<=3,'At most three isolated contexts; suites run sequentially');
  const close=ctx.close.bind(ctx);ctx.close=async()=>{
    ctx._qaClosing=true;
    for(const entry of pendingHttp.filter(entry=>entry.ctx===ctx)){pendingHttp.splice(pendingHttp.indexOf(entry),1);entry.resolve(false);}
    for(const session of ctx._qaSessions||[])await session.detach().catch(()=>{});
    for(const page of ctx.pages())await page.close().catch(()=>{});
    await ctx.request.dispose();await close();liveContexts.delete(ctx);
    for(const [request,owner] of activeHttp)if(owner===ctx)releaseHttp(request);
  };
  ctx._qaRole=role || 'guest';
  await ctx.route('**/*',async route=>{
    const url=new URL(route.request().url());
    if(url.origin!==ORIGIN || /\/score(?:\?|$)/.test(url.pathname)){
      report.blockedRequests.push({url:url.origin+url.pathname,method:route.request().method()});
      return route.abort('blockedbyclient');
    }
    if(!PRODUCTION&&url.pathname.startsWith('/api/')){
      // Preserve real requests/responses, but avoid concurrent use of the disposable
      // preview's single SQLite connection. WebSocket clients remain independent.
      const pending=localApiQueue.then(async()=>{
        try{const response=await route.fetch({maxRedirects:0});await route.fulfill({response});}
        catch(error){
          if(/Target.*closed|context.*closed|browser.*closed/i.test(error.message))return;
          // Route callbacks must not reject outside the suite's finally/cleanup path.
          report.networkFailures.push({url:url.origin+url.pathname,error:error.message});
          try{await route.abort('failed');}catch{}
        }
      });
      localApiQueue=pending.catch(()=>{});
      await pending;return;
    }
    if(PRODUCTION){
      const request=route.request();
      if(!await acquireHttp(request,ctx)){await route.abort().catch(()=>{});return;}
      try{
        const response=await route.fetch({maxRedirects:0,maxRetries:0,timeout:8000});
        // Keep every real HTTP status/body, including 5xx, for browser consumers
        // and the strict response/error gate. WebSockets remain browser-native.
        const headers={...response.headers()};
        if(process.env.GAMES_QA_CSP&&request.isNavigationRequest())headers['content-security-policy']=process.env.GAMES_QA_CSP;
        await route.fulfill({response,headers});
      }catch(error){
        const cancelled=request.failure()?.errorText==='net::ERR_ABORTED';
        if(!ctx._qaClosing&&!cancelled)report.networkFailures.push({url:request.url(),error:error.message});
        await route.abort().catch(()=>{});
      }finally{releaseHttp(request);}
    }else await route.continue();
  });
  await ctx.addInitScript(origin=>{
    const Native=window.WebSocket;
    window.WebSocket=class extends Native {
      constructor(url,protocols){const parsed=new URL(url,location.href);if(parsed.host!==new URL(origin).host)throw new Error('QA blocked non-local socket');super(url,protocols);}
    };
    window.__touchEvents=[];
    for(const type of ['pointerdown','pointerup','pointercancel'])document.addEventListener(type,e=>{
      window.__touchEvents.push({type,kind:e.pointerType,trusted:e.isTrusted,target:e.target.tagName});
    },true);
  },ORIGIN);
  if(role) {
    const response=await ctx.request.post(ORIGIN+'/__games_test__/identity/'+role,{maxRedirects:0});
    assert.equal(response.status(),303,'Local fixture identity');
  }
  return ctx;
}
async function newPage(ctx) {
  const page=await ctx.newPage();
  page.setDefaultTimeout(7000);
  page.on('pageerror',error=>report.pageErrors.push({url:page.url(),message:error.message}));
  page.on('console',message=>{
    if(!['error','warning'].includes(message.type()))return;
    const url=message.location().url;
    let normalized=url;try{const parsed=new URL(url);normalized=parsed.origin+parsed.pathname;}catch{}
    const expectedBlockedAsset=message.text().includes('ERR_BLOCKED_BY_CLIENT')&&report.blockedRequests.some(request=>request.url===normalized&&!normalized.startsWith(ORIGIN));
    // Guest auth probes and the unchanged 30-session/5-minute limiter are observable
    // during rapid QA restarts. Keep them in evidence; never exempt other endpoints.
    const localPath=url.startsWith(ORIGIN)?new URL(url).pathname:'';
    const expectedGuestAuth=ctx._qaRole==='guest'&&message.text().includes('status of 401')&&(/^\/api\/v1\/auth\/me$/.test(localPath)||/^\/api\/v1\/games\/[^/]+\/me$/.test(localPath));
    const expectedSessionThrottle=message.text().includes('status of 429')&&/^\/api\/v1\/games\/[^/]+\/session$/.test(localPath);
    report.consoleMessages.push({type:message.type(),url,text:message.text(),expectedBlockedAsset,expectedGuestAuth,expectedSessionThrottle});
  });
  page.on('response',res=>{if(res.status()>=500)report.networkFailures.push({url:res.url(),status:res.status()});});
  const cdp=await ctx.newCDPSession(page);
  (ctx._qaSessions||= []).push(cdp);
  // Consent deliberately reloads the site. Resolve it before installing observers.
  await page.goto(ORIGIN+'/games');
  const consent=page.getByRole('button',{name:'Reject optional',exact:true});
  await consent.waitFor();
  await Promise.all([page.waitForEvent('load'),ctx._qaDesktop?consent.click():consent.tap()]);
  if(PRODUCTION){
    const scripts=await page.locator('script[src]').evaluateAll(nodes=>nodes.map(node=>node.src));
    assert(scripts.some(url=>url.includes('/assets/index-')),'Real production bundle loaded');
    assert(!scripts.some(url=>url.includes('/@vite/client')||url.includes('/src/')),'No HMR/source module scripts');
    report.productionScripts=[...new Set([...(report.productionScripts||[]),...scripts])];
  }
  return {page,cdp};
}
async function layout(page) {
  await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
  const result=await page.evaluate(()=>{
    const root=document.documentElement;
    const selector='.game-toolbar button,.game-controls button,.game-editions button,.mp-btn,.cg-actions-bar button';
    const controls=[...document.querySelectorAll(selector)].map(el=>{
      const r=el.getBoundingClientRect();return {text:el.textContent.trim(),x:r.x,right:r.right,width:r.width,height:r.height,visible:r.width>0&&r.height>0};
    }).filter(r=>r.visible);
    const play=document.querySelector('.arcade-canvas,.mp-estate-board,.mp-five-board');
    const r=play?.getBoundingClientRect();
    return {width:innerWidth,height:innerHeight,client:root.clientWidth,page:root.scrollWidth,scrollX,
      clipped:controls.filter(r=>r.x < -1 || r.right > innerWidth+1),
      smallPrimary:controls.filter(r=>r.width<43.5 || r.height<43.5),
      field:r?{width:r.width,height:r.height,left:r.left,right:r.right}:null,
      pixels:play?.tagName==='CANVAS'?{width:play.width,height:play.height}:null,
      mobile:matchMedia('(pointer:coarse)').matches, maxTouchPoints:navigator.maxTouchPoints};
  });
  if(page.context()._qaDesktop)assert(!result.mobile&&result.maxTouchPoints===0,'Native desktop pointer context');
  else assert(result.mobile && result.maxTouchPoints>0,'Touch emulation enabled');
  assert(result.page<=result.client+1,`Page overflow: ${JSON.stringify(result)}`);
  assert.equal(result.scrollX,0,'Sideways page movement');
  assert.deepEqual(result.clipped,[],'Clipped primary controls');
  return result;
}
async function touch(cdp,type,points=[]) {
  await cdp.send('Input.dispatchTouchEvent',{type,touchPoints:points.map((p,i)=>({x:p.x,y:p.y,id:p.id??i+1,radiusX:2,radiusY:2,force:1}))});
}
async function gesture(cdp,points,duration=180,cancel=false) {
  await touch(cdp,'touchStart',[points[0]]);
  for(let i=1;i<points.length;i++){await delay(duration/(points.length-1));await touch(cdp,'touchMove',[points[i]]);}
  await touch(cdp,cancel?'touchCancel':'touchEnd');
}
async function center(page,locator) {
  await locator.scrollIntoViewIfNeeded();
  const b=await locator.boundingBox(); assert(b,'Visible touch target');
  return {x:b.x+b.width/2,y:b.y+b.height/2};
}
async function tap(page,locator) {
  const consent=page.getByRole('button',{name:'Reject optional',exact:true});
  if(await consent.isVisible())await Promise.all([page.waitForEvent('load'),consent.tap()]);
  if(page.context()._qaDesktop)await locator.click();else await locator.tap();
}
async function world(page,x,y) {
  const canvas=page.locator('.arcade-canvas');await canvas.scrollIntoViewIfNeeded();
  let b=await canvas.boundingBox();assert(b,'Canvas');
  let py=b.y+y*b.height/600;
  if(py<30 || py>page.viewportSize().height-30){await page.evaluate(delta=>scrollBy(0,delta),py-page.viewportSize().height/2);b=await canvas.boundingBox();}
  return {x:b.x+x*b.width/480,y:b.y+y*b.height/600};
}
async function tapWorld(page,x,y){const p=await world(page,x,y);await page.touchscreen.tap(p.x,p.y);}
async function observeEngines(page) {
  if(PRODUCTION){
    // Read the real engine reference from React's mounted canvas owner. No source
    // imports, prototype replacements, injected engine actions or altered bundle.
    await page.evaluate(()=>{window.__gameQA={calls:[],get latest(){
      const canvas=document.querySelector('.arcade-canvas');if(!canvas)return null;
      const key=Object.keys(canvas).find(key=>key.startsWith('__reactFiber$'));
      for(let fiber=canvas[key];fiber;fiber=fiber.return){
        for(let hook=fiber.memoizedState;hook&&typeof hook==='object';hook=hook.next){
          const engine=hook.memoizedState?.current;
          if(engine&&typeof engine.update==='function'&&typeof engine.controls==='function')return engine;
        }
      }return null;
    }}});
    assert(await state(page),'Mounted production engine found');return;
  }
  await page.evaluate(async()=>{
    const qa=window.__gameQA={latest:null,calls:[]};
    // Vite's current graph may use HMR timestamp URLs. Observe those exact modules,
    // not a second untimestamped copy whose prototypes are not used by the game.
    const loaded=performance.getEntriesByType('resource').map(r=>r.name);
    const modules=await Promise.all(['engine','arcadeEngines','physicsEngines','puzzleEngines','challengeEngines','featuredEngines'].map(name=>{
      const url=loaded.findLast(url=>new URL(url).pathname==='/src/games/'+name+'.js');
      return import(url||'/src/games/'+name+'.js');
    }));
    const prototypes=new Set();
    for(const module of modules)for(const Type of Object.values(module))if(typeof Type==='function'&&Type.prototype){
      let p=Type.prototype;while(p&&p!==Object.prototype){prototypes.add(p);p=Object.getPrototypeOf(p);}
    }
    for(const p of prototypes)for(const method of ['update','controls','action','pointer','key']){
      if(!Object.hasOwn(p,method)||typeof p[method]!=='function')continue;
      const original=p[method];p[method]=function(...args){
        qa.latest=this;
        if(['action','pointer','key'].includes(method)){qa.calls.push({method,args,engine:this.constructor.name});if(qa.calls.length>250)qa.calls.shift();}
        return original.apply(this,args);
      };
    }
  });
}
async function state(page) {
  return page.evaluate(()=>{
    const m=window.__gameQA.latest;if(!m)return null;
    const data={engine:m.constructor.name};
    for(const [key,value] of Object.entries(m)) {
      if(['visualRng','rng'].includes(key)||typeof value==='function')continue;
      if(['particles','floats','items','meteors','telegraphs','shots','falling'].includes(key)&&Array.isArray(value))continue;
      data[key]=value instanceof Set?[...value]:value;
    }
    data.controls=m.controls();data.calls=window.__gameQA.calls.slice(-30);
    return JSON.parse(JSON.stringify(data));
  });
}
async function pause(page) {
  const s=await state(page);if(s?.complete||s?.over)return;
  const button=page.getByRole('button',{name:'Pause',exact:true});
  if(await button.isEnabled())await tap(page,button);
}
async function resume(page) {
  const button=page.getByRole('button',{name:'Resume',exact:true});
  if(await button.isEnabled())await tap(page,button);
}
async function controlsTap(page,id) {
  const s=await state(page),control=s.controls.find(c=>c.id===id);
  assert(control,'Control '+id);await tap(page,page.locator('.game-controls').getByRole('button',{name:control.label,exact:true}));
}
async function playArcade(page,cdp,key) {
  const before=await state(page);
  switch(key) {
    case 'farm-build':
      await controlsTap(page,'crop:1');await tapWorld(page,108,260);
      assert.equal((await state(page)).plots[0]?.crop,1);break;
    case 'bubble-shooter':
      await tapWorld(page,140,240);assert.equal((await state(page)).shots,1);break;
    case 'fruit-merge':
      await tapWorld(page,310,240);assert.equal((await state(page)).id,1);break;
    case 'color-sort': {
      const tubes=before.tubes, from=tubes.findIndex(t=>t.length),to=tubes.findIndex(t=>!t.length);
      await controlsTap(page,'tube:'+from);assert.equal((await state(page)).selected,from);
      await controlsTap(page,'tube:'+to);assert.equal((await state(page)).moves,1);
      await controlsTap(page,'undo');assert.equal((await state(page)).moves,0);break;
    }
    case 'pixel-art': {
      const i=before.pattern.cells.indexOf(1),cell=400/before.pattern.width;
      await controlsTap(page,'paint:1');
      const start=await world(page,40+(i%before.pattern.width+.5)*cell,100+(Math.floor(i/before.pattern.width)+.5)*cell);
      await gesture(cdp,[start,{x:start.x+5,y:start.y}],90);
      assert((await state(page)).filled.includes(i));
      await controlsTap(page,'ArrowRight');assert.equal((await state(page)).focus,1);
      await controlsTap(page,'paint:'+before.pattern.cells[1]);await controlsTap(page,' ');
      assert((await state(page)).filled.includes(1));break;
    }
    case 'block-key':
      await controlsTap(page,before.controls[0].id);assert((await state(page)).moves>0);assert((await state(page)).score>0);break;
    case 'snake': {
      const a=await world(page,220,300),b={x:a.x,y:a.y-55};await gesture(cdp,[a,b]);
      const s=await state(page);assert(s.dir==='up'||s.queue.includes('up'),'Swipe turns snake');break;
    }
    case 'neon-lane':
      await controlsTap(page,'left');assert.equal((await state(page)).lane,0);break;
    case 'tower-drop':
      await tapWorld(page,240,300);{const after=await state(page);assert(PRODUCTION?(after.over||after.stack?.length>before.stack?.length||after.tower?.length>before.tower?.length||after.score>before.score):after.calls.some(c=>c.method==='action'&&['tap','drop',' '].includes(c.args[0])),'Drop changes real engine state');}break;
    case 'orbit-escape':
      await tapWorld(page,240,300);assert.notEqual((await state(page)).ring,before.ring);break;
    case 'color-rush':
      await controlsTap(page,'answer:'+before.answer);assert.equal((await state(page)).round,before.round+1);assert((await state(page)).score>0);break;
    case 'meteor-defender': {
      const a=await world(page,170,250),b={x:a.x+50,y:a.y-15};await gesture(cdp,[a,b]);
      assert((await state(page)).aim.x>170,'Aim follows drag');assert.equal((await state(page)).firing,false);
      await controlsTap(page,'left');assert((await state(page)).held.length===0);
      if(before.featured)await controlsTap(page,'auto');else {
        const fire=page.getByRole('button',{name:'Hold to fire',exact:true}),p=await center(page,fire);
        await touch(cdp,'touchStart',[p]);await delay(250);assert((await state(page)).held.includes(' '));await touch(cdp,'touchEnd');assert(!(await state(page)).held.includes(' '));
      }break;
    }
    case 'bridge-runner': {
      const p=await center(page,page.getByRole('button',{name:'Hold to grow · release to cross',exact:true}));
      await touch(cdp,'touchStart',[p]);await delay(180);assert((await state(page)).length>0);
      await touch(cdp,'touchCancel');await until(()=>state(page),s=>!s.holding,'Bridge cancellation releases hold',2000);assert.equal((await state(page)).phase,'grow');
      await touch(cdp,'touchStart',[p]);await delay(220);await touch(cdp,'touchEnd');await until(()=>state(page),s=>s.phase!=='grow','Bridge release crosses',2000);break;
    }
    case 'memory-blitz': {
      const s=await until(()=>state(page),s=>s.phase==='repeat','Memory preview');
      await controlsTap(page,'cell:'+s.sequence[0]);assert.equal((await state(page)).complete,true);assert((await state(page)).score>0);break;
    }
    case 'gravity-flip':
      await tapWorld(page,240,300);assert.notEqual((await state(page)).target,before.target);break;
    case 'number-merge-rush':
      await controlsTap(page,'col:0');assert.equal((await state(page)).col,0);assert((await state(page)).pending || (await state(page)).drops>0);break;
    case 'laser-maze': {
      const s=await until(()=>state(page),s=>s.preview<=0,'Maze preview');
      const choices=[['right',1],['down',s.n],['left',-1],['up',-s.n]],dir=choices.find(([,d])=>s.grid[s.player+d]===0);
      assert(dir,'Maze move');await controlsTap(page,dir[0]);assert((await state(page)).moves>0);break;
    }
    case 'movie-rush': {
      const p=await center(page,page.getByRole('button',{name:'← Move left',exact:true}));
      await touch(cdp,'touchStart',[p]);await delay(180);assert((await state(page)).x<before.x,'Held movement changes position');
      await touch(cdp,'touchCancel');
      // CDP acknowledges dispatch before the browser's pointer event can reach
      // React. Wait for the observed release; never inject a key-up or mask it.
      await until(()=>state(page),s=>s.held.length===0,'Movie Rush touch cancellation releases held movement',2000);
      const a=await world(page,180,400),b={x:a.x+55,y:a.y};await gesture(cdp,[a,b]);
      const s=await state(page);assert((s.targetX??s.x)>180,'Drag follows finger');assert(!s.drag);break;
    }
    default:throw new Error('No representative touch interaction for '+key);
  }
  const events=await page.evaluate(()=>window.__touchEvents);
  assert(events.some(e=>e.kind==='touch'&&e.trusted),'Genuine browser-generated touch reached DOM');
  return {action:'game-specific trusted touch interaction',after:await state(page),trustedTouchCount:events.filter(e=>e.trusted&&e.kind==='touch').length};
}
async function arcade(games) {
  const ctx=await context();const {page,cdp}=await newPage(ctx);
  try {
    for(const game of games) {
      for(const edition of ['classic','remix','daily']) {
        const row={key:game.key,edition,checks:[],status:'running'};report.arcade.push(row);
        try {
          await page.goto(ORIGIN+'/games/'+game.key);await page.locator('.game-editions').waitFor();await observeEngines(page);
          await tap(page,page.locator('.game-editions').getByRole('button',{name:new RegExp('^'+edition,'i')}));
          for(const width of PHONE) {
            await page.setViewportSize({width,height:844});
            const play=page.getByRole('button',{name:'Play '+game.title,exact:true});
            if(await play.isVisible())await tap(page,play);else await tap(page,page.getByRole('button',{name:'Restart',exact:true}));
            await until(()=>state(page),s=>s&&s.edition===edition,'Selected edition');
            const action=await playArcade(page,cdp,game.key);await pause(page);
            row.checks.push({viewport:page.viewportSize(),layout:await layout(page),action});
          }
          for(const size of OTHER){await page.setViewportSize(size);row.checks.push({viewport:size,layout:await layout(page),action:'paused layout / resizing'});}
          await page.setViewportSize({width:390,height:844});await tap(page,page.getByRole('button',{name:'Restart',exact:true}));
          if(edition==='remix'&&['movie-rush','meteor-defender','pixel-art'].includes(game.key)) {
            await page.locator('canvas').scrollIntoViewIfNeeded();const file=game.key+'-touch-390.png';await page.screenshot({path:path.join(OUT,file)});report.screenshots.push(file);
          }
          row.status='passed';console.log('PASS '+game.key+' / '+edition+' (6 touch plays + 3 resize layouts)');
        }catch(error){row.status='failed';row.error=error.message;report.failures.push({key:game.key,edition,error:error.message});await page.screenshot({path:path.join(OUT,game.key+'-'+edition+'-failure.png')}).catch(()=>{});console.error('FAIL '+game.key+' / '+edition+': '+error.message);}
        await checkpoint();
      }
    }
    // Browser-scroll cancellation and orientation while a control is held.
    await page.goto(ORIGIN+'/games/farm-build');await page.locator('.game-editions').waitFor();await observeEngines(page);await page.setViewportSize({width:390,height:844});
    await tap(page,page.getByRole('button',{name:'Play Farm & Build',exact:true}));
    const start=await world(page,110,260),scrollBefore=await page.evaluate(()=>scrollY);
    await gesture(cdp,[start,{x:start.x,y:start.y-90},{x:start.x,y:start.y-160}],280);
    await delay(150);assert((await state(page)).plots.every(p=>p===null),'Page pan must not plant');
    assert.notEqual(await page.evaluate(()=>scrollY),scrollBefore,'Tap-only canvas allows native page pan');
    report.shared={nativeCanvasPan:true,noAccidentalFarmPlant:true};
    await page.goto(ORIGIN+'/games/movie-rush');await page.locator('.game-editions').waitFor();await observeEngines(page);
    await tap(page,page.getByRole('button',{name:'Play Movie Rush',exact:true}));
    const held=await center(page,page.getByRole('button',{name:'← Move left',exact:true}));await touch(cdp,'touchStart',[held]);assert((await state(page)).held.length>0);
    await page.setViewportSize({width:812,height:375});await delay(120);assert.deepEqual((await state(page)).held,[],'Orientation clears held keys');await touch(cdp,'touchCancel');
    report.shared.orientationReleasesHeldInput=true;
  }finally{await ctx.close();}
}
async function cinema() {
  const dataset=await import(pathToFileURL(path.join(SOURCE_ROOT,'src/games/cineGuessData.js')).href);
  const curated={CINE_MOVIES:dataset.CINE_MOVIES,OTT_PLATFORMS:dataset.OTT_PLATFORMS};
  const ctx=await context();const {page}=await newPage(ctx);
  try {
    for(const mode of ['Blockbuster Showdown','Daily Cine Clue','Stream Marathon']) {
      const row={key:'cine-guess',mode,checks:[],status:'running'};report.cinema.push(row);
      try {
        for(const width of PHONE) {
          await page.setViewportSize({width,height:844});await page.goto(ORIGIN+'/games/cine-guess');
          await tap(page,page.getByRole('button',{name:new RegExp(mode)}));await tap(page,page.getByRole('button',{name:/Start Screening/}));
          const expected=await page.evaluate(({CINE_MOVIES,OTT_PLATFORMS})=>{
            const emojis=document.querySelector('.cg-emoji-banner').textContent.trim(),quote=document.querySelector('.cg-tagline-quote').textContent;
            const movie=CINE_MOVIES.find(m=>m.emojis.trim()===emojis&&quote.includes(m.tagline));
            return movie?{title:movie.title,ott:OTT_PLATFORMS.find(p=>p.key===movie.platformKey).iconText}:null;
          },curated);assert(expected,'Displayed clue identifies a curated movie');
          const input=page.getByRole('textbox',{name:'Guess movie title'});await input.waitFor();await tap(page,input);await input.fill(expected.title);
          await tap(page,page.getByRole('option').filter({hasText:expected.title}).first());
          await page.locator('.cg-ott-grid').waitFor();await tap(page,page.getByRole('button',{name:expected.ott,exact:true}));
          assert(await page.locator('.cg-ott-btn.correct-choice').count(),'OTT bonus accepted');
          await tap(page,page.getByRole('button',{name:/Next Film|See Final Box Office/}));
          row.checks.push({viewport:page.viewportSize(),layout:await layout(page),action:'mode/start/input/autocomplete/correct movie/correct OTT/next or results'});
        }
        for(const size of OTHER){await page.setViewportSize(size);row.checks.push({viewport:size,layout:await layout(page)});}
        row.status='passed';console.log('PASS CineGuess / '+mode);
      }catch(error){row.status='failed';row.error=error.message;report.failures.push({key:'cine-guess',mode,error:error.message});console.error('FAIL CineGuess / '+mode+': '+error.message);}
      await checkpoint();
    }
  }finally{await ctx.close();}
}
function roomObserver(page) {
  const observer={state:null,actions:[],errors:[]};
  page.on('websocket',ws=>{if(!ws.url().includes('/multiplayer/ws/'))return;
    ws.on('framereceived',({payload})=>{try{const data=JSON.parse(String(payload));if(data.state)observer.state=data;if(data.type==='ERROR')observer.errors.push(data.detail);}catch{}});
    ws.on('framesent',({payload})=>{try{observer.actions.push(JSON.parse(String(payload)));}catch{}});
  });return observer;
}
async function join(page,code,key) {
  // Fully unmount the prior room before clearing its saved key. A late previous
  // broadcast must not repopulate sessionStorage between clear and navigation.
  await page.goto(ORIGIN+'/games');
  await page.evaluate(key=>sessionStorage.removeItem('ott.games.room.'+key),key);
  await page.goto(ORIGIN+'/games/'+key+'?room='+code);await page.getByRole('button',{name:'Join room',exact:true}).waitFor();
  await page.getByRole('textbox',{name:'Have an invite?'}).fill(code);await tap(page,page.getByRole('button',{name:'Join room',exact:true}));
  await page.getByRole('button',{name:'Leave room',exact:true}).waitFor();
}
async function fixture(page,caseName) {
  await page.evaluate(()=>{for(const key of ['property-empire','five-lines','color-clash','reverse-chaos'])sessionStorage.removeItem('ott.games.room.'+key);});
  await page.goto(ORIGIN+'/__games_test__/motion');await tap(page,page.getByRole('button',{name:caseName,exact:true}));
  await page.waitForURL(/\/games\//);return new URL(page.url()).searchParams.get('room');
}
async function mpMove(page,cdp,observer,key) {
  const previous=observer.state.action_sequence;
  if(key==='property-empire') {
    const space=observer.state.board[39];
    await tap(page,page.getByRole('button',{name:`${space.name}, price ${space.price}`,exact:true}));await page.getByRole('dialog').waitFor();
    await checkDialog(page,'Property details');
    const d=await page.getByRole('dialog').boundingBox();assert(d.x>=0 && d.x+d.width<=page.viewportSize().width,'Tile dialog fits');
    await tap(page,page.getByRole('button',{name:'Close details',exact:true}));
    await tap(page,page.getByRole('button',{name:'Buy property',exact:true}));
  } else if(key==='five-lines') {
    const s=observer.state,index=s.legal_moves.findIndex(moves=>moves.length),card=s.hand[index];
    assert(index>=0,'Legal card');
    // The real two-deck hand can contain duplicate rank/suit labels. Select the
    // exact server hand index, not an ambiguous accessible-name lookup.
    const choice=page.locator('.mp-suit-hand button').nth(index);
    assert.equal(await choice.getAttribute('aria-label'),`Select ${card.value} of ${card.suit}`);
    await tap(page,choice);
    const [x,y]=s.legal_moves[index][0],square=page.locator('.mp-five-board button').nth(y*10+x);
    await tap(page,square);await page.getByRole('dialog',{name:'Confirm board move'}).waitFor();
    await checkDialog(page,'Five Lines confirmation');
    assert.equal(observer.state.action_sequence,previous,'Selection does not prematurely send move');
    await tap(page,page.getByRole('button',{name:'Confirm move',exact:true}));
  } else {
    const hand=page.locator('.mp-hand');await hand.scrollIntoViewIfNeeded();
    const h=await hand.boundingBox(),before=await hand.evaluate(el=>el.scrollLeft);
    await gesture(cdp,[{x:h.x+h.width-25,y:h.y+h.height/2},{x:h.x+25,y:h.y+h.height/2}],200);await delay(180);
    assert(await hand.evaluate(el=>el.scrollLeft)>before,'Native card hand scroll');assert.equal(await page.evaluate(()=>scrollX),0);
    const wild=page.getByRole('button',{name:key==='color-clash'?'Play Wild Wild':'Play Wild NO-U',exact:true});
    await tap(page,wild);await page.getByRole('dialog',{name:'Choose your wild play'}).waitFor();
    await checkDialog(page,'Wild play');
    await tap(page,page.getByRole('button',{name:'Blue',exact:true}));await tap(page,page.getByRole('button',{name:'Play wild card',exact:true}));
  }
  await until(()=>observer.state,s=>s.action_sequence>previous,'Server accepted touch move');
  assert.deepEqual(observer.errors,[],'No server rule/transport errors');
}
async function checkDialog(page,label){
  const dialog=page.getByRole('dialog');const box=await dialog.boundingBox(),size=page.viewportSize();
  assert(box&&box.x>=-1&&box.y>=-1&&box.x+box.width<=size.width+1&&box.y+box.height<=size.height+1,label+' fits visible viewport');
  const close=dialog.getByRole('button').last();await close.scrollIntoViewIfNeeded();
  const target=await close.boundingBox();assert(target.y>=-1&&target.y+target.height<=size.height+1,'Dialog close/action is reachable');
}
async function sixSeatChecks(page,other,cdp,a,b,host,key){
  const results=[];
  for(const difficulty of ['Easy','Normal','Hard']){
    const res=await host.request.post(ORIGIN+'/__games_test__/six/'+key+'/'+difficulty);assert.equal(res.status(),200);
    const {room_code:code}=await res.json();await join(page,code,key);await join(other,code,key);
    await until(()=>a.state,s=>s?.room_code===code&&s.players.length===6,'Six seats joined');
    const row={difficulty,seats:6,lobby:[],playing:[]};results.push(row);
    for(const size of [...PHONE.map(width=>({width,height:844})),...OTHER]){
      await page.setViewportSize(size);await other.setViewportSize(size);
      row.lobby.push({viewport:size,host:await layout(page),remote:await layout(other)});
      assert.equal(await page.locator('.mp-player').count(),6,'Six lobby panels');
    }
    await tap(page,page.getByRole('button',{name:'Start match',exact:true}));
    await until(()=>a.state,s=>s.room_code===code&&s.state==='PLAYING','Six-seat match started');
    await until(()=>b.state,s=>s.room_code===code&&s.state==='PLAYING','Remote six-seat match');
    for(const size of [...PHONE.map(width=>({width,height:844})),...OTHER]){
      await page.setViewportSize(size);await other.setViewportSize(size);
      row.playing.push({viewport:size,host:await layout(page),remote:await layout(other)});
      assert.equal(await page.locator('.mp-player').count(),6,'Six in-game player panels');
      if(size.width===320&&difficulty==='Normal')await page.screenshot({path:path.join(OUT,key+'-six-seats-320.png')});
    }
    await page.setViewportSize({width:390,height:844});await other.setViewportSize({width:390,height:844});
    // The leave-confirmation dialog is shared across every game, including six seats.
    await tap(page,page.getByRole('button',{name:'Leave room',exact:true}));await checkDialog(page,'Leave confirmation');
    await page.setViewportSize({width:812,height:375});await checkDialog(page,'Landscape leave confirmation');
    await tap(page,page.getByRole('dialog').getByRole('button',{name:'Cancel',exact:true}));
    await page.setViewportSize({width:390,height:844});
    row.action=await ordinaryMove(page,cdp,a,key);
    await until(()=>b.state,s=>s.action_sequence>=row.action.after,'Remote receives six-seat move');
    if(difficulty==='Normal'){
      const turn=b.state.current_turn,hand=JSON.stringify(b.state.hand),seats=b.state.players.map(p=>({id:p.id,is_bot:p.is_bot}));
      const cut=await host.request.post(ORIGIN+'/__games_test__/disconnect/'+code+'/'+b.state.you);assert.equal((await cut.json()).closed,1);
      const retry=other.getByRole('button',{name:'Reconnect',exact:true});await retry.waitFor();
      await until(()=>other.locator('.mp-play-area').evaluate(element=>element.disabled),Boolean,'Offline fieldset is disabled');
      await tap(other,retry);await until(()=>b.state,s=>s.room_code===code&&s.action_sequence>row.action.after,'Reconnected authoritative state');
      assert.equal(b.state.current_turn,turn,'Reconnect preserves turn');assert.equal(JSON.stringify(b.state.hand),hand,'Reconnect preserves private hand');
      assert.deepEqual(b.state.players.map(p=>({id:p.id,is_bot:p.is_bot})),seats,'Reconnect does not forfeit human seat');
      await until(()=>other.locator('.mp-play-area').evaluate(element=>element.disabled),value=>!value,'Actions restored');
      const revision=b.state.action_sequence;await other.reload();
      await until(()=>b.state,s=>s.room_code===code&&s.action_sequence>revision,'Reload auto-rejoins saved room');
      row.reconnect={serverClose1012:true,disabledWhileOffline:true,turnAndHandPreserved:true,seatPreserved:true,reloadRejoined:true};
    }
    assert.deepEqual(a.errors,[]);assert.deepEqual(b.errors,[]);
  }
  return results;
}
async function ordinaryMove(page,cdp,observer,key) {
  const s=observer.state,previous=s.action_sequence;
  assert.equal(s.current_turn,s.you,'First seat has first turn');
  if(key==='property-empire') {
    await tap(page,page.getByRole('button',{name:'Roll dice',exact:true}));
    await until(()=>observer.state,v=>v.action_sequence>previous,'Dice move');
    const buy=page.getByRole('button',{name:'Buy property',exact:true});
    if(await buy.isVisible()&&await buy.isEnabled()){
      const revision=observer.state.action_sequence;await tap(page,buy);
      await until(()=>observer.state,v=>v.action_sequence>revision,'Purchase acknowledged before next action');
    }
    const end=page.getByRole('button',{name:'End turn',exact:true});
    if(await end.isVisible()&&await end.isEnabled()){
      const revision=observer.state.action_sequence;await tap(page,end);
      await until(()=>observer.state,v=>v.action_sequence>revision,'End turn acknowledged before reconnect snapshot');
    }
  }else if(key==='five-lines')await mpMove(page,cdp,observer,key);
  else {
    const index=s.playable_indices?.[0],card=s.hand[index];
    if(!card)await tap(page,page.getByRole('button',{name:'Draw one card and end turn',exact:true}));
    else {
      await tap(page,page.getByRole('button',{name:`Play ${card.color} ${card.value}`,exact:true}).first());
      if(card.color==='Wild'){
        await page.getByRole('dialog',{name:'Choose your wild play'}).waitFor();
        await tap(page,page.getByRole('button',{name:'Blue',exact:true}));await tap(page,page.getByRole('button',{name:'Play wild card',exact:true}));
      }
    }
  }
  await until(()=>observer.state,v=>v.action_sequence>previous,'Ordinary touch move');
  assert.deepEqual(observer.errors,[],'Ordinary match rule/transport errors');
  return {before:previous,after:observer.state.action_sequence,latestHistory:observer.state.history?.at(-1)};
}
async function multiplayer(games) {
  for(const game of games) {
    const host=await context('player'),remote=await context('admin');
    const {page,cdp}=await newPage(host),{page:other}=await newPage(remote),a=roomObserver(page),b=roomObserver(other);
    const row={key:game.key,checks:[],status:'running'};report.multiplayer.push(row);
    try {
      // Genuine two-context lobby/invite flow, without fixture seeding.
      await page.goto(ORIGIN+'/games/'+game.key);await tap(page,page.getByRole('button',{name:'Create private room',exact:true}));
      await until(()=>a.state,s=>s?.state==='LOBBY','Host lobby');const room=a.state.room_code;
      await join(other,room,game.key);await until(()=>a.state,s=>s.players.length===2,'Second account joined');
      assert.equal(await other.getByRole('button',{name:'Start match',exact:true}).count(),0,'Host-only start');
      for(const width of PHONE){await page.setViewportSize({width,height:844});await other.setViewportSize({width,height:844});row.checks.push({phase:'lobby',viewport:page.viewportSize(),host:await layout(page),remote:await layout(other)});}
      await tap(page,page.getByRole('button',{name:'Start match',exact:true}));await until(()=>b.state,s=>s?.state==='PLAYING','Match start broadcast');
      await until(()=>a.state,s=>s?.state==='PLAYING','Host match start');
      row.lobby={room,host:a.state.you,remote:b.state.you,isolatedBrowserContexts:true};
      row.humanAction=await ordinaryMove(page,cdp,a,game.key);
      await until(()=>b.state,s=>s.action_sequence>row.humanAction.before,'Isolated human receives touch move');
      // Rare mechanics use new deterministic local rooms; never reset prior rooms.
      const scenario={'property-empire':'city-purchase','five-lines':'five-specials','color-clash':'colour-ai','reverse-chaos':'chaos-counters'}[game.key];
      for(const width of PHONE) {
        await page.setViewportSize({width,height:844});const code=await fixture(page,scenario);await join(page,code,game.key);
        await until(()=>a.state,s=>s.room_code===code&&s.state==='PLAYING','Fixture join');
        if(['color-clash','reverse-chaos'].includes(game.key)) {await join(other,code,game.key);await until(()=>b.state,s=>s.room_code===code,'Remote fixture');}
        const rev=a.state.action_sequence;await mpMove(page,cdp,a,game.key);
        if(['color-clash','reverse-chaos'].includes(game.key))await until(()=>b.state,s=>s.action_sequence>rev,'Remote move broadcast');
        row.checks.push({phase:'fixture-touch',room:code,viewport:page.viewportSize(),layout:await layout(page),revision:a.state.action_sequence,action:keyAction(game.key)});
      }
      for(const size of OTHER){await page.setViewportSize(size);row.checks.push({phase:'resize',viewport:size,layout:await layout(page)});}
      await page.setViewportSize({width:390,height:844});
      if(game.key==='property-empire'){
        if(await page.locator('.mp-camera-viewport').count()){
          await tap(page,page.getByRole('button',{name:'Zoom in',exact:true}));await tap(page,page.getByRole('button',{name:'Zoom in',exact:true}));
          const camera=page.locator('.mp-camera-viewport');await camera.scrollIntoViewIfNeeded();const box=await camera.boundingBox(),before=await camera.getAttribute('data-x');
          await gesture(cdp,[{x:box.x+box.width*.7,y:box.y+box.height*.5},{x:box.x+box.width*.3,y:box.y+box.height*.5}],220);await delay(120);
          assert.notEqual(await camera.getAttribute('data-x'),before,'Camera pan updates transform');assert.equal(await page.getByRole('dialog').count(),0,'Pan does not select');
          await tap(page,page.getByRole('button',{name:'Fit board',exact:true}));await layout(page);row.cameraPan=true;
        }else{
        await tap(page,page.getByLabel('Enlarge board'));const board=await page.locator('.mp-estate-board').boundingBox();assert(board.width>900,'Optional zoom');await layout(page);
        const scroll=page.locator('.mp-fitted-scroll.is-enlarged');await scroll.scrollIntoViewIfNeeded();const box=await scroll.boundingBox();
        const y=Math.max(40,Math.min(page.viewportSize().height-40,box.y+150));
        await gesture(cdp,[{x:box.x+box.width-30,y},{x:box.x+30,y}],220);await delay(120);
        assert(await scroll.evaluate(el=>el.scrollLeft)>0,'Native enlarged-board pan');assert.equal(await page.evaluate(()=>scrollX),0);
        row.enlargedBoardNativePan=true;
        await tap(page,page.getByLabel('Enlarge board'));await layout(page);await page.locator('.mp-estate-board').scrollIntoViewIfNeeded();
        }
      }else if(['color-clash','reverse-chaos'].includes(game.key))await page.locator('.mp-hand').scrollIntoViewIfNeeded();
      const file=game.key+'-touch-390.png';await page.screenshot({path:path.join(OUT,file)});report.screenshots.push(file);
      // A new context avoids a saved-room auto-reconnect, and tests Normal quick match.
      const bots=await context('player'),{page:bp,cdp:bc}=await newPage(bots),bo=roomObserver(bp);
      try{await bp.goto(ORIGIN+'/games/'+game.key);await tap(bp,bp.getByRole('button',{name:'Play vs computer',exact:true}));await until(()=>bo.state,s=>s?.state==='PLAYING','Computer match start');
        for(const width of PHONE){await bp.setViewportSize({width,height:844});row.checks.push({phase:'vs-computer',viewport:bp.viewportSize(),layout:await layout(bp)});}row.computer={difficulty:'Normal',players:bo.state.players.map(p=>({name:p.name,isBot:p.is_bot,difficulty:p.bot_difficulty})),action:await ordinaryMove(bp,bc,bo,game.key)};
      }finally{await bots.close();}
      if(PRODUCTION)row.sixSeats=await sixSeatChecks(page,other,cdp,a,b,host,game.key);
      row.status='passed';console.log('PASS multiplayer '+game.key+' (isolated lobby, six touch fixtures, Normal computer, resize)');
    }catch(error){row.status='failed';row.error=error.message;report.failures.push({key:game.key,error:error.message});await page.screenshot({path:path.join(OUT,game.key+'-failure.png')}).catch(()=>{});console.error('FAIL multiplayer '+game.key+': '+error.message);}
    finally{await host.close();await remote.close();await checkpoint();}
  }
}
function keyAction(key){return {'property-empire':'tile details/close/property purchase','five-lines':'card selection/legal tile/confirm move','color-clash':'native hand scroll/wild colour/confirmed play','reverse-chaos':'native hand scroll/NO-U wild/confirmed play'}[key];}
async function extendedGestures() {
  const ctx=await context(),{page,cdp}=await newPage(ctx);
  try {
    await page.setViewportSize({width:320,height:740});await page.goto(ORIGIN+'/games/pixel-art');await page.locator('.game-editions').waitFor();await observeEngines(page);
    await tap(page,page.getByRole('button',{name:'Play Pixel Art Puzzle',exact:true}));await controlsTap(page,'zoom');
    const pan=page.getByRole('button',{name:'Pan zoomed artwork',exact:true});if(await pan.isVisible())await tap(page,pan);
    const viewport=page.locator('.game-viewport');await viewport.scrollIntoViewIfNeeded();
    const b=await viewport.boundingBox(),y=Math.max(40,Math.min(page.viewportSize().height-40,b.y+200));
    const prior=await state(page),before=await viewport.evaluate(el=>el.scrollLeft);
    await gesture(cdp,[{x:b.x+b.width-25,y},{x:b.x+25,y}],240);await delay(160);
    const after=await viewport.evaluate(el=>el.scrollLeft);
    assert(after>before,'Zoomed Pixel artwork must be touch-pannable');assert.equal(await page.evaluate(()=>scrollX),0);
    const now=await state(page);assert.equal(now.filled.length,prior.filled.length,'Pan does not paint');assert.equal(now.mistakes,prior.mistakes,'Pan does not add corrections');
    report.extended={pixelZoomPan:true,scrollLeft:after,noAccidentalPaint:true,layout:await layout(page)};
    await page.screenshot({path:path.join(OUT,'pixel-zoom-pan-touch-320.png')});
  }finally{await ctx.close();}
}
async function nativeDesktop(games){
  report.desktop=[];
  report.desktopContext={hasTouch:false,isMobile:false,deviceScaleFactor:1,viewport:{width:1440,height:900},input:'native mouse/keyboard, not touch emulation'};
  const guest=await context(undefined,true);const {page}=await newPage(guest);
  try{
    for(const game of games.filter(game=>!['property-empire','five-lines','color-clash','reverse-chaos'].includes(game.key))){
      await page.goto(ORIGIN+'/games/'+game.key);
      if(game.key==='cine-guess'){
        await tap(page,page.getByRole('button',{name:/Blockbuster Showdown/}));await tap(page,page.getByRole('button',{name:/Start Screening/}));
        const input=page.getByRole('textbox',{name:'Guess movie title'});await input.fill('Dangal');assert.equal(await input.inputValue(),'Dangal');
      }else{
        await page.locator('.game-editions').waitFor();await observeEngines(page);
        await tap(page,page.getByRole('button',{name:'Play '+game.title,exact:true}));
        if(game.key==='movie-rush'){
          await page.locator('.game-viewport').click();const before=await state(page);
          await page.keyboard.down('ArrowLeft');await delay(180);await page.keyboard.up('ArrowLeft');
          await until(()=>state(page),s=>s.held.length===0,'Native desktop keyboard release');assert((await state(page)).x<before.x);
        }
        await pause(page);
      }
      report.desktop.push({key:game.key,status:'passed',layout:await layout(page),input:game.key==='cine-guess'?'mouse start and keyboard title entry':game.key==='movie-rush'?'mouse start, keyboard movement/release, pause':'mouse start and pause'});
    }
  }finally{await guest.close();}
  const host=await context('player',true);const native=await newPage(host);const observer=roomObserver(native.page);
  try{
    for(const key of ['property-empire','five-lines','color-clash','reverse-chaos']){
      const response=await host.request.post(ORIGIN+'/__games_test__/six/'+key+'/Normal');assert.equal(response.status(),200);
      const {room_code:code}=await response.json();await join(native.page,code,key);
      await until(()=>observer.state,s=>s?.room_code===code&&s.players.length===6,'Desktop six-seat lobby');
      const lobby=await layout(native.page);await tap(native.page,native.page.getByRole('button',{name:'Start match',exact:true}));
      await until(()=>observer.state,s=>s?.room_code===code&&s.state==='PLAYING','Desktop mouse starts match');
      report.desktop.push({key,status:'passed',lobby,layout:await layout(native.page),input:'mouse join/start; six-seat lobby and playing layout'});
    }
  }finally{await host.close();}
  assert.equal(report.desktop.length,23);console.log('PASS native desktop: all 23 routes / mouse start, keyboard and six-seat layouts');
}
(async()=>{
  await fs.mkdir(OUT,{recursive:true});
  const games=(await import(pathToFileURL(path.join(SOURCE_ROOT,'src/games/catalogue.js')).href)).GAMES;
  report.registry=games.map(g=>({key:g.key,title:g.title}));
  browser=await chromium.launch({headless:true,channel:'msedge'});
  try{
    const selected=process.argv.slice(2);
    if(!selected.length||selected.includes('--arcade'))await arcade(games.filter(g=>!['cine-guess','property-empire','five-lines','color-clash','reverse-chaos'].includes(g.key)&&(!process.env.GAMES_TOUCH_KEYS||process.env.GAMES_TOUCH_KEYS.split(',').includes(g.key))));
    if(!selected.length||selected.includes('--cinema'))await cinema();
    if(!selected.length||selected.includes('--multiplayer'))await multiplayer(games.filter(g=>['property-empire','five-lines','color-clash','reverse-chaos'].includes(g.key)&&(!process.env.GAMES_TOUCH_KEYS||process.env.GAMES_TOUCH_KEYS.split(',').includes(g.key))));
    if(!selected.length||selected.includes('--extended'))await extendedGestures();
    if(selected.includes('--desktop'))await nativeDesktop(games);
    assert.deepEqual(report.blockedRequests.filter(r=>r.url.startsWith(ORIGIN)),[],'No score submissions attempted');assert.deepEqual(report.pageErrors,[],'No uncaught browser errors');assert.deepEqual(report.networkFailures,[],'No server failures');
    assert.deepEqual(report.consoleMessages.filter(message=>message.type==='error'&&!message.expectedBlockedAsset&&!message.expectedGuestAuth&&!message.expectedSessionThrottle),[],'No unexpected browser console errors');
  }catch(error){report.failures.push({phase:'shared/safety',error:error.message,httpActive:[...activeHttp.keys()].map(request=>request.url()),httpQueued:pendingHttp.map(entry=>entry.request.url())});console.error(error);}
  finally{
    for(const ctx of [...liveContexts])await ctx.close().catch(()=>{});
    report.maxContexts=maxContexts;report.remainingContexts=liveContexts.size;
    if(liveContexts.size)report.failures.push({phase:'context-cleanup',error:'Browser contexts remain open'});
    clearTimeout(httpTimer);report.httpBound={transport:'Playwright route.fetch / real response forwarding, no retries; browser-native WebSockets',maxInFlight:peakHttp,minStartIntervalMs:60,started:httpStarted,remaining:activeHttp.size,queued:pendingHttp.length};
    if(activeHttp.size||pendingHttp.length)report.failures.push({phase:'http-cleanup',error:'Native HTTP leases remain after context cleanup'});
    try{report.fixtureAtEnd=await until(async()=>{const res=await fetch(ORIGIN+'/__games_test__/health');return res.json();},value=>value.connections===0,'All task room sockets closed',3000);}catch(error){report.failures.push({phase:'fixture-cleanup',error:error.message});}
    try{await browser.close();report.browserClosed=true;}catch(error){report.browserClosed=false;report.failures.push({phase:'browser-cleanup',error:error.message});}
    report.finishedAt=new Date().toISOString();report.passed=!report.failures.length;await checkpoint();
  }
  console.log('RESULT '+JSON.stringify({passed:report.passed,arcade:report.arcade.length,cinema:report.cinema.length,multiplayer:report.multiplayer.length,failures:report.failures.length,report:path.join(OUT,REPORT_FILE)}));
  if(!report.passed)process.exitCode=1;
})().catch(error=>{console.error(error);process.exitCode=1;});
