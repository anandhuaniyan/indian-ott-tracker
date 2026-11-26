// Local production-build label checks. Never use against production.
const {chromium}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs/promises');
const path=require('node:path');
const origin='http://127.0.0.1:5192';
const out=path.resolve(__dirname,'../tmp/property-india-20261009/evidence');
(async()=>{
  const browser=await chromium.launch({channel:'msedge',headless:true});
  const errors=[],checks=[];
  try {
    await fs.mkdir(out,{recursive:true});
    for(const width of [320,390,430,1440]) {
      const context=await browser.newContext({viewport:{width,height:900},hasTouch:width<500,isMobile:width<500});
      try {
        await context.request.post(origin+'/__games_test__/identity/player');
        const response=await context.request.post(origin+'/__games_test__/motion/city-purchase');
        assert(response.ok());
        const room=new URL(response.url()).searchParams.get('room');
        assert(room);
        const page=await context.newPage();
        page.on('pageerror',e=>errors.push(e.message));
        page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
        page.on('response',r=>{if(r.status()>=500)errors.push(`${r.status()} ${r.url()}`);});
        await page.goto(origin+'/games/property-empire?room='+room);
        const consent=page.getByRole('button',{name:'Reject optional',exact:true});
        if(await consent.isVisible())await consent.click();
        await page.getByRole('button',{name:'Join room',exact:true}).click();
        const board=page.locator('.mp-estate-board');await board.waitFor();
        await page.waitForTimeout(350);
        assert.equal(await board.locator(':scope > button').count(),40);
        const bounds=await board.boundingBox();
        assert(bounds.x>=-1 && bounds.x+bounds.width<=width+1);
        assert(Math.abs(bounds.width-bounds.height)<1);
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
        for(const [full,short] of [['Howrah Junction','Howrah Jn'],['New Delhi Railway Station','New Delhi RS'],['Chennai Central','Chennai Ctl'],['Mumbai CSMT','Mumbai CSMT']]) {
          const tile=board.getByRole('button',{name:`${full}, price 200`,exact:true});
          assert.equal(await tile.locator('strong').textContent(),short);
          assert.equal(await tile.locator('strong').getAttribute('title'),full);
          await tile.click();
          if(width<500) {
            await page.getByRole('dialog',{name:full,exact:true}).waitFor();
            await page.getByRole('button',{name:'Close details',exact:true}).click();
          } else await page.getByRole('heading',{name:full,exact:true}).waitFor();
        }
        await page.screenshot({path:path.join(out,`indian-board-${width}.png`),fullPage:true});
        await board.screenshot({path:path.join(out,`indian-board-only-${width}.png`)});
        checks.push({width,board:bounds,tiles:40,shortLabels:true,fullDetails:true});
      }finally{await context.close();}
    }
    assert.deepEqual(errors,[]);
    await fs.writeFile(path.join(out,'indian-label-results.json'),JSON.stringify({checks,errors},null,2));
    console.log(JSON.stringify({passed:true,checks:checks.length,errors}));
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
