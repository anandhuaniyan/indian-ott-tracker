import { useEffect, useRef, useState } from "react";
import { SceneMachine } from "./sceneEngine";
import { ReaderAudio } from "./audioEngine";
import { readingLine, passageScrollTop } from "./readerPosition";
import { HorrorTimeline } from './horrorTimeline';

export function useCinematicReader(chapter, preferences, onProgress, restoreId, privateAssets=false, readingEnabled=true, localDiagnostics=false) {
  const [frame,setFrame]=useState({scene:chapter.atmosphere,event:null,index:0,sequence:0});
  const [blocked,setBlocked]=useState(false);
  const [hidden,setHidden]=useState(document.hidden);
  const [horror,setHorror]=useState(null),[cinematicNotice,setCinematicNotice]=useState('');
  const [diagnostics,setDiagnostics]=useState({ghost:'Loading',sound:'Blocked',event:'Armed',phase:'PENDING',history:[],reason:'Audio has not been activated'});
  const [testing,setTesting]=useState(false);
  const testActive=useRef(false),diagnosticEnabled=useRef(localDiagnostics);diagnosticEnabled.current=localDiagnostics;
  const timeline=useRef(null);
  const audio=useRef(null), machine=useRef(null), prefs=useRef(preferences), progress=useRef(onProgress), restoring=useRef(false);
  const enabled=useRef(readingEnabled);enabled.current=readingEnabled;
  const lastReduced=useRef(preferences.reducedMotion);
  prefs.current=preferences; progress.current=onProgress;
  useEffect(()=>{
    audio.current=new ReaderAudio({onBlocked:()=>setBlocked(true),privateAssets});
    timeline.current=new HorrorTimeline(audio.current,(value,notice)=>{setHorror(value);if(notice)setCinematicNotice(notice);},{privateAssets,onDiagnostic:update=>{
      if(diagnosticEnabled.current)setDiagnostics(value=>({...value,...update,history:update.phase?[...value.history,{phase:update.phase,at:performance.now(),reason:update.reason||''}].slice(-30):value.history}));
      if(testActive.current && ['Completed','Skipped'].includes(update.event)){testActive.current=false;setTesting(false);audio.current.configure(prefs.current);}
    }});
    return ()=>{timeline.current.destroy();audio.current.destroy();};
  },[privateAssets]);
  useEffect(()=>{
    setFrame({scene:chapter.atmosphere,event:null,index:0,sequence:0});
    if(enabled.current && !restoreId) {
      const host=document.fullscreenElement,root=document.querySelector('.reader-view');
      if(host)host.scrollTo({top:0,behavior:'instant'});
      else if(root)window.scrollTo({top:scrollY+root.getBoundingClientRect().top,behavior:'instant'});
    }
    let oneShotTimer,overlayTimer;
    machine.current=new SceneMachine(chapter,next=>{
      clearTimeout(oneShotTimer); clearTimeout(overlayTimer);
      const wasActive=timeline.current.active || timeline.current.loading;
      const watcherTrigger=next.event?.type==='corner_watcher' && timeline.current.watching?.event.id===next.event.id;
      if(next.skipped || next.direction==='backward')machine.current.stopWatchers();
      if(next.skipped || next.direction==='backward' || (next.event&&!watcherTrigger))timeline.current.cancel(next.skipped?'Fast scroll skipped passages':next.direction==='backward'?'Reverse scrolling':'New event');
      const crossedScene=next.skipped && chapter.events.some(event=>{const index=chapter.passages.findIndex(p=>p.id===event.passage_id);return (event.scene || event.watcher) && index>=Math.min(next.previousIndex,next.index) && index<=Math.max(next.previousIndex,next.index);});
      if(diagnosticEnabled.current && (next.skipReason || (!wasActive && crossedScene)))setDiagnostics(value=>({...value,event:'Skipped',phase:'SKIPPED',reason:next.skipReason || 'Fast scroll skipped the authored cinematic passage'}));
      setFrame(next); audio.current.scene(next.scene);
      const nearby=chapter.events.filter(e=>chapter.passages.findIndex(p=>p.id===e.passage_id)>=next.index).slice(0,3).map(e=>e.asset_id);
      audio.current.preload(nearby);
      timeline.current.preload(chapter.events.filter(e=>chapter.passages.findIndex(p=>p.id===e.passage_id)>=next.index));
      if(next.watcher)timeline.current.start(next.watcher,prefs.current);
      if(next.event) {
        const event=next.event;
        if(watcherTrigger)timeline.current.triggerWatcher(event);
        else if(event.cinematic)timeline.current.start(event,prefs.current,{immediate:event.type==='corner_watcher'});
        else oneShotTimer=setTimeout(()=>{if(prefs.current.sound) audio.current.play(event.channel||"effects",event.sound,{...event,loop:false});},(event.delay||0)*1000);
        overlayTimer=setTimeout(()=>setFrame(value=>value.sequence===next.sequence?{...value,event:null}:value),event.duration*1000);
      }
      progress.current(chapter.passages[next.index],next.index);
    });
    const nodes=[...document.querySelectorAll('[data-reader-passage]')];
    const visible=new Set(); let settle,raf,lastY=window.scrollY,lastAt=performance.now(),fast=false,burstAt=lastAt,burstDistance=0;
    const choose=()=>{
      raf=null; if(document.hidden || !visible.size || !enabled.current) return;
      const host=document.fullscreenElement;
      const remaining=Math.max(0,host?host.scrollHeight-host.scrollTop-host.clientHeight:document.documentElement.scrollHeight-window.scrollY-innerHeight);
      // Let the reading focus descend near the end, so final passages can activate
      // without adding a blank spacer below the story or pushing chapter controls away.
      const obstruction=document.querySelector('.reader-toolbar')?.getBoundingClientRect().bottom||110;
      const line=Math.min(innerHeight*.85,Math.max(readingLine(innerHeight,remaining),obstruction+32));
      const candidates=[...visible].map(node=>({node,rect:node.getBoundingClientRect()})).filter(x=>x.rect.bottom>110 && x.rect.top<innerHeight*.85);
      candidates.sort((a,b)=>Math.abs(a.rect.top-line)-Math.abs(b.rect.top-line));
      if(!candidates.length) return;
      const node=candidates[0].node,index=Number(node.dataset.readerIndex);
      clearTimeout(settle);
      settle=setTimeout(()=>{machine.current?.reach(index,{fast,restoring:restoring.current,preferences:prefs.current});restoring.current=false;fast=false;},280);
    };
    const schedule=()=>{if(!raf) raf=requestAnimationFrame(choose);};
    const observer=new IntersectionObserver(entries=>{for(const entry of entries) {if(entry.isIntersecting)visible.add(entry.target);else visible.delete(entry.target);}schedule();},{rootMargin:'-100px 0px -20% 0px',threshold:[0,0.25,0.75]});
    nodes.forEach(node=>observer.observe(node));
    const scroll=event=>{const y=event.target instanceof Element?event.target.scrollTop:window.scrollY;const now=performance.now(),dy=Math.abs(y-lastY);if(now-lastAt>220 || now-burstAt>220){burstAt=now;burstDistance=0;}burstDistance+=dy;fast ||=burstDistance>Math.max(320,innerHeight*.7);lastY=y;lastAt=now;schedule();};
    const visibility=async()=>{
      setHidden(document.hidden);clearTimeout(settle);clearTimeout(oneShotTimer);clearTimeout(overlayTimer);
      if(timeline.current.watching && !testActive.current)machine.current.stopWatchers();
      timeline.current.cancel('Document visibility changed');
      if(!enabled.current)return;
      if(document.hidden){machine.current.suspend();setFrame(value=>({...value,event:null}));await audio.current.suspend();}
      else {await audio.current.resume();machine.current.resume(prefs.current);schedule();}
    };
    document.addEventListener('scroll',scroll,{passive:true,capture:true});document.addEventListener('visibilitychange',visibility);
    return ()=>{observer.disconnect();document.removeEventListener('scroll',scroll,{capture:true});document.removeEventListener('visibilitychange',visibility);clearTimeout(settle);clearTimeout(oneShotTimer);clearTimeout(overlayTimer);cancelAnimationFrame(raf);machine.current.destroy();timeline.current.cancel();audio.current.stopAll();};
  },[chapter,privateAssets]);
  useEffect(()=>{
    if(readingEnabled && !restoreId)machine.current?.reach(0,{preferences:prefs.current});
  },[readingEnabled,chapter]);
  useEffect(()=>{
    if(!readingEnabled || !restoreId || !machine.current)return;
    const target=[...document.querySelectorAll('[data-reader-passage]')].find(node=>node.dataset.readerPassage===restoreId);
    if(!target)return;
    restoring.current=true;
    const host=document.fullscreenElement;
    const base=Math.min(innerHeight*.3,220),obstruction=document.querySelector('.reader-toolbar')?.getBoundingClientRect().bottom||0;
    const adjustedTop=target.getBoundingClientRect().top-Math.max(0,Math.min(innerHeight*.85,obstruction+32)-base);
    if(host?.contains(target))host.scrollTo({top:passageScrollTop(host.scrollTop+adjustedTop,host.clientHeight,host.scrollHeight),behavior:'instant'});
    else window.scrollTo({top:passageScrollTop(window.scrollY+adjustedTop,innerHeight,document.documentElement.scrollHeight),behavior:'instant'});
    machine.current.reach(Number(target.dataset.readerIndex),{restoring:true,preferences:prefs.current});
  },[restoreId,chapter,readingEnabled]);
  useEffect(()=>{
    audio.current?.configure(preferences);
    if(lastReduced.current!==preferences.reducedMotion)timeline.current?.cancel('Reading preferences changed');
    lastReduced.current=preferences.reducedMotion;
    if(!preferences.sound || !preferences.horrorMode || !preferences.jumpScares || preferences.theme==='plain' || preferences.intensity<=0){
      if(timeline.current?.watching && !testActive.current)machine.current?.stopWatchers();
      timeline.current?.cancel('Reading preferences changed');
    }
    if(preferences.sound && preferences.theme!=="plain" && audio.current?.enabled)audio.current.scene(frame.scene);
  },[preferences]);
  useEffect(()=>{
    if(!localDiagnostics)return;
    const event=chapter.events.find(e=>e.cinematic && ['jump-scare','corner_watcher'].includes(e.type) && e.enabled!==false);
    if(!event){setDiagnostics(value=>({...value,event:'Skipped',reason:'No enabled cinematic jump-scare event'}));return;}
    let live=true;
    timeline.current.image(event.scene && innerWidth<=640 && event.scene.mobile_asset_id?event.scene.mobile_asset_id:event.visual_asset_id).then(()=>{if(live)setDiagnostics(value=>({...value,ghost:'Loaded'}));},error=>{if(live)setDiagnostics(value=>({...value,ghost:'Failed',reason:error.message}));});
    return()=>{live=false;};
  },[localDiagnostics,chapter]);
  const testGhostNow=async()=>{
    if(!diagnosticEnabled.current || testActive.current)return;
    const event=chapter.events.find(e=>e.cinematic && ['jump-scare','corner_watcher'].includes(e.type) && e.enabled!==false);
    if(!event)return;
    // Direct trusted click unlocks audio; no preferences or replay guards are written.
    timeline.current.cancel('Manual diagnostic test started');
    testActive.current=true;setTesting(true);
    const ok=await audio.current.unlock();
    setDiagnostics(value=>({...value,sound:ok?'Ready':'Blocked',event:'Armed',reason:ok?'':'Browser audio activation failed'}));
    const temporary={...prefs.current,sound:ok,theme:'cinematic',horrorMode:true,jumpScares:true,intensity:prefs.current.intensity||.4,horrorVolume:prefs.current.horrorVolume||.3};
    audio.current.configure(temporary);
    await timeline.current.start(event,temporary,{demo:true});
  };
  const startSound=async()=>{
    setBlocked(false); const ok=await audio.current.unlock();
    if(ok){audio.current.configure({...prefs.current,sound:true});audio.current.sceneKey=null;audio.current.scene(machine.current.scene);}
    if(ok){const upcoming=chapter.events.find(e=>e.scene);if(upcoming){timeline.current.preload([upcoming]);audio.current.preload(upcoming.scene.cues.map(cue=>cue.asset_id));}}
    return ok;
  };
  const previewScare=async event=>{
    if(!privateAssets || !event?.cinematic)return;
    const ok=await startSound();
    if(!ok){setCinematicNotice('Preview audio is blocked. Enable sound and try again.');return;}
    setCinematicNotice('');await timeline.current.start(event,{...prefs.current,sound:true,horrorMode:true,jumpScares:true},{demo:true});
  };
  const stopEffects=()=>{machine.current.stopWatchers();timeline.current.cancel('Stopped by reader');audio.current.stopAll();};
  const replayEvents=()=>{timeline.current.cancel('Session replay reset');machine.current.replay();setDiagnostics(value=>({...value,event:'Armed',phase:'PENDING',reason:'Session replay armed; read forward into the authored passage again'}));};
  return {stopEffects,replayEvents,frame,blocked,hidden,startSound,horror,cinematicNotice,previewScare,diagnostics,testing,testGhostNow};
}
