const fs=require('fs'),path=require('path'),crypto=require('crypto');
const {chromium}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream']});const context=await browser.newContext({permissions:['microphone']});
 try{
  const origin='http://127.0.0.1:5198';await context.request.post(origin+'/__qa/identity/1');
  const {room_code}=await (await context.request.post(origin+'/__qa/room/2')).json();
  const config=await (await context.request.get(`${origin}/api/v1/multiplayer/rooms/${room_code}/voice-config`)).json();
  const page=await context.newPage();await page.goto(origin+'/__qa/health');
  const probes=[];
  for(const transport of ['udp','tcp'])probes.push(await page.evaluate(async({config,transport})=>{
   const iceServers=config.iceServers.filter(s=>s.username).map(s=>({...s,urls:`turn:127.0.0.1:53479?transport=${transport}`}));
   const pc=new RTCPeerConnection({iceServers,iceTransportPolicy:'relay'}),errors=[],candidates=[];
   pc.onicecandidate=e=>{if(e.candidate)candidates.push({type:e.candidate.type,address:e.candidate.address,protocol:e.candidate.protocol});};
   pc.onicecandidateerror=e=>errors.push({code:e.errorCode,text:e.errorText,url:e.url});
   pc.createDataChannel('qa');await pc.setLocalDescription(await pc.createOffer());
   await new Promise(r=>setTimeout(r,10000));pc.close();return {transport,errors,candidates};
  },{config,transport}));
  const relayPair=await page.evaluate(async config=>{
   const errors=[],a=new RTCPeerConnection({iceServers:config.iceServers,iceTransportPolicy:'relay'}),b=new RTCPeerConnection({iceServers:config.iceServers,iceTransportPolicy:'relay'});
   a.onicecandidateerror=b.onicecandidateerror=e=>errors.push({code:e.errorCode,text:e.errorText});
   const stream=await navigator.mediaDevices.getUserMedia({audio:true});for(const t of stream.getTracks()){a.addTrack(t,stream);b.addTrack(t,stream);}
   const gather=pc=>new Promise(r=>{const timer=setTimeout(r,10000);pc.onicegatheringstatechange=()=>{if(pc.iceGatheringState==='complete'){clearTimeout(timer);r();}};});
   await a.setLocalDescription(await a.createOffer());await gather(a);await b.setRemoteDescription(a.localDescription);
   await b.setLocalDescription(await b.createAnswer());await gather(b);await a.setRemoteDescription(b.localDescription);
   await new Promise(r=>setTimeout(r,8000));const result={states:[a.connectionState,b.connectionState],errors,candidates:[a.localDescription.sdp.match(/a=candidate:.*/g),b.localDescription.sdp.match(/a=candidate:.*/g)]};
   a.close();b.close();stream.getTracks().forEach(t=>t.stop());return result;
  },config);
  const username=`${Math.floor(Date.now()/1000)-60}:1:${room_code}`;
  const credential=crypto.createHmac('sha1','disposable-turn-qa-only').update(username).digest('base64');
  const expired=await page.evaluate(async({username,credential})=>{
   const pc=new RTCPeerConnection({iceTransportPolicy:'relay',iceServers:[{urls:'turn:127.0.0.1:53479?transport=tcp',username,credential}]}),errors=[],relays=[];
   pc.onicecandidate=e=>{if(e.candidate?.type==='relay')relays.push(e.candidate.type);};pc.onicecandidateerror=e=>errors.push({code:e.errorCode,text:e.errorText});
   pc.createDataChannel('expired-qa');await pc.setLocalDescription(await pc.createOffer());await new Promise(r=>setTimeout(r,8000));pc.close();return {relays,errors};
  },{username,credential});
  const result={probes,relayPair,expired,secretReturned:JSON.stringify(config).includes('disposable-turn-qa-only')};
  const target=path.resolve(__dirname,'../tmp/multiplayer-final-20261011/turn-probe.json');fs.writeFileSync(target,JSON.stringify(result,null,2));console.log(JSON.stringify(result,null,2));
 }finally{await context.close();await browser.close();}
})();
