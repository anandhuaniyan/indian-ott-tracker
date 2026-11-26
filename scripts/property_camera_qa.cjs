// Isolated loopback production-build QA. Genuine CDP multi-touch, no production writes.
const {chromium}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const assert=require('node:assert/strict'),fs=require('node:fs/promises'),path=require('node:path');
const origin='http://127.0.0.1:5192',out=path.resolve(__dirname,'..',process.env.PROPERTY_CAMERA_QA_OUTPUT_DIR||'tmp/property-camera-20261009/evidence');
assert(out.startsWith(path.resolve(__dirname,'../tmp')+path.sep),'QA output must stay inside workspace tmp');
const sizes=[[320,844],[390,844],[430,900],[667,375],[740,360],[812,375],[915,412],[1440,900]];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function touch(cdp,type,points){await cdp.send('Input.dispatchTouchEvent',{type,touchPoints:points.map((p,i)=>({x:p.x,y:p.y,id:i+1,radiusX:2,radiusY:2,force:1}))});}
async function pinch(cdp,b,expand=true){
  const x=b.x+b.width*.5,y=b.y+b.height*.5,a=b.width*.10,z=b.width*.30;
  const start=expand?a:z,end=expand?z:a;
  await touch(cdp,'touchStart',[{x:x-start,y},{x:x+start,y}]);
  for(let i=1;i<=12;i++){const d=start+(end-start)*i/12;await touch(cdp,'touchMove',[{x:x-d,y},{x:x+d,y}]);await sleep(20);}
  await touch(cdp,'touchEnd',[]);await sleep(100);
}
async function drag(cdp,b){
  const start={x:b.x+b.width*.65,y:b.y+b.height*.6};await touch(cdp,'touchStart',[start]);
  for(let i=1;i<=10;i++){await touch(cdp,'touchMove',[{x:start.x-b.width*.25*i/10,y:start.y-b.height*.18*i/10}]);await sleep(20);}
  await touch(cdp,'touchEnd',[]);await sleep(100);
}
async function read(view){return view.evaluate(e=>({zoom:+e.dataset.zoom,x:+e.dataset.x,y:+e.dataset.y,width:e.getBoundingClientRect().width,height:e.getBoundingClientRect().height}));}
async function visibleTile(page){return page.locator('.mp-camera-viewport').evaluate(view=>{
  const b=view.getBoundingClientRect();
  for(const tile of view.querySelectorAll('.mp-estate-space')){const r=tile.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2;
    if(x>b.left+3&&x<b.right-3&&y>b.top+3&&y<b.bottom-3&&y>0&&y<innerHeight){const hit=document.elementFromPoint(x,y);if(tile.contains(hit))return {x,y,name:tile.getAttribute('aria-label').split(', price')[0]};}}
  return null;
});}
(async()=>{
  await fs.mkdir(out,{recursive:true});const browser=await chromium.launch({channel:'msedge',headless:true});const report={checks:[],errors:[],videos:[],multitouch:'CDP two simultaneous touch contacts; not physical-device sign-off'};
  try{
    for(const [width,height] of sizes){
      const mobile=width!==1440,record=width===390;
      const ctx=await browser.newContext({viewport:{width,height},hasTouch:mobile,isMobile:mobile,...(record?{recordVideo:{dir:out,size:{width:390,height:844}}}:{})});
      let page,cdp,closing=false,queue=Promise.resolve();
      try{
        await ctx.grantPermissions(['local-network-access'],{origin});
        // Single active HTTP request per context, paced starts, actual statuses;
        // room WebSockets stay native. Avoid Windows QA socket exhaustion.
        await ctx.route('**/*',async route=>{
          const url=new URL(route.request().url());
          if(url.origin!==origin||/\/score$/.test(url.pathname)){report.errors.push('Unexpected external/score request: '+url);await route.abort();return;}
          const task=queue.then(async()=>{
            if(closing){await route.abort().catch(()=>{});return;}
            let response;
            try{await sleep(100);response=await route.fetch({maxRedirects:0,maxRetries:0,timeout:8000});await route.fulfill({response});}
            catch(e){if(!closing)report.errors.push('HTTP transport: '+e.message);await route.abort().catch(()=>{});}
            finally{await response?.dispose();}
          });queue=task.catch(()=>{});await task;
        });
        await ctx.request.post(origin+'/__games_test__/identity/player');
        const fixture=await ctx.request.post(origin+'/__games_test__/motion/city-detention');assert(fixture.ok());const room=new URL(fixture.url()).searchParams.get('room');assert(room);
        page=await ctx.newPage();const actions=[],states=[];
        page.on('pageerror',e=>report.errors.push(e.message));page.on('console',m=>{if(m.type()==='error')report.errors.push(m.text());});page.on('response',r=>{if(r.status()>=500)report.errors.push(`${r.status()} ${r.url()}`);});
        page.on('websocket',ws=>{ws.on('framesent',f=>{const d=JSON.parse(String(f.payload));if(d.action!=='PING')actions.push(d);});ws.on('framereceived',f=>{const d=JSON.parse(String(f.payload));if(d.state)states.push(d);if(d.type==='ERROR')report.errors.push(d.detail);});});
        await page.goto(origin+'/games/property-empire?room='+room);const consent=page.getByRole('button',{name:'Reject optional',exact:true});if(await consent.isVisible())await consent.click();
        await page.getByRole('button',{name:'Join room',exact:true}).click();
        const view=page.locator('.mp-camera-viewport');await view.waitFor();await sleep(350);await view.scrollIntoViewIfNeeded();
        assert.equal(await page.locator('.mp-estate-space').count(),40);let b=await view.boundingBox();const board=await page.locator('.mp-estate-board').boundingBox();
        assert(Math.abs(board.width-board.height)<1);assert(board.width<=b.width+1&&board.height<=b.height+1);assert(b.width<=width&&b.height<=height);
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
        const before=actions.length,selected=await page.locator('.mp-estate-space[aria-pressed="true"]').getAttribute('aria-label');
        if(record){await page.locator('.mp-camera').evaluate(e=>e.scrollIntoView({block:'start'}));b=await view.boundingBox();await page.screenshot({path:path.join(out,'01-overview-390.png')});await sleep(900);}
        cdp=await ctx.newCDPSession(page);
        if(mobile)await pinch(cdp,b);else {await page.getByRole('button',{name:'Zoom in',exact:true}).click();await page.getByRole('button',{name:'Zoom in',exact:true}).click();}
        assert((await read(view)).zoom>1.5,JSON.stringify({camera:await read(view),box:b,scripts:await page.locator('script[src]').evaluateAll(es=>es.map(e=>e.src))}));await view.scrollIntoViewIfNeeded();b=await view.boundingBox();
        if(mobile){const anchored=await read(view);assert(Math.abs(anchored.x+anchored.width*(anchored.zoom-1)/2)<2,'Pinch preserves midpoint board coordinate');}
        if(record){await page.locator('.mp-camera').evaluate(e=>e.scrollIntoView({block:'start'}));await page.screenshot({path:path.join(out,'02-zoom-390.png')});await sleep(900);b=await view.boundingBox();}
        const prePan=await read(view);
        if(mobile)await drag(cdp,b);else {await page.mouse.move(b.x+b.width*.6,b.y+b.height*.6);await page.mouse.down();await page.mouse.move(b.x+b.width*.35,b.y+b.height*.4,{steps:12});await page.mouse.up();}
        const postPan=await read(view);assert(Math.abs(prePan.x-postPan.x)+Math.abs(prePan.y-postPan.y)>5);
        assert.equal(await page.getByRole('dialog').count(),0,'Pan never opens tile details');assert.equal(actions.length,before,'Camera never sends gameplay actions');
        assert.equal(await page.locator('.mp-estate-space[aria-pressed="true"]').getAttribute('aria-label'),selected,'Pan never selects a tile');
        if(record){await page.locator('.mp-camera').evaluate(e=>e.scrollIntoView({block:'start'}));await page.screenshot({path:path.join(out,'03-pan-390.png')});await sleep(900);}
        for(let i=0;i<8;i++){await page.getByRole('button',{name:'Pan left',exact:true}).click();await page.getByRole('button',{name:'Pan up',exact:true}).click();}await view.scrollIntoViewIfNeeded();
        let tile=await visibleTile(page);assert(tile,'An accurately hit-tested tile is visible');
        if(mobile)await page.touchscreen.tap(tile.x,tile.y);else await page.mouse.click(tile.x,tile.y);
        const dialog=page.getByRole('dialog',{name:tile.name,exact:true});await dialog.waitFor();await sleep(300);const d=await dialog.boundingBox();assert(d.x>=0&&d.x+d.width<=width+1&&d.y>=0&&d.y+d.height<=height+1);
        assert(await dialog.evaluate(e=>!e.closest('.mp-camera-viewport')),'Details outside transform');
        if(record){await page.screenshot({path:path.join(out,'04-details-390.png')});await sleep(1200);}
        await page.getByRole('button',{name:'Close details',exact:true}).click();
        await page.getByRole('button',{name:'Fit board',exact:true}).click();assert.equal((await read(view)).zoom,1);assert.equal((await read(view)).x,0);
        await view.scrollIntoViewIfNeeded();if(record){await page.locator('.mp-camera').evaluate(e=>e.scrollIntoView({block:'start'}));await page.screenshot({path:path.join(out,'05-fit-390.png')});await sleep(900);}
        if(mobile){
          b=await view.boundingBox();await touch(cdp,'touchStart',[{x:b.x+b.width*.4,y:b.y+b.height*.5}]);await touch(cdp,'touchCancel',[]);
          assert.equal(await page.getByRole('dialog').count(),0);tile=await visibleTile(page);await page.touchscreen.tap(tile.x,tile.y);await page.getByRole('dialog',{name:tile.name,exact:true}).waitFor();await page.getByRole('button',{name:'Close details',exact:true}).click();
        }
        for(let i=0;i<7;i++){const plus=page.getByRole('button',{name:'Zoom in',exact:true});if(await plus.isDisabled())break;await plus.click();}
        assert.equal((await read(view)).zoom,4);for(let i=0;i<6;i++)await page.getByRole('button',{name:'Pan right',exact:true}).click();const limit=await read(view);assert(limit.x>=-3*limit.width-1 && limit.x<=0,JSON.stringify(limit));
        await page.getByRole('button',{name:'Follow token',exact:true}).click();await sleep(650);const followed=await read(view);assert(followed.x!==limit.x||followed.y!==limit.y,'Follow brings current token into view');
        await page.getByRole('button',{name:'Zoom out',exact:true}).click();await page.getByRole('button',{name:'Resume follow',exact:true}).waitFor();await page.getByRole('button',{name:'Resume follow',exact:true}).click();
        await page.getByRole('button',{name:'Roll dice',exact:true}).click();
        await page.waitForFunction(()=>document.querySelector('.mp-moving-piece'));
        const rotated={width:height,height:width};await page.setViewportSize(rotated);await sleep(300);assert((await read(view)).zoom>1);
        await page.setViewportSize({width,height});await sleep(400);
        assert.equal(actions.filter(a=>a.action==='ROLL_DICE').length,1);assert(states.some(s=>s.history.some(h=>h.includes('rolled'))));
        await page.getByRole('button',{name:'Fit board',exact:true}).click();await view.scrollIntoViewIfNeeded();
        const disconnected=await ctx.request.post(origin+`/__games_test__/disconnect/${room}/1`);assert(disconnected.ok());await page.getByRole('button',{name:'Reconnect',exact:true}).waitFor();await page.getByRole('button',{name:'Reconnect',exact:true}).click();await page.waitForFunction(()=>!document.querySelector('.mp-play-area').disabled);
        assert.equal((await read(view)).zoom,1);assert.equal(await page.locator('.mp-estate-space').count(),40);
        const prose=page.locator('#mp-estate-action-desk > p').nth(1);await prose.scrollIntoViewIfNeeded();const pb=await prose.boundingBox(),scrollBefore=await page.evaluate(()=>scrollY);
        if(mobile){const start={x:pb.x+pb.width/2,y:pb.y+pb.height/2};await touch(cdp,'touchStart',[start]);for(let i=1;i<=6;i++){await touch(cdp,'touchMove',[{x:start.x,y:Math.max(5,start.y-50*i/6)}]);await sleep(20);}await touch(cdp,'touchEnd',[]);await sleep(200);}
        else {await page.mouse.move(pb.x+pb.width/2,pb.y+pb.height/2);await page.mouse.wheel(0,100);await sleep(200);}
        assert.notEqual(await page.evaluate(()=>scrollY),scrollBefore,'Page scrolling outside board remains usable');
        let fullscreen=false;
        if(!mobile&&await page.getByRole('button',{name:'Fullscreen',exact:true}).count()){
          await page.getByRole('button',{name:'Zoom in',exact:true}).click();const z=(await read(view)).zoom;
          await page.getByRole('button',{name:'Fullscreen',exact:true}).click();await page.waitForFunction(()=>Boolean(document.fullscreenElement));
          await page.getByRole('button',{name:'Exit fullscreen',exact:true}).click();await page.waitForFunction(()=>!document.fullscreenElement);assert.equal((await read(view)).zoom,z);fullscreen=true;
        }
        await page.emulateMedia({reducedMotion:'reduce'});await page.getByRole('button',{name:'Zoom in',exact:true}).click();await page.getByRole('button',{name:'Fit board',exact:true}).click();assert.equal((await read(view)).zoom,1);
        await view.scrollIntoViewIfNeeded();await page.screenshot({path:path.join(out,`camera-${width}x${height}.png`)});
        report.checks.push({width,height,pinch:mobile?'two contacts':'desktop buttons',pan:true,tapAfterPan:true,cancellation:mobile,limits:true,fit:true,follow:true,rotationDuringMovement:true,reconnect:true,outsidePageScroll:true,reducedMotion:true,fullscreen,errors:0});console.log('PASS camera '+width+'x'+height);
      }finally{closing=true;const video=page?.video();await cdp?.detach();await queue;await ctx.request.dispose();await ctx.close();if(video){const source=await video.path(),target=path.join(out,'property-camera-demo.webm');await fs.copyFile(source,target);report.videos.push(target);}}
    }
    assert.deepEqual(report.errors,[]);report.passed=true;
  }catch(e){report.passed=false;report.failure=e.stack;throw e;}
  finally{await browser.close();await fs.writeFile(path.join(out,'camera-results.json'),JSON.stringify(report,null,2));}
})().catch(e=>{console.error(e);process.exitCode=1;});
