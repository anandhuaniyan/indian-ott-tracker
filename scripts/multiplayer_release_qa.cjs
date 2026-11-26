/* Bounded, genuine Chromium interactions against one disposable API+dist server. */
const fs=require('fs'),path=require('path'),assert=require('assert/strict');
const {chromium}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root=path.resolve(__dirname,'..'),out=path.join(root,'tmp/multiplayer-20261011/browser');
fs.mkdirSync(out,{recursive:true});
// Deterministic synthetic microphone tone through Chromium's actual media path.
// The default fake microphone may be silent/pulsed, making RMS assertions flaky.
const tone=path.join(out,'synthetic-microphone.wav'),rate=48000,samples=rate*4;
const wav=Buffer.alloc(44+samples*2);wav.write('RIFF');wav.writeUInt32LE(wav.length-8,4);
wav.write('WAVEfmt ',8);wav.writeUInt32LE(16,16);wav.writeUInt16LE(1,20);wav.writeUInt16LE(1,22);
wav.writeUInt32LE(rate,24);wav.writeUInt32LE(rate*2,28);wav.writeUInt16LE(2,32);wav.writeUInt16LE(16,34);
wav.write('data',36);wav.writeUInt32LE(samples*2,40);
for(let i=0;i<samples;i++)wav.writeInt16LE(Math.round(Math.sin(i*2*Math.PI*440/rate)*12000),44+i*2);
fs.writeFileSync(tone,wav);
const origin='http://127.0.0.1:5197',checks=[],errors=[],unexpected5xx=[];
const expectedAuthErrors=[];let checkingGuestLogin=false;
const starting=JSON.parse(fs.readFileSync(path.join(root,'tmp/multiplayer-20261011/baseline/registry.json'),'utf8'));
let browser,one,two,desktop,a,b;const snapshots=new Map(),voiceSnapshots=new Map(),rtc=[],cleanup=[];
function track(page,label){
  page.on('pageerror',error=>errors.push({label,message:error.message}));
  page.on('console',msg=>{if(msg.type()==='error'){const record={label,message:msg.text()};if(checkingGuestLogin&&label==='guest'&&msg.text().includes('401'))expectedAuthErrors.push(record);else errors.push(record);}});
  page.on('response',response=>{if(response.status()>=500)unexpected5xx.push({label,status:response.status(),url:response.url()});});
  page.on('websocket',ws=>ws.on('framereceived',event=>{try{const message=JSON.parse(event.payload);if(message.state)snapshots.set(page,message);if(message.type==='VOICE_PEERS')voiceSnapshots.set(page,message);}catch{}}));
}
async function until(predicate,label,timeout=10000){const start=Date.now();while(!predicate()){if(Date.now()-start>timeout)throw new Error(`Timed out: ${label}`);await new Promise(resolve=>setTimeout(resolve,50));}}
async function audit(page,label){
  const dimensions=await page.evaluate(()=>({width:innerWidth,scroll:document.documentElement.scrollWidth}));
  assert(dimensions.scroll<=dimensions.width+1,`${label} horizontal overflow ${JSON.stringify(dimensions)}`);
  checks.push({label,...dimensions,pass:true});
}
async function clickMove(page,from,to){
  await page.getByRole('button',{name:new RegExp(`^${from},`)}).tap();
  await page.getByRole('button',{name:new RegExp(`^${to},.*legal target`)}).tap();
}
async function createRoom(page,key){
  await page.goto(`${origin}/games/${key}`);
  const reject=page.getByRole('button',{name:'Reject optional',exact:true});
  if(await reject.count())await reject.click();
  await page.getByRole('button',{name:'Create private room',exact:true}).click();
  await page.locator('.mp-code').waitFor();
  return (await page.locator('.mp-code').textContent()).trim();
}
async function iceStats(page){return page.evaluate(async()=>{
  const result=[];for(const pc of window.__qaPeers){const stats=await pc.getStats();result.push({state:pc.connectionState,send:[...stats.values()].filter(s=>s.type==='outbound-rtp'&&s.kind==='audio').map(s=>s.bytesSent),receive:[...stats.values()].filter(s=>s.type==='inbound-rtp'&&s.kind==='audio').map(s=>s.bytesReceived),tracks:pc.getSenders().filter(s=>s.track).map(s=>({enabled:s.track.enabled,state:s.track.readyState}))});}return result;
});}
(async()=>{
  try{
    browser=await chromium.launch({channel:'msedge',headless:true,args:['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream',`--use-file-for-fake-audio-capture=${tone}`]});
    const options={viewport:{width:390,height:844},hasTouch:true,permissions:['microphone','clipboard-read','clipboard-write'],recordVideo:{dir:out,size:{width:390,height:844}}};
    one=await browser.newContext(options);two=await browser.newContext({...options,recordVideo:undefined});
    const instrument=()=>{
      window.__qaPeers=[];window.__qaAudio=[];window.__qaStreams=[];
      const Native=window.RTCPeerConnection;window.RTCPeerConnection=class extends Native{constructor(...args){super(...args);window.__qaPeers.push(this);}};
      const NativeAudio=window.Audio;window.Audio=function(...args){const element=new NativeAudio(...args);window.__qaAudio.push(element);return element;};window.Audio.prototype=NativeAudio.prototype;
      const getUserMedia=navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
      navigator.mediaDevices.getUserMedia=async(...args)=>{const stream=await getUserMedia(...args);window.__qaStreams.push(stream);return stream;};
    };
    await one.addInitScript(instrument);await two.addInitScript(instrument);
    a=await one.newPage();b=await two.newPage();track(a,'host');track(b,'guest');
    await one.request.post(`${origin}/__games_test__/identity/player`);
    await two.request.post(`${origin}/__games_test__/identity/admin`);
    const hostBefore=(await (await one.request.get(`${origin}/api/v1/multiplayer/chess/profile`)).json()).rating;
    const guestBefore=(await (await two.request.get(`${origin}/api/v1/multiplayer/chess/profile`)).json()).rating;
    const code=await createRoom(a,'chess');
    assert.equal(await a.evaluate(()=>window.__qaStreams.length),0,'microphone must be opt-in');
    await a.getByRole('button',{name:'Copy code',exact:true}).click();assert.equal(await a.evaluate(()=>navigator.clipboard.readText()),code);
    await a.getByRole('button',{name:'Copy link',exact:true}).click();assert.equal(await a.evaluate(()=>navigator.clipboard.readText()),`${origin}/games/join?code=${code}`);
    assert.equal(await a.getByRole('link',{name:'WhatsApp',exact:true}).getAttribute('href'),`https://wa.me/?text=${encodeURIComponent(`Join my OTTTracker Chess game: ${origin}/games/join?code=${code}`)}`);
    checks.push({label:'Real clipboard code/link; safe WhatsApp payload (no message sent)',pass:true});
    await a.getByLabel('Your color',{exact:true}).selectOption('White');
    await a.getByLabel('Time per player',{exact:true}).selectOption('5 min');
    await b.goto(`${origin}/games/join?code=${code}`);
    const reject=b.getByRole('button',{name:'Reject optional',exact:true});if(await reject.count())await reject.click();
    await b.getByText('Host chose White, 5 min. Waiting for host.',{exact:true}).waitFor();
    await a.getByRole('button',{name:'Enable voice',exact:true}).click();
    await b.getByRole('button',{name:'Enable voice',exact:true}).click();
    let received=false;
    for(let attempt=0;attempt<80;attempt++){
      const first=await iceStats(a),second=await iceStats(b);
      if(first.some(s=>s.receive.some(bytes=>bytes>0))&&second.some(s=>s.receive.some(bytes=>bytes>0))){rtc.push({host:first,guest:second});received=true;break;}
      await a.waitForTimeout(100);
    }
    assert(received,'real WebRTC synthetic audio must arrive in both isolated contexts');
    await until(()=>voiceSnapshots.get(a)?.peers['2']?.speaking&&voiceSnapshots.get(b)?.peers['1']?.speaking,'synthetic speaking status reaches both authenticated peers');
    // Chromium's synthetic device is not a physical speaking-status sign-off.
    checks.push({label:'Voice peer status visible in both real contexts',host:voiceSnapshots.get(a),guest:voiceSnapshots.get(b),pass:!!voiceSnapshots.get(a)&&!!voiceSnapshots.get(b)});
    await a.getByRole('button',{name:'Mute microphone',exact:true}).click();
    assert((await iceStats(a)).some(s=>s.tracks.some(track=>!track.enabled)));
    await until(()=>voiceSnapshots.get(b)?.peers['1']?.muted&&!voiceSnapshots.get(b)?.peers['1']?.speaking,'remote mute/status propagation');
    await b.getByRole('button',{name:'Mute incoming',exact:true}).click();
    assert(await b.evaluate(()=>window.__qaAudio.length>0&&window.__qaAudio.every(audio=>audio.muted)));
    await a.getByRole('button',{name:'Unmute microphone',exact:true}).click();
    await b.getByRole('button',{name:'Unmute incoming',exact:true}).click();
    assert(await b.evaluate(()=>window.__qaAudio.every(audio=>!audio.muted)));
    await a.getByRole('button',{name:'Start Chess',exact:true}).click();
    await a.locator('.chess-board').waitFor();
    await clickMove(a,'f2','f3');await until(()=>snapshots.get(b)?.moves.length===1,'white first move');
    await clickMove(b,'e7','e5');await until(()=>snapshots.get(a)?.moves.length===2,'black first move');
    const cancelled=a.getByRole('button',{name:'g2, white pawn',exact:true});
    await cancelled.scrollIntoViewIfNeeded();const box=await cancelled.boundingBox();
    const touchSession=await one.newCDPSession(a);
    await touchSession.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:box.x+box.width/2,y:box.y+box.height/2}]});
    await touchSession.send('Input.dispatchTouchEvent',{type:'touchCancel',touchPoints:[]});
    await touchSession.detach();
    assert.equal(await cancelled.getAttribute('aria-pressed'),'false');
    assert.equal(snapshots.get(a).moves.length,2);
    checks.push({label:'Native touch cancellation does not select or submit a Chess move',pass:true});
    for(const width of [320,375,390,430,1440]){
      await a.setViewportSize({width,height:width===1440?1000:844});await a.waitForTimeout(100);
      await audit(a,`Chess ${width}`);
      await a.locator('.chess-board-panel').screenshot({path:path.join(out,`chess-${width}.png`)});
    }
    await a.setViewportSize({width:740,height:360});await audit(a,'Chess landscape 740×360');
    await a.setViewportSize({width:390,height:844});
    await one.request.post(`${origin}/__games_test__/disconnect/${code}/1`);
    await a.getByRole('button',{name:'Reconnect',exact:true}).click();
    await until(()=>snapshots.get(a)?.moves.length===2,'reconnect preserves board');
    await a.locator('.mp-voice').getByText(/Room voice · connected/).waitFor({timeout:10000});
    await clickMove(a,'g2','g4');await until(()=>snapshots.get(b)?.moves.length===3,'white second move');
    await clickMove(b,'d8','h4');await a.getByText('checkmate',{exact:true}).waitFor();
    await a.getByText(`Local Admin: ${guestBefore} → ${guestBefore+10} (+10)`,{exact:true}).waitFor();
    await a.getByText(`Local Player: ${hostBefore} → ${Math.max(0,hostBefore-5)} (${hostBefore<5?-hostBefore:-5})`,{exact:true}).waitFor();
    checks.push({label:'Human Chess complete/checkmate/reconnect/rating',pass:true});
    const voiceAcross=await iceStats(a);assert(voiceAcross.some(s=>s.state==='connected'));rtc.push({afterResults:voiceAcross});
    await a.getByRole('button',{name:'Leave voice',exact:true}).click();
    assert((await iceStats(a)).every(s=>s.state==='closed'));
    assert((await iceStats(a)).every(s=>s.tracks.every(track=>track.state==='ended')));
    await b.getByRole('button',{name:'Leave voice',exact:true}).click();
    await a.getByRole('button',{name:'Leave table',exact:true}).click();
    const aiBefore=(await (await one.request.get(`${origin}/api/v1/multiplayer/chess/profile`)).json()).rating;
    await createRoom(a,'chess');await a.getByLabel('Your color',{exact:true}).selectOption('White');
    await a.getByLabel('Computer difficulty',{exact:true}).selectOption('Easy');
    await a.getByRole('button',{name:'Add computer (unrated)',exact:true}).click();
    await a.getByRole('button',{name:'Start Chess',exact:true}).click();await a.locator('.chess-board').waitFor();
    const plan=JSON.parse(fs.readFileSync(path.join(root,'tmp/multiplayer-20261011/ai-plan.json'),'utf8'));
    for(const [index,item] of plan.moves.entries()){
      await clickMove(a,item.human.slice(0,2),item.human.slice(2,4));
      if(item.human.length===5)await a.getByRole('button',{name:`Promote to ${{q:'queen',r:'rook',b:'bishop',n:'knight'}[item.human[4]]}`,exact:true}).click();
      await until(()=>snapshots.get(a).state==='FINISHED'||snapshots.get(a).moves.length>=(index+1)*2,'natural AI reply');
      if(item.reply)assert.equal(snapshots.get(a).moves[index*2+1].uci,item.reply);
    }
    await a.getByText('Unrated computer game · ratings unchanged.',{exact:true}).waitFor();
    assert.equal((await (await one.request.get(`${origin}/api/v1/multiplayer/chess/profile`)).json()).rating,aiBefore);
    checks.push({label:'Natural human-vs-Easy match completes, ratings unchanged',humanMoves:plan.moves.length,result:plan.result,pass:true});
    await a.getByRole('button',{name:'Leave table',exact:true}).click();
    for(const [timer,seconds,difficulty] of [['10 min',600,'Normal'],['30 min',1800,'Hard'],['60 min',3600,'Easy']]){
      await createRoom(a,'chess');await a.getByLabel('Your color',{exact:true}).selectOption('Black');
      await a.getByLabel('Time per player',{exact:true}).selectOption(timer);await a.getByLabel('Computer difficulty',{exact:true}).selectOption(difficulty);
      await a.getByRole('button',{name:'Add computer (unrated)',exact:true}).click();await a.getByRole('button',{name:'Start Chess',exact:true}).click();
      await until(()=>snapshots.get(a).state==='PLAYING'&&snapshots.get(a).moves.length===1,`${timer} initial computer move`);
      const state=snapshots.get(a);assert.equal(state.options.timer,timer);assert(state.clocks['1']<=seconds&&state.clocks['1']>seconds-1);
      const move=state.legal_moves[0];await clickMove(a,move.slice(0,2),move.slice(2,4));
      await until(()=>snapshots.get(a).moves.length>=3,'computer reply');
      await a.getByRole('button',{name:'Resign',exact:true}).click();await a.getByRole('button',{name:'Confirm resignation',exact:true}).click();
      await a.getByText('Unrated computer game · ratings unchanged.',{exact:true}).waitFor();
      checks.push({label:`${timer}, host Black, ${difficulty} AI, legal replies/resignation`,pass:true});
      await a.getByRole('button',{name:'Leave table',exact:true}).click();
    }
    const promotionFixture=await (await one.request.post(`${origin}/__multiplayer_test__/position/promotion`)).json();
    await a.goto(`${origin}/games/join?code=${promotionFixture.room_code}`);await a.locator('.chess-board').waitFor();
    await clickMove(a,'a7','a8');await a.getByRole('button',{name:'Promote to knight',exact:true}).click();
    await a.getByText('insufficient material',{exact:true}).waitFor();
    checks.push({label:'Promotion dialog → underpromotion → automatic draw',pass:true});
    await a.getByRole('button',{name:'Leave table',exact:true}).click();
    const timeoutFixture=await (await one.request.post(`${origin}/__multiplayer_test__/position/timeout`)).json();
    await a.goto(`${origin}/games/join?code=${timeoutFixture.room_code}`);await a.locator('.chess-board').waitFor();
    await a.getByText('timeout',{exact:true}).waitFor();checks.push({label:'Disconnected-independent server timeout',pass:true});
    const sequence=await createRoom(a,'five-lines');
    await a.getByRole('button',{name:'Add computer',exact:true}).click();
    await a.getByRole('button',{name:'Start match',exact:true}).click();
    await a.locator('.mp-five-board').waitFor();
    for(const width of [320,375,390,430,1440]){
      await a.setViewportSize({width,height:width===1440?1000:844});await a.waitForTimeout(100);
      await audit(a,`Five Lines ${width}`);
      const hand=await a.locator('.mp-suit-hand').evaluate(el=>({rows:new Set([...el.children].map(card=>Math.round(card.getBoundingClientRect().top))).size,count:el.children.length,scroll:el.scrollWidth,width:el.clientWidth}));
      assert(hand.rows<=2&&hand.scroll<=hand.width+1,JSON.stringify(hand));
      await a.locator('.mp-five-hand-panel').screenshot({path:path.join(out,`five-lines-hand-${width}.png`)});
    }
    await a.setViewportSize({width:390,height:844});let actions=0,jacks=0;
    while(snapshots.get(a).state==='PLAYING'&&actions<205){
      const state=snapshots.get(a);assert(!('hands' in state)&&!('deck' in state));
      if(state.current_turn!==state.you){await a.waitForTimeout(50);continue;}
      const index=state.legal_moves.findIndex(list=>list.length);
      if(index>=0){
        const card=state.hand[index];if(card.special)jacks++;
        await a.getByRole('button',{name:`Select ${card.value} of ${card.suit}`,exact:true}).nth(state.hand.slice(0,index).filter(c=>c.value===card.value&&c.suit===card.suit).length).tap();
        const [x,y]=state.legal_moves[index][0];
        await a.getByRole('button',{name:new RegExp(`row ${y+1}, column ${x+1},.*legal move`)}).tap();
        assert(await a.getByRole('dialog',{name:'Confirm board move'}).count()===0);
      }else await a.getByRole('button',{name:'Pass (no legal moves)',exact:true}).click();
      actions++;await until(()=>snapshots.get(a).action_sequence>state.action_sequence,'Five Lines acknowledged move');
    }
    assert(snapshots.get(a).state==='FINISHED');checks.push({label:'Full Five Lines vs computer match',actions,jacks,room:sequence,pass:true});
    for(const game of starting){
      await a.goto(`${origin}/games/${game.key}`);await a.getByRole('heading',{level:1,name:game.title,exact:true}).waitFor();
      await audit(a,`Preserved route ${game.key}`);
    }
    for(const key of ['property-empire','five-lines','color-clash','reverse-chaos']){
      const response=await one.request.post(`${origin}/__games_test__/six/${key}/Normal`);assert(response.ok());
      const {room_code}=await response.json();await a.goto(`${origin}/games/join?code=${room_code}`);
      await a.getByRole('button',{name:'Start match',exact:true}).click();
      await until(()=>snapshots.get(a)?.room_code===room_code&&snapshots.get(a).state==='PLAYING','six-seat started');
      await audit(a,`Six-player ${key} 390`);
      await a.locator('.mp-root').screenshot({path:path.join(out,`${key}-six-player.png`)});
      if(key==='reverse-chaos'){
        checkingGuestLogin=true;await two.clearCookies();await b.goto(`${origin}/games/join?code=${room_code}`);
        await b.getByRole('link',{name:'Sign in and join',exact:true}).click();
        await b.getByLabel('Email address',{exact:true}).fill('admin@local.invalid');await b.locator('input[name="password"]').fill('Local-Chess-QA-123');
        await b.getByRole('button',{name:'Login',exact:true}).click();
        await until(()=>snapshots.get(b)?.room_code===room_code,'real admin login returns to the correct room');
        checkingGuestLogin=false;checks.push({label:'Real guest → authenticated admin login → correct room',expectedAuthErrors:expectedAuthErrors.length,pass:true});
      }
    }
    await two.close();two=null;cleanup.push('guest context closed before desktop context opened');
    desktop=await browser.newContext({viewport:{width:1440,height:1000},hasTouch:false});
    const d=await desktop.newPage();track(d,'desktop');
    await desktop.request.post(`${origin}/__games_test__/identity/player`);
    await createRoom(d,'chess');await d.getByLabel('Your color',{exact:true}).selectOption('White');
    await d.getByLabel('Computer difficulty',{exact:true}).selectOption('Easy');
    await d.getByRole('button',{name:'Add computer (unrated)',exact:true}).click();
    await d.getByRole('button',{name:'Start Chess',exact:true}).click();
    const keyboardPawn=d.getByRole('button',{name:'e2, white pawn',exact:true});
    await keyboardPawn.focus();await d.keyboard.press('Space');await d.keyboard.press('ArrowUp');await d.keyboard.press('Enter');
    await until(()=>snapshots.get(d)?.moves.length>=2,'desktop keyboard move and computer reply');
    assert.equal(snapshots.get(d).moves[0].uci,'e2e3');
    await audit(d,'Non-touch desktop keyboard Chess 1440');
    await d.locator('.chess-layout').screenshot({path:path.join(out,'chess-desktop-keyboard.png')});
    await d.getByRole('button',{name:'Resign',exact:true}).click();await d.getByRole('button',{name:'Confirm resignation',exact:true}).click();
    await d.getByText('Unrated computer game · ratings unchanged.',{exact:true}).waitFor();
    checks.push({label:'Real desktop Space/ArrowUp/Enter legal move + computer reply',pass:true});
    assert(checks.every(check=>check.pass),JSON.stringify(checks.filter(check=>!check.pass)));
    assert.equal(unexpected5xx.length,0,JSON.stringify(unexpected5xx));
    assert.equal(errors.length,0,JSON.stringify(errors));
  }catch(error){if(a)await a.screenshot({path:path.join(out,'failure.png'),fullPage:true}).catch(()=>{});checks.push({label:'QA failure',pass:false,error:error.stack});process.exitCode=1;}
  finally{
    const video=a?.video();
    await desktop?.close();if(desktop)cleanup.push('desktop context closed');
    await two?.close();if(two)cleanup.push('guest context closed');
    await one?.close();if(one)cleanup.push('host context closed');
    if(video)fs.copyFileSync(await video.path(),path.join(out,'multiplayer-gameplay.webm'));
    await browser?.close();if(browser)cleanup.push('browser closed');
    fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({checks,rtc,errors,unexpected5xx,expectedAuthErrors,cleanup},null,2));
    console.log(JSON.stringify({checks,rtc,errors,unexpected5xx},null,2));
  }
})();
