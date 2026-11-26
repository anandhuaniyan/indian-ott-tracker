/* Read-only live release checks. Isolated guest browser; no production writes,
 * sockets, scores, auth submissions, notifications, analytics or user profile. */
const fs=require('node:fs/promises'),path=require('node:path'),crypto=require('node:crypto');
const http=require('node:http'),https=require('node:https'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const root=path.resolve(__dirname,'..'),out=path.resolve(root,process.env.GAMES_RELEASE_OUTPUT_DIR||'ops/games-mobile-release-20261009');
assert(out.startsWith(path.join(root,'ops')+path.sep),'Release output must stay inside ops');
const phase=process.argv[2]||'before';assert(['before','after','browser','baseline'].includes(phase));
const origin='https://otttracker.in',entry=process.env.GAMES_RELEASE_ENTRY||'/assets/index-D-Y1O_Vk.js';
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const delay=ms=>new Promise(r=>setTimeout(r,ms));
const report={phase,startedAt:new Date().toISOString(),checks:[],errors:[],requests:[],console:[],blocked:[],screenshots:[],productionWrites:0};
const save=()=>fs.writeFile(path.join(out,'live-'+phase+'.json'),JSON.stringify(report,null,2));
const agents={http:new http.Agent({keepAlive:true,maxSockets:2}),https:new https.Agent({keepAlive:true,maxSockets:2})};
function get(url,agent='OTTTrackerReleaseReadOnly/1.0') {
  const u=new URL(url);assert(['https://otttracker.in','http://127.0.0.1:5173'].includes(u.origin),'Read-only allowlist');
  return new Promise((resolve,reject)=>{
    const req=(u.protocol==='https:'?https:http).get(u,{agent:u.protocol==='https:'?agents.https:agents.http,
      headers:{'User-Agent':agent,...(u.hostname==='127.0.0.1'?{Host:'otttracker.in'}:{})}},res=>{
      const chunks=[];res.on('data',c=>chunks.push(c));res.on('error',reject);
      res.on('end',()=>resolve({status:res.statusCode,headers:res.headers,body:Buffer.concat(chunks)}));
    });req.setTimeout(20000,()=>req.destroy(Error('HTTP timeout '+u.pathname)));req.on('error',reject);
  });
}
function metadata(body) {
  const s=body.toString();return {title:s.match(/<title>([\s\S]*?)<\/title>/i)?.[1],
    robots:s.match(/<meta[^>]*name=["']robots["'][^>]*content=["']([^"']+)/i)?.[1],
    canonical:s.match(/<link[^>]*rel=["']canonical["'][^>]*href=["']([^"']+)/i)?.[1]};
}
async function httpChecks(games) {
  for(const route of ['/','/games','/games/',...games.map(g=>'/games/'+g.key)]) {
    const r=await get(origin+route),html=r.body.toString();
    const row={type:'public-browser-html',route,status:r.status,entry:html.match(/src="(\/assets\/index-[^"]+\.js)"/)?.[1],
      cache:r.headers['cf-cache-status'],security:{csp:!!r.headers['content-security-policy'],hsts:!!r.headers['strict-transport-security']}};
    report.checks.push(row);assert.equal(r.status,200,route);assert(row.entry,'SPA bundle '+route);
    if(phase==='after')assert.equal(row.entry,entry,route+' current bundle');await delay(80);
  }
  const catalogue=await get(origin+'/api/v1/games');assert.equal(catalogue.status,200,'Live API catalogue');
  // The public score catalogue intentionally excludes the four room games.
  const rows=JSON.parse(catalogue.body).games;
  const scoreGames=games.filter(g=>!['property-empire','five-lines','color-clash','reverse-chaos'].includes(g.key));
  assert.deepEqual(rows.map(g=>g.key).sort(),scoreGames.map(g=>g.key).sort());
  report.checks.push({type:'live-api-catalogue',status:catalogue.status,gameCount:19,frontendRegistryCount:23});
  for(const route of ['/','/discover','/discover?year=2026','/search','/search?q=Sororidad',
    '/movies/31503','/movies/31503?ref=release','/people/553412','/people/553412?ref=release','/people/506277','/robots.txt','/sitemap.xml']) {
    const r=await get(origin+route,'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)');
    const row={type:'seo-crawler',route,status:r.status,...metadata(r.body)};report.checks.push(row);
    assert.equal(r.status,200,route+' SEO');
    if(!/robots\.txt|sitemap\.xml/.test(route)) {
      assert(row.canonical,'Canonical '+route);
      assert.equal(row.robots,route.includes('?')||route==='/people/506277'?'noindex,follow':'index,follow','SEO robots '+route);
    }await delay(80);
  }
  for(const route of ['/games','/games/property-empire']) {
    const r=await get(origin+route,'Googlebot');assert.equal(r.status,404,'Preserved crawler exclusion '+route);
    report.checks.push({type:'excluded-crawler',route,status:r.status});
  }
  if(phase==='after') {
    const manifest=JSON.parse(await fs.readFile(path.resolve(root,process.env.GAMES_RELEASE_MANIFEST||'tmp/games-release-20261008/evidence/release-manifest.json')));
    for(const file of manifest.dist) {
      const r=await get(origin+'/'+file.path);
      const row={type:'public-exact-asset',path:file.path,status:r.status,sha256:sha(r.body)};
      report.checks.push(row);assert.equal(r.status,200,file.path);
      if(file.path==='index.html') {
        // The existing edge may inject its analytics beacon and serialize CR/LF.
        // Only that exact external script class is removable for origin comparison.
        const local=await get('http://127.0.0.1:5173/index.html');
        assert.equal(sha(local.body),file.sha256,'Origin index exact identity');
        await fs.writeFile(path.join(out,'public-index.html'),r.body);
        let beacons=0;
        const edge=r.body.toString().replace(/<script\b[^>]*\bsrc="https:\/\/static\.cloudflareinsights\.com\/beacon\.min\.js\/[^"\s]+"[^>]*><\/script>/g,()=>{beacons++;return '';});
        assert(beacons<=1,'Unexpected duplicate edge beacon');
        assert(edge.replace(/[\r\n]/g,'')===local.body.toString().replace(/[\r\n]/g,''),'Edge HTML differs beyond identified beacon and line endings');
        row.originSha256=sha(local.body);row.edgeDifference='CR/LF serialization and '+beacons+' existing Cloudflare analytics beacon; all other characters identical';
      } else assert.equal(sha(r.body),file.sha256,'Public asset identity '+file.path);
      await delay(80);
    }
    const old=JSON.parse(await fs.readFile(path.join(out,'live-before.json')));
    for(const row of report.checks.filter(r=>r.type==='seo-crawler')) {
      const before=old.checks.find(r=>r.type===row.type&&r.route===row.route);
      assert.deepEqual(JSON.parse(JSON.stringify(row)),before,'Newer production SEO unchanged '+row.route);
    }
    const local=await get('http://127.0.0.1:5173/games/property-empire');assert.equal(local.status,200);
    assert(local.body.toString().includes(entry),'Loopback nginx current bundle');
    report.checks.push({type:'loopback-nginx-deep-route',status:local.status,entry});
  }
}
async function browserChecks(games) {
  const {chromium}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
  const browser=await chromium.launch({channel:'msedge',headless:true});
  const isBaseline=phase==='baseline';
  const oldIndex=await fs.readFile(path.join(root,'tmp/games-release-20261008/live-html/index.html'),'utf8');
  const oldEntry=oldIndex.match(/src="(\/assets\/index-[^"]+\.js)"/)[1];
  let baselineEvidence;
  if(!isBaseline) {
    baselineEvidence=JSON.parse(await fs.readFile(path.join(out,'live-baseline.json')));
    assert(baselineEvidence.passed&&baselineEvidence.console.some(m=>m.existingBeaconCsp),'Previous SPA baseline must reproduce CSP issue first');
  }
  const contexts=new Set();let active=0,peak=0,queue=Promise.resolve(),nextStart=0;
  try {
    for(const mobile of isBaseline?[false]:[false,true]) {
      const ctx=await browser.newContext({viewport:{width:mobile?390:1440,height:mobile?844:900},hasTouch:mobile,isMobile:mobile,deviceScaleFactor:1});contexts.add(ctx);
      try {
        await ctx.routeWebSocket('**/*',ws=>{report.blocked.push({kind:'socket',url:ws.url()});ws.close();});
        await ctx.route('**/*',async route=>{
          const req=route.request(),u=new URL(req.url());
          if(u.origin!==origin||!['GET','HEAD'].includes(req.method())) {
            report.blocked.push({kind:u.origin!==origin?'foreign':'production-write',method:req.method(),url:req.url()});
            if(u.origin===origin)report.productionWrites++;
            return route.abort('blockedbyclient');
          }
          // Serialized forwarding bounds this Windows host's short-lived socket pressure.
          const task=queue.then(async()=>{
            await delay(Math.max(0,nextStart-Date.now()));nextStart=Date.now()+80;active++;peak=Math.max(peak,active);
            try {const r=await route.fetch({maxRetries:0,maxRedirects:0,timeout:20000});
              report.requests.push({url:req.url(),method:req.method(),status:r.status()});
              if(r.status()>=500)report.errors.push('HTTP '+r.status()+' '+req.url());
              if(isBaseline&&req.isNavigationRequest()) {
                const text=await r.text(),beacon=text.match(/<script\b[^>]*\bsrc="https:\/\/static\.cloudflareinsights\.com\/beacon\.min\.js\/[^"\s]+"[^>]*><\/script>/)?.[0]||'';
                const body=oldIndex.replace('</body>',beacon+'</body>');
                await route.fulfill({response:r,body});
                report.checks.push({type:'baseline-isolation',url:req.url(),originCsp:r.headers()['content-security-policy'],
                  previousIndexSha256:sha(Buffer.from(oldIndex)),previousEntry:oldEntry,actualEdgeBeacon:!!beacon,
                  scope:'Only this disposable context receives old verified SPA HTML plus actual edge beacon; current public headers/assets unchanged'});
              } else await route.fulfill({response:r});
            }catch(e){if(!ctx._closing)report.errors.push('Transport '+req.url()+': '+e.message);await route.abort().catch(()=>{});}
            finally{active--;}
          });queue=task.catch(()=>{});await task;
        });
        const page=await ctx.newPage();page.setDefaultTimeout(12000);
        page.on('pageerror',e=>report.errors.push('Page exception: '+e.message));
        page.on('console',m=>{if(!['error','warning'].includes(m.type()))return;
          const u=m.location().url,txt=m.text();
          const expectedGuest401=txt.includes('status of 401')&&(/^https:\/\/otttracker\.in\/api\/v1\/auth\/me$/.test(u)||/^https:\/\/otttracker\.in\/api\/v1\/games\/[^/]+\/me$/.test(u));
          const expectedForeign=txt.includes('ERR_BLOCKED_BY_CLIENT')&&report.blocked.some(b=>b.kind==='foreign'&&b.url===u);
          const beaconShape=/^Loading the script 'https:\/\/static\.cloudflareinsights\.com\/beacon\.min\.js\/[^']+' violates the following Content Security Policy directive: "script-src /.test(txt)&&txt.endsWith('The action has been blocked.');
          const existingBeaconCsp=beaconShape&&(isBaseline||baselineEvidence.console.some(row=>row.text===txt&&row.existingBeaconCsp));
          report.console.push({type:m.type(),url:u,text:txt,expectedGuest401,expectedForeign,existingBeaconCsp});
        });
        await page.goto(origin+'/games');
        const consent=page.getByRole('button',{name:'Reject optional',exact:true});
        if(await consent.isVisible())await Promise.all([page.waitForEvent('load'),mobile?consent.tap():consent.click()]);
        assert((await page.locator('script[src]').evaluateAll(ns=>ns.map(n=>n.src))).some(s=>s.endsWith(isBaseline?oldEntry:entry)));
        for(const game of games) {
          await page.goto(origin+'/games/'+game.key);
          await page.getByRole('heading',{level:1}).waitFor();
          await page.waitForFunction(title=>document.querySelector('h1')?.textContent.includes(title),game.title);
          for(const size of mobile?[{width:320,height:844},{width:390,height:844},{width:430,height:844},{width:812,height:375}]:[{width:1440,height:900}]) {
            await page.setViewportSize(size);await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
            const layout=await page.evaluate(()=>{
              const root=document.documentElement,els=[...document.querySelectorAll('.game-toolbar button,.game-controls button,.game-editions button,.mp-btn,.cg-actions-bar button')];
              return {width:innerWidth,height:innerHeight,page:root.scrollWidth,client:root.clientWidth,scrollX,
                clipped:els.filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.height&&(r.left< -1||r.right>innerWidth+1);}).map(e=>e.textContent),
                small:els.filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.height&&(r.width<43.5||r.height<43.5);}).map(e=>e.textContent)};
            });
            assert(layout.page<=layout.client+1,'Live guest overflow '+game.key);assert.equal(layout.scrollX,0);assert.deepEqual(layout.clipped,[]);assert.deepEqual(layout.small,[]);
            report.checks.push({type:mobile?'live-mobile-guest-layout':'live-desktop-guest-layout',game:game.key,...layout});
          }
          if(mobile&&['movie-rush','property-empire','five-lines','color-clash'].includes(game.key)) {
            await page.setViewportSize({width:390,height:844});const file='live-guest-'+game.key+'-390.png';
            await page.screenshot({path:path.join(out,file),fullPage:true});report.screenshots.push(file);
          }
        }
        if(!isBaseline&&!mobile) {
          await page.goto(origin+'/');
          const gamesLink=page.locator('header a[href="/games"]').first();await gamesLink.click();
          await page.waitForURL(origin+'/games');
          const movieLink=page.locator('a[href="/games/movie-rush"]').first();await movieLink.click();await page.waitForURL(origin+'/games/movie-rush');
          await page.getByRole('link',{name:/All games/}).first().click();await page.waitForURL(origin+'/games');
          report.checks.push({type:'desktop-navigation',flow:'Home → Games → Movie Rush → All games',passed:true});
        } else if(!isBaseline) {
          for(const key of ['movie-rush','meteor-defender']) {
            await page.goto(origin+'/games/'+key);await page.setViewportSize({width:390,height:844});
            await page.getByRole('button',{name:/^Remix /}).tap();
            await page.getByRole('button',{name:/^Play /}).tap();await delay(200);
            const control=page.locator('.game-controls button').first();await control.tap();
            await page.getByRole('button',{name:'Pause',exact:true}).tap();
            const file='live-play-'+key+'-390.png';await page.locator('canvas').scrollIntoViewIfNeeded();await page.screenshot({path:path.join(out,file)});report.screenshots.push(file);
            await page.getByRole('button',{name:'Resume',exact:true}).tap();
            await page.getByRole('button',{name:'Restart',exact:true}).tap();
            report.checks.push({type:'live-readonly-remix-touch',game:key,start:true,controlTap:true,pauseResume:true,restart:true,localOnly:true});
          }
        }
      } finally {ctx._closing=true;await queue;await ctx.request.dispose();await ctx.close();contexts.delete(ctx);}
    }
    const unexpected=report.console.filter(m=>!m.expectedGuest401&&!m.expectedForeign&&!m.existingBeaconCsp);
    assert(unexpected.length===0,'Unexpected live browser console: '+JSON.stringify(unexpected));
    report.existingIssue={type:'Cloudflare beacon blocked by unchanged CSP',count:report.console.filter(m=>m.existingBeaconCsp).length,
      baselineProof:isBaseline?'This disposable context loaded the previous verified SPA under current unchanged CSP':'live-baseline.json',fixed:false};
    assert.deepEqual(report.errors,[],'Live errors/5xx');assert.equal(report.productionWrites,0,'No production mutation attempts');
  } finally {for(const ctx of contexts){ctx._closing=true;await ctx.close();}await browser.close();report.cleanup={remainingContexts:contexts.size,activeHttp:active,peakHttp:peak,browserClosed:true};}
}
(async()=>{
  try {
    const prior=JSON.parse(await fs.readFile(path.join(out,'live-'+phase+'.json')));
    if(prior.passed===false)await fs.copyFile(path.join(out,'live-'+phase+'.json'),path.join(out,'live-'+phase+'-failed-'+Date.now()+'.json'));
  } catch(e) {if(e.code!=='ENOENT')throw e;}
  const {GAMES}=await import(pathToFileURL(path.join(root,'frontend/src/games/catalogue.js')).href);assert.equal(GAMES.length,23);
  if(phase==='baseline')await browserChecks(GAMES.filter(g=>['movie-rush','farm-build'].includes(g.key)));
  else if(phase==='browser')await browserChecks(GAMES);else await httpChecks(GAMES);
  report.passed=true;
})().catch(e=>{report.passed=false;report.errors.push(e.message);console.error(e.message);process.exitCode=1;}).finally(async()=>{
  for(const a of Object.values(agents))a.destroy();report.finishedAt=new Date().toISOString();await save();
  console.log(JSON.stringify({phase,passed:report.passed,checks:report.checks.length,errors:report.errors.length,productionWrites:report.productionWrites,screenshots:report.screenshots}));
});
