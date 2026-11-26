// Convert a licensed public MP3 preview to PCM WAV without synthesizing audio.
const fs=require('fs');
const {chromium}=require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
  const browser=await chromium.launch({channel:'msedge',headless:true});
  const page=await browser.newPage();
  const result=await page.evaluate(async base64=>{
    const bytes=Uint8Array.from(atob(base64),c=>c.charCodeAt(0));
    const context=new OfflineAudioContext(1,1,48000),audio=await context.decodeAudioData(bytes.buffer);
    // Preserve the recorded attack; bound the release to a six-second demo clip.
    const count=Math.min(audio.length,Math.round(audio.sampleRate*6));
    const wav=new ArrayBuffer(44+count*2),view=new DataView(wav);
    const text=(at,value)=>[...value].forEach((c,i)=>view.setUint8(at+i,c.charCodeAt(0)));
    text(0,'RIFF');view.setUint32(4,36+count*2,true);text(8,'WAVE');text(12,'fmt ');
    view.setUint32(16,16,true);view.setUint16(20,1,true);view.setUint16(22,1,true);
    view.setUint32(24,audio.sampleRate,true);view.setUint32(28,audio.sampleRate*2,true);
    view.setUint16(32,2,true);view.setUint16(34,16,true);text(36,'data');view.setUint32(40,count*2,true);
    let peak=0;
    for(let i=0;i<count;i++){
      let value=0;for(let ch=0;ch<audio.numberOfChannels;ch++)value+=audio.getChannelData(ch)[i]/audio.numberOfChannels;
      // Short release prevents a clipped tail, leaving the attack untouched.
      value*=Math.min(1,(count-i)/(audio.sampleRate*.25));peak=Math.max(peak,Math.abs(value));
      view.setInt16(44+i*2,Math.round(Math.max(-1,Math.min(1,value))*32767),true);
    }
    let encoded='';const data=new Uint8Array(wav);for(let i=0;i<data.length;i+=8192)encoded+=String.fromCharCode(...data.slice(i,i+8192));
    return {base64:btoa(encoded),sampleRate:audio.sampleRate,duration:count/audio.sampleRate,peak,sourceDuration:audio.duration};
  },fs.readFileSync(process.argv[2]).toString('base64'));
  fs.writeFileSync(process.argv[3],Buffer.from(result.base64,'base64'));delete result.base64;console.log(JSON.stringify(result));
  await browser.close();
})().catch(error=>{console.error(error);process.exitCode=1;});
