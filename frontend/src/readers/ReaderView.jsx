import React, { useEffect, useMemo, useRef, useState } from "react";

import { Link, useNavigate } from "react-router-dom";

import { useCinematicReader } from "./useCinematicReader";

import { defaultPreferences, normalizePreferences } from "./sceneEngine";

import "./readers.css";

import CinematicOverlay from './CinematicOverlay';



export function PassageText({ text }) {

  // Deliberately small, safe Markdown vocabulary; arbitrary HTML is displayed as text.

  return text.split(/(\*\*[^*]+\*\*|\*[^*]+\*)/g).map((part,index)=>part.startsWith('**')&&part.endsWith('**')?<strong key={index}>{part.slice(2,-2)}</strong>:part.startsWith('*')&&part.endsWith('*')?<em key={index}>{part.slice(1,-1)}</em>:part);

}



export function ReaderSettings({ settings, change }) {

  const range=(key,label,min,max,step)=> <label key={key}>{label}<input aria-label={label} type="range" min={min} max={max} step={step} value={settings[key]} onChange={e=>change({...settings,[key]:Number(e.target.value)})}/><output>{settings[key]}</output></label>;

  return <details className="reader-settings"><summary>Reading settings</summary><div className="reader-settings-grid">

    <label>Theme<select aria-label="Reading theme" value={settings.theme} onChange={e=>change({...settings,theme:e.target.value})}>{['cinematic','dark','light','plain'].map(theme=><option key={theme} value={theme}>{theme[0].toUpperCase()+theme.slice(1)}</option>)}</select></label>

    {range('fontSize','Font size',16,32,1)}{range('lineHeight','Line spacing',1.4,2.4,.05)}{range('width','Reading width',480,920,20)}

    {range('ambienceVolume','Ambience volume',0,.6,.05)}{range('effectsVolume','Effects volume',0,.6,.05)}{range('musicVolume','Music volume',0,.6,.05)}{range('intensity','Cinematic intensity',0,1,.1)}

    <p id="reader-horror-warning">Horror mode can show frightening supernatural figures. Jump scares add sudden appearances and recorded impacts that may startle you. Both are off until you choose to enable them.</p>

    {['horrorMode','jumpScares','reducedMotion'].map((key,index)=><label className="reader-check" key={key}><input type="checkbox" aria-describedby="reader-horror-warning" checked={settings[key]} onChange={e=>change({...settings,[key]:e.target.checked})}/>{['Cinematic Horror Mode','Enable jump scares','Reduce motion'][index]}</label>)}

    {range('horrorVolume','Horror sound volume',0,.6,.05)}{range('spatialVolume','Spatial atmosphere volume',0,.6,.05)}{range('voicesVolume','Character voices volume',0,.6,.05)}{range('impactVolume','Jump-scare impacts volume',0,.6,.05)}

    <label className="reader-check"><input type="checkbox" checked={!settings.flashing} onChange={e=>change({...settings,flashing:!e.target.checked})}/>Disable flashing</label>

    <p>Plain mode disables every cinematic effect. Recorded horror sounds have a separate volume control; sound can always be muted.</p>

  </div></details>;

}



export default function ReaderView({ novel, chapter, account, restoreId, preview=false, previewEvent=null, chapterLoading=false }) {

  const navigate=useNavigate(),root=useRef(null),pending=useRef(null),writer=useRef(account.saveProgress);

  const [settings,setSettings]=useState(()=>normalizePreferences(account.state.preferences));

  const [started,setStarted]=useState(false),[active,setActive]=useState(0),[reduced,setReduced]=useState(()=>window.matchMedia?.('(prefers-reduced-motion: reduce)').matches||false);

  const activeChapter=useRef(chapter.id);

  // Keep the sound choice across chapters, but reset passage state before a new

  // chapter renders (the previous chapter may have more paragraphs).

  if(activeChapter.current!==chapter.id){activeChapter.current=chapter.id;setActive(0);}

  const [full,setFull]=useState(false),[fullscreenError,setFullscreenError]=useState('');

  const quality=window.matchMedia?.('(max-width: 640px)').matches || navigator.hardwareConcurrency<=4 ? 'low' : 'normal';

  writer.current=account.saveProgress;

  useEffect(()=>{setSettings(normalizePreferences(account.state.preferences));},[account.state.preferences]);

  useEffect(()=>{

    const query=window.matchMedia?.('(prefers-reduced-motion: reduce)');if(!query)return;

    const update=()=>setReduced(query.matches);query.addEventListener('change',update);return()=>query.removeEventListener('change',update);

  },[]);

  const prefs=useMemo(()=>({...settings,reducedMotion:settings.reducedMotion||reduced,sound:settings.sound&&started}),[settings,reduced,started]);

  const [localPreview,setLocalPreview]=useState(null);

  useEffect(()=>{

    if(import.meta.env.VITE_READER_DIAGNOSTICS!=='true' || location.hostname!=='127.0.0.1' || location.port!=='8768')return;

    let live=true;fetch('/api/local-reader-diagnostics',{cache:'no-store'}).then(response=>response.ok?response.json():null).then(value=>{if(live && value?.kind==='isolated-reader-preview' && value.port===8768)setLocalPreview(value);}).catch(()=>{});

    return()=>{live=false;};

  },[]);

  const localDiagnostics=Boolean(localPreview && chapter.position===1 && novel.slug==='the-hollow-crown' && !preview);

  const chapterIndex=novel.chapters.findIndex(c=>c.id===chapter.id);

  const progress=(passage,index)=>{

    setActive(index);

  };

  const {stopEffects,replayEvents,frame,blocked,hidden,startSound,horror,cinematicNotice,previewScare,diagnostics,testing,testGhostNow}=useCinematicReader(chapter,prefs,progress,started?restoreId:null,preview,started,localDiagnostics);

  useEffect(()=>{

    if(!preview && started)pending.current={novel_id:novel.id,chapter_id:chapter.id,passage_id:chapter.passages[active].id,percent:(Math.max(0,chapterIndex)+(active+1)/chapter.passages.length)/novel.chapters.length*100};

  },[active,started,chapter,chapterIndex,novel.id,novel.chapters.length,preview]);

  useEffect(()=>{

    const flush=()=>{if(pending.current && account.identity!==undefined){const value=pending.current;pending.current=null;writer.current(value);}};

    const timer=setInterval(flush,2000);const hide=()=>{if(document.hidden)flush();};document.addEventListener('visibilitychange',hide);

    return()=>{clearInterval(timer);document.removeEventListener('visibilitychange',hide);flush();};

  },[account.identity,preview]);

  useEffect(()=>{const handler=()=>setFull(Boolean(document.fullscreenElement));document.addEventListener('fullscreenchange',handler);return()=>document.removeEventListener('fullscreenchange',handler);},[]);

  useEffect(()=>{const escape=event=>{if(event.key==='Escape')stopEffects();};document.addEventListener('keydown',escape);return()=>document.removeEventListener('keydown',escape);},[stopEffects]);

  const change=value=>{setSettings(value);if(!preview)account.savePreferences(value);};

  const start=async sound=>{

    setStarted(true);

    if(sound){const ok=await startSound();change({...settings,sound:ok});}

    else change({...settings,sound:false});

  };

  const current=chapter.passages[active], bookmarked=account.state.bookmarks.some(b=>b.chapter_id===chapter.id && b.passage_id===current?.id);

  const enableHorror=async()=>{

    const ok=await startSound();setStarted(true);

    change({...settings,horrorMode:true,jumpScares:true,sound:ok});

  };

  const go=index=>{

    if(preview)return;

    navigate(`/readers-corner/${novel.slug}/read/${novel.chapters[index].id}`);

  };

  const fullScreen=async()=>{

    try {if(document.fullscreenElement)await document.exitFullscreen();else if(root.current.requestFullscreen)await root.current.requestFullscreen();else throw new Error();}

    catch {setFullscreenError('Full screen is unavailable in this browser. The reading layout remains available.');}

  };

  const cinematic=settings.theme==='cinematic' && settings.intensity>0;

  const visualTypes=cinematic?[...new Set([...(frame.scene.visuals||[]),...(frame.event?.visuals||[])])].filter(type=>type!=='lightning'||settings.flashing).slice(0,quality==='low'?2:4):[];

  const progressPercent=Math.round((active+1)/chapter.passages.length*100);

  return <main ref={root} className={`reader-view reader-theme-${settings.theme}`} data-local-ghost-test={localDiagnostics && testing} data-environment={frame.scene.environment} data-motion={prefs.reducedMotion?'reduced':'normal'} data-hidden={hidden} data-quality={quality} data-scene-sequence={frame.sequence} data-active-passage={current?.id} data-event={frame.event?.type||''} style={{'--reader-font':`${settings.fontSize}px`,'--reader-line':settings.lineHeight,'--reader-width':`${settings.width}px`,'--reader-intensity':settings.intensity*(frame.event?.intensity??1)}}>

    <div className="reader-atmosphere" aria-hidden="true">{visualTypes.map(type=><div key={type} className={`reader-effect reader-effect-${type}`}/>)}{cinematic && !frame.event?.cinematic && (frame.event?.visual_asset_id || frame.scene.visual_asset_id) && <img className="reader-effect-asset" alt="" src={`/api/v1/${preview?'admin/':''}readers-corner/assets/${frame.event?.visual_asset_id || frame.scene.visual_asset_id}`}/>}</div>

    <CinematicOverlay sequence={horror}/>{horror&&<button className="reader-emergency-stop" onClick={stopEffects}>Stop active effects</button>}

    <div className="reader-toolbar" data-watcher-slot={chapter.events.some(e=>e.type==='corner_watcher')?'true':undefined}><Link to={preview?'/admin/readers-corner':`/readers-corner/${novel.slug}`}>{preview?'Draft preview':novel.title}</Link><div><button type="button" onClick={()=>started?settings.sound?change({...settings,sound:false}):start(true):start(true)} aria-label={prefs.sound?'Mute all sound':'Enable all sound'} aria-pressed={Boolean(prefs.sound)}>{prefs.sound?'Mute sound':'Enable sound'}</button><button type="button" aria-pressed={settings.bgmEnabled} onClick={()=>change({...settings,bgmEnabled:!settings.bgmEnabled})}>Background Music: {settings.bgmEnabled?'ON':'OFF'}</button><button type="button" aria-pressed={settings.ambienceEnabled} onClick={()=>change({...settings,ambienceEnabled:!settings.ambienceEnabled})}>Ambient Sounds: {settings.ambienceEnabled?'ON':'OFF'}</button><button type="button" className="reader-stop-effects" onClick={stopEffects}>Stop Effects</button><button type="button" onClick={replayEvents}>Replay chapter cinematic events</button><button type="button" onClick={fullScreen}>{full?'Exit full screen':'Full screen'}</button>{!preview&&<button aria-label={bookmarked?"Remove bookmark":"Bookmark passage"} aria-pressed={bookmarked} onClick={()=>account.bookmark({novel_id:novel.id,chapter_id:chapter.id,passage_id:current.id})}>{bookmarked?"Bookmarked":"Bookmark"}</button>}</div><label className="reader-progress-label">Chapter progress <progress max="100" value={progressPercent}/><span>{progressPercent}%</span></label>{localDiagnostics&&<section className="reader-local-diagnostics" aria-label="Local ghost diagnostics">

      <button type="button" className="reader-test-ghost" onClick={testGhostNow} disabled={testing} aria-describedby="reader-test-warning">TEST GHOST NOW</button>

      <details open={!started}><summary>Live diagnostics - {diagnostics.phase || diagnostics.event}</summary><p id="reader-test-warning">Local diagnostic: this click plays the corner watcher, sudden close-up and recorded horror hit for this test only. Your saved audio and horror preferences stay unchanged. Reduced motion is respected.</p>

      <div role="status" aria-live="polite"><span>Ghost asset: {diagnostics.ghost}</span><span>Horror sound: {diagnostics.sound}</span><span>Cinematic mode: {testing || (settings.horrorMode && settings.jumpScares && settings.theme!=='plain' && settings.intensity>0)?'Enabled':'Disabled'}{testing?' (temporary test)':''}</span><span>Current passage number: {frame.index+1}</span><span>Jump-scare event: {diagnostics.phase || diagnostics.event}</span><span>Last skip or cancellation reason: {diagnostics.reason || 'None'}</span><span>Chapter revision: {chapter.version} | Local build: {localPreview.build}</span></div><details><summary>Event lifecycle</summary><ol>{diagnostics.history.map((entry,index)=><li key={index}>{entry.phase} at {Math.round(entry.at)} ms {entry.reason}</li>)}</ol></details></details>

    </section>}</div>

    <div className="reader-content">

      {(!settings.horrorMode || !settings.jumpScares || settings.theme==='plain')&&<section className="reader-horror-activation"><p>Horror is inactive. Enabling it allows frightening figures and sudden recorded jump-scare sounds. You can turn either off in Reading settings; reduced motion remains respected. Enable before reaching a scene; previously passed events do not replay.{settings.theme==='plain'?' Switch from Plain mode first.':''}</p><button disabled={settings.theme==='plain'} onClick={enableHorror}>Enable Cinematic Horror</button></section>}

      {settings.horrorMode&&settings.jumpScares&&settings.theme!=='plain'&&<p className="reader-sync">Cinematic Horror enabled · authored events run automatically.{!prefs.sound?' Sound is off; enable all sound to hear horror effects.':''}</p>}

      {preview&&<button disabled={!previewEvent?.cinematic} onClick={()=>{setStarted(true);setSettings({...settings,sound:true,horrorMode:true,jumpScares:true});previewScare(previewEvent);}}>Preview Jump Scare</button>}

      {!started && <section className="reader-start"><p className="reader-eyebrow">Read at your own pace</p><h2>Choose your atmosphere</h2><p>Sound and scenery follow the passages you read. You can adjust or disable every effect.</p><div className="reader-actions"><button onClick={()=>start(true)}>Start Reading with Sound</button><button className="secondary" onClick={()=>start(false)}>Read silently</button></div></section>}

      {blocked && <p role="status">Sound is unavailable or blocked. You can continue reading silently.</p>}

      {cinematicNotice && <p role="status">{cinematicNotice}</p>}

      {restoreId && !chapter.passages.some(p=>p.id===restoreId) && <p role="status">This saved passage changed in a newer edition. You can continue from the chapter opening.</p>}

      {fullscreenError && <p role="status">{fullscreenError}</p>}{account.notice && <p role="status">{account.notice}</p>}

      <div className="reader-options"><ReaderSettings settings={settings} change={change}/><details className="reader-toc"><summary>Contents & bookmarks</summary><ol>{novel.chapters.map((c,index)=><li key={c.id}>{preview?<span>{c.position}. {c.title}</span>:<Link aria-current={c.id===chapter.id?'page':undefined} to={`/readers-corner/${novel.slug}/read/${c.id}`}>{c.position}. {c.title}</Link>}</li>)}</ol><h3>Bookmarks</h3>{account.state.bookmarks.filter(b=>b.novel_id===novel.id).map(b=><p key={b.id}><Link to={`/readers-corner/${novel.slug}/read/${b.chapter_id}?passage=${encodeURIComponent(b.passage_id)}`}>Chapter {novel.chapters.find(c=>c.id===b.chapter_id)?.position||'archived'} · saved passage</Link><button onClick={()=>account.bookmark({novel_id:novel.id,chapter_id:b.chapter_id,passage_id:b.passage_id})}>Remove bookmark</button></p>)}{!account.state.bookmarks.some(b=>b.novel_id===novel.id)&&<p>No bookmarks yet.</p>}</details></div>

      <article className="reader-prose" aria-labelledby="reader-chapter-title"><p className="reader-eyebrow">Chapter {chapter.position} of {novel.chapter_count}</p><h1 id="reader-chapter-title">{chapter.title}</h1>{chapter.passages.map((passage,index)=><p key={passage.id} id={`passage-${passage.id}`} data-reader-passage={passage.id} data-reader-index={index}><PassageText text={passage.content}/></p>)}</article>

      <div className="reader-chapter-actions"><button disabled={preview||chapterLoading||chapterIndex<=0} onClick={()=>go(chapterIndex-1)}>Previous chapter</button><button disabled={preview||chapterLoading||chapterIndex>=novel.chapters.length-1} onClick={()=>go(chapterIndex+1)}>Next chapter</button></div>

      {Boolean(chapter.media_credits?.length)&&<details className="reader-media-credits"><summary>Cinematic asset credits</summary>{chapter.media_credits.map(asset=><p key={asset.filename}>{asset.filename} — {asset.license}</p>)}</details>}

      {!preview && <p className="reader-sync">{account.identity?'Progress and bookmarks sync to your OTTTracker account.':<><Link to={`/login?returnTo=${encodeURIComponent(location.pathname)}`}>Sign in</Link> to sync across devices. Anonymous progress stays in this browser.</>}</p>}

    </div>

  </main>;

}

