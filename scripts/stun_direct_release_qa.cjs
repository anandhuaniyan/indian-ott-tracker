const fs=require('fs'),path=require('path');
const {chromium}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true});const context=await browser.newContext();
 const result={productionWrites:false,stun:'stun:127.0.0.1:53481'};
 try{
  const page=await context.newPage();await page.goto('http://127.0.0.1:5198/__qa/health');
  Object.assign(result,await page.evaluate(async()=>{
   const config={iceServers:[{urls:'stun:127.0.0.1:53481'}]},a=new RTCPeerConnection(config),b=new RTCPeerConnection(config),candidates=[],errors=[];
   for(const pc of [a,b]){pc.onicecandidate=e=>{if(e.candidate)candidates.push({type:e.candidate.type,address:e.candidate.address});};pc.onicecandidateerror=e=>errors.push({code:e.errorCode,text:e.errorText});}
   const data=a.createDataChannel('stun-direct-qa');let received=false;
   b.ondatachannel=e=>{e.channel.onmessage=message=>{received=message.data==='stun-direct-check';};};
   const gather=pc=>pc.iceGatheringState==='complete'?Promise.resolve():new Promise(resolve=>{const t=setTimeout(resolve,10000);pc.addEventListener('icegatheringstatechange',()=>{if(pc.iceGatheringState==='complete'){clearTimeout(t);resolve();}});});
   await a.setLocalDescription(await a.createOffer());await gather(a);await b.setRemoteDescription(a.localDescription);
   await b.setLocalDescription(await b.createAnswer());await gather(b);await a.setRemoteDescription(b.localDescription);
   if(data.readyState==='open')data.send('stun-direct-check');else data.onopen=()=>data.send('stun-direct-check');
   await new Promise(r=>setTimeout(r,3000));const state=[a.connectionState,b.connectionState];a.close();b.close();return {candidates,errors,state,received,pass:received&&candidates.some(c=>c.type==='srflx')};
  }));
 }finally{await context.close();await browser.close();fs.writeFileSync(path.resolve(__dirname,'../tmp/multiplayer-final-20261011/stun-direct.json'),JSON.stringify(result,null,2));console.log(JSON.stringify(result,null,2));}
})();
