// Local built-app QA. Own loopback server, synthetic API, no production access.
const fs=require('node:fs'),path=require('node:path'),http=require('node:http'),assert=require('node:assert/strict');
const {chromium}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root=path.resolve(__dirname,'..'),out=path.join(root,'reports/journey-implementation-20261020'),dist=path.join(out,'qa-build');
const movie={id:1,title:'Local QA Film',original_title:'Local QA Film',overview:'Synthetic movie information for local layout checks.',original_language:'ml',spoken_languages:[],production_countries:[],production_companies:[],ott:[],collection:null,poster_path:null,release_date:'2026-10-01',display_id:1};
const detail={movie,cast:[],crew:[],crew_by_role:{},images:[],releases:[],ratings:[],community_rating:{average:null,count:0},keywords:[],alternative_titles:[],external_ids:[],trailer:null,videos:[]};
const home={popular:[movie],trending:[movie],latest_theatrical:[movie],upcoming_theatrical:[movie],recently_added:[movie],highest_rated:[movie],upcoming_ott:[movie],recent_ott:[movie],language_sections:{},languages:[{code:'ml',name:'Malayalam',region:'indian',group:'primary'}],genres:[],platforms:[]};
let browser,server; const results=[];
(async()=>{try{
server=http.createServer((req,res)=>{
 const u=new URL(req.url,'http://localhost');
 if(u.pathname.startsWith('/api/')){
  let data={items:[],total:0,page:1,pages:0}; let status=200;
  if(/auth\/me|community-rating/.test(u.pathname)){status=401;data={detail:'Unauthenticated'};}
  else if(u.pathname==='/api/v1/home')data=home;
  else if(u.pathname==='/api/v1/movies/1/detail')data=detail;
  else if(u.pathname==='/api/v1/search')data={movies:{items:[movie],total:1},people:{items:[],total:0},page_size:24};
  else if(u.pathname==='/api/v1/updates/qa-guide')data={title:'A local streaming guide',summary:'Synthetic editorial layout fixture',slug:'qa-guide',body:('Original local QA paragraph about choosing a film.\n\n').repeat(12),author_name:'Local QA',published_at:'2026-10-20',updated_at:'2026-10-20',is_indexable:true,ads_eligible:false};
  else if(u.pathname==='/api/v1/updates')data={items:[],total:0};
  res.writeHead(status,{'Content-Type':'application/json'});return res.end(JSON.stringify(data));
 }
 let file=path.resolve(dist,'.'+decodeURIComponent(u.pathname));
 if(!file.startsWith(dist+path.sep)){res.writeHead(403);return res.end();}
 if(!fs.existsSync(file)||fs.statSync(file).isDirectory())file=path.join(dist,'index.html');
 res.setHeader('Content-Type',file.endsWith('.js')?'text/javascript':file.endsWith('.css')?'text/css':file.endsWith('.svg')?'image/svg+xml':file.endsWith('.json')?'application/json':'text/html');res.end(fs.readFileSync(file));
});await new Promise(r=>server.listen(0,'127.0.0.1',r));const origin=`http://127.0.0.1:${server.address().port}`;
browser=await chromium.launch({channel:'msedge',headless:true});
for(const [width,height] of [[320,844],[375,812],[390,844],[768,1024],[844,390],[1440,900]]){
 const c=await browser.newContext({viewport:{width,height},reducedMotion:'reduce'}); const p=await c.newPage(); const errors=[],externalScripts=[],adRequests=[];
 p.on('pageerror',e=>errors.push(e.message));
 await p.route('**/*',async r=>{
  const req=r.request(),url=req.url();
  if(/adsbygoogle|googlesyndication|doubleclick|scriptwrapper|grow\.me/.test(url))adRequests.push(url);
  if(url.startsWith(origin))return r.continue();
  if(req.resourceType()==='script')externalScripts.push(url);
  if(url.startsWith('https://www.googletagmanager.com/gtag/js?id=G-LOCALTEST'))return r.fulfill({contentType:'text/javascript',body:'/* local GA transport mock; no network collection */'});
  return r.abort();
 });
 await p.goto(origin+'/privacy'); await p.getByRole('heading',{name:'Privacy Policy',exact:true}).waitFor();
 const dialog=p.getByRole('dialog',{name:'Cookie preferences'});await dialog.waitFor();
 assert.equal(await p.evaluate(()=>document.querySelector('#ga-gtag-script')),null);
 const metrics=await dialog.evaluate(el=>{const b=el.getBoundingClientRect();return {x:b.x,right:b.right,y:b.y,bottom:b.bottom,height:b.height,scrollHeight:el.scrollHeight,clientHeight:el.clientHeight,focused:document.activeElement===el,buttons:[...el.querySelectorAll('button')].map(b=>({name:b.textContent,height:b.getBoundingClientRect().height}))};});
 assert(metrics.x>=0&&metrics.right<=width+1&&metrics.y>=0&&metrics.bottom<=height+1);assert(metrics.focused);assert(metrics.buttons.every(b=>b.height>=44));
 assert.equal(await p.getByLabel('Advertising',{exact:true}).isEnabled(),false);
 await p.keyboard.press('Tab');assert.equal(await p.getByLabel('Analytics',{exact:true}).evaluate(e=>e===document.activeElement),true);
 await p.keyboard.press('Escape');assert.equal(await dialog.count(),0);
 await p.getByRole('button',{name:'Cookie preferences',exact:true}).click();
 await p.getByRole('button',{name:'Allow All',exact:true}).click();
 await p.waitForFunction(()=>window.dataLayer?.some(c=>c[0]==='event'&&c[1]==='page_view'));
 assert.equal(await p.evaluate(()=>window.dataLayer.filter(c=>c[0]==='event'&&c[1]==='page_view').length),1);
 assert.equal(externalScripts.length,1);assert(externalScripts[0].includes('gtag/js'));
 for(const route of ['/','/movies/1','/search?q=viewer%40example.com&token=qa-secret','/updates/qa-guide','/games','/games/chess','/games/join?code=ABC234','/login','/admin/login','/cookies']){
  await p.evaluate(route=>{history.pushState({},'',route);window.dispatchEvent(new PopStateEvent('popstate'));},route);
  await p.locator('main').first().waitFor();
  // Wait for lazy modules and fixture content without contacting any backend.
  await p.waitForTimeout(150);
  const layout=await p.evaluate(()=>({overflow:document.documentElement.scrollWidth>innerWidth+1,adElements:document.querySelectorAll('ins.adsbygoogle,.ad-slot,iframe[src*="doubleclick"],.journey-editorial-content').length,h1:document.querySelector('h1')?.textContent,blankControls:[...document.querySelectorAll('button')].filter(b=>!b.textContent.trim()&&!b.getAttribute('aria-label')).length}));
  assert(!layout.overflow,`${width} ${route}: overflow`);assert.equal(layout.adElements,0);assert(layout.h1,`${route}: missing heading`);assert.equal(layout.blankControls,0);
  if(route.includes('login')||route.startsWith('/games/join'))assert.equal(await p.evaluate(()=>window['ga-disable-G-LOCALTEST']),true);
  if((width===390&&route==='/cookies')||(width===1440&&route==='/'))await p.screenshot({path:path.join(out,`layout-${width}-${route==='/'?'home':'cookies'}.png`),fullPage:true});
 }
 const payload=await p.evaluate(()=>JSON.stringify((window.dataLayer||[]).map(c=>Array.from(c))));assert(!/qa-secret|viewer%40|viewer@example/.test(payload));
 assert.equal(adRequests.length,0);assert.deepEqual(errors,[]);
 results.push({viewport:`${width}x${height}`,pages:11,consent:metrics,externalScripts:'one mocked GA script after analytics consent; no ad requests',pass:true});await c.close();
}
fs.writeFileSync(path.join(out,'browser-results.json'),JSON.stringify({pass:true,results,backend:'synthetic loopback fixtures only',realGA:false,physicalDevices:false},null,2));console.log(JSON.stringify({pass:true,viewports:results.length,pageChecks:results.length*11}));
}catch(e){console.error(e);process.exitCode=1;}finally{if(browser)await browser.close();if(server)await new Promise(r=>server.close(r));}})();
