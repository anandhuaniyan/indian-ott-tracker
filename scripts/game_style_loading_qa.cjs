// Task-owned static production-build test. No production writes or accounts.
const fs=require('fs'),path=require('path'),http=require('http'),assert=require('assert/strict');
const {chromium}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root=path.resolve(__dirname,'..'),out=path.join(root,'tmp/game-style-loading-20261014'),dist=path.join(out,'dist');
const vite=fs.readFileSync(path.join(root,'frontend/node_modules/vite/dist/node/chunks/dep-Dm0c1Wj2.js'),'utf8');
const helper=String.raw`const __VITE_IS_MODERN__=true,seen={},assetsURL=d=>d,scriptRel='modulepreload';`+vite.slice(vite.indexOf('function preload(baseModule,'),vite.indexOf('function buildImportAnalysisPlugin('))+'export {preload};';
const checks=[];let browser,server;
(async()=>{try{
server=http.createServer((req,res)=>{
 if(req.url==='/race.html'){res.setHeader('Content-Type','text/html');return res.end('<!doctype html><title>Race fixture</title>');}
 if(req.url==='/preload.js'){res.setHeader('Content-Type','text/javascript');return res.end(helper);}
 if(req.url==='/slow.css'){res.setHeader('Content-Type','text/css');return setTimeout(()=>res.end('body { --fixture-loaded: yes; }'),1000);}
 if(req.url==='/failed.css'){res.writeHead(503,{'Content-Type':'text/plain'});return res.end('Synthetic stylesheet failure');}
 if(req.url.startsWith('/api/')){res.writeHead(401,{'Content-Type':'application/json'});return res.end('{"detail":"Not authenticated"}');}
 let file=path.resolve(dist,'.'+new URL(req.url,'http://localhost').pathname);
 if(!file.startsWith(dist+path.sep)){res.writeHead(403);return res.end();}
 if(!fs.existsSync(file)||fs.statSync(file).isDirectory())file=path.join(dist,'index.html');
 res.setHeader('Content-Type',file.endsWith('.css')?'text/css':file.endsWith('.js')?'text/javascript':file.endsWith('.svg')?'image/svg+xml':'text/html');res.end(fs.readFileSync(file));
});await new Promise(r=>server.listen(0,'127.0.0.1',r));const origin='http://127.0.0.1:'+server.address().port;
browser=await chromium.launch({channel:'msedge',headless:true});
const context=await browser.newContext();try{
 const p=await context.newPage();await p.goto(origin+'/race.html');
 const race=await p.evaluate(async()=>{const {preload}=await import('/preload.js');let first=false;const pending=preload(()=>{first=true;return Promise.resolve();},['/slow.css']);await preload(()=>Promise.resolve(),['/slow.css']);const premature=!first&&getComputedStyle(document.body).getPropertyValue('--fixture-loaded')==='';await pending;return premature;});
 assert(race,'Expected shared CSS race in installed Vite helper');checks.push('Reproduced installed Vite shared-CSS wait bypass');
 const failed=await p.evaluate(async()=>{const {preload}=await import('/preload.js');let rejected=false,rendered=false;try{await preload(()=>Promise.resolve(),['/failed.css']);}catch{rejected=true;}await preload(()=>{rendered=true;return Promise.resolve();},['/failed.css']);return rejected&&rendered;});
 assert(failed);checks.push('Reproduced failed CSS retained as seen, subsequent import bypasses failure');
}finally{await context.close();}
for(const [width,height]of [[320,844],[390,844],[430,932],[740,360],[1440,900]]){
 const c=await browser.newContext({viewport:{width,height}});try{
  const p=await c.newPage();const exceptions=[];p.on('pageerror',e=>exceptions.push(e.message));
  let release,requested;const seen=new Promise(r=>requested=r),hold=new Promise(r=>release=r);
  await p.route('**/*.css',async r=>{if(/\/index-[^/]+\.css$/.test(r.request().url())){requested();await hold;}await r.continue();});
  const navigation=p.goto(origin+'/games/chess');await seen;await p.waitForTimeout(250);
  assert.equal(await p.locator('.mp-entry').count(),0,'Game must not render before critical CSS');release();await navigation;
  await p.locator('.mp-entry').waitFor();
  if(await p.getByRole('button',{name:'Reject optional',exact:true}).count())await p.getByRole('button',{name:'Reject optional',exact:true}).click();
  for(let round=0;round<3;round++){
   const info=await p.locator('.mp-entry').evaluate(e=>({display:getComputedStyle(e).display,width:e.getBoundingClientRect().width,overflow:document.documentElement.scrollWidth>innerWidth+1}));assert.equal(info.display,'grid');assert(!info.overflow);
   await p.getByRole('link',{name:'All games',exact:false}).click();await p.locator('.games-grid').waitFor();
   await p.getByRole('link',{name:/Chess/}).first().click();await p.locator('.mp-entry').waitFor();
  }
  await p.screenshot({path:path.join(out,`chess-${width}.png`),fullPage:true});assert.equal(exceptions.length,0,JSON.stringify(exceptions));
  checks.push(`${width}x${height}: delayed critical CSS + 3 catalogue/Chess navigation cycles`);
 }finally{await c.close();}
}
fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({pass:true,checks,physicalDevices:'UNVERIFIED',productionModified:false},null,2));console.log(JSON.stringify({pass:true,checks},null,2));
}catch(e){console.error(e);process.exitCode=1;}finally{if(browser)await browser.close();if(server)await new Promise(r=>server.close(r));}})();
