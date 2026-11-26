import { API } from '../services/api';

// One bounded timeline owns the visual reveal, scheduled recording and ducking.
// It never substitutes procedural audio when a horror recording is unavailable.
export class HorrorTimeline {
  constructor(audio,notify,{privateAssets=false,onDiagnostic=()=>{}}={}) {
    this.audio=audio;this.notify=notify;this.privateAssets=privateAssets;
    this.images=new Map();this.imageInfo=new Map();this.token=0;this.timer=null;this.active=false;
    this.pendingImages=0;this.diagnostic=onDiagnostic;this.loading=false;this.phaseTimers=[];
  }
  image(id) {
    if(!id)return Promise.reject(new Error('Missing creature asset'));
    if(this.images.has(id))return this.images.get(id);
    if(this.pendingImages>=2)return Promise.reject(new Error('Creature preload budget reached'));
    while(this.images.size>=3)this.images.delete(this.images.keys().next().value);
    this.pendingImages++;
    const request=new Promise((resolve,reject)=>{
      const image=new Image();image.decoding='async';
      const timeout=setTimeout(()=>{image.src='';reject(new Error('Creature preload timed out'));},6000);
      image.onload=async()=>{
        clearTimeout(timeout);
        if(image.naturalWidth*image.naturalHeight>16_000_000){reject(new Error('Creature exceeds render budget'));return;}
        try{await image.decode();this.imageInfo.set(id,{width:image.naturalWidth,height:image.naturalHeight});resolve(image.src);}catch{reject(new Error('Invalid creature image'));}
      };
      image.onerror=()=>{clearTimeout(timeout);reject(new Error('Missing creature image'));};
      image.src=`${API}/api/v1/${this.privateAssets?'admin/':''}readers-corner/assets/${id}`;
    }).finally(()=>{this.pendingImages--;});
    this.images.set(id,request);request.catch(()=>this.images.delete(id));return request;
  }
  preload(events) {
    for(const event of events.filter(e=>e.cinematic && e.enabled!==false).slice(0,2))this.image(event.scene && innerWidth<=640 && event.scene.mobile_asset_id?event.scene.mobile_asset_id:event.visual_asset_id).catch(()=>{});
  }
  async start(event,preferences,{demo=false,immediate=false}={}) {
    this.cancel('Superseded by another sequence');const token=this.token;
    if(!event.enabled && event.enabled!==undefined)return;
    if(!preferences.horrorMode || (['jump-scare','corner_watcher'].includes(event.type)&&!preferences.jumpScares) || preferences.theme==='plain' || preferences.intensity<=0)return;
    this.loading=true;let stage='ghost';
    if(event.watcher)return this.startWatcher(event,preferences,token,{demo,immediate});
    if(event.scene)return this.startScene(event,preferences,token);
    try {
      const url=await this.image(event.visual_asset_id);
      this.diagnostic({ghost:'Loaded'});stage='sound';
      const audible=preferences.sound && this.audio.enabled;
      if(audible)await this.audio.load(event.asset_id);
      if(token!==this.token)return;
      const start=performance.now()+80,buildup=(event.buildup??.8)*1000;
      const reveal=start+buildup,exitDuration=(event.exitDuration??.5)*1000;
      const duration=Math.max(700,Math.min(8000,event.duration*1000));
      const end=reveal+duration+exitDuration;
      if(audible) {
        const scheduled=this.audio.context.currentTime+(reveal-performance.now())/1000+(event.delay||0);
        const played=await this.audio.play(event.channel||'effects',null,{...event,loop:false,horror:true,recordedOnly:true,fade:.1,duration:duration/1000,startAt:scheduled});
        if(token!==this.token){if(this.audio.sources.get(event.channel||'effects')?.horror)this.audio.stop(event.channel||'effects',.1);return;}
        if(!played)throw new Error('Recording unavailable');
      }
      this.loading=false;this.diagnostic({event:'Triggered',...(audible?{sound:'Ready'}:{}),reason:''});
      this.active=true;this.audio.duckBackground(.15);
      this.notify({event,url,start,reveal,end,exitDuration,reducedMotion:preferences.reducedMotion,flashing:preferences.flashing,intensity:Math.min(1,event.intensity*preferences.intensity),audible});
      this.timer=setTimeout(()=>this.cancel('Sequence completed'),end-performance.now());
    } catch(error) {
      if(token===this.token){this.diagnostic({[stage]:'Failed',event:'Skipped',reason:error.message});this.cancel(error.message);this.notify(null,'This cinematic asset is unavailable. Reading continues normally.');}
    }
  }
  async startWatcher(event,preferences,token,{demo,immediate}) {
    this.currentScene=true;this.diagnostic({phase:'PRELOADING',event:'Armed',reason:''});let stage='ghost';
    try {
      const url=await this.image(event.visual_asset_id),closeUrl=await this.image(event.watcher.close_asset_id);
      this.diagnostic({ghost:'Loaded'});stage='sound';
      const audible=preferences.sound && this.audio.enabled;
      if(audible)await this.audio.load(event.asset_id);
      if(token!==this.token)return;
      const start=performance.now()+event.watcher.appearance_delay*1000;
      this.active=true;this.loading=false;
      this.watching={event,url,closeUrl,start,reducedMotion:preferences.reducedMotion,flashing:false,intensity:Math.min(1,event.intensity*preferences.intensity),audible,watcherPhase:'watching'};
      this.diagnostic({phase:'WATCHING',event:'Armed',sound:audible?'Ready':'Blocked',reason:audible?'':'Audio is disabled or blocked; visual watcher remains available'});
      this.notify(this.watching);
      // Stare duration controls the explicit preview only. Story playback waits for its authored trigger, however long the reader pauses.
      if(immediate)await this.triggerWatcher(event);
      else if(demo)this.phaseTimers.push(setTimeout(()=>this.triggerWatcher(event),Math.max(0,start-performance.now())+event.watcher.stare_duration*1000));
    }catch(error){if(token===this.token){this.cancel(error.message);this.diagnostic({[stage]:'Failed',phase:'FAILED',event:'Skipped',reason:error.message});this.notify(null,'The watcher asset or recording could not load. Reading continues normally.');}}
  }
  async triggerWatcher(event) {
    if(!this.active || this.watching?.event.id!==event.id || this.watching.watcherPhase!=='watching')return;
    const token=this.token,sequence=this.watching,config=event.watcher;
    // Both clocks share the same short scheduling lead; no timed stare can trigger the story scare early.
    const reveal=performance.now()+80,end=reveal+config.hold*1000+(config.exit==='quick-fade'?80:0);
    this.watching={...sequence,watcherPhase:'scare',reveal,end,exitDuration:config.exit==='quick-fade'?80:0};
    this.audio.duckBackground(.12);
    if(sequence.audible){
      const played=await this.audio.play('horror',null,{asset_id:event.asset_id,horror:true,recordedOnly:true,priority:5,duration:config.hold,fade:.01,startAt:this.audio.context.currentTime+(reveal-performance.now())/1000,mixGain:.9,intensity:1,position:{x:0,z:-.5}});
      if(token!==this.token){if(this.audio.sources.get('horror')?.horror)this.audio.stop('horror',.01);return;}
      if(!played){this.cancel('Watcher recording could not be scheduled');this.diagnostic({sound:'Failed',phase:'FAILED'});return;}
    }
    this.diagnostic({phase:'TRIGGERED',event:'Triggered',reason:''});this.notify(this.watching);
    this.timer=setTimeout(()=>this.cancel('Sequence completed'),Math.max(0,end-performance.now()));
  }
  async startScene(event,preferences,token) {
    const scene=event.scene,id=innerWidth<=640 && scene.mobile_asset_id?scene.mobile_asset_id:event.visual_asset_id;
    this.currentScene=true;this.diagnostic({phase:'PRELOADING',event:'Armed',reason:''});
    let stage='ghost';
    try{
      const url=await this.image(id);const info=this.imageInfo.get(id);if(info && (info.width%scene.columns || info.height%scene.rows))throw new Error('Character atlas does not match its configured grid');this.diagnostic({ghost:'Loaded'});stage='sound';
      const audible=preferences.sound && this.audio.enabled;
      if(audible)await Promise.all([...new Set(scene.cues.map(cue=>cue.asset_id))].map(id=>this.audio.load(id)));
      if(token!==this.token)return;
      this.diagnostic({phase:'ARMED'});
      const start=performance.now()+120,reveal=start+scene.tension*1000,end=reveal+scene.hold*1000+180;
      const clock=(this.audio.context?.currentTime||0)+(start-performance.now())/1000;
      this.active=true;this.loading=false;this.audio.duckBackground(.12);
      if(audible)for(const cue of scene.cues){
        const played=await this.audio.play(cue.channel,null,{asset_id:cue.asset_id,horror:true,recordedOnly:true,priority:5,duration:cue.duration,fade:.1,startAt:clock+cue.at,offset:cue.offset,position:{x:cue.x,endX:cue.endX,z:cue.z},reverb:cue.reverb,lowpass:cue.lowpass,mixGain:cue.gain,intensity:1});
        if(token!==this.token)return;if(!played)throw new Error('A recorded cinematic cue could not be scheduled');
      }
      this.diagnostic({phase:'TRIGGERED',event:'Triggered',sound:audible?'Ready':'Blocked',reason:audible?'':'Audio is disabled or blocked; visual scene remains available'});
      this.notify({event,url,start,reveal,end,exitDuration:180,reducedMotion:preferences.reducedMotion,flashing:false,intensity:Math.min(1,event.intensity*preferences.intensity),audible});
      this.phaseTimers.push(setTimeout(()=>{if(token===this.token)this.diagnostic({phase:'PLAYING'});},Math.max(0,start-performance.now())));
      this.timer=setTimeout(()=>this.cancel('Sequence completed'),Math.max(0,end-performance.now()));
    }catch(error){if(token===this.token){this.cancel(error.message);this.diagnostic({[stage]:'Failed',phase:'FAILED',event:'Skipped',reason:error.message});this.notify(null,'The cinematic recording or character could not load. Reading is unaffected.');}}
  }
  cancel(reason='Sequence cancelled') {
    if(this.active || this.loading)this.diagnostic({...(this.currentScene?{phase:reason==='Sequence completed'?'COMPLETED':'CANCELLED'}:{}),event:reason==='Sequence completed'?'Completed':'Skipped',reason:reason==='Sequence completed'?'':reason});
    this.loading=false;this.token++;clearTimeout(this.timer);this.phaseTimers.forEach(clearTimeout);this.phaseTimers=[];
    if(this.active) {
      for(const [channel,track] of this.audio.sources)if(track.horror)this.audio.stop(channel,.15);
      this.audio.duckBackground(1);
    }
    this.active=false;this.currentScene=false;this.watching=null;this.notify(null);
  }
  destroy(){this.cancel();this.images.clear();this.imageInfo.clear();this.notify=()=>{};this.diagnostic=()=>{};}
}
