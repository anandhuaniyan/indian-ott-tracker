/* Real Edge media/WS across two disposable API processes; max six contexts. */
const fs=require('fs'),path=require('path'),assert=require('assert/strict'),crypto=require('crypto');
const {chromium}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root=path.resolve(__dirname,'..'),out=path.join(root,'tmp/multiplayer-final-20261011');fs.mkdirSync(out,{recursive:true});
const tone=path.join(root,'tmp/multiplayer-20261011/browser/synthetic-microphone.wav');
const report={productionWrites:false,errors:[],http5xx:[],checks:[],scenarios:[],cleanup:[]};
let browser;const contexts=[];
const origin=index=>`http://127.0.0.1:${index%2?5199:5198}`;
async function until(predicate,label,ms=20000){const start=Date.now();while(!await predicate()){if(Date.now()-start>ms)throw new Error('Timed out: '+label);await new Promise(r=>setTimeout(r,150));}}
async function stats(page){return page.evaluate(async()=>{
 const all=[];for(const pc of window.qaPeers){if(pc.connectionState==='closed')continue;const entries=await pc.getStats();
 const transport=[...entries.values()].find(s=>s.type==='transport'&&s.selectedCandidatePairId);
 const pair=transport&&entries.get(transport.selectedCandidatePairId);
 all.push({state:pc.connectionState,local:pair&&entries.get(pair.localCandidateId)?.candidateType,
 relayProtocol:pair&&entries.get(pair.localCandidateId)?.relayProtocol,url:pair&&entries.get(pair.localCandidateId)?.url,
 remote:pair&&entries.get(pair.remoteCandidateId)?.candidateType,
 received:[...entries.values()].filter(s=>s.type==='inbound-rtp'&&s.kind==='audio').reduce((n,s)=>n+s.bytesReceived,0)});
 }return all;
});}
async function closeAll(){while(contexts.length)await contexts.pop().close();}
async function scenario(count,relay=false,refresh=false){
 const pages=[],states=new Map(),voice=new Map(),signals=new Map();
 const created=await fetch(`${origin(0)}/__qa/room/${count}`,{method:'POST'});assert(created.ok);
 const {room_code:code}=await created.json(),started=Date.now();
 const metrics={count,relay,refresh,room:code,workers:[],pass:false};
 const cpu=await browser.newBrowserCDPSession();
 const cpuBefore=(await cpu.send('SystemInfo.getProcessInfo')).processInfo;
 try{
  for(let i=0;i<count;i++){
   const context=await browser.newContext({viewport:{width:390,height:844},hasTouch:true,permissions:['microphone']});contexts.push(context);
   await context.addInitScript(({relay,refresh})=>{
    window.qaPeers=[];window.qaStreams=[];window.qaAudio=[];window.qaConfigUpdates=0;window.qaIceErrors=[];window.qaCredentialExpiries=[];
    const remember=config=>window.qaCredentialExpiries.push(...(config.iceServers||[]).filter(s=>s.username).map(s=>Number(s.username.split(':')[0])));
    const Native=window.RTCPeerConnection;
    window.RTCPeerConnection=class extends Native{constructor(config){super({...config,...(relay?{iceTransportPolicy:'relay'}:{})});window.qaPeers.push(this);remember(config);this.addEventListener('icecandidateerror',e=>window.qaIceErrors.push({code:e.errorCode,text:e.errorText,url:e.url}));}setConfiguration(config){window.qaConfigUpdates++;remember(config);return super.setConfiguration({...config,...(relay?{iceTransportPolicy:'relay'}:{})});}};
    const audio=window.Audio;window.Audio=function(...args){const a=new audio(...args);window.qaAudio.push(a);return a;};window.Audio.prototype=audio.prototype;
    const gum=navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);navigator.mediaDevices.getUserMedia=async(...args)=>{const s=await gum(...args);window.qaStreams.push(s);return s;};
    if(refresh){const interval=window.setInterval.bind(window);window.setInterval=(cb,ms,...args)=>interval(cb,ms===480000?5000:ms,...args);}
   },{relay,refresh});
   const page=await context.newPage();pages.push(page);
   page.on('pageerror',e=>report.errors.push({i,message:e.message}));
   page.on('console',m=>{if(m.type()==='error')report.errors.push({i,message:m.text()});});
   page.on('response',r=>{if(r.status()>=500)report.http5xx.push({i,status:r.status(),url:r.url()});});
   page.on('websocket',ws=>ws.on('framereceived',e=>{const m=JSON.parse(e.payload);if(m.state)states.set(page,m);if(m.type==='VOICE_PEERS')voice.set(page,m.peers);if(m.type==='VOICE_SIGNAL'){assert.notEqual(m.from,String(i+1));signals.set(page,(signals.get(page)||0)+1);}}));
   assert((await context.request.post(`${origin(i)}/__qa/identity/${i+1}`)).ok());
   metrics.workers.push((await (await context.request.get(`${origin(i)}/__qa/health`)).json()).pid);
   await page.goto(`${origin(i)}/games/join?code=${code}`);
   await page.locator('.mp-code').waitFor();const reject=page.getByRole('button',{name:'Reject optional',exact:true});if(await reject.count())await reject.click();
   assert.equal(await page.evaluate(()=>window.qaStreams.length),0);
   await page.getByRole('button',{name:'Enable voice',exact:true}).click();
  }
  await until(async()=>{for(const p of pages){const s=await stats(p);if(s.length!==count-1||s.some(x=>x.state!=='connected'||!x.received))return false;}return true;},`${count}-party ${relay?'relay':'direct'} mesh`,45000);
  metrics.connections=[];for(const p of pages)metrics.connections.push(await stats(p));
  assert.equal(new Set(metrics.workers).size,2,'both API processes must carry clients');
  if(relay)assert(metrics.connections.flat().every(p=>p.local==='relay'&&p.remote==='relay'));
  await until(()=>voice.get(pages[1])?.['1']?.speaking,'speaking metadata');
  await pages[0].getByRole('button',{name:'Mute microphone',exact:true}).click();
  await until(()=>voice.get(pages[1])?.['1']?.muted&&!voice.get(pages[1])?.['1']?.speaking,'remote microphone mute');
  assert(await pages[0].evaluate(()=>window.qaStreams.every(s=>s.getAudioTracks().every(t=>!t.enabled))));
  await pages[0].getByRole('button',{name:'Unmute microphone',exact:true}).click();
  await pages[1].getByRole('button',{name:'Mute incoming',exact:true}).click();assert(await pages[1].evaluate(()=>window.qaAudio.every(a=>a.muted)));
  await pages[1].getByRole('button',{name:'Unmute incoming',exact:true}).click();assert(await pages[1].evaluate(()=>window.qaAudio.every(a=>!a.muted)));
  if(refresh){
   await until(()=>pages[0].evaluate(()=>window.qaConfigUpdates>0),'real client config refresh callback');
   await until(async()=>{const s=await stats(pages[0]);return s.length===1&&s[0].state==='connected'&&s[0].local==='relay';},'relay remains connected after ICE credential refresh');
   metrics.refreshedConfigurations=await pages[0].evaluate(()=>window.qaConfigUpdates);
   metrics.credentialExpiryTimes=await pages[0].evaluate(()=>window.qaCredentialExpiries);
   assert(Math.max(...metrics.credentialExpiryTimes)>Math.min(...metrics.credentialExpiryTimes),'renewal must supply newer short-lived credentials');
  }
  // Same cookie/session/room, but reconnect lands on the other API process.
  await pages[1].goto(`${origin(0)}/games/join?code=${code}`);
  await pages[1].getByRole('button',{name:'Enable voice',exact:true}).click();
  await until(async()=>{for(const p of pages){const s=await stats(p);if(s.length!==count-1||s.some(x=>x.state!=='connected'||!x.received))return false;}return true;},'cross-worker reconnect rebuilt mesh',45000);
  metrics.crossWorkerReconnect=true;
  const response=await pages[0].evaluate(()=>new Promise(resolve=>{const start=performance.now();requestAnimationFrame(()=>resolve(performance.now()-start));}));
  metrics.animationFrameLatencyMs=response;assert(response<1000,'browser should remain responsive');
  metrics.pageHeap=await pages[0].evaluate(()=>performance.memory?{used:performance.memory.usedJSHeapSize,total:performance.memory.totalJSHeapSize}:null);
  const cpuAfter=(await cpu.send('SystemInfo.getProcessInfo')).processInfo;
  metrics.browserCpuSecondsDuringScenario=cpuAfter.reduce((sum,row)=>sum+Math.max(0,row.cpuTime-(cpuBefore.find(old=>old.id===row.id)?.cpuTime||0)),0);
  metrics.signalsReceived=pages.map(p=>signals.get(p)||0);assert(metrics.signalsReceived.every(n=>n>0));
  // Host kicks the last peer; the real WS/voice path must release their microphone.
  const last=count-1;
  await pages[0].locator('.mp-lobby-seats > div').filter({hasText:`QA ${count}`}).getByRole('button',{name:'Remove',exact:true}).click();
  await until(()=>pages[last].evaluate(()=>window.qaStreams.every(s=>s.getTracks().every(t=>t.readyState==='ended'))),'kicked peer microphone shutdown');
  for(const page of pages.slice(0,last))await page.getByRole('button',{name:'Leave voice',exact:true}).click();
  for(const page of pages)assert(await page.evaluate(()=>window.qaPeers.every(pc=>pc.connectionState==='closed')&&window.qaStreams.every(s=>s.getTracks().every(t=>t.readyState==='ended'))));
  metrics.elapsedMs=Date.now()-started;metrics.pass=true;
 }catch(error){metrics.failure=error.message;metrics.diagnostics=[];for(const page of pages)metrics.diagnostics.push({stats:await stats(page),ice:await page.evaluate(()=>window.qaIceErrors),voice:await page.locator('.mp-voice').textContent()});throw error;}
 finally{await cpu.detach();report.scenarios.push(metrics);await closeAll();}
}
(async()=>{
 try{
  browser=await chromium.launch({channel:'msedge',headless:true,args:['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream',`--use-file-for-fake-audio-capture=${tone}`]});
  if(!process.argv.includes('--relay-only'))for(const count of [2,4,6])await scenario(count,false);
  await scenario(2,true,true);
  assert.equal(report.errors.length,0,JSON.stringify(report.errors));assert.equal(report.http5xx.length,0);
  report.pass=true;
 }catch(error){report.failure=error.stack;process.exitCode=1;}
 finally{await closeAll();await browser?.close();report.cleanup.push('all contexts and browser closed');fs.writeFileSync(path.join(out,process.argv.includes('--relay-only')?'voice-relay.json':'voice-mesh.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));}
})();
