import { API } from "../services/api";

const channels = ["ambience", "music", "suspense", "effects", "voices", "spatial", "horror", "impact"];
// Original ambience plus administrator-owned/licensed recorded media.
export class ReaderAudio {
  constructor({ onBlocked = () => {}, privateAssets = false } = {}) {
    this.context = null; this.sources = new Map(); this.buffers = new Map(); this.pending = new Map();
    this.retiring = new Set(); this.onBlocked = onBlocked; this.privateAssets = privateAssets;
    this.enabled = false; this.disposed = false; this.epoch = 0; this.settings = {}; this.sceneKey = null;
    this.abort = new AbortController();
    this.duck = 1;
  }
  async unlock() {
    try {
      const Audio = window.AudioContext || window.webkitAudioContext;
      if (!Audio) throw new Error("Audio unavailable");
      if (!this.context) {
        this.context = new Audio(); this.master = this.context.createGain(); this.master.gain.value = 0.4;
        const compressor = this.context.createDynamicsCompressor(); compressor.threshold.value = -20; compressor.ratio.value = 8;
        this.master.connect(compressor); compressor.connect(this.context.destination);
      }
      await this.context.resume();
      if (this.context.state !== "running") throw new Error("Playback blocked");
      this.enabled = true; return true;
    } catch { this.enabled = false; this.onBlocked(); return false; }
  }
  configure(settings) {
    const previous=this.settings;
    this.settings = settings;
    if (!settings.sound || settings.theme === "plain") { this.stopAll(); this.enabled = false; }
    for (const [channel, track] of this.sources) track.gain.gain.setTargetAtTime(this.trackVolume(channel,track)*track.intensity, this.context.currentTime, 0.1);
    if(previous.bgmEnabled!==settings.bgmEnabled || previous.ambienceEnabled!==settings.ambienceEnabled)this.background(this.currentScene);
  }
  loopAllowed(channel){if(['spatial','horror','impact','voices'].includes(channel))return true;return (channel==='music'?this.settings.bgmEnabled:this.settings.ambienceEnabled)!==false;}
  background(scene) {
    for(const [channel,track] of this.sources)if(!track.horror && (channel==='music' || track.loop) && !this.loopAllowed(channel))this.stop(channel,.15);
    if(!scene || !this.enabled)return;
    if(this.loopAllowed('ambience') && scene.environment!=='silence' && !this.sources.has('ambience'))this.play('ambience',scene.environment,{loop:true,asset_id:scene.ambience_asset_id,fade:1.5});
    if(this.loopAllowed('music') && scene.music && !this.sources.has('music'))this.play('music','music',{loop:true,asset_id:scene.music_asset_id,tone:scene.musicTone,fade:1.5});
    const channel=scene.channel||'suspense';
    if(scene.sound && this.loopAllowed(channel) && !this.sources.has(channel))this.play(channel,scene.sound,{loop:true,asset_id:scene.asset_id,fade:scene.fade});
  }
  trackVolume(channel,track={}) {
    if(['spatial','voices','impact'].includes(channel))return Math.min(.6,Math.max(0,this.settings[`${channel}Volume`]??.25))*.45*(track.mixGain??1);
    if(track.horror)return Math.min(.6,Math.max(0,this.settings.horrorVolume??.3))*.55*(track.mixGain??1);
    return this.volume(channel)*(['ambience','music'].includes(channel)?this.duck:1);
  }
  duckBackground(value=1) {
    this.duck=Math.max(0,Math.min(1,value));
    if(!this.context)return;
    for(const channel of ['ambience','music']){
      const track=this.sources.get(channel);
      if(track)track.gain.gain.setTargetAtTime(this.trackVolume(channel,track)*track.intensity,this.context.currentTime,.08);
    }
  }
  volume(channel) {
    const key = channel === "ambience" ? "ambienceVolume" : channel === "music" ? "musicVolume" : "effectsVolume";
    return Math.min(0.6, Math.max(0, this.settings[key] ?? 0.2)) * (channel === "effects" ? 0.55 : 0.4);
  }
  async preload(ids) {
    if (!this.context || !this.enabled || this.disposed) return;
    await Promise.allSettled([...new Set(ids.filter(Boolean))].slice(0,3).map(id => this.load(id)));
  }
  async load(id) {
    if (this.buffers.has(id)) return this.buffers.get(id);
    if (this.pending.has(id)) return this.pending.get(id);
    if (this.pending.size >= 3) throw new Error("Audio preload budget reached");
    const request = (async () => {
      const url = `${API}/api/v1/${this.privateAssets ? "admin/" : ""}readers-corner/assets/${id}`;
      const response = await fetch(url, { credentials: "include", signal: this.abort.signal });
      if (!response.ok) throw new Error("Missing audio asset");
      const bytes = await response.arrayBuffer();
      if (bytes.byteLength > 12_000_000 || this.disposed) throw new Error("Audio asset unavailable");
      const buffer = await this.context.decodeAudioData(bytes);
      if (this.disposed) return null;
      const size = value => (value.length || 0) * (value.numberOfChannels || 1) * 4;
      if (size(buffer) > 16_000_000) throw new Error("Decoded audio exceeds memory budget");
      if(buffer.getChannelData) {
        let peak=0;
        for(let channel=0;channel<buffer.numberOfChannels;channel++)for(const value of buffer.getChannelData(channel))peak=Math.max(peak,Math.abs(value));
        const scale=peak>0?Math.min(2,0.6/peak):1;
        for(let channel=0;channel<buffer.numberOfChannels;channel++){const data=buffer.getChannelData(channel);for(let i=0;i<data.length;i++)data[i]*=scale;}
      }
      while (this.buffers.size && (this.buffers.size >= 6 || [...this.buffers.values()].reduce((sum,value)=>sum+size(value),0)+size(buffer)>32_000_000)) this.buffers.delete(this.buffers.keys().next().value);
      this.buffers.set(id, buffer); return buffer;
    })().finally(() => this.pending.delete(id));
    this.pending.set(id,request); return request;
  }
  texture(sound, channel, tone=130.81) {
    const context = this.context;
    if(sound==='music') {
      const length=context.sampleRate*8,buffer=context.createBuffer(1,length,context.sampleRate),data=buffer.getChannelData(0);
      const notes=[1,1.5,1.25,1.125];
      for(let i=0;i<length;i++) {
        const t=i/context.sampleRate,part=t%2,freq=Math.min(262,Math.max(65,tone))*notes[Math.floor(t/2)%4];
        const envelope=Math.sin(Math.PI*part/2)**2;
        data[i]=envelope*(Math.sin(2*Math.PI*freq*t)*.35+Math.sin(2*Math.PI*freq*.5*t)*.2);
      }
      const source=context.createBufferSource();source.buffer=buffer;return source;
    }
    if (['metallic-impact','impact'].includes(sound)) {
      const length=context.sampleRate*2,buffer=context.createBuffer(1,length,context.sampleRate),data=buffer.getChannelData(0);
      for(let i=0;i<length;i++) {
        const t=i/context.sampleRate,attack=Math.min(1,t/.012),decay=Math.exp(-t*(sound==='impact'?7:4));
        const hit=sound==='impact'?Math.sin(2*Math.PI*55*t)*.35:
          Math.sin(2*Math.PI*196*t)*.2+Math.sin(2*Math.PI*521*t)*.1+Math.sin(2*Math.PI*830*t)*.06;
        data[i]=attack*decay*(hit+(Math.random()*2-1)*.08*Math.exp(-t*35));
      }
      const source=context.createBufferSource();source.buffer=buffer;return source;
    }
    if (["drone", "heartbeat"].includes(sound)) {
      const source = context.createOscillator(); source.type = ["metallic-impact", "impact"].includes(sound) ? "triangle" : "sine";
      const freq = sound === "heartbeat" ? 52 : 65;
      source.frequency.value = freq;
      if (channel === "music") source.frequency.setTargetAtTime(freq * 1.005, context.currentTime + 2, 2);
      return source;
    }
    const length = context.sampleRate * (sound === 'thunder' ? 4 : 2);
    const buffer = context.createBuffer(1, length, context.sampleRate), data = buffer.getChannelData(0);
    let brown = 0;
    for(let i=0;i<length;i++) {
      const t=i/context.sampleRate,white=Math.random()*2-1;
      brown=(brown+white*0.035)/1.02;
      // Distinct restrained signatures for each environment; no third-party media.
      const pulse=(rate,power=8)=>Math.pow(Math.max(0,Math.sin(t*rate)),power);
      let sample=brown;
      if(sound==='night-insects')sample=brown*.25+Math.sin(t*2*Math.PI*1800)*pulse(12)*.12;
      else if(sound==='forest')sample=brown*.65+Math.sin(t*2*Math.PI*(1100+150*Math.sin(t*6)))*pulse(4,16)*.07;
      else if(sound==='wind')sample=brown*(.35+.65*Math.sin(t*Math.PI/2)**2);
      else if(sound==='rain')sample=white*.12+brown*.3;
      else if(sound==='thunderstorm')sample=brown*.85+white*.07+Math.sin(t*2*Math.PI*38)*pulse(3,4)*.06;
      else if(sound==='haunted-building')sample=brown*.35+Math.sin(t*2*Math.PI*(80+25*Math.sin(t*3)))*pulse(2,4)*.09;
      else if(sound==='underground-chamber')sample=brown*.35+Math.sin(t*2*Math.PI*43)*.06;
      else if(sound==='cave')sample=brown*.3+Math.sin(t*2*Math.PI*650)*pulse(5,32)*.05;
      else if(sound==='thunder')sample=(brown*1.5+white*.06+Math.sin(t*2*Math.PI*35)*.1)*Math.sin(Math.PI*Math.min(1,t/4))**2;
      else if(sound==='scream')sample=(Math.sin(t*2*Math.PI*(420+90*Math.sin(t*2)))*.09+white*.025)*Math.sin(Math.PI*t/2)**2;
      else if(sound==='footsteps')sample=brown*pulse(9);
      else if(sound==='breathing')sample=brown*(.3+.7*Math.sin(t*2)**2);
      else if(sound==='whisper')sample=(white*.09+brown*.2)*(.3+.7*Math.sin(t*2)**2);
      data[i]=Math.max(-.6,Math.min(.6,sample));
    }
    const source = context.createBufferSource(); source.buffer = buffer; return source;
  }
  stop(channel, fade=0.4) {
    const track=this.sources.get(channel); if(!track) return;
    this.sources.delete(channel); clearTimeout(track.timer);
    const t=this.context.currentTime;
    track.gain.gain.cancelScheduledValues(t); track.gain.gain.setTargetAtTime(0,t,Math.max(0.03,fade/3));
    this.retiring.add(track);
    while(this.retiring.size>2) { const old=this.retiring.values().next().value; this.finish(old); }
    track.timer=setTimeout(()=>this.finish(track),fade*1000+80);
  }
  finish(track) {
    clearTimeout(track.timer); try { track.source.stop(); } catch { /* already ended */ }
    track.source.disconnect(); track.gain.disconnect();for(const node of track.nodes||[])node.disconnect(); this.retiring.delete(track);
  }
  async play(channel, sound, { asset_id, loop=false, duration=4, fade=1, priority=1, intensity=0.5, tone, horror=false, recordedOnly=false, startAt=0, offset=0, position=null, reverb=false, lowpass=null, mixGain=1 }={}) {
    if (!channels.includes(channel) || !this.enabled || this.disposed || this.context?.state!=="running") return false;
    if(!horror && (loop || channel==='music') && !this.loopAllowed(channel))return false;
    const existing=this.sources.get(channel);
    if (!loop && existing && existing.priority>priority) return false;
    const epoch=this.epoch;
    let source;
    if(asset_id) {
      try { const buffer=await this.load(asset_id); if(!buffer) return false; source=this.context.createBufferSource(); source.buffer=buffer; }
      catch { if(recordedOnly)return false; }
    }
    if(this.disposed || !this.enabled || (!horror && epoch!==this.epoch)) return false;
    if(!horror && (loop || channel==='music') && !this.loopAllowed(channel))return false;
    if(recordedOnly && !source)return false;
    source ||= this.texture(sound || "drone",channel,tone??this.currentScene?.musicTone??130.81);
    if ('loop' in source) source.loop=loop;
    this.stop(channel,fade);
    const gain=this.context.createGain(); gain.gain.value=0;
    const nodes=[];let output=source;
    if(lowpass && this.context.createBiquadFilter){const filter=this.context.createBiquadFilter();filter.type='lowpass';filter.frequency.value=lowpass;output.connect(filter);nodes.push(filter);output=filter;}
    const scheduled=Math.max(this.context.currentTime,startAt);
    if(position && this.context.createPanner){
      const panner=this.context.createPanner();panner.panningModel='HRTF';panner.distanceModel='inverse';panner.refDistance=1;panner.maxDistance=12;panner.rolloffFactor=.5;
      if(panner.positionX){panner.positionX.setValueAtTime(position.x||0,scheduled);panner.positionY.setValueAtTime(0,scheduled);panner.positionZ.setValueAtTime(position.z??-1,scheduled);if(position.endX!==undefined && position.endX!==null)panner.positionX.linearRampToValueAtTime(position.endX,scheduled+duration);}
      else panner.setPosition?.(position.x||0,0,position.z??-1);
      output.connect(panner);nodes.push(panner);output=panner;
    }else if(position && this.context.createStereoPanner){const pan=this.context.createStereoPanner();pan.pan.setValueAtTime(Math.max(-1,Math.min(1,(position.x||0)/3)),scheduled);if(position.endX!==undefined)pan.pan.linearRampToValueAtTime(Math.max(-1,Math.min(1,position.endX/3)),scheduled+duration);output.connect(pan);nodes.push(pan);output=pan;}
    output.connect(gain);gain.connect(this.master);
    if(reverb && this.context.createConvolver){
      const convolution=this.context.createConvolver(),wet=this.context.createGain();
      if(!this.impulse){const n=Math.floor(this.context.sampleRate*.7);this.impulse=this.context.createBuffer(2,n,this.context.sampleRate);let seed=73;for(let c=0;c<2;c++){const data=this.impulse.getChannelData(c);for(let i=0;i<n;i++){seed=(seed*16807)%2147483647;data[i]=(seed/2147483647*2-1)*Math.pow(1-i/n,3)*.15;}}}
      convolution.buffer=this.impulse;wet.gain.value=.14;gain.connect(convolution);convolution.connect(wet);wet.connect(this.master);nodes.push(convolution,wet);
    }
    const t=Math.max(this.context.currentTime,startAt), volume=this.trackVolume(channel,{horror,mixGain})*Math.min(1,Math.max(0,intensity));
    gain.gain.setTargetAtTime(volume,t,Math.max(0.03,fade/3));
    if(sound==='heartbeat' && !loop) for(let beat=0;beat<Math.min(60,duration);beat++) {
      gain.gain.setTargetAtTime(volume,t+beat,.03);gain.gain.setTargetAtTime(volume*.1,t+beat+.16,.04);
      gain.gain.setTargetAtTime(volume*.7,t+beat+.28,.03);gain.gain.setTargetAtTime(volume*.08,t+beat+.45,.08);
    }
    const track={source,gain,nodes,mixGain,priority,horror,loop,intensity:Math.min(1,Math.max(0,intensity)),timer:null}; this.sources.set(channel,track);
    if(offset)source.start(t,offset);else source.start(t);
    if(!loop) track.timer=setTimeout(()=>{
      if(this.sources.get(channel)!==track)return;
      this.stop(channel,Math.min(0.5,fade));
      // A passage music cue temporarily uses the music channel, then restores
      // its chapter score rather than leaving the remaining chapter silent.
      if(channel==='music'&&this.currentScene?.music&&epoch===this.epoch)
        this.play('music','music',{loop:true,asset_id:this.currentScene.music_asset_id,tone:this.currentScene.musicTone,fade:1.5});
    }, (Math.max(0,t-this.context.currentTime)+Math.min(60,duration))*1000);
    return true;
  }
  scene(scene) {
    this.currentScene=scene;
    if(!this.enabled) return;
    const key=JSON.stringify(scene); if(key===this.sceneKey) return;
    this.sceneKey=key; this.epoch++;
    for(const ch of ["suspense","effects","voices"])if(!this.sources.get(ch)?.horror)this.stop(ch,0.3);
    if(scene.environment==="silence") this.stop("ambience",scene.fade);
    else this.play("ambience",scene.environment,{loop:true,asset_id:scene.ambience_asset_id,fade:scene.fade||1.5});
    if(scene.music) this.play("music","music",{loop:true,asset_id:scene.music_asset_id,tone:scene.musicTone,fade:2}); else this.stop("music",1);
    if(scene.sound) this.play(scene.channel||"suspense",scene.sound,{loop:true,asset_id:scene.asset_id,fade:scene.fade});
  }
  stopAll() { this.epoch++; this.sceneKey=null; this.duck=1; for(const channel of [...this.sources.keys()]) this.stop(channel,0.15); }
  async suspend() { this.stopAll(); if(this.context?.state==="running") await this.context.suspend().catch(()=>{}); }
  async resume() { if(this.enabled && this.context?.state==="suspended") await this.context.resume().catch(()=>this.onBlocked()); }
  destroy() {
    this.disposed=true; this.abort.abort(); this.epoch++;
    for(const track of [...this.sources.values(),...this.retiring]) this.finish(track);
    this.impulse=null;this.sources.clear(); this.buffers.clear(); this.pending.clear(); this.context?.close().catch(()=>{});
  }
}
